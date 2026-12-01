//! M0-T101 — the thermostat (contract §5.1's G-THERMO; SM-O13, SM-E24, SP-E1): the Sun-like preset at X_H,c = 0.5 takes a +10 % kick
//! to the ε_th of its central cells and its central temperature returns within 2 % of its prior value inside 3 τ_KH, never above
//! 1.5 × that value. *UNVERIFIED* (§5.5): a red is a D, or a question when the tolerance is at stake, never a looser number.
//!
//! One life on the physics adapter (R12): the Sun-like at calibration's mass in the default world, with an edits file (§2.12.5) whose
//! first entry is `{"at": {"step": KICK_STEP}, "edit": {"kind": "heat", "dx": 0, "dy": 0, "radius": 3, "frames": 2}}` — the tool the
//! player holds — and whose second is a heat on a vacuum cell at the world's corner at the next step, which changes nothing but cuts
//! the chunk there, so that the progress hook reads the state at step KICK_STEP (the prior) and again at KICK_STEP + 1 (the kicked
//! state, one step after the kick) and then every frame of 16 steps; a checkpoint every [`CHECKPOINT_EVERY`] steps is read by the hook for
//! W (the §1.4.2 kernel's solve by the CPU reference, as G-VIR's). KICK_STEP is measured (below): a state trigger
//! (`object_until x_h_c_below`) holds the run to one step a chunk — 12 steps a second against 170 — so the step it fires at is the
//! constant, and the case refuses a life whose X_H,c at that step is not within [`X_H_C_TOL`] of 0.5.
//!
//! Readings declared (M0-T101; cheap to reverse):
//! 1. **The kick** is the heat tool at (0, 0) from the cloud's centre, radius 3 (the disk dx² + dy² ≤ 9: 29 cells, the central 5 × 5 and
//!    the four cells at distance 3), two frames held in the one step: ε_th × heat_factor² = × 1.05² = **+10.25 %** (the tool's factor is
//!    1.05 a frame, so +10 % exactly is not one the tool makes).
//! 2. **X_H,c = 0.5** is read to ±[`X_H_C_TOL`] (0.005: ≈ 1,000 steps of the life, where X_H,c falls 5 × 10⁻⁶ a step), at the step
//!    the kick is fired at. **The prior value** is the object's T_c at that step (the last before the kick); **the kicked state** is
//!    the next step's — the kick lands in the P0 of the step after the boundary that held the trigger (M0-T77).
//! 3. **τ_KH = |W| / 2L** (the contract's), W the last checkpoint's before the kick (§1.4.2's potential energy of the grid by the twin,
//!    refused with a sink) and L the tracker's luminosity at the step the trigger read; the window is 3 τ_KH of sim time from that step.
//! 4. **«Returns within 2 %»** is T_c (against the control, reading 6) back within 2 % of the prior value and staying there to the window's end — the last stretch of
//!    in-band steps must begin at or before the window's end and run to it (a pass through the band on the way to an undershoot, or a
//!    ring that leaves it again, is not a return); the first step in the band is printed beside it; **«never above 1.5 ×»** is
//!    read over every step from the kick to the window's end.
//! 5. **The kick is read back one step after it** (the adversarial): the kicked state's T_c is at least [`KICK_MIN`] over the prior value
//!    (the floors pass or the box re-fit erasing the kick would show as a rise of ~0) and the run's ledger books a positive tools energy
//!    (the only tool of the run is the kick).
//!
//! 6. **The prior value is the unkicked life's** (the lead, 2026-11-30, «Against an unkicked control (Recommended)»; §0.5 [M0-T101]): the
//!    Sun-like's own burning moves T_c as X_H,c falls (the first run of the literal check, logs/M0-T101.thermostat.log: the kick erased
//!    in 2 t.u. and T_c +9.1 % of its value at the kick by 3 τ_KH, the star's drift, not the kick's). The life runs twice — kicked,
//!    then a control with the same two chunk cuts and no kick, to the kicked window's end — and every reading above is of
//!    T_c(kicked) / T_c(control) at the same sim time (the control's T_c interpolated between its frames): that ratio at the step the
//!    trigger read is the prior (the two lives must agree there within [`PRE_AGREE`], or they are not one life), «returns within 2 %»
//!    is that ratio within 2 % of its prior value, «never above 1.5 ×» is its peak. The tolerances are the contract's.
//!
//! The case that reads the life grades its graders on hand-made series first (a relaxation either side of the window, a kick erased, a
//! peak over the bound, a NaN, the band's edges, W and τ_KH on closed forms).

