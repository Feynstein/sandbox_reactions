//! P0 edits (m0_contrat.md §1.3.2, §1.12, §2.9, §3.1; M0-T76), on shaders/edit.wgsl: the player's tools — paint, erase,
//! heat, cool, drop a preset, clear the world — queued by [`Step::queue_edit`] and applied at the next step's P0.
//!
//! Three dispatches (five with M0-D109's two around `edit_cells`, below), all before the box's own re-fit ([`super::boxfit`]) in P0: `edit_gate` (one invocation) sizes
//! `edit_cells` from the queue's count through the box's gate buffer — nothing when no edit is queued — and sets the box's
//! edit flag when a paint or a drop lands outside the active box; `edit_cells` walks the queue in order, one invocation
//! per cell; `edit_finish` empties it and, for a Clear, removes the sinks. The two single-invocation dispatches take the
//! latch's fixed size, `edit_cells` the gate the latch already zeroes, so a frame's latch reaches P0 as it reaches every
//! pass (§1.8.5). Each edit is booked in §2.9's terms into the booking's P0 buffers (state.rs): mass painted, erased,
//! preset_dropped, cleared; energy `tools.*` — the E plane's stored change, so the ledger balances to the bit. A Clear also
//! empties the hold's mask (state.rs `State::held`, §2.7 [M0-TG2]); the other edits leave it to P8. A step whose
//! queue holds a paint or a drop records Δt's re-reduction after the box's re-fit ([`super::dt`], §0.5 [M0-D110]), so it
//! steps on the bound of the gas it added.
//!
//! The edit's potential energy (§2.9 [M0-D109]): `edit_gate` sets a flag on a step whose queue paints, erases, drops or
//! clears, and `edit_sigma_before` and `edit_sigma_delta`, around `edit_cells` and sized as it is, leave each cell's stored
//! ΔΣ in a plane; [`Step::with_edits`] adds P2's edit chain ([`super::grav::Gravity::edit_potential`]) on them, which
//! books `energy.edit_potential` on that step.
//!
//! The queue lives on the GPU; the CPU keeps the records queued since the last step so that a second edit before a step
//! joins the first ([`Step::queue_edit`]). At most [`MAX_EDITS`] records, and preset clouds of at most [`PATCH_CELLS`] cells
//! between them, wait for one step; one more is [`EditError::QueueFull`].
//!
//! Edits with no step (§0.5 [M0-D255], the paused clock's): [`Step::apply_edits`] records the queued records' P0 alone —
//! the dispatches a step's P0 records, its box re-fit and Δt's re-reduction, then P2 with its edit chain, which books
//! `energy.edit_potential` on the state the edits left — and empties the queue; the step count, the Δt record's count and
//! sim time, and every other pass are untouched. Refused while a frame is unread or a step's P5 is carried over, so the
//! edits never land inside a step; [`Step::end_carried_step`] ends a carried step first — one begun before the pause, its
//! Δt already in sim time (P1) — with no new step. The state the edits left reaches the star readout through
//! [`Step::encode_edit_frame`], a frame with no step recorded after them (§0.5 [M0-D261]).
//!
//! Not built by [`Step::new`] and its siblings: [`Step::with_edits`] adds P0's dispatches to a built step, so the steps of
//! the other scopes keep their pass lists.

use sr_physics::registry::{Elements, Physics, N_SPECIES};

use super::boxfit::BoxFit;
use super::latch::FramePlan;
use super::{compute_pipeline, init_buffer, record_dispatches, with_eos, Dispatch, EosGpu, Pass, Size, Step};
use crate::scene::{self, CloudError};
use crate::state::{Booking, State, WorldConfig, BOOK_GROUPS, TERMS};

/// The edits one step applies at most.
pub const MAX_EDITS: usize = 8;
/// Words of one queued record (edit.wgsl `REC`) and of the queue's head.
const RECORD_WORDS: usize = 24;
const HEAD_WORDS: usize = 4;
/// The brush radii the tools take (§4.4).
pub const RADIUS: std::ops::RangeInclusive<u32> = 1..=40;
/// The patch arena: the cells of the preset clouds queued for one step — one cloud at the largest radius (§2.10).
pub const PATCH_CELLS: u32 = 300 * 300;

