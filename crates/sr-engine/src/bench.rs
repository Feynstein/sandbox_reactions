//! `sandbox-reactions bench` (m0_contrat.md §3.3, §1.8, §5.3's G-FPS and G-TOP; M0-T109): the game's frame loop with no
//! window — §1.8's `TimeControl` plans each frame, the engine runs it (`encode_frame`) and the Glow view with glow is drawn
//! offscreen into a world-sized image (the UI panels' cost is R_reserve, §1.8.3), no vsync — measured frame by frame.
//!
//! A frame here is one submission waited for: the plan, the frame's steps and its drawing, `frame_ms` the wall time from
//! planning to the report read back. That is the time one frame needs on this card; the report arrives at once, so no
//! estimate is late. The clock's `wall_s` for the next plan is the pace the window would have held — the longer of that
//! frame's cost and 1 / f_target. The slow-down's two sources (the latch's cut and the observers' events, §1.8.5) are fed to
//! the clock as the app does, once per event and object. Nothing here changes what a step computes (§1.8.7).
//!
//! `bench.json` is §3.3's; its numbers are measured and reported, never graded (§1.8.6): the one exact number is `off_cap`.
//! The percentiles are nearest-rank (⌈p · n⌉-th of the sorted list).

use std::path::PathBuf;
use std::sync::Arc;
use std::time::Instant;

use serde_json::json;
use sr_physics::calibration::{self, Calibration};
use sr_physics::registry::{Elements, Reactions};
use sr_physics::observe::Object;
use sr_physics::time::{Estimates, Event, IronCuts, Report, TimeControl};

use crate::dump::{dump_state, load_dump, Dump};
use crate::gpu::Gpu;
use crate::headless::{
    first_non_finite, non_finite_line, say, EXIT_ARGS, EXIT_DONE, EXIT_GPU, EXIT_NON_FINITE, EXIT_UNMET, DEFAULT_MAX_STEPS,
};
use crate::ledger::At;
use crate::render::{Renderer, View, IMAGE_FORMAT};
use crate::scene::Scene;
use crate::state::{Booking, SideFields, State, CHANNELS};
use crate::step::boxfit::BoxMode;
use crate::step::heat::HeatSetup;
use crate::step::latch::FramePlan;
use crate::step::nuheat::NuHeatSetup;
use crate::step::react::ReactSetup;
use crate::step::sinks::SinkSetup;
use crate::step::{EosGpu, Passes, Step, Timing};
use crate::watch::{Until, Watch};

/// What `bench` takes (§3.3). `--max-steps` is an addition (M0-T109): the steps a `--until` run may plan before it stops
/// unmet (exit 2), `headless`'s default.
#[derive(Debug, PartialEq)]
pub struct Args {
    pub scene: String,
    /// The rung's label as the ladder writes it (`0.1` … `1000`), or `max`.
    pub rung: String,
    /// `--frames N` or `--until <condition>`, one of the two.
    pub frames: Option<u64>,
    pub until: Option<Until>,
    pub adapter: String,
    /// `--slowdown on|off`; the scene's own setting when not given.
    pub slowdown: Option<bool>,
    pub load_dump: Option<PathBuf>,
    pub out: PathBuf,
    pub max_steps: u64,
}

/// An exit code and the line that says why (`SR-ERROR …`).
#[derive(Debug)]
pub struct Fail {
    pub code: i32,
    pub line: String,
}

fn bad_args(why: impl std::fmt::Display) -> Fail {
    Fail { code: EXIT_ARGS, line: format!("SR-ERROR bad arguments: {why}") }
}

