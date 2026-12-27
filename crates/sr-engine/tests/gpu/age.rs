//! M0-T107 — the age clock over a touched life (contract §5.4's G-AGE; §1.10.4, §2.12.5, §0.5 [M0-D103]): the readout's age
//! (`age_years`, the Watch's `AgeClock` on every frame's displayed stages) never decreases and never jumps when the player
//! changes the star, and a Sun-like star's whole life reads about the 1.21 × 10¹⁰ years §1.10.4's table sums to. Two lives:
//! - `age_touch`: the Massive preset under scenes/age_touch.json — hydrogen painted onto the core when X_H,c first falls under
//!   0.5 (the fuel painted back in: the clock's Δφ goes negative and is clamped, never subtracted), and later, when X_H,c first
//!   falls under 0.3 on the burn that follows, 30 % of the mass erased from outside in (the mass changes the rate going forward,
//!   never the age banked) — to its ending;
//! - `sun`: the Sun-like preset, untouched, to its white dwarf;
//! - `iron` (M0-D256, the lead's case of 2026-12-11: «G-AGE gains an iron-into-the-core case»): the Sun-like preset under
//!   scenes/age_iron.json — twenty radius-6 iron paints of 8 frames at the core when X_H,c first falls under 0.72, early on its
//!   main sequence — run [`IRON_STEPS`] steps, graded for jumps from its first main-sequence tick: the iron dilutes the centre's hydrogen with nothing burned, and a clock that read
//!   the abundance (§1.10.4 before §0.5 [M0-D256]) banked that fall as main-sequence age (M0-TW's walk, TW-W13: 467 million →
//!   6.38 billion years). The fall must be [`DILUTE`] at least, else the case grades nothing about it.
//!
//! What a case reads, and from where (R12's one adapter): every progress tick's heaviest object — its tracker id, shown stage,
//! sim time, mass, X_H,c and `age_years` (`Tick::star`) — and, for the Sun-like life, summary.json's `objects[until.object]`
//! (`age_years`, `ending`). Readings declared (M0-T107; cheap to reverse):
//! - **Never decreases**: between two consecutive ticks of one object id (a different heaviest object is another clock, §1.10.4)
//!   the age never falls.
//! - **No jump** (the lead's reading, 2026-11-19, at M0-T107: «Per-visit, to core collapse»): an increment is the age gained
//!   between two consecutive ticks of one object, per t.u. of sim time between them (ticks fall every 16 steps in the one-step
//!   chunks an unspent edit trigger forces and every frame otherwise, so a raw per-tick increment would differ 16-fold within one
//!   stage on the chunking alone). It is banked to the stage in effect over the interval, the earlier tick's, as the clock banks it
//!   (the tick that shows a new stage carries the old one's last share). The stage a tick carries is the *clock's* (§0.5
//!   [M0-D228]: `Star::burning`, the Watch's own — the shown stage, save the burning stage the ladder holds the display above),
//!   never the shown label and never recomputed here: a tick without one is an error. «Its stage's median increment» is the
//!   median of the increments of one *visit* — the run of ticks of one object whose clock's stage is one without a break, a pause
//!   of the clock being no break ([M1-D11], m1_contrat.md § 5 G-AGE; the lead, 2026-12-23: «A pause keeps the visit»): it banks
//!   other stages, the age does not grow at all, and it comes back to that stage on the same object. An interval that adds any age
//!   ends the visit; the pause's own intervals are their stage's, out of this visit's median. So the 1.4 t.u. helium flash of a
//!   touched star, which gains age, and the hydrogen it burns under the held he_core label are two visits — and the ticks
//!   graded are those before the first that shows `core_collapse` (the shown label: the star's life, not the collapse transient). Measured on the RTX 5090
//!   (M0-T107): the displayed stage of a touched star flaps (main_sequence ↔ he_core ↔ o_burn after the paint, and
//!   main_sequence shown again for the collapsing remnant at X_H,c ≈ 0.1, earning ~100 × the main sequence's rate), so one median
//!   over a whole stage reads 5,572 × there; it is printed beside the graded reading, never graded. A visit with fewer than
//!   [`MIN_TICKS`] increments is not graded; a visit's median is of its positive increments when that is 0; no increment of it is
//!   over [`JUMP`] × that median — save one whose interval starts at a tick with the centre on the burn clock (§0.5 [M0-D231]:
//!   `Star::burn_clock` > 1, §2.5.2 [M0-D165]'s k = q̇/q_max at c; the earlier tick, the one the interval is banked to), which is
//!   not tested for a jump: the hot centre left by a helium flash burns hydrogen at the burn clock's pace and then slows ~200-fold
//!   (measured, tasks/M0-D231.md). That increment still counts toward its visit's median and its stage's share; the case prints
//!   how many it skipped and over which steps. The Watch's `burn_clock` is read, never recomputed here.
//!   Nor is an increment over [`JUMP`] × a jump while its interval adds no more than [`VISIBLE`] of the age ([M1-D32],
//!   m1_contrat.md § 5 G-AGE; the lead, 2026-12-26: «A jump must be visible»): a leaked hydrogen trace that burns out leaves a long
//!   trickle, whose median the burn's last strong reading stood 10.05 × over while adding 0.063 % of the age (tasks/M1-D32.md).
//!   Each such increment is printed with its ratio and its share.
//! - **The Sun-like age** is read at the ending, after the remnant held `ending_hold` (§0.5 [M0-D95]): the remnant's 10⁸ years
//!   per t.u. are in it (about 10⁹ years), well inside the factor 1.5.
//! - Each case prints each stage's share of the age, so a clock that ignores the measured stage durations and still lands on
//!   1.21 × 10¹⁰ shows it (the adversarial reading).
//!
//! Each case first grades its grader on hand-made values. The lives are long (the Sun-like's about 179,000 steps; the touched
//! Massive's about 100,000): R12's ⏱ scope, the lead's run.

use std::collections::BTreeMap;
use std::sync::OnceLock;

use serde_json::Value;
use sr_engine::headless::{parse_args, run_scene_captured, Progress, Tick};
use sr_engine::scene::Scene;
use sr_physics::calibration::{self, Calibration};

