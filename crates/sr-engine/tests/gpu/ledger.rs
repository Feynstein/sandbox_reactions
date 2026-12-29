//! M0-T57 — the ledger (contract §2.9, §2.12.2, §5.3's G-CONS; crates/sr-engine/src/ledger.rs): mass, energy and momentum in
//! f64 from the block summary's partials and the booked terms, cumulative since the ledger started, through `headless`'s
//! summary.json. Two runs of 500 steps of a collapsing disk (128 × 128, gravity and hydro, T 2.3 — U_th ≈ 0.1|W|₀ —, the cold
//! pressure off through `overrides` as scenes/cold_disk.json does, on the physics adapter, R12): at rest in the middle of a
//! *bounce* world, then
//! drifting out of a *leave* world's edge, so that mass escapes inside the 500 steps (the adversarial line: a leave run
//! where nothing reaches the edge cannot see the escaped term, so the escaped total is asserted and printed).
//!
//! Graded: the mass invariant constant to 10⁻⁶ of the mass; momentum (grid + sinks + escaped) to 10⁻⁶ of Σm|u|, Σm|u| read
//! from the run's final dump; the energy drift reported, not graded (G-CONS grades it over whole lives, M0-T106); the ledger's
//! grid mass and momentum against an f64 sum of the final dump's planes, which is independent of the summary and of the box.
//! The collapse at rest is symmetric, which is why its momentum holds: source-term gravity does not conserve momentum
//! (M0-V7 observation 1), so the drifting run's momentum is read as the ledger gives it and graded at the band the flag
//! measured, not at 10⁻⁶ — see `LEAVE_MOMENTUM`.
//!
//! M0-D64: the energy invariant graded on a hot compact remnant radiating into vacuum, where gravity's energy source must pay
//! for the mass HLL's diffusion moves across φ (§0.5 [M0-D64]) — G-CONS's bound, 10⁻³ |W| per τ_dyn, over 1,000 steps.
//!
//! M0-D71d: the momentum term `held` (§2.9 [M0-TG2]) — the scenes above switch the cold pressure off, so none holds a cell.
//! Graded where the held cells feel a net force (§0.5 [M0-D71]: the booking graded where it holds by construction): gas
//! driven against a held C/O block, gravity off, in a leave world — the sticky wall's booking graded there too (M0-D174:
//! plant `held-wall-gpu-unbooked` reads 1.7e-2 against 2.5e-4). G-REST's M 900 SCF disk: its held cores felt almost no net
//! force before the sticky wall. What the GPU booked there until M0-D151 was not its f32 slots' rounding but P2's f32 field's net force,
//! carried by the held core's own pull (2.0e-3 of Σm|u| over 1,000 steps on the RTX 4090; the twin's 1e-11; M0-D149's
//! measurement); since §1.4.2 [M0-D149] a held cell's Σg·Δt reads g_pull, the field of all but the held cells, and the disk
//! was graded on its `held` at or under the drift without held (§0.5 [M0-D151]; measured 6.6e-6 under 2.0e-5). Under the
//! sticky wall (§0.5 [M0-D172]) the rim comes to rest on the core and `held` swings in sign every ~50 steps, so that grade
//! compared |held| with |held + the residual| — a coin flip; since M0-D174 the invariant with `held` is graded, within
//! [`HELD_BAND`] of Σm|u| (§0.5 [M0-D174], the lead: «Band 1e-3 (Recommended)»; measured 6.3e-4, P2's whole g on the held
//! cells 2.6e-3); `held` and the drift without it stay printed (§0.5 [M0-D71]).
//! A snapshot written before [M0-TG2] is restored with the hold's terms 0.
//!
//! M1-T11b: G-TURN (m1_contrat.md §5) — a cloud turning at β 0.2 keeps the angular invariant (§2.1) within 0.5 % of the
//! turning it started with over 500 steps, inside its world and leaving by its edge.
//!
//! M1-D21: the booked terms' read-back copies only the groups a pass of the run writes; its totals against the whole
//! booking's, bit for bit.
//!
//! M0-D173: summary.json is read as written ([`read_as_written`]), so an exact comparison grades the ledger, not serde_json's
//! best-effort float parse.
//!
//! M0-D214: since §0.5 [M0-D194], [M0-D212] the momentum invariant holds by construction — P4's commit gives the update's
//! whole net back from the densest free cell — so a force that does not conserve momentum no longer drifts it; the leave
//! run's take-back (summary.json's `ledger.taken_back`) is graded within [`TAKEN_BACK`] of Σm|u|, printed by the bounce run.

use std::collections::HashMap;
use std::path::{Path, PathBuf};

use serde_json::Value;
use sr_engine::calibrate::{cold_disk_scene, radius_holding, Matter};
use sr_engine::dump::{Dump, Sink};
use sr_engine::headless::{parse_args, run_scene_captured};
use sr_engine::ledger::{take_booked, Angular, At, Booked, BookedReader, Energy, Ledger};
use sr_engine::state::{book_totals, Booking, Domain, WorldConfig, BOOK_GROUPS, N_TERMS, TERMS};
use sr_engine::summary::{Block, BlockSummary};
use sr_physics::registry::{Elements, Physics};

const STEPS: u64 = 500;
const N: u32 = 128;
/// G-CONS's band on the mass invariant and on momentum (§5.3), relative.
const BAND: f64 = 1e-6;
/// The drifting run's momentum band, relative to Σm|u|: a cloud that moves is held by source-term gravity's momentum error
/// (M0-V7 observation 1: 3.9 × 10⁻³ on sink_cloud), so the number is reported and bounded by the measured error, not 10⁻⁶.
/// 7e-3 since M0-D69 (§0.5 [M0-D69], the lead's «7e-3», 2026-10-28): gravity's ring reads the free-space φ past the world, and
/// this case's drift fell from 8.05 × 10⁻³ (the one-sided ring) to 5.54 × 10⁻³ (RTX 4090). What holds it is source-term
/// gravity on §0.5 [M0-D68]'s source, not the edge: the same disk with no edge near drifts 1.15 × 10⁻², and one whose rim
/// just touches the edge drifts as it does in a wider world (M0-T106 carries it). The one-sided ring's 8.05e-3 stays red.
const LEAVE_MOMENTUM: f64 = 7e-3;
/// [M0-D214] The take-back's band, relative to Σm|u|: since §0.5 [M0-D194], [M0-D212] P4's commit takes the update's whole net
/// momentum back from the densest free cell, so the momentum invariant holds by construction and no force error moves it
/// (the one-sided ring of M0-D69: drift 1.7e-8 against 7.8e-9 here). What the commit gave back — summary.json's
/// `ledger.taken_back`, Σ over the steps of |net| — is where such an error shows: 6.05e-3 (1.8e-6 of Σm|u|) on the free-space
/// ring, 16.0 (4.7e-3) under plant `grav-ring-one-sided` (linux-pc's RTX 5090, 2026-11-25; §0.5 [M0-D214], the lead:
/// «Expose take-back (Recommended)»).
const TAKEN_BACK: f64 = 1e-4;
/// The disk's T: U_th ≈ 0.1|W|₀ (M0-D66, the lead's «Disk T 2.3 + edge D», 2026-10-20). At M0-T57's T 0.05 the pressureless
/// disk falls to a point; once §0.5 [M0-D64]'s face work stopped the Σu·g source heating it there, it stays collapsed:
/// bounce's Σm|u| fell 9 × under an alike drift (2.8e-6), and leave's collapse beside the world's edge drifted 5.7e-2 (21 in a
/// 256-wide world, M0-D66's D). On §0.5 [M0-D68]'s source with M0-D69's ring, T 0.05 reads 2.06e-2 at x 116 — the disk cut
/// by the edge — and 1.04e-2 with no edge near (RTX 4090): source-term gravity, not the edge.
const DISK_T: f64 = 2.3;