/// One player edit (§3.1). Cells are (x, y) in the world (§2.12.4).
#[derive(Clone, Debug, PartialEq)]
pub enum Edit {
    /// ΔΣ = `paint_sigma` of species `species` (§1.5's id) at `paint_t`, at rest, in the disk of `radius` cells — per 1/60 s
    /// held ([`Step::queue_held`]); Heat and Cool likewise.
    Paint { cell: [u32; 2], radius: u32, species: usize },
    Erase { cell: [u32; 2], radius: u32 },
    Heat { cell: [u32; 2], radius: u32 },
    Cool { cell: [u32; 2], radius: u32 },
    /// A preset cloud ready to write ([`Edit::drop_preset`]).
    DropPreset(scene::Cloud),
    /// Every cell to the floor state, the sinks removed; the caller restarts its ledger ([`Edit::restarts_ledger`]).
    Clear,
}

/// Why an edit was not queued.
#[derive(Clone, Debug, PartialEq, Eq)]
pub enum EditError {
    /// A preset whose cloud would reach past the world's edge: the app shows `presets.no_room` (§4.5).
    NoRoom,
    /// A cell outside the world, a radius outside 1–40, a species outside the registry, an unknown preset or a bad mass.
    Invalid(String),
    /// [`MAX_EDITS`] edits (or the patch arena) already wait for the next step or [`Step::apply_edits`].
    QueueFull,
    /// The step was built without [`Step::with_edits`].
    NotBuilt,
}

impl EditError {
    /// The §4.5 string key the app shows for this refusal, where it has one.
    pub fn message_key(&self) -> Option<&'static str> {
        matches!(self, EditError::NoRoom).then_some("presets.no_room")
    }
}

impl std::fmt::Display for EditError {
    fn fmt(&self, f: &mut std::fmt::Formatter<'_>) -> std::fmt::Result {
        match self {
            EditError::NoRoom => write!(f, "not enough room for this star"),
            EditError::Invalid(why) => write!(f, "edit refused: {why}"),
            EditError::QueueFull => write!(f, "edit refused: {MAX_EDITS} edits already wait for the next step"),
            EditError::NotBuilt => write!(f, "edit refused: the step was built without edits"),
        }
    }
}

impl std::error::Error for EditError {}

/// The squared distance from the cell at offset `p` to the segment from offset 0 to `ab` (in cells, f64): edit.wgsl's
/// `swept_d2` (§0.5 [M0-D277]) — the distance to the start where the segment is a point.
fn swept_d2(p: [f64; 2], ab: [f64; 2]) -> f64 {
    let len2 = ab[0] * ab[0] + ab[1] * ab[1];
    let t = if len2 == 0.0 { 0.0 } else { ((p[0] * ab[0] + p[1] * ab[1]) / len2).clamp(0.0, 1.0) };
    let q = [p[0] - t * ab[0], p[1] - t * ab[1]];
    q[0] * q[0] + q[1] * q[1]
}

/// The share of a Paint's ΔΣ a cell at squared distance `d2` from the brush's centre — or from its stroke's segment — takes
/// at radius `r` (§0.5 [M0-D270]), edit.wgsl's `paint_edge`: 0 outside the disk (d² > r²), else clamp((r + ½ − d)/w, 0, 1),
/// w = min(3, (r + 1)/2).
pub fn paint_edge(d2: f64, r: u32) -> f64 {
    let r = f64::from(r);
    if d2 > r * r {
        return 0.0;
    }
    ((r + 0.5 - d2.sqrt()) / (0.5 * (r + 1.0)).min(3.0)).clamp(0.0, 1.0)
}

