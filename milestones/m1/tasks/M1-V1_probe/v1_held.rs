//! M1-T2: a dump played on as the window plays it (frames of N steps, one readback each), the light of each frame printed.
//! v1_held <dump> <steps a frame> <frames>: how long «Surface»'s outflow stands (M1-V1).
use sr_engine::dump::{load_dump, Dump};
use sr_engine::gpu::Gpu;
use sr_engine::scene::{EdgeMode, TestSettings};
use sr_engine::state::{Booking, SideFields, State};
use sr_engine::step::boxfit::BoxMode;
use sr_engine::step::heat::HeatSetup;
use sr_engine::step::latch::FramePlan;
use sr_engine::step::nuheat::NuHeatSetup;
use sr_engine::step::react::ReactSetup;
use sr_engine::step::sinks::SinkSetup;
use sr_engine::step::{EosGpu, Passes, Step};
use sr_engine::watch::report;
use sr_physics::observe::tracker::{Tracker, TrackerConfig};
use sr_physics::registry::{Elements, Physics, Reactions};

fn main() {
    let a: Vec<String> = std::env::args().collect();
    let (path, n, frames) = (&a[1], a[2].parse::<u32>().unwrap(), a[3].parse::<u32>().unwrap());
    let dump = Dump::read(std::path::Path::new(path)).unwrap();
    let gpu = pollster::block_on(Gpu::new_headless(Some("RTX 5090"))).unwrap();
    println!("{}", gpu.info.sr_adapter_line());
    let (physics, elements) = (Physics::shipped().unwrap(), Elements::shipped().unwrap());
    let reactions = Reactions::shipped(&elements, &physics).unwrap();
    let world = dump.world;
    let state = State::new(&gpu.device, world).unwrap();
    let booking = Booking::new(&gpu.device, world).unwrap();
    let eos = EosGpu::new(&gpu.device, &physics, &elements);
    let side = SideFields::new(&gpu.device, world).unwrap();
    let test = TestSettings::default();
    let passes = Passes { mode: BoxMode::Fit, gravity: Some(&side), hydro: Some(EdgeMode::Leave) };
    let heat = HeatSetup { side: &side, test };
    let react = ReactSetup { reactions: &reactions, test, neutrinos: true, side: &side };
    let step = Step::with_neutrino_heating(
        &gpu.device, &state, &booking, &eos, &physics, &passes, Some(&heat), Some(&react), Some(&SinkSetup { side: &side }), Some(&NuHeatSetup { side: &side }),
    ).unwrap();
    load_dump(&gpu.queue, &state, &step, &dump).unwrap();
    let mut tracker = Tracker::new(TrackerConfig::from_physics(&physics, sr_physics::observe::tracker::SUN_MASS_NOMINAL));
    let mut last = dump.sim_time;
    // As banner.rs `read_back`: the light's time is the ended steps' where a step is held at either edge of the frame.
    let (mut was, mut seen, mut kept, mut run, mut longest, mut run_t, mut longest_t) = (false, 0u32, 0u32, 0u32, 0u32, 0.0f64, 0.0f64);
    let (mut steps, mut worst, mut shown, mut dark) = (0u32, 0.0f64, f64::NAN, 0u32);
    let wall = std::time::Instant::now();
    for _ in 0..frames {
        let mut e = gpu.device.create_command_encoder(&wgpu::CommandEncoderDescriptor { label: Some("frame") });
        step.encode_frame(&FramePlan { steps: n, slow_down: false }, &mut e);
        gpu.queue.submit([e.finish()]);
        gpu.device.poll(wgpu::PollType::wait_indefinitely()).unwrap();
        for fr in step.poll_frames(&gpu.device) {
            let r = fr.report;
            let dt = r.sim_time - last;
            last = r.sim_time;
            steps += r.steps_run;
            let ended = if r.carried || was { f64::from(r.advanced) } else { dt };
            was = r.carried;
            let rep = report(&fr.summary, world.width, dt);
            let objects = tracker.update_ended(&rep, ended);
            let Some(o) = objects.iter().max_by(|a, b| a.mass.total_cmp(&b.mass)) else { continue };
            seen += 1;
            if rep.held || ended <= 0.0 {
                kept += 1;
                run += 1;
                run_t += dt;
                (longest, longest_t) = (longest.max(run), longest_t.max(run_t));
            } else {
                // T goes as the outflow's fourth root: the jump the line makes when a fresh reading comes after a stand.
                if run > 0 && shown > 0.0 && o.outflow > 0.0 { worst = worst.max((((o.outflow / shown).powf(0.25)) - 1.0).abs()); }
                (run, run_t, shown) = (0, 0.0, o.outflow);
            }
            if o.outflow <= 0.0 { dark += 1; println!("dark at frame {seen} held {} ended {ended:.5} L {:.3e} objects {}", rep.held, o.luminosity, objects.len()); }
        }
    }
    println!("== {path} n={n} frames={seen} steps_run={steps} kept={kept} longest_stand={longest} frames {longest_t:.3} t.u. worst_jump_T={:.2}% dark={dark} wall={:.1}s", 100.0 * worst, wall.elapsed().as_secs_f64());
}
