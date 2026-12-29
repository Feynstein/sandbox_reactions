//! The side view of a black hole (m1_contrat.md §1.11; M1-T19a): the picture of a given hole seen from the side, the
//! light bent round it, drawn from the game's gas by one compute pass (shaders/lens.wgsl) into a texture of any size.
//! The paths are [`Table`]'s (M1-T18, the twin), the colours Glow's: [`Lens`] binds what a [`Renderer`] holds, so the
//! picture follows its state and its Glow setting. [`Lens::render`] adds the bleed (M1-T19b): the picture drawn once more
//! at one texel a cell, Glow's bright pass and blurs run on that, and what they give added to the full picture by
//! lens.wgsl's second pass.
//!
//! The pass reads the last step's state, never slow motion's blend. Lengths are in cells.

use sr_physics::reference::lens::{Table, EYE};
use sr_physics::reference::sinks::r_acc;
use sr_physics::registry::Physics;
use sr_physics::units::G;

use crate::dump::Sink;
use crate::render::{Glow, Renderer, IMAGE_FORMAT, RENDER_WGSL};
use crate::step::{compute_pipeline, init_buffer, with_eos, EosGpu};

/// shaders/lens.wgsl, the side view's pass.
const LENS_WGSL: &str = include_str!("../shaders/lens.wgsl");
/// The pass's tile edge (lens.wgsl `@workgroup_size(8, 8)`).
const TILE: u32 = 8;
/// The cells the picture is across, for a hole up to `FRAME_MASS` sb.
const FRAME_CELLS: f64 = 50.0;
const FRAME_MASS: f64 = 10_000.0;

/// M_d, the length that stands for GM/c² in the picture, in cells, for a hole of `mass` sb: 1.5 × m / 7,000. It is the
/// view's one free number, and it is drawing.
pub fn drawn_length(mass: f64) -> f64 {
    1.5 * mass / 7_000.0
}

/// The cells the picture is across for a hole of `mass` sb: 50, and 50 × m / 10,000 past 10,000 sb, so the black disc
/// never fills it.
pub fn frame_cells(mass: f64) -> f64 {
    FRAME_CELLS * (mass / FRAME_MASS).max(1.0)
}

/// The picture the bleed is read from, for a picture of `size` pixels of a hole of `mass` sb: its size in texels over the
/// same frame, and the cells a texel spans — one, and more only past the hole whose frame is wider in cells than the
/// picture is in pixels, the small picture never being the finer of the two.
fn bleed_picture(mass: f64, size: wgpu::Extent3d) -> ((u32, u32), f64) {
    let across = frame_cells(mass);
    let cells_per_texel = (across / f64::from(size.width)).max(1.0);
    let down = across * f64::from(size.height) / f64::from(size.width);
    (((across / cells_per_texel).ceil() as u32, (down / cells_per_texel).ceil() as u32), cells_per_texel)
}

/// What [`Lens::render`] holds for its bleed, built for a small picture and a picture of these sizes: Glow's passes over
/// the small one, and the full picture without its bleed, which the last pass reads.
struct Bleed {
    sizes: ((u32, u32), wgpu::Extent3d),
    glow: Glow,
    plain: wgpu::TextureView,
}

/// The side view's passes, built once for a run: the pipelines, the EOS constants and the table of the light's paths.
pub struct Lens {
    device: wgpu::Device,
    pipeline: wgpu::ComputePipeline,
    composite: wgpu::ComputePipeline,
    eos: wgpu::BindGroup,
    table: wgpu::Buffer,
    c_sb: f64,
    bleed: Option<Bleed>,
}

impl Lens {
    pub fn new(device: &wgpu::Device, eos: &EosGpu, table: &Table, physics: &Physics) -> Lens {
        let module = device.create_shader_module(wgpu::ShaderModuleDescriptor {
            label: Some("lens.wgsl"),
            source: wgpu::ShaderSource::Wgsl(with_eos(&format!("{RENDER_WGSL}\n{LENS_WGSL}")).into()),
        });
        let pipeline = compute_pipeline(device, &module, "lens_rays");
        let words: Vec<u32> = table.u.iter().map(|u| u.to_bits()).collect();
        Lens {
            device: device.clone(),
            composite: compute_pipeline(device, &module, "lens_bleed"),
            eos: eos.bind_group(device, &pipeline),
            table: init_buffer(device, "lens.table", wgpu::BufferUsages::STORAGE, &words),
            c_sb: physics.get("c_sb").expect("physics.json key c_sb"),
            bleed: None,
            pipeline,
        }
    }

    /// Records the picture of `hole` (its mass positive) into `target`, a view of a [`crate::render::IMAGE_FORMAT`]
    /// storage texture of any size: the hole in its middle, [`frame_cells`] across, from `renderer`'s current state
    /// under its Glow setting. No bleed. `timestamps` times the pass.
    pub fn render_rays(
        &self,
        renderer: &Renderer,
        hole: &Sink,
        target: &wgpu::TextureView,
        encoder: &mut wgpu::CommandEncoder,
        timestamps: Option<wgpu::ComputePassTimestampWrites<'_>>,
    ) {
        let cells_per_pixel = frame_cells(hole.m) / f64::from(target.texture().size().width);
        self.rays(renderer, hole, target, cells_per_pixel, encoder, timestamps);
    }