/// How much of a frame's share each cell of a stroke takes (§0.5 [M0-D277]): the disk of radius `r` swept from `from` to `to`
/// covers more cells than the still disk, and the frame's share is spread over them — the still disk's weight over the
/// capsule's, each cell weighing its [`paint_edge`] for a Paint (`paint` true) and 1 for Heat and Cool, the world's edges
/// ignored. So a Paint stroke's total ΔΣ is the still press's, and Heat's dose summed over the cells the still disk's. 1 for a
/// still frame.
pub fn stroke_spread(paint: bool, r: u32, from: [u32; 2], to: [u32; 2]) -> f64 {
    let weight = |d2: f64| if paint { paint_edge(d2, r) } else { f64::from(u8::from(d2 <= f64::from(r * r))) };
    let ab = [i64::from(to[0]) - i64::from(from[0]), i64::from(to[1]) - i64::from(from[1])];
    let sum = |ab: [i64; 2]| -> f64 {
        let ri = i64::from(r);
        let (x0, x1) = (ab[0].min(0) - ri, ab[0].max(0) + ri);
        let (y0, y1) = (ab[1].min(0) - ri, ab[1].max(0) + ri);
        let abf = [ab[0] as f64, ab[1] as f64];
        (y0..=y1).flat_map(|y| (x0..=x1).map(move |x| [x as f64, y as f64])).map(|p| weight(swept_d2(p, abf))).sum()
    };
    if ab == [0, 0] {
        return 1.0;
    }
    sum([0, 0]) / sum(ab)
}

impl Edit {
    /// The preset `preset` at mass `mass` (sandbox units, §2.10: the app's choice, not this module's) centred on `cell`, or
    /// [`EditError::NoRoom`] when any of its cells would fall outside the world (§1.12).
    pub fn drop_preset(
        preset: &str,
        mass: f64,
        cell: [u32; 2],
        world: WorldConfig,
        physics: &Physics,
        elements: &Elements,
    ) -> Result<Edit, EditError> {
        let centre = [f64::from(cell[0]) + 0.5, f64::from(cell[1]) + 0.5];
        match scene::preset_cloud(preset, mass, centre, world, physics, elements) {
            Ok(cloud) => Ok(Edit::DropPreset(cloud)),
            Err(CloudError::NoRoom) => Err(EditError::NoRoom),
            Err(CloudError::Invalid(why)) => Err(EditError::Invalid(why)),
        }
    }

    /// [`Edit::drop_preset`]'s cloud turning about its own centre at β = `share` (m1_contrat.md §1.9), from 0 to 1: the gas
    /// lands with its velocity, its momentum and ½ Σ Ω² r² added to what it lands on. A share of 0 is [`Edit::drop_preset`].
    pub fn drop_preset_spinning(
        preset: &str,
        mass: f64,
        share: f64,
        cell: [u32; 2],
        world: WorldConfig,
        physics: &Physics,
        elements: &Elements,
    ) -> Result<Edit, EditError> {
        if !(0.0..=1.0).contains(&share) {
            return Err(EditError::Invalid(format!("the spin must be a number from 0 to 1, got {share}")));
        }
        let mut edit = Edit::drop_preset(preset, mass, cell, world, physics, elements)?;
        if let Edit::DropPreset(cloud) = &mut edit {
            cloud.omega = scene::spin_rate(mass, share) as f32;
        }
        Ok(edit)
    }

    /// Whether the ledger restarts with this edit (§1.12: Clear world).
    pub fn restarts_ledger(&self) -> bool {
        matches!(self, Edit::Clear)
    }
}

/// The records queued since the step that last ran, and where the patches stand.
#[derive(Default)]
struct Pending {
    /// The CPU step count the records were queued at: a step recorded since has applied them.
    at_step: u64,
    records: Vec<[u32; RECORD_WORDS]>,
    patch_cells: u32,
}

/// P0's queue, patch arena and dispatches.
pub struct Edits {
    world: WorldConfig,
    queue: wgpu::Buffer,
    patch: wgpu::Buffer,
    /// P2's edit chain's gate (word 0: this step's queue moves mass) and each cell's ΔΣ of this step's edits.
    moved: wgpu::Buffer,
    delta: wgpu::Buffer,
    pending: std::cell::RefCell<Pending>,
    pub(super) dispatches: Vec<Dispatch>,
}