use std::cell::RefCell;
use std::path::{Path, PathBuf};

use serde_json::Value;
use sr_engine::dump::Dump;
use sr_engine::headless::{parse_args, run_scene_captured, Progress, Tick};
use sr_engine::scene::Scene;
use sr_physics::calibration;
use sr_physics::reference::grav::{Gravity, SELF_CELL};
use sr_physics::registry::Physics;

/// §5.1: T_c returns to within this of its prior value.
const TOL: f64 = 0.02;
/// §5.1: T_c never exceeds this × its prior value.
const PEAK_MAX: f64 = 1.5;
/// §5.1: the return happens inside this many τ_KH.
const N_TAU: f64 = 3.0;
/// The kick's X_H,c (§5.1), read to this much either side at the step the kick is fired at.
const X_H_C: f64 = 0.5;
const X_H_C_TOL: f64 = 0.005;
/// The step the kick is fired at: the Sun-like's X_H,c ≈ 0.5 (measured on the RTX 5090, 2026-11-30: X_H,c 0.50337 at step 50,001 and 0.4869 at 53,009; τ_KH ≈ 116 there, logs/M0-T101.probe.log).
const KICK_STEP: u64 = 50_600;
/// The edits file (`kick`: the kicked life; else the control's, the same two chunk cuts and no kick): the kick as the tool makes it (see the header's reading 1) — two frames at (0, 0), radius 3 — at [`KICK_STEP`], and
/// at the next step a heat on a cell 390 cells from the centre in each axis (Σ under σ_vac: the tool leaves it as it is) that only cuts the
/// chunk there.
fn edits(kick: bool) -> String {
    // The control's first entry is the same cut with nothing in it: a heat on the corner cell, which the tool leaves as it is.
    let first = if kick { r#""dx": 0, "dy": 0, "radius": 3, "frames": 2"# } else { r#""dx": -390, "dy": -390, "radius": 1"# };
    format!(
        r#"[{{"at": {{"step": {KICK_STEP}}}, "edit": {{"kind": "heat", {first}}}}},
 {{"at": {{"step": {}}}, "edit": {{"kind": "heat", "dx": -390, "dy": -390, "radius": 1}}}}]"#,
        KICK_STEP + 1
    )
}
/// The least T_c rise one step after the kick that shows it landed (declared before the first run: the kick is +10.25 % of ε_th, of
/// which T_c takes the thermal part; a kick erased reads ~0).
const KICK_MIN: f64 = 0.02;
/// The two lives' T_c must agree at the kick's step to this much (relative): the control is the kicked life without the kick.
const PRE_AGREE: f64 = 1e-3;
/// A checkpoint every this many steps; W is read from the last one before the kick.
const CHECKPOINT_EVERY: u64 = 2_000;
/// The life's sim-time stop (measured on the RTX 5090, 2026-11-30: the kick at t ≈ 575, the window 3 τ_KH ≈ 350 after it; a stop before
/// the window's end is red, naming this constant).
const T_END: f64 = 1_000.0;
/// The control runs this far past the kicked life's window end, so that its last frames bracket the window's.
const CONTROL_MARGIN: f64 = 5.0;
/// The run's step cap.
const MAX_STEPS: u64 = 250_000;
/// G in the sandbox's units (§2.1).
const G: f64 = 1.0;

// ---- the readings ----

/// One step's reading of the heaviest object: `(step, sim_time, T_c, X_H,c, L)`.
#[derive(Clone, Copy, Debug)]
struct Frame {
    step: u64,
    t: f64,
    t_c: f64,
    x_h_c: f64,
    lum: f64,
}

/// What the kick did.
#[derive(Clone, Copy, Debug)]
struct Reading {
    /// The kicked state's T_c over the prior, minus 1.
    kicked: f64,
    /// The highest T_c over the prior, from the kick to the window's end.
    peak: f64,
    /// The sim time, counted from the kick, at which the last stretch of steps within [`TOL`] of the prior begins and runs to the
    /// window's end (`None`: the window's last step is out of the band).
    returned_after: Option<f64>,
    /// The first sim time after the kicked state with T_c within [`TOL`] of the prior, counted from the kick (reported, not graded).
    first_touch: Option<f64>,
    /// T_c over the prior at the window's end, minus 1 (reported, not graded).
    end: f64,
    window: f64,
}