    /// Records the side view as the game shows it (§1.11): [`Lens::render_rays`]'s picture with Glow's bleed, its passes
    /// and constants, run on that picture brought down to one texel a cell. Where no texel of the small picture is bright
    /// enough for Glow, the picture is `render_rays`'s, byte for byte. `timestamps`, a set of two, times all of it: the
    /// first query before the small picture, the second after the bleed is added.
    pub fn render(
        &mut self,
        renderer: &Renderer,
        hole: &Sink,
        target: &wgpu::TextureView,
        encoder: &mut wgpu::CommandEncoder,
        timestamps: Option<&wgpu::QuerySet>,
    ) {
        let size = target.texture().size();
        let ((w, h), cells_per_texel) = bleed_picture(hole.m, size);
        if self.bleed.as_ref().is_none_or(|b| b.sizes != ((w, h), size)) {
            let plain = self.device.create_texture(&wgpu::TextureDescriptor {
                label: Some("lens.plain"),
                size,
                mip_level_count: 1,
                sample_count: 1,
                dimension: wgpu::TextureDimension::D2,
                format: IMAGE_FORMAT,
                usage: wgpu::TextureUsages::STORAGE_BINDING | wgpu::TextureUsages::TEXTURE_BINDING,
                view_formats: &[],
            });
            let plain = plain.create_view(&wgpu::TextureViewDescriptor::default());
            self.bleed = Some(Bleed { sizes: ((w, h), size), glow: Glow::new(&self.device, w, h), plain });
        }
        let Some(Bleed { glow, plain, .. }) = &self.bleed else { unreachable!("built above") };
        let stamps = |first: bool| {
            timestamps.map(|query_set| wgpu::ComputePassTimestampWrites {
                query_set,
                beginning_of_pass_write_index: first.then_some(0),
                end_of_pass_write_index: (!first).then_some(1),
            })
        };
        self.rays(renderer, hole, &glow.cells, cells_per_texel, encoder, stamps(true));
        glow.halo(w, h, encoder);
        let cells_per_pixel = frame_cells(hole.m) / f64::from(size.width);
        self.rays(renderer, hole, plain, cells_per_pixel, encoder, None);

        // lens.wgsl `LensBleed`, the word of padding last.
        let words = [f64::from(w), f64::from(h), cells_per_pixel / cells_per_texel, 0.0].map(|v| (v as f32).to_bits());
        let uniform = init_buffer(&self.device, "lens.bleed", wgpu::BufferUsages::UNIFORM, &words);
        let group = self.device.create_bind_group(&wgpu::BindGroupDescriptor {
            label: Some("lens.bleed"),
            layout: &self.composite.get_bind_group_layout(0),
            entries: &[
                wgpu::BindGroupEntry { binding: 14, resource: wgpu::BindingResource::TextureView(target) },
                wgpu::BindGroupEntry { binding: 15, resource: wgpu::BindingResource::TextureView(plain) },
                wgpu::BindGroupEntry { binding: 16, resource: wgpu::BindingResource::TextureView(&glow.half_a) },
                wgpu::BindGroupEntry { binding: 17, resource: uniform.as_entire_binding() },
            ],
        });
        let mut pass = encoder.begin_compute_pass(&wgpu::ComputePassDescriptor { label: Some("lens.bleed"), timestamp_writes: stamps(false) });
        pass.set_pipeline(&self.composite);
        pass.set_bind_group(0, &group, &[]);
        pass.dispatch_workgroups(size.width.div_ceil(TILE), size.height.div_ceil(TILE), 1);
    }

    /// Records one pass of `lens_rays` into `target`, a pixel of it spanning `cells_per_pixel` cells.
    fn rays(
        &self,
        renderer: &Renderer,
        hole: &Sink,
        target: &wgpu::TextureView,
        cells_per_pixel: f64,
        encoder: &mut wgpu::CommandEncoder,
        timestamps: Option<wgpu::ComputePassTimestampWrites<'_>>,
    ) {
        let size = target.texture().size();
        let (sin, cos) = EYE.sin_cos();
        // lens.wgsl `LensHole`, the two words of padding last.
        let words = [
            hole.x,
            hole.y,
            hole.vx,
            hole.vy,
            sin,
            cos,
            hole.m,
            drawn_length(hole.m),
            r_acc(G, hole.m, self.c_sb),
            cells_per_pixel,
            0.0,
            0.0,
        ]
        .map(|v| (v as f32).to_bits());
        let uniform = init_buffer(&self.device, "lens.hole", wgpu::BufferUsages::UNIFORM, &words);
        let mut entries: Vec<wgpu::BindGroupEntry<'_>> = renderer
            .lens_bindings()
            .into_iter()
            .map(|(binding, buffer)| wgpu::BindGroupEntry { binding, resource: buffer.as_entire_binding() })
            .collect();
        entries.extend([
            wgpu::BindGroupEntry { binding: 12, resource: self.table.as_entire_binding() },
            wgpu::BindGroupEntry { binding: 13, resource: uniform.as_entire_binding() },
            wgpu::BindGroupEntry { binding: 14, resource: wgpu::BindingResource::TextureView(target) },
        ]);
        let group = self.device.create_bind_group(&wgpu::BindGroupDescriptor {
            label: Some("lens"),
            layout: &self.pipeline.get_bind_group_layout(0),
            entries: &entries,
        });
        let mut pass = encoder.begin_compute_pass(&wgpu::ComputePassDescriptor { label: Some("lens"), timestamp_writes: timestamps });
        pass.set_pipeline(&self.pipeline);
        pass.set_bind_group(0, &group, &[]);
        pass.set_bind_group(1, &self.eos, &[]);
        pass.dispatch_workgroups(size.width.div_ceil(TILE), size.height.div_ceil(TILE), 1);
    }
}