impl Edits {
    #[allow(clippy::too_many_arguments)]
    pub(super) fn new(
        device: &wgpu::Device,
        state: &State,
        booking: &Booking,
        eos: &EosGpu,
        physics: &Physics,
        boxfit: &BoxFit,
        sinks: Option<&wgpu::Buffer>,
    ) -> Edits {
        let world = state.world();
        let module = device.create_shader_module(wgpu::ShaderModuleDescriptor {
            label: Some("edit.wgsl"),
            source: wgpu::ShaderSource::Wgsl(with_eos(include_str!("../../shaders/edit.wgsl")).into()),
        });
        let storage = wgpu::BufferUsages::STORAGE;
        let queue = init_buffer(
            device,
            "edit.queue",
            storage | wgpu::BufferUsages::COPY_DST | wgpu::BufferUsages::COPY_SRC,
            &[0; HEAD_WORDS + MAX_EDITS * RECORD_WORDS],
        );
        let patch_cells = PATCH_CELLS.min(world.cells() as u32);
        let patch = device.create_buffer(&wgpu::BufferDescriptor {
            label: Some("edit.patch"),
            size: u64::from(patch_cells) * 4,
            usage: storage | wgpu::BufferUsages::COPY_DST,
            mapped_at_creation: false,
        });
        let moved = init_buffer(device, "edit.moved", storage | wgpu::BufferUsages::UNIFORM, &[0u32; 4]);
        let delta = device.create_buffer(&wgpu::BufferDescriptor {
            label: Some("edit.delta"),
            size: world.cells() as u64 * 4,
            usage: storage,
            mapped_at_creation: false,
        });
        let get = |k: &str| physics.get(k).unwrap_or_else(|| panic!("physics.json key {k}")) as f32;
        let params = init_buffer(
            device,
            "edit.params",
            wgpu::BufferUsages::UNIFORM,
            &["paint_sigma", "paint_t", "heat_factor", "cool_factor"].map(|k| get(k).to_bits()),
        );
        let no_sinks = sinks.is_none().then(|| init_buffer(device, "edit.no_sinks", storage, &[0; 2]));
        let sinks = sinks.or(no_sinks.as_ref()).expect("the sinks' buffer or its stand-in");
        let book = |writer_term: &str| {
            let g = BOOK_GROUPS
                .iter()
                .position(|g| TERMS[g.terms.start].name == writer_term && TERMS[g.terms.start].writer == Pass::Edits)
                .expect("a booking buffer written by P0");
            booking.group(g)
        };
        let (book_mass, book_energy) = (book("mass.painted"), book("energy.tools.painted"));

        let entry = |binding: u32| -> wgpu::BindingResource<'_> {
            match binding {
                0 => state.dims().as_entire_binding(),
                1 => state.group(1).as_entire_binding(),
                2 => state.group(2).as_entire_binding(),
                3 => state.group(0).as_entire_binding(),
                4 => book_mass.as_entire_binding(),
                5 => book_energy.as_entire_binding(),
                6 => queue.as_entire_binding(),
                7 => patch.as_entire_binding(),
                8 => params.as_entire_binding(),
                9 => boxfit.gate().as_entire_binding(),
                10 => boxfit.edit_flag().as_entire_binding(),
                11 => boxfit.active().as_entire_binding(),
                13 => wgpu::BindingResource::TextureView(state.held()),
                14 => moved.as_entire_binding(),
                15 => delta.as_entire_binding(),
                _ => sinks.as_entire_binding(),
            }
        };
        let dispatch = |label: &'static str, bindings: &[u32], size: Size, with_eos_group: bool| {
            let pipeline = compute_pipeline(device, &module, label);
            let entries: Vec<wgpu::BindGroupEntry> =
                bindings.iter().map(|&b| wgpu::BindGroupEntry { binding: b, resource: entry(b) }).collect();
            let mut bind_groups = vec![device.create_bind_group(&wgpu::BindGroupDescriptor {
                label: Some(label),
                layout: &pipeline.get_bind_group_layout(0),
                entries: &entries,
            })];
            if with_eos_group {
                bind_groups.push(eos.bind_group(device, &pipeline));
            }
            Dispatch { label, pipeline, bind_groups, size }
        };
        let one = || Size::Fixed([1, 1, 1]);
        let dispatches = vec![
            dispatch("edit_gate", &[0, 6, 9, 10, 11, 14], one(), false),
            dispatch("edit_sigma_before", &[0, 3, 15], Size::Indirect(boxfit.gate().clone(), 0), false),
            dispatch("edit_cells", &[0, 1, 2, 3, 4, 5, 6, 7, 8, 13], Size::Indirect(boxfit.gate().clone(), 0), true),
            dispatch("edit_sigma_delta", &[0, 3, 15], Size::Indirect(boxfit.gate().clone(), 0), false),
            dispatch("edit_finish", &[6, 12], one(), false),
        ];
        Edits { world, queue, patch, moved, delta, pending: Default::default(), dispatches }
    }
}

