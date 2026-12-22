use sr_physics::time::{Estimates, Report, TimeControl};

/// M1-R3 probe: the ×0.1 rung in a window that manages only `fps` frames a second, steps cheap enough never to cap.
#[test]
fn slow_frames_at_x0_1() {
    for fps in [60.0, 49.0, 30.0] {
        let mut t = TimeControl::new(None, None).unwrap();
        t.select(0);
        let (dt, mut sim) = (0.02, 0.0);
        let frames = 3000;
        for _ in 0..frames {
            let p = t.plan_frame(Estimates { wall_s: 1.0 / fps });
            let adv = f64::from(p.steps) * dt;
            sim += adv;
            t.on_report(&Report { steps_run: p.steps, advanced: adv, dt_next: dt, step_ms: Some(1.0), latch_fired: false });
        }
        let s = t.speed_text();
        println!("PROBE fps={fps} rung={} actual={:.4} t.u./s running_note={:?}", s.rung, sim / (frames as f64 / fps), s.running);
    }
}
