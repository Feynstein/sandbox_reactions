//! M0-T109 — the bench (contract §3.3's `bench`, §1.8, §5.3's G-FPS and G-TOP): §1.8's frame loop with every frame drawn
//! offscreen, DIR/bench.json, `life_wall_s` and `off_cap` ([M0-TJ2]).
//!
//! The runs are on a 104 × 64 world with a hot hydrogen disk the flow and the heat keep changing (`frames.rs`' scene, the
//! slow-down off): a short bench is a mechanism check, never a speed — no number here is graded against a card (§1.8.6), and
//! the physics adapter is the test's, not the Quadro's (R12). Hand-made frame lists grade the formulas (`NOT PROVEN
//! (synthetic)` past them: G-FPS and G-TOP's own runs are the ⏱ scopes `fps` and `top_speed`). The adversarial case is the
//! drawing: the last frame's image, read back, must be the disk's glow — a bench that skips the drawing reads fast frames
//! the window never gets, and leaves the image black.

use super::device;
use sr_engine::bench::{self, Args, FrameRec, Run};
use sr_engine::headless::capturing;
use std::path::{Path, PathBuf};

const W: usize = 104;
const H: usize = 64;
const CX: usize = 52;
const CY: usize = 32;
const RADIUS: usize = 22;

fn scene_text() -> String {
    format!(
        r#"{{"version": 1,
 "world": {{"width": {W}, "height": {H}, "edge": "leave"}},
 "slowdown": false,
 "switches": {{"gravity": false, "hydro": true, "heat": true, "reactions": false, "neutrinos": false, "sinks": false}},
 "objects": [
   {{"kind": "disk", "x": {CX}, "y": {CY}, "a": {RADIUS}, "sigma_c": 1.0, "t": 12.0, "composition": {{"H": 1.0}}, "v": [0, 0]}}
 ]}}"#
    )
}

/// A fresh folder for a case, with the scene in it.
fn folder(name: &str) -> (PathBuf, PathBuf) {
    let dir = std::env::temp_dir().join(format!("sr-bench-{}-{name}", std::process::id()));
    let _ = std::fs::remove_dir_all(&dir);
    std::fs::create_dir_all(&dir).unwrap();
    let scene = dir.join("scene.json");
    std::fs::write(&scene, scene_text()).unwrap();
    (dir, scene)
}

/// The adapter the test runs on, by name (printed as `SR-ADAPTER …` by `device()`).
fn adapter() -> String {
    device().info.name
}

fn argv(scene: &Path, out: &Path, adapter: &str, tail: &[&str]) -> Vec<String> {
    let mut a: Vec<String> =
        ["--scene", scene.to_str().unwrap(), "--out", out.to_str().unwrap(), "--adapter", adapter].map(String::from).to_vec();
    a.extend(tail.iter().map(|s| s.to_string()));
    a
}

/// The bench in process, its frame list and all.
fn execute(name: &str, tail: &[&str]) -> Run {
    let (dir, scene) = folder(name);
    let args = bench::parse_args(&argv(&scene, &dir.join("out"), &adapter(), tail)).unwrap_or_else(|e| panic!("{tail:?}: {e}"));
    bench::execute(&args).unwrap_or_else(|f| panic!("bench {tail:?}: exit {} {}", f.code, f.line))
}

fn rec(frame_ms: f64, steps: u32, n_max: u32, f_target: u32) -> FrameRec {
    FrameRec { frame_ms, steps, n_max, f_target, at_max: f_target == 30 }
}

fn made(records: Vec<FrameRec>) -> Run {
    Run { adapter: "x".into(), rung: "1".into(), records, sim_time: 0.0, condition: "frames:4".into(), met: true, image: None, events: Vec::new(), objects: Vec::new() }
}

fn keys(v: &serde_json::Value) -> Vec<String> {
    let mut k: Vec<String> = v.as_object().unwrap_or_else(|| panic!("not an object: {v}")).keys().cloned().collect();
    k.sort();
    k
}