/// Parses what follows `bench`: `--flag value` or `--flag=value`; `--scene`, `--rung`, `--adapter` and `--out` are needed, and
/// one of `--frames` and `--until`.
pub fn parse_args(args: &[String]) -> Result<Args, String> {
    let (mut scene, mut rung, mut frames, mut until, mut adapter, mut slowdown) = (None, None, None, None, None, None);
    let (mut load_dump, mut out, mut max_steps) = (None, None, DEFAULT_MAX_STEPS);
    let mut it = args.iter();
    while let Some(arg) = it.next() {
        let (flag, inline) = match arg.split_once('=') {
            Some((f, v)) if f.starts_with("--") => (f.to_string(), Some(v.to_string())),
            _ => (arg.clone(), None),
        };
        let mut value = || inline.clone().or_else(|| it.next().cloned()).ok_or_else(|| format!("{flag} needs a value"));
        match flag.as_str() {
            "--scene" => scene = Some(value()?),
            "--rung" => rung = Some(value()?),
            "--frames" => {
                let v = value()?;
                frames = Some(v.parse::<u64>().ok().filter(|n| *n > 0).ok_or_else(|| format!("--frames {v:?}: not a frame count"))?);
            }
            "--until" => until = Some(Until::parse(&value()?)?),
            "--adapter" => adapter = Some(value()?),
            "--slowdown" => {
                slowdown = Some(match value()?.as_str() {
                    "on" => true,
                    "off" => false,
                    v => return Err(format!("--slowdown {v:?}: on or off")),
                })
            }
            "--load-dump" => load_dump = Some(PathBuf::from(value()?)),
            "--out" => out = Some(PathBuf::from(value()?)),
            "--max-steps" => {
                let v = value()?;
                max_steps = v.parse::<u64>().ok().filter(|n| *n > 0).ok_or_else(|| format!("--max-steps {v:?}: not a step count"))?;
            }
            other => return Err(format!("unknown argument {other:?}")),
        }
    }
    let need = |v: Option<String>, flag: &str| v.ok_or_else(|| format!("{flag} is needed"));
    if frames.is_some() == until.is_some() {
        return Err("exactly one of --frames and --until is needed".to_string());
    }
    Ok(Args {
        scene: need(scene, "--scene")?,
        rung: need(rung, "--rung")?,
        frames,
        until,
        adapter: need(adapter, "--adapter")?,
        slowdown,
        load_dump,
        out: out.ok_or("--out is needed")?,
        max_steps,
    })
}

/// A frame as measured.
#[derive(Clone, Copy, Debug, PartialEq)]
pub struct FrameRec {
    /// Wall time of the frame: planned, run, drawn and read back (ms).
    pub frame_ms: f64,
    /// The steps the frame planned, and the N_max it was planned under (§1.8.3).
    pub steps: u32,
    pub n_max: u32,
    /// The frame rate it aimed at (60, or 30 at Max) and whether the rung was Max.
    pub f_target: u32,
    pub at_max: bool,
}

/// A bench run: the frames, and what it ended on.
#[derive(Debug)]
pub struct Run {
    pub adapter: String,
    pub rung: String,
    pub records: Vec<FrameRec>,
    pub sim_time: f64,
    pub condition: String,
    pub met: bool,
    /// The last frame's image as the drawing left it — RGBA8, row after row, the world's width and height — read back after the
    /// loop; the proof that the frames were drawn.
    pub image: Option<(u32, u32, Vec<u8>)>,
    /// The observers' events of the run, as DIR/events.jsonl's lines (`RunEvent::json`), and the last frame's objects, each
    /// with the stages it displayed (summary.json's `objects`, `Watch::objects_json`): which object met a `stage:` condition,
    /// and after what life (M0-D242). In memory only; bench.json is §3.3's.
    pub events: Vec<serde_json::Value>,
    pub objects: Vec<serde_json::Value>,
}

/// The ⌈p · n⌉-th of a sorted list (nearest rank); none when empty.
fn nearest_rank<T: Copy>(sorted: &[T], p: f64) -> Option<T> {
    let n = sorted.len();
    (n > 0).then(|| sorted[((p * n as f64).ceil() as usize).clamp(1, n) - 1])
}

impl Run {
    /// Σ_frames max(frame_ms, 1000 / f_target) / 1000: the wall time the run would take on screen (§3.3).
    pub fn life_wall_s(&self) -> f64 {
        self.records.iter().map(|r| r.frame_ms.max(1000.0 / f64::from(r.f_target)) / 1000.0).sum()
    }

    /// The frames whose planned steps exceeded that frame's N_max, or at Max differed from it (§3.3, [M0-TJ2]).
    pub fn off_cap(&self) -> usize {
        self.records.iter().filter(|r| if r.at_max { r.steps != r.n_max } else { r.steps > r.n_max }).count()
    }