impl Edits {
    /// Whether step `step`'s P0 applies a paint or a preset drop (kinds 1 and 5): that step re-makes its Δt after them
    /// (§0.5 [M0-D110]).
    pub(super) fn deposits_at(&self, step: u64) -> bool {
        let pending = self.pending.borrow();
        pending.at_step == step && pending.records.iter().any(|r| matches!(r[0], 1 | 5))
    }
}

impl Step {
    /// This step with P0's edit pass: [`Step::queue_edit`] works from here on. Built on the step's own box, booking and
    /// sinks (the Clear removes them). With P2, its edit chain joins P2's list ([`super::grav::Gravity::edit_potential`],
    /// §2.9 [M0-D109]): the solve before φ's rows, the first half of the booking after `grav_gradient`, the second last —
    /// after `grav_sinks` in a step with P3. Every other pass's list is untouched.
    pub fn with_edits(mut self, device: &wgpu::Device, state: &State, booking: &Booking, eos: &EosGpu, physics: &Physics) -> Step {
        let mut edits = Edits::new(device, state, booking, eos, physics, &self.boxfit, self.sinks.as_ref().map(|s| s.state_buffer()));
        self.passes[Pass::Edits as usize] = std::mem::take(&mut edits.dispatches);
        if let Some(gravity) = &self.gravity {
            let g = BOOK_GROUPS.iter().position(|g| TERMS[g.terms.start].writer == Pass::Gravity).expect("P2's booking buffer");
            let chain = gravity.edit_potential(device, &edits.delta, &edits.moved, booking.group(g));
            let list = &mut self.passes[Pass::Gravity as usize];
            let at = |list: &[Dispatch], label: &str| list.iter().position(|d| d.label == label).expect("P2's dispatch of that label");
            let rows = at(list, "grav_rows");
            list.splice(rows..rows, chain.solve);
            let gradient = at(list, "grav_gradient");
            list.insert(gradient + 1, chain.before);
            list.push(chain.after);
        }
        self.edits = Some(edits);
        self
    }

    /// Queues `edit` for the next step's P0 (§3.1). A second edit before that step joins the first and they apply in
    /// order, once; a step recorded since the last call has applied the earlier ones. Clear restarts the caller's ledger
    /// ([`Edit::restarts_ledger`]). A Paint, Heat or Cool stands for one 1/60-s frame of the held tool ([`Step::queue_held`]).
    pub fn queue_edit(&self, queue: &wgpu::Queue, edit: &Edit) -> Result<(), EditError> {
        self.queue_held(queue, edit, 1.0)
    }

    /// [`Step::queue_edit`] for `share` 1/60-s frames of the held tool (§0.5 [M0-D262]: strength per second held): a Paint
    /// adds `paint_sigma` × share, a Heat or a Cool multiplies ε_th by `heat_factor` / `cool_factor` raised to share — so a
    /// hold of the same wall time does the same at any frame rate, the app giving each drawn frame its own wall-clock share.
    /// The other kinds ignore it. A share that is negative or not finite is [`EditError::Invalid`].
    pub fn queue_held(&self, queue: &wgpu::Queue, edit: &Edit, share: f32) -> Result<(), EditError> {
        self.queue_record(queue, edit, None, share)
    }