/// §5.4's «no summary adds more than 10 × its stage's median increment».
const JUMP: f64 = 10.0;
/// [M1-D32] An increment over [`JUMP`] × is a jump only when its interval adds more than this share of the age it ends at: at three
/// significant digits the panel's age cannot move by more than one step of its last digit under it.
const VISIBLE: f64 = 1e-3;
/// A visit with fewer increments than this has no median worth a bound: printed, not graded.
const MIN_TICKS: usize = 8;
/// §5.4: the Sun-like preset reaches its white dwarf reading within this factor of [`SUN_YEARS`].
const FACTOR: f64 = 1.5;
/// §1.10.4's τ_s summed over a Sun-like star's life (SP's ~11 Gyr arithmetic), in years.
const SUN_YEARS: f64 = 1.21e10;
/// The painted core's central hydrogen must come back up by at least this much after the paint (else the clock's Δφ < 0 was
/// never exercised and the case grades nothing about it).
const PAINT_RISE: f64 = 0.02;
/// The erase must take at least this share of the star's mass (the file asks for 30 %: the band reads under it).
const ERASE_SHARE: f64 = 0.2;
/// A mass moving this much (relative) between two ticks is an edit landing.
const MOVED: f64 = 0.01;
/// The iron must lower the centre's hydrogen by at least this within [`IRON_WINDOW`] ticks of landing (else the dilution the clock
/// must not count never reached c).
const DILUTE: f64 = 0.05;
const IRON_WINDOW: usize = 64;
/// The iron life's length: the paint lands near step 4,800 (X_H,c 0.725 at step 3,201 and 0.715 at 6,401 in M0-V16-r2's Sun-like
/// life), then the diluted centre runs on some 2,000 steps — 8 minutes at 9,000 steps on the RTX 5090 (M0-D256), not the whole life.
const IRON_STEPS: u64 = 7_000;

/// One progress tick of the heaviest object.
#[derive(Clone, Debug)]
struct Sample {
    step: u64,
    sim_time: f64,
    id: u32,
    /// The shown stage (the display's label): where the collapse is cut, and printed beside `banked` where the two differ.
    stage: String,
    /// The stage the age clock banks (`Star::burning`, §0.5 [M0-D228]): what a visit and a stage's share are read off.
    banked: String,
    age: f64,
    mass: f64,
    x_h_c: f64,
    /// `Star::burn_clock` (§0.5 [M0-D231]): k ≥ 1 at c, > 1 while the centre is on the burn clock.
    burn_clock: f64,
}

/// Where a life's progress file sits (M0-D230): `build/progress/age-<id>.txt`, `<steps> <seconds>` of its last finished run — what
/// verify.py reads for the `of=` of `PB-PROGRESS` and the life's ETA. Display only; no grader reads it.
fn progress_file(id: &str) -> std::path::PathBuf {
    std::path::Path::new(env!("CARGO_MANIFEST_DIR")).join("../../build/progress").join(format!("age-{id}.txt"))
}

fn scenes_dir() -> std::path::PathBuf {
    std::path::Path::new(env!("CARGO_MANIFEST_DIR")).join("../../scenes")
}

/// What one life gave: the exit code, summary.json and every tick the heaviest object had an age on.
struct Life {
    code: i32,
    summary: Value,
    samples: Vec<Sample>,
    steps: u64,
    /// The first step whose tick had an age and no `burning` (the clock's stage): `grade_banked` refuses it.
    unbanked: Option<u64>,
}

/// The preset at `mass` run to its ending or `max_steps` (with `edits` when given, in the world `edge`) on the physics adapter,
/// summary.json kept.
fn life(id: &str, preset: &str, mass: f64, edits: Option<&str>, edge: &str, max_steps: u64) -> Life {
    let scene = Scene::preset_mass(preset, mass, Default::default()).unwrap();
    let out = std::env::temp_dir().join(format!("sr-age-{}-{id}", std::process::id()));
    let _ = std::fs::remove_dir_all(&out);
    let out_dir = out.display().to_string();
    let label = format!("age:{id}");
    let cap = max_steps.to_string();
    let mut args: Vec<String> = ["--scene", &label, "--until", "ending", "--max-steps", &cap, "--out", &out_dir, "--edge", edge]
        .map(String::from)
        .to_vec();
    if let Some(e) = edits {
        args.extend(["--edits".to_string(), scenes_dir().join(e).display().to_string()]);
    }
    if let Ok(a) = std::env::var("SR_TEST_ADAPTER") {
        args.extend(["--adapter".to_string(), a]);
    }
    // The last finished run's step count, measured and never typed: `of=?` when there is none.
    let of = std::fs::read_to_string(progress_file(id))
        .ok()
        .and_then(|s| s.split_whitespace().next().and_then(|n| n.parse::<u64>().ok()))
        .filter(|n| *n > 0)
        .map_or("?".to_string(), |n| n.to_string());
    let began = std::time::Instant::now();
    let mut samples: Vec<Sample> = Vec::new();
    let mut last_step = 0u64;
    let mut ticks = 0u64;
    let mut unbanked: Option<u64> = None;
    let mut tick = |t: &Tick| {
        last_step = t.step;
        ticks += 1;
        let Some(star) = &t.star else { return };
        let Some(age) = star.age_years else { return };
        let Some(banked) = star.burning else {
            unbanked.get_or_insert(t.step);
            return;
        };
        samples.push(Sample {
            step: t.step,
            sim_time: t.sim_time,
            id: star.id,
            stage: t.stage.to_string(),
            banked: banked.to_string(),
            age,
            mass: star.mass,
            x_h_c: star.x_h_c,
            burn_clock: star.burn_clock,
        });
        if ticks.is_multiple_of(200) {
            println!("PB-PROGRESS age-{id} step={} of={of}", t.step);
            println!(
                "{id} step={} t={:.2} stage={} banked={banked} id={} M={:.1} X_H,c={:.3} Σ_c={:.3} R={:.1} age={:.4e} yr",
                t.step, t.sim_time, t.stage, star.id, star.mass, star.x_h_c, star.sigma_c, star.radius, age
            );
        }
    };
    let mut saved = |_: u64, _: f64, _: &str| {};
    let progress = Progress { every: 16, tick: &mut tick, checkpoint_every: None, saved: &mut saved };
    let (code, lines) = run_scene_captured(parse_args(&args).unwrap(), scene, Some(progress));
    assert!(code == 0 || code == 2, "{id}: the run ended with exit {code}: {lines:?}");
    let secs = began.elapsed().as_secs_f64();
    let text = std::fs::read_to_string(out.join("summary.json")).unwrap_or_else(|e| panic!("{id}: no summary.json: {e}"));
    let _ = std::fs::remove_dir_all(&out);
    let summary: Value = serde_json::from_str(&text).expect("summary.json parses");
    // SR_AGE_DUMP=<folder>: every tick of the life as `<folder>/<case>.csv`, for reading a red run by hand.
    if let Some(dir) = std::env::var_os("SR_AGE_DUMP") {
        let rows: String = samples
            .iter()
            .map(|s| format!("{},{:.9},{},{},{},{:.9e},{:.6},{:.6},{:.6e}\n", s.step, s.sim_time, s.id, s.stage, s.banked, s.age, s.mass, s.x_h_c, s.burn_clock))
            .collect();
        let path = std::path::Path::new(&dir).join(format!("{id}.csv"));
        let _ = std::fs::write(&path, format!("step,sim_time,id,stage,banked,age_years,mass_sb,x_h_c,burn_clock\n{rows}"));
    }
    // The life ended: its step count and seconds, for the next run's `of=` and ETA (a failed write costs the display only).
    let file = progress_file(id);
    if let Some(dir) = file.parent() {
        let _ = std::fs::create_dir_all(dir);
    }
    let _ = std::fs::write(&file, format!("{last_step} {secs:.1}\n"));
    Life { code, summary, samples, steps: last_step, unbanked }
}

