//! M0-T110 — G-WARP, warps never touch the physics (contract §5.3; §1.3.4, §1.8.7): 2,000 steps of the Sun-like preset at
//! ×0.1, ×1 and Max [M0-TJ2], the slow-down on and off, through the bench's frame loop (`bench::execute_steps`: the clock's
//! plan, the frame's steps, the drawing, the report read back) — the state dumped after step 2,000 is bit for bit the same in
//! all six runs, on this adapter.
//!
//! The six runs share nothing but the adapter: each opens its own card, scene and clock, and the clock is what differs — a
//! frame of one step or none at ×0.1, of one at ×1, of N_max at Max. The reference is the ×1 run with the slow-down off.
//! The adversarial case is the stop: a frame that overshoots 2,000 would put the dumps at different steps, so the last
//! frame's plan is cut to what is left and every run's dump says `step` 2,000 (`every_run_stops_at_exactly_step_2000`). A run
//! cannot be bit-identical by being the same run: `the_clocks_really_differ` reads the frame lists.
//!
//! `NOT PROVEN` past these runs: a latch's cut frame (the slow-down's other source) — none fires in 2,000 steps of a fresh
//! cloud; G-LATCH (scope `latch`) grades the cut itself. What does fire here is the observers' event at Max: the slow-down on
//! drops the Max run to ×1 (§1.8.5, ignition → ×1; the frame list settles at one to three steps a frame, never a frame of none) for the rest of the run (`the_clocks_really_differ` reads its frame count), and the dump is the same.

use super::device;
use sr_engine::bench::{self, Run};
use sr_engine::dump::Dump;
use std::sync::OnceLock;

const STEPS: u64 = 2000;
/// A cap on the frames of a run: ×0.1 plans a step every ten frames or so, so 2,000 steps are about 20,000 frames.
const FRAME_CAP: &str = "400000";

/// The rungs of the three speeds, as `--rung` names them (the ladder's labels, or `max`).
const RUNGS: [&str; 3] = ["0.1", "1", "max"];

struct Life {
    rung: &'static str,
    slow_down: bool,
    run: Run,
    dump: Dump,
}

impl Life {
    fn name(&self) -> String {
        format!("x{} slow-down {}", self.rung, if self.slow_down { "on" } else { "off" })
    }
}

/// One run: `STEPS` steps at `rung`, the slow-down as given.
fn life(rung: &'static str, slow_down: bool) -> Life {
    let out = std::env::temp_dir().join(format!("sr-warp-{}-{rung}-{slow_down}", std::process::id()));
    let argv: Vec<String> = [
        "--scene",
        "preset:sun",
        "--rung",
        rung,
        "--frames",
        FRAME_CAP,
        "--slowdown",
        if slow_down { "on" } else { "off" },
        "--adapter",
        &device().info.name,
        "--out",
        out.to_str().unwrap(),
    ]
    .map(String::from)
    .to_vec();
    let args = bench::parse_args(&argv).unwrap_or_else(|e| panic!("{rung}: {e}"));
    let (run, dump) = bench::execute_steps(&args, Some(STEPS)).unwrap_or_else(|f| panic!("bench x{rung}: exit {} {}", f.code, f.line));
    Life { rung, slow_down, run, dump: dump.expect("a step budget dumps the state") }
}

/// The six runs, made once (they are a minute of GPU between them) and read by every case.
fn lives() -> &'static [Life] {
    static LIVES: OnceLock<Vec<Life>> = OnceLock::new();
    LIVES.get_or_init(|| RUNGS.iter().flat_map(|r| [false, true].map(|s| life(r, s))).collect())
}

fn find(rung: &str, slow_down: bool) -> &'static Life {
    lives().iter().find(|l| l.rung == rung && l.slow_down == slow_down).expect("the six runs hold every pair")
}

