//! M1-T19a — the side view of a black hole (contract §1.11, G-LENS's picture lines;
//! crates/sr-engine/src/lens.rs, shaders/lens.wgsl) on the physics adapter (R12). The twin of the picture is written out
//! here from §1.11's text, in f64, over M1-T18's paths (`sr_physics::reference::lens`): each pixel within 2 levels of 255
//! but on the edges of what it meets, the black disc's radius, the side that comes toward the eye and its swap, no colour
//! without gas, a frame widened for a heavy hole, and what a draw costs. The worlds are hand-made
//! (`NOT PROVEN (synthetic)` for a star's own disk): the pass is proven.
//!
//! M1-T19b — its bleed (`Lens::render`): graded against a CPU model of Glow's passes written here from §1.11's text, as
//! tests/gpu/glow.rs writes them, run on the picture drawn at one texel a cell; not one level added where no texel of
//! that small picture is bright enough for Glow. The lines above are read before the bleed, on `Lens::render_rays`.

use sr_engine::dump::Sink;
use sr_engine::gpu::Gpu;
use sr_engine::lens::Lens;
use sr_engine::render::{blackbody_lookup, blackbody_table, dimming, Display, Renderer, IMAGE_FORMAT};
use sr_engine::state::{State as GpuState, WorldConfig};
use sr_engine::step::EosGpu;
use sr_physics::calibration::{physics_hash, Calibration};
use sr_physics::eos::Eos;
use sr_physics::observe::translate::TempScale;
use sr_physics::reference::lens::{meetings, shift, Table, EYE};
use sr_physics::registry::{Elements, Physics, N_SPECIES};

/// The picture's size.
const W: usize = 320;
const H: usize = 190;
/// How far a pixel may be from the twin's, in levels of 255.
const LEVELS: f64 = 2.0;
/// bg.space, the sky, and black, the disc.
const SKY: [u8; 4] = [5, 7, 13, 255];
const BLACK: [u8; 4] = [0, 0, 0, 255];
const HAZE: [f64; 3] = [42.0 / 255.0, 53.0 / 255.0, 80.0 / 255.0];

type Image = Vec<[u8; 4]>;

fn lin(c: f64) -> f64 {
    if c <= 0.04045 {
        c / 12.92
    } else {
        ((c + 0.055) / 1.055).powf(2.4)
    }
}

fn enc(c: f64) -> f64 {
    let c = c.clamp(0.0, 1.0);
    if c <= 0.0031308 {
        12.92 * c
    } else {
        1.055 * c.powf(1.0 / 2.4) - 0.055
    }
}

/// §1.11: M_d = 1.5 × m / 7,000 cells.
fn m_d(m: f64) -> f64 {
    1.5 * m / 7000.0
}

/// §1.11: the frame is 50 cells across, and 50 × m / 10,000 for a hole over 10,000 sb.
fn cells_per_pixel(m: f64) -> f64 {
    let across = if m > 10_000.0 { 50.0 * m / 10_000.0 } else { 50.0 };
    across / W as f64
}

/// What a test puts in a cell: Σ, how fast the gas goes round the hole as a share of the circular speed about it
/// (anticlockwise on the screen positive), and T in kelvins.
#[derive(Clone, Copy)]
struct Gas {
    sigma: f64,
    turn: f64,
    kelvin: f64,
}

/// §2.6's r_acc = max(2 cells, 2GM/c_sb²), G = 1.
fn r_acc(physics: &Physics, m: f64) -> f64 {
    let c = physics.get("c_sb").unwrap();
    (2.0 * m / (c * c)).max(2.0)
}

/// √(m r² / (r² + r_acc²)^{3/2}), the circular speed about the hole alone, `r` cells from it.
fn circular(m: f64, r: f64, a: f64) -> f64 {
    (m * r * r / (r * r + a * a).powf(1.5)).sqrt()
}

struct Rig {
    gpu: Gpu,
    renderer: Renderer,
    lens: Lens,
    texture: wgpu::Texture,
    planes: Vec<f32>,
    width: usize,
    height: usize,
    hole: Sink,
    glow_s: f64,
    table: Table,
    blackbody: Vec<[f32; 3]>,
    physics: Physics,
    elements: Elements,
    eos: Eos,
    scale: TempScale,
}