    /// The frames whose frame rate differs from the frame before's.
    pub fn f_target_switches(&self) -> usize {
        self.records.windows(2).filter(|w| w[0].f_target != w[1].f_target).count()
    }

    /// DIR/bench.json (§3.3).
    pub fn json(&self) -> serde_json::Value {
        let mut ms: Vec<f64> = self.records.iter().map(|r| r.frame_ms).collect();
        ms.sort_by(f64::total_cmp);
        let mut steps: Vec<u32> = self.records.iter().map(|r| r.steps).collect();
        steps.sort_unstable();
        json!({
            "adapter": self.adapter,
            "rung": self.rung,
            "frames": self.records.len(),
            "f_target_switches": self.f_target_switches(),
            "frame_ms": {"p50": nearest_rank(&ms, 0.5), "p95": nearest_rank(&ms, 0.95), "max": ms.last()},
            "steps_per_frame": {"p50": nearest_rank(&steps, 0.5), "max": steps.last()},
            "off_cap": self.off_cap(),
            "sim_time": self.sim_time,
            "life_wall_s": self.life_wall_s(),
            "until": {"condition": self.condition, "met": self.met},
        })
    }
}

/// The slow-down's two sources booked once per event (the app's `Feed`, ui::banner, which this crate cannot reach): the latch's
/// cut is an iron breakup, ×0.1 (§0.5 [M0-D252]), once per star (§0.5 [M0-D265]), and the observers' events are their own.
#[derive(Default)]
struct Feed {
    fired: Vec<(u32, Event)>,
    cuts: IronCuts,
}

impl Feed {
    fn cut(&mut self, time: &mut TimeControl, objects: &[Object]) {
        if self.cuts.book(objects) {
            time.on_event(Event::IronBreakup);
        }
    }

    fn event(&mut self, time: &mut TimeControl, object: u32, kind: &str) {
        let event = match kind {
            "ignition" => Event::Ignition,
            "core_collapse" => Event::CoreCollapse,
            "supernova" => Event::Supernova,
            _ => return,
        };
        if self.fired.contains(&(object, event)) {
            return;
        }
        self.fired.push((object, event));
        time.on_event(event);
    }
}

/// Runs the command; returns the process's exit code.
pub fn run(args: &[String]) -> i32 {
    let args = match parse_args(args) {
        Ok(a) => a,
        Err(e) => {
            say(&format!("SR-ERROR bad arguments: {e}"));
            return EXIT_ARGS;
        }
    };
    match execute(&args) {
        Ok(run) => {
            let text = serde_json::to_string_pretty(&run.json()).expect("a json! value serialises");
            if let Err(e) = std::fs::create_dir_all(&args.out).and_then(|()| std::fs::write(args.out.join("bench.json"), text + "\n")) {
                say(&format!("SR-ERROR bad arguments: --out {}: {e}", args.out.display()));
                return EXIT_ARGS;
            }
            let verdict = if run.met { "met" } else { "unmet" };
            let verdict = if args.until.is_some() { verdict } else { "none" };
            say(&format!(
                "SR-BENCH DONE frames={} sim_time={:.6} life_wall_s={:.3} until={verdict}",
                run.records.len(),
                run.sim_time,
                run.life_wall_s()
            ));
            if run.met || args.until.is_none() {
                EXIT_DONE
            } else {
                EXIT_UNMET
            }
        }
        Err(f) => {
            say(&f.line);
            f.code
        }
    }
}

/// The bench itself: the frames, measured. Prints `SR-ADAPTER …` once the card is open.
pub fn execute(args: &Args) -> Result<Run, Fail> {
    execute_steps(args, None).map(|(run, _)| run)
}

/// [`execute`] with a step budget (M0-T110, G-WARP; library-only — the command's flags are §3.3's): with `steps` given the
/// run stops at exactly that many steps run — the last frame's plan is cut to what is left, the count is the frames' own
/// reports' (a latch's cut frame counts the steps it ran) — and the state is dumped after them (`dump_state`, §3.1), so two
/// runs under different clocks can be compared bit for bit. `args.frames` or `args.until` stays the cap: a run that meets
/// it first stops short, and the dump says at which step — after the step its last frame left carried over has ended (P5's
/// carry, §0.5 [M0-TJ4] (6); M0-D289), outside the run's frames.
pub fn execute_steps(args: &Args, steps: Option<u64>) -> Result<(Run, Option<Dump>), Fail> {
    execute_traced(args, steps).map(|(run, dump, _)| (run, dump))
}

