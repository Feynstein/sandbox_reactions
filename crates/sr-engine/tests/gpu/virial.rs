//! M0-T100 — virial equilibrium (contract §5.1's G-VIR; SM-O3, SM-E2 with n = −1): the Sun-like preset, at calibration's mass in the
//! default world, 20 τ_dyn after it ignites reads |(2K + 2∫Π dA)/W + 1| ≤ 3 % — the sheet's 2K + 2∫Π dA + W = 0. *UNVERIFIED* (§5.5):
//! a red is a D, or a question when the tolerance is at stake, never a looser number.
//!
//! The life is run twice on the physics adapter (R12), both through `run_scene_captured` under the same progress hook (frames of 16
//! steps, so the two runs frame alike and the second is the first's continuation to the step):
//! 1. to `--until event:ignition`, the hook reading the first frame whose object has `ignited` (§1.9.4) — its sim time and its τ_dyn
//!    (§1.9.2: √(R₉₀³/GM)); the target is that time + 20 × that τ_dyn;
//! 2. from the start to `--until sim_time:<target>` — the run's end dump is the state graded, and the second run's ignition frame must
//!    be the first's (the two lives agree).
//!
//! The dump is read in f64, none of the run's own sums trusted:
//! - **K** = Σ ½|mom|²/Σ over every cell with Σ > 0 (the summary's own gate; the gas's kinetic energy);
//! - **∫Π dA** = Σ Π over the same cells, Π the equation of state's (`Eos::pi`) at the cell's ε_th (`Eos::thermal`: E/Σ − ½|u|² − ε_cold);
//! - **W** = ½ Σ Σ·φ over the same cells, φ the §1.4.2 kernel's solve over every cell with Σ ≥ σ_vac (G = 1, the CPU reference).
//!   The case refuses a state with a sink (the Sun-like has none: a sink in it is its own failure, not a virial to read) — the
//!   adversarial «W without the sinks» cannot arise — and W is checked against the run's own ledger (`ledger.end.energy.potential`,
//!   the GPU's ½Σmφ at the same step): within [`W_AGREE`], so a W summed with the wrong half (½ left out: ×2) or with the wrong
//!   source is red here before the virial is read.
//!
//! Readings declared (M0-T100; cheap to reverse):
//! 1. **τ_dyn is the object's at the ignition frame** (the heaviest object's `Star::tau_dyn`), fixed for the 20; the contract says «20 τ_dyn
//!    after ignition» and a τ_dyn that moves with the star would move the target.
//! 2. **K is the gas's** — the sinks' ½Mv² is not in it (§1.9.2), and the case has no sink.
//! 3. **One reading at the target** — the end of the run, the first step at or past it — not a window.
//!
//! The case grades its graders on hand-made values first (K, Π and W on a two-cell and a hot-cell world against their closed forms, the
//! verdict's bound either side, a NaN and a sink refused).

use std::path::{Path, PathBuf};

use serde_json::Value;
use sr_engine::dump::Dump;
use sr_engine::headless::{parse_args, run_scene_captured, Progress, Tick};
use sr_engine::scene::Scene;
use sr_engine::state::SPECIES;
use sr_physics::calibration;
use sr_physics::eos::Eos;
use sr_physics::reference::grav::{Gravity, SELF_CELL};
use sr_physics::registry::{Elements, Physics, N_SPECIES};

/// §5.1: the tolerance on |(2K + 2∫Π dA)/W + 1|.
const TOL: f64 = 0.03;
/// §5.1: the target is this many τ_dyn after ignition.
const N_TAU: f64 = 20.0;
/// The twin's W against the ledger's (declared before the first run; the GPU sums in f32 and its φ is the step's time-centred one).
const W_AGREE: f64 = 0.01;
/// G in the sandbox's units (§2.1).
const G: f64 = 1.0;
/// Each run's step cap: five times the life as measured (ignition at step 673, the target at 4,064 on the RTX 5090, 2026-11-30), so a
/// life that never ignites or never reaches its target (a plant's) is red in under a minute, never the 200,000-step wait.
const MAX_STEPS: u64 = 20_000;

struct Constants {
    eos: Eos,
    elements: Elements,
    sigma_vac: f64,
}

fn constants() -> Constants {
    let physics = Physics::shipped().expect("the shipped constants");
    Constants {
        eos: Eos::from_physics(&physics).expect("the shipped equation of state"),
        elements: Elements::shipped().expect("the shipped elements"),
        sigma_vac: physics.get("sigma_vac").expect("sigma_vac is a physics.json key"),
    }
}

// ---- the reading of one state ----

/// K, ∫Π dA and W of a state, and the virial's residual (2K + 2∫Π dA)/W + 1.
#[derive(Clone, Copy, Debug)]
struct Virial {
    k: f64,
    pi: f64,
    w: f64,
}