fn picture_texture(device: &wgpu::Device, width: usize, height: usize) -> wgpu::Texture {
    device.create_texture(&wgpu::TextureDescriptor {
        label: Some("lens.picture"),
        size: wgpu::Extent3d { width: width as u32, height: height as u32, depth_or_array_layers: 1 },
        mip_level_count: 1,
        sample_count: 1,
        dimension: wgpu::TextureDimension::D2,
        format: IMAGE_FORMAT,
        usage: wgpu::TextureUsages::STORAGE_BINDING | wgpu::TextureUsages::COPY_SRC,
        view_formats: &[],
    })
}

/// A `width` × `height` world of hydrogen round `hole`: the floor state where `gas` — given a cell's centre from the hole
/// in cells, x right and y down — answers none, else its gas, moving with the hole plus its own turn about it.
fn setup(width: usize, height: usize, hole: Sink, gas: impl Fn(f64, f64) -> Option<Gas>) -> Rig {
    let (physics, elements) = (Physics::shipped().unwrap(), Elements::shipped().unwrap());
    let gpu = super::device();
    let cal = Calibration::test_calibration(&physics_hash().expect("the shipped assets are JSON"));
    let k = |key: &str| physics.get(key).unwrap();
    let anchors = [k("t_floor"), cal.t_eff_sun_sb, k("t_h"), k("t_he"), k("t_c"), k("t_ne"), k("t_o"), k("t_si")];
    let scale = TempScale::new(anchors).unwrap();
    let eos = Eos::from_physics(&physics).unwrap();
    let mut x = [0.0; N_SPECIES];
    x[0] = 1.0;
    let comp = elements.composition(&x);
    let cells = width * height;
    let mut planes = vec![0f32; 14 * cells];
    let a = r_acc(&physics, hole.m);
    for c in 0..cells {
        let d = [(c % width) as f64 + 0.5 - hole.x, (c / width) as f64 + 0.5 - hole.y];
        let (sigma, vel, t) = match gas(d[0], d[1]) {
            Some(g) => {
                let r = d[0].hypot(d[1]).max(0.5);
                let speed = g.turn * circular(hole.m, r, a);
                (g.sigma, [hole.vx + speed * d[1] / r, hole.vy - speed * d[0] / r], scale.to_sb(g.kelvin))
            }
            None => (k("sigma_floor"), [0.0; 2], k("t_floor")),
        };
        let thermal = sigma * (t * comp.inv_mu + eos.eps_cold(sigma, comp.y_e, x[9]));
        let e = thermal + 0.5 * sigma * (vel[0] * vel[0] + vel[1] * vel[1]);
        for (p, v) in [sigma, sigma * vel[0], sigma * vel[1], e].into_iter().chain(x).enumerate() {
            planes[p * cells + c] = v as f32;
        }
    }
    let world = WorldConfig::new(width as u32, height as u32).unwrap();
    let state = GpuState::new(&gpu.device, world).unwrap();
    state.upload(&gpu.queue, &planes).unwrap();
    let eos_gpu = EosGpu::new(&gpu.device, &physics, &elements);
    // The state before is the state itself: the side view draws the current one alone.
    let renderer = Renderer::new(&gpu.device, &state, &state, &eos_gpu, anchors, &elements);
    let table = Table::new();
    let lens = Lens::new(&gpu.device, &eos_gpu, &table, &physics);
    let texture = picture_texture(&gpu.device, W, H);
    let glow_s = Display::default().glow_s;
    Rig { gpu, renderer, lens, texture, planes, width, height, hole, glow_s, table, blackbody: blackbody_table(), physics, elements, eos, scale }
}

/// A pixel of the twin's picture: its levels, and whether it is on an edge.
type Pixel = ([f64; 3], bool);

/// What one ray of the twin sees: its linear RGB, and what it met — whether it fell in with nothing shown, and which of
/// its three meetings showed gas.
struct Seen {
    rgb: [f64; 3],
    met: (bool, [bool; 3]),
}

impl Rig {
    fn set_glow(&mut self, s: f64) {
        self.renderer.set_display(Display { glow_s: s, ..Display::default() });
        self.glow_s = s;
    }

