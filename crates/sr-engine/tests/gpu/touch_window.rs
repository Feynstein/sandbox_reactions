//! M1-TR1b — `touch`'s plant on a short window: the test is the plant's own `cmd` in tools/pb/verify.json, never the scope's
//! whole run (`bash tests/gpu.sh touch` does not match this module). The check is touch.rs's own.

/// The erase case's first 9,000 steps: the edit lands (step 7,056 on the RTX 5090, 2026-12-24).
#[test]
fn the_erase_lands_in_the_massives_first_9000_steps() {
    super::touch::window_edit_lands(9_000);
}