/// The life's ticks all carried the clock's stage: `Err` names the first step that had an age and none — never a fall back to the
/// shown label.
fn grade_banked(l: &Life) -> Result<(), String> {
    match l.unbanked {
        Some(step) => Err(format!("step {step}: the tick has an age and no `burning` (the clock's stage, §0.5 [M0-D228]); a visit is read off it, never off the shown label")),
        None => Ok(()),
    }
}

/// A stage's name for a message: the clock's stage, the shown label beside it where the two differ.
fn named(s: &Sample) -> String {
    if s.banked == s.stage { s.banked.clone() } else { format!("{} (shown {})", s.banked, s.stage) }
}

fn median(v: &[f64]) -> f64 {
    let mut s = v.to_vec();
    s.sort_by(f64::total_cmp);
    match s.len() {
        0 => f64::NAN,
        n if n % 2 == 1 => s[n / 2],
        n => 0.5 * (s[n / 2 - 1] + s[n / 2]),
    }
}

/// What a stage's ticks measured, over every visit of it.
#[derive(Debug, Default, PartialEq)]
struct StageAge {
    /// The years its ticks gained, in total.
    gained: f64,
    /// Its increments (years per t.u.) between consecutive ticks of one object, over the whole life.
    rates: Vec<f64>,
    /// The largest increment of a graded visit over that visit's median (the graded reading; 0 while no visit of the stage is
    /// graded), and the largest increment over the median of all the stage's increments (printed, never graded).
    worst_visit: f64,
    worst_stage: f64,
    /// The increments of a graded visit the jump test skipped (§0.5 [M0-D231]: the interval starts on the burn clock), as the
    /// (earlier tick's step, later tick's step) of each, and how many of them were over [`JUMP`] × their visit's median.
    skipped: Vec<(u64, u64)>,
    skipped_over: usize,
    /// The increments of a graded visit over [`JUMP`] × its median that added [`VISIBLE`] of the age at most ([M1-D32]): the later
    /// tick's step, the ratio and the share. Printed, no jump.
    unseen: Vec<(u64, f64, f64)>,
}

/// One visit: the increments the clock banked to one stage on one object, unbroken save by pauses (other stages that add no age).
struct Visit {
    /// The clock's (banked) stage.
    stage: String,
    /// The shown labels the visit's ticks carried where they differ from `stage`, in order of first appearance.
    shown: Vec<String>,
    rates: Vec<f64>,
    steps: Vec<u64>,
    /// The step of the earlier tick of each increment (the later one is in `steps`).
    starts: Vec<u64>,
    /// Per increment: its interval starts at a tick with the centre on the burn clock (`burn_clock` > 1): not tested for a jump.
    clocked: Vec<bool>,
    /// Per increment: the years its interval added over the age at its end.
    added: Vec<f64>,
}

/// The median an increment is bound by: the median of the increments, of the positive ones when that is 0, `None` when none is.
fn bound_median(rates: &[f64]) -> Option<f64> {
    let m = median(rates);
    if m > 0.0 {
        return Some(m);
    }
    let positive: Vec<f64> = rates.iter().copied().filter(|r| *r > 0.0).collect();
    (!positive.is_empty()).then(|| median(&positive))
}

/// Each stage's tally and each visit's increments; `Err` names the first tick whose age fell (between two ticks of one object).
/// An interval's increment is banked to the clock's stage in effect over it — the earlier tick's `banked`, as the clock does (a
/// stage that ends is banked up to the frame that ends it) — so a tick that banks a new stage carries the old stage's last share,
/// not the new one's; a visit is a run of ticks of one object with one `banked` stage, which a pause does not end ([M1-D11]).
fn tally(samples: &[Sample]) -> Result<(BTreeMap<String, StageAge>, Vec<Visit>), String> {
    let mut stages: BTreeMap<String, StageAge> = BTreeMap::new();
    let mut visits: Vec<Visit> = Vec::new();
    // The visit each stage can still go on with, on the object in view: its own, and those a pause has left standing.
    let mut open: BTreeMap<String, usize> = BTreeMap::new();
    for pair in samples.windows(2) {
        let (a, b) = (&pair[0], &pair[1]);
        if a.id != b.id {
            open.clear();
            continue;
        }
        if !(b.age >= a.age) {
            return Err(format!(
                "the age fell between step {} and step {} (object {}, stage {} → {}): {:.6e} → {:.6e} years",
                a.step,
                b.step,
                a.id,
                named(a),
                named(b),
                a.age,
                b.age
            ));
        }
        let entry = stages.entry(a.banked.clone()).or_default();
        entry.gained += b.age - a.age;
        // Any age added ends every other stage's visit; an interval that adds none is a pause to them.
        if b.age > a.age {
            open.retain(|stage, _| *stage == a.banked);
        }
        let dt = b.sim_time - a.sim_time;
        if dt <= 0.0 {
            continue;
        }
        let rate = (b.age - a.age) / dt;
        entry.rates.push(rate);
        let i = *open.entry(a.banked.clone()).or_insert_with(|| {
            visits.push(Visit { stage: a.banked.clone(), shown: Vec::new(), rates: Vec::new(), steps: Vec::new(), starts: Vec::new(), clocked: Vec::new(), added: Vec::new() });
            visits.len() - 1
        });
        let v = &mut visits[i];
        if a.stage != a.banked && !v.shown.contains(&a.stage) {
            v.shown.push(a.stage.clone());
        }
        v.rates.push(rate);
        v.steps.push(b.step);
        v.starts.push(a.step);
        v.clocked.push(a.burn_clock > 1.0);
        v.added.push(if b.age > 0.0 { (b.age - a.age) / b.age } else { 0.0 });
    }
    Ok((stages, visits))
}

/// The ticks before the first that shows `core_collapse`: the star's life up to its collapse.
fn until_collapse(samples: &[Sample]) -> &[Sample] {
    let end = samples.iter().position(|s| s.stage == "core_collapse").unwrap_or(samples.len());
    &samples[..end]
}

