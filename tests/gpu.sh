#!/usr/bin/env bash
# A GPU scope's runner (R11): bash tests/gpu.sh <module> [physics] — `cargo test` of sr-engine's one GPU binary, the
# tests of `<module>::`, one at a time unless named below, output shown so the log names the adapters (R13). The count line is cargo's own
# `test result:` (the scope's regex parse). Sources tests/cargo.sh for the PATH and the red-arm target.
# `physics`: the module's numbers come from the box's physics adapter (R12; R15) — SR_TEST_ADAPTER is set to the RTX
# 5090, on Windows the RTX 4080 Laptop, unless the caller set it; wgpu's own pick on linux-pc is the Quadro (M0-T2).
# `<test>` (third, after `physics`): only the module's tests whose name starts with it — one case of a scope whose
# lives are its cases (M0-D211: `bash tests/gpu.sh stages physics the_sun_like`); a prefix matching none runs 0 tests.
source "$(dirname "${BASH_SOURCE[0]}")/cargo.sh"
module="${1:-}"
test="${3:-}"
[ -n "$module" ] || { echo "=== NO-GO: usage: bash tests/gpu.sh <module> [physics] [<test>] ==="; exit 1; }
[ -z "$test" ] || [ "${2:-}" = "physics" ] || { echo "=== NO-GO: usage: bash tests/gpu.sh <module> physics <test> ==="; exit 1; }
if [ "${2:-}" = "physics" ] && [ -z "${SR_TEST_ADAPTER:-}" ]; then
  case "$(uname -s)" in
    MINGW* | MSYS* | CYGWIN*) export SR_TEST_ADAPTER="RTX 4080" ;;
    *) export SR_TEST_ADAPTER="RTX 5090" ;;
  esac
fi
# M1-D17: `touch`, `fit` and `squeeze` hold hours of whole lives, so their tests run side by side, 4 at most (M1-D16:
# four at once do 1.5 times the work of one after another, more gains nothing). Their lines interleave, each life's own
# prefixed by its case. The engine keeps one output capture and one heat-warning count per process (headless.rs,
# `capturing`): these three grade neither. A module that does grade them stays at 1.
case "$module" in
  touch | fit | squeeze) threads=4 ;;
  *) threads=1 ;;
esac
cd "$_sr_root" && cargo test --release --locked -p sr-engine --test gpu "${module}::${test}" -- --nocapture --test-threads="$threads"