/// The index of the frame at `kick_step`, the last step before the kick; the next frame must be the kicked state's, one step on, and
/// the object's X_H,c at `kick_step` within [`X_H_C_TOL`] of [`X_H_C`].
fn kick_index(frames: &[Frame], kick_step: u64) -> Result<usize, String> {
    let k = frames.iter().position(|f| f.step == kick_step).ok_or_else(|| format!("no frame at the kick's step {kick_step}"))?;
    match frames.get(k + 1) {
        Some(next) if next.step == kick_step + 1 => {}
        other => return Err(format!("the frame after step {kick_step} is {:?}, not step {}", other.map(|f| f.step), kick_step + 1)),
    }
    let x = frames[k].x_h_c;
    if !((x - X_H_C).abs() <= X_H_C_TOL) {
        return Err(format!("X_H,c is {x:.4} at step {kick_step}, not {X_H_C} ± {X_H_C_TOL}: re-measure KICK_STEP"));
    }
    Ok(k)
}

/// τ_KH = |W| / 2L (§5.1); a W that is not finite and negative, or an L that is not finite and positive, is refused.
fn tau_kh(w: f64, lum: f64) -> Result<f64, String> {
    if !(w.is_finite() && w < 0.0) {
        return Err(format!("W {w}: must be finite and negative"));
    }
    if !(lum.is_finite() && lum > 0.0) {
        return Err(format!("L {lum}: must be finite and positive"));
    }
    Ok(-w / (2.0 * lum))
}

/// The kick read off the frames: `k` the index of the step the trigger read, `window` = 3 τ_KH. The frames must run to the window's end.
fn read_kick(frames: &[Frame], k: usize, window: f64) -> Result<Reading, String> {
    let (pre, after) = (frames.get(k).ok_or("no frame at the kick")?, frames.get(k + 1).ok_or("no frame after the kick")?);
    if !(pre.t_c.is_finite() && pre.t_c > 0.0 && window.is_finite() && window > 0.0) {
        return Err(format!("prior T_c {}, window {window}: must be finite and positive", pre.t_c));
    }
    if frames.last().map_or(true, |l| l.t < pre.t + window) {
        return Err(format!("the run ends at t {:?} before the window's end t {}", frames.last().map(|l| l.t), pre.t + window));
    }
    let mut r = Reading { kicked: after.t_c / pre.t_c - 1.0, peak: f64::NEG_INFINITY, returned_after: None, first_touch: None, end: f64::NAN, window };
    for f in frames[k + 1..].iter().take_while(|f| f.t <= pre.t + window) {
        let ratio = f.t_c / pre.t_c;
        if !ratio.is_finite() {
            return Err(format!("a non-finite T_c {} at step {}", f.t_c, f.step));
        }
        r.peak = r.peak.max(ratio);
        r.end = ratio - 1.0;
        if (ratio - 1.0).abs() <= TOL {
            if f.step > after.step {
                r.first_touch.get_or_insert(f.t - pre.t);
                r.returned_after.get_or_insert(f.t - pre.t);
            }
        } else {
            r.returned_after = None;
        }
    }
    Ok(r)
}

/// The control's T_c at sim time `t`, linear between its two frames about it; `None` outside the control's span.
fn control_t_c(control: &[Frame], t: f64) -> Option<f64> {
    let i = control.partition_point(|f| f.t < t);
    let hi = control.get(i)?;
    if hi.t == t {
        return Some(hi.t_c);
    }
    let lo = control.get(i.checked_sub(1)?)?;
    Some(lo.t_c + (hi.t_c - lo.t_c) * (t - lo.t) / (hi.t - lo.t))
}