    /// [`Step::queue_held`] for a held tool that moved since the last frame (§0.5 [M0-D277]): the Brush's, the Eraser's, Heat's
    /// or Cool's disk swept from `from`, the last frame's cell, to the edit's cell — every cell within the radius of that
    /// segment, a capsule, the Brush's fade read from the segment ([`paint_edge`]) — so consecutive frames' disks leave no gap
    /// at any pointer speed. The frame's share is spread over the swept cells, never multiplied: a Paint, a Heat or a Cool
    /// stands for share × [`stroke_spread`], the still disk's weight over the capsule's, so a Paint's total ΔΣ is the still
    /// press's. `from` equal to the edit's cell is [`Step::queue_held`], bit for bit. The other kinds ignore `from`; a `from`
    /// outside the world is [`EditError::Invalid`].
    pub fn queue_stroke(&self, queue: &wgpu::Queue, edit: &Edit, from: [u32; 2], share: f32) -> Result<(), EditError> {
        self.queue_record(queue, edit, Some(from), share)
    }

    fn queue_record(&self, queue: &wgpu::Queue, edit: &Edit, from: Option<[u32; 2]>, share: f32) -> Result<(), EditError> {
        if !(share.is_finite() && share >= 0.0) {
            return Err(EditError::Invalid(format!("share {share} is not a held time")));
        }
        let edits = self.edits.as_ref().ok_or(EditError::NotBuilt)?;
        let world = edits.world;
        let in_world = |c: &[u32; 2]| c[0] < world.width && c[1] < world.height;
        let brush = |kind: u32, cell: &[u32; 2], radius: u32, species: usize| {
            if !in_world(cell) {
                return Err(EditError::Invalid(format!("cell ({}, {}) is outside the {}×{} world", cell[0], cell[1], world.width, world.height)));
            }
            if !RADIUS.contains(&radius) {
                return Err(EditError::Invalid(format!("radius {radius} is outside {}–{}", RADIUS.start(), RADIUS.end())));
            }
            if species >= N_SPECIES {
                return Err(EditError::Invalid(format!("species {species} is not in the registry")));
            }
            let from = from.unwrap_or(*cell);
            if !in_world(&from) {
                return Err(EditError::Invalid(format!("stroke start ({}, {}) is outside the {}×{} world", from[0], from[1], world.width, world.height)));
            }
            // A still frame keeps the share's bits (§0.5 [M0-D277]); a moved one spreads it over the swept cells.
            let share = if from == *cell { share } else { (f64::from(share) * stroke_spread(kind == 1, radius, from, *cell)) as f32 };
            let mut r = [0u32; RECORD_WORDS];
            r[..8].copy_from_slice(&[kind, cell[0], cell[1], radius, species as u32, share.to_bits(), from[0], from[1]]);
            Ok(r)
        };
        let mut patch_cells = 0;
        let record = match edit {
            Edit::Paint { cell, radius, species } => brush(1, cell, *radius, *species)?,
            Edit::Erase { cell, radius } => brush(2, cell, *radius, 0)?,
            Edit::Heat { cell, radius } => brush(3, cell, *radius, 0)?,
            Edit::Cool { cell, radius } => brush(4, cell, *radius, 0)?,
            Edit::DropPreset(cloud) => {
                patch_cells = cloud.sigma.len() as u32;
                let mut r = [0u32; RECORD_WORDS];
                r[0] = 5;
                r[5..9].copy_from_slice(&[cloud.x0, cloud.y0, cloud.w, cloud.h]);
                r[10] = cloud.t.to_bits();
                for (word, x) in r[11..].iter_mut().zip(cloud.composition) {
                    *word = x.to_bits();
                }
                // A turning cloud's Ω and centre (words 21 to 23); a still one's stay 0, M0's record.
                if cloud.omega != 0.0 {
                    r[21..24].copy_from_slice(&[cloud.omega.to_bits(), cloud.centre[0].to_bits(), cloud.centre[1].to_bits()]);
                }
                r
            }
            Edit::Clear => {
                let mut r = [0u32; RECORD_WORDS];
                r[0] = 6;
                r
            }
        };
        let mut pending = edits.pending.borrow_mut();
        if pending.at_step != self.next.get() {
            *pending = Pending { at_step: self.next.get(), ..Pending::default() };
        }
        if pending.records.len() == MAX_EDITS || pending.patch_cells + patch_cells > PATCH_CELLS.min(world.cells() as u32) {
            return Err(EditError::QueueFull);
        }
        let mut record = record;
        if let Edit::DropPreset(cloud) = edit {
            record[9] = pending.patch_cells;
            let bytes: Vec<u8> = cloud.sigma.iter().flat_map(|v| v.to_le_bytes()).collect();
            queue.write_buffer(&edits.patch, u64::from(pending.patch_cells) * 4, &bytes);
            pending.patch_cells += patch_cells;
        }
        pending.records.push(record);
        let mut words = vec![pending.records.len() as u32, 0, 0, 0];
        words.extend(pending.records.iter().flatten());
        let bytes: Vec<u8> = words.iter().flat_map(|w| w.to_le_bytes()).collect();
        queue.write_buffer(&edits.queue, 0, &bytes);
        Ok(())
    }