fn scene(edge: &str, x: f64, v: f64, gravity: bool) -> String {
    scene_at(edge, x, v, gravity, DISK_T)
}

/// As [`scene`], the disk at temperature `t`.
fn scene_at(edge: &str, x: f64, v: f64, gravity: bool, t: f64) -> String {
    format!(
        r#"{{"version": 1,
 "world": {{"width": {N}, "height": {N}, "edge": "{edge}"}},
 "slowdown": false,
 "switches": {{"gravity": {gravity}, "hydro": true, "heat": false, "reactions": false, "neutrinos": false, "sinks": false}},
 "objects": [
   {{"kind": "disk", "x": {x}, "y": 64, "a": 24, "sigma_c": 1.0, "t": {t}, "composition": {{"H": 1.0}}, "v": [{v}, 0]}}
 ],
 "overrides": {{"k1e": 0, "k2e": 0, "k1n": 0, "k2n": 0}}}}"#
    )
}

fn temp(name: &str) -> PathBuf {
    let dir = std::env::temp_dir().join(format!("sr-ledger-{}-{name}", std::process::id()));
    let _ = std::fs::remove_dir_all(&dir);
    std::fs::create_dir_all(&dir).unwrap();
    dir
}

/// A run's outputs: summary.json and the final dump.
struct Out {
    summary: Value,
    dump: Dump,
}

/// Runs `headless` in-process on `scene_json` for [`STEPS`] steps and reads back its summary.json and final dump.
fn run(name: &str, scene_json: &str) -> Out {
    run_for(name, scene_json, STEPS)
}

/// As [`run`], for `steps` steps.
fn run_for(name: &str, scene_json: &str, steps: u64) -> Out {
    let dir = temp(name);
    let file = dir.join("scene.json");
    std::fs::write(&file, scene_json).unwrap();
    let out = dir.join("out");
    let mut args: Vec<String> =
        ["--scene", &file.display().to_string(), "--steps", &steps.to_string(), "--out", &out.display().to_string()].map(String::from).to_vec();
    if let Ok(a) = std::env::var("SR_TEST_ADAPTER") {
        args.extend(["--adapter".to_string(), a]);
    }
    assert_eq!(sr_engine::headless::run(&args), 0, "headless");
    let summary = read_as_written(&out.join("summary.json"));
    let dump = Dump::read(&out.join("dumps").join(format!("s_{steps}.bin"))).unwrap();
    Out { summary, dump }
}

/// summary.json as written. serde_json reads a number best-effort (its `float_roundtrip` feature is off, §1.2's table
/// unchanged, §0.5 [M0-D76]): a 17-digit f64 may come back one ulp off — the M 900 disk's momentum invariant
/// −0.01937270164489746 read against its four terms re-summed −0.019372701644897433, where the file's own numbers sum to it
/// exactly (M0-D173). Every number literal of the text is read again by the standard library, which rounds correctly, and
/// each float of the tree takes the value its literal names — calibration.rs's `read_as_written` (M0-D162), here for the
/// test's reader alone. Two literals serde_json reads as one double, each naming another, are refused: which float is which
/// cannot be told.
fn read_as_written(path: &Path) -> Value {
    let text = std::fs::read_to_string(path).unwrap_or_else(|e| panic!("{}: {e}", path.display()));
    let mut root: Value = serde_json::from_str(&text).unwrap_or_else(|e| panic!("{}: {e}", path.display()));
    let mut exact: HashMap<u64, f64> = HashMap::new();
    for literal in number_literals(&text) {
        let lossy = serde_json::from_str::<Value>(literal).ok().and_then(|v| v.as_f64());
        let (Some(lossy), Ok(written)) = (lossy, literal.parse::<f64>()) else { continue };
        if let Some(other) = exact.insert(lossy.to_bits(), written) {
            assert_eq!(other.to_bits(), written.to_bits(), "{}: {other} and {written} read as one double, {lossy}", path.display());
        }
    }
    fn restore(v: &mut Value, exact: &HashMap<u64, f64>) {
        match v {
            Value::Number(n) if n.is_f64() => {
                let written = n.as_f64().and_then(|x| exact.get(&x.to_bits())).and_then(|&x| serde_json::Number::from_f64(x));
                if let Some(written) = written {
                    *n = written;
                }
            }
            Value::Array(items) => items.iter_mut().for_each(|x| restore(x, exact)),
            Value::Object(map) => map.values_mut().for_each(|x| restore(x, exact)),
            _ => {}
        }
    }
    restore(&mut root, &exact);
    root
}

/// The number literals of a JSON text, outside its strings.
fn number_literals(text: &str) -> Vec<&str> {
    let bytes = text.as_bytes();
    let (mut out, mut i, mut in_string) = (Vec::new(), 0, false);
    while i < bytes.len() {
        match (in_string, bytes[i]) {
            (true, b'\\') => i += 2,
            (_, b'"') => {
                in_string = !in_string;
                i += 1;
            }
            (false, b'-' | b'0'..=b'9') => {
                let start = i;
                while i < bytes.len() && matches!(bytes[i], b'0'..=b'9' | b'-' | b'+' | b'.' | b'e' | b'E') {
                    i += 1;
                }
                out.push(&text[start..i]);
            }
            _ => i += 1,
        }
    }
    out
}

fn num(v: &Value, path: &[&str]) -> f64 {
    path.iter().fold(v, |v, k| &v[*k]).as_f64().unwrap_or_else(|| panic!("summary.json's ledger has no number at {path:?}: {v}"))
}

impl Out {
    /// [M0-D214] summary.json's `ledger.taken_back`: the momentum P4's commit gave back, |·| summed over the run's steps.
    fn taken_back(&self) -> f64 {
        num(&self.summary, &["ledger", "taken_back"])
    }

    fn start(&self) -> &Value {
        &self.summary["ledger"]["start"]
    }

    fn end(&self) -> &Value {
        &self.summary["ledger"]["end"]
    }

    /// The final dump's plane `k`, summed in f64 over every cell.
    fn plane_sum(&self, k: usize) -> f64 {
        let cells = self.dump.world.cells();
        self.dump.planes[k * cells..(k + 1) * cells].iter().map(|&v| f64::from(v)).sum()
    }

    /// Σ |σu| over every cell: the momentum's scale, Σ m |u|.
    fn momentum_scale(&self) -> f64 {
        let cells = self.dump.world.cells();
        (0..cells).map(|i| f64::from(self.dump.planes[cells + i]).hypot(f64::from(self.dump.planes[2 * cells + i]))).sum()
    }
}

/// The three invariants' drifts from the start: mass relative to the mass, momentum (each axis) relative to Σm|u|, energy
/// relative to the energy's own scale (reported only).
struct Drift {
    mass: f64,
    momentum: f64,
    energy: f64,
}

fn drift(out: &Out) -> Drift {
    let (s, e) = (out.start(), out.end());
    let mass = num(e, &["mass", "invariant"]);
    let momentum = (0..2)
        .map(|k| {
            let at = |v: &Value| v["momentum"]["invariant"][k].as_f64().expect("a number");
            (at(e) - at(s)).powi(2)
        })
        .sum::<f64>()
        .sqrt();
    let scale = ["kinetic", "thermal", "cold", "potential"].iter().map(|k| num(e, &["energy", k]).abs()).sum::<f64>();
    Drift {
        mass: (mass - num(s, &["mass", "invariant"])).abs() / mass,
        momentum: momentum / out.momentum_scale(),
        energy: (num(e, &["energy", "invariant"]) - num(s, &["energy", "invariant"])) / scale,
    }
}

/// The ledger's grid terms against the final dump's planes: the ledger sums the box's blocks and the floor outside, the dump
/// sums every cell — each in f64 from f32 values.
fn assert_grid_matches_the_state(out: &Out) {
    let grid = num(out.end(), &["mass", "grid"]);
    let state = out.plane_sum(0);
    assert!((grid - state).abs() <= BAND * state, "grid mass {grid} against the dump's {state}");
    let scale = out.momentum_scale();
    for (k, plane) in [(0usize, 1usize), (1, 2)] {
        let ledger = out.end()["momentum"]["grid"][k].as_f64().expect("a number");
        let state = out.plane_sum(plane);
        assert!((ledger - state).abs() <= BAND * scale, "grid momentum {k}: {ledger} against the dump's {state} (Σm|u| {scale})");
    }
}