/// §3.3's bench.json, written by the command itself (`bench::run`, the function the binary forwards to): every key, the frame
/// count, the adapter and rung named, the stdout lines.
#[test]
fn writes_bench_json_with_every_key() {
    let name = adapter();
    let (dir, scene) = folder("keys");
    let out = dir.join("out");
    let (code, lines) = capturing(false, || bench::run(&argv(&scene, &out, &name, &["--rung", "1", "--frames", "12"])));
    assert_eq!(code, 0, "{lines:?}");
    assert!(lines.first().is_some_and(|l| l.starts_with("SR-ADAPTER ")), "the first line names the adapter: {lines:?}");
    assert!(lines.last().is_some_and(|l| l.starts_with("SR-BENCH DONE frames=12 ")), "the last line: {lines:?}");
    let text = std::fs::read_to_string(out.join("bench.json")).expect("bench.json");
    let v: serde_json::Value = serde_json::from_str(&text).unwrap();
    assert_eq!(
        keys(&v),
        ["adapter", "f_target_switches", "frame_ms", "frames", "life_wall_s", "off_cap", "rung", "sim_time", "steps_per_frame", "until"]
    );
    assert_eq!(keys(&v["frame_ms"]), ["max", "p50", "p95"]);
    assert_eq!(keys(&v["steps_per_frame"]), ["max", "p50"]);
    assert_eq!(keys(&v["until"]), ["condition", "met"]);
    assert_eq!(v["frames"], 12, "the frame count asked");
    assert_eq!(v["adapter"], name.as_str());
    assert_eq!(v["rung"], "1");
    assert_eq!(v["until"]["condition"], "frames:12");
    assert_eq!(v["until"]["met"], true);
    assert!(v["sim_time"].as_f64().unwrap() > 0.0, "the frames advanced the world: {v}");
    let (p50, p95, max) = (v["frame_ms"]["p50"].as_f64().unwrap(), v["frame_ms"]["p95"].as_f64().unwrap(), v["frame_ms"]["max"].as_f64().unwrap());
    assert!(0.0 < p50 && p50 <= p95 && p95 <= max, "frame_ms {p50} ≤ {p95} ≤ {max}");
    let (s50, smax) = (v["steps_per_frame"]["p50"].as_u64().unwrap(), v["steps_per_frame"]["max"].as_u64().unwrap());
    assert!(s50 <= smax, "steps_per_frame {s50} ≤ {smax}");
}

/// `life_wall_s` = Σ max(frame_ms, 1000 / f_target) / 1000 and the percentiles, recomputed here from the frame list of a real
/// run (a different spelling of the formula: the sums by the test's own loop, the ranks by the sorted list's index); then on
/// a hand-made list with known answers, a frame under its frame time clamped up to it and one over left alone.
#[test]
fn life_wall_s_follows_its_formula_from_the_frame_list() {
    let run = execute("wall", &["--rung", "3", "--frames", "20"]);
    assert_eq!(run.records.len(), 20);
    let mut wall = 0.0;
    for r in &run.records {
        assert!(r.frame_ms > 0.0 && r.f_target == 60, "{r:?}");
        let floor = 1000.0 / 60.0;
        wall += (if r.frame_ms > floor { r.frame_ms } else { floor }) / 1000.0;
    }
    let v = run.json();
    let got = v["life_wall_s"].as_f64().unwrap();
    assert!((got - wall).abs() < 1e-9, "life_wall_s {got} against the frame list's {wall}");
    assert!(got >= 20.0 / 60.0 - 1e-9, "20 frames at 60 a second take at least 1/3 s, got {got}");
    let mut ms: Vec<f64> = run.records.iter().map(|r| r.frame_ms).collect();
    ms.sort_by(|a, b| a.partial_cmp(b).unwrap());
    assert_eq!(v["frame_ms"]["p50"].as_f64().unwrap(), ms[9], "the 10th of 20");
    assert_eq!(v["frame_ms"]["p95"].as_f64().unwrap(), ms[18], "the 19th of 20");
    assert_eq!(v["frame_ms"]["max"].as_f64().unwrap(), ms[19]);

    // NOT PROVEN (synthetic) past the formula: a hand-made list.
    let list = made(vec![rec(10.0, 5, 9, 60), rec(20.0, 5, 9, 60), rec(40.0, 5, 9, 60), rec(5.0, 5, 9, 60)]);
    let v = list.json();
    let expected = (1000.0 / 60.0 + 20.0 + 40.0 + 1000.0 / 60.0) / 1000.0;
    assert!((v["life_wall_s"].as_f64().unwrap() - expected).abs() < 1e-12, "{v}");
    assert_eq!((v["frame_ms"]["p50"].as_f64(), v["frame_ms"]["p95"].as_f64(), v["frame_ms"]["max"].as_f64()), (Some(10.0), Some(40.0), Some(40.0)));
    // At 30 a second the floor is 33.3 ms: a 20 ms frame counts as 33.3.
    let at_max = made(vec![rec(20.0, 7, 7, 30), rec(50.0, 7, 7, 30)]);
    assert!((at_max.life_wall_s() - (1000.0 / 30.0 + 50.0) / 1000.0).abs() < 1e-12);
}

