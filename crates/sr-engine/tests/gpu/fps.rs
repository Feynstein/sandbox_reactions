//! M0-T112 — G-FPS, the frame rate (contract §5.3, §1.8.3, §1.8.6; [M0-TJ2]): `bench` on the Quadro RTX 4000 (the mid-range
//! card, an RTX 2070 by its chip), the Sun-like preset — from a mid-main-sequence dump, 600 frames at each numbered rung, and
//! the whole life at Max.
//!
//! Exact: no frame plans more steps than its N_max (bench.json's `off_cap` = 0; at Max every frame plans exactly its N_max).
//! Reported, never graded [M0-TJ2: "we do not block anything on performance"]: p50, p95 and the slowest frame, printed as
//! `SR-FPS …` beside the targets — p95 ≤ 16.7 ms at a numbered rung, ≤ 33.3 ms at Max, the slowest ≤ 50 ms. A frame over its
//! target is a line in the log, never a failed case and never a D.
//!
//! The card is the test's own: `SR_TEST_ADAPTER` unset opens "Quadro RTX 4000"; set to anything else, the run is refused (the
//! adversarial case: a bench on the 5090 passing for the mid-range card). The numbered rungs run with the slow-down off so the
//! rung holds for its 600 frames (a fresh watch over a burning dump would book an ignition and drop the clock to ×1); the
//! life runs with it off too, the one rung Max for the whole life (G-TOP's reading of "the whole life at Max").

use sr_engine::bench::{self, Args, Run};
use sr_engine::headless::DEFAULT_MAX_STEPS;
use sr_engine::watch::Until;
use std::path::PathBuf;

/// The card the frame figures are read on (§5.3).
const QUADRO: &str = "Quadro RTX 4000";
/// Frames at each numbered rung.
const FRAMES: u64 = 600;
/// The targets the figures are printed beside (§5.3): a numbered rung's p95, Max's p95, the slowest frame.
const P95_NUMBERED_MS: f64 = 16.7;
const P95_MAX_MS: f64 = 33.3;
const SLOWEST_MS: f64 = 50.0;
/// The mid-main-sequence dump: the Sun-like preset at step 68,417, t 780.006, X_H,c 0.4165, made on the physics hash the
/// calibration holds (M0-T124's life, copied from build/m0-t124/life/dumps/s_68417.* — see tasks/M0-T112.md § The dump).
const DUMP: &str = "m0-t112_sun_mid_ms_s68417.bin";
const DUMP_SIM_TIME: f64 = 780.0;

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
        Err(format!("G-FPS is read on the {QUADRO} only (§5.3, R12, R21): {name:?} refused"))
    }
}

fn query() -> String {
    adapter_query(std::env::var("SR_TEST_ADAPTER").ok().as_deref()).unwrap_or_else(|e| panic!("{e}"))
}

/// The dump, with its observers' file beside it; refused when it is not of the physics the build holds (a star of an older
/// physics is not the Sun-like the game runs).
fn dump() -> PathBuf {
    let home = std::env::var("HOME").unwrap_or_else(|_| panic!("NOT RUN (HOME unset: the dump lives under ~/.cache/sandbox-reactions/dumps)"));
    let bin = PathBuf::from(home).join(".cache/sandbox-reactions/dumps").join(DUMP);
    let observers = bin.with_extension("observers.json");
    let text = std::fs::read_to_string(&observers).unwrap_or_else(|e| {
        panic!("NOT RUN (the mid-main-sequence dump is missing: {}: {e}; re-make it by lives.md's C4a, tasks/M0-T112.md § The dump)", observers.display())
    });
    let held: serde_json::Value = serde_json::from_str(&text).unwrap_or_else(|e| panic!("{}: {e}", observers.display()));
    let cal = sr_physics::calibration::resolve(sr_physics::calibration::EMBEDDED, true).ok().flatten().expect("the embedded calibration");
    assert_eq!(
        held["physics_hash"].as_str(),
        Some(cal.physics_hash.as_str()),
        "the dump is of another physics than this build's: re-make it (tasks/M0-T112.md § The dump)"
    );
    assert!(bin.is_file(), "the dump {} is missing", bin.display());
    bin
}

fn out_dir(name: &str) -> PathBuf {
    let dir = std::env::temp_dir().join(format!("sr-fps-{}-{name}", std::process::id()));
    let _ = std::fs::remove_dir_all(&dir);
    dir
}

