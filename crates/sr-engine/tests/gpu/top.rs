//! M0-T113 — G-TOP, the top speed, as fast as the card goes (contract §5.3, §1.8.2–§1.8.4, §1.8.6; [M0-TJ2]): `bench` on any
//! hardware card of the project's boxes (R21; M0-D241 — the Quadro RTX 4000 was the one card before), the Sun-like preset at Max with the slow-down off, from the drop until `stage:white_dwarf`.
//!
//! Exact: every Max frame plans exactly its N_max steps at f_target 30 (bench.json's `off_cap` = 0). A Max that keeps a
//! numbered rung's arithmetic (sim time owed) plans fewer steps than the frame budget holds; a life run with the slow-down on
//! drops to ×1 at ignition and never measures Max — both are what this scope grades.
//! Reported, never bounded [M0-TJ2: "we do not block anything on performance"]: `life_wall_s` and the mean speed
//! (sim_time ÷ life_wall_s), printed as `SR-TOP …`. A slow life is a line in the log, never a failed case and never a D.
//!
//! The card is named in the figures: `SR_TEST_ADAPTER` names any hardware card, unset opens wgpu's own pick; a software
//! rasteriser (llvmpipe, SwiftShader) is refused.
//! Cases: `max_plans_exactly_n_max` (60 frames from the drop — the short arm the plant `max-half` turns red in seconds),
//! `the_life_at_max` (the whole life, over 10 minutes: the lead's run, R9) and `refuses_a_software_adapter`.
//! A life counts once its white dwarf follows a stage past main_sequence (M0-D242): the Sun-like at rest after its flash, ignited by
//! a frame that straddled the flash, met `stage:white_dwarf` at t 7.6 under load before §0.5 [M0-D242]'s row; the plant
//! `white-dwarf-at-the-drop` ends the life on the cold cloud at the drop, and only this check reads it red.

use sr_engine::bench::{self, Args, Run};
use sr_engine::headless::DEFAULT_MAX_STEPS;
use sr_engine::watch::Until;

/// The software rasterisers no timing run is read on (R21): a frame time there is the CPU's, never a card's.
const SOFTWARE: [&str; 2] = ["llvmpipe", "swiftshader"];
/// Frames of the short case.
const FRAMES: u64 = 60;

/// The adapter query a run takes from `SR_TEST_ADAPTER` (`env`): a name substring of any hardware card of the project's boxes
/// (R21); unset or blank is wgpu's own pick (`pick`, the card its high-performance request names). A software rasteriser —
/// asked for, or picked — is refused.
fn adapter_query(env: Option<&str>, pick: impl FnOnce() -> String) -> Result<String, String> {
    let q = match env.map(str::trim).filter(|s| !s.is_empty()) {
        Some(q) => q.to_string(),
        None => pick(),
    };
    hardware_only(&q).map(|()| q)
}

/// `name` is not a software rasteriser (a query or the adapter's reported name), or the run is refused.
fn hardware_only(name: &str) -> Result<(), String> {
    let low = name.to_ascii_lowercase();
    match SOFTWARE.iter().find(|s| low.contains(*s)) {
        None => Ok(()),
        Some(_) => Err(format!("G-TOP is read on a hardware card only (§5.3, R21): {name:?} is a software rasteriser, refused")),
    }
}

/// The name of the adapter wgpu's own high-performance request picks (no device opened).
fn wgpu_pick() -> String {
    let instance = sr_engine::gpu::headless_instance();
    let options = wgpu::RequestAdapterOptions { power_preference: wgpu::PowerPreference::HighPerformance, ..Default::default() };
    let adapter = pollster::block_on(instance.request_adapter(&options)).unwrap_or_else(|e| panic!("no adapter to open: {e}"));
    adapter.get_info().name
}