/// The kicked life's frames from `k` on, each with T_c replaced by T_c(kicked) / T_c(control) at the frame's sim time (reading 6),
/// up to where the control ends. The frame at `k` is the prior: the two lives must agree there within [`PRE_AGREE`].
fn relative(kicked: &[Frame], k: usize, control: &[Frame]) -> Result<Vec<Frame>, String> {
    let mut out = Vec::new();
    for f in kicked.get(k..).ok_or("no frame at the kick")? {
        let Some(c) = control_t_c(control, f.t) else { break };
        if !(c.is_finite() && c > 0.0) {
            return Err(format!("the control's T_c {c} at t {:.3}: must be finite and positive", f.t));
        }
        out.push(Frame { t_c: f.t_c / c, ..*f });
    }
    let pre = out.first().ok_or("the control has no frame at the kick")?;
    if !((pre.t_c - 1.0).abs() <= PRE_AGREE) {
        return Err(format!("the kicked life's T_c is {:.6} × the control's at step {}, not 1 ± {PRE_AGREE}: the two are not one life before the kick", pre.t_c, pre.step));
    }
    Ok(out)
}

/// The verdict: the kick landed, T_c stayed under [`PEAK_MAX`] × and came back inside the window. A NaN is none of these.
fn judge(r: &Reading) -> Result<(), String> {
    if !(r.kicked >= KICK_MIN) {
        return Err(format!("the kick did not read back: T_c one step after it is {:+.4} over the prior, under {KICK_MIN}", r.kicked));
    }
    if !(r.peak <= PEAK_MAX) {
        return Err(format!("T_c peaked at {:.4} × its prior value, over {PEAK_MAX}", r.peak));
    }
    match r.returned_after {
        Some(t) if t <= r.window => Ok(()),
        _ => Err(format!("T_c did not return within {TOL} of its prior value inside {N_TAU} τ_KH = {:.2} (at the window's end {:+.4})", r.window, r.end)),
    }
}

/// W = ½ Σ Σφ of a dump's grid (§1.4.2's kernel solved by the CPU reference over the cells with Σ ≥ σ_vac; G = 1), refused with a sink.
fn potential_energy(planes: &[f32], w: usize, h: usize, sinks: usize, sigma_vac: f64) -> Result<f64, String> {
    if sinks != 0 {
        return Err(format!("{sinks} sink(s) in the state: the thermostat reads the Sun-like without one"));
    }
    let cells = w * h;
    if planes.len() < cells {
        return Err(format!("{} values for the {w} × {h} world's Σ plane", planes.len()));
    }
    let sigma: Vec<f64> = planes[..cells].iter().map(|&s| f64::from(s)).collect();
    if sigma.iter().any(|s| !s.is_finite()) {
        return Err("a non-finite Σ".into());
    }
    let source: Vec<f64> = sigma.iter().map(|&s| if s >= sigma_vac { s } else { 0.0 }).collect();
    let phi = Gravity::new(G).potential(&source, w, h).map_err(|e| format!("the potential: {e:?}"))?;
    Ok(0.5 * (0..cells).filter(|&i| sigma[i] > 0.0).map(|i| sigma[i] * phi[i]).sum::<f64>())
}

// ---- the graders on hand-made values ----

/// A series of `(sim_time, T_c / prior)` from a prior at t = 0, one sample every 0.01 up to `end`, as frames (the prior's step 0, step n at
/// t = 0.01 n) with T_c = ratio; `ratio(t)` for t > 0.
fn series(end: f64, ratio: impl Fn(f64) -> f64) -> Vec<Frame> {
    let n = (end / 0.01).round() as u64;
    (0..=n)
        .map(|i| {
            let t = i as f64 * 0.01;
            Frame { step: i, t, t_c: 100.0 * if i == 0 { 1.0 } else { ratio(t) }, x_h_c: 0.5, lum: 1.0 }
        })
        .collect()
}

fn verdict(frames: &[Frame], window: f64) -> Result<(), String> {
    let k = kick_index(frames, 0)?;
    judge(&read_kick(frames, k, window)?)
}