    fn picture(&self) -> Image {
        let mut encoder = self.gpu.device.create_command_encoder(&wgpu::CommandEncoderDescriptor { label: Some("lens") });
        let target = self.texture.create_view(&wgpu::TextureViewDescriptor::default());
        self.lens.render_rays(&self.renderer, &self.hole, &target, &mut encoder, None);
        self.read(&self.texture, encoder)
    }

    /// The side view as the game shows it, its bleed in.
    fn bled(&mut self) -> Image {
        let mut encoder = self.gpu.device.create_command_encoder(&wgpu::CommandEncoderDescriptor { label: Some("lens") });
        let target = self.texture.create_view(&wgpu::TextureViewDescriptor::default());
        self.lens.render(&self.renderer, &self.hole, &target, &mut encoder, None);
        self.read(&self.texture, encoder)
    }

    /// The picture without its bleed at `width` × `height`: the frame's cells across, whatever its pixels.
    fn picture_at(&self, width: usize, height: usize) -> Image {
        let texture = picture_texture(&self.gpu.device, width, height);
        let mut encoder = self.gpu.device.create_command_encoder(&wgpu::CommandEncoderDescriptor { label: Some("lens") });
        let target = texture.create_view(&wgpu::TextureViewDescriptor::default());
        self.lens.render_rays(&self.renderer, &self.hole, &target, &mut encoder, None);
        self.read(&texture, encoder)
    }

    /// Submits `encoder` and reads `texture` back, row by row.
    fn read(&self, texture: &wgpu::Texture, mut encoder: wgpu::CommandEncoder) -> Image {
        let (device, queue) = (&self.gpu.device, &self.gpu.queue);
        let (width, height) = (texture.width(), texture.height());
        let row = (width * 4).next_multiple_of(wgpu::COPY_BYTES_PER_ROW_ALIGNMENT);
        let staging = device.create_buffer(&wgpu::BufferDescriptor {
            label: Some("lens.staging"),
            size: u64::from(row) * u64::from(height),
            usage: wgpu::BufferUsages::MAP_READ | wgpu::BufferUsages::COPY_DST,
            mapped_at_creation: false,
        });
        encoder.copy_texture_to_buffer(
            wgpu::TexelCopyTextureInfo { texture, mip_level: 0, origin: wgpu::Origin3d::ZERO, aspect: wgpu::TextureAspect::All },
            wgpu::TexelCopyBufferInfo {
                buffer: &staging,
                layout: wgpu::TexelCopyBufferLayout { offset: 0, bytes_per_row: Some(row), rows_per_image: Some(height) },
            },
            wgpu::Extent3d { width, height, depth_or_array_layers: 1 },
        );
        queue.submit([encoder.finish()]);
        let (tx, rx) = std::sync::mpsc::channel();
        staging.map_async(wgpu::MapMode::Read, .., move |r| {
            let _ = tx.send(r);
        });
        device.poll(wgpu::PollType::wait_indefinitely()).unwrap();
        rx.recv().unwrap().unwrap();
        let out = {
            let view = staging.get_mapped_range(..).unwrap();
            view.chunks(row as usize).flat_map(|line| line[..width as usize * 4].as_chunks::<4>().0.to_vec()).collect()
        };
        staging.unmap();
        out
    }

