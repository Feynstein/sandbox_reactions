//! M0-T76 — player edits on the GPU, P0 (contract §1.3.2 P0, §1.12, §2.7, §2.9, §3.1): `Step::queue_edit` and
//! shaders/edit.wgsl, on 64 × 64 to 256 × 256 worlds run through P0, P1, P8 and P9 alone (the other passes would move the
//! gas and blur what an edit did), one step after the edits are queued.
//!
//! Oracles, from the same f32 inputs the GPU read, in f64 (`deposit_ref`, `eps_th`): a deposit keeps the gas it lands on —
//! Σ ε_th is added to, the cold energy follows the new Σ and composition, the momentum stays — and heat and cool scale ε_th
//! and floor it. The booked terms are graded against what the E and Σ planes changed by.
//!
//! Tolerances, fixed before the first run (R8): booked terms against the change in the state, summed in f64, within 10⁻⁶ of
//! the field's total (BOOK_TOL; the pass books the stored difference, so the balance is exact up to P8's own terms, which
//! are in the balance); a value read through the u(x) table — E of a deposit, a drop's cells — within 2 × 10⁻⁵ relative
//! of the f64 twin (TABLE_TOL, tests/gpu/floors.rs's reasoning); a temperature read back from the state, E/Σ − ½|u|² −
//! ε_cold, within 5 × 10⁻⁵ of the cell's stored specific energy E/Σ (THERMAL_TOL: what f32 holds of it — the subtraction
//! cancels the cold share, which is most of E/Σ in cold hydrogen at Σ = 0.5). What an edit does not touch: bit-identical.

use super::device;
use sr_engine::gpu::Gpu;
use sr_engine::scene::{spin_rate, Object, Scene, SPIN_SHARE, UNIT_MASS};
use sr_engine::state::{book_totals, Booking, SideFields, State, WorldConfig, N_CHANNELS, TERMS};
use sr_engine::step::boxfit::{BoxMode, BoxReport};
use sr_engine::step::edit::{stroke_spread, Edit, EditError, MAX_EDITS};
use sr_engine::step::latch::FramePlan;
use sr_engine::step::sinks::SinkSetup;
use sr_engine::step::{EosGpu, Passes, Step};
use sr_engine::dump::Sink;
use sr_physics::eos::Eos;
use sr_physics::registry::{Elements, Physics, N_SPECIES};

const BOOK_TOL: f64 = 1e-6;
const TABLE_TOL: f64 = 2e-5;
const THERMAL_TOL: f64 = 5e-5;

const H: [f64; N_SPECIES] = [1.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0];
const HE_MIX: [f64; N_SPECIES] = [0.7, 0.3, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0];
const C_O: [f64; N_SPECIES] = [0.0, 0.0, 0.5, 0.5, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0];
const SP_H: usize = 0;
const SP_C: usize = 2;

struct Constants {
    physics: Physics,
    elements: Elements,
    eos: Eos,
}

fn constants() -> Constants {
    let physics = Physics::shipped().unwrap();
    let eos = Eos::from_physics(&physics).unwrap();
    Constants { physics, elements: Elements::shipped().unwrap(), eos }
}

impl Constants {
    fn get(&self, key: &str) -> f64 {
        self.physics.get(key).unwrap()
    }

    fn inv_mu(&self, x: &[f64; N_SPECIES]) -> f64 {
        self.elements.composition(x).inv_mu
    }
}

#[derive(Clone, Copy, Debug)]
struct Cell {
    sigma: f64,
    mom: [f64; 2],
    energy: f64,
    x: [f64; N_SPECIES],
}

fn index(world: WorldConfig, x: u32, y: u32) -> usize {
    (y * world.width + x) as usize
}

fn read(p: &[f32], world: WorldConfig, x: u32, y: u32) -> Cell {
    let (n, i) = (world.cells(), index(world, x, y));
    let f = |ch: usize| f64::from(p[ch * n + i]);
    Cell { sigma: f(0), mom: [f(1), f(2)], energy: f(3), x: std::array::from_fn(|s| f(4 + s)) }
}

fn bits(p: &[f32], world: WorldConfig, x: u32, y: u32, ch: usize) -> u32 {
    p[ch * world.cells() + index(world, x, y)].to_bits()
}

/// Gas of `sigma`, temperature `t`, fractions `comp` and velocity `v` on one cell, as the scene writes it (f64 → f32).
#[allow(clippy::too_many_arguments)]
fn put(p: &mut [f32], world: WorldConfig, c: &Constants, (x, y): (u32, u32), sigma: f64, t: f64, comp: &[f64; N_SPECIES], v: [f64; 2]) {
    let (n, i) = (world.cells(), index(world, x, y));
    let k = c.elements.composition(comp);
    let eps = Eos::eps_th_of_t(t, 1.0 / k.inv_mu) + c.eos.eps_cold(sigma, k.y_e, comp[N_SPECIES - 1]) + 0.5 * (v[0] * v[0] + v[1] * v[1]);
    p[i] = sigma as f32;
    p[n + i] = (sigma * v[0]) as f32;
    p[2 * n + i] = (sigma * v[1]) as f32;
    p[3 * n + i] = (sigma * eps) as f32;
    for (s, &xs) in comp.iter().enumerate() {
        p[(4 + s) * n + i] = xs as f32;
    }
}

/// Every cell in the floor state: Σ_floor of hydrogen at T_floor, at rest.
fn floor_field(world: WorldConfig, c: &Constants) -> Vec<f32> {
    let mut p = vec![0f32; N_CHANNELS * world.cells()];
    for y in 0..world.height {
        for x in 0..world.width {
            put(&mut p, world, c, (x, y), c.get("sigma_floor"), c.get("t_floor"), &H, [0.0, 0.0]);
        }
    }
    p
}

#[allow(clippy::too_many_arguments)]
fn disk(p: &mut [f32], world: WorldConfig, c: &Constants, (cx, cy): (i32, i32), r: i32, sigma: f64, t: f64, comp: &[f64; N_SPECIES], v: [f64; 2]) {
    for y in 0..world.height as i32 {
        for x in 0..world.width as i32 {
            if (x - cx).pow(2) + (y - cy).pow(2) <= r * r {
                put(p, world, c, (x as u32, y as u32), sigma, t, comp, v);
            }
        }
    }
}

fn in_disk(x: u32, y: u32, (cx, cy): (u32, u32), r: u32) -> bool {
    let (dx, dy) = (i64::from(x) - i64::from(cx), i64::from(y) - i64::from(cy));
    dx * dx + dy * dy <= i64::from(r * r)
}

/// The share of a paint's ΔΣ the cell (x, y) takes from a brush of radius `r` about `at` (§0.5 [M0-D270]): 1 inside, fading
/// linearly over the last min(3, (r + 1)/2) cells — e = clamp((r + ½ − d)/w, 0, 1) — and 0 outside the disk.
pub fn paint_edge(x: u32, y: u32, at: (u32, u32), r: u32) -> f64 {
    if !in_disk(x, y, at, r) {
        return 0.0;
    }
    let d = (f64::from(x) - f64::from(at.0)).hypot(f64::from(y) - f64::from(at.1));
    ((f64::from(r) + 0.5 - d) / (0.5 * (f64::from(r) + 1.0)).min(3.0)).clamp(0.0, 1.0)
}

/// The paints of `paint_sigma` a brush of radius `r` about `at` lays down in `world`, in cells: Σ e.
fn paint_cells(world: WorldConfig, at: (u32, u32), r: u32) -> f64 {
    (0..world.height).flat_map(|y| (0..world.width).map(move |x| paint_edge(x, y, at, r))).sum()
}

/// ε_th = E/Σ − ½|u|² − ε_cold of the cell's state, in f64.
fn eps_th(c: &Constants, cell: &Cell) -> f64 {
    let k = c.elements.composition(&cell.x);
    cell.energy / cell.sigma - 0.5 * (cell.mom[0].powi(2) + cell.mom[1].powi(2)) / cell.sigma.powi(2) - c.eos.eps_cold(cell.sigma, k.y_e, cell.x[N_SPECIES - 1])
}

/// The deposit of `ds` of fractions `xp` at specific thermal energy `eps_p`, at rest, on `cell` (§1.12).
fn deposit_ref(c: &Constants, cell: &Cell, ds: f64, xp: &[f64; N_SPECIES], eps_p: f64) -> Cell {
    let eth = cell.sigma * eps_th(c, cell) + ds * eps_p;
    let s1 = cell.sigma + ds;
    let x1: [f64; N_SPECIES] = std::array::from_fn(|i| (cell.sigma * cell.x[i] + ds * xp[i]) / s1);
    let k = c.elements.composition(&x1);
    let kinetic = 0.5 * (cell.mom[0].powi(2) + cell.mom[1].powi(2)) / s1;
    Cell { sigma: s1, mom: cell.mom, energy: eth + s1 * c.eos.eps_cold(s1, k.y_e, x1[N_SPECIES - 1]) + kinetic, x: x1 }
}

fn one_hot(species: usize) -> [f64; N_SPECIES] {
    std::array::from_fn(|i| f64::from(u8::from(i == species)))
}

fn total(p: &[f32], world: WorldConfig, ch: usize) -> f64 {
    let n = world.cells();
    p[ch * n..(ch + 1) * n].iter().map(|&v| f64::from(v)).sum()
}

fn close(got: f64, want: f64, tol: f64) -> bool {
    (got - want).abs() <= tol * want.abs()
}

/// ε_th of `got` within THERMAL_TOL of `want`, the scale the cell's stored specific energy E/Σ.
fn thermal_close(got: &Cell, want: f64, c: &Constants) -> bool {
    (eps_th(c, got) - want).abs() <= THERMAL_TOL * (got.energy / got.sigma).abs()
}

/// A world run through P0, P1, P8 and P9 with the edit pass on (or off).
struct Rig {
    gpu: Gpu,
    world: WorldConfig,
    state: State,
    booking: Booking,
    step: Step,
}

impl Rig {
    fn new(c: &Constants, world: WorldConfig, planes: &[f32], edits: bool, sinks: bool) -> Rig {
        let gpu = device();
        let state = State::new(&gpu.device, world).unwrap();
        state.upload(&gpu.queue, planes).unwrap();
        let booking = Booking::new(&gpu.device, world).unwrap();
        let eos = EosGpu::new(&gpu.device, &c.physics, &c.elements);
        let passes = Passes { mode: BoxMode::Fit, gravity: None, hydro: None };
        let side = SideFields::new(&gpu.device, world).unwrap();
        let setup = SinkSetup { side: &side };
        let step = Step::with_sinks(&gpu.device, &state, &booking, &eos, &c.physics, &passes, None, None, sinks.then_some(&setup)).unwrap();
        let step = if edits { step.with_edits(&gpu.device, &state, &booking, &eos, &c.physics) } else { step };
        Rig { gpu, world, state, booking, step }
    }

    fn queue(&self, edit: Edit) {
        self.step.queue_edit(&self.gpu.queue, &edit).unwrap();
    }

    fn run(&self, steps: u32) {
        self.step.run(&self.gpu.device, &self.gpu.queue, steps);
    }

    fn planes(&self) -> Vec<f32> {
        self.state.readback(&self.gpu.device, &self.gpu.queue)
    }

    fn booked(&self, name: &str) -> f64 {
        let totals = book_totals(self.world, &self.booking.readback(&self.gpu.device, &self.gpu.queue));
        totals[TERMS.iter().position(|t| t.name == name).unwrap()]
    }

    fn the_box(&self) -> BoxReport {
        self.step.read_box(&self.gpu.device, &self.gpu.queue)
    }
}

/// The mass and energy balances of one step with only P0 and P8 moving matter: the state's change equals the booked terms.
/// Returns (mass change, energy change).
fn assert_balanced(rig: &Rig, before: &[f32], after: &[f32], mass_terms: f64, energy_terms: &[&str], what: &str) -> (f64, f64) {
    let world = rig.world;
    let d_mass = total(after, world, 0) - total(before, world, 0);
    let d_energy = total(after, world, 3) - total(before, world, 3);
    let booked_energy: f64 = energy_terms.iter().map(|t| rig.booked(t)).sum::<f64>() + rig.booked("energy.floor_added");
    let booked_mass = mass_terms - rig.booked("mass.vacuum_reset");
    let (mass_scale, energy_scale) = (total(after, world, 0).abs().max(total(before, world, 0).abs()), total(after, world, 3).abs().max(total(before, world, 3).abs()));
    assert!((d_mass - booked_mass).abs() <= BOOK_TOL * mass_scale, "{what}: Δmass {d_mass} against the booked {booked_mass}");
    assert!((d_energy - booked_energy).abs() <= BOOK_TOL * energy_scale, "{what}: ΔE {d_energy} against the booked {booked_energy}");
    (d_mass, d_energy)
}