#[test]
fn bounce_500_steps_the_mass_and_the_momentum_hold() {
    let out = run("bounce", &scene("bounce", 64.0, 0.0, true));
    let d = drift(&out);
    println!(
        "bounce: steps {}..{}, mass drift {:.3e}, momentum drift {:.3e} of Σm|u| = {:.3e}, energy drift {:.3e} (reported), escaped {}, \
         taken back {:.3e} (reported)",
        num(out.start(), &["step"]),
        num(out.end(), &["step"]),
        d.mass,
        d.momentum,
        out.momentum_scale(),
        d.energy,
        num(out.end(), &["mass", "escaped"]),
        out.taken_back(),
    );
    assert_eq!(num(out.start(), &["step"]), 1.0, "the ledger starts after the run's first step");
    assert_eq!(num(out.end(), &["step"]), STEPS as f64);
    assert!(out.momentum_scale() > 1.0, "the disk collapsed: Σm|u| {}", out.momentum_scale());
    assert_eq!(num(out.end(), &["mass", "escaped"]), 0.0, "bounce: nothing escapes");
    assert!(d.mass <= BAND, "mass invariant drift {:.3e}", d.mass);
    assert!(d.momentum <= BAND, "momentum drift {:.3e} of Σm|u|", d.momentum);
    assert_grid_matches_the_state(&out);
}

#[test]
fn leave_500_steps_collapsing_with_mass_leaving_the_mass_holds_and_the_escaped_term_is_in_it() {
    // The disk sits across the right edge and drifts out of it: gas crosses from the first steps on.
    let out = run("leave", &scene("leave", 116.0, 0.5, true));
    let d = drift(&out);
    let taken = out.taken_back() / out.momentum_scale();
    let (escaped, total) = (num(out.end(), &["mass", "escaped"]), num(out.end(), &["mass", "invariant"]));
    println!(
        "leave: escaped mass {escaped:.6e} of {total:.6e} ({:.3e}), momentum escaped {:?}, mass drift {:.3e}, momentum drift {:.3e} of Σm|u| = {:.3e}, \
         energy drift {:.3e} (reported), escaped energy {:.6e}, taken back {:.6e} = {taken:.3e} of Σm|u| (band {TAKEN_BACK:e})",
        escaped / total,
        out.end()["momentum"]["escaped"],
        d.mass,
        d.momentum,
        out.momentum_scale(),
        d.energy,
        num(out.end(), &["energy", "escaped"]),
        out.taken_back(),
    );
    // The escaped term is what makes this run worth reading: mass left, by an amount the band could not hide.
    assert!(escaped > 1e-3 * total, "mass left through the edge: {escaped} of {total}");
    assert!(d.mass <= BAND, "mass invariant drift {:.3e} (escaped {escaped})", d.mass);
    assert!(d.momentum <= LEAVE_MOMENTUM, "momentum drift {:.3e} of Σm|u|", d.momentum);
    // [M0-D214] The invariant cannot move (the take-back holds it); what the commit gave back is graded instead.
    assert!(taken <= TAKEN_BACK, "the commit took back {taken:.3e} of Σm|u| (band {TAKEN_BACK:e}): a force that is not P4's own");
    assert_grid_matches_the_state(&out);
    let grid_start = num(out.start(), &["mass", "grid"]);
    assert!(num(out.end(), &["mass", "grid"]) < grid_start - escaped * 0.99, "the grid lost what escaped");
}

/// The same drifting disk with gravity off (hydro only): the momentum is then graded tightly. Two terms stay outside the sum
/// by the contract's own words and are accounted for, not hidden: the momentum a vacuum reset removes is booked nowhere
/// (§2.7 [M0-T19]) — at most `vacuum_reset` × the fastest gas, both read from the run — and the f32 round-off, 10⁻⁶ of Σm|u|.
/// The escaped term stands out of the sum by 10⁴ times that bound: leaving it out is off by 3.6 of Σm|u|.
#[test]
fn leave_500_steps_without_gravity_the_momentum_holds_to_what_a_vacuum_reset_removes() {
    let out = run("leave-flat", &scene("leave", 116.0, 0.5, false));
    let d = drift(&out);
    let cells = out.dump.world.cells();
    let u_max = (0..cells)
        .filter(|&i| out.dump.planes[i] > 1e-6)
        .map(|i| f64::from(out.dump.planes[cells + i]).hypot(f64::from(out.dump.planes[2 * cells + i])) / f64::from(out.dump.planes[i]))
        .fold(0.0, f64::max);
    let reset = num(out.end(), &["mass", "vacuum_reset"]);
    let (escaped, total) = (num(out.end(), &["mass", "escaped"]), num(out.end(), &["mass", "invariant"]));
    let px = out.end()["momentum"]["escaped"][0].as_f64().expect("a number");
    let bound = BAND + reset * u_max / out.momentum_scale();
    println!(
        "leave without gravity: escaped mass {escaped:.6e} of {total:.6e}, escaped x momentum {px:.6e}, vacuum_reset {reset:.3e} × u_max {u_max:.3} \
         → bound {bound:.3e}; mass drift {:.3e}, momentum drift {:.3e} of Σm|u| = {:.3e}",
        d.mass,
        d.momentum,
        out.momentum_scale(),
    );
    assert!(escaped > 1e-3 * total && px > 1e-3 * out.momentum_scale(), "mass and momentum left: {escaped}, {px}");
    assert!(d.mass <= BAND, "mass invariant drift {:.3e}", d.mass);
    assert!(d.momentum <= bound, "momentum drift {:.3e} of Σm|u| against {bound:.3e}", d.momentum);
    assert_grid_matches_the_state(&out);
}

/// G-TURN's band (m1_contrat.md §5): how far the angular invariant may move, of the turning the cloud started with.
const TURN_BAND: f64 = 5e-3;
/// The cloud's rotational support (M0-R14's β): rigid, Ω² = β π² G Σc / (2a), the Maclaurin disk's.
const TURN_BETA: f64 = 0.2;
/// The turning disk's radius ([`scene`]'s) and its temperature: with β 0.2 the pressure must carry the other 0.8 of the
/// virial balance, U_th ≈ 0.4 |W|₀, four times [`DISK_T`]'s 0.1. G-TURN is a cloud that does not collapse: colder ones
/// contract, and the flow turns a sharper cloud less well (a = 24, T 6: 3.6e-3; a = 16, T 4: 7.6e-3, past the band; RTX 5090).
const TURN_A: f64 = 24.0;
const TURN_T: f64 = 9.2;

/// The turning about the world's centre of a dump's gas, Σ (x·p_y − y·p_x) in f64 over every cell, and the same sum of
/// magnitudes, |r|·|p|.
fn turning(dump: &Dump) -> (f64, f64) {
    let (w, cells) = (dump.world.width as usize, dump.world.cells());
    let half = [0.5 * f64::from(dump.world.width), 0.5 * f64::from(dump.world.height)];
    (0..cells).fold((0.0, 0.0), |(l, scale), i| {
        let (x, y) = ((i % w) as f64 + 0.5 - half[0], (i / w) as f64 + 0.5 - half[1]);
        let (px, py) = (f64::from(dump.planes[cells + i]), f64::from(dump.planes[2 * cells + i]));
        (l + x * py - y * px, scale + x.hypot(y) * px.hypot(py))
    })
}