    /// The ray of the picture's point (`x`, `y`), in cells from the hole, y up, by §1.11's text.
    fn twin(&self, x: f64, y: f64) -> Seen {
        let (hole, cells) = (self.hole, self.width * self.height);
        let md = m_d(hole.m);
        let ray = meetings(&self.table, x, y, EYE, md);
        let (mut rgb, mut through, mut shown) = ([0.0; 3], 1.0, [false; 3]);
        for (k, met) in ray.met.iter().enumerate() {
            let Some(met) = met else { break };
            let (cx, cy) = ((hole.x + met.at[0]).floor(), (hole.y - met.at[1]).floor());
            if cx < 0.0 || cy < 0.0 || cx >= self.width as f64 || cy >= self.height as f64 {
                continue;
            }
            let c = cy as usize * self.width + cx as usize;
            let v = |p: usize| f64::from(self.planes[p * cells + c]);
            let sigma = v(0);
            if sigma < self.physics.get("sigma_vac").unwrap() {
                continue;
            }
            let species: [f64; N_SPECIES] = std::array::from_fn(|i| v(4 + i));
            let comp = self.elements.composition(&species);
            let vel = [v(1) / sigma, v(2) / sigma];
            let eth = v(3) / sigma - 0.5 * (vel[0] * vel[0] + vel[1] * vel[1]) - self.eos.eps_cold(sigma, comp.y_e, species[9]);
            let t_k = self.scale.to_kelvin((eth / comp.inv_mu).max(self.eos.t_floor()));
            // f: the gas's speed round the hole over the circular speed, at the cell's centre.
            let d = [cx + 0.5 - hole.x, cy + 0.5 - hole.y];
            let r = d[0].hypot(d[1]).max(0.5);
            let speed = (d[1] * (vel[0] - hole.vx) - d[0] * (vel[1] - hole.vy)) / r;
            let f = (speed / circular(hole.m, r, r_acc(&self.physics, hole.m))).clamp(-1.2, 1.2);
            let g = shift(x, met.r, EYE, md, f);
            let t = (g * t_k).max(10.0);
            let tau = 10.0 * self.physics.get("kappa0").unwrap() * (1.0 + species[0]) * sigma;
            let eps = 1.0 - (-tau).exp();
            let l = (1.0 - (-(t / self.glow_s.min(3000.0)).powi(4)).exp()) * dimming(t, self.glow_s) * eps;
            let bb = blackbody_lookup(&self.blackbody, t).map(f64::from);
            let beamed = 0.75 * g.powi(4);
            if shown.iter().all(|s| !s) {
                let haze = ((sigma.log10() + 8.0) / 8.0).clamp(0.0, 1.0) * 0.6;
                rgb = std::array::from_fn(|i| lin((bb[i] * l + HAZE[i] * haze * (1.0 - l)).clamp(0.0, 1.0)) * (1.0 + l * (beamed - 1.0)));
            } else {
                for i in 0..3 {
                    rgb[i] += through * lin(bb[i]) * l * beamed;
                }
            }
            through *= 1.0 - eps;
            shown[k] = true;
        }
        let nothing = shown.iter().all(|s| !s);
        if nothing && !ray.fell {
            rgb = std::array::from_fn(|i| lin(f64::from(SKY[i]) / 255.0));
        }
        Seen { rgb, met: (nothing && ray.fell, shown) }
    }

    /// The twin's ray through the point (`u`, `v`) of the picture, in pixels from its upper left corner.
    fn twin_at(&self, u: f64, v: f64) -> Seen {
        let cpp = cells_per_pixel(self.hole.m);
        self.twin((u - W as f64 / 2.0) * cpp, -(v - H as f64 / 2.0) * cpp)
    }

    /// The twin's pixel: its levels (unrounded), and whether it lies on an edge of what it meets — a ray of a 5 × 5 grid
    /// over the pixel, corners included, meets something else than the others.
    fn twin_pixel(&self, px: usize, py: usize) -> Pixel {
        let mut sum = [0.0; 3];
        for (i, j) in [(0, 0), (1, 0), (0, 1), (1, 1)] {
            let seen = self.twin_at(px as f64 + 0.25 + 0.5 * f64::from(i), py as f64 + 0.25 + 0.5 * f64::from(j));
            for (into, c) in sum.iter_mut().zip(seen.rgb) {
                *into += c / 4.0;
            }
        }
        let first = self.twin_at(px as f64, py as f64).met;
        let edge = (0..25).any(|n| self.twin_at(px as f64 + f64::from(n % 5) / 4.0, py as f64 + f64::from(n / 5) / 4.0).met != first);
        (sum.map(|c| 255.0 * enc(c)), edge)
    }

    /// Every pixel of the twin's picture, row by row, the rows shared out over the processor's threads.
    fn twin_picture(&self) -> Vec<Pixel> {
        let threads = std::thread::available_parallelism().map_or(1, usize::from);
        std::thread::scope(|scope| {
            let bands: Vec<_> = (0..H)
                .step_by(H.div_ceil(threads))
                .map(|top| scope.spawn(move || (top..H.min(top + H.div_ceil(threads))).flat_map(|y| (0..W).map(move |x| self.twin_pixel(x, y))).collect::<Vec<_>>()))
                .collect();
            bands.into_iter().flat_map(|band| band.join().expect("the twin's thread")).collect()
        })
    }
}