const W64: WorldConfig = WorldConfig { width: 64, height: 64 };

/// A warm moving cloud: Σ = 0.5 of H/He at T = 2, velocity (0.3, −0.2), a disk of 20 cells about (32, 32).
fn warm_gas(c: &Constants) -> Vec<f32> {
    let mut p = floor_field(W64, c);
    disk(&mut p, W64, c, (32, 32), 20, 0.5, 2.0, &HE_MIX, [0.3, -0.2]);
    p
}

#[test]
fn paint_adds_paint_sigma_at_rest_mixed_by_mass_and_books_it() {
    let c = constants();
    let before = warm_gas(&c);
    let rig = Rig::new(&c, W64, &before, true, false);
    rig.queue(Edit::Paint { cell: [32, 32], radius: 6, species: SP_C });
    rig.run(1);
    let after = rig.planes();
    let (full, t_paint) = (c.get("paint_sigma"), c.get("paint_t"));
    let eps_p = t_paint * c.inv_mu(&one_hot(SP_C));
    let mut painted = 0;
    for y in 0..W64.height {
        for x in 0..W64.width {
            let (b, a) = (read(&before, W64, x, y), read(&after, W64, x, y));
            if !in_disk(x, y, (32, 32), 6) {
                for ch in [0, 1, 2] {
                    assert_eq!(bits(&before, W64, x, y, ch), bits(&after, W64, x, y, ch), "({x}, {y}) channel {ch} outside the brush");
                }
                continue;
            }
            painted += 1;
            let ds = full * paint_edge(x, y, (32, 32), 6);
            // The adversarial case: the momentum density is the cell's old one, bit for bit — not Σ' times the old velocity.
            for ch in [1, 2] {
                assert_eq!(bits(&before, W64, x, y, ch), bits(&after, W64, x, y, ch), "({x}, {y}) momentum channel {ch}");
            }
            assert!(close(a.sigma, b.sigma + ds, 1e-6), "({x}, {y}) Σ {} after {}", b.sigma, a.sigma);
            let want = deposit_ref(&c, &b, ds, &one_hot(SP_C), eps_p);
            assert!(close(a.energy, want.energy, TABLE_TOL), "({x}, {y}) E {} against {}", a.energy, want.energy);
            assert!(close(a.x[SP_C], ds / want.sigma, 1e-5), "({x}, {y}) x_C {} against {}", a.x[SP_C], ds / want.sigma);
            assert!((a.x.iter().sum::<f64>() - 1.0).abs() < 1e-6, "({x}, {y}) fractions sum to 1");
        }
    }
    assert_eq!(painted, 113, "a radius-6 brush covers 113 cells");
    let (d_mass, _) = assert_balanced(&rig, &before, &after, rig.booked("mass.painted"), &["energy.tools.painted"], "paint");
    // By hand, from the centre out along the row: full to 3 cells, then 5/6, 1/2, 1/6 of paint_sigma (§0.5 [M0-D270]).
    for (dx, e) in [1.0, 1.0, 1.0, 1.0, 5.0 / 6.0, 0.5, 1.0 / 6.0].into_iter().enumerate() {
        let x = 32 + dx as u32;
        let got = read(&after, W64, x, 32).sigma - read(&before, W64, x, 32).sigma;
        assert!((got - e * full).abs() < 1e-6, "{dx} cells from the centre: ΔΣ {got} against {e:.4} × paint_sigma");
    }
    let want = paint_cells(W64, (32, 32), 6) * full;
    assert!(close(rig.booked("mass.painted"), want, 1e-4), "painted {} against {want}", rig.booked("mass.painted"));
    assert!(d_mass > 0.0);
    let momentum_change = (total(&after, W64, 1) - total(&before, W64, 1)).abs() + (total(&after, W64, 2) - total(&before, W64, 2)).abs();
    assert!(momentum_change < 1e-9, "momentum changed by {momentum_change}");
}

#[test]
fn erase_writes_the_floor_state_and_books_what_left() {
    let c = constants();
    let before = warm_gas(&c);
    let rig = Rig::new(&c, W64, &before, true, false);
    rig.queue(Edit::Erase { cell: [32, 32], radius: 6 });
    rig.run(1);
    let after = rig.planes();
    let floor = floor_field(W64, &c);
    let mut erased = 0.0;
    for y in 0..W64.height {
        for x in 0..W64.width {
            if in_disk(x, y, (32, 32), 6) {
                let (a, f) = (read(&after, W64, x, y), read(&floor, W64, x, y));
                assert!(close(a.sigma, f.sigma, 1e-6) && a.mom == [0.0, 0.0] && close(a.energy, f.energy, 1e-5), "({x}, {y}) {a:?} against the floor state {f:?}");
                assert!(a.x[0] == 1.0 && a.x[1..].iter().all(|&v| v == 0.0), "({x}, {y}) pure hydrogen");
                erased += read(&before, W64, x, y).sigma - f.sigma;
            } else {
                for ch in (0..N_CHANNELS).filter(|&ch| ch != 3) {
                    assert_eq!(bits(&before, W64, x, y, ch), bits(&after, W64, x, y, ch), "({x}, {y}) channel {ch} outside the brush");
                }
                // E: P8 re-evaluates a floor cell's energy in f32, a unit in the last place from the upload's f64.
                assert!(close(read(&after, W64, x, y).energy, read(&before, W64, x, y).energy, 1e-6), "({x}, {y}) E outside the brush");
            }
        }
    }
    assert!(close(rig.booked("mass.erased"), erased, BOOK_TOL), "erased {} against {erased}", rig.booked("mass.erased"));
    assert_balanced(&rig, &before, &after, -rig.booked("mass.erased"), &["energy.tools.erased"], "erase");
    assert!(rig.booked("energy.tools.erased") < 0.0, "erasing hot gas books a negative tool energy");
}

#[test]
fn heat_and_cool_scale_the_thermal_energy_floor_it_and_leave_vacuum_alone() {
    let c = constants();
    let mut before = warm_gas(&c);
    put(&mut before, W64, &c, (60, 4), 0.5, 0.051, &H, [0.0, 0.0]);
    let rig = Rig::new(&c, W64, &before, true, false);
    // The heat brush reaches past the cloud's edge into vacuum (the cloud ends 20 cells from (32, 32)).
    rig.queue(Edit::Heat { cell: [50, 32], radius: 6 });
    rig.queue(Edit::Cool { cell: [20, 32], radius: 4 });
    rig.queue(Edit::Cool { cell: [60, 4], radius: 1 });
    rig.run(1);
    let after = rig.planes();
    let (hot, cold) = (c.get("heat_factor"), c.get("cool_factor"));
    for y in 0..W64.height {
        for x in 0..W64.width {
            let (b, a) = (read(&before, W64, x, y), read(&after, W64, x, y));
            let factor = if in_disk(x, y, (50, 32), 6) && b.sigma >= c.get("sigma_vac") {
                hot
            } else if in_disk(x, y, (20, 32), 4) {
                cold
            } else {
                1.0
            };
            for ch in [0, 1, 2] {
                assert_eq!(bits(&before, W64, x, y, ch), bits(&after, W64, x, y, ch), "({x}, {y}) channel {ch}: heat and cool leave Σ and the momentum");
            }
            if factor == 1.0 && !((x, y) == (60, 4)) {
                assert!(close(a.energy, b.energy, 1e-6), "({x}, {y}) untouched E {} became {}", b.energy, a.energy);
                continue;
            }
            let floor = c.get("t_floor") * c.inv_mu(&b.x);
            let want = if (x, y) == (60, 4) { floor } else { (eps_th(&c, &b) * factor).max(floor) };
            assert!(thermal_close(&a, want, &c), "({x}, {y}) ε_th {} against {want}", eps_th(&c, &a));
        }
    }
    assert!(rig.booked("energy.tools.heated") > 0.0 && rig.booked("energy.tools.cooled") < 0.0, "heat adds energy, cool takes it");
    assert_balanced(&rig, &before, &after, 0.0, &["energy.tools.heated", "energy.tools.cooled"], "heat and cool");
}

/// B7: the pass has no branch on the cell's density or temperature. A hot dense cloud (Σ = 300 of carbon and oxygen at
/// T = 3 × 10⁴, the cold pressure on) takes the same paint and heat as the warm gas does.
#[test]
fn an_edit_on_a_hot_dense_field_acts_exactly_as_on_gas() {
    let c = constants();
    let mut before = floor_field(W64, &c);
    disk(&mut before, W64, &c, (32, 32), 12, 300.0, 3.0e4, &C_O, [1.5, 0.5]);
    disk(&mut before, W64, &c, (56, 56), 4, 0.5, 2.0, &HE_MIX, [0.3, -0.2]);
    let rig = Rig::new(&c, W64, &before, true, false);
    rig.queue(Edit::Paint { cell: [32, 32], radius: 4, species: SP_H });
    rig.queue(Edit::Heat { cell: [32, 32], radius: 2 });
    rig.queue(Edit::Paint { cell: [56, 56], radius: 2, species: SP_H });
    rig.run(1);
    let after = rig.planes();
    let eps_p = c.get("paint_t") * c.inv_mu(&one_hot(SP_H));
    for (cell, at, radius, label) in [
        ((32u32, 32u32), (32u32, 32u32), 4u32, "hot dense, painted and heated"),
        ((36, 32), (32, 32), 4, "hot dense, painted"),
        ((57, 56), (56, 56), 2, "warm gas, painted"),
    ] {
        let ds = c.get("paint_sigma") * paint_edge(cell.0, cell.1, at, radius);
        let (b, a) = (read(&before, W64, cell.0, cell.1), read(&after, W64, cell.0, cell.1));
        let mut want = deposit_ref(&c, &b, ds, &one_hot(SP_H), eps_p);
        if label.ends_with("heated") {
            want.energy += want.sigma * eps_th(&c, &want) * (c.get("heat_factor") - 1.0);
        }
        // f32 holds Σ = 300 to 3 × 10⁻⁵: the mass a paint adds is Σ' − Σ as stored.
        assert!((a.sigma - b.sigma - ds).abs() <= f64::from(f32::EPSILON) * a.sigma, "{label}: ΔΣ {}", a.sigma - b.sigma);
        assert_eq!(a.mom.map(f64::to_bits), b.mom.map(f64::to_bits), "{label}: momentum density unchanged");
        assert!(thermal_close(&a, eps_th(&c, &want), &c), "{label}: ε_th {} against {}", eps_th(&c, &a), eps_th(&c, &want));
        assert!(close(a.energy, want.energy, TABLE_TOL), "{label}: E {} against {}", a.energy, want.energy);
    }
    assert_balanced(&rig, &before, &after, rig.booked("mass.painted"), &["energy.tools.painted", "energy.tools.heated"], "hot dense field");
}

#[test]
fn a_preset_drop_writes_the_cloud_centred_on_the_cell_and_books_it() {
    let c = constants();
    let world = WorldConfig::new(256, 256).unwrap();
    let before = floor_field(world, &c);
    let rig = Rig::new(&c, world, &before, true, false);
    let drop = Edit::drop_preset("sun", UNIT_MASS, [128, 128], world, &c.physics, &c.elements).unwrap();
    rig.queue(drop);
    rig.run(1);
    let after = rig.planes();

    // The scene's own cloud at the same centre (the middle of cell (128, 128)).
    let mut scene = Scene::preset_mass("sun", UNIT_MASS, world).unwrap();
    scene.objects = vec![Object::Preset { preset: "sun".into(), x: 128.5, y: 128.5, mass: UNIT_MASS, spin: 0.0 }];
    let (want, _) = scene.planes(world, &c.physics, &c.elements).unwrap();
    let n = world.cells();
    let mut cells = 0;
    for i in 0..n {
        let (s, w) = (f64::from(after[i]) - c.get("sigma_floor"), f64::from(want[i]));
        if w > 0.0 {
            cells += 1;
            assert!((s - w).abs() <= 1e-6 * w + 2e-7, "cell {i}: Σ {s} against the scene's {w}");
        }
        if w >= 1e-3 {
            let (a, b) = (f64::from(after[3 * n + i]), f64::from(want[3 * n + i]));
            assert!(close(a, b, TABLE_TOL), "cell {i}: E {a} against the scene's {b}");
            assert_eq!((after[n + i], after[2 * n + i]), (0.0, 0.0), "cell {i}: at rest");
            assert!((f64::from(after[4 * n + i]) - 0.7346).abs() < 1e-5, "cell {i}: the Sun's hydrogen");
        }
    }
    assert!(cells > 4000, "the cloud covers {cells} cells");
    let dropped = rig.booked("mass.preset_dropped");
    assert!(close(dropped, UNIT_MASS, 1e-5), "preset_dropped {dropped} against the cloud's mass {UNIT_MASS}");
    assert_balanced(&rig, &before, &after, dropped, &["energy.tools.preset"], "preset drop");
    let b = rig.the_box();
    assert!(b.w >= 80 && b.h >= 80 && b.x0 <= 88 && b.y0 <= 88 && b.x0 + b.w >= 168, "the box grew to the cloud: {b:?}");
}