fn query() -> String {
    adapter_query(std::env::var("SR_TEST_ADAPTER").ok().as_deref(), wgpu_pick).unwrap_or_else(|e| panic!("{e}"))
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

/// The stages past main_sequence (§1.9.3's burning ladder, then iron_core): the Sun-like's white dwarf follows one of them.
const PAST_MAIN_SEQUENCE: [&str; 8] = ["h_shell", "he_core", "he_shell", "c_burn", "ne_burn", "o_burn", "si_burn", "iron_core"];

/// The shown-stage trail of the object the run met `stage:white_dwarf` on, `(stage, from_step, sim_time)` (bench's `Run::objects`).
fn white_dwarf_trail(run: &Run) -> Vec<(String, u64, f64)> {
    let dwarf = run.objects.iter().find(|o| o["stage"] == "white_dwarf");
    let trail = dwarf.and_then(|o| o["stages"].as_array()).cloned().unwrap_or_default();
    trail.iter().map(|s| (s["stage"].as_str().unwrap_or("").to_string(), s["from_step"].as_u64().unwrap_or(0), s["sim_time"].as_f64().unwrap_or(f64::NAN))).collect()
}

/// A life, not a transient (M0-D242): the white dwarf the run met follows a stage past main_sequence — the Sun-like ending at
/// t 7.6 on the post-flash rest, its hydrogen unburnt, met `stage:white_dwarf` under load and read GO before.
fn assert_a_life(run: &Run) {
    let trail = white_dwarf_trail(run);
    let short: Vec<String> = trail.iter().map(|(s, step, t)| format!("{s}@{step}/t{t:.3}")).collect();
    println!("SR-TOP life trail={}", short.join(","));
    let dwarf_at = trail.iter().position(|(s, _, _)| s == "white_dwarf");
    let past = dwarf_at.is_some_and(|i| trail[..i].iter().any(|(s, _, _)| PAST_MAIN_SEQUENCE.contains(&s.as_str())));
    assert!(past, "the white dwarf at sim_time {:.3} follows no stage past main_sequence — no life (M0-D242): {}", run.sim_time, short.join(","));
}

/// The run, on the card the query opens: the adapter it reports is graded after the run too (a query that matched a software adapter is refused).
fn run(args: &Args) -> Run {
    hardware_only(&args.adapter).unwrap_or_else(|e| panic!("{e}"));
    let run = bench::execute(args).unwrap_or_else(|f| panic!("bench rung {}: exit {} {}", args.rung, f.code, f.line));
    hardware_only(&run.adapter).unwrap_or_else(|e| panic!("{e}"));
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

/// The adversarial case: a software rasteriser is refused — asked for by name, picked by wgpu, or reported by a run — and every
/// hardware card of the project's boxes is accepted, its name kept as the query; the opened card is never graded on its speed.
#[test]
fn refuses_a_software_adapter() {
    let none = || -> String { panic!("a query that names a card never asks wgpu's pick") };
    for card in ["Quadro RTX 4000", "NVIDIA GeForce RTX 5090", "RTX 4090", "RTX 3060", "RTX 4080 Laptop", "Intel Arc", "quadro", "x"] {
        assert_eq!(adapter_query(Some(card), none).as_deref(), Ok(card), "{card}");
        assert!(hardware_only(card).is_ok(), "{card}");
    }
    for soft in ["llvmpipe", "llvmpipe (LLVM 19.1.1, 256 bits)", "LLVMPIPE", "SwiftShader Device (Subzero)", "swiftshader"] {
        let e = adapter_query(Some(soft), none).expect_err(soft);
        assert!(e.contains("software rasteriser") && e.contains(soft), "{e}");
        assert!(hardware_only(soft).is_err(), "{soft}");
    }
    // Unset or blank opens wgpu's own pick, hardware or refused like any other name.
    for blank in [None, Some(""), Some("  ")] {
        assert_eq!(adapter_query(blank, || "RTX 4090".into()).as_deref(), Ok("RTX 4090"));
        assert!(adapter_query(blank, || "llvmpipe (LLVM 19.1.1, 256 bits)".into()).is_err(), "a picked software adapter is refused");
    }
    // The run itself grades the query before any card opens: a bench asked for llvmpipe is refused, with the reason.
    let mut a = args("refused");
    a.frames = Some(2);
    a.adapter = "llvmpipe".into();
    let refused = std::panic::catch_unwind(|| run(&a)).expect_err("a run on llvmpipe was not refused");
    let said = refused.downcast_ref::<String>().cloned().unwrap_or_default();
    assert!(said.contains("software rasteriser"), "refused for another reason: {said}");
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
    assert_a_life(&run);
}