impl Virial {
    fn residual(&self) -> f64 {
        (2.0 * self.k + 2.0 * self.pi) / self.w + 1.0
    }
}

/// §5.1's reading of the 14 canonical planes of a `w` × `h` world (σ, mom_x, mom_y, energy, the ten mass fractions); a state with a
/// sink, a short plane or a non-finite Σ is refused.
fn read_virial(c: &Constants, planes: &[f32], w: usize, h: usize, sinks: usize) -> Result<Virial, String> {
    let cells = w * h;
    if sinks != 0 {
        return Err(format!("{sinks} sink(s) in the state: G-VIR reads the Sun-like without one"));
    }
    if planes.len() != 14 * cells {
        return Err(format!("{} values for the {w} × {h} world's 14 planes", planes.len()));
    }
    let p = |channel: usize, i: usize| f64::from(planes[channel * cells + i]);
    let sigma: Vec<f64> = (0..cells).map(|i| p(0, i)).collect();
    if sigma.iter().any(|s| !s.is_finite()) {
        return Err("a non-finite Σ".into());
    }
    let source: Vec<f64> = sigma.iter().map(|&s| if s >= c.sigma_vac { s } else { 0.0 }).collect();
    let phi = Gravity::new(G).potential(&source, w, h).map_err(|e| format!("the potential: {e:?}"))?;
    let (mut k, mut pi, mut phi_m) = (0.0, 0.0, 0.0);
    for i in 0..cells {
        let s = sigma[i];
        if s <= 0.0 {
            continue;
        }
        let x: [f64; N_SPECIES] = std::array::from_fn(|n| p(SPECIES.start + n, i));
        let comp = c.elements.composition(&x);
        let mom = [p(1, i), p(2, i)];
        let th = c.eos.thermal(p(3, i), s, mom, comp.y_e, x[N_SPECIES - 1], 1.0 / comp.inv_mu);
        k += 0.5 * (mom[0] * mom[0] + mom[1] * mom[1]) / s;
        pi += c.eos.pi(s, th.eps_th, comp.y_e, x[N_SPECIES - 1]);
        phi_m += s * phi[i];
    }
    let v = Virial { k, pi, w: 0.5 * phi_m };
    if !(v.k.is_finite() && v.pi.is_finite() && v.w.is_finite() && v.w < 0.0) {
        return Err(format!("K {}, ∫Π dA {}, W {}: W must be finite and negative", v.k, v.pi, v.w));
    }
    Ok(v)
}

/// The verdict: the residual within [`TOL`] (a NaN is not).
fn holds(v: &Virial) -> bool {
    v.residual().abs() <= TOL
}

/// W against the ledger's, within [`W_AGREE`].
fn w_agrees(w: f64, ledger_w: f64) -> bool {
    ledger_w < 0.0 && ((w - ledger_w) / ledger_w).abs() <= W_AGREE
}

// ---- the graders on hand-made values ----

/// A 64 × 64 world of pure hydrogen cells: `(x, y, Σ, ε_th, u)` each at rest in y, E = Σ(ε_th + ε_cold) + ½Σu².
fn hand_made(c: &Constants, cells_in: &[(usize, usize, f32, f32, f32)]) -> Vec<f32> {
    let (w, h) = (64usize, 64usize);
    let y_e = c.elements.composition(&std::array::from_fn(|n| if n == 0 { 1.0 } else { 0.0 })).y_e;
    let cells = w * h;
    let mut planes = vec![0.0f32; 14 * cells];
    for &(x, y, s, eps, u) in cells_in {
        let i = y * w + x;
        planes[i] = s;
        planes[cells + i] = s * u;
        planes[3 * cells + i] = s * (eps + c.eos.eps_cold(f64::from(s), y_e, 0.0) as f32) + 0.5 * s * u * u;
        planes[SPECIES.start * cells + i] = 1.0;
    }
    planes
}

