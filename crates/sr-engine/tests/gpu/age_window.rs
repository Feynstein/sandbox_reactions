//! M1-TR1a — `age`'s plant on a short window: the test is a plant's own `cmd` in tools/pb/verify.json, never the scope's
//! whole run (`bash tests/gpu.sh age` does not match this module). The check and its message are age.rs's own.

/// The touched Massive life's first 8,000 steps: the age never falls (`phi-unclamped` fell at step 7,024, M0-V16-r2).
#[test]
fn the_age_never_falls_over_the_touched_lifes_first_8000_steps() {
    super::age::window_never_falls(8_000);
}