/// The age series graded on plain values: `Err` names the first tick of the whole life whose age fell, or the first increment, among
/// the ticks before the first `core_collapse`, over [`JUMP`] × the median of its visit and adding over [`VISIBLE`] of the age; `Ok` is each stage's tally over the whole
/// life. A visit with fewer than [`MIN_TICKS`] increments is not graded.
fn grade_series(samples: &[Sample]) -> Result<BTreeMap<String, StageAge>, String> {
    let (mut stages, _) = tally(samples)?;
    for entry in stages.values_mut() {
        if let Some(m) = bound_median(&entry.rates) {
            entry.worst_stage = entry.rates.iter().copied().fold(0.0, f64::max) / m;
        }
    }
    let (_, visits) = tally(until_collapse(samples))?;
    for v in &visits {
        if v.rates.len() < MIN_TICKS {
            continue;
        }
        let Some(m) = bound_median(&v.rates) else { continue };
        let entry = stages.get_mut(&v.stage).expect("a visit's stage is tallied");
        entry.worst_visit = entry.worst_visit.max(v.rates.iter().copied().fold(0.0, f64::max) / m);
        for (i, _) in v.clocked.iter().enumerate().filter(|(_, c)| **c) {
            entry.skipped.push((v.starts[i], v.steps[i]));
            entry.skipped_over += usize::from(v.rates[i] > JUMP * m);
        }
        let over: Vec<usize> = (0..v.rates.len()).filter(|i| !v.clocked[*i] && v.rates[*i] > JUMP * m).collect();
        let visible = |i: usize| v.added[i] > VISIBLE;
        entry.unseen.extend(over.iter().filter(|i| !visible(**i)).map(|i| (v.steps[*i], v.rates[*i] / m, v.added[*i])));
        if let Some(i) = over.iter().copied().find(|i| visible(*i)) {
            let shown = if v.shown.is_empty() { String::new() } else { format!(" (shown {})", v.shown.join(", ")) };
            return Err(format!(
                "the age jumped in {}{shown} at step {}: {:.4e} years per t.u., {:.1} × the median {m:.4e} of this visit of the stage (bound {JUMP} ×), {:.3} % of the age added (bound {:.1} %)",
                v.stage,
                v.steps[i],
                v.rates[i],
                v.rates[i] / m,
                100.0 * v.added[i],
                100.0 * VISIBLE
            ));
        }
    }
    Ok(stages)
}

/// Each stage's share of the years the series gained, in stage order of first appearance, as a printable table.
fn shares(samples: &[Sample], stages: &BTreeMap<String, StageAge>) -> String {
    let total: f64 = stages.values().map(|s| s.gained).sum();
    let mut order: Vec<&str> = Vec::new();
    for s in samples {
        if !order.contains(&s.banked.as_str()) {
            order.push(&s.banked);
        }
    }
    order
        .iter()
        .filter_map(|name| stages.get(*name).map(|s| (name, s)))
        .map(|(name, s)| {
            let mut shown: Vec<&str> = Vec::new();
            for t in samples.iter().filter(|t| t.banked == **name && t.stage != t.banked) {
                if !shown.contains(&t.stage.as_str()) {
                    shown.push(&t.stage);
                }
            }
            let shown = if shown.is_empty() { String::new() } else { format!(" (shown {})", shown.join(", ")) };
            let skipped = match (s.skipped.first(), s.skipped.last()) {
                (Some(first), Some(last)) => {
                    format!(", {} increments on the burn clock skipped over steps {}–{}, {} of them over {JUMP} ×", s.skipped.len(), first.0, last.1, s.skipped_over)
                }
                _ => String::new(),
            };
            let unseen: String = s
                .unseen
                .iter()
                .map(|(step, ratio, added)| format!(", {ratio:.2} × at step {step} no jump: {:.3} % of the age", 100.0 * added))
                .collect();
            format!(
                "{name}{shown}: {:.3e} yr = {:.2} % (worst {:.1} × its visit's median, {:.1} × the stage's{skipped}{unseen})",
                s.gained,
                100.0 * s.gained / total,
                s.worst_visit,
                s.worst_stage
            )
        })
        .collect::<Vec<_>>()
        .join("; ")
}

/// The Sun-like life graded on plain values: the life met its ending, the object that ended is a white dwarf with an age, and the
/// age is within [`FACTOR`] of [`SUN_YEARS`] either side.
fn grade_sun(summary: &Value, code: i32) -> Result<f64, String> {
    if code != 0 || summary["until"]["met"] != true {
        return Err(format!("no ending within the step cap (exit {code}, until {})", summary["until"]));
    }
    let object = &summary["until"]["object"];
    let Some(o) = summary["objects"].as_array().and_then(|os| os.iter().find(|o| o["id"] == *object)) else {
        return Err(format!("the ending object {object} is not in summary.json's objects"));
    };
    if o["ending"] != "white_dwarf" {
        return Err(format!("ended {}, the Sun-like preset's life ends a white dwarf", o["ending"]));
    }
    let Some(age) = o["age_years"].as_f64() else {
        return Err(format!("the ending object {object} carries no age_years ({})", o["age_years"]));
    };
    if !(age >= SUN_YEARS / FACTOR && age <= SUN_YEARS * FACTOR) {
        return Err(format!("the white dwarf reads {age:.4e} years, not within a factor {FACTOR} of {SUN_YEARS:.3e} ([{:.3e}, {:.3e}])", SUN_YEARS / FACTOR, SUN_YEARS * FACTOR));
    }
    Ok(age)
}

/// What the touched life's ticks say the edits did: the paint landed (the mass jumped up) and the central hydrogen came back up
/// by [`PAINT_RISE`] after it; the erase landed (the mass fell by [`ERASE_SHARE`] of what it was on a later tick); the life ran
/// on one object across both. `Ok` is (the hydrogen's rise after the paint, the erase's share of the mass).
fn grade_edits(samples: &[Sample]) -> Result<(f64, f64), String> {
    let jump = samples
        .windows(2)
        .position(|p| p[0].id == p[1].id && p[1].mass > p[0].mass * (1.0 + MOVED))
        .ok_or("no paint landed: the mass never jumped up between two ticks of one object (X_H,c never under 0.5, or P0 dropped the edit)")?;
    let landed = &samples[jump + 1];
    let before = samples[jump].x_h_c;
    let after = samples[jump + 1..].iter().take_while(|s| s.id == landed.id).map(|s| s.x_h_c).fold(f64::MIN, f64::max);
    let rise = after - before;
    if rise < PAINT_RISE {
        return Err(format!(
            "the painted core's X_H,c rose {rise:.4} (from {before:.4} to at most {after:.4}), under {PAINT_RISE}: the clock's Δφ < 0 was never exercised — regenerate scenes/age_touch.json"
        ));
    }
    let top = landed.mass;
    let erased = samples[jump + 1..]
        .windows(2)
        .position(|p| p[0].id == p[1].id && p[1].mass < p[0].mass * (1.0 - MOVED))
        .ok_or("no erase landed: the mass never fell between two ticks of the object after the paint (X_H,c never under 0.3, or P0 dropped the edit)")?;
    let low = samples[jump + 1 + erased + 1..].iter().take(64).map(|s| s.mass).fold(f64::MAX, f64::min);
    let share = (top - low) / top;
    if !(share >= ERASE_SHARE) {
        return Err(format!("the erase took {:.1} % of the mass ({top:.1} → {low:.1} sb), under {} %", 100.0 * share, ERASE_SHARE * 100.0));
    }
    Ok((rise, share))
}

