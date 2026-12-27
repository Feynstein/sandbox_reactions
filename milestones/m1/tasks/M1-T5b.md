# M1-T5b — a script that plays a life in the browser and reads it (2026-12-22, linux-pc)

## What exists
- `web/life.mjs` (m1_contrat.md §3.3). It carries its own copy of `web/smoke.mjs`'s Chrome launch: smoke.mjs runs on import and was not in `Deliver:`.
- `docs/agent/running.md` § The web build: the call.

## Measured
| What | Result | Log |
|---|---|---|
| Verify 1, `--preset giant --minutes 3` | NO-GO `no ending in 3 min`; `step=` rose on all 36 lines, 108 → 2269; t 0.692 → 11.456; `main_sequence` at 40 s, `he_core` at 70 s; fps 57 to 61; visible=yes on every line | logs/M1-T5b.log, M1-T5b.life.log |
| Verify 2, well-formed life lines | 36 (≥ 12) | logs/M1-T5b.log |
| Card Chrome drew on | `vendor=nvidia architecture=turing`, no device name; the box's one Turing card is the Quadro RTX 4000 (inferred) | logs/M1-T5b.life.log |

## The other verdicts — NOT PROVEN (synthetic)
A static page in the scratchpad that sets §3.1's attributes itself, read through `--base` (logs/M1-T5b.log):
ending → `ending white_dwarf after 7 s`, GO, exit 0 · `srError` → NO-GO with its text · `--minutes 0.2` → `no ending in 0.2 min` ·
a step that never rises → `the step stands at 0` after 60 s. No real ending has been read.

## Notes
- The block's Verify 1 omits `--task`: `launch.py start` and `stop` refuse without it. Run with `--task M1-T5b`.
- Each real run's `page: console.error … 404` line is `/favicon.ico`, which web/dist does not hold.