/// `f_target_switches` counts the frames whose rate differs from the frame before's; a run that stays at one rate counts 0.
#[test]
fn the_switch_is_counted() {
    // NOT PROVEN (synthetic): the Max → numbered slow-down at an event needs a star's life, G-TOP's.
    assert_eq!(made(vec![]).f_target_switches(), 0);
    assert_eq!(made(vec![rec(1.0, 1, 1, 60), rec(1.0, 1, 1, 60)]).f_target_switches(), 0);
    assert_eq!(made(vec![rec(1.0, 1, 1, 30), rec(1.0, 1, 1, 30), rec(1.0, 1, 1, 60)]).f_target_switches(), 1);
    let list = made(vec![rec(1.0, 1, 1, 60), rec(1.0, 1, 1, 30), rec(1.0, 1, 1, 30), rec(1.0, 1, 1, 60), rec(1.0, 1, 1, 60)]);
    assert_eq!(list.f_target_switches(), 2);
    assert_eq!(list.json()["f_target_switches"], 2);
    // Real runs at one rate: 60 a second at a numbered rung, 30 at Max, no switch.
    let numbered = execute("sw-num", &["--rung", "1", "--frames", "10"]);
    assert!(numbered.records.iter().all(|r| r.f_target == 60), "{:?}", numbered.records);
    assert_eq!(numbered.f_target_switches(), 0);
    let max = execute("sw-max", &["--rung", "max", "--slowdown", "off", "--frames", "10"]);
    assert!(max.records.iter().all(|r| r.f_target == 30 && r.at_max), "{:?}", max.records);
    assert_eq!(max.f_target_switches(), 0);
    assert_eq!(max.json()["rung"], "max");
}

/// `off_cap` [M0-TJ2]: 0 at a numbered rung (no frame plans more than its N_max) and at Max (every frame plans exactly its
/// N_max); the count itself graded on hand-made lists, in both directions at Max.
#[test]
fn off_cap_is_zero_at_a_numbered_rung_and_at_max() {
    for rung in ["1", "10"] {
        let run = execute(&format!("cap-{rung}"), &["--rung", rung, "--frames", "30"]);
        assert!(run.records.iter().all(|r| !r.at_max && r.steps <= r.n_max), "×{rung}: {:?}", run.records);
        assert_eq!(run.off_cap(), 0, "×{rung}");
        assert_eq!(run.json()["off_cap"], 0);
    }
    let run = execute("cap-max", &["--rung", "max", "--slowdown", "off", "--frames", "20"]);
    assert!(run.records.iter().all(|r| r.at_max && r.steps == r.n_max), "Max plans N_max in every frame: {:?}", run.records);
    assert!(run.records.iter().any(|r| r.n_max > 1), "N_max read the cost of a step: {:?}", run.records);
    assert_eq!(run.off_cap(), 0);
    assert_eq!(run.json()["off_cap"], 0);

    // NOT PROVEN (synthetic): the counter on lists where a frame is off its cap.
    let numbered = made(vec![rec(5.0, 3, 4, 60), rec(5.0, 5, 4, 60), rec(5.0, 4, 4, 60), rec(5.0, 9, 4, 60)]);
    assert_eq!(numbered.off_cap(), 2, "over the cap counts, at it or under does not");
    let at_max = made(vec![rec(5.0, 4, 4, 30), rec(5.0, 3, 4, 30), rec(5.0, 5, 4, 30)]);
    assert_eq!(at_max.off_cap(), 2, "at Max both a short and a long frame differ from N_max");
    assert_eq!(at_max.json()["off_cap"], 2);
}

/// The adversarial case: every frame is drawn. The last frame's image, read back after the loop, is the disk's Glow — not black,
/// the centre brighter than the empty corner — and the frames cost something. A bench that skips the drawing leaves the image
/// at the texture's zeros.
#[test]
fn frame_cost_includes_the_drawing() {
    let run = execute("drawn", &["--rung", "1", "--frames", "10"]);
    let (w, h, pixels) = run.image.clone().expect("the last frame's image");
    assert_eq!((w as usize, h as usize), (W, H));
    assert_eq!(pixels.len(), W * H * 4);
    let sum = |x: usize, y: usize| -> u32 {
        let at = (y * W + x) * 4;
        pixels[at..at + 3].iter().map(|&c| u32::from(c)).sum()
    };
    let centre: u32 = (CY - 2..=CY + 2).flat_map(|y| (CX - 2..=CX + 2).map(move |x| (x, y))).map(|(x, y)| sum(x, y)).sum();
    let corner: u32 = (0..5).flat_map(|y| (0..5).map(move |x| (x, y))).map(|(x, y)| sum(x, y)).sum();
    assert!(pixels.iter().any(|&c| c != 0), "the image is all black: the frames were not drawn");
    assert!(centre > corner, "the Glow of the disk is brighter at its centre ({centre}) than in the empty corner ({corner})");
    assert!(run.records.iter().all(|r| r.frame_ms > 0.0), "{:?}", run.records);
}