fn still(x: f64, y: f64, m: f64) -> Sink {
    Sink { x, y, vx: 0.0, vy: 0.0, m }
}

/// A disk of gas from 4 to 60 cells round the hole, turning at `turn`.
fn disk(sigma: f64, turn: f64, kelvin: f64) -> impl Fn(f64, f64) -> Option<Gas> {
    move |x, y| (4.0..60.0).contains(&x.hypot(y)).then_some(Gas { sigma, turn, kelvin })
}

#[test]
fn the_picture_is_the_twins_within_two_levels() {
    // A wide world, a moving hole off its middle and off the cell corners; rings turning both ways and past ±1.2, a gap
    // of hot gas under Σ_vac, a dense ring, and a temperature that changes with the distance and the angle.
    let hole = Sink { x: 58.3, y: 30.6, vx: 3.0, vy: -2.0, m: 7000.0 };
    let mut rig = setup(128, 64, hole, |x, y| {
        let r = x.hypot(y);
        let kelvin = 3500.0 + 90.0 * r + 1200.0 * (3.0 * y.atan2(x)).sin();
        match r {
            _ if r < 4.0 => None,
            _ if r < 14.0 => Some(Gas { sigma: 0.02, turn: 0.8, kelvin }),
            _ if r < 17.0 => Some(Gas { sigma: 5e-7, turn: 0.8, kelvin: 1e6 }),
            _ if r < 22.0 => Some(Gas { sigma: 1.0, turn: -0.6, kelvin }),
            _ => Some(Gas { sigma: 0.01, turn: 1.7, kelvin }),
        }
    });
    for s in [3000.0, 8000.0] {
        rig.set_glow(s);
        let (got, twin) = (rig.picture(), rig.twin_picture());
        let (mut compared, mut lit, mut worst) = (0, 0, (0.0, 0, [0.0; 3]));
        for p in 0..W * H {
            let (want, edge) = twin[p];
            if edge {
                continue;
            }
            compared += 1;
            lit += usize::from(got[p] != SKY && got[p] != BLACK);
            let d = (0..3).map(|k| (f64::from(got[p][k]) - want[k]).abs()).fold(0.0, f64::max);
            if d > worst.0 {
                worst = (d, p, want);
            }
        }
        let (d, p, want) = worst;
        println!("S = {s} K: {compared} pixels off the edges, {lit} of them on gas, worst {d:.3} levels");
        assert!(d <= LEVELS, "S = {s} K: pixel ({}, {}) is off by {d:.3} levels: got {:?}, twin {want:.2?}", p % W, p / W, got[p]);
        // The edges are lines, not areas: most of the picture is compared, and much of it shows gas.
        assert!(compared > W * H * 8 / 10, "only {compared} pixels off the edges");
        assert!(lit > W * H / 3, "only {lit} compared pixels show gas");
    }
}

/// How much of a pixel the black disc covers, read from its blue channel against the sky's (averaged in linear RGB).
fn covered(pixel: [u8; 4]) -> f64 {
    1.0 - (lin(f64::from(pixel[2]) / 255.0) / lin(f64::from(SKY[2]) / 255.0)).min(1.0)
}

/// The black disc's radius in pixels, of a picture with no gas: from its area, then from its centre to the right, the
/// left, up and down.
fn radii(picture: &Image) -> [f64; 5] {
    let area: f64 = picture.iter().map(|&p| covered(p)).sum();
    let row = |xs: std::ops::Range<usize>| xs.map(|x| covered(picture[H / 2 * W + x])).sum();
    let column = |ys: std::ops::Range<usize>| ys.map(|y| covered(picture[y * W + W / 2])).sum();
    [(area / std::f64::consts::PI).sqrt(), row(W / 2..W), row(0..W / 2), column(0..H / 2), column(H / 2..H)]
}

/// Draws `m`'s disc over an empty world: its radius 3√3 M_d within a pixel, each way.
fn assert_disc(m: f64) {
    let picture = setup(64, 64, still(32.0, 32.0, m), |_, _| None).picture();
    let want = 3.0 * 3.0_f64.sqrt() * m_d(m) / cells_per_pixel(m);
    let got = radii(&picture);
    println!("m = {m} sb: 3√3 M_d is {want:.2} px, the disc reads {got:.2?} px");
    for r in got {
        assert!((r - want).abs() < 1.0, "m = {m} sb: the disc's radius reads {got:?} px, 3√3 M_d is {want:.2} px");
    }
}