/// What a frame did to the clock (M0-T111, G-LATCH; library-only): the frame as planned, the steps its report says ran, the
/// step after which the latch fired, the rung and banner in force when it was planned, and the step count after it.
#[derive(Clone, Copy, Debug, PartialEq)]
pub struct Trace {
    pub planned: u32,
    pub steps_run: u32,
    pub latch_fired: Option<u32>,
    pub rung_value: f64,
    pub banner: Option<Event>,
    pub steps_begun: u64,
}

/// [`execute_steps`] with one [`Trace`] per frame, in the order of `Run::records`.
pub fn execute_traced(args: &Args, steps: Option<u64>) -> Result<(Run, Option<Dump>, Vec<Trace>), Fail> {
    execute_traced_pinned(args, steps, None)
}

/// The closing frames a carried step may take before the run ends a GPU error (M0-D289): a bare run's own ceiling per step
/// (`Step::run`, two submissions per slot of P5's rounds), far past what the ceiling lets a step use.
const CARRY_CLOSE_FRAMES: u32 = 2 * crate::step::heat::SLOTS as u32;

/// [`execute_traced`] with c_step pinned (M0-D244, G-LATCH; library-only): with `step_ms` given every frame read back feeds the
/// clock that cost per step instead of the card's own (§1.8.3), so N_max — and the frames' plans — are the same on any card
/// and under any load; the steps themselves, and the latch's cut, are the card's own. The first frame is planned before any
/// cost is read back (N_max 1), as in the game.
pub fn execute_traced_pinned(args: &Args, steps: Option<u64>, step_ms: Option<f64>) -> Result<(Run, Option<Dump>, Vec<Trace>), Fail> {
    // The dump, the scene and the constants, all before any GPU is touched (exit 4); a dump gives the world and the cells.
    let dump = args.load_dump.as_deref().map(Dump::read).transpose().map_err(|e| Fail { code: EXIT_ARGS, line: format!("SR-ERROR bad dump: {e}") })?;
    let bad_scene = |e: String| Fail { code: EXIT_ARGS, line: format!("SR-ERROR bad scene: {e}") };
    let cal: Calibration = calibration::resolve(calibration::EMBEDDED, true)
        .map_err(|e| Fail { code: e.exit_code(), line: e.line() })?
        .ok_or_else(|| Fail { code: calibration::EXIT_CALIBRATION, line: calibration::CalibrationError::Missing.line() })?;
    let scene = match args.scene.strip_prefix("preset:") {
        Some(name) => Scene::preset(name, Default::default()),
        None => Scene::load(std::path::Path::new(&args.scene)),
    }
    .map_err(|e| bad_scene(format!("scene {:?}: {e}", args.scene)))?
    .with_preset_masses(&cal.preset_mass_sb);
    let physics = scene.physics().map_err(bad_scene)?;
    let elements = Elements::shipped().map_err(|e| bad_scene(e.to_string()))?;
    let reactions = Reactions::shipped(&elements, &physics).map_err(|e| bad_scene(e.to_string()))?;
    let (world, edge, switches, test) = (dump.as_ref().map_or(scene.world, |d| d.world), scene.edge, scene.switches, scene.test);
    let planes = match &dump {
        Some(_) => Vec::new(),
        None => scene.planes(world, &physics, &elements).map_err(bad_scene)?.0,
    };
    let mut time = TimeControl::new(Some(cal.top_rung), cal.render_reserve_ms).map_err(|e| bad_args(format!("calibration: {e}")))?;
    let rung = if args.rung.eq_ignore_ascii_case("max") {
        time.rungs().len() - 1
    } else {
        time.rungs().iter().position(|r| r.label == args.rung).ok_or_else(|| {
            let labels: Vec<&str> = time.rungs().iter().map(|r| r.label.as_str()).collect();
            bad_args(format!("--rung {:?}: one of {} or max", args.rung, labels[..labels.len() - 1].join(", ")))
        })?
    };
    time.select(rung);
    time.set_slow_down(args.slowdown.unwrap_or(scene.slowdown));

    let gpu = pollster::block_on(Gpu::new_headless(Some(&args.adapter))).map_err(|e| Fail { code: EXIT_GPU, line: format!("SR-ERROR {e}") })?;
    say(&gpu.info.sr_adapter_line());
    gpu.device.on_uncaptured_error(Arc::new(|e: wgpu::Error| {
        say(&format!("SR-ERROR GPU error: {e}"));
        std::process::exit(EXIT_GPU);
    }));
    let (device, queue) = (&gpu.device, &gpu.queue);

    let state = State::new(device, world).map_err(bad_args)?;
    let previous = State::new(device, world).map_err(bad_args)?;
    let booking = Booking::new(device, world).expect("the state's world is valid");
    let eos = EosGpu::new(device, &physics, &elements);
    let side = SideFields::new(device, world).expect("the state's world is valid");
    let passes = Passes { mode: BoxMode::Fit, gravity: switches.gravity.then_some(&side), hydro: switches.hydro.then_some(edge) };
    let heat = switches.heat.then_some(HeatSetup { side: &side, test });
    let react = switches.reactions.then_some(ReactSetup { reactions: &reactions, test, neutrinos: switches.neutrinos, side: &side });
    let sink = switches.sinks.then_some(SinkSetup { side: &side });
    let nuheat = (switches.reactions && switches.neutrinos).then_some(NuHeatSetup { side: &side });
    let step = Step::with_neutrino_heating(device, &state, &booking, &eos, &physics, &passes, heat.as_ref(), react.as_ref(), sink.as_ref(), nuheat.as_ref())
        .map_err(|e| bad_args(format!("gravity over a {}x{} world: {e}", world.width, world.height)))?;
    match &dump {
        Some(d) => load_dump(queue, &state, &step, d).map_err(|e| Fail { code: EXIT_ARGS, line: format!("SR-ERROR bad dump: {e}") })?,
        None => {
            state.upload(queue, &planes).expect("the scene fills 14 planes of the world");
            previous.upload(queue, &planes).expect("the scene fills 14 planes of the world");
        }
    }
    // §1.8.3: c_step is the cost per step the frames read back, GPU timestamps where the device has them.
    step.set_timing(device, queue, Timing::Auto);

    // §1.10.2's eight, the two Sun-like ones calibration's [M0-D257].
    let anchors = sr_physics::observe::translate::temp_anchors(cal.t_eff_sun_sb, cal.t_core_sun_sb, &physics)
        .map_err(|e| bad_scene(e.to_string()))?;
    let renderer = Renderer::new(device, &state, &previous, &eos, anchors, &elements);
    let image = device.create_texture(&wgpu::TextureDescriptor {
        label: Some("bench.image"),
        size: wgpu::Extent3d { width: world.width, height: world.height, depth_or_array_layers: 1 },
        mip_level_count: 1,
        sample_count: 1,
        dimension: wgpu::TextureDimension::D2,
        format: IMAGE_FORMAT,
        usage: wgpu::TextureUsages::STORAGE_BINDING | wgpu::TextureUsages::COPY_SRC,
        view_formats: &[],
    });
    let target = image.create_view(&wgpu::TextureViewDescriptor::default());

    let start_sim = dump.as_ref().map_or(0.0, |d| d.sim_time);
    let mut watch = Watch::new(&physics, world.width, start_sim);
    let mut feed = Feed::default();
    let mut records: Vec<FrameRec> = Vec::new();
    let mut traces: Vec<Trace> = Vec::new();
    let (mut steps_total, mut sim_time, mut last_steps_begun, mut met) = (0u64, start_sim, 0u64, false);
    let (mut steps_run, mut carried) = (0u64, false);
    let mut pace_s = 1.0 / f64::from(time.f_target());
    loop {
        let done = match args.frames {
            Some(n) => records.len() as u64 >= n,
            None => met || steps_total >= args.max_steps || records.len() as u64 >= args.max_steps,
        } || steps.is_some_and(|n| steps_run >= n);
        if done {
            break;
        }
        let started = Instant::now();
        let mut plan = time.plan_frame(Estimates { wall_s: pace_s });
        if let Some(n) = steps {
            plan.steps = plan.steps.min(u32::try_from(n - steps_run).unwrap_or(u32::MAX));
        }
        let (rung_value, banner) = (time.rungs()[time.rung()].value, time.banner());
        let (n_max, f_target, at_max) = (time.current_n_max(), plan.f_target, time.rung() + 1 == time.rungs().len());
        let mut encoder = device.create_command_encoder(&wgpu::CommandEncoderDescriptor { label: Some("bench.frame") });
        if plan.steps > 0 {
            // The previous state the renderer blends with is the state before this frame's steps (§1.8.3).
            for g in 0..3 {
                let buffer = state.group(g);
                encoder.copy_buffer_to_buffer(buffer, 0, previous.group(g), 0, buffer.size());
            }
            step.encode_frame(&FramePlan { steps: plan.steps, slow_down: plan.slow_down }, &mut encoder);
        }
        renderer.render(View::Glow, 1.0, &target, &mut encoder);
        queue.submit([encoder.finish()]);
        let mut read = Vec::new();
        for _ in 0..1000 {
            device.poll(wgpu::PollType::wait_indefinitely()).map_err(|e| Fail { code: EXIT_GPU, line: format!("SR-ERROR GPU error after {} frames: {e}", records.len()) })?;
            read = step.poll_frames(device);
            if !read.is_empty() || plan.steps == 0 {
                break;
            }
        }
        if read.is_empty() && plan.steps > 0 {
            return Err(Fail { code: EXIT_GPU, line: format!("SR-ERROR GPU error: frame {} was never read back", records.len()) });
        }
        let frame_ms = started.elapsed().as_secs_f64() * 1000.0;
        records.push(FrameRec { frame_ms, steps: plan.steps, n_max, f_target, at_max });
        traces.push(Trace { planned: plan.steps, steps_run: 0, latch_fired: None, rung_value, banner, steps_begun: last_steps_begun });
        pace_s = frame_ms.max(1000.0 / f64::from(f_target)) / 1000.0;
        steps_total += u64::from(plan.steps);
        for frame in read {
            let r = &frame.report;
            carried = r.carried;
            if let Some(t) = traces.last_mut() {
                (t.steps_run, t.latch_fired, t.steps_begun) = (r.steps_run, r.latch_fired, r.steps);
            }
            time.on_report(&Report {
                steps_run: r.steps_run,
                advanced: f64::from(r.advanced),
                dt_next: f64::from(r.dt_next),
                step_ms: step_ms.or(r.cost.map(|c| c.step_ms)),
                latch_fired: r.latch_fired.is_some(),
            });
            (sim_time, last_steps_begun) = (r.sim_time, r.steps);
            steps_run += u64::from(r.steps_run);
            let fresh = watch.update(&frame.summary, At { step: r.steps, sim_time: r.sim_time });
            if r.latch_fired.is_some() {
                feed.cut(&mut time, watch.objects());
            }
            for event in &fresh {
                feed.event(&mut time, event.object, event.kind);
            }
            if args.until.is_some_and(|u| watch.holds(u, &fresh)) {
                met = true;
            }
        }
    }

    // [M0-D289] A dump is taken at a step's end only (§0.5 [M0-TJ4] (6)): a run that met its `--frames` or `--until` cap on a
    // frame whose step's P5 is still in its rounds (latch.wgsl's `latch_carry`, heat live) ends that step first — frames of
    // one step under the latch, each holding the carried step's continuation alone, so no new step begins — before the scan
    // and the dump. They are not the run's frames (no record, no trace, the clock not fed); the sim time and the step count
    // are theirs.
    if steps.is_some() {
        let mut closing = 0u32;
        while carried {
            if closing >= CARRY_CLOSE_FRAMES {
                return Err(Fail { code: EXIT_GPU, line: format!("SR-ERROR step {last_steps_begun}'s P5 still carried after {closing} closing frames") });
            }
            closing += 1;
            let mut encoder = device.create_command_encoder(&wgpu::CommandEncoderDescriptor { label: Some("bench.carry") });
            step.encode_frame(&FramePlan { steps: 1, slow_down: false }, &mut encoder);
            queue.submit([encoder.finish()]);
            let mut read = Vec::new();
            for _ in 0..1000 {
                device.poll(wgpu::PollType::wait_indefinitely()).map_err(|e| Fail { code: EXIT_GPU, line: format!("SR-ERROR GPU error ending a carried step: {e}") })?;
                read = step.poll_frames(device);
                if !read.is_empty() {
                    break;
                }
            }
            if read.is_empty() {
                return Err(Fail { code: EXIT_GPU, line: "SR-ERROR GPU error: a carried step's closing frame was never read back".to_string() });
            }
            for frame in read {
                let r = &frame.report;
                (sim_time, last_steps_begun, carried) = (r.sim_time, r.steps, r.carried);
            }
        }
    }

    // The last step's state is scanned too (§3.3, M0-D59): P9 scans only every 64th step.
    if steps_total > 0 {
        let dt = step.read_dt(device, queue);
        if let Some(bad) = dt.non_finite {
            return Err(Fail { code: EXIT_NON_FINITE, line: non_finite_line(bad.step, u64::from(bad.x), u64::from(bad.y), bad.channel) });
        }
        let planes = state.readback(device, queue);
        if let Some((cell, channel)) = first_non_finite(&planes) {
            let w = world.width as usize;
            let line = non_finite_line(last_steps_begun.saturating_sub(1), (cell % w) as u64, (cell / w) as u64, CHANNELS[channel]);
            return Err(Fail { code: EXIT_NON_FINITE, line });
        }
    }
    let condition = match args.until {
        Some(u) => u.condition(),
        None => format!("frames:{}", args.frames.expect("--frames or --until is given")),
    };
    let met = if args.until.is_some() { met } else { records.len() as u64 == args.frames.unwrap_or(0) };
    let image = read_image(&gpu, &image, world.width, world.height);
    let dump = steps.map(|_| dump_state(device, queue, &state, &step));
    let run = Run { adapter: gpu.info.name.clone(), rung: if args.rung.eq_ignore_ascii_case("max") { "max".to_string() } else { args.rung.clone() }, records, sim_time, condition, met, image,
        events: watch.events().iter().map(|e| e.json()).collect(), objects: watch.objects_json() };
    Ok((run, dump, traces))
}