/// Bad arguments are exit 4 before any card is opened: no adapter, both or neither of `--frames` and `--until`, a rung off the
/// ladder (the message names the rungs), an unknown flag, `--slowdown` neither on nor off.
#[test]
fn bad_arguments_are_exit_4() {
    let (dir, scene) = folder("args");
    let base = |tail: &[&str]| -> Vec<String> {
        let mut a: Vec<String> = ["--scene", scene.to_str().unwrap(), "--out", dir.join("out").to_str().unwrap()].map(String::from).to_vec();
        a.extend(tail.iter().map(|s| s.to_string()));
        a
    };
    let refused = |tail: &[&str]| {
        let (code, lines) = capturing(false, || bench::run(&base(tail)));
        assert_eq!(code, 4, "{tail:?}: {lines:?}");
        assert!(lines.iter().any(|l| l.starts_with("SR-ERROR")), "{tail:?}: {lines:?}");
        assert!(!lines.iter().any(|l| l.starts_with("SR-ADAPTER")), "no card opened for {tail:?}: {lines:?}");
        lines.join("\n")
    };
    refused(&["--rung", "1", "--frames", "5"]); // no --adapter
    refused(&["--rung", "1", "--adapter", "x"]); // neither --frames nor --until
    refused(&["--rung", "1", "--adapter", "x", "--frames", "5", "--until", "ending"]);
    refused(&["--adapter", "x", "--frames", "5"]); // no --rung
    refused(&["--rung", "1", "--adapter", "x", "--frames", "0"]);
    refused(&["--rung", "1", "--adapter", "x", "--frames", "5", "--slowdown", "maybe"]);
    refused(&["--rung", "1", "--adapter", "x", "--frames", "5", "--bogus"]);
    let name = adapter();
    let text = refused(&["--rung", "7", "--adapter", &name, "--frames", "5"]);
    assert!(text.contains("0.1") && text.contains("max"), "the refusal names the rungs: {text}");
    let args = Args {
        scene: "preset:sun".into(),
        rung: "max".into(),
        frames: Some(3),
        until: None,
        adapter: "a".into(),
        slowdown: Some(false),
        load_dump: None,
        out: "o".into(),
        max_steps: sr_engine::headless::DEFAULT_MAX_STEPS,
    };
    let parsed = bench::parse_args(&["--scene=preset:sun", "--rung=max", "--frames=3", "--adapter=a", "--slowdown=off", "--out=o"].map(String::from)).unwrap();
    assert_eq!(parsed, args);
}

/// `--until` ends the run on its condition (met, exit 0, the sim time reached) and a run that cannot reach it inside
/// `--max-steps` is unmet, exit 2, its bench.json still written with `met` false.
#[test]
fn until_stops_on_its_condition_or_runs_out() {
    let name = adapter();
    let (dir, scene) = folder("until");
    let (out, out2) = (dir.join("met"), dir.join("unmet"));
    let (code, lines) = capturing(false, || bench::run(&argv(&scene, &out, &name, &["--rung", "3", "--until", "sim_time:0.2"])));
    assert_eq!(code, 0, "{lines:?}");
    assert!(lines.last().is_some_and(|l| l.ends_with("until=met")), "{lines:?}");
    let v: serde_json::Value = serde_json::from_str(&std::fs::read_to_string(out.join("bench.json")).unwrap()).unwrap();
    assert_eq!(v["until"]["met"], true);
    assert_eq!(v["until"]["condition"], "sim_time:0.2");
    assert!(v["sim_time"].as_f64().unwrap() >= 0.2, "{v}");
    assert!(v["frames"].as_u64().unwrap() >= 2, "{v}");
    let (code, lines) =
        capturing(false, || bench::run(&argv(&scene, &out2, &name, &["--rung", "3", "--until", "sim_time:1000", "--max-steps", "40"])));
    assert_eq!(code, 2, "{lines:?}");
    assert!(lines.last().is_some_and(|l| l.ends_with("until=unmet")), "{lines:?}");
    let v: serde_json::Value = serde_json::from_str(&std::fs::read_to_string(out2.join("bench.json")).unwrap()).unwrap();
    assert_eq!(v["until"]["met"], false);
    assert!(v["sim_time"].as_f64().unwrap() < 1000.0);
}