/// [`scene`]'s disk at [`TURN_T`], at (`x`, 64), drifting at `v`, set turning rigidly clockwise at [`TURN_BETA`], [`STEPS`]
/// steps in a leave world: no scene turns a cloud before M1-T13, so the scene's own first step is dumped, the spin added to
/// its momentum and energy, and that dump loaded. Returns the run and the loaded dump.
fn turning_run(name: &str, x: f64, v: f64) -> (Out, Dump) {
    let scene = scene_at("leave", x, v, true, TURN_T);
    let mut start = run_for(&format!("{name}-still"), &scene, 1).dump;
    let (w, cells) = (start.world.width as usize, start.world.cells());
    let omega = (TURN_BETA * std::f64::consts::PI.powi(2) / (2.0 * TURN_A)).sqrt();
    for i in 0..cells {
        let (dx, dy) = ((i % w) as f64 + 0.5 - x, (i / w) as f64 + 0.5 - 64.0);
        let sigma = f64::from(start.planes[i]);
        if dx.hypot(dy) > TURN_A + 1.0 || sigma <= 1e-6 {
            continue;
        }
        let was = [f64::from(start.planes[cells + i]), f64::from(start.planes[2 * cells + i])];
        let now = [was[0] - sigma * omega * dy, was[1] + sigma * omega * dx];
        start.planes[cells + i] = now[0] as f32;
        start.planes[2 * cells + i] = now[1] as f32;
        start.planes[3 * cells + i] += (0.5 * (now[0].powi(2) + now[1].powi(2) - was[0].powi(2) - was[1].powi(2)) / sigma) as f32;
    }
    let dir = temp(name);
    let (file, dump, out) = (dir.join("scene.json"), dir.join("turning.bin"), dir.join("out"));
    std::fs::write(&file, scene).unwrap();
    start.write(&dump).unwrap();
    let mut args: Vec<String> =
        ["--scene", &file.display().to_string(), "--load-dump", &dump.display().to_string(), "--steps", &STEPS.to_string(), "--out", &out.display().to_string()]
            .map(String::from)
            .to_vec();
    if let Ok(adapter) = std::env::var("SR_TEST_ADAPTER") {
        args.extend(["--adapter".to_string(), adapter]);
    }
    assert_eq!(sr_engine::headless::run(&args), 0, "headless");
    let summary = read_as_written(&out.join("summary.json"));
    let last = Dump::read(&out.join("dumps").join(format!("s_{}.bin", num(&summary["ledger"]["end"], &["step"])))).unwrap();
    (Out { summary, dump: last }, start)
}

/// G-TURN on a [`turning_run`]: the ledger starts on the turning the dump was given, ends on the final dump's, and its
/// invariant moves by at most [`TURN_BAND`] of the start's, the cloud not collapsing. Returns the turning that escaped, of
/// the start's.
fn assert_turning_holds(what: &str, out: &Out, start: &Dump) -> f64 {
    let at = |v: &Value, k: &str| num(v, &["angular", k]);
    let (s, e) = (out.start(), out.end());
    let ((given, _), (left, scale)) = (turning(start), turning(&out.dump));
    let l0 = at(s, "invariant");
    let drift = (at(e, "invariant") - l0) / l0;
    let escaped = (at(e, "escaped") - at(s, "escaped")) / l0;
    let cells = out.dump.world.cells();
    let peak = |d: &Dump| d.planes[..cells].iter().copied().fold(0.0, f32::max);
    println!(
        "SR-TURN {what}: given {given:.6e}, the ledger's start {l0:.6e} (step {}), end grid {:.6e} + escaped {:.6e} + held {:.6e} = {:.6e} \
         (step {}, sim time {:.2}): drift {drift:.3e} (band {TURN_BAND:.0e}), escaped {escaped:.3e} of the start; mass escaped {:.3e} of {:.3e}, \
         densest cell {:.3} → {:.3}, momentum drift {:.3e} of Σm|u|, taken back {:.3e}",
        num(s, &["step"]),
        at(e, "grid"),
        at(e, "escaped"),
        at(e, "held"),
        at(e, "invariant"),
        num(e, &["step"]),
        num(e, &["sim_time"]),
        num(e, &["mass", "escaped"]),
        num(s, &["mass", "grid"]),
        peak(start),
        peak(&out.dump),
        self::drift(out).momentum,
        out.taken_back(),
    );
    assert!(given > 0.0 && (l0 - given).abs() <= TURN_BAND * given, "{what}: the ledger starts on {l0:e}, the dump was given {given:e}");
    assert!((at(e, "grid") - left).abs() <= BAND * scale, "{what}: the ledger's grid {:e} against the dump's {left:e}", at(e, "grid"));
    assert!(peak(&out.dump) < 2.0 * peak(start), "{what}: the cloud collapsed, its densest cell at {}", peak(&out.dump));
    assert!(drift.abs() <= TURN_BAND, "{what}: the invariant moved by {drift:.3e} of the turning it started with");
    escaped
}

#[test]
fn a_turning_cloud_inside_its_world_keeps_its_turning() {
    let (out, start) = turning_run("turn-inside", 64.0, 0.0);
    assert_turning_holds("inside", &out, &start);
    let (escaped, gas) = (num(out.end(), &["mass", "escaped"]), num(out.start(), &["mass", "grid"]));
    assert!(escaped < 1e-2 * gas, "the cloud stays inside but for its thin halo: {escaped} of {gas} left");
}

/// The cloud starts whole, its rim 4 cells from the edge: one the edge already cuts at the start drifts more under gravity
/// (x 112: 4.9e-3; x 116: 1.8e-2, of a start a fifth as large), and not without it (2.5e-3 with 0.89 of the turning through the edge), so
/// the edge's count is not what moves (RTX 5090, 2026-12-27).
#[test]
fn a_turning_cloud_leaving_by_an_edge_keeps_its_turning_with_what_escaped() {
    let (out, start) = turning_run("turn-leave", 100.0, 1.0);
    let escaped = assert_turning_holds("leaving", &out, &start);
    assert!(escaped > 10.0 * TURN_BAND, "the turning that left stands out of the band: {escaped:.3e} of the start");
}

/// G-CONS's energy bound (§5.3): the invariant's drift at most 10⁻³ |W| per τ_dyn.
const CONS_PER_TAU: f64 = 1e-3;

/// M0-D64: a hot compact disk of helium with some carbon and oxygen (the Sun-like life's remnant, made small), heat on and
/// burning off, in a leave world: it contracts, radiates into vacuum and HLL's diffusion moves mass up its steep φ every step.
/// The energy invariant (§2.9) is graded over 1,000 steps at G-CONS's bound, τ_dyn = √(R₉₀³ / G M) of the end state (G = 1,
/// the tracker's rule) — Σu·g alone (the source before §0.5 [M0-D64]) read 0.171 |W| per sim time unit here.
#[test]
fn a_hot_compact_remnant_radiating_into_vacuum_keeps_the_energy_invariant_within_g_cons() {
    let scene = format!(
        r#"{{"version": 1,
 "world": {{"width": {N}, "height": {N}, "edge": "leave"}},
 "slowdown": false,
 "switches": {{"gravity": true, "hydro": true, "heat": true, "reactions": false, "neutrinos": false, "sinks": false}},
 "objects": [
   {{"kind": "disk", "x": 64, "y": 64, "a": 9, "sigma_c": 8.8, "t": 50, "composition": {{"He": 0.9, "C": 0.05, "O": 0.05}}}}
 ]}}"#
    );
    let steps = 1000;
    let out = run_for("remnant", &scene, steps);
    let (s, e) = (out.start(), out.end());
    let cells = out.dump.world.cells();
    let vac = Physics::shipped().unwrap().get("sigma_vac").expect("sigma_vac is a physics.json key");
    let sigma = &out.dump.planes[..cells];
    let mass: f64 = sigma.iter().filter(|&&v| f64::from(v) >= vac).map(|&v| f64::from(v)).sum();
    let r90 = radius_holding(sigma, out.dump.world.width as usize, vac, 0.9);
    let tau_dyn = (r90.powi(3) / mass).sqrt();
    let w0 = num(s, &["energy", "potential"]).abs();
    let span = num(e, &["sim_time"]) - num(s, &["sim_time"]);
    let d_inv = num(e, &["energy", "invariant"]) - num(s, &["energy", "invariant"]);
    let per_tau = d_inv.abs() / w0 / (span / tau_dyn);
    let term = |v: &Value, k: &str| num(v, &["energy", k]);
    println!(
        "remnant: steps {}..{}, sim time {span:.3}, R₉₀ {r90:.3}, M {mass:.1}, τ_dyn {tau_dyn:.4}, |W|₀ {w0:.4e}; Δinvariant {d_inv:.4e} → \
         {per_tau:.3e} |W| per τ_dyn (bound {CONS_PER_TAU:.0e}); radiated {:.4e}, floor_added {:.4e}, escaped {:.4e}, ΔW {:.4e}",
        num(s, &["step"]),
        num(e, &["step"]),
        term(e, "radiated") - term(s, "radiated"),
        term(e, "floor_added") - term(s, "floor_added"),
        term(e, "escaped") - term(s, "escaped"),
        term(e, "potential") - term(s, "potential"),
    );
    assert_eq!(num(e, &["step"]), steps as f64);
    // The adversarial line: a remnant that neither shines nor contracts cannot show the leak.
    assert!(term(e, "radiated") - term(s, "radiated") > 1e-2 * w0, "the remnant radiated");
    assert!(per_tau <= CONS_PER_TAU, "energy invariant drift {per_tau:.3e} |W| per τ_dyn (Δ {d_inv:.4e}, |W|₀ {w0:.4e}, τ_dyn {tau_dyn:.4})");
}