/// What the iron life's ticks say the paint did: it landed (the mass jumped up) on a tick the clock banked main_sequence, and the
/// centre's hydrogen fell [`DILUTE`] at least within [`IRON_WINDOW`] ticks of it, on the same object. `Ok` is (the fall, the
/// age before the paint, the age at the window's end).
fn grade_iron(samples: &[Sample]) -> Result<(f64, f64, f64), String> {
    let jump = samples
        .windows(2)
        .position(|p| p[0].id == p[1].id && p[1].mass > p[0].mass * (1.0 + MOVED))
        .ok_or("no iron landed: the mass never jumped up between two ticks of one object (X_H,c never under 0.72, or P0 dropped the edit)")?;
    let before = &samples[jump];
    if before.banked != "main_sequence" {
        return Err(format!("the iron landed at step {} on {}, not on the main sequence", samples[jump + 1].step, named(before)));
    }
    let window: Vec<&Sample> = samples[jump + 1..].iter().take_while(|s| s.id == before.id).take(IRON_WINDOW).collect();
    let low = window.iter().map(|s| s.x_h_c).fold(f64::MAX, f64::min);
    let fall = before.x_h_c - low;
    if !(fall >= DILUTE) {
        return Err(format!(
            "the iron lowered X_H,c {fall:.4} (from {:.4} to at least {low:.4}), under {DILUTE}: the dilution never reached c — regenerate scenes/age_iron.json",
            before.x_h_c
        ));
    }
    Ok((fall, before.age, window.last().map_or(before.age, |s| s.age)))
}

fn calibration() -> Calibration {
    calibration::resolve(calibration::EMBEDDED, true).unwrap().expect("a calibration")
}

/// One touched Massive life, run once for the cases that read it.
fn touched() -> &'static Life {
    static LIFE: OnceLock<Life> = OnceLock::new();
    LIFE.get_or_init(|| {
        let cal = calibration();
        let l = life("touch", "massive", cal.preset_mass_sb.massive, Some("age_touch.json"), "leave", 600_000);
        println!("touch: {} steps, exit {}, {} ticks with an age, summary objects {}", l.steps, l.code, l.samples.len(), l.summary["objects"]);
        l
    })
}

/// A plant's own `cmd` (M1-TR1a; tests/gpu/age_window.rs), never the scope's whole run: the touched life's first `steps` steps,
/// the age never falling on them — the fall is the only check, and the paint must have landed inside the window (else the clock's
/// Δφ < 0 was never reached and the window grades nothing about it).
pub(crate) fn window_never_falls(steps: u64) {
    let cal = calibration();
    let l = life("touch-window", "massive", cal.preset_mass_sb.massive, Some("age_touch.json"), "leave", steps);
    grade_banked(&l).unwrap_or_else(|e| panic!("touch: {e}"));
    tally(&l.samples).unwrap_or_else(|e| panic!("touch: {e}"));
    let painted = l.samples.windows(2).any(|p| p[0].id == p[1].id && p[1].mass > p[0].mass * (1.0 + MOVED));
    assert!(painted, "touch: no paint landed in the first {steps} steps: the window grades nothing about Δφ < 0");
    println!("touch: the age never fell over {} steps, the paint landed", l.steps);
}

fn sample(step: u64, id: u32, stage: &str, age: f64, mass: f64, x_h_c: f64) -> Sample {
    Sample { step, sim_time: step as f64, id, stage: stage.to_string(), banked: stage.to_string(), age, mass, x_h_c, burn_clock: 1.0 }
}

/// A sample whose clock banks `banked` while the display shows `shown` (the ladder holding a label over a burning stage).
fn held(step: u64, id: u32, banked: &str, shown: &str, age: f64) -> Sample {
    Sample { banked: banked.to_string(), ..sample(step, id, shown, age, 9000.0, 0.4) }
}

/// The same ticks read off the shown label: every sample banks what the display shows (what the grader did before M0-D229).
fn read_shown(samples: &[Sample]) -> Vec<Sample> {
    samples.iter().map(|s| Sample { banked: s.stage.clone(), ..s.clone() }).collect()
}