/// What differs between two dumps, in words: the header's values, then the first plane cell whose bits differ.
fn difference(a: &Dump, b: &Dump) -> Option<String> {
    if a.step != b.step {
        return Some(format!("step {} against {}", a.step, b.step));
    }
    if a.sim_time.to_bits() != b.sim_time.to_bits() {
        return Some(format!("sim_time {:e} against {:e}", a.sim_time, b.sim_time));
    }
    let cells = a.world.width as usize * a.world.height as usize;
    if let Some(i) = a.planes.iter().zip(&b.planes).position(|(x, y)| x.to_bits() != y.to_bits()) {
        let (plane, cell) = (i / cells, i % cells);
        let w = a.world.width as usize;
        return Some(format!("plane {plane} at ({}, {}): {:e} against {:e}", cell % w, cell / w, a.planes[i], b.planes[i]));
    }
    // Everything else the dump holds (flux, rate, the sinks, the resume records, the hold): its file's bytes.
    (a.to_bytes() != b.to_bytes()).then(|| "the dump's records (resume, sinks, flux or rate)".to_string())
}

/// A run's dump against the reference's, bit for bit.
fn same_as_reference(rung: &str) {
    let reference = find("1", false);
    for slow_down in [false, true] {
        let l = find(rung, slow_down);
        if let Some(d) = difference(&reference.dump, &l.dump) {
            panic!("{} differs from {} after {STEPS} steps: {d}", l.name(), reference.name());
        }
    }
}

/// The adversarial case: a frame overshooting 2,000 would put one run's dump past the others'. Every run stops at exactly
/// step 2,000 — the step its dump says and the frames' planned steps, which can be more (a step P5 carries over a frame's end
/// is planned again; the run counts the steps its frames' reports say ended) but never fewer.
#[test]
fn every_run_stops_at_exactly_step_2000() {
    for l in lives() {
        assert_eq!(l.dump.step, STEPS, "{}: the dump is of step {}", l.name(), l.dump.step);
        let planned: u64 = l.run.records.iter().map(|r| u64::from(r.steps)).sum();
        assert!(planned >= STEPS, "{}: its frames planned {planned} steps, under {STEPS}", l.name());
        assert!(l.dump.sim_time > 0.0 && l.dump.sim_time.is_finite(), "{}: sim_time {}", l.name(), l.dump.sim_time);
    }
}

/// Bit-identical is no proof if the runs were the same run: the three speeds' frame lists differ — ×0.1 has frames that plan
/// no step at all and takes the most frames, ×1 about one step a frame, Max several (and the fewest frames).
#[test]
fn the_clocks_really_differ() {
    let frames = |rung: &str| find(rung, false).run.records.len();
    let (slow, one, max) = (frames("0.1"), frames("1"), frames("max"));
    assert!(slow > one && one > max, "frames at x0.1, x1 and Max: {slow}, {one}, {max}");
    let idle = |rung: &str| find(rung, false).run.records.iter().filter(|r| r.steps == 0).count();
    assert!(idle("0.1") > 0, "x0.1 plans a step every few frames: it has frames of none");
    let most = |rung: &str| find(rung, false).run.records.iter().map(|r| r.steps).max().unwrap_or(0);
    assert!(most("max") > 1, "Max plans several steps a frame, the most is {}", most("max"));
    assert!(most("0.1") <= 1 && most("1") < most("max"), "most steps a frame at x0.1, x1 and Max: {}, {}, {}", most("0.1"), most("1"), most("max"));
    // The slow-down on is a different clock too: at Max an observers' ignition drops it to ×1 (§1.8.5) for the rest of the run.
    let (on, off) = (find("max", true).run.records.len(), find("max", false).run.records.len());
    assert!(on > off, "Max with the slow-down on took {on} frames, off {off}: it never slowed down");
    for l in lives() {
        eprintln!("SR-WARP {}: {} frames, steps a frame up to {}, sim_time {:.6}", l.name(), l.run.records.len(), most(l.rung), l.dump.sim_time);
    }
}

/// ×0.1, the slow-down on and off: the dump is the reference's.
#[test]
fn x0_1_dump_is_the_references() {
    same_as_reference("0.1");
}

/// ×1, the slow-down on and off (the reference is its off run: this is the on run against it).
#[test]
fn x1_dump_is_the_references() {
    same_as_reference("1");
}

/// Max, the slow-down on and off: the dump is the reference's.
#[test]
fn max_dump_is_the_references() {
    same_as_reference("max");
}