fn block(mass: f32, px: f32, py: f32, kinetic: f32) -> Block {
    let mut b = Block {
        mass,
        mx: 0.0,
        my: 0.0,
        momentum: [px, py],
        kinetic,
        thermal: 0.0,
        cold: 0.0,
        pressure: 0.0,
        species: [0.0; 10],
        phi_m: 0.0,
        max_cell: 0,
        max_sigma: 0.0,
        max_t: 0.0,
        max_x: [0.0; 10],
        cold_ratio: 0.0,
        radiated: 0.0,
        nuclear: [0.0; 7],
        neutrino_lost: 0.0,
        neutrino_deposited: 0.0,
        unbound: 0.0,
        sinks: 0,
        outflow: 0.0,
        turning: 0.0,
    };
    b.thermal = 0.5 * mass;
    b.cold = 0.25 * mass;
    b.phi_m = -2.0 * mass;
    b
}

fn index(name: &str) -> usize {
    TERMS.iter().position(|t| t.name == name).unwrap()
}

/// The terms of §2.9 on a hand-made summary (no GPU): the grid from the blocks and the floor outside the box, the sinks'
/// mass, momentum and kinetic energy, the booked terms cumulative across two updates, each invariant's signs, and a restart
/// that zeroes them. NOT PROVEN (synthetic) for anything past the arithmetic.
#[test]
fn the_terms_and_the_invariants_on_a_hand_made_summary() {
    let physics = Physics::shipped().unwrap();
    let floor = physics.get("sigma_floor").unwrap();
    let world = WorldConfig::new(64, 96).unwrap();
    // A box of 8 × 8 cells: two blocks of 4 × 4, then two more.
    let summary = |blocks: Vec<Block>, sinks: Vec<Sink>| BlockSummary { origin: [8, 8], size: [8, 8], columns: 2, blocks, held: false, sinks };
    let mut blocks = vec![block(3.0, 1.0, -2.0, 0.5), block(5.0, 0.5, 0.0, 1.5), block(7.0, 0.0, 0.25, 2.0), block(9.0, 0.0, 0.0, 0.0)];
    (blocks[0].turning, blocks[3].turning) = (0.5, -0.25);
    let sink = Sink { x: 10.0, y: 10.0, vx: 0.5, vy: -0.25, m: 100.0 };
    let outside = floor * (64.0 * 96.0 - 64.0);
    let mut ledger = Ledger::new(world, &physics);
    let a = At { step: 1, sim_time: 0.5 };
    let start = ledger.restart(&summary(blocks.clone(), vec![sink]), a).clone();
    assert_eq!(start.mass.grid, 24.0 + outside);
    assert_eq!((start.mass.sinks, start.momentum.sinks), (100.0, [50.0, -25.0]));
    assert_eq!(start.momentum.grid, [1.5, -1.75]);
    assert_eq!(start.energy.kinetic, 4.0 + 0.5 * 100.0 * (0.25 + 0.0625));
    assert_eq!((start.energy.thermal, start.energy.cold, start.energy.potential), (12.0, 6.0, -24.0));
    assert_eq!(start.mass.escaped, 0.0);
    // m1_contrat.md §2.1, from the world's centre (32, 48): the blocks' centres at x −22 and −18, y −38 and −34, the sink at
    // (−22, −38); x·p_y − y·p_x of each, and the blocks' own.
    let (grid, sinks) = ((44.0 + 38.0) + 19.0 - 5.5 + 0.5 - 0.25, 100.0 * (5.5 + 19.0));
    assert_eq!(start.angular, Angular { grid, sinks, escaped: 0.0, held: 0.0 });

    // Two intervals, each booking some escaped mass, momentum and energy, some erased, some floor energy: cumulative.
    let mut booked = [0f64; N_TERMS];
    booked[index("escaped.mass")] = 2.0;
    booked[index("escaped.mom_x")] = 0.5;
    booked[index("escaped.mom_y")] = -0.25;
    booked[index("escaped.energy")] = 3.0;
    // [M0-D199] P8's vacuum reset books the momentum it removed beside the walls', both into `momentum.escaped`.
    booked[index("vacuum_reset.mom_x")] = 0.125;
    booked[index("vacuum_reset.mom_y")] = 0.0625;
    booked[index("mass.erased")] = 1.0;
    booked[index("mass.painted")] = 4.0;
    booked[index("energy.floor_added")] = 0.5;
    booked[index("energy.tools.heated")] = 0.25;
    booked[index("energy.tools.erased")] = -1.0;
    booked[index("energy.swallowed")] = 0.125;
    booked[index("energy.edit_potential")] = -0.75;
    // The accumulators in `booked` are ignored: the summaries' own are the ledger's.
    booked[index("radiated")] = 1e6;
    let booked = Booked { totals: booked, turning_escaped: 2.0, turning_held: -0.5 };
    let mut acc = blocks.clone();
    acc[0].radiated = 0.5;
    acc[1].radiated = 0.25;
    acc[2].nuclear = [1.0, 0.0, 0.0, 0.0, 0.0, 0.0, -0.5];
    acc[3].neutrino_lost = 2.0;
    acc[3].neutrino_deposited = 0.5;
    ledger.update(&summary(acc.clone(), vec![sink]), &booked, At { step: 2, sim_time: 1.0 });
    let end = ledger.update(&summary(acc, vec![sink]), &booked, At { step: 3, sim_time: 1.5 }).clone();
    assert_eq!((end.mass.escaped, end.mass.erased, end.mass.painted), (4.0, 2.0, 8.0));
    assert_eq!(end.momentum.escaped, [1.0 + 0.25, -0.5 + 0.125], "momentum.escaped is escaped.mom_* + vacuum_reset.mom_*");
    assert_eq!(end.mass.invariant(), end.mass.grid + 100.0 + 4.0 + 2.0 - 8.0);
    assert_eq!((end.energy.radiated, end.energy.nuclear_released, end.energy.neutrino_lost, end.energy.neutrino_deposited), (1.5, 1.0, 4.0, 1.0));
    assert_eq!((end.energy.escaped, end.energy.floor_added, end.energy.tools, end.energy.swallowed), (6.0, 1.0, -1.5, 0.25));
    assert_eq!(end.energy.edit_potential, -1.5);
    // §2.9: K + U + C + W + radiated + ν lost − ν deposited + escaped + swallowed − nuclear − floor − tools −
    // edit_potential [M0-D109].
    let e = &end.energy;
    let want = e.kinetic + 12.0 + 6.0 - 24.0 + 1.5 + 4.0 - 1.0 + 6.0 + 0.25 - 1.0 - 1.0 + 1.5 + 1.5;
    assert!((e.invariant() - want).abs() < 1e-12, "{} against {want}", e.invariant());
    assert_eq!(end.momentum.invariant(), [1.5 + 50.0 + 1.25, -1.75 - 25.0 - 0.375]);
    assert_eq!(end.angular, Angular { grid, sinks, escaped: 4.0, held: -1.0 });
    assert_eq!(end.angular.invariant(), grid + sinks + 3.0);
    // The json carries the start, the end and the invariants.
    let json = ledger.json();
    assert_eq!(json["start"]["step"], 1);
    assert_eq!(json["end"]["step"], 3);
    assert_eq!(json["end"]["mass"]["escaped"], 4.0);
    assert_eq!(json["end"]["mass"]["invariant"].as_f64().unwrap(), end.mass.invariant());
    assert_eq!(json["end"]["energy"]["edit_potential"], -1.5);
    assert_eq!(json["end"]["angular"], serde_json::json!({"grid": grid, "sinks": sinks, "escaped": 4.0, "held": -1.0, "invariant": grid + sinks + 3.0}));
    assert_eq!(json["end"]["energy"]["invariant"].as_f64().unwrap(), end.energy.invariant());

    // A restart is a new start: every booked term and accumulator zero again.
    let again = ledger.restart(&summary(blocks, Vec::new()), At { step: 9, sim_time: 4.0 }).clone();
    assert_eq!((again.mass.escaped, again.mass.erased, again.energy.radiated, again.energy.tools), (0.0, 0.0, 0.0, 0.0));
    assert_eq!(again.energy.edit_potential, 0.0);
    assert_eq!(again.angular, Angular { grid, ..Angular::default() });
    assert_eq!(ledger.start(), Some(&again));
}