#[test]
fn the_black_disc_is_three_root_three_m_d_in_radius() {
    assert_disc(7000.0);
}

#[test]
fn a_heavy_hole_widens_the_frame() {
    // Over 10,000 sb the frame grows with the mass; under it the frame stays 50 cells and the disc shrinks.
    for m in [40_000.0, 5000.0] {
        assert_disc(m);
    }
}

#[test]
fn the_side_that_comes_toward_the_eye_is_the_brighter_and_swaps() {
    // The hole at a corner of four cells, so the two turns are each other's mirror image.
    let picture = |turn: f64| setup(128, 128, still(64.0, 64.0, 7000.0), disk(0.02, turn, 5000.0)).picture();
    let (with, against) = (picture(0.8), picture(-0.8));
    let halves = |p: &Image| {
        let mut sum = [0.0; 2];
        for (i, c) in p.iter().enumerate() {
            sum[usize::from(i % W >= W / 2)] += (0..3).map(|k| lin(f64::from(c[k]) / 255.0)).sum::<f64>();
        }
        sum
    };
    let ([left, right], [other_left, other_right]) = (halves(&with), halves(&against));
    println!("anticlockwise: left {left:.0}, right {right:.0}; clockwise: left {other_left:.0}, right {other_right:.0}");
    // Anticlockwise on the screen, the gas at the left goes down it, toward the eye.
    assert!(left > 1.5 * right, "anticlockwise: left {left:.0} is not the brighter, right {right:.0}");
    assert!(other_right > 1.5 * other_left, "clockwise: right {other_right:.0} is not the brighter, left {other_left:.0}");
    let worst = (0..W * H)
        .flat_map(|p| (0..3).map(move |k| (p, k)))
        .map(|(p, k)| with[p][k].abs_diff(against[p / W * W + (W - 1 - p % W)][k]))
        .max()
        .unwrap();
    assert!(worst <= 1, "the turn swapped is not the mirror image: {worst} levels apart");
}

#[test]
fn no_gas_adds_no_colour() {
    // Hot gas turning fast everywhere, but under Σ_vac: the picture is the black disc on the sky's colour.
    let rig = setup(128, 128, still(64.0, 64.0, 7000.0), disk(5e-7, 1.0, 1e7));
    let picture = rig.picture();
    let radius = 3.0 * 3.0_f64.sqrt() * m_d(7000.0) / cells_per_pixel(7000.0);
    let (mut sky, mut black) = (0, 0);
    for (p, &c) in picture.iter().enumerate() {
        let d = ((p % W) as f64 + 0.5 - W as f64 / 2.0).hypot((p / W) as f64 + 0.5 - H as f64 / 2.0);
        sky += usize::from(c == SKY);
        black += usize::from(c == BLACK);
        let between = (0..3).all(|k| c[k] <= SKY[k]) && (d - radius).abs() < 2.0;
        assert!(c == SKY || c == BLACK || between, "pixel ({}, {}) has a colour of its own: {c:?}", p % W, p / W);
        assert!(c == BLACK || d > radius - 2.0, "pixel ({}, {}) inside the disc is not black: {c:?}", p % W, p / W);
    }
    assert!(black > 7000 && sky > 50_000, "{black} black pixels, {sky} of the sky");
}