/// The graders on hand-made values, before any life: a steady series passes; an age that falls (one tick, and a fall across a
/// stage change), a jump (an increment over ten times its stage's median), a jump in one stage among steady ones and a mass jump
/// with no age jump alongside are each handled; a short stage is not graded; another object's clock is not compared; the Sun-like
/// reading inside and outside its factor; an ending that is not a white dwarf, none, no age and an unmet life are refused; a paint
/// that raised no hydrogen and an erase that took too little are refused.
fn graders_are_graded() {
    let steady = |n: u64| -> Vec<Sample> { (0..n).map(|i| sample(i + 1, 1, "main_sequence", 100.0 + 5.0 * i as f64, 9000.0, 0.6)).collect() };
    assert!(grade_series(&steady(40)).is_ok(), "refused a steady series");
    let mut falls = steady(40);
    falls[20].age -= 50.0;
    assert!(grade_series(&falls).unwrap_err().contains("fell"), "accepted an age that fell");
    let mut across = steady(40);
    for s in across[21..].iter_mut() {
        s.stage = "h_shell".to_string();
        s.banked = "h_shell".to_string();
        s.age -= 30.0;
    }
    assert!(grade_series(&across).unwrap_err().contains("fell"), "accepted a fall across a stage change");
    let mut jumps = steady(40);
    for s in jumps[25..].iter_mut() {
        s.age += 500.0;
    }
    assert!(grade_series(&jumps).unwrap_err().contains("jumped"), "accepted a jump of 100 × the median");
    // A stage shown again at 100 × the rate is another visit with its own median, never a jump; the same rate jumping inside one
    // visit is one.
    let mut flap: Vec<Sample> = steady(20);
    let top = flap.last().unwrap().age;
    flap.extend((0..20).map(|i| sample(21 + i, 1, "he_core", top + 5.0 * (i + 1) as f64, 9000.0, 0.4)));
    let top = flap.last().unwrap().age;
    flap.extend((0..20).map(|i| sample(41 + i, 1, "main_sequence", top + 5.0 + 500.0 * i as f64, 9000.0, 0.4)));
    assert!(grade_series(&flap).is_ok(), "refused a stage shown again at another rate");
    flap[50].age += 100000.0;
    for s in flap[51..].iter_mut() {
        s.age += 100000.0;
    }
    assert!(grade_series(&flap).unwrap_err().contains("jumped"), "accepted a jump inside the revisit");
    // The stage's last share lands on the tick that shows the next one: banked to the old stage's visit, 3 × its median is fine,
    // 30 × is a jump.
    let banked = |extra: f64| -> Vec<Sample> {
        let mut v = steady(20);
        v.extend((0..20).map(|i| sample(21 + i, 1, "h_shell", 100.0 + 5.0 * 19.0 + 5.0 * (i + 1) as f64 + extra, 9000.0, 0.4)));
        v
    };
    assert!(grade_series(&banked(10.0)).is_ok(), "refused a banked remainder of 3 × the median");
    assert!(grade_series(&banked(150.0)).unwrap_err().contains("jumped in main_sequence"), "accepted a banked jump of 30 ×");
    // M0-D231's pattern: a 20 × burst on the burn clock (the hot centre a helium flash leaves) is not tested for a jump; the same
    // burst off the clock is. The interval is read off its earlier tick's `burn_clock` (the one it is banked to), never the later's.
    let burst = |clock_at: usize, clock: f64| -> Vec<Sample> {
        let mut v = steady(40);
        for s in v[25..].iter_mut() {
            s.age += 500.0;
        }
        v[clock_at].burn_clock = clock;
        v
    };
    let on_clock = grade_series(&burst(24, 50.0)).expect("refused a 20 × burst whose interval starts on the burn clock");
    let table = shares(&burst(24, 50.0), &on_clock);
    assert!(table.contains("1 increments on the burn clock skipped over steps 25–26, 1 of them over 10 ×"), "the skipped increment is not printed: {table}");
    assert!(grade_series(&burst(24, 1.0)).unwrap_err().contains("jumped"), "accepted a 20 × burst with the centre off the burn clock");
    assert!(grade_series(&burst(25, 50.0)).unwrap_err().contains("jumped"), "skipped an increment by the burn clock of its later tick");
    assert!(shares(&steady(40), &grade_series(&steady(40)).unwrap()).contains("skipped") == false, "a series off the clock prints a skip");
    // The age falling on the burn clock is still red: «never decreases» reads every tick.
    let mut fall_clock = steady(40);
    fall_clock[20].age -= 50.0;
    fall_clock[19].burn_clock = 50.0;
    fall_clock[20].burn_clock = 50.0;
    assert!(grade_series(&fall_clock).unwrap_err().contains("fell"), "accepted an age that fell on the burn clock");
    // A skipped increment still counts toward its visit's median: 25 increments of 100 on the clock, one of 100 off it and 13 of 5
    // make a median of 100 (the off-clock 100 passes); a median read off the unskipped ones (5) would call it a 20 × jump.
    let mut age = 0.0;
    let mut median_kept: Vec<Sample> = Vec::new();
    for i in 0..40usize {
        let mut s = sample(i as u64 + 1, 1, "main_sequence", age, 9000.0, 0.6);
        s.burn_clock = if i < 25 { 50.0 } else { 1.0 };
        age += if i < 26 { 100.0 } else { 5.0 };
        median_kept.push(s);
    }
    assert!(grade_series(&median_kept).is_ok(), "took the skipped increments out of the visit's median");
    // The skip is by `burn_clock` > 1: a hair over 1 is on the clock (exactly 1, under q_max, is off it: `burst(24, 1.0)` above).
    assert!(grade_series(&burst(24, 1.0 + 1e-9)).is_ok(), "read a burn clock over 1 as off the clock");
    // A rate that drifts (the mass changed: ×8 over the visit) is no jump; one tick far over the visit's median is.
    let mut age = 0.0;
    let drift: Vec<Sample> = (0..120)
        .map(|i| {
            age += 5.0 * (1.0 + 7.0 * i as f64 / 119.0);
            sample(i + 1, 1, "main_sequence", age, 9000.0, 0.6)
        })
        .collect();
    assert!(grade_series(&drift).is_ok(), "refused a rate that drifted ×8 over its visit");
    let mut spike = drift.clone();
    for s in spike[90..].iter_mut() {
        s.age += 1000.0;
    }
    assert!(grade_series(&spike).unwrap_err().contains("jumped"), "accepted a one-tick jump of 40 × inside a drifting rate");
    // Only the star's life up to its core collapse is graded for jumps; the age never falls at any point of the whole life.
    let mut collapsed = steady(40);
    collapsed.extend((0..20).map(|i| sample(41 + i, 1, "core_collapse", 100.0 + 5.0 * 39.0 + 5.0 + 1.0e6 * i as f64, 9000.0, 0.1)));
    assert!(grade_series(&collapsed).is_ok(), "graded a jump in the collapse");
    collapsed[50].age -= 3.0e6;
    assert!(grade_series(&collapsed).unwrap_err().contains("fell"), "accepted an age that fell in the collapse");
    let before_collapse: Vec<Sample> = steady(40).into_iter().chain((0..2).map(|i| sample(41 + i, 1, "core_collapse", 400.0, 9000.0, 0.1))).collect();
    assert_eq!(until_collapse(&before_collapse).len(), 40, "the collapse's first tick is not the star's life");
    let mut near = steady(40);
    for s in near[25..].iter_mut() {
        s.age += 40.0;
    }
    assert!(grade_series(&near).is_ok(), "refused an increment 9 × the median");
    let mut few = steady(5);
    few[3].age += 5000.0;
    for s in few[4..].iter_mut() {
        s.age += 5000.0;
    }
    assert!(grade_series(&few).is_ok(), "graded a stage of 4 increments");
    let mut other = steady(40);
    for s in other[20..].iter_mut() {
        s.id = 2;
        s.age = 1.0;
    }
    assert!(grade_series(&other).is_ok(), "compared one object's age with another's");
    // A mass jump on its own is no age jump: the rate follows, the series stays steady.
    let mut massed = steady(40);
    for s in massed[20..].iter_mut() {
        s.mass = 12000.0;
    }
    assert!(grade_series(&massed).is_ok(), "refused a steady age under a mass jump");
    // M0-D228's pattern: the display holds he_core (the ladder) over the touched Massive's hydrogen burning. 20 ticks at rate 5 and
    // 20 at rate 100 banked he_core (the flash), then 40 at rate 5 banked main_sequence — all shown he_core. The clock's stage
    // splits it into the flash's visit and the hydrogen's; the shown label reads it as one visit and a 20 × jump.
    let mut age = 0.0;
    let mut hold: Vec<Sample> = Vec::new();
    for (i, (banked, rate)) in std::iter::repeat_n(("he_core", 5.0), 20).chain(std::iter::repeat_n(("he_core", 100.0), 20)).chain(std::iter::repeat_n(("main_sequence", 5.0), 40)).enumerate() {
        age += rate;
        hold.push(held(i as u64 + 1, 1, banked, "he_core", age));
    }
    // The visit a tick opens is read off the earlier tick, so the he_core visit holds the increments up to the 40th tick's.
    let (_, visits) = tally(&hold).expect("the held series tallies");
    let seen: Vec<(&str, usize)> = visits.iter().map(|v| (v.stage.as_str(), v.rates.len())).collect();
    assert_eq!(seen, [("he_core", 40), ("main_sequence", 39)], "the held he_core over a banked main_sequence is not two visits");
    let stages = grade_series(&hold).expect("refused the flash and the hydrogen as two visits");
    assert!(shares(&hold, &stages).contains("he_core (shown he_core)") == false, "the shown label named beside itself");
    assert!(shares(&hold, &stages).contains("main_sequence (shown he_core)"), "the table hides the shown label: {}", shares(&hold, &stages));
    assert!(grade_series(&read_shown(&hold)).unwrap_err().contains("jumped in he_core"), "the shown label no longer reads the held flash as a jump");
    // A one-tick flip of the clock's stage inside a visit opens a visit of its own, under MIN_TICKS: not graded, the rest still is.
    let mut flip = steady(40);
    flip[20].banked = "he_core".to_string();
    for s in flip[21..].iter_mut() {
        s.age += 500.0;
    }
    let (_, visits) = tally(&flip).expect("the flipped series tallies");
    let seen: Vec<(&str, usize)> = visits.iter().map(|v| (v.stage.as_str(), v.rates.len())).collect();
    assert_eq!(seen, [("main_sequence", 20), ("he_core", 1), ("main_sequence", 18)], "a one-tick flip of `banked` is not a visit of its own");
    assert!(grade_series(&flip).is_ok(), "graded a visit under MIN_TICKS");
    // [M1-D11]'s pattern: the flash's slowdown (19 increments, the first 30 × their median), the clock paused on he_core for 12
    // intervals that add nothing, then the same burn steady at 80 (the slowdown's first is 7.5 × the whole visit's median).
    let slowdown = [600.0, 400.0, 250.0, 150.0, 100.0, 70.0, 50.0, 40.0, 30.0, 20.0, 15.0, 10.0, 8.0, 7.0, 6.0, 5.0, 5.0, 5.0, 5.0];
    let intervals: Vec<(&str, f64)> = slowdown
        .iter()
        .map(|g| ("main_sequence", *g))
        .chain(std::iter::repeat_n(("he_core", 0.0), 12))
        .chain(std::iter::repeat_n(("main_sequence", 80.0), 40))
        .collect();
    // One sample a step: each interval's stage and gain, and a last tick to close the last one.
    let run = |intervals: &[(&str, f64)]| -> Vec<Sample> {
        let mut age = 100.0;
        intervals
            .iter()
            .chain(intervals.last())
            .enumerate()
            .map(|(i, (stage, gain))| {
                let s = sample(i as u64 + 1, 1, stage, age, 9000.0, 0.4);
                age += gain;
                s
            })
            .collect()
    };
    let seen = |samples: &[Sample]| -> Vec<(String, usize)> { tally(samples).expect("tallies").1.iter().map(|v| (v.stage.clone(), v.rates.len())).collect() };
    let paused = run(&intervals);
    assert_eq!(seen(&paused), [("main_sequence".to_string(), 59), ("he_core".to_string(), 12)], "a pause cut the visit, or its intervals joined it");
    assert!(grade_series(&paused).is_ok(), "refused a slowdown, a pause and a long steady burn: {:?}", grade_series(&paused));
    assert!(grade_series(&paused[..20]).unwrap_err().contains("jumped"), "the slowdown alone is not red: the pause case grades nothing");
    let mut jumped = intervals.clone();
    jumped[50].1 = 1600.0;
    assert!(grade_series(&run(&jumped)).unwrap_err().contains("jumped in main_sequence at step 52"), "accepted a jump of 20 × after a pause");
    // The least age added in the pause cuts: the slowdown is graded alone again.
    let mut grew = intervals.clone();
    grew[25].1 = 1e-6;
    assert!(grade_series(&run(&grew)).unwrap_err().contains("jumped in main_sequence at step 2:"), "kept a visit across a pause that added age");
    // Another object in the pause cuts, though the first one comes back.
    let mut swapped = paused.clone();
    for s in swapped[23..27].iter_mut() {
        s.id = 2;
    }
    assert!(grade_series(&swapped).unwrap_err().contains("jumped in main_sequence at step 2:"), "kept a visit across another object");
    // [M1-D32]'s pattern: 39 readings of 5 years and one of 100, 20 × their median. On an age where it adds 0.099 % it is no jump
    // and is printed; at 0.101 %, or on a young star, it is one. The share is of the age at the interval's end.
    let trickle = |share: f64| -> Vec<Sample> {
        let mut v = steady(41);
        let base = 100.0 / share - v[20].age - 95.0;
        for (i, s) in v.iter_mut().enumerate() {
            s.age += base + if i >= 20 { 95.0 } else { 0.0 };
        }
        v
    };
    let unseen = grade_series(&trickle(0.00099)).expect("refused a 20 × reading that adds 0.099 % of the age");
    let table = shares(&trickle(0.00099), &unseen);
    assert!(table.contains("20.00 × at step 21 no jump: 0.099 % of the age"), "the reading let through is not printed: {table}");
    assert!(grade_series(&trickle(0.00101)).unwrap_err().contains("jumped in main_sequence at step 21"), "accepted a 20 × reading that adds 0.101 % of the age");
    assert!(grade_series(&trickle(0.05)).unwrap_err().contains("jumped"), "accepted a 20 × reading that adds 5 % of the age");
    // A tick with an age and no clock's stage is an error naming its step, never read off the shown label.
    let none = Life { code: 0, summary: Value::Null, samples: Vec::new(), steps: 0, unbanked: Some(7) };
    assert!(grade_banked(&none).unwrap_err().contains("step 7"), "accepted a tick with no clock's stage");
    assert!(grade_banked(&Life { unbanked: None, ..none }).is_ok(), "refused a life whose ticks all carry the clock's stage");

    // Zero increments are no median: the positive ones are.
    let mut idle: Vec<Sample> = (0..40).map(|i| sample(i + 1, 1, "he_core", 7.0, 9000.0, 0.0)).collect();
    for (k, s) in idle[30..].iter_mut().enumerate() {
        s.age = 7.0 + 2.0 * (k as f64 + 1.0);
    }
    assert!(grade_series(&idle).is_ok(), "refused a stage idle for 30 ticks that then ran steadily");
    let table = shares(&steady(40), &grade_series(&steady(40)).unwrap());
    assert!(table.contains("main_sequence") && table.contains("100.00 %"), "the shares table: {table}");

    let sun = |ending: Value, age: Value, met: bool| serde_json::json!({"until": {"met": met, "object": 3}, "objects": [{"id": 3, "ending": ending, "age_years": age}]});
    assert!(grade_sun(&sun("white_dwarf".into(), SUN_YEARS.into(), true), 0).is_ok(), "refused 1.21e10");
    assert!(grade_sun(&sun("white_dwarf".into(), (SUN_YEARS * 1.49).into(), true), 0).is_ok(), "refused 1.49 ×");
    assert!(grade_sun(&sun("white_dwarf".into(), (SUN_YEARS / 1.49).into(), true), 0).is_ok(), "refused ÷ 1.49");
    assert!(grade_sun(&sun("white_dwarf".into(), (SUN_YEARS * 1.51).into(), true), 0).is_err(), "accepted 1.51 ×");
    assert!(grade_sun(&sun("white_dwarf".into(), (SUN_YEARS / 1.51).into(), true), 0).is_err(), "accepted ÷ 1.51");
    assert!(grade_sun(&sun("white_dwarf".into(), 1.0e9.into(), true), 0).is_err(), "accepted the remnant's age alone");
    assert!(grade_sun(&sun("neutron_star".into(), SUN_YEARS.into(), true), 0).is_err(), "accepted another ending");
    assert!(grade_sun(&sun(Value::Null, SUN_YEARS.into(), true), 0).is_err(), "accepted an ending not held");
    assert!(grade_sun(&sun("white_dwarf".into(), Value::Null, true), 0).is_err(), "accepted no age");
    assert!(grade_sun(&sun("white_dwarf".into(), SUN_YEARS.into(), false), 2).is_err(), "accepted a life that met no ending");
    let other_object = serde_json::json!({"until": {"met": true, "object": 9}, "objects": [{"id": 3, "ending": "white_dwarf", "age_years": SUN_YEARS}]});
    assert!(grade_sun(&other_object, 0).is_err(), "read an age off another object");

    // The edits' grader: paint (the mass up, X_H,c up), then erase (the mass down).
    let mut edited: Vec<Sample> = (0..20).map(|i| sample(i + 1, 1, "main_sequence", 10.0 + i as f64, 9000.0, 0.5 - 0.001 * i as f64)).collect();
    for i in 20..40 {
        edited.push(sample(i + 1, 1, "main_sequence", 10.0 + i as f64, 11000.0, 0.7 - 0.001 * i as f64));
    }
    for i in 40..60 {
        edited.push(sample(i + 1, 1, "main_sequence", 10.0 + i as f64, 7600.0, 0.3 - 0.001 * i as f64));
    }
    let (rise, share) = grade_edits(&edited).expect("the right edits refused");
    assert!(rise > 0.15 && share > 0.3, "the right edits read {rise} {share}");
    let mut no_paint = edited.clone();
    for s in no_paint.iter_mut() {
        s.mass = 9000.0;
    }
    assert!(grade_edits(&no_paint).is_err(), "accepted a life no paint landed in");
    let mut no_rise = edited.clone();
    for s in no_rise.iter_mut() {
        s.x_h_c = 0.4;
    }
    assert!(grade_edits(&no_rise).unwrap_err().contains("never exercised"), "accepted a paint that raised no hydrogen");
    let mut no_erase = edited.clone();
    for s in no_erase[40..].iter_mut() {
        s.mass = 11000.0;
    }
    assert!(grade_edits(&no_erase).unwrap_err().contains("no erase"), "accepted a life no erase landed in");
    let mut shallow = edited.clone();
    for s in shallow[40..].iter_mut() {
        s.mass = 10000.0;
    }
    assert!(grade_edits(&shallow).unwrap_err().contains("took"), "accepted an erase of 9 %");

    // The iron's grader: the paint lands on the main sequence (the mass up) and X_H,c falls 0.2 on the next ticks.
    let mut iron: Vec<Sample> = (0..20).map(|i| sample(i + 1, 1, "main_sequence", 10.0 + i as f64, 9000.0, 0.72 - 0.0001 * i as f64)).collect();
    iron.extend((20..60).map(|i| sample(i + 1, 1, "main_sequence", 10.0 + i as f64, 9800.0, 0.52 - 0.0001 * i as f64)));
    let (fall, _, _) = grade_iron(&iron).expect("the right iron refused");
    assert!(fall > 0.19, "the iron's fall read {fall}");
    let mut no_iron = iron.clone();
    for s in no_iron.iter_mut() {
        s.mass = 9000.0;
    }
    assert!(grade_iron(&no_iron).unwrap_err().contains("no iron"), "accepted a life no iron landed in");
    let mut no_fall = iron.clone();
    for s in no_fall.iter_mut() {
        s.x_h_c = 0.72;
    }
    assert!(grade_iron(&no_fall).unwrap_err().contains("never reached"), "accepted iron that never reached c");
    let mut late = iron.clone();
    for s in late.iter_mut() {
        s.banked = "he_core".to_string();
    }
    assert!(grade_iron(&late).unwrap_err().contains("not on the main sequence"), "accepted iron painted off the main sequence");
    println!("graders graded on hand-made values");
}