fn graders_are_graded() {
    let c = constants();
    // W: two unit-Σ cells 10 apart — ½ΣΣφ = −G (SELF_CELL + 1/10) exactly (each φ is its own cell's self term and the other's 1/r);
    // a W summed with the wrong half would read twice that, one without the self term −G/10.
    let two = hand_made(&c, &[(20, 32, 1.0, 0.0, 0.0), (30, 32, 1.0, 0.0, 0.0)]);
    let v = read_virial(&c, &two, 64, 64, 0).expect("a two-cell world reads");
    let w = -G * (SELF_CELL + 0.1);
    assert!((v.w / w - 1.0).abs() < 1e-5, "W of two unit cells 10 apart: read {}, closed form {w}", v.w);
    assert_eq!(v.k, 0.0, "K at rest");
    // K: one cell of Σ 2 moving at u 3 — ½·2·9 = 9; Π: the equation of state's own at its ε_th (cold-pressure free hydrogen: Π = Σ·ε_th
    // plus the electrons' cold part the twin adds, so the expectation is built from the same call on the same inputs).
    let hot = hand_made(&c, &[(20, 32, 2.0, 0.5, 3.0), (30, 32, 1.0, 4.0, 0.0)]);
    let v = read_virial(&c, &hot, 64, 64, 0).unwrap();
    assert!((v.k - 9.0).abs() < 1e-5, "K of Σ 2 at u 3: read {}", v.k);
    let comp = c.elements.composition(&std::array::from_fn(|n| if n == 0 { 1.0 } else { 0.0 }));
    let pi_of = |s: f64, eps: f64| c.eos.pi(s, eps, comp.y_e, 0.0);
    let want = pi_of(2.0, 0.5) + pi_of(1.0, 4.0);
    assert!((v.pi - want).abs() < 1e-4 * want, "∫Π dA of the two cells: read {}, wanted {want}", v.pi);
    assert!(pi_of(1.0, 4.0) > pi_of(1.0, 0.5), "Π rises with ε_th");
    // The verdict: the bound either side, on both signs (a plain Virial whose residual is built to the value).
    let at = |r: f64| Virial { k: 0.0, pi: (1.0 - r) / 2.0, w: -1.0 }; // (0 + 2π)/(−1) + 1 = 1 − 2π = r
    for (r, ok) in [(0.0, true), (0.0299, true), (-0.0299, true), (0.0301, false), (-0.0301, false), (0.2, false)] {
        let v = at(r);
        assert!((v.residual() - r).abs() < 1e-12, "the grader's own arithmetic: {} against {r}", v.residual());
        assert_eq!(holds(&v), ok, "residual {r}: the verdict");
    }
    assert!(!holds(&Virial { k: f64::NAN, pi: 1.0, w: -1.0 }), "a NaN residual passed");
    // W against the ledger's: 1 % either side, the wrong half and a sign flip refused.
    assert!(w_agrees(-100.0, -100.0) && w_agrees(-100.9, -100.0) && w_agrees(-99.1, -100.0));
    assert!(!w_agrees(-102.0, -100.0) && !w_agrees(-50.0, -100.0) && !w_agrees(100.0, -100.0) && !w_agrees(-100.0, 0.0));
    // Refusals: a sink, a short plane, a NaN Σ.
    assert!(read_virial(&c, &two, 64, 64, 1).is_err(), "a state with a sink read");
    assert!(read_virial(&c, &two[..100], 64, 64, 0).is_err(), "a short plane read");
    let mut bad = two.clone();
    bad[0] = f32::NAN;
    assert!(read_virial(&c, &bad, 64, 64, 0).is_err(), "a NaN Σ read");
}

// ---- the life ----

/// What the two runs gave.
struct Run {
    ignition_step: u64,
    ignition_time: f64,
    tau_dyn: f64,
    target: f64,
    end_step: u64,
    end_time: f64,
    reading: Virial,
    ledger_w: f64,
    /// The object's own 2P/|W| at the last frame, printed beside ours (not graded: the object is its connected gas, ours the grid).
    object_virial: Option<f64>,
    adapter: String,
}

fn adapter_args(args: &mut Vec<String>) {
    if let Ok(a) = std::env::var("SR_TEST_ADAPTER") {
        args.extend(["--adapter".to_string(), a]);
    }
}

/// One run of the Sun-like at calibration's mass to `until`; its hook's first ignited frame `(step, sim_time, τ_dyn)`, its last
/// frame's step and object 2P/|W|, the stdout lines and summary.json.
fn life(until: &str, out: &Path) -> (Option<(u64, f64, f64)>, Option<f64>, Vec<String>, Value) {
    let cal = calibration::resolve(calibration::EMBEDDED, true).unwrap().expect("a calibration");
    let scene = Scene::preset_mass("sun", cal.preset_mass_sb.sun, Default::default()).unwrap();
    let mut args: Vec<String> =
        ["--scene", "virial:sun", "--until", until, "--max-steps", &MAX_STEPS.to_string(), "--out", &out.display().to_string()].map(String::from).to_vec();
    adapter_args(&mut args);
    let mut first: Option<(u64, f64, f64)> = None;
    let mut last: Option<f64> = None;
    let mut tick = |t: &Tick| {
        if let Some(s) = &t.star {
            last = Some(s.virial);
            if s.ignited && first.is_none() {
                first = Some((t.step, t.sim_time, s.tau_dyn));
            }
        }
    };
    let mut saved = |_: u64, _: f64, _: &str| {};
    let progress = Progress { every: 16, tick: &mut tick, checkpoint_every: None, saved: &mut saved };
    let (code, lines) = run_scene_captured(parse_args(&args).unwrap(), scene, Some(progress));
    assert_eq!(code, 0, "the Sun-like run to {until} met no end within {MAX_STEPS} steps (exit {code}): {:?}", lines.last());
    let summary = serde_json::from_slice(&std::fs::read(out.join("summary.json")).expect("summary.json")).expect("summary.json parses");
    (first, last, lines, summary)
}