#[test]
fn a_drop_that_would_leave_the_world_is_refused_with_no_room() {
    let c = constants();
    let world = WorldConfig::new(256, 256).unwrap();
    let sun = |cell: [u32; 2]| Edit::drop_preset("sun", UNIT_MASS, cell, world, &c.physics, &c.elements);
    for cell in [[30, 128], [128, 30], [226, 128], [128, 226], [5, 5], [250, 250]] {
        let err = sun(cell).expect_err("the cloud of radius 40 does not fit");
        assert_eq!(err, EditError::NoRoom, "{cell:?}");
        assert_eq!(err.message_key(), Some("presets.no_room"));
    }
    for cell in [[41, 128], [128, 41], [214, 128], [128, 214]] {
        assert!(sun(cell).is_ok(), "{cell:?} leaves the cloud room");
    }
    // A refused drop queues nothing: the world is as it was after a step.
    let before = floor_field(world, &c);
    let rig = Rig::new(&c, world, &before, true, false);
    let _ = sun([30, 128]);
    rig.run(1);
    let after = rig.planes();
    assert_eq!(rig.booked("mass.preset_dropped"), 0.0);
    assert_eq!(total(&before, world, 0), total(&after, world, 0));
    assert_eq!(Edit::drop_preset("sun", f64::NAN, [128, 128], world, &c.physics, &c.elements).map(|_| ()).unwrap_err().message_key(), None);
}

fn box_oracle(p: &[f32], world: WorldConfig, sigma_vac: f32) -> [u32; 4] {
    let (w, h) = (i64::from(world.width), i64::from(world.height));
    let mut b: Option<[i64; 4]> = None;
    for (i, _) in p[..world.cells()].iter().enumerate().filter(|(_, s)| **s >= sigma_vac) {
        let (x, y) = (i as i64 % w, i as i64 / w);
        let o = b.unwrap_or([x, y, x + 1, y + 1]);
        b = Some([o[0].min(x), o[1].min(y), o[2].max(x + 1), o[3].max(y + 1)]);
    }
    let Some(b) = b else { return [0; 4] };
    let lo = |v: i64| ((v - 8).div_euclid(8) * 8).max(0);
    let hi = |v: i64, n: i64| ((v + 8 + 7).div_euclid(8) * 8).min(n);
    let (x0, y0) = (lo(b[0]), lo(b[1]));
    [x0, y0, hi(b[2], w) - x0, hi(b[3], h) - y0].map(|v| v as u32)
}

#[test]
fn the_box_grows_to_an_edit_outside_it_and_only_then() {
    let c = constants();
    let world = WorldConfig::new(128, 128).unwrap();
    let mut before = floor_field(world, &c);
    disk(&mut before, world, &c, (20, 20), 6, 1.0, 1.0, &HE_MIX, [0.0, 0.0]);
    let vac = c.get("sigma_vac") as f32;
    let rig = Rig::new(&c, world, &before, true, false);
    rig.run(1);
    let settled = rig.the_box();
    assert_eq!([settled.x0, settled.y0, settled.w, settled.h], box_oracle(&before, world, vac));
    // An edit inside the box: the heat, and an erase, leave it and the fit count alone.
    rig.queue(Edit::Heat { cell: [20, 20], radius: 3 });
    rig.queue(Edit::Erase { cell: [22, 20], radius: 1 });
    rig.run(1);
    let inside = rig.the_box();
    assert_eq!((inside.x0, inside.y0, inside.w, inside.h, inside.fits), (settled.x0, settled.y0, settled.w, settled.h, settled.fits), "an edit inside the box");
    // A paint far from it: one fit more, over the painted gas.
    rig.queue(Edit::Paint { cell: [100, 100], radius: 5, species: SP_H });
    rig.run(1);
    let grown = rig.the_box();
    assert_eq!(grown.fits, settled.fits + 1, "the edit outside the box fit it once");
    assert_eq!([grown.x0, grown.y0, grown.w, grown.h], box_oracle(&rig.planes(), world, vac));
    assert!(grown.x0 + grown.w >= 106 && grown.y0 + grown.h >= 106, "the box reaches the painted gas: {grown:?}");
}

#[test]
fn clear_restores_the_floor_state_removes_the_sinks_and_books_cleared() {
    let c = constants();
    let before = warm_gas(&c);
    let rig = Rig::new(&c, W64, &before, true, true);
    let sinks = [Sink { x: 30.5, y: 30.5, vx: 0.0, vy: 0.0, m: 5.0 }, Sink { x: 40.5, y: 20.5, vx: 0.1, vy: 0.0, m: 7.0 }];
    rig.step.set_sinks(&rig.gpu.queue, &sinks).unwrap();
    assert_eq!(rig.step.read_sinks(&rig.gpu.device, &rig.gpu.queue).unwrap().sinks.len(), 2);
    assert!(Edit::Clear.restarts_ledger() && !Edit::Erase { cell: [0, 0], radius: 1 }.restarts_ledger());
    rig.queue(Edit::Clear);
    rig.run(1);
    let after = rig.planes();
    let floor = floor_field(W64, &c);
    for y in 0..W64.height {
        for x in 0..W64.width {
            let (a, f) = (read(&after, W64, x, y), read(&floor, W64, x, y));
            assert!(close(a.sigma, f.sigma, 1e-6) && a.mom == [0.0, 0.0] && close(a.energy, f.energy, 1e-5) && a.x[0] == 1.0, "({x}, {y}) {a:?}");
        }
    }
    assert_eq!(rig.step.read_sinks(&rig.gpu.device, &rig.gpu.queue).unwrap().sinks.len(), 0, "the sinks are removed");
    let cleared = total(&before, W64, 0) - total(&floor, W64, 0);
    assert!(close(rig.booked("mass.cleared"), cleared, BOOK_TOL), "cleared {} against {cleared}", rig.booked("mass.cleared"));
    assert_balanced(&rig, &before, &after, -rig.booked("mass.cleared"), &["energy.tools.cleared"], "clear");
}

#[test]
fn queued_edits_apply_once_in_order_and_the_queue_is_bounded() {
    let c = constants();
    let before = floor_field(W64, &c);
    let rig = Rig::new(&c, W64, &before, true, false);
    let ds = c.get("paint_sigma");
    let sigma_at = |p: &[f32], x, y| read(p, W64, x, y).sigma;
    // Paint then erase leaves the floor; erase then paint leaves the paint; two paints add twice.
    rig.queue(Edit::Paint { cell: [10, 10], radius: 1, species: SP_H });
    rig.queue(Edit::Erase { cell: [10, 10], radius: 1 });
    rig.queue(Edit::Erase { cell: [20, 10], radius: 1 });
    rig.queue(Edit::Paint { cell: [20, 10], radius: 1, species: SP_H });
    rig.queue(Edit::Paint { cell: [30, 10], radius: 1, species: SP_H });
    rig.queue(Edit::Paint { cell: [30, 10], radius: 1, species: SP_H });
    rig.run(1);
    let first = rig.planes();
    assert!(sigma_at(&first, 10, 10) < 1e-6, "paint, then erase: {}", sigma_at(&first, 10, 10));
    assert!(close(sigma_at(&first, 20, 10), ds, 1e-4), "erase, then paint: {}", sigma_at(&first, 20, 10));
    assert!(close(sigma_at(&first, 30, 10), 2.0 * ds, 1e-4), "two paints: {}", sigma_at(&first, 30, 10));
    // The next steps apply nothing again.
    rig.run(3);
    let later = rig.planes();
    assert_eq!(sigma_at(&later, 30, 10).to_bits(), sigma_at(&first, 30, 10).to_bits(), "the queue was emptied");
    let painted = rig.booked("mass.painted");
    // A radius-1 brush: its centre whole, its four neighbours half (§0.5 [M0-D270]).
    assert!(close(painted, 4.0 * 3.0 * ds, 1e-3), "painted {painted}: four paints of three cells' worth each");

    // A step has gone by: a fresh queue of MAX_EDITS takes them all, and one more is refused.
    for k in 0..MAX_EDITS {
        rig.step.queue_edit(&rig.gpu.queue, &Edit::Paint { cell: [50, 4 + 6 * k as u32], radius: 1, species: SP_H }).unwrap();
    }
    let full = rig.step.queue_edit(&rig.gpu.queue, &Edit::Paint { cell: [56, 4], radius: 1, species: SP_H });
    assert_eq!(full, Err(EditError::QueueFull));
    rig.run(1);
    assert!(close(sigma_at(&rig.planes(), 50, 46), ds, 1e-4), "the eighth edit applied");
    // Refusals that never reach the GPU.
    let bad = |e: Edit| matches!(rig.step.queue_edit(&rig.gpu.queue, &e), Err(EditError::Invalid(_)));
    assert!(bad(Edit::Paint { cell: [10, 10], radius: 0, species: SP_H }));
    assert!(bad(Edit::Erase { cell: [10, 10], radius: 41 }));
    assert!(bad(Edit::Heat { cell: [64, 10], radius: 3 }));
    assert!(bad(Edit::Paint { cell: [10, 10], radius: 3, species: N_SPECIES }));
    let plain = Rig::new(&c, W64, &before, false, false);
    assert_eq!(plain.step.queue_edit(&plain.gpu.queue, &Edit::Clear), Err(EditError::NotBuilt));
}

/// A frame of steps under the latch (§1.8.3, §1.8.5): the edit queued before it lands in its first step, once — the later
/// steps of the frame and the frames after it apply nothing again — and the box is re-fit by the paint outside it.
#[test]
fn a_frame_applies_the_queued_edit_once_in_its_first_step() {
    let c = constants();
    let world = WorldConfig::new(128, 128).unwrap();
    let mut before = floor_field(world, &c);
    disk(&mut before, world, &c, (20, 20), 6, 1.0, 1.0, &HE_MIX, [0.0, 0.0]);
    let rig = Rig::new(&c, world, &before, true, false);
    rig.run(1);
    rig.queue(Edit::Paint { cell: [100, 100], radius: 3, species: SP_H });
    for _ in 0..2 {
        let mut encoder = rig.gpu.device.create_command_encoder(&wgpu::CommandEncoderDescriptor { label: Some("frame") });
        rig.step.encode_frame(&FramePlan { steps: 5, slow_down: false }, &mut encoder);
        rig.gpu.queue.submit([encoder.finish()]);
        rig.gpu.device.poll(wgpu::PollType::wait_indefinitely()).unwrap();
        assert_eq!(rig.step.poll(&rig.gpu.device).len(), 1);
    }
    let after = rig.planes();
    let ds = c.get("paint_sigma");
    assert!(close(read(&after, world, 100, 100).sigma, ds, 1e-4), "painted once: {}", read(&after, world, 100, 100).sigma);
    let cells = paint_cells(world, (100, 100), 3);
    assert!(close(rig.booked("mass.painted"), cells * ds, 1e-3), "painted {} for {cells:.3} cells' worth", rig.booked("mass.painted"));
    let b = rig.the_box();
    assert!(b.x0 + b.w >= 103 && b.y0 + b.h >= 103, "the box reaches the painted gas: {b:?}");
}