/// Glow's bright pass and two blurs (M0 §1.11) on `small`, `w` × `h`, in f64: at half resolution the mean of a 2 × 2
/// block (past the edge counting as zero), each texel kept when its brightest channel is over 0.8, then a 9-tap Gaussian
/// of σ = 3 half-resolution texels each way, its weights normalised, zero outside. The halo and its size.
fn glow_halo(small: &Image, w: usize, h: usize) -> (Vec<[f64; 3]>, usize, usize) {
    let (hw, hh) = (w.div_ceil(2), h.div_ceil(2));
    let mut half = vec![[0.0; 3]; hw * hh];
    for y in 0..h {
        for x in 0..w {
            let c: [f64; 3] = std::array::from_fn(|k| f64::from(small[y * w + x][k]) / 255.0);
            if c.iter().copied().fold(0.0, f64::max) > 0.8 {
                for (into, v) in half[(y / 2) * hw + x / 2].iter_mut().zip(c) {
                    *into += v / 4.0;
                }
            }
        }
    }
    let tap = |k: i64| (-((k * k) as f64) / 18.0).exp();
    let norm: f64 = (-4..=4).map(tap).sum();
    for (dx, dy) in [(1, 0), (0, 1)] {
        half = (0..hw * hh)
            .map(|p| {
                let mut sum = [0.0; 3];
                for k in -4..=4_i64 {
                    let (x, y) = ((p % hw) as i64 + k * dx, (p / hw) as i64 + k * dy);
                    if (0..hw as i64).contains(&x) && (0..hh as i64).contains(&y) {
                        for (into, v) in sum.iter_mut().zip(half[y as usize * hw + x as usize]) {
                            *into += tap(k) / norm * v;
                        }
                    }
                }
                sum
            })
            .collect();
    }
    (half, hw, hh)
}

/// The model's picture, in levels: `full` plus 0.6 of the halo of `small` (the same frame at one texel a cell, both with
/// the hole in their middle), upsampled bilinearly and clamped at its edges.
fn bled_model(full: &Image, small: &Image, (w, h): (usize, usize), cells_per_pixel: f64) -> Vec<[f64; 3]> {
    let (half, hw, hh) = glow_halo(small, w, h);
    let at = |x: i64, y: i64| half[y.clamp(0, hh as i64 - 1) as usize * hw + x.clamp(0, hw as i64 - 1) as usize];
    (0..W * H)
        .map(|p| {
            let sx = ((p % W) as f64 + 0.5 - W as f64 / 2.0) * cells_per_pixel + w as f64 / 2.0;
            let sy = ((p / W) as f64 + 0.5 - H as f64 / 2.0) * cells_per_pixel + h as f64 / 2.0;
            let (fx, fy) = (sx / 2.0 - 0.5, sy / 2.0 - 0.5);
            let (x0, y0) = (fx.floor(), fy.floor());
            let (tx, ty) = (fx - x0, fy - y0);
            let (x0, y0) = (x0 as i64, y0 as i64);
            std::array::from_fn(|k| {
                let top = at(x0, y0)[k] * (1.0 - tx) + at(x0 + 1, y0)[k] * tx;
                let bottom = at(x0, y0 + 1)[k] * (1.0 - tx) + at(x0 + 1, y0 + 1)[k] * tx;
                (f64::from(full[p][k]) + 255.0 * 0.6 * (top * (1.0 - ty) + bottom * ty)).min(255.0)
            })
        })
        .collect()
}

/// The brightest channel of any texel of `image`, of 255: what Glow's bright pass tests.
fn brightest(image: &Image) -> u8 {
    image.iter().flat_map(|c| c[..3].iter().copied()).max().unwrap()
}