    /// The queued edits applied now, with no step (§0.5 [M0-D255]: the paused clock's — what is painted shows at once and
    /// time stays frozen): recorded into `encoder` as one compute pass, the caller submitting it. P0's dispatches as a step
    /// records them, the box's re-fit after them, Δt_{n+1} re-made over a paint or a drop (§0.5 [M0-D110]) and P2's list
    /// with its edit chain (§2.9 [M0-D109]) — so the ledger books the edits as on their step, `edit_potential` on φ of the
    /// edited state — then the queue empties: the next edit starts a new queue of [`MAX_EDITS`]. The step count, the Δt
    /// record's count and sim time, the latch and every other pass are untouched; the next step recomputes φ itself.
    /// Before step 0 P0 and the re-fit alone: step 0 makes Δt and φ from the state it starts on.
    /// [`Step::encode_edit_frame`] after it, in the same encoder, reads the edited state back for the observers (M0-D261).
    ///
    /// False, nothing recorded and the edits still queued: nothing queued, the step built without edits, a frame not yet
    /// read back ([`Step::poll`]) or the last one read leaving a step's P5 carried over — the state is then not at a step's
    /// end, and the edits wait for the step that ends it, as before.
    pub fn apply_edits(&self, encoder: &mut wgpu::CommandEncoder) -> bool {
        let Some(edits) = self.edits.as_ref() else { return false };
        let n = self.next.get();
        let deposits = {
            let pending = edits.pending.borrow();
            if pending.at_step != n || pending.records.is_empty() || !self.at_step_end() {
                return false;
            }
            edits.deposits_at(n)
        };
        let mut lists: Vec<&[Dispatch]> = vec![&self.passes[Pass::Edits as usize], &self.boxfit.on_edit];
        if n > 0 {
            if deposits {
                lists.push(&self.dt.refresh);
            }
            lists.push(&self.passes[Pass::Gravity as usize]);
        }
        {
            let mut cpass = encoder.begin_compute_pass(&wgpu::ComputePassDescriptor { label: Some("edits"), timestamp_writes: None });
            for list in lists {
                record_dispatches(&mut cpass, list);
            }
        }
        *edits.pending.borrow_mut() = Pending { at_step: n, ..Pending::default() };
        true
    }

    /// With edits queued and the last frame read back leaving a step's P5 carried over (§0.5 [M0-TJ4] (6)) — a step begun
    /// before the pause, its Δt and count already taken by P1 — records the frame that ends it into `encoder`: one step under
    /// the latch, which holds that step's continuation alone, its P0 closed, so no new step begins and the edits stay queued
    /// on the GPU, the CPU's records stamped for the next step; [`Step::apply_edits`] lands them once its report is read.
    /// The caller submits it as a frame (its report comes back through [`Step::poll`]). False, nothing recorded: no edit
    /// queued, a frame unread, or no step carried over.
    pub fn end_carried_step(&self, slow_down: bool, encoder: &mut wgpu::CommandEncoder) -> bool {
        let Some(edits) = self.edits.as_ref() else { return false };
        let n = self.next.get();
        if edits.pending.borrow().records.is_empty() || !self.carried_over() {
            return false;
        }
        self.encode_frame(&FramePlan { steps: 1, slow_down }, encoder);
        let mut pending = edits.pending.borrow_mut();
        if pending.at_step == n {
            pending.at_step = self.next.get();
        }
        true
    }
}
