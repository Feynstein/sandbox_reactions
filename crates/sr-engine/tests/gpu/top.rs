//! M0-T113 — G-TOP, the top speed, as fast as the card goes (contract §5.3, §1.8.2–§1.8.4, §1.8.6; [M0-TJ2]): `bench` on the
//! Quadro RTX 4000, the Sun-like preset at Max with the slow-down off, from the drop until `stage:white_dwarf`.
//!
//! Exact: every Max frame plans exactly its N_max steps at f_target 30 (bench.json's `off_cap` = 0). A Max that keeps a
//! numbered rung's arithmetic (sim time owed) plans fewer steps than the frame budget holds; a life run with the slow-down on
//! drops to ×1 at ignition and never measures Max — both are what this scope grades.
//! Reported, never bounded [M0-TJ2: "we do not block anything on performance"]: `life_wall_s` and the mean speed
//! (sim_time ÷ life_wall_s), printed as `SR-TOP …`. A slow life is a line in the log, never a failed case and never a D.
//!
//! The card is the test's own: `SR_TEST_ADAPTER` unset opens "Quadro RTX 4000"; set to anything else, the run is refused.
//! Cases: `max_plans_exactly_n_max` (60 frames from the drop — the short arm the plant `max-half` turns red in seconds),
//! `the_life_at_max` (the whole life, over 10 minutes: the lead's run, R9) and `refuses_every_adapter_but_the_quadro`.

use sr_engine::bench::{self, Args, Run};
use sr_engine::headless::DEFAULT_MAX_STEPS;
use sr_engine::watch::Until;
use std::path::PathBuf;

/// The card the figures are read on (§5.3).
const QUADRO: &str = "Quadro RTX 4000";
/// Frames of the short case.
const FRAMES: u64 = 60;

/// The adapter query a run takes from `SR_TEST_ADAPTER` (`env`): unset or blank is the Quadro; anything that is not the
/// Quadro is refused.
fn adapter_query(env: Option<&str>) -> Result<String, String> {
    match env.map(str::trim).filter(|s| !s.is_empty()) {
        None => Ok(QUADRO.to_string()),
        Some(q) => quadro_only(q).map(|()| q.to_string()),
    }
}

/// `name` is the Quadro RTX 4000 (a query or the adapter's reported name), or the run is refused.
fn quadro_only(name: &str) -> Result<(), String> {
    if name.to_ascii_lowercase().contains(&QUADRO.to_ascii_lowercase()) {
        Ok(())
    } else {
        Err(format!("G-TOP is read on the {QUADRO} only (§5.3, R12, R21): {name:?} refused"))
    }
}

fn query() -> String {
    adapter_query(std::env::var("SR_TEST_ADAPTER").ok().as_deref()).unwrap_or_else(|e| panic!("{e}"))
}

/// The bench's arguments: the Sun-like preset at Max, the slow-down off (the life stays at Max whatever its events), from the
/// drop.
fn args(name: &str) -> Args {
    let dir = std::env::temp_dir().join(format!("sr-top-{}-{name}", std::process::id()));
    let _ = std::fs::remove_dir_all(&dir);
    Args {
        scene: "preset:sun".into(),
        rung: "max".into(),
        frames: None,
        until: None,
        adapter: query(),
        slowdown: Some(false),
        load_dump: None,
        out: dir,
        max_steps: DEFAULT_MAX_STEPS,
    }
}

/// The run, on the Quadro: the adapter it reports is graded after the run too (a query that matched another card is refused).
fn run(args: &Args) -> Run {
    quadro_only(&args.adapter).unwrap_or_else(|e| panic!("{e}"));
    let run = bench::execute(args).unwrap_or_else(|f| panic!("bench rung {}: exit {} {}", args.rung, f.code, f.line));
    quadro_only(&run.adapter).unwrap_or_else(|e| panic!("{e}"));
    run
}

/// One line of figures: reported, never graded (§1.8.6).
fn report(run: &Run, what: &str) {
    let v = run.json();
    let speed = run.sim_time / run.life_wall_s();
    println!(
        "SR-TOP adapter={:?} {what} frames={} frame_ms p50={:.2} p95={:.2} max={:.2} | steps_per_frame p50={} max={} | off_cap={} f_target_switches={} sim_time={:.3} life_wall_s={:.3} mean_speed={speed:.3} met={}",
        run.adapter,
        run.records.len(),
        v["frame_ms"]["p50"].as_f64().unwrap(),
        v["frame_ms"]["p95"].as_f64().unwrap(),
        v["frame_ms"]["max"].as_f64().unwrap(),
        v["steps_per_frame"]["p50"],
        v["steps_per_frame"]["max"],
        run.off_cap(),
        run.f_target_switches(),
        run.sim_time,
        run.life_wall_s(),
        run.met
    );
}

/// Every frame is a Max frame at 30 a second, and none plans other than its N_max.
fn graded(run: &Run) {
    assert!(run.records.iter().all(|r| r.at_max && r.f_target == 30), "Max aims at 30 a second, every frame");
    assert_eq!(run.off_cap(), 0, "at Max a frame planned other than its N_max");
}

/// The adversarial case: a bench on the 5090 (or any card but the Quadro) is refused, not read as the mid-range card's figures.
#[test]
fn refuses_every_adapter_but_the_quadro() {
    assert_eq!(adapter_query(None).as_deref(), Ok(QUADRO));
    assert_eq!(adapter_query(Some("  ")).as_deref(), Ok(QUADRO));
    assert!(adapter_query(Some("quadro")).is_err(), "a part of the name is not the card");
    for other in ["RTX 5090", "NVIDIA GeForce RTX 5090", "RTX 4090", "RTX 4080", "llvmpipe", "Intel Arc", "x"] {
        let e = adapter_query(Some(other)).expect_err(other);
        assert!(e.contains("Quadro RTX 4000 only") && e.contains(other), "{e}");
        assert!(quadro_only(other).is_err(), "{other}");
    }
    let mut a = args("refused");
    a.frames = Some(2);
    a.adapter = "RTX 5090".into();
    assert!(std::panic::catch_unwind(|| run(&a)).is_err(), "a run on the RTX 5090 was not refused");
    assert_eq!(query(), QUADRO);
}

/// The first `FRAMES` frames of a life at Max: each plans exactly N_max, the slow-down off — the controller's exact claim in
/// seconds; the plant `max-half` (Max plans ⌊N_max / 2⌋) goes red here.
#[test]
fn max_plans_exactly_n_max() {
    let mut a = args("frames");
    a.frames = Some(FRAMES);
    let run = run(&a);
    assert_eq!(run.records.len() as u64, FRAMES, "the frames asked");
    report(&run, "rung=max from=drop frames_only");
    graded(&run);
    assert!(run.records.iter().any(|r| r.n_max > 1), "a cost was read: N_max rose above 1 inside {FRAMES} frames");
}

/// The whole life at Max, from the drop to `stage:white_dwarf` (§5.3): every frame exactly its N_max; `life_wall_s` and the mean
/// speed printed and reported, never bounded.
#[test]
fn the_life_at_max() {
    let mut a = args("life");
    a.until = Some(Until::parse("stage:white_dwarf").unwrap());
    let run = run(&a);
    report(&run, "rung=max from=drop until=stage:white_dwarf");
    graded(&run);
    assert!(run.met, "the life did not reach stage:white_dwarf inside {DEFAULT_MAX_STEPS} steps: {}", run.json());
}