/// The hold's four booked terms (§2.9 [M0-TG2]): P8's, then P4's.
const HELD_TERMS: [&str; 4] = ["held.mom_x", "held.mom_y", "held.spared.mom_x", "held.spared.mom_y"];
/// The held disk's span: G-REST's step 1,000.
const HELD_STEPS: u64 = 1_000;
/// The held disk's momentum invariant (grid + sinks + escaped + held) over [`HELD_STEPS`], relative to Σm|u| (§0.5 [M0-D174],
/// the lead's «Band 1e-3»). Measured on the RTX 4090 under the sticky wall: 6.3e-4 (the elastic wall's 1.7e-5); a held core
/// reading P2's whole g (`held-core-gpu-whole-g`) 2.6e-3, the sticky wall booking nothing (`held-wall-gpu-unbooked`) 1.6e-3.
const HELD_BAND: f64 = 1e-3;

/// M0-D71d: G-REST's M 900 SCF disk (`calibrate`'s cold C/O disk, the shipped K's, 64 × 64 bounce, gravity and hydro) through
/// `headless`, 1,000 steps, so cells are held and the hold books momentum. summary.json's `momentum.held` is the ledger's —
/// the four `held` terms of the observers' snapshot beside the final dump, cumulative since the start — and its invariant
/// is grid + sinks + escaped + held. The drift with and without `held` is printed (§0.5 [M0-D71]); the drift with it is
/// graded within [`HELD_BAND`] of Σm|u| (§0.5 [M0-D174]: under the sticky wall `held` is the rim resting on the core and swings
/// in sign, so [M0-D151]'s «held at or under the drift without held» compared |held| with |held + the residual|).
/// `held` and the invariant are compared bit for bit, summary.json read as written ([`read_as_written`], M0-D173).
#[test]
fn the_held_disk_writes_the_ledgers_held_into_summary_json() {
    let (physics, elements) = (Physics::shipped().unwrap(), Elements::shipped().unwrap());
    let (scene, _) = cold_disk_scene(900.0, Matter::CarbonOxygen, &physics, &elements, &[]).unwrap().expect("an equilibrium");
    let dir = temp("held");
    let out = dir.join("out");
    let mut args: Vec<String> =
        ["--scene", "disk:m900", "--steps", &HELD_STEPS.to_string(), "--out", &out.display().to_string()].map(String::from).to_vec();
    if let Ok(a) = std::env::var("SR_TEST_ADAPTER") {
        args.extend(["--adapter".to_string(), a]);
    }
    let (code, lines) = run_scene_captured(parse_args(&args).unwrap(), scene, None);
    assert_eq!(code, 0, "headless: {lines:?}");
    let summary = read_as_written(&out.join("summary.json"));
    let final_dump = out.join("dumps").join(format!("s_{HELD_STEPS}.bin"));
    let out = Out { summary, dump: Dump::read(&final_dump).unwrap() };
    let snapshot: Value = serde_json::from_slice(&std::fs::read(final_dump.with_extension("observers.json")).unwrap()).unwrap();
    let booked = |name: &str| {
        let v = &snapshot["ledger"]["booked"][index(name)];
        v.as_str().expect("an exact f64").parse::<f64>().unwrap()
    };
    let (s, e) = (out.start(), out.end());
    let pair = |v: &Value, k: &str| [0, 1].map(|i| v["momentum"][k][i].as_f64().unwrap_or_else(|| panic!("momentum.{k}: {v}")));
    let (held, grid, inv0, inv1) = (pair(e, "held"), pair(e, "grid"), pair(s, "invariant"), pair(e, "invariant"));
    let scale = out.momentum_scale();
    let drift = (inv1[0] - inv0[0]).hypot(inv1[1] - inv0[1]) / scale;
    let without = (inv1[0] - held[0] - inv0[0] + pair(s, "held")[0]).hypot(inv1[1] - held[1] - inv0[1] + pair(s, "held")[1]) / scale;
    println!(
        "SR-LEDGER-HELD disk M 900: steps {}..{}, held ({:.4e}, {:.4e}) = {:.3e} of Σm|u| {scale:.4e}; grid ({:.4e}, {:.4e}); \
         invariant drift {drift:.3e} of Σm|u| with held (band {HELD_BAND:.0e}), {without:.3e} without; snapshot's held ({:.4e}, \
         {:.4e}) + spared ({:.4e}, {:.4e})",
        num(s, &["step"]),
        num(e, &["step"]),
        held[0],
        held[1],
        held[0].hypot(held[1]) / scale,
        grid[0],
        grid[1],
        booked(HELD_TERMS[0]),
        booked(HELD_TERMS[1]),
        booked(HELD_TERMS[2]),
        booked(HELD_TERMS[3]),
    );
    assert_eq!(num(e, &["step"]), HELD_STEPS as f64);
    assert_eq!(held, [booked(HELD_TERMS[0]) + booked(HELD_TERMS[2]), booked(HELD_TERMS[1]) + booked(HELD_TERMS[3])], "summary.json's held");
    for (k, &inv) in inv1.iter().enumerate() {
        let sum = ["grid", "sinks", "escaped", "held"].iter().map(|t| pair(e, t)[k]).sum::<f64>();
        assert_eq!(inv, sum, "the invariant, axis {k}: grid + sinks + escaped + held");
    }
    assert!(
        drift <= HELD_BAND,
        "invariant drift {drift:.3e} of Σm|u| with held over {HELD_BAND:.0e} (without held {without:.3e}): held does not account for what the grid lost"
    );
    assert_grid_matches_the_state(&out);
}

