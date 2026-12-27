# M1-T5a — the web page says what it is doing (2026-12-22, linux-pc)

Status: BLOCKED-D9. Everything in `Deliver:` is written; `life-start` cannot reach the main sequence in G-LIFE's 120 s.

## What exists
- `crates/sr-app/src/web.rs`: `Report` writes `srStep`, `srTime`, `srFps` once a wall second and `srStage`, `srEnding` on change, only
  while `srState` is `ready`; `Query` reads `slowdown=off`, any other value an error.
- `crates/sr-app/src/desktop.rs`: `open_with` clears the slow-down first, through `Command::SetSlowDown`; the frame calls the report
  with the Star panel's ids; `Sim::submitted` and `Sim::sim_time` now build on wasm too.
- `crates/sr-app/src/ui/right.rs`: `Stars::ids`.
- `web/smoke.mjs`, `tests/web/check.sh`, `tools/pb/verify.json`: case `life-start`, 7 cases; plant `tests/plants/web-stage-unreported.patch`.
- `docs/agent/running.md` § The web build: the five attributes and the parameter.

## Measured
| What | Result | Log |
|---|---|---|
| `verify.py web` | 6 passed, 1 failed (`life-start`: step 262, `collapsing`, fps 1 at 120 s; load average 19 to 24) | logs/M1-T5a.log, M1-T5a.web.log |
| the case with a 360 s limit, scratch copy | step 491, `protostar` at 360 s; NO-GO | logs/M1-T5a.life_long.log |
| the case waiting for `collapsing` instead, scratch copy | GO: every other assertion, `?slowdown=on` among them | logs/M1-T5a.life_rest.log |
| headless desktop, RTX 5090, `--until event:ignition` | step 673, t = 8.844846 | — |

The latency figures and the probes are M1-D9's (its block; `M1-T5a_probe/`). A probe: `python3 tools/pb/launch.py start web`, then
`node milestones/m1/tasks/M1-T5a_probe/probe2.mjs http://127.0.0.1:47840` (the app's page) or `probe3.mjs` (a blank page), then stop.

## Not done
- No `--claim`: the block waits on M1-D9, and a red claim would read as this rung failing.
- `--redarm web`: not run; over a red clean case its RED would prove nothing. Arm owed.
- `slowdown=off` taking effect is not asserted by any case (source only): the attributes do not say the checkbox's state.
- `docs/agent/testing.md`'s `web` row still reads 6 cases: not in `Deliver:`.

## Second session, after M1-D9 (2026-12-22, linux-pc) — DONE
No code change: what the first session wrote stands, on M1-D9's fix. Where it differs from "Not done" above, this is the later word.

| What | Result | Log |
|---|---|---|
| Verify 1, `verify.py web` | GO, 7 cases — M1-D9's run on the same bytes (20:11), not re-run | logs/M1-D9.web.log |
| Verify 2, `verify.py --redarm web` | 11 plants, 11 RED, 0 green, 18 min, 8 arms at a time | logs/M1-T5a.web.redarm.log |
| `web-stage-unreported` | RED: step 2139, fps 61, `srStage` never written (first light is about step 673) | same |

- The red-arm sweep ran past the 10 minutes a run may take before it is the lead's (PLAYBOOK §4 Rule 4): it was started without an
  estimate, on a machine other programs loaded (load average 13 to 20), and was left to finish.