fn graders_are_graded() {
    // The kick's frame: the frame at the step, the next one the kicked state's, X_H,c within 0.005 of 0.5 at the step (the edge either side).
    let f = |step: u64, x: f64| Frame { step, t: step as f64, t_c: 1.0, x_h_c: x, lum: 1.0 };
    assert_eq!(kick_index(&[f(10, 0.6), f(15, 0.5), f(16, 0.5), f(17, 0.4)], 15), Ok(1));
    assert_eq!(kick_index(&[f(15, 0.5049), f(16, 0.5)], 15), Ok(0));
    assert_eq!(kick_index(&[f(15, 0.4951), f(16, 0.5)], 15), Ok(0));
    assert!(kick_index(&[f(15, 0.5051), f(16, 0.5)], 15).is_err() && kick_index(&[f(15, 0.4949), f(16, 0.5)], 15).is_err(), "an X_H,c off 0.5 by over 0.005 passed");
    assert!(kick_index(&[f(15, 0.5), f(31, 0.5)], 15).is_err(), "a kicked state 16 steps on passed for one step on");
    assert!(kick_index(&[f(10, 0.5), f(16, 0.5)], 15).is_err() && kick_index(&[f(15, 0.5)], 15).is_err(), "a missing frame passed");
    assert!(kick_index(&[f(15, f64::NAN), f(16, 0.5)], 15).is_err(), "a NaN X_H,c passed");
    // τ_KH = |W| / 2L, and its refusals.
    assert_eq!(tau_kh(-1000.0, 5.0), Ok(100.0));
    for (w, l) in [(1000.0, 5.0), (0.0, 5.0), (-1000.0, 0.0), (-1000.0, -5.0), (f64::NAN, 5.0), (-1000.0, f64::NAN), (f64::NEG_INFINITY, 5.0)] {
        assert!(tau_kh(w, l).is_err(), "τ_KH of W {w}, L {l} read");
    }
    // A relaxation 1 + 0.08 e^(−t/τ) with τ_KH = 1 (the window 3): 2 % at τ ln 4 = 1.386 inside it — good; the kick is +8 % at the first step.
    let relax = |tau: f64| move |t: f64| 1.0 + 0.08 * (-t / tau).exp();
    assert_eq!(verdict(&series(3.5, relax(1.0)), 3.0), Ok(()), "a relaxation inside the window was refused");
    // The same relaxation too slow: τ = 3 puts the 2 % mark at 4.16, past the window.
    assert!(verdict(&series(5.0, relax(3.0)), 3.0).is_err(), "a relaxation past the window passed");
    // Edges of the return: a floor at 1.0199 returns, at 1.0201 never does.
    let floor = |level: f64| move |t: f64| level + (1.08 - level) * (-t / 0.2f64).exp();
    assert_eq!(verdict(&series(3.5, floor(1.0199)), 3.0), Ok(()), "a floor at 1.0199 was refused");
    assert!(verdict(&series(3.5, floor(1.0201)), 3.0).is_err(), "a floor at 1.0201 passed");
    // A return that comes after the window's end is not one: 2 % reached at 3.2 with the window 3.
    assert!(verdict(&series(4.0, |t| if t < 3.2 { 1.05 } else { 1.0 }), 3.0).is_err(), "a return after the window passed");
    // Undershoot: down to 0.95 and staying never comes back within the band.
    assert!(verdict(&series(3.5, |t| 1.08 - 0.13 * (1.0 - (-t / 0.3f64).exp())), 3.0).is_err(), "a T_c that fell to 0.95 passed");
    // A return that does not stay: in the band by 1.5, out again from 2.9 to the window's end (and past it) — refused; out from 1.9 to 2.1
    // and back by 2.1 — accepted (the last stretch begins at 2.1 and runs to the window's end).
    let ring = |a: f64, b: f64| move |t: f64| if (a..b).contains(&t) { 1.05 } else { 1.0 + 0.08 * (-t / 0.2f64).exp() };
    assert!(verdict(&series(3.5, ring(2.9, 3.2)), 3.0).is_err(), "a return that left the band at the window's end passed");
    assert_eq!(verdict(&series(3.5, ring(1.9, 2.1)), 3.0), Ok(()), "a return that left the band and came back was refused");
    // The kick erased: T_c back at the prior one step on — the readback refuses it though every later step is «returned».
    assert!(verdict(&series(3.5, |_| 1.0), 3.0).is_err(), "a kick erased by the next step passed");
    assert!(verdict(&series(3.5, |t| if t < 0.015 { 1.01 } else { 1.0 }), 3.0).is_err(), "a kick of +1 % passed");
    // The peak: 1.6 over the prior one step on is over the bound though it relaxes; 1.5 exactly is not over.
    assert!(verdict(&series(3.5, |t| 1.0 + 0.6 * (-t / 0.2f64).exp()), 3.0).is_err(), "a peak of 1.6 passed");
    assert_eq!(verdict(&series(3.5, |t| 1.0 + 0.5 * (-t / 0.2f64).exp()), 3.0), Ok(()), "a peak of 1.5 refused");
    // A peak late in the window counts too (a ring), and one after the window does not.
    assert!(verdict(&series(3.5, |t| if (1.5..1.6).contains(&t) { 1.7 } else { 1.0 + 0.08 * (-t / 0.2f64).exp() }), 3.0).is_err(), "a late peak passed");
    assert_eq!(verdict(&series(3.5, |t| if t > 3.1 { 1.7 } else { 1.0 + 0.08 * (-t / 0.2f64).exp() }), 3.0), Ok(()), "a peak after the window counted");
    // A NaN anywhere in the window is none of the three; a run short of the window is refused, not passed.
    assert!(verdict(&series(3.5, |t| if t > 1.0 { f64::NAN } else { 1.05 }), 3.0).is_err(), "a NaN T_c passed");
    assert!(verdict(&series(2.0, relax(1.0)), 3.0).is_err(), "a run short of the window passed");
    assert!(verdict(&series(3.5, relax(1.0)), 0.0).is_err() && verdict(&series(3.5, relax(1.0)), f64::NAN).is_err(), "a window of 0 or NaN read");
    // Against the control (reading 6): a control drifting +3 % a t.u. and a kick of +8 % relaxing on it with τ = 1. Read against the prior
    // of its own start the star's drift puts it out of the band at the window's end; against the control it returned.
    let control = series(4.0, |t| 1.0 + 0.03 * t);
    let kicked = series(4.0, |t| (1.0 + 0.03 * t) * (1.0 + 0.08 * (-t).exp()));
    assert!(verdict(&kicked, 3.0).is_err(), "the drift of the star was not read against the prior");
    assert_eq!(verdict(&relative(&kicked, 0, &control).unwrap(), 3.0), Ok(()), "a kick that relaxed onto a drifting control was refused");
    // A kick that never relaxes, riding a drifting control, never returns; one that overshoots the control to 0.95 does not either.
    let stuck = series(4.0, |t| (1.0 + 0.03 * t) * 1.08);
    assert!(verdict(&relative(&stuck, 0, &control).unwrap(), 3.0).is_err(), "a kick that stayed at +8 % of the control passed");
    let under = series(4.0, |t| (1.0 + 0.03 * t) * (1.08 - 0.13 * (1.0 - (-t / 0.3f64).exp())));
    assert!(verdict(&relative(&under, 0, &control).unwrap(), 3.0).is_err(), "a kick that left T_c at 0.95 of the control passed");
    // A control erased with the kick (the same series) reads a kick of 0: refused by the readback.
    assert!(verdict(&relative(&control, 0, &control).unwrap(), 3.0).is_err(), "a kick that is the control itself passed");
    // A control that ends before the window leaves the run short of it; a control 1 % off at the kick's step is not the same life; a NaN too.
    assert!(verdict(&relative(&kicked, 0, &series(2.0, |t| 1.0 + 0.03 * t)).unwrap(), 3.0).is_err(), "a control short of the window passed");
    let mut off = control.clone();
    off[0].t_c *= 1.01;
    assert!(relative(&kicked, 0, &off).is_err(), "a control 1 % off at the kick passed");
    let mut nan = control.clone();
    nan[200].t_c = f64::NAN;
    assert!(relative(&kicked, 0, &nan).is_err(), "a NaN control T_c read");
    // The control interpolated: sampled every other frame, a linear control gives the kicked life's own ratio at the frames between.
    let sparse: Vec<Frame> = control.iter().copied().step_by(2).collect();
    let same = relative(&control, 0, &sparse).unwrap();
    assert!(same.len() >= control.len() - 1 && same.iter().all(|f| (f.t_c - 1.0).abs() < 1e-12), "a sparse control was not interpolated");
    assert_eq!(control_t_c(&sparse, 1.234).map(|v| (v / 100.0 - (1.0 + 0.03 * 1.234)).abs() < 1e-12), Some(true));
    assert_eq!(control_t_c(&sparse, -0.1), None);
    assert_eq!(control_t_c(&sparse, 4.5), None);
    // W on closed forms: two unit cells 10 apart, ½ΣΣφ = −G (SELF_CELL + 1/10); a sink refused; a short plane refused.
    let (w, h) = (64usize, 64usize);
    let mut planes = vec![0.0f32; 14 * w * h];
    planes[32 * w + 20] = 1.0;
    planes[32 * w + 30] = 1.0;
    let want = -G * (SELF_CELL + 0.1);
    let got = potential_energy(&planes, w, h, 0, 1e-9).unwrap();
    assert!((got / want - 1.0).abs() < 1e-5, "W of two unit cells 10 apart: read {got}, closed form {want}");
    // Σ under σ_vac is not a source: the second cell dropped to 1e-12 leaves the first alone: ½ · 1 · (−G SELF_CELL).
    planes[32 * w + 30] = 1e-12;
    let alone = potential_energy(&planes, w, h, 0, 1e-9).unwrap();
    assert!((alone / (-0.5 * G * SELF_CELL) - 1.0).abs() < 1e-5, "a cell under σ_vac sourced: read {alone}");
    assert!(potential_energy(&planes, w, h, 1, 1e-9).is_err() && potential_energy(&planes[..100], w, h, 0, 1e-9).is_err());
    planes[0] = f32::NAN;
    assert!(potential_energy(&planes, w, h, 0, 1e-9).is_err(), "a NaN Σ read");
}