/// M0-D71d: an H disk (a = 16, Σc = 1, T 2) driven at (1, 0.3) into a held C/O block (4 × 64, Σ 20 ≥ σ_hold, T_floor, the
/// shipped K's), gravity off, a leave world, 500 steps: the gas is turned back by the block's walls and the impulse it gives
/// the block is booked `held` (§2.3.4 [M0-TG2]). Graded: momentum (grid + sinks + escaped + held) to 1e-6 of Σm|u| plus what
/// a vacuum reset removes, as the gravity-off leave case; `held` over 100 times that bound, so leaving it out of the
/// invariant breaks it (measured on the RTX 4090: held 0.26 of Σm|u|, drift 6.9e-6 against 2.2e-4). The block is 4 wide so
/// its mass within r ≤ 24 of any of its cells (at most 4 × 49 × 20 = 3,920, the disk's gas on top) stays under m_tov_sb
/// (4,853.17), the hold's gate (§0.5 [M0-T130]); 16 wide (≈ 15,700) it was never held (M0-T130's claim, 2026-11-04).
#[test]
fn gas_driven_against_a_held_block_books_held_and_the_momentum_holds() {
    let scene = format!(
        r#"{{"version": 1,
 "world": {{"width": {N}, "height": {N}, "edge": "leave"}},
 "slowdown": false,
 "switches": {{"gravity": false, "hydro": true, "heat": false, "reactions": false, "neutrinos": false, "sinks": false}},
 "objects": [
   {{"kind": "rect", "x0": 76, "y0": 32, "w": 4, "h": 64, "sigma": 20.0, "t": 0.05, "composition": {{"C": 0.5, "O": 0.5}}, "v": [0, 0]}},
   {{"kind": "disk", "x": 44, "y": 60, "a": 16, "sigma_c": 1.0, "t": 2.0, "composition": {{"H": 1.0}}, "v": [1.0, 0.3]}}
 ]}}"#
    );
    let out = run("held-wall", &scene);
    let d = drift(&out);
    let (s, e) = (out.start(), out.end());
    let pair = |v: &Value, k: &str| [0, 1].map(|i| v["momentum"][k][i].as_f64().unwrap_or_else(|| panic!("momentum.{k}: {v}")));
    let (held, held0) = (pair(e, "held"), pair(s, "held"));
    let scale = out.momentum_scale();
    let taken = (held[0] - held0[0]).hypot(held[1] - held0[1]) / scale;
    let cells = out.dump.world.cells();
    let u_max = (0..cells)
        .filter(|&i| out.dump.planes[i] > 1e-6)
        .map(|i| f64::from(out.dump.planes[cells + i]).hypot(f64::from(out.dump.planes[2 * cells + i])) / f64::from(out.dump.planes[i]))
        .fold(0.0, f64::max);
    let reset = num(e, &["mass", "vacuum_reset"]);
    let bound = BAND + reset * u_max / scale;
    println!(
        "SR-LEDGER-HELD wall: held ({:.4e}, {:.4e}) = {taken:.3e} of Σm|u| {scale:.4e}, escaped {}; vacuum_reset {reset:.3e} × u_max \
         {u_max:.3} → bound {bound:.3e}; mass drift {:.3e}, momentum drift {:.3e} of Σm|u|",
        held[0],
        held[1],
        e["momentum"]["escaped"],
        d.mass,
        d.momentum,
    );
    assert!(taken > 100.0 * bound, "held {taken:.3e} of Σm|u|: not over 100 × the bound {bound:.3e} — the block took no impulse");
    assert!(d.mass <= BAND, "mass invariant drift {:.3e}", d.mass);
    assert!(d.momentum <= bound, "momentum drift {:.3e} of Σm|u| against {bound:.3e}", d.momentum);
    assert_grid_matches_the_state(&out);
}

/// A snapshot written before [M0-TG2] (§2.9, §0.5 [M0-D76]): its `booked` list ends before the hold's four terms and its
/// records carry no `momentum.held` — restored, they read 0, every other term as written; today's snapshot keeps `held`
/// through the round trip; a list of any other length is refused. [M0-D109]: one written before `energy.edit_potential`
/// (41 terms, no `energy.edit_potential` in its records) restores it 0. [M0-D199]: one written before `vacuum_reset.mom_*`
/// (42 terms) restores them 0, its `momentum.escaped` as written. M1-T11b: one written before the turning reads it 0. NOT PROVEN (synthetic): a hand-made ledger.
#[test]
fn a_snapshot_from_before_the_hold_restores_with_the_held_terms_zero() {
    let physics = Physics::shipped().unwrap();
    let world = WorldConfig::new(64, 64).unwrap();
    let summary = BlockSummary { origin: [8, 8], size: [8, 8], columns: 2, blocks: vec![block(3.0, 1.0, -2.0, 0.5); 4], held: false, sinks: Vec::new() };
    let mut ledger = Ledger::new(world, &physics);
    ledger.restart(&summary, At { step: 1, sim_time: 0.5 });
    let mut booked = [0f64; N_TERMS];
    booked[index("escaped.mom_x")] = 0.5;
    booked[index("vacuum_reset.mom_x")] = 0.125;
    booked[index("vacuum_reset.mom_y")] = -0.25;
    for (k, name) in HELD_TERMS.iter().enumerate() {
        booked[index(name)] = 0.25 * (k + 1) as f64;
    }
    booked[index("energy.edit_potential")] = -2.0;
    let booked = Booked { totals: booked, turning_escaped: 0.1, turning_held: -0.7 };
    let end = ledger.update(&summary, &booked, At { step: 2, sim_time: 1.0 }).clone();
    assert_eq!(end.energy.edit_potential, -2.0);
    assert_eq!((end.angular.escaped, end.angular.held), (0.1, -0.7));
    assert_eq!(end.momentum.held, [0.25 + 0.75, 0.5 + 1.0]);
    assert_eq!(end.momentum.escaped, [0.5 + 0.125, -0.25], "escaped.mom_* + vacuum_reset.mom_*");
    assert_eq!(end.momentum.invariant(), [4.0 + 0.625 + 1.0, -8.0 - 0.25 + 1.5]);
    assert_eq!(ledger.json()["end"]["momentum"]["held"], serde_json::json!([1.0, 1.5]));

    // Today's snapshot round-trips the hold.
    let now = ledger.snapshot();
    let back = Ledger::restore(world, &physics, &now).unwrap();
    assert_eq!(back.last(), Some(&end));
    assert_eq!(back.snapshot(), now);

    // The same ledger as a tree before M1-T11b wrote it: no `turning`, no `angular` in either record, each read 0.
    let mut now = now;
    now.as_object_mut().unwrap().remove("turning").expect("today's snapshot carries it");
    for r in ["start", "last"] {
        now[r].as_object_mut().unwrap().remove("angular").expect("today's record carries it");
    }
    let back = Ledger::restore(world, &physics, &now).unwrap();
    let last = back.last().unwrap();
    assert_eq!((&last.angular, &last.momentum), (&Angular::default(), &end.momentum));
    assert_eq!(back.snapshot()["turning"], serde_json::json!({"escaped": "0.0", "held": "0.0"}));

    // The same ledger as a pre-[M0-D199] tree wrote it: 42 terms, no `vacuum_reset.mom_*`; the records, `momentum.escaped`
    // among them, as written.
    let reset = index("vacuum_reset.mom_x");
    assert_eq!((reset, N_TERMS), (42, 44), "vacuum_reset.mom_x, _y are TERMS' last two");
    let mut before_reset = now.clone();
    before_reset["booked"].as_array_mut().unwrap().truncate(reset);
    let back = Ledger::restore(world, &physics, &before_reset).unwrap();
    let last = back.last().unwrap();
    assert_eq!(last.momentum.escaped, end.momentum.escaped, "momentum.escaped as written");
    assert_eq!(last.momentum.invariant(), end.momentum.invariant());
    assert_eq!(back.snapshot()["booked"].as_array().unwrap()[reset..], ["0.0", "0.0"], "vacuum_reset.mom_* restored 0");
    assert_eq!(back.snapshot()["booked"][index("escaped.mom_x")], now["booked"][index("escaped.mom_x")]);

    // The same ledger as a pre-[M0-D109] tree wrote it: 41 terms, no `energy.edit_potential` in either record.
    let edit = index("energy.edit_potential");
    assert_eq!((edit, reset), (41, 42), "edit_potential is the term before vacuum_reset.mom_x");
    let mut before_edit = before_reset.clone();
    before_edit["booked"].as_array_mut().unwrap().truncate(edit);
    for r in ["start", "last"] {
        before_edit[r]["energy"].as_object_mut().unwrap().remove("edit_potential");
    }
    let back = Ledger::restore(world, &physics, &before_edit).unwrap();
    let last = back.last().unwrap();
    assert_eq!(last.energy.edit_potential, 0.0);
    assert_eq!(last.energy.invariant(), end.energy.invariant() - 2.0);
    assert_eq!(back.snapshot()["booked"][edit], "0.0", "edit_potential restored");

    // The same ledger as a pre-[M0-TG2] tree wrote it: 37 terms, no `momentum.held` nor `energy.edit_potential`.
    let first = index(HELD_TERMS[0]);
    assert_eq!((first, edit - first), (37, 4), "the hold's terms are the four before edit_potential");
    let mut old = before_edit.clone();
    old["booked"].as_array_mut().unwrap().truncate(first);
    for r in ["start", "last"] {
        old[r]["momentum"].as_object_mut().unwrap().remove("held");
    }
    let back = Ledger::restore(world, &physics, &old).unwrap();
    let last = back.last().unwrap();
    assert_eq!(last.momentum.held, [0.0, 0.0]);
    assert_eq!((last.momentum.grid, last.momentum.escaped), (end.momentum.grid, end.momentum.escaped));
    assert_eq!(last.momentum.invariant(), [4.0 + 0.625, -8.0 - 0.25]);
    assert_eq!(last.mass, end.mass);
    assert_eq!(last.energy, Energy { edit_potential: 0.0, ..end.energy.clone() });
    let restored = back.snapshot();
    let tail: Vec<&str> = restored["booked"].as_array().unwrap()[first..].iter().map(|v| v.as_str().unwrap()).collect();
    assert_eq!(tail, ["0.0"; 7], "the hold's terms, edit_potential and vacuum_reset.mom_* restored");
    for k in 0..first {
        assert_eq!(restored["booked"][k], now["booked"][k], "booked term {k}");
    }

    // Any other length is refused (the 42, 41 and 37 above are the ones accepted): first − 1, first + 2, 43 — one of
    // [M0-D199]'s pair — and 45 (padded).
    for len in [first - 1, first + 2, reset + 1, N_TERMS + 1] {
        let mut bad = now.clone();
        bad["booked"].as_array_mut().unwrap().resize(len, serde_json::json!("0.0"));
        assert!(Ledger::restore(world, &physics, &bad).is_err(), "a {len}-term booked list restored");
    }
}


