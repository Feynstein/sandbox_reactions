//! M1-T2: a dump played on as the window plays it (frames of N steps, one readback each), the light of each frame printed.
//! m1t2_light <dump> <steps a frame> <frames> [quiet]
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
    let (path, n, frames, quiet) = (&a[1], a[2].parse::<u32>().unwrap(), a[3].parse::<u32>().unwrap(), a.len() > 4);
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
    let (mut carried_n, mut dark, mut dark_carried, mut dark_nodt, mut was) = (0, 0, 0, 0, false);
    for f in 0..frames {
        let mut e = gpu.device.create_command_encoder(&wgpu::CommandEncoderDescriptor { label: Some("frame") });
        step.encode_frame(&FramePlan { steps: n, slow_down: false }, &mut e);
        gpu.queue.submit([e.finish()]);
        gpu.device.poll(wgpu::PollType::wait_indefinitely()).unwrap();
        for fr in step.poll_frames(&gpu.device) {
            let r = fr.report;
            let dt = r.sim_time - last;
            last = r.sim_time;
            let rep = report(&fr.summary, world.width, dt);
            let lit: f64 = rep.blocks.iter().map(|b| b.radiated).sum();
            let objects = tracker.update(&rep);
            let big = objects.iter().max_by(|a, b| a.mass.total_cmp(&b.mass));
            let (l, own, nuc) = big.map_or((0.0, 0.0, 0.0), |o| (o.luminosity, o.luminosity_own, o.l_nuc));
            carried_n += u32::from(r.carried);
            if l <= 0.0 { dark += 1; dark_carried += u32::from(r.carried); dark_nodt += u32::from(dt <= 0.0); }
            if !quiet || l <= 0.0 || was {
                println!("f {f} step {} run {} carried {} dt {dt:.5} box_light {lit:.4e} objects {} L {l:.4e} own {own:.4e} L_nuc {nuc:.4e}", r.steps, r.steps_run, u8::from(r.carried), objects.len());
            }
            was = l <= 0.0;
        }
    }
    println!("== {path} n={n} frames={frames} carried={carried_n} dark={dark} dark_and_carried={dark_carried} dark_and_no_dt={dark_nodt}");
}