// ---- the life ----

struct Life {
    frames: Vec<Frame>,
    /// `(step, W)` of each checkpoint.
    w: Vec<(u64, f64)>,
    summary: Value,
    adapter: String,
}

fn life(out: &Path, kick: bool, until_t: f64) -> Life {
    let edits_text = edits(kick);
    let physics = Physics::shipped().expect("the shipped constants");
    let sigma_vac = physics.get("sigma_vac").expect("sigma_vac is a physics.json key");
    let cal = calibration::resolve(calibration::EMBEDDED, true).unwrap().expect("a calibration");
    let scene = Scene::preset_mass("sun", cal.preset_mass_sb.sun, Default::default()).unwrap();
    let edits = out.join("kick.edits.json");
    std::fs::create_dir_all(out).unwrap();
    std::fs::write(&edits, edits_text).unwrap();
    let mut args: Vec<String> = [
        "--scene",
        "thermostat:sun",
        "--until",
        &format!("sim_time:{until_t}"),
        "--max-steps",
        &MAX_STEPS.to_string(),
        "--out",
        &out.display().to_string(),
    ]
    .map(String::from)
    .to_vec();
    args.extend(["--edits".to_string(), edits.display().to_string()]);
    if let Ok(a) = std::env::var("SR_TEST_ADAPTER") {
        args.extend(["--adapter".to_string(), a]);
    }
    let frames: RefCell<Vec<Frame>> = RefCell::new(Vec::new());
    let ws: RefCell<Vec<(u64, f64)>> = RefCell::new(Vec::new());
    let mut tick = |t: &Tick| {
        if let Some(s) = &t.star {
            frames.borrow_mut().push(Frame { step: t.step, t: t.sim_time, t_c: s.t_c, x_h_c: s.x_h_c, lum: s.luminosity });
        }
    };
    let mut saved = |step: u64, _: f64, _: &str| {
        // Only the checkpoints before the kick, within two checkpoint intervals of it, are read (the last of them is the one used).
        if !kick || (step <= KICK_STEP && step + 2 * CHECKPOINT_EVERY > KICK_STEP) {
            let path = out.join(sr_engine::headless::CHECKPOINT_DIR).join(format!("s_{step}.bin"));
            let d = Dump::read(&path).unwrap_or_else(|e| panic!("{}: {e}", path.display()));
            let w = potential_energy(&d.planes, d.world.width as usize, d.world.height as usize, d.sinks.len(), sigma_vac).unwrap_or_else(|e| panic!("checkpoint {step}: {e}"));
            ws.borrow_mut().push((step, w));
        }
    };
    let progress = Progress { every: 1, tick: &mut tick, checkpoint_every: kick.then_some(CHECKPOINT_EVERY), saved: &mut saved };
    let (code, lines) = run_scene_captured(parse_args(&args).unwrap(), scene, Some(progress));
    assert_eq!(code, 0, "the Sun-like run to t {T_END} met no end within {MAX_STEPS} steps (exit {code}): {:?}", lines.last());
    let summary = serde_json::from_slice(&std::fs::read(out.join("summary.json")).expect("summary.json")).expect("summary.json parses");
    let adapter = lines.iter().find(|l| l.starts_with("SR-ADAPTER")).cloned().unwrap_or_else(|| "SR-ADAPTER (not printed)".to_string());
    Life { frames: frames.into_inner(), w: ws.into_inner(), summary, adapter }
}