/// The turning about the world's centre of the escaped and of the held momenta in a whole read-back, each slot at its own
/// place (m1_contrat.md §2.1), with the sum of the magnitudes: what [`take_booked`] sums by rows, slot by slot.
fn booked_turning(world: WorldConfig, planes: &[f32]) -> [(f64, f64); 2] {
    let (w, h) = (world.width as usize, world.height as usize);
    let place = |domain: Domain, i: usize| match domain {
        Domain::Cells => [(i % w) as f64 + 0.5, (i / w) as f64 + 0.5],
        Domain::EdgeFaces if i < h => [0.0, i as f64 + 0.5],
        Domain::EdgeFaces if i < 2 * h => [w as f64, (i - h) as f64 + 0.5],
        Domain::EdgeFaces if i < 2 * h + w => [(i - 2 * h) as f64 + 0.5, 0.0],
        Domain::EdgeFaces => [(i - 2 * h - w) as f64 + 0.5, h as f64],
    };
    let (mut base, mut sums) = (0, [(0.0, 0.0); 2]);
    for group in &BOOK_GROUPS {
        for term in &TERMS[group.terms.clone()] {
            let slots = group.domain.slots(world);
            let (route, axis) = match term.name.rsplit_once(".mom_") {
                Some(("escaped" | "vacuum_reset", axis)) => (0, axis),
                Some(("held" | "held.spared", axis)) => (1, axis),
                _ => {
                    base += slots;
                    continue;
                }
            };
            for (i, &p) in planes[base..base + slots].iter().enumerate() {
                let [x, y] = place(group.domain, i);
                let l = f64::from(p) * if axis == "y" { x - w as f64 / 2.0 } else { h as f64 / 2.0 - y };
                (sums[route].0, sums[route].1) = (sums[route].0 + l, sums[route].1 + l.abs());
            }
            base += slots;
        }
    }
    sums
}

/// M1-D21: [`take_booked`] copies only the booked groups a pass of the run writes ([`BookedReader`]), into one staging
/// buffer kept from call to call, and its totals are [`book_totals`]' of the whole read-back, bit for bit. Every slot of
/// every group the run writes holds a value of its own, the large ones cancelling in part, so that the order of the sum
/// shows; twice over the same reader, with other values. With P0's edits every booked group is written; without them the
/// three groups only P0 and its edit chain write stay as cleared. The booked groups are cleared after the read, the frame
/// accumulators' are not. M1-T11b: the turning it sums in the same walk against a sum slot by slot, within 1e-12 of the
/// magnitudes' sum.
#[test]
fn the_booked_read_back_equals_the_whole_read_backs_totals_bit_for_bit() {
    const EDIT_ONLY: [&str; 3] = ["booking.tools_mass", "booking.tools_energy", "booking.edit_potential"];
    let gpu = crate::device();
    let world = WorldConfig::new(128, 96).unwrap();
    let booking = Booking::new(&gpu.device, world).unwrap();
    let whole = || book_totals(world, &booking.readback(&gpu.device, &gpu.queue));
    // The run with the edits first: its reads leave the groups the other run never writes cleared.
    for edits in [true, false] {
        let reader = BookedReader::new(&gpu.device, &booking, edits);
        for call in 0..2usize {
            let mut written = [false; N_TERMS];
            for (g, group) in BOOK_GROUPS.iter().enumerate() {
                if !edits && EDIT_ONLY.contains(&group.name) {
                    continue;
                }
                written[group.terms.clone()].fill(true);
                let bytes: Vec<u8> = (0..group.terms.len() * group.domain.slots(world))
                    .flat_map(|i| {
                        let small = ((i * 7919 + g * 131 + call * 17) % 1009 + 1) as f32 * 1e-3;
                        match i % 5 {
                            0 => 3.0e17 * small,
                            2 => -1.0e17,
                            _ => small,
                        }
                        .to_le_bytes()
                    })
                    .collect();
                gpu.queue.write_buffer(booking.group(g), 0, &bytes);
            }
            let want = whole();
            let turning = booked_turning(world, &booking.readback(&gpu.device, &gpu.queue));
            let got = take_booked(&gpu.device, &gpu.queue, &booking, &reader);
            let after = whole();
            for (what, got, (want, scale)) in [("escaped", got.turning_escaped, turning[0]), ("held", got.turning_held, turning[1])] {
                assert!(want != 0.0 && (got - want).abs() <= 1e-12 * scale, "turning {what} (edits {edits}, call {call}): {got:e} against {want:e}");
            }
            for (k, term) in TERMS.iter().enumerate() {
                let at = format!("{} (edits {edits}, call {call})", term.name);
                assert!(!written[k] || want[k] != 0.0, "{at}: written, and its total is 0");
                let read = if term.accumulator { 0.0 } else { want[k] };
                assert_eq!(got.totals[k].to_bits(), read.to_bits(), "{at}: read {:e}, the whole booking holds {read:e}", got.totals[k]);
                let left = if term.accumulator { want[k] } else { 0.0 };
                assert_eq!(after[k].to_bits(), left.to_bits(), "{at}: {:e} left after the read, expected {left:e}", after[k]);
            }
        }
    }
}