/// M0-D101 — whole steps (P0–P9, every switch on, as headless builds them) after an edit outside the active box, on a world
/// loaded from a scene, whose cells no object covers hold the floor state (scene.rs) — before M0-D101 they were Σ = 0, which
/// P8 floors only once a box holds them, so a paint there read 0/0 (exit 5) and a box grown over them moved the mass
/// invariant by Σ_floor a cell against the ledger's floor outside the box. Graded over [`AFTER`] steps: every cell of every
/// plane finite, the box holding the edit and its margin from the step that applied it, and §2.9's mass invariant from the
/// ledger to G-CONS's 10⁻⁶ of the grid's mass. M0-D109 (§2.9 [M0-D109]): the energy invariant across the edit's step,
/// less the same step of the same scene run with nothing queued (its twin), within [`EDIT_ENERGY`] of the potential
/// energy the edit brought (`edit_potential`, booked by P2's edit chain) — the twin takes out the scene's own step (its
/// start-up drift is over G-CONS's per-τ_dyn bound with no edit at all, M0-D101); before the term the edit's step moved
/// it by its ΔW. The steps after it are reported: they drift as the twin's.
struct Whole {
    gpu: Gpu,
    world: WorldConfig,
    state: State,
    booking: Booking,
    booked: sr_engine::ledger::BookedReader,
    step: Step,
    ledger: sr_engine::ledger::Ledger,
    physics: Physics,
    elements: Elements,
    steps: u64,
    /// The scene and the vacuum it was built with, for the edit's twin.
    scene: String,
    zero_vacuum: bool,
}

/// The steps run after the edit's.
const AFTER: u32 = 12;
/// G-CONS (§5.3): the mass invariant (§2.9) relative to the grid's mass.
const CONS_MASS: f64 = 1e-6;
/// M0-D110: the edit's Δt against §2.3.3's bound for the painted gas, relative — fixed before the first run: the GPU reads c
/// from the f32 state through the u(x) table (TABLE_TOL) and ε_th's subtraction (THERMAL_TOL), and c is their square root;
/// the measured miss it guards against was ×6 (0.447 against ≈ 0.07).
const CFL_TOL: f64 = 1e-3;
/// M0-D109: the energy invariant across the edit's step, less its twin's, relative to |edit_potential| — the lead's
/// «Twin-differenced, 2e-2 (Recommended)», 2026-11-05, ruled before the term's first run: the ledger's W is ½ m φ with
/// φ from the step's start, so it lags the step's own motion by half — the hot paint's first step in an empty world,
/// −0.016 of its ΔW −1.64 (1.0 %, M0-D101) — which no term books; a dropped term reads 100 %, a dropped half ≈ 50 %.
const EDIT_ENERGY: f64 = 2e-2;

/// What an edit's run measured: the mass it booked (painted + preset_dropped) and the mass invariant's drift; the state
/// before the edit's step, the Δt that step would have taken from the step before (P9's) and the one it took, and the
/// mass its vacuum resets booked (§2.9: < 0 is mass the floor put back).
struct Graded {
    added: f64,
    mass_drift: f64,
    before: Vec<f32>,
    pre_dt: f32,
    edit_dt: f32,
    edit_vacuum_reset: f64,
}

impl Whole {
    /// `scene`'s world on the GPU with P0's edits. `zero_vacuum`: the cells no object covers at Σ = 0, at rest, as a dump
    /// made before M0-D101 holds them.
    fn new(scene: &str, zero_vacuum: bool) -> Whole {
        Whole::build(scene, zero_vacuum, true)
    }

    /// [`Whole::new`], P0's edits built only when `edits`.
    fn build(scene_text: &str, zero_vacuum: bool, edits: bool) -> Whole {
        use sr_engine::step::{heat::HeatSetup, nuheat::NuHeatSetup, react::ReactSetup};
        let gpu = device();
        let elements = Elements::shipped().unwrap();
        let scene = Scene::parse(scene_text, &elements).unwrap();
        let (physics, world) = (scene.physics().unwrap(), scene.world);
        let (mut planes, _) = scene.planes(world, &physics, &elements).unwrap();
        let n = world.cells();
        let floor = physics.get("sigma_floor").unwrap() as f32;
        if zero_vacuum {
            for i in 0..n {
                if planes[i] > floor {
                    continue;
                }
                planes[i] = 0.0;
                planes[3 * n + i] = 0.0;
            }
        }
        let state = State::new(&gpu.device, world).unwrap();
        state.upload(&gpu.queue, &planes).unwrap();
        let booking = Booking::new(&gpu.device, world).unwrap();
        let (eos, side) = (EosGpu::new(&gpu.device, &physics, &elements), SideFields::new(&gpu.device, world).unwrap());
        let reactions = sr_physics::registry::Reactions::shipped(&elements, &physics).unwrap();
        let passes = Passes { mode: BoxMode::Fit, gravity: Some(&side), hydro: Some(scene.edge) };
        let heat = HeatSetup { side: &side, test: scene.test };
        let react = ReactSetup { reactions: &reactions, test: scene.test, neutrinos: true, side: &side };
        let (sinks, nuheat) = (SinkSetup { side: &side }, NuHeatSetup { side: &side });
        let step = Step::with_neutrino_heating(&gpu.device, &state, &booking, &eos, &physics, &passes, Some(&heat), Some(&react), Some(&sinks), Some(&nuheat))
            .unwrap();
        let step = if edits { step.with_edits(&gpu.device, &state, &booking, &eos, &physics) } else { step };
        let ledger = sr_engine::ledger::Ledger::new(world, &physics);
        let booked = sr_engine::ledger::BookedReader::new(&gpu.device, &booking, edits);
        let scene = scene_text.to_string();
        Whole { gpu, world, state, booking, booked, step, ledger, physics, elements, steps: 0, scene, zero_vacuum }
    }

    /// One step, then the ledger as headless keeps it: started after the first step, updated after each one.
    fn step(&mut self) {
        let (device, queue) = (&self.gpu.device, &self.gpu.queue);
        self.step.run(device, queue, 1);
        device.poll(wgpu::PollType::wait_indefinitely()).unwrap();
        self.steps += 1;
        let dt = self.step.read_dt(device, queue);
        assert!(dt.non_finite.is_none(), "step {}: the guard found {:?}", self.steps - 1, dt.non_finite);
        let booked = sr_engine::ledger::take_booked(device, queue, &self.booking, &self.booked);
        let summary = self.step.summarise(device, queue);
        let at = sr_engine::ledger::At { step: self.steps, sim_time: dt.sim_time };
        if self.ledger.start().is_none() {
            self.ledger.restart(&summary, at);
        } else {
            self.ledger.update(&summary, &booked, at);
        }
    }

    /// Runs one step, queues `edit` and runs its step, asserts the box holds the edit's cells `[lo, hi)` grown by the
    /// margin, runs [`AFTER`] more and asserts every cell finite; prints the ledger's mass and energy, and grades the energy
    /// invariant across the edit's step against its twin's ([`EDIT_ENERGY`]).
    fn edit_and_run(&mut self, edit: Edit, lo: [u32; 2], hi: [u32; 2], what: &str) -> Graded {
        assert_eq!(self.steps, 0, "{what}: the edit's run starts on a fresh world, as its twin does");
        // The twin: the same scene, P0 built, nothing queued — its second step is the edit's step without the edit.
        let twin_step = {
            let mut twin = Whole::new(&self.scene, self.zero_vacuum);
            twin.step();
            twin.step();
            let (s, e) = (twin.ledger.start().unwrap(), twin.ledger.last().unwrap());
            e.energy.invariant() - s.energy.invariant()
        };
        self.step();
        let before = self.state.readback(&self.gpu.device, &self.gpu.queue);
        let pre_dt = self.step.read_dt(&self.gpu.device, &self.gpu.queue).dt_next;
        self.step.queue_edit(&self.gpu.queue, &edit).unwrap();
        self.step();
        let edit_dt = self.step.read_dt(&self.gpu.device, &self.gpu.queue).dt;
        let edited = self.ledger.last().unwrap().clone();
        let b = self.step.read_box(&self.gpu.device, &self.gpu.queue);
        let (w, h) = (self.world.width, self.world.height);
        assert!(
            b.x0 <= lo[0].saturating_sub(8) && b.y0 <= lo[1].saturating_sub(8) && b.x0 + b.w >= (hi[0] + 8).min(w) && b.y0 + b.h >= (hi[1] + 8).min(h),
            "{what}: the box {b:?} holds the edit's cells {lo:?}..{hi:?} and their margin"
        );
        for _ in 0..AFTER {
            self.step();
        }
        let planes = self.state.readback(&self.gpu.device, &self.gpu.queue);
        let n = self.world.cells();
        if let Some(i) = planes.iter().position(|v| !v.is_finite()) {
            panic!("{what}: cell ({}, {}) channel {} is {} after {} steps", (i % n) as u32 % w, (i % n) as u32 / w, i / n, planes[i], self.steps);
        }
        let (s, e) = (self.ledger.start().unwrap(), self.ledger.last().unwrap());
        let mass_drift = (e.mass.invariant() - s.mass.invariant()).abs() / e.mass.grid;
        let edit_vacuum_reset = edited.mass.vacuum_reset - s.mass.vacuum_reset;
        let edit_step = edited.energy.invariant() - s.energy.invariant();
        let edit_potential = edited.energy.edit_potential - s.energy.edit_potential;
        let energy_miss = (edit_step - twin_step).abs() / edit_potential.abs();
        println!(
            "{what}: steps {}..{}, sim time {:.4}, the edit's Δt {edit_dt:.4} (P9's before it {pre_dt:.4}), its vacuum_reset \
             {edit_vacuum_reset:.3e}, box {b:?}; mass {:.6e}, invariant drift {mass_drift:.3e} of it \
             (painted {:.6e}, preset_dropped {:.6e}, vacuum_reset {:.3e}); energy invariant: the edit's step {edit_step:.4e} \
             against its twin's {twin_step:.4e} — {energy_miss:.3e} of edit_potential {edit_potential:.4e} (bound {EDIT_ENERGY:.0e}; \
             ΔW {:.4e}); the {AFTER} steps after it {:.4e} of |W| {:.4e} (tools {:.4e}, floor_added {:.4e}, radiated {:.4e})",
            s.at.step,
            e.at.step,
            e.at.sim_time - s.at.sim_time,
            e.mass.grid,
            e.mass.painted,
            e.mass.preset_dropped,
            e.mass.vacuum_reset,
            edited.energy.potential - s.energy.potential,
            e.energy.invariant() - edited.energy.invariant(),
            e.energy.potential.abs(),
            e.energy.tools,
            e.energy.floor_added,
            e.energy.radiated,
        );
        assert!(
            energy_miss <= EDIT_ENERGY,
            "{what}: the energy invariant across the edit's step {edit_step:.6e} against its twin's {twin_step:.6e}: {energy_miss:.3e} \
             of edit_potential {edit_potential:.6e} (bound {EDIT_ENERGY:.0e})"
        );
        Graded { added: e.mass.painted + e.mass.preset_dropped, mass_drift, before, pre_dt, edit_dt, edit_vacuum_reset }
    }

    /// The planes and the Δt record (Δt_n, Δt_{n+1}, the sim time, the steps begun), as bits.
    fn bits(&self) -> (Vec<u32>, [u64; 4]) {
        let dt = self.step.read_dt(&self.gpu.device, &self.gpu.queue);
        let planes = self.state.readback(&self.gpu.device, &self.gpu.queue).iter().map(|v| v.to_bits()).collect();
        (planes, [u64::from(dt.dt.to_bits()), u64::from(dt.dt_next.to_bits()), dt.sim_time.to_bits(), dt.steps])
    }
}

/// §2.3.3's bound for the gas a paint of `species` about `cell` leaves: C over the largest r_h = (|u| + c)/Δx + (|v| + c)/Δy
/// of the brush's cells, each the f64 deposit ([`deposit_ref`]) on the cell as `before` holds it, ε_th floored at T_floor/μ.
fn paint_bound(run: &Whole, before: &[f32], cell: (u32, u32), radius: u32, species: usize) -> f64 {
    let c = constants();
    let xp = one_hot(species);
    let eps_p = c.get("paint_t") * c.inv_mu(&xp);
    let rate = |p: &Cell| {
        let k = c.elements.composition(&p.x);
        let eps = eps_th(&c, p).max(c.get("t_floor") * k.inv_mu);
        let speed = Eos::wave_speed_sq(p.sigma, c.eos.pi(p.sigma, eps, k.y_e, p.x[N_SPECIES - 1])).max(0.0).sqrt();
        (p.mom[0] / p.sigma).abs() + (p.mom[1] / p.sigma).abs() + 2.0 * speed
    };
    let (w, h) = (run.world.width, run.world.height);
    let top = (0..h)
        .flat_map(|y| (0..w).map(move |x| (x, y)))
        .filter(|&(x, y)| in_disk(x, y, cell, radius))
        .map(|(x, y)| (x, y, c.get("paint_sigma") * paint_edge(x, y, cell, radius)))
        .map(|(x, y, ds)| rate(&deposit_ref(&c, &read(before, run.world, x, y), ds, &xp, eps_p)))
        .fold(0.0, f64::max);
    c.get("cfl") / top
}