fn run() -> Run {
    let dir: PathBuf = std::env::temp_dir().join(format!("sr-virial-{}", std::process::id()));
    let _ = std::fs::remove_dir_all(&dir);
    let (one, two) = (dir.join("ignition"), dir.join("target"));
    let (first, _, _, _) = life("event:ignition", &one);
    let (ignition_step, ignition_time, tau_dyn) = first.expect("the Sun-like object never showed ignited before its ignition event ended the run");
    assert!(tau_dyn > 0.0 && tau_dyn.is_finite(), "τ_dyn {tau_dyn} at the ignition frame");
    let target = ignition_time + N_TAU * tau_dyn;
    println!("SR-VIRIAL ignition at step {ignition_step}, t {ignition_time:.3}, τ_dyn {tau_dyn:.4}; target t = {target:.3} (ignition + {N_TAU} τ_dyn)");
    let (again, object_virial, lines, summary) = life(&format!("sim_time:{target}"), &two);
    assert_eq!(again.map(|a| a.0), Some(ignition_step), "the second run's ignition frame is not the first's: the two lives disagree");
    // The run's end dump: the latest `s_<step>.bin` it wrote.
    let newest = std::fs::read_dir(two.join("dumps"))
        .expect("the run's dumps folder")
        .flatten()
        .filter_map(|e| e.file_name().to_string_lossy().strip_prefix("s_").and_then(|s| s.strip_suffix(".bin")).and_then(|s| s.parse::<u64>().ok()))
        .max()
        .expect("the run wrote an end dump");
    let path = two.join("dumps").join(format!("s_{newest}.bin"));
    let d = Dump::read(&path).unwrap_or_else(|e| panic!("{}: {e}", path.display()));
    let reading = read_virial(&constants(), &d.planes, d.world.width as usize, d.world.height as usize, d.sinks.len()).unwrap_or_else(|e| panic!("step {}: {e}", d.step));
    let ledger_w = summary["ledger"]["end"]["energy"]["potential"].as_f64().unwrap_or_else(|| panic!("no ledger.end.energy.potential in summary.json"));
    let adapter = lines.iter().find(|l| l.starts_with("SR-ADAPTER")).cloned().unwrap_or_else(|| "SR-ADAPTER (not printed)".to_string());
    let _ = std::fs::remove_dir_all(&dir);
    Run { ignition_step, ignition_time, tau_dyn, target, end_step: d.step, end_time: d.sim_time, reading, ledger_w, object_virial, adapter }
}

#[test]
fn the_sun_like_is_in_virial_equilibrium_20_tau_dyn_after_ignition() {
    graders_are_graded();
    let r = run();
    let v = r.reading;
    println!("{}", r.adapter);
    println!(
        "SR-VIRIAL step {} t {:.3} ({:.2} τ_dyn after ignition at step {}): K {:.4}, ∫Π dA {:.4}, W {:.4} (ledger {:.4}); 2P/|W| {:.4} (the object's own {:?}); (2K + 2∫Π dA)/W + 1 = {:+.5} (bound {TOL})",
        r.end_step,
        r.end_time,
        (r.end_time - r.ignition_time) / r.tau_dyn,
        r.ignition_step,
        v.k,
        v.pi,
        v.w,
        r.ledger_w,
        2.0 * v.pi / v.w.abs(),
        r.object_virial,
        v.residual()
    );
    assert!(r.end_time >= r.target, "the run ended at t {} before the target {}", r.end_time, r.target);
    assert!(w_agrees(v.w, r.ledger_w), "W from the dump {:.4} against the ledger's {:.4}: outside {W_AGREE} — the sum or its half is wrong", v.w, r.ledger_w);
    assert!(
        holds(&v),
        "G-VIR is UNVERIFIED: |(2K + 2∫Π dA)/W + 1| = {:.5} > {TOL} at step {} (t {:.3}, {N_TAU} τ_dyn after ignition): K {:.4}, ∫Π dA {:.4}, W {:.4}",
        v.residual().abs(),
        r.end_step,
        r.end_time,
        v.k,
        v.pi,
        v.w
    );
}