#[test]
fn the_bleed_is_glows_at_one_texel_a_cell_and_nothing_where_nothing_is_bright() {
    // Bright gas: a hot disk, at the frame of 50 cells (a small picture of 50 × 30) and at a heavy hole's of 200
    // (200 × 119, an odd height), the hole off the cell corners.
    for (m, small, outer) in [(7000.0, (50, 30), 22.0), (40_000.0, (200, 119), 60.0)] {
        let mut rig = setup(128, 128, still(64.3, 63.8, m), |x, y| {
            (4.0..outer).contains(&x.hypot(y)).then_some(Gas { sigma: 1.0, turn: 0.8, kelvin: 10_000.0 })
        });
        let (got, full, coarse) = (rig.bled(), rig.picture(), rig.picture_at(small.0, small.1));
        let want = bled_model(&full, &coarse, small, cells_per_pixel(m));
        let (mut worst, mut added) = ((0.0, 0), 0);
        for p in 0..W * H {
            for k in 0..3 {
                let d = (f64::from(got[p][k]) - want[p][k]).abs();
                if d > worst.0 {
                    worst = (d, p);
                }
                added = added.max(got[p][k].saturating_sub(full[p][k]));
            }
        }
        let (d, p) = worst;
        println!("m = {m} sb: the bleed adds up to {added} levels, worst {d:.3} levels from the model");
        assert!(d <= 1.0, "m = {m} sb: pixel ({}, {}) is off by {d:.3} levels: got {:?}, model {:.2?}", p % W, p / W, got[p], want[p]);
        assert!(added > 40, "m = {m} sb: the bleed adds {added} levels at most: nothing to grade");
    }
    // Gas with no part bright enough for Glow, and no gas at all: the picture without its bleed, byte for byte.
    for (name, sigma, kelvin) in [("dim gas", 0.05, 2500.0), ("no gas", 5e-7, 1e7)] {
        let mut rig = setup(128, 128, still(64.3, 63.8, 7000.0), disk(sigma, 0.3, kelvin));
        let (got, full, coarse) = (rig.bled(), rig.picture(), rig.picture_at(50, 30));
        let (top, shown) = (brightest(&coarse), full.iter().filter(|&&c| c != SKY && c != BLACK).count());
        println!("{name}: the small picture's brightest channel is {top} of 255, {shown} pixels neither sky nor black");
        assert!(f64::from(top) <= 0.8 * 255.0, "{name}: {top} of 255 is bright enough for Glow");
        assert!(name == "no gas" || shown > W * H / 4, "{name}: only {shown} pixels show gas");
        let differ = got.iter().zip(&full).filter(|(a, b)| a != b).count();
        assert!(differ == 0, "{name}: the bleed changed {differ} pixels");
    }
}

#[test]
fn the_cost() {
    // The most a picture can read: thin gas over a large world, so every ray goes on to all its meetings.
    let mut rig = setup(512, 512, still(256.0, 256.0, 7000.0), |_, _| Some(Gas { sigma: 0.005, turn: 0.8, kelvin: 8000.0 }));
    let (device, queue) = (&rig.gpu.device, &rig.gpu.queue);
    assert!(device.features().contains(wgpu::Features::TIMESTAMP_QUERY), "{}: no timestamp-query", rig.gpu.info.name);
    let queries = device.create_query_set(&wgpu::QuerySetDescriptor { label: Some("lens.cost"), ty: wgpu::QueryType::Timestamp, count: 2 });
    let buffer = |usage| device.create_buffer(&wgpu::BufferDescriptor { label: Some("lens.cost"), size: 16, usage, mapped_at_creation: false });
    let resolved = buffer(wgpu::BufferUsages::QUERY_RESOLVE | wgpu::BufferUsages::COPY_SRC);
    let staging = buffer(wgpu::BufferUsages::MAP_READ | wgpu::BufferUsages::COPY_DST);
    let target = rig.texture.create_view(&wgpu::TextureViewDescriptor::default());
    let mut ms: Vec<f64> = (0..200)
        .map(|_| {
            let mut encoder = device.create_command_encoder(&wgpu::CommandEncoderDescriptor { label: Some("lens.cost") });
            rig.lens.render(&rig.renderer, &rig.hole, &target, &mut encoder, Some(&queries));
            encoder.resolve_query_set(&queries, 0..2, &resolved, 0);
            encoder.copy_buffer_to_buffer(&resolved, 0, &staging, 0, 16);
            queue.submit([encoder.finish()]);
            let (tx, rx) = std::sync::mpsc::channel();
            staging.map_async(wgpu::MapMode::Read, .., move |r| {
                let _ = tx.send(r);
            });
            device.poll(wgpu::PollType::wait_indefinitely()).unwrap();
            rx.recv().unwrap().unwrap();
            let ticks: Vec<u64> = staging.get_mapped_range(..).unwrap().as_chunks::<8>().0.iter().map(|b| u64::from_le_bytes(*b)).collect();
            staging.unmap();
            (ticks[1] - ticks[0]) as f64 * f64::from(queue.get_timestamp_period()) / 1e6
        })
        .collect();
    ms.sort_by(f64::total_cmp);
    let median = 0.5 * (ms[99] + ms[100]);
    println!("the side view with its bleed at {W} × {H}: median {median:.3} ms of 200 draws ({:.3} to {:.3}) on {}", ms[0], ms[199], rig.gpu.info.name);
    assert!(median > 0.0 && median < 1.0, "R25: a draw costs {median:.3} ms on {}, the limit is 1 ms", rig.gpu.info.name);
}