/// M0-D110's grades of a paint's step into a slow box: the box stepped slower than the paint's bound (else the case proves
/// nothing — a hot box hides the fault), the edit's Δt at or under that bound, and no mass put back by its vacuum resets.
fn assert_paint_step_holds(run: &Whole, g: &Graded, cell: (u32, u32), radius: u32, what: &str) {
    let bound = paint_bound(run, &g.before, cell, radius, SP_H);
    println!("{what}: §2.3.3's bound for the painted gas {bound:.4}");
    assert!(f64::from(g.pre_dt) > 2.0 * bound, "{what}: P9's Δt before the paint {} is not slow against its bound {bound}", g.pre_dt);
    assert!(f64::from(g.edit_dt) <= bound * (1.0 + CFL_TOL), "{what}: the paint's step took Δt {} over its bound {bound}", g.edit_dt);
    assert!(g.edit_vacuum_reset >= 0.0, "{what}: the paint's step put back {:.3e} through its vacuum resets", -g.edit_vacuum_reset);
}

/// A 128 × 128 bounce world of `objects` (every switch on: a key left out is on).
fn scene_128(objects: &str) -> String {
    format!(r#"{{"version": 1, "world": {{"width": 128, "height": 128, "edge": "bounce"}}, "objects": [{objects}]}}"#)
}

/// The mass a brush of `radius` about `cell` paints in `world`.
fn brush_mass(run: &Whole, cell: (u32, u32), radius: u32) -> f64 {
    paint_cells(run.world, cell, radius) * run.physics.get("paint_sigma").unwrap()
}

#[test]
fn whole_steps_after_a_paint_outside_a_stars_box_stay_finite_and_balanced() {
    // A warm H disk at (32, 32) — its box ends near x, y 48 — and a paint at (96, 96), all of it outside the box.
    let mut run = Whole::new(&scene_128(r#"{"kind": "disk", "x": 32, "y": 32, "a": 10, "sigma_c": 0.5, "t": 1.0, "composition": {"H": 1.0}}"#), false);
    let g = run.edit_and_run(Edit::Paint { cell: [96, 96], radius: 8, species: SP_H }, [88, 88], [105, 105], "paint beside a star");
    assert!(close(g.added, brush_mass(&run, (96, 96), 8), 1e-4), "painted {}: the paint landed", g.added);
    assert!(g.mass_drift <= CONS_MASS, "mass invariant drift {:.3e} of the grid's mass", g.mass_drift);
}

/// M0-D110: the first stroke's step steps on the painted gas's bound — before it, on the floor gas's 0.447 (CFL ≈ 1.3), its
/// vacuum resets put back 4.7 % of the paint.
#[test]
fn whole_steps_after_a_paint_into_an_empty_world_stay_finite_and_balanced() {
    // No object: the box is empty until the paint (Δt is the floor gas's, §0.5 [M0-D96]); the first stroke is all outside it.
    let mut run = Whole::new(&scene_128(""), false);
    let what = "paint into an empty world";
    let g = run.edit_and_run(Edit::Paint { cell: [64, 64], radius: 8, species: SP_H }, [56, 56], [73, 73], what);
    assert!(close(g.added, brush_mass(&run, (64, 64), 8), 1e-4), "painted {}: the paint landed", g.added);
    assert!(g.mass_drift <= CONS_MASS, "mass invariant drift {:.3e} of the grid's mass", g.mass_drift);
    assert_paint_step_holds(&run, &g, (64, 64), 8, what);
}

/// M0-D110: a paint queued before the first step re-makes step 0's Δt too — the initial state's reduction ran before it
/// (M0-T76's «edits queued before the first step apply after the initial Δt reduction»).
#[test]
fn a_paint_queued_before_the_first_step_steps_on_its_bound() {
    let mut run = Whole::new(&scene_128(""), false);
    let before = run.state.readback(&run.gpu.device, &run.gpu.queue);
    run.step.queue_edit(&run.gpu.queue, &Edit::Paint { cell: [64, 64], radius: 8, species: SP_H }).unwrap();
    run.step();
    let dt = run.step.read_dt(&run.gpu.device, &run.gpu.queue).dt;
    let bound = paint_bound(&run, &before, (64, 64), 8, SP_H);
    println!("paint before step 0: Δt_0 {dt:.4}, §2.3.3's bound for the painted gas {bound:.4}");
    assert!(f64::from(dt) <= bound * (1.0 + CFL_TOL), "step 0 took Δt {dt} over the paint's bound {bound}");
}

/// A cold H disk (T_floor, Σ_c 0.005) wider than the brush. Thin, because cold is not enough: at Σ_c 0.05 the electrons'
/// cold pressure alone gives c ≈ 1.5, and the box stepped at 0.133 against the paint's 0.087 (M0-D110's first run).
const COLD_DISK: &str = r#"{"kind": "disk", "x": 64, "y": 64, "a": 20, "sigma_c": 0.005, "t": 0.05, "composition": {"H": 1.0}}"#;

/// M0-D110's adversarial case: a paint into a box of cold gas, whose Δt is as slow as the floor's — inside the box, so P0
/// re-fits nothing and the re-reduction runs over the box as it stood.
#[test]
fn whole_steps_after_a_paint_into_a_cold_box_step_on_the_paints_bound() {
    let mut run = Whole::new(&scene_128(COLD_DISK), false);
    let what = "paint into a cold box";
    let g = run.edit_and_run(Edit::Paint { cell: [64, 64], radius: 8, species: SP_H }, [56, 56], [73, 73], what);
    assert!(close(g.added, brush_mass(&run, (64, 64), 8), 1e-4), "painted {}: the paint landed", g.added);
    assert!(g.mass_drift <= CONS_MASS, "mass invariant drift {:.3e} of the grid's mass", g.mass_drift);
    assert_paint_step_holds(&run, &g, (64, 64), 8, what);
}

/// M0-D270's stroke (walk 2, reports/walk2.md TW2-W14: painted at 725 K, its rim read 1,380–1,410 K seven steps later): five H
/// dabs of radius 8, 10 cells apart, each this many frames of the held brush (Σ 0.36), in an empty world.
const STROKE_FRAMES: f32 = 18.0;
const STROKE_STEPS: u32 = 7;
/// The stroke's hottest cell, in sandbox temperature (the paint lands at 2.0), fixed before the first run from M0-D269's twin at
/// step 7: 2.11 under the fading edge, 3.43 under a hard one.
const STROKE_T_MAX: f64 = 2.4;
/// The cells graded: Σ at least a tenth of a dab's.
const STROKE_SIGMA: f64 = 0.036;

/// M0-D270 (§0.5 [M0-D270]): whole steps after a painted stroke, at each of which its hottest cell stays under
/// [`STROKE_T_MAX`]. A brush that lays its whole ΔΣ up to its last cell heats the rim: gas ending in vacuum within one cell
/// turns its cold energy into heat in P4's fluxes.
#[test]
fn a_painted_stroke_does_not_glow_at_its_edge() {
    let c = constants();
    let mut run = Whole::new(&scene_128(""), false);
    for k in 0..5 {
        let dab = Edit::Paint { cell: [44 + 10 * k, 64], radius: 8, species: SP_H };
        run.step.queue_held(&run.gpu.queue, &dab, STROKE_FRAMES).unwrap();
    }
    let hottest: Vec<(f64, u32, u32, f64)> = (0..STROKE_STEPS)
        .map(|_| {
            run.step();
            let planes = run.state.readback(&run.gpu.device, &run.gpu.queue);
            let top = (0..run.world.height)
                .flat_map(|y| (0..run.world.width).map(move |x| (x, y)))
                .map(|(x, y)| (x, y, read(&planes, run.world, x, y)))
                .filter(|(_, _, cell)| cell.sigma >= STROKE_SIGMA)
                .map(|(x, y, cell)| (eps_th(&c, &cell) / c.inv_mu(&cell.x), x, y, cell.sigma))
                .max_by(|a, b| a.0.total_cmp(&b.0))
                .expect("no cell at the stroke's Σ: it never landed");
            let dt = run.step.read_dt(&run.gpu.device, &run.gpu.queue).dt;
            println!("stroke: step {}, Δt {dt:.4}, hottest {:.3} at ({}, {}), Σ {:.4}", run.steps, top.0, top.1, top.2, top.3);
            top
        })
        .collect();
    for (i, (t, x, y, sigma)) in hottest.into_iter().enumerate() {
        assert!(t < STROKE_T_MAX, "step {}: the stroke's hottest cell is at {t:.3}, ({x}, {y}), Σ {sigma:.4} (bound {STROKE_T_MAX}): its edge glows", i + 1);
    }
}

/// M0-D110: only a step that paints or drops re-makes its Δt — a run of whole steps with nothing queued is, bit for bit,
/// the run of a step built without P0's edits: every plane, Δt_n, Δt_{n+1}, the sim time and the steps begun.
#[test]
fn whole_steps_without_an_edit_keep_their_bits() {
    let scene = scene_128(COLD_DISK);
    let (mut with, mut without) = (Whole::build(&scene, false, true), Whole::build(&scene, false, false));
    for _ in 0..AFTER + 2 {
        with.step();
        without.step();
    }
    let ((p1, d1), (p0, d0)) = (with.bits(), without.bits());
    assert_eq!(d1, d0, "the Δt records (Δt_n, Δt_{{n+1}}, sim time, steps as bits) after {} steps", AFTER + 2);
    if let Some(i) = p1.iter().zip(&p0).position(|(a, b)| a != b) {
        let n = with.world.cells();
        panic!("cell {} channel {}: {:#x} with P0's edits, {:#x} without", i % n, i / n, p1[i], p0[i]);
    }
}

#[test]
fn whole_steps_after_a_preset_drop_outside_the_box_stay_finite_and_balanced() {
    // A small disk at (48, 48) of a 256 × 256 world and a Sun-like cloud dropped on (176, 176): its 40-cell radius is outside
    // the disk's box.
    let mut run = Whole::new(
        r#"{"version": 1, "world": {"width": 256, "height": 256, "edge": "bounce"},
            "objects": [{"kind": "disk", "x": 48, "y": 48, "a": 10, "sigma_c": 0.5, "t": 1.0, "composition": {"H": 1.0}}]}"#,
        false,
    );
    let drop = Edit::drop_preset("sun", UNIT_MASS, [176, 176], run.world, &run.physics, &run.elements).unwrap();
    let Edit::DropPreset(cloud) = &drop else { unreachable!() };
    // The cloud's cells at or above Σ_vac, the ones the box fits.
    let vac = run.physics.get("sigma_vac").unwrap();
    let gas: Vec<(u32, u32)> = (0..cloud.h)
        .flat_map(|y| (0..cloud.w).map(move |x| (x, y)))
        .filter(|&(x, y)| f64::from(cloud.sigma[(y * cloud.w + x) as usize]) >= vac)
        .map(|(x, y)| (cloud.x0 + x, cloud.y0 + y))
        .collect();
    let lo = [gas.iter().map(|c| c.0).min().unwrap(), gas.iter().map(|c| c.1).min().unwrap()];
    let hi = [gas.iter().map(|c| c.0).max().unwrap() + 1, gas.iter().map(|c| c.1).max().unwrap() + 1];
    assert!(lo[0] >= 56 + 8 && lo[1] >= 56 + 8, "the cloud {lo:?} lies outside the disk's box");
    let g = run.edit_and_run(drop, lo, hi, "preset drop beside a star");
    assert!(close(g.added, UNIT_MASS, 1e-5), "preset_dropped {} against the cloud's mass {UNIT_MASS}", g.added);
    assert!(g.mass_drift <= CONS_MASS, "mass invariant drift {:.3e} of the grid's mass", g.mass_drift);
}

/// A dump made before M0-D101 holds Σ = 0 outside every box: the paint there is finite too (edit.wgsl `deposit`). Its mass
/// invariant moves by Σ_floor a cell the box grows over (the ledger's floor outside the box) and is not graded.
#[test]
fn whole_steps_after_a_paint_on_an_older_dumps_zero_vacuum_stay_finite() {
    let mut run = Whole::new(&scene_128(""), true);
    let g = run.edit_and_run(Edit::Paint { cell: [64, 64], radius: 8, species: SP_H }, [56, 56], [73, 73], "paint on Σ = 0 vacuum");
    assert!(close(g.added, brush_mass(&run, (64, 64), 8), 1e-4), "painted {}: the paint landed", g.added);
}

// M0-D255 (§0.5 [M0-D255]) — edits with no step, the paused clock's: `Step::apply_edits` records P0 alone (its re-fit,
// Δt's re-reduction and P2's edit chain with it) and empties the queue. Walk 1 (reports/walk1.md TW-W6, W14): paused, a
// brush held 1 s showed nothing, one Step then applied one frame's paint, and Heat's 1 s held came out ×1.57 once — the
// queue's eight frames, the rest refused.

/// The disk of the first whole-step case and its paint at (96, 96), outside the disk's box.
const PAUSED_DISK: &str = r#"{"kind": "disk", "x": 32, "y": 32, "a": 10, "sigma_c": 0.5, "t": 1.0, "composition": {"H": 1.0}}"#;
/// Frames of a held tool while paused: past the queue's [`MAX_EDITS`].
const HELD_FRAMES: usize = 20;

impl Whole {
    /// `Step::apply_edits` in a submission of its own, waited for: whether it recorded.
    fn apply(&self) -> bool {
        let mut encoder = self.gpu.device.create_command_encoder(&wgpu::CommandEncoderDescriptor { label: Some("edits") });
        let applied = self.step.apply_edits(&mut encoder);
        self.gpu.queue.submit([encoder.finish()]);
        self.gpu.device.poll(wgpu::PollType::wait_indefinitely()).unwrap();
        applied
    }

    /// The Δt record's sim time and steps begun, as bits — what a paused edit leaves alone.
    fn clock(&self) -> [u64; 2] {
        let d = self.bits().1;
        [d[2], d[3]]
    }
}

/// Paused, a paint lands at once and no step runs: the brush's cells hold the paint before any step, the sim time and the
/// steps begun unchanged, the box holding it. The step after it then runs as the paint's own step would have (the twin,
/// queued and stepped as before): every plane, the Δt record and the ledger's record bit for bit — the booking (painted,
/// tools, edit_potential on φ of the edited state) and Δt's re-reduction (§0.5 [M0-D110]) done once, in the edit pass.
#[test]
fn a_paused_paint_lands_at_once_with_no_step_as_on_its_own_step() {
    let scene = scene_128(PAUSED_DISK);
    let (mut paused, mut stepped) = (Whole::new(&scene, false), Whole::new(&scene, false));
    let paint = Edit::Paint { cell: [96, 96], radius: 8, species: SP_H };
    paused.step();
    stepped.step();
    let (clock, before) = (paused.clock(), paused.state.readback(&paused.gpu.device, &paused.gpu.queue));
    paused.step.queue_edit(&paused.gpu.queue, &paint).unwrap();
    assert!(paused.apply(), "the paint applied with no step");
    assert!(!paused.apply(), "a second call with nothing queued records nothing");
    let after = paused.state.readback(&paused.gpu.device, &paused.gpu.queue);
    let ds = paused.physics.get("paint_sigma").unwrap();
    let (was, now) = (read(&before, paused.world, 96, 96).sigma, read(&after, paused.world, 96, 96).sigma);
    assert!(close(now - was, ds, 1e-4), "the brush's centre Σ {was} → {now} before any step: + paint_sigma {ds}");
    assert_eq!(paused.clock(), clock, "sim time and steps begun (bits) unchanged by the edit");
    let b = paused.step.read_box(&paused.gpu.device, &paused.gpu.queue);
    assert!(b.x0 <= 88 && b.y0 <= 88 && b.x0 + b.w >= 105 && b.y0 + b.h >= 105, "the box {b:?} holds the paint before any step");
    paused.step();
    stepped.step.queue_edit(&stepped.gpu.queue, &paint).unwrap();
    stepped.step();
    let ((p1, d1), (p0, d0)) = (paused.bits(), stepped.bits());
    assert_eq!(d1, d0, "the Δt records (Δt_n, Δt_{{n+1}}, sim time, steps as bits) after the step");
    if let Some(i) = p1.iter().zip(&p0).position(|(a, b)| a != b) {
        let n = paused.world.cells();
        panic!("cell {} channel {}: {:#x} painted while paused, {:#x} painted on its step", i % n, i / n, p1[i], p0[i]);
    }
    let (l1, l0) = (paused.ledger.last().unwrap(), stepped.ledger.last().unwrap());
    println!(
        "paused paint: painted {:.6e}, tools {:.6e}, edit_potential {:.6e}; on its step {:.6e}, {:.6e}, {:.6e}",
        l1.mass.painted, l1.energy.tools, l1.energy.edit_potential, l0.mass.painted, l0.energy.tools, l0.energy.edit_potential
    );
    assert!(l1.energy.edit_potential != 0.0, "edit_potential booked");
    assert_eq!(l1, l0, "the ledger's record after the step, every term");
}

/// Paused, a held tool lands every frame: Heat held [`HELD_FRAMES`] frames, each frame's edit applied with no step, none
/// refused for a full queue, ε_th at the brush's centre × heat_factor^frames (§1.12), the clock unchanged.
#[test]
fn a_paused_held_tool_lands_every_frame_past_the_queues_eight() {
    let mut run = Whole::new(&scene_128(PAUSED_DISK), false);
    run.step();
    let c = constants();
    let (clock, before) = (run.clock(), run.state.readback(&run.gpu.device, &run.gpu.queue));
    for frame in 0..HELD_FRAMES {
        run.step.queue_edit(&run.gpu.queue, &Edit::Heat { cell: [32, 32], radius: 4 }).unwrap_or_else(|e| panic!("frame {frame}: {e}"));
        assert!(run.apply(), "frame {frame}: the heat applied with no step");
    }
    let after = run.state.readback(&run.gpu.device, &run.gpu.queue);
    let (was, now) = (eps_th(&c, &read(&before, run.world, 32, 32)), eps_th(&c, &read(&after, run.world, 32, 32)));
    let want = c.get("heat_factor").powi(HELD_FRAMES as i32);
    println!("paused heat held {HELD_FRAMES} frames: ε_th {was:.6e} → {now:.6e}, × {:.6} against × {want:.6}", now / was);
    assert!(close(now / was, want, 1e-3), "ε_th × {} after {HELD_FRAMES} frames, against heat_factor^{HELD_FRAMES} = {want}", now / was);
    assert_eq!(run.clock(), clock, "sim time and steps begun (bits) unchanged by the edits");
}

/// M0-D262 (walk 2, TW2-W4: Heat held 0.25 s at 390 fps read «over 3.3 billion K»): a tool's strength follows the time held,
/// not the frames drawn. Paused, Heat and the Brush held 1 s at 60 fps (60 records of one 1/60-s share) and at 390 fps (390 of
/// 60/390, as `left::Hold` gives them) leave the same cell: ε_th × heat_factor⁶⁰ and Σ + 60 × paint_sigma on both, within
/// 1e-3. A share that is not a held time is refused.
#[test]
fn a_held_tool_acts_per_second_held_at_60_and_390_fps() {
    let c = constants();
    let held = |fps: u32| -> (f64, f64) {
        let mut run = Whole::new(&scene_128(PAUSED_DISK), false);
        run.step();
        let before = run.state.readback(&run.gpu.device, &run.gpu.queue);
        let share = 60.0 / fps as f32;
        for frame in 0..fps {
            for edit in [Edit::Heat { cell: [32, 32], radius: 4 }, Edit::Paint { cell: [96, 96], radius: 4, species: SP_H }] {
                run.step.queue_held(&run.gpu.queue, &edit, share).unwrap_or_else(|e| panic!("{fps} fps, frame {frame}: {e}"));
            }
            assert!(run.apply(), "{fps} fps, frame {frame}: applied with no step");
        }
        let after = run.state.readback(&run.gpu.device, &run.gpu.queue);
        let heat = eps_th(&c, &read(&after, run.world, 32, 32)) / eps_th(&c, &read(&before, run.world, 32, 32));
        let painted = read(&after, run.world, 96, 96).sigma - read(&before, run.world, 96, 96).sigma;
        assert_eq!(
            run.step.queue_held(&run.gpu.queue, &Edit::Heat { cell: [32, 32], radius: 4 }, f32::NAN),
            Err(EditError::Invalid("share NaN is not a held time".to_string()))
        );
        (heat, painted)
    };
    let (want_heat, want_paint) = (c.get("heat_factor").powi(60), 60.0 * c.get("paint_sigma"));
    for fps in [60, 390] {
        let (heat, painted) = held(fps);
        println!("held 1 s at {fps} fps: ε_th × {heat:.6} against × {want_heat:.6}, Σ + {painted:.6} against + {want_paint:.6}");
        assert!(close(heat, want_heat, 1e-3), "{fps} fps: ε_th × {heat} after 1 s held, against heat_factor^60 = {want_heat}");
        assert!(close(painted, want_paint, 1e-3), "{fps} fps: Σ + {painted} after 1 s held, against 60 × paint_sigma = {want_paint}");
    }
}

// M0-D277 (§0.5 [M0-D277]) — a fast stroke painted beads: one disk a frame at the pointer, so a radius-8 stroke broke above
// ≈ 1,000 px/s at 60 fps (walk 4, reports/walk4.md TW4-W5). A held tool that moved sweeps its disk from the last frame's cell
// to this one (`Step::queue_stroke`), the frame's share spread over the swept cells (`stroke_spread`).

const W128: WorldConfig = WorldConfig { width: 128, height: 128 };

/// The squared distance from cell (x, y) to the segment `from` → `to`, in f64: the distance to `from` where they are one.
fn stroke_d2(x: u32, y: u32, from: [u32; 2], to: [u32; 2]) -> f64 {
    let (ax, ay) = (f64::from(from[0]), f64::from(from[1]));
    let (abx, aby) = (f64::from(to[0]) - ax, f64::from(to[1]) - ay);
    let (px, py) = (f64::from(x) - ax, f64::from(y) - ay);
    let len2 = abx * abx + aby * aby;
    let t = if len2 == 0.0 { 0.0 } else { ((px * abx + py * aby) / len2).clamp(0.0, 1.0) };
    (px - t * abx).powi(2) + (py - t * aby).powi(2)
}

/// Whether (x, y) lies within `r` of the stroke — none for a cell within 10⁻³ of its edge, where f32 and f64 may differ.
fn in_stroke(x: u32, y: u32, from: [u32; 2], to: [u32; 2], r: u32) -> Option<bool> {
    let (d2, r2) = (stroke_d2(x, y, from, to), f64::from(r * r));
    ((d2 - r2).abs() > 1e-3).then_some(d2 <= r2)
}

/// The paint share e of (x, y) in a stroke of radius `r` (§0.5 [M0-D270] read from the segment, [M0-D277]).
fn stroke_edge(x: u32, y: u32, from: [u32; 2], to: [u32; 2], r: u32) -> f64 {
    let (d2, rf) = (stroke_d2(x, y, from, to), f64::from(r));
    if d2 > rf * rf {
        return 0.0;
    }
    ((rf + 0.5 - d2.sqrt()) / (0.5 * (rf + 1.0)).min(3.0)).clamp(0.0, 1.0)
}

/// M0-D277: a two-frame Brush stroke whose cells lie 60 apart — the press's first frame still at `from`, the second swept
/// from `from` to `to` — leaves no cell within the radius of the path unpainted, each cell ΔΣ = paint_sigma × (e of the still
/// disk + spread × e of the swept one) within 1e-6, Σ and momentum beyond it bit-identical (P8 floors E everywhere); and the swept frame's total ΔΣ is the
/// still press's (`mass.painted`, within 1e-4): a fast stroke spreads the frame's paint, it does not multiply it (M0-D262).
#[test]
fn a_two_frame_stroke_paints_its_whole_path_and_spreads_the_still_press_paint() {
    let c = constants();
    let (from, to, r) = ([34u32, 60u32], [94u32, 67u32], 8u32);
    let paint = |sweep: bool| -> (Vec<f32>, Vec<f32>, f64) {
        let before = floor_field(W128, &c);
        let rig = Rig::new(&c, W128, &before, true, false);
        let held = |cell: [u32; 2]| Edit::Paint { cell, radius: r, species: SP_H };
        rig.step.queue_held(&rig.gpu.queue, &held(from), 1.0).unwrap();
        if sweep {
            rig.step.queue_stroke(&rig.gpu.queue, &held(to), from, 1.0).unwrap();
        }
        rig.run(1);
        let after = rig.planes();
        let _ = assert_balanced(&rig, &before, &after, rig.booked("mass.painted"), &["energy.tools.painted"], "stroke");
        (before, after, rig.booked("mass.painted"))
    };
    let (_, _, still) = paint(false);
    let (before, after, both) = paint(true);
    let full = c.get("paint_sigma");
    let spread = f64::from((stroke_spread(true, r, from, to)) as f32);
    let (mut swept, mut gaps) = (0, Vec::new());
    for y in 0..W128.height {
        for x in 0..W128.width {
            let got = read(&after, W128, x, y).sigma - read(&before, W128, x, y).sigma;
            match (in_stroke(x, y, from, to, r), in_disk(x, y, (from[0], from[1]), r)) {
                (Some(false), false) => {
                    for ch in [0, 1, 2] {
                        assert_eq!(bits(&before, W128, x, y, ch), bits(&after, W128, x, y, ch), "({x}, {y}) channel {ch} beyond the stroke");
                    }
                }
                (Some(true), _) => {
                    swept += 1;
                    if got <= 0.0 {
                        gaps.push((x, y));
                    }
                    let want = full * (paint_edge(x, y, (from[0], from[1]), r) + spread * stroke_edge(x, y, from, to, r));
                    assert!((got - want).abs() < 1e-6, "({x}, {y}): ΔΣ {got} against {want}");
                }
                _ => {}
            }
        }
    }
    let swept_paint = both - still;
    println!(
        "stroke {from:?} → {to:?}, radius {r}: {swept} cells swept, spread {spread:.6}; painted {swept_paint:.6e} against the still press's {still:.6e}"
    );
    assert!(gaps.is_empty(), "{} cells of the path unpainted, the first {:?}", gaps.len(), &gaps[..gaps.len().min(8)]);
    assert!(swept > 60 * 2 * r as usize, "the stroke swept {swept} cells");
    assert!(close(swept_paint, still, 1e-4), "the swept frame painted {swept_paint}, the still press {still}");
}

/// M0-D277: the Eraser, Heat and Cool sweep the same path — every cell within the radius of the segment erased to the floor
/// state, or its ε_th × heat_factor / cool_factor raised to the spread share (THERMAL_TOL), each frame's dose spread as the
/// Brush's paint; Σ and momentum beyond the stroke bit-identical.
#[test]
fn the_eraser_heat_and_cool_sweep_the_same_path() {
    let c = constants();
    let (from, to, r) = ([20u32, 30u32], [44u32, 34u32], 4u32);
    let floor = floor_field(W64, &c);
    for (tool, edit) in [("erase", Edit::Erase { cell: to, radius: r }), ("heat", Edit::Heat { cell: to, radius: r }), ("cool", Edit::Cool { cell: to, radius: r })] {
        let before = warm_gas(&c);
        let rig = Rig::new(&c, W64, &before, true, false);
        rig.step.queue_stroke(&rig.gpu.queue, &edit, from, 1.0).unwrap();
        rig.run(1);
        let after = rig.planes();
        let share = f64::from(stroke_spread(false, r, from, to) as f32);
        let factor = match tool {
            "heat" => c.get("heat_factor").powf(share),
            "cool" => c.get("cool_factor").powf(share),
            _ => 0.0,
        };
        let mut swept = 0;
        for y in 0..W64.height {
            for x in 0..W64.width {
                match in_stroke(x, y, from, to, r) {
                    Some(false) => {
                        for ch in [0, 1, 2] {
                            assert_eq!(bits(&before, W64, x, y, ch), bits(&after, W64, x, y, ch), "{tool}: ({x}, {y}) channel {ch} beyond the stroke");
                        }
                    }
                    Some(true) => {
                        swept += 1;
                        let (b, a) = (read(&before, W64, x, y), read(&after, W64, x, y));
                        if tool == "erase" {
                            assert_eq!(bits(&after, W64, x, y, 0), bits(&floor, W64, x, y, 0), "erase: ({x}, {y}) Σ {} not the floor", a.sigma);
                        } else {
                            let want = eps_th(&c, &b) * factor;
                            assert!(thermal_close(&a, want, &c), "{tool}: ({x}, {y}) ε_th {} against {want}", eps_th(&c, &a));
                        }
                    }
                    None => {}
                }
            }
        }
        println!("{tool} stroke {from:?} → {to:?}, radius {r}: {swept} cells swept, share {share:.6}");
        assert!(swept > 24 * 2 * r as usize, "{tool}: the stroke swept {swept} cells");
    }
}

/// FNV-1a over the planes' bits: a still press's fingerprint on this adapter.
fn fingerprint(p: &[f32]) -> u64 {
    p.iter().fold(0xcbf2_9ce4_8422_2325u64, |h, v| (h ^ u64::from(v.to_bits())).wrapping_mul(0x0100_0000_01b3))
}

/// M0-D277: a stroke that did not move is the held press, bit for bit — the Brush, the Eraser, Heat and Cool queued through
/// `queue_stroke` from their own cell leave the planes and the booking `queue_held` leaves, and the spread of a still frame
/// is exactly 1. The planes' fingerprint is printed: the same before and after M0-D277's shader on one adapter is a press as
/// it was (tasks/M0-D277.md).
#[test]
fn a_still_stroke_is_the_held_press_bit_for_bit() {
    let c = constants();
    let edits = [
        (Edit::Paint { cell: [30, 34], radius: 6, species: SP_C }, 1.0f32),
        (Edit::Heat { cell: [36, 30], radius: 5 }, 0.75),
        (Edit::Paint { cell: [26, 28], radius: 8, species: SP_H }, 2.5),
        (Edit::Cool { cell: [24, 40], radius: 3 }, 1.0),
        (Edit::Erase { cell: [44, 44], radius: 2 }, 1.0),
    ];
    let run = |stroke: bool| -> (Vec<f32>, Vec<f32>) {
        let rig = Rig::new(&c, W64, &warm_gas(&c), true, false);
        for (edit, share) in &edits {
            let cell = match edit {
                Edit::Paint { cell, .. } | Edit::Erase { cell, .. } | Edit::Heat { cell, .. } | Edit::Cool { cell, .. } => *cell,
                _ => unreachable!(),
            };
            let queued = if stroke { rig.step.queue_stroke(&rig.gpu.queue, edit, cell, *share) } else { rig.step.queue_held(&rig.gpu.queue, edit, *share) };
            queued.unwrap();
        }
        rig.run(1);
        (rig.planes(), rig.booking.readback(&rig.gpu.device, &rig.gpu.queue))
    };
    let (held, held_book) = run(false);
    let (still, still_book) = run(true);
    println!("still press fingerprint: planes {:016x}, booking {:016x}", fingerprint(&held), fingerprint(&held_book));
    assert!(held.iter().zip(&still).all(|(a, b)| a.to_bits() == b.to_bits()), "a still stroke's planes differ from the held press's");
    assert!(held_book.iter().zip(&still_book).all(|(a, b)| a.to_bits() == b.to_bits()), "a still stroke's booking differs");
    for (paint, r) in [(true, 1), (true, 8), (false, 40)] {
        assert_eq!(stroke_spread(paint, r, [5, 7], [5, 7]).to_bits(), 1f64.to_bits(), "a still frame's spread is 1");
    }
}

/// Paused, Clear empties the world at once: every cell the floor state (Σ_floor, at rest), the sinks' count 0, the clock
/// unchanged — the world no longer draws the star until a step (TW-W14).
#[test]
fn a_paused_clear_empties_the_world_with_no_step() {
    let mut run = Whole::new(&scene_128(PAUSED_DISK), false);
    run.step();
    let clock = run.clock();
    run.step.queue_edit(&run.gpu.queue, &Edit::Clear).unwrap();
    assert!(run.apply(), "the clear applied with no step");
    let planes = run.state.readback(&run.gpu.device, &run.gpu.queue);
    let (n, floor) = (run.world.cells(), run.physics.get("sigma_floor").unwrap() as f32);
    for i in 0..n {
        assert!(planes[i] == floor && planes[n + i] == 0.0 && planes[2 * n + i] == 0.0, "cell {i}: Σ {} (floor {floor}), mom ({}, {})", planes[i], planes[n + i], planes[2 * n + i]);
    }
    assert_eq!(run.clock(), clock, "sim time and steps begun (bits) unchanged by the clear");
}

/// The edits wait while a frame is unread — the state may not stand at a step's end (a step's P5 carried over, §0.5
/// [M0-TJ4] (6)) — and land once it is read back.
#[test]
fn paused_edits_wait_for_the_last_frames_read_back() {
    let mut run = Whole::new(&scene_128(PAUSED_DISK), false);
    run.step();
    let mut encoder = run.gpu.device.create_command_encoder(&wgpu::CommandEncoderDescriptor { label: Some("frame") });
    run.step.encode_frame(&FramePlan { steps: 1, slow_down: false }, &mut encoder);
    run.gpu.queue.submit([encoder.finish()]);
    run.step.queue_edit(&run.gpu.queue, &Edit::Paint { cell: [96, 96], radius: 8, species: SP_H }).unwrap();
    assert!(!run.apply(), "refused while the frame is unread");
    run.gpu.device.poll(wgpu::PollType::wait_indefinitely()).unwrap();
    let reports = run.step.poll(&run.gpu.device);
    assert_eq!(reports.len(), 1, "the frame read back");
    assert!(!reports[0].carried, "the frame ended its step");
    assert!(run.apply(), "applied once the frame is read back");
    let planes = run.state.readback(&run.gpu.device, &run.gpu.queue);
    assert!(read(&planes, run.world, 96, 96).sigma > run.physics.get("paint_sigma").unwrap() * 0.99, "the paint landed");
}

/// A step begun before the pause whose P5 carried over (§0.5 [M0-TJ4] (6), forced here with P5's fewest rounds a
/// submission, 8): the edit waits — `apply_edits` refuses mid-step — and `end_carried_step` ends that step as a frame with
/// no new step (the Δt record's sim time and steps begun unchanged: P1 took them when it began), then the edit lands with
/// no step. Measured at M0-D255's first `capture` run: after the Massive preset's 768 forced steps the last frame left a step
/// carried, and the paused drop never landed.
#[test]
fn a_paused_edit_behind_a_carried_step_ends_that_step_then_lands() {
    use sr_engine::step::heat::MIN_ROUNDS;
    let scene = std::fs::read_to_string(std::path::Path::new(env!("CARGO_MANIFEST_DIR")).join("../../scenes/sun_disk.json")).unwrap();
    let mut run = Whole::new(&scene, false);
    run.step();
    run.step.set_heat_rounds(Some(MIN_ROUNDS));
    let frame = |run: &Whole, end: bool| {
        let mut encoder = run.gpu.device.create_command_encoder(&wgpu::CommandEncoderDescriptor { label: Some("frame") });
        let recorded = if end {
            run.step.end_carried_step(false, &mut encoder)
        } else {
            run.step.encode_frame(&FramePlan { steps: 1, slow_down: false }, &mut encoder);
            true
        };
        run.gpu.queue.submit([encoder.finish()]);
        run.gpu.device.poll(wgpu::PollType::wait_indefinitely()).unwrap();
        recorded.then(|| run.step.poll(&run.gpu.device).pop().expect("the frame read back"))
    };
    let carried = (0..64).find(|_| frame(&run, false).unwrap().carried);
    assert!(carried.is_some(), "no frame of 8 rounds left a step carried in 64 frames");
    let clock = run.clock();
    let cell = [40, 40];
    run.step.queue_edit(&run.gpu.queue, &Edit::Paint { cell, radius: 4, species: SP_H }).unwrap();
    let mut ended = 0;
    while !run.apply() {
        let report = frame(&run, true).expect("a carried step to end while the edit waits");
        ended += 1;
        assert!(ended < 64, "the carried step never ended");
        assert_eq!(report.steps_run, u32::from(!report.carried), "a frame that ends the carried step runs no other");
    }
    let planes = run.state.readback(&run.gpu.device, &run.gpu.queue);
    let sigma = read(&planes, run.world, cell[0], cell[1]).sigma;
    println!("carried step ended in {ended} frame(s); the paint at {cell:?}: Σ {sigma:.4e}");
    assert!(ended > 0, "the edit landed without ending the carried step");
    assert!(sigma > run.physics.get("paint_sigma").unwrap() * 0.99, "the paint landed: Σ {sigma}");
    assert_eq!(run.clock(), clock, "sim time and steps begun (bits) unchanged: the carried step had begun");
}

// M0-D261 (§0.5 [M0-D261]) — paused, the state the edits left reaches the observers in a frame with no step
// (`Step::encode_edit_frame`): walk 2 dropped a Sun-like while paused and the star readout said «No star yet» beside the
// cloud until a Step (reports/walk2.md TW2-W3).

/// The block summary's mass.
fn summary_mass(s: &sr_engine::summary::BlockSummary) -> f64 {
    s.blocks.iter().map(|b| f64::from(b.mass)).sum()
}

/// Paused, a Sun-like drop and its frame with no step in one encoder: the frame reads back as no step — none run, nothing
/// advanced, no cut, nothing carried, the sim time and the steps begun the last step's, as bits — with the summary of the
/// dropped state (the cloud's mass in it; every block's mass the state's own summary's, bit for bit). An edit after it
/// lands before its readback: a frame with no step leaves no step unended, so nothing waits for it.
#[test]
fn a_paused_drop_reads_back_in_a_frame_with_no_step() {
    let mut run = Whole::new(
        r#"{"version": 1, "world": {"width": 256, "height": 256, "edge": "bounce"},
            "objects": [{"kind": "disk", "x": 48, "y": 48, "a": 10, "sigma_c": 0.5, "t": 1.0, "composition": {"H": 1.0}}]}"#,
        false,
    );
    run.step();
    let clock = run.clock();
    let before = summary_mass(&run.step.summarise(&run.gpu.device, &run.gpu.queue));
    let drop = Edit::drop_preset("sun", UNIT_MASS, [176, 176], run.world, &run.physics, &run.elements).unwrap();
    run.step.queue_edit(&run.gpu.queue, &drop).unwrap();
    let mut encoder = run.gpu.device.create_command_encoder(&wgpu::CommandEncoderDescriptor { label: Some("frame") });
    assert!(run.step.apply_edits(&mut encoder), "the drop applied with no step");
    run.step.encode_edit_frame(&mut encoder);
    run.gpu.queue.submit([encoder.finish()]);
    run.step.queue_edit(&run.gpu.queue, &Edit::Heat { cell: [48, 48], radius: 4 }).unwrap();
    assert!(run.apply(), "an edit after the frame with no step lands before its readback");
    let frames = run.step.poll_frames(&run.gpu.device);
    assert_eq!(frames.len(), 1, "the frame with no step read back");
    let r = &frames[0].report;
    assert_eq!((r.steps_run, r.advanced, r.latch_fired, r.carried), (0, 0.0, None, false), "no step: {r:?}");
    assert_eq!([r.sim_time.to_bits(), r.steps], clock, "the sim time and the steps begun (bits): the last step's");
    assert_eq!(run.clock(), clock, "and the Δt record's, unchanged");
    let after = summary_mass(&frames[0].summary);
    let state = run.step.summarise(&run.gpu.device, &run.gpu.queue);
    println!("paused drop: summary mass {before:.6e} → {after:.6e} (+{:.6e}, the cloud {UNIT_MASS:.6e})", after - before);
    assert!(close(after - before, UNIT_MASS, 1e-3), "the summary holds the cloud: +{} against {UNIT_MASS}", after - before);
    let masses = |s: &sr_engine::summary::BlockSummary| s.blocks.iter().map(|b| b.mass.to_bits()).collect::<Vec<_>>();
    assert_eq!((frames[0].summary.origin, frames[0].summary.columns), (state.origin, state.columns), "the edited state's box");
    assert!(masses(&frames[0].summary) == masses(&state), "every block's mass the edited state's own, bit for bit");
}

/// M1-T14 (m1_contrat.md §1.9, G-SPIN): a cloud dropped with a spin into a running game is the loaded one — Σ, momentum and
/// E of `Scene::planes`'s turning cloud at the same centre and β, all of its energy in `energy.tools.preset`.
#[test]
fn a_spinning_drop_is_the_loaded_cloud() {
    let c = constants();
    let world = WorldConfig::new(256, 256).unwrap();
    let before = floor_field(world, &c);
    let rig = Rig::new(&c, world, &before, true, false);
    rig.queue(Edit::drop_preset_spinning("sun", UNIT_MASS, SPIN_SHARE, [128, 128], world, &c.physics, &c.elements).unwrap());
    rig.run(1);
    let after = rig.planes();

    let mut scene = Scene::preset_mass("sun", UNIT_MASS, world).unwrap();
    scene.objects = vec![Object::Preset { preset: "sun".into(), x: 128.5, y: 128.5, mass: UNIT_MASS, spin: SPIN_SHARE }];
    let (want, _) = scene.planes(world, &c.physics, &c.elements).unwrap();
    let n = world.cells();
    let mut fastest = 0f64;
    for i in 0..n {
        let w = f64::from(want[i]);
        if w < 1e-3 {
            continue;
        }
        let s = f64::from(after[i]) - c.get("sigma_floor");
        assert!((s - w).abs() <= 1e-6 * w + 2e-7, "cell {i}: Σ {s} against the scene's {w}");
        for ch in [1, 2] {
            let (a, b) = (f64::from(after[ch * n + i]), f64::from(want[ch * n + i]));
            assert!((a - b).abs() <= 1e-6 * b.abs() + 1e-9, "cell {i}: momentum {a} against the scene's {b}");
        }
        let (a, b) = (f64::from(after[3 * n + i]), f64::from(want[3 * n + i]));
        assert!(close(a, b, TABLE_TOL), "cell {i}: E {a} against the scene's {b}");
        fastest = fastest.max(f64::from(want[n + i]).hypot(f64::from(want[2 * n + i])) / w);
    }
    assert!(fastest > 1.0, "the loaded cloud turns: its fastest cell moves at {fastest}");
    let dropped = rig.booked("mass.preset_dropped");
    assert!(close(dropped, UNIT_MASS, 1e-5), "preset_dropped {dropped} against the cloud's mass {UNIT_MASS}");
    assert_balanced(&rig, &before, &after, dropped, &["energy.tools.preset"], "spinning drop");
    let share = |share: f64| Edit::drop_preset_spinning("sun", UNIT_MASS, share, [128, 128], world, &c.physics, &c.elements);
    assert_eq!(share(0.0), Edit::drop_preset("sun", UNIT_MASS, [128, 128], world, &c.physics, &c.elements), "a spin of 0");
    assert!(matches!(share(1.5), Err(EditError::Invalid(_))) && matches!(share(f64::NAN), Err(EditError::Invalid(_))));
}

/// M1-T14 (m1_contrat.md §1.9): a spinning cloud dropped half onto a moving star — a cell's mass, momentum and energy are
/// sums, the turning about the cloud's own centre, not the middle of what lands; what it does not cover keeps Σ and momentum.
#[test]
fn a_spinning_drop_on_moving_gas_adds_its_mass_momentum_and_energy() {
    let c = constants();
    let world = WorldConfig::new(128, 128).unwrap();
    let mut before = floor_field(world, &c);
    disk(&mut before, world, &c, (96, 64), 24, 0.5, 2.0, &HE_MIX, [0.3, -0.2]);
    let rig = Rig::new(&c, world, &before, true, false);
    let drop = Edit::drop_preset_spinning("sun", UNIT_MASS, SPIN_SHARE, [64, 64], world, &c.physics, &c.elements).unwrap();
    let Edit::DropPreset(cloud) = drop.clone() else { unreachable!("a preset drop") };
    rig.queue(drop);
    rig.run(1);
    let after = rig.planes();

    let omega = spin_rate(UNIT_MASS, SPIN_SHARE);
    let xp: [f64; N_SPECIES] = cloud.composition.map(f64::from);
    let eps_p = f64::from(cloud.t) * c.inv_mu(&xp);
    let (mut cells, mut on_the_star) = (0, 0);
    for y in 0..world.height {
        for x in 0..world.width {
            let (ox, oy) = (x.wrapping_sub(cloud.x0), y.wrapping_sub(cloud.y0));
            let ds = if ox < cloud.w && oy < cloud.h { f64::from(cloud.sigma[(oy * cloud.w + ox) as usize]) } else { 0.0 };
            if ds == 0.0 {
                for ch in 0..3 {
                    assert_eq!(bits(&after, world, x, y, ch), bits(&before, world, x, y, ch), "({x}, {y}) channel {ch}: not under the cloud");
                }
                // E to P8's own floor, which may rewrite an empty cell's by a unit in the last place.
                assert!(close(read(&after, world, x, y).energy, read(&before, world, x, y).energy, 1e-6), "({x}, {y}): E, not under the cloud");
                continue;
            }
            if ds < 1e-3 {
                continue;
            }
            cells += 1;
            let (was, got) = (read(&before, world, x, y), read(&after, world, x, y));
            on_the_star += u32::from(was.mom != [0.0, 0.0]);
            let v = [-omega * (f64::from(y) - 64.0), omega * (f64::from(x) - 64.0)];
            assert!(close(got.sigma, was.sigma + ds, 1e-6), "({x}, {y}): Σ {} against {}", got.sigma, was.sigma + ds);
            for a in 0..2 {
                let want = was.mom[a] + ds * v[a];
                let scale = was.mom[a].abs() + (ds * v[a]).abs();
                assert!((got.mom[a] - want).abs() <= 1e-6 * scale + 1e-9, "({x}, {y}): momentum {} against {want}", got.mom[a]);
            }
            let s1 = was.sigma + ds;
            let x1: [f64; N_SPECIES] = std::array::from_fn(|i| (was.sigma * was.x[i] + ds * xp[i]) / s1);
            let cold = |s: f64, comp: &[f64; N_SPECIES]| s * c.eos.eps_cold(s, c.elements.composition(comp).y_e, comp[N_SPECIES - 1]);
            let want = was.energy + ds * (eps_p + 0.5 * (v[0] * v[0] + v[1] * v[1])) + cold(s1, &x1) - cold(was.sigma, &was.x);
            assert!(close(got.energy, want, TABLE_TOL), "({x}, {y}): E {} against {want}", got.energy);
        }
    }
    assert!(cells > 4000 && on_the_star > 300, "{cells} cells under the cloud, {on_the_star} of them on the moving star");
    let dropped = rig.booked("mass.preset_dropped");
    assert!(close(dropped, UNIT_MASS, 1e-5), "preset_dropped {dropped} against the cloud's mass {UNIT_MASS}");
    assert_balanced(&rig, &before, &after, dropped, &["energy.tools.preset"], "spinning drop on a star");
}

/// The planes' and booking's fingerprints of [`a_still_drop_is_m0s_bit_for_bit`], a card's own (the two differ), taken on the
/// tree before M1-T14's first engine edit (logs/M1-T14.baseline.log). They move when assets/physics.json, assets/elements.json
/// or the cloud's profile does: take them again then, on a tree without the change to shaders/edit.wgsl.
const M0_STILL_DROP: [(&str, u64, u64); 2] =
    [("RTX 5090", 0x70da_696f_163d_8ef0, 0xb2c5_6050_9f9f_ea1d), ("Quadro RTX 4000", 0xfa58_95ae_7355_c709, 0xc567_fc00_1c02_d30a)];

/// M1-T14 (m1_contrat.md §1.9): `Edit::drop_preset` stays M0's — a still drop, partly on gas already moving, leaves every
/// cell's momentum as it was, bit for bit, and on a card of [`M0_STILL_DROP`] the planes and the booking M0's shader left.
#[test]
fn a_still_drop_is_m0s_bit_for_bit() {
    let c = constants();
    let world = WorldConfig::new(128, 128).unwrap();
    let mut before = floor_field(world, &c);
    disk(&mut before, world, &c, (84, 64), 20, 0.5, 2.0, &HE_MIX, [0.3, -0.2]);
    let rig = Rig::new(&c, world, &before, true, false);
    rig.queue(Edit::drop_preset("sun", UNIT_MASS, [64, 64], world, &c.physics, &c.elements).unwrap());
    rig.run(1);
    let after = rig.planes();
    let n = world.cells();
    assert!((n..3 * n).all(|i| after[i].to_bits() == before[i].to_bits()), "a still drop moved momentum");
    let planes = fingerprint(&after);
    let book = fingerprint(&rig.booking.readback(&rig.gpu.device, &rig.gpu.queue));
    println!("still drop fingerprint: planes {planes:016x}, booking {book:016x}");
    match M0_STILL_DROP.iter().find(|(card, ..)| rig.gpu.info.name.contains(card)) {
        Some(&(_, m0_planes, m0_book)) => assert_eq!((planes, book), (m0_planes, m0_book), "the still drop is not M0's"),
        None => println!("still drop: no M0 fingerprint for {}: its bits NOT RUN", rig.gpu.info.name),
    }
}