#[test]
fn the_graders_refuse_a_falling_age_a_jump_and_a_clock_off_the_suns_life() {
    graders_are_graded();
}

#[test]
fn the_age_of_the_massive_star_never_falls_and_never_jumps_under_a_paint_and_an_erase() {
    graders_are_graded();
    let l = touched();
    grade_banked(l).unwrap_or_else(|e| panic!("touch: {e}"));
    println!("touch: the edits: {:?}", grade_edits(&l.samples));
    match grade_edits(&l.samples) {
        Ok((rise, share)) => println!("touch: the paint raised X_H,c by {rise:.3}; the erase took {:.1} % of the mass", 100.0 * share),
        Err(e) => panic!("touch: {e}"),
    }
    let stages = grade_series(&l.samples).unwrap_or_else(|e| panic!("touch: {e}"));
    println!("touch: each stage's share of the age: {}", shares(&l.samples, &stages));
    assert!(l.code == 0 && l.summary["until"]["met"] == true, "touch: no ending within the step cap (exit {}, until {})", l.code, l.summary["until"]);
}

#[test]
fn the_sun_like_star_reaches_its_white_dwarf_reading_about_the_age_the_table_sums_to() {
    graders_are_graded();
    let cal = calibration();
    let l = life("sun", "sun", cal.preset_mass_sb.sun, None, "leave", 600_000);
    grade_banked(&l).unwrap_or_else(|e| panic!("sun: {e}"));
    let (stages, _) = tally(&l.samples).unwrap_or_else(|e| panic!("sun: {e}"));
    println!("sun: {} steps, exit {}; each stage's share of the age: {}", l.steps, l.code, shares(&l.samples, &stages));
    let age = grade_sun(&l.summary, l.code).unwrap_or_else(|e| panic!("sun: {e}"));
    println!("sun: the white dwarf reads {age:.4e} years ({:.2} × {SUN_YEARS:.2e})", age / SUN_YEARS);
}