#[test]
fn the_graders_are_graded_on_hand_made_series() {
    graders_are_graded();
}

#[test]
fn the_sun_like_at_half_its_hydrogen_takes_a_kick_and_comes_back() {
    let dir: PathBuf = std::env::temp_dir().join(format!("sr-thermostat-{}", std::process::id()));
    let _ = std::fs::remove_dir_all(&dir);
    let l = life(&dir, true, T_END);
    println!("{}", l.adapter);
    let k = kick_index(&l.frames, KICK_STEP).unwrap_or_else(|e| panic!("{e} ({} frames to t {T_END})", l.frames.len()));
    let pre = l.frames[k];
    let (w_step, w) = l.w.iter().rev().find(|(s, _)| *s <= pre.step).copied().unwrap_or_else(|| panic!("no checkpoint before the kick at step {}", pre.step));
    let tau = tau_kh(w, pre.lum).unwrap_or_else(|e| panic!("τ_KH at the kick: {e}"));
    let window = N_TAU * tau;
    println!("SR-THERMOSTAT kick after step {} (t {:.3}, X_H,c {:.4}): T_c {:.4}, L {:.2}, W {:.1} (checkpoint step {w_step}), τ_KH {:.2}, window {:.2}", pre.step, pre.t, pre.x_h_c, pre.t_c, pre.lum, w, tau, window);
    // The control: the same life, the same chunk cuts, no kick, to the kicked window's end.
    let cdir: PathBuf = std::env::temp_dir().join(format!("sr-thermostat-control-{}", std::process::id()));
    let _ = std::fs::remove_dir_all(&cdir);
    let c = life(&cdir, false, pre.t + window + CONTROL_MARGIN);
    println!("SR-THERMOSTAT control: {} frames to step {:?}, t {:?}", c.frames.len(), c.frames.last().map(|f| f.step), c.frames.last().map(|f| f.t));
    let rel = relative(&l.frames, k, &c.frames).unwrap_or_else(|e| panic!("{e}"));
    // The series, thinned: the first frames after the kick, then every fourth, up to the window's end — T_c of the kicked life, of the
    // control at the same sim time, and their ratio (the prior's the ratio at the kick, near 1).
    for f in rel.iter().enumerate().filter(|(i, _)| *i < 6 || i % 4 == 0).map(|(_, f)| f).take_while(|f| f.t <= pre.t + window) {
        let ctrl = control_t_c(&c.frames, f.t).unwrap_or(f64::NAN);
        println!("SR-THERMOSTAT-SERIES step {} t {:.3} T_c {:.4} control {:.4} ratio {:.5}", f.step, f.t - pre.t, f.t_c * ctrl, ctrl, f.t_c / rel[0].t_c);
    }
    let reading = read_kick(&rel, 0, window).unwrap_or_else(|e| panic!("{e} (T_END {T_END}: raise it if the window is not reached)"));
    let tools = l.summary["ledger"]["end"]["energy"]["tools"].as_f64().unwrap_or_else(|| panic!("no ledger.end.energy.tools in summary.json"));
    println!(
        "SR-THERMOSTAT kicked {:+.5} one step on, peak {:.5} ×, settled from {:?} (first in the band {:?}) of {:.2}, at the window's end {:+.5}; ledger tools energy {tools:.4} (bounds: return {TOL}, peak {PEAK_MAX}, kick ≥ {KICK_MIN})",
        reading.kicked, reading.peak, reading.returned_after, reading.first_touch, reading.window, reading.end
    );
    assert!(tools > 0.0, "the ledger booked {tools} for the kick's heat: the edit did not land");
    if let Err(e) = judge(&reading) {
        panic!("G-THERMO is UNVERIFIED: {e} (step {}, t {:.3}, X_H,c {:.4}; τ_KH {tau:.2})", pre.step, pre.t, pre.x_h_c);
    }
    let _ = std::fs::remove_dir_all(&dir);
    let _ = std::fs::remove_dir_all(&cdir);
}