/// The image the last frame drew, read back once (rows padded to the copy's 256-byte alignment, then stripped).
fn read_image(gpu: &Gpu, texture: &wgpu::Texture, width: u32, height: u32) -> Option<(u32, u32, Vec<u8>)> {
    let (device, queue) = (&gpu.device, &gpu.queue);
    let row = (width * 4).next_multiple_of(wgpu::COPY_BYTES_PER_ROW_ALIGNMENT);
    let staging = device.create_buffer(&wgpu::BufferDescriptor {
        label: Some("bench.staging"),
        size: u64::from(row) * u64::from(height),
        usage: wgpu::BufferUsages::MAP_READ | wgpu::BufferUsages::COPY_DST,
        mapped_at_creation: false,
    });
    let mut encoder = device.create_command_encoder(&wgpu::CommandEncoderDescriptor { label: Some("bench.image") });
    encoder.copy_texture_to_buffer(
        wgpu::TexelCopyTextureInfo { texture, mip_level: 0, origin: wgpu::Origin3d::ZERO, aspect: wgpu::TextureAspect::All },
        wgpu::TexelCopyBufferInfo { buffer: &staging, layout: wgpu::TexelCopyBufferLayout { offset: 0, bytes_per_row: Some(row), rows_per_image: Some(height) } },
        wgpu::Extent3d { width, height, depth_or_array_layers: 1 },
    );
    queue.submit([encoder.finish()]);
    let (tx, rx) = std::sync::mpsc::channel();
    staging.map_async(wgpu::MapMode::Read, .., move |r| {
        let _ = tx.send(r);
    });
    device.poll(wgpu::PollType::wait_indefinitely()).ok()?;
    rx.recv().ok()?.ok()?;
    let mapped = staging.get_mapped_range(..).ok()?;
    let (w, row) = (width as usize * 4, row as usize);
    let mut pixels = Vec::with_capacity(w * height as usize);
    for y in 0..height as usize {
        pixels.extend_from_slice(&mapped[y * row..y * row + w]);
    }
    Some((width, height, pixels))
}