#[test]
fn the_age_of_a_sun_like_star_with_iron_painted_into_its_centre_never_jumps() {
    graders_are_graded();
    let cal = calibration();
    let l = life("iron", "sun", cal.preset_mass_sb.sun, Some("age_iron.json"), "leave", IRON_STEPS);
    println!("iron: {} steps, exit {}, {} ticks with an age", l.steps, l.code, l.samples.len());
    grade_banked(&l).unwrap_or_else(|e| panic!("iron: {e}"));
    let (fall, before, after) = grade_iron(&l.samples).unwrap_or_else(|e| panic!("iron: {e}"));
    println!("iron: X_H,c fell {fall:.3} with the iron; the age {before:.4e} → {after:.4e} years over the {IRON_WINDOW} ticks after it");
    // Graded from the main sequence on: the iron's stage and what follows. The collapse before ignition is the untouched Sun-like's,
    // which §5.4 does not grade for jumps (measured M0-D256: its collapsing visit reads 10.2 × its median at step 288 under the
    // one-step chunks an unspent trigger forces).
    let from = l.samples.iter().position(|s| s.banked == "main_sequence").unwrap_or_else(|| panic!("iron: no tick banks main_sequence"));
    let graded = &l.samples[from..];
    let stages = grade_series(graded).unwrap_or_else(|e| panic!("iron: {e}"));
    println!("iron: graded from step {}; each stage's share of the age: {}", graded[0].step, shares(graded, &stages));
}