fn args(rung: &str, name: &str) -> Args {
    Args {
        scene: "preset:sun".into(),
        rung: rung.into(),
        frames: None,
        until: None,
        adapter: query(),
        slowdown: Some(false),
        load_dump: None,
        out: out_dir(name),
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

/// One line of figures beside the targets: reported, never graded (§1.8.6).
fn report(run: &Run, target_p95: f64, what: &str) {
    let v = run.json();
    let (p50, p95, max) = (v["frame_ms"]["p50"].as_f64().unwrap(), v["frame_ms"]["p95"].as_f64().unwrap(), v["frame_ms"]["max"].as_f64().unwrap());
    let verdict = |x: f64, t: f64| if x <= t { "within" } else { "over" };
    println!(
        "SR-FPS adapter={:?} {what} frames={} frame_ms p50={p50:.2} p95={p95:.2} max={max:.2} | p95 {} {target_p95} ms, slowest {} {SLOWEST_MS} ms | steps_per_frame p50={} max={} | off_cap={} f_target_switches={} sim_time={:.3} life_wall_s={:.3}",
        run.adapter,
        run.records.len(),
        verdict(p95, target_p95),
        verdict(max, SLOWEST_MS),
        v["steps_per_frame"]["p50"],
        v["steps_per_frame"]["max"],
        run.off_cap(),
        run.f_target_switches(),
        run.sim_time,
        run.life_wall_s()
    );
}

/// `FRAMES` frames of the Sun-like from the mid-main-sequence dump at the numbered rung `label`: no frame off its cap.
fn numbered(label: &str) {
    let mut a = args(label, &format!("r{label}"));
    a.frames = Some(FRAMES);
    a.load_dump = Some(dump());
    let run = run(&a);
    assert_eq!(run.records.len() as u64, FRAMES, "the frames asked");
    assert!(run.records.iter().all(|r| !r.at_max && r.f_target == 60), "a numbered rung aims at 60 a second: {:?}", &run.records[..3]);
    assert!(run.sim_time > DUMP_SIM_TIME, "the frames advanced the star from the dump's t {DUMP_SIM_TIME}: {}", run.sim_time);
    report(&run, P95_NUMBERED_MS, &format!("rung={label} from=mid_main_sequence"));
    assert_eq!(run.off_cap(), 0, "×{label}: a frame planned more steps than its N_max");
}

/// The adversarial case: a bench on the 5090 (or any card but the Quadro) is refused, not read as the mid-range card's figures.
#[test]
fn refuses_every_adapter_but_the_quadro() {
    assert_eq!(adapter_query(None).as_deref(), Ok(QUADRO));
    assert_eq!(adapter_query(Some("  ")).as_deref(), Ok(QUADRO));
    assert_eq!(adapter_query(Some("Quadro RTX 4000")).as_deref(), Ok("Quadro RTX 4000"));
    assert!(adapter_query(Some("quadro")).is_err(), "a part of the name is not the card");
    for other in ["RTX 5090", "NVIDIA GeForce RTX 5090", "RTX 4090", "RTX 4080", "llvmpipe", "Intel Arc", "x"] {
        let e = adapter_query(Some(other)).expect_err(other);
        assert!(e.contains("Quadro RTX 4000 only") && e.contains(other), "{e}");
        assert!(quadro_only(other).is_err(), "{other}");
    }
    assert!(quadro_only("Quadro RTX 4000").is_ok());
    // The run itself grades both the query and the adapter it reports: a bench asked for the 5090 never opens a card.
    let mut a = args("1", "refused");
    a.frames = Some(2);
    a.adapter = "RTX 5090".into();
    let refused = std::panic::catch_unwind(|| run(&a));
    assert!(refused.is_err(), "a run on the RTX 5090 was not refused");
    // And this test's own card is the Quadro: the one the other cases open.
    assert_eq!(query(), QUADRO);
}

macro_rules! rungs {
    ($($name:ident: $label:literal),* $(,)?) => {
        $(
            #[test]
            fn $name() {
                numbered($label);
            }
        )*
    };
}

// The numbered rungs under today's calibration (TOP 180: the ladder's values up to it, §1.8.2); a rung off the ladder is
// refused by the bench (exit 4), so a calibration that moves TOP fails here by name.
rungs! {
    rung_0_1: "0.1",
    rung_0_3: "0.3",
    rung_1: "1",
    rung_3: "3",
    rung_10: "10",
    rung_30: "30",
    rung_100: "100",
}

/// The whole life at Max, from the drop to `stage:white_dwarf` (§5.3: "the whole life at Max"): every frame plans exactly its
/// N_max (the one exact number), the figures printed beside 33.3 ms and 50 ms. A frame over its target is reported.
#[test]
fn the_whole_life_at_max() {
    let mut a = args("max", "life");
    a.until = Some(Until::parse("stage:white_dwarf").unwrap());
    let run = run(&a);
    let v = run.json();
    let speed = run.sim_time / run.life_wall_s();
    report(&run, P95_MAX_MS, "rung=max from=drop until=stage:white_dwarf");
    println!(
        "SR-FPS adapter={:?} life frames={} life_wall_s={:.1} sim_time={:.1} mean_speed={speed:.2} met={}",
        run.adapter,
        run.records.len(),
        run.life_wall_s(),
        run.sim_time,
        run.met
    );
    assert!(run.records.iter().all(|r| r.at_max && r.f_target == 30), "Max aims at 30 a second");
    assert!(run.met, "the life did not reach stage:white_dwarf inside {DEFAULT_MAX_STEPS} steps: {v}");
    assert_eq!(run.off_cap(), 0, "at Max a frame planned other than its N_max");
}
