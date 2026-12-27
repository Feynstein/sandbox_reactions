//! m1d24 <dump> <out dir> <frames of 30 steps> [x y]: the dump played on, a second Sun-like dropped at (x, y) first when given.
//! Every frame prints each object's light, own and credited, and writes its blocks (radiated, max sigma, mass, centroid) to <out>/f<k>.bin.
use sr_engine::dump::{dump_state, load_dump, Dump};
use sr_engine::gpu::Gpu;
use sr_engine::scene::{EdgeMode, TestSettings};
use sr_engine::state::{Booking, SideFields, State};
use sr_engine::step::boxfit::BoxMode;
use sr_engine::step::edit::Edit;
use sr_engine::step::heat::HeatSetup;
use sr_engine::step::latch::FramePlan;
use sr_engine::step::nuheat::NuHeatSetup;
use sr_engine::step::react::ReactSetup;
use sr_engine::step::sinks::SinkSetup;
use sr_engine::step::{EosGpu, Passes, Step};
use sr_engine::watch::report;
use sr_physics::calibration::Calibration;
use sr_physics::observe::tracker::{Tracker, TrackerConfig};
use sr_physics::observe::translate::Translations;
use sr_physics::registry::{Elements, Physics, Reactions};
use std::io::Write;

fn main() {
    let a: Vec<String> = std::env::args().collect();
    let (out, frames) = (std::path::PathBuf::from(&a[2]), a[3].parse::<u32>().unwrap());
    std::fs::create_dir_all(&out).unwrap();
    let dump = Dump::read(std::path::Path::new(&a[1])).unwrap();
    let gpu = pollster::block_on(Gpu::new_headless(Some("RTX 5090"))).unwrap();
    println!("{}", gpu.info.sr_adapter_line());
    let (physics, elements) = (Physics::shipped().unwrap(), Elements::shipped().unwrap());
    let reactions = Reactions::shipped(&elements, &physics).unwrap();
    let cal: Calibration = Calibration::parse(&std::fs::read_to_string("<repo>/assets/calibration.json").unwrap()).unwrap();
    let tr = Translations::new(&cal, &physics).unwrap();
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
    ).unwrap().with_edits(&gpu.device, &state, &booking, &eos, &physics);
    load_dump(&gpu.queue, &state, &step, &dump).unwrap();
    if a.len() > 5 {
        let at = [a[4].parse().unwrap(), a[5].parse().unwrap()];
        let (name, mass) = if a.len() > 6 { ("massive", cal.preset_mass_sb.massive) } else { ("sun", cal.preset_mass_sb.sun) };
        let e = Edit::drop_preset(name, mass, at, world, &physics, &elements).unwrap();
        step.queue_edit(&gpu.queue, &e).unwrap();
    }
    let mut tracker = Tracker::new(TrackerConfig::from_physics(&physics, cal.preset_mass_sb.sun));
    let mut last = dump.sim_time;
    for f in 0..frames {
        let mut e = gpu.device.create_command_encoder(&wgpu::CommandEncoderDescriptor { label: Some("frame") });
        step.encode_frame(&FramePlan { steps: 30, slow_down: false }, &mut e);
        gpu.queue.submit([e.finish()]);
        gpu.device.poll(wgpu::PollType::wait_indefinitely()).unwrap();
        for fr in step.poll_frames(&gpu.device) {
            let r = fr.report;
            let start = last;
            last = r.sim_time;
            let ended = if r.carried { f64::from(r.advanced) } else { r.sim_time - start };
            let rep = report(&fr.summary, world.width, r.sim_time - start);
            let lit: f64 = rep.blocks.iter().map(|b| b.radiated).sum::<f64>() / ended;
            println!("f {f} step {} run {} dt {ended:.4} box_L {lit:.4e} carried {}", r.steps, r.steps_run, r.carried);
            for o in tracker.update_ended(&rep, ended) {
                println!("   id {} M {:.0} c {:.0},{:.0} R {:.2} L {:.4e} own {:.4e} credited {:.4e} L_nuc {:.4e} K {:.0}", o.id, o.mass, o.centre[0], o.centre[1], o.radius,
                    o.luminosity, o.luminosity_own, o.luminosity - o.luminosity_own, o.l_nuc, tr.surface_kelvin(o.luminosity, o.radius));
            }
            if f % 10 == 9 {
                let d = dump_state(&gpu.device, &gpu.queue, &state, &step);
                let fl = d.flux.as_ref().unwrap();
                let (ww, n) = (world.width as usize, world.cells());
                for (name, cx) in [("star1", 400.5f64), ("star2", 170.5)] {
                    let mut line = format!("   ring {name}");
                    for r0 in [24.0f64, 30.0, 40.0] {
                        // the flux through a circle: the annulus r0 +- 2 cells, its integral of F.r over its width
                        let mut sum = 0.0;
                        for i in 0..n {
                            let (x, y) = ((i % ww) as f64 + 0.5 - cx, (i / ww) as f64 + 0.5 - 400.5);
                            let r = x.hypot(y);
                            if (r - r0).abs() < 2.0 { sum += (f64::from(fl[i]) * x + f64::from(fl[n + i]) * y) / r; }
                        }
                        line += &format!(" {r0}:{:.0}", sum / 4.0);
                    }
                    println!("{line}");
                }
            }
            let mut w = std::io::BufWriter::new(std::fs::File::create(out.join(format!("f{f}.bin"))).unwrap());
            for v in [rep.columns as f64, rep.origin[0] as f64, rep.origin[1] as f64, ended] { w.write_all(&v.to_le_bytes()).unwrap(); }
            for b in &rep.blocks { for v in [b.radiated, b.max_sigma, b.mass, b.momentum[0], b.momentum[1], b.phi_m] { w.write_all(&v.to_le_bytes()).unwrap(); } }
        }
    }
}
