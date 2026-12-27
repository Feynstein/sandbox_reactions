//! M1-TR1a — `conservation`'s plants on short windows: each test is a plant's own `cmd` in tools/pb/verify.json, never the
//! scope's whole run (`bash tests/gpu.sh conservation` does not match this module). The checks and their messages are
//! conservation.rs's own.

/// The supernova's first 2,000 steps: the energy invariant.
#[test]
fn energy_over_the_supernovas_first_2000_steps() {
    super::conservation::window_energy(2_000);
}

/// The Sun-like life's first 2,000 steps: momentum and the take-back's bound.
#[test]
fn take_back_over_the_sun_likes_first_2000_steps() {
    super::conservation::window_take_back(2_000);
}
