# M0-TD — detail (2026-12-10, claude-sonnet-5-5 high, linux-pc)
Runs: Giant headless on RTX 5090 (exit 0, 25,416 steps, 577 s, `--frames-every 100`; events in images/td/giant_world/events.jsonl).
Massive: first try lost with its shell (my wrapper), a second copy ran beside the rerun for ~4 min (killed, GPU shared); the rerun hit
`timeout 590` (exit 124) at step ~26,500, frames kept. Window captures: llvmpipe via images/tv3/scripts/run.sh, scripts in images/td/scripts/.
Capture findings: unpaused at Max is the only way the app's readout follows (paused `steps n` batches one report). Front page picture:
images/td/front/front-heat.png (Giant, Heat view, zoom 2) → front_page/*.jpg, 1400×748 Lanczos; brush ring left in.
Scratch (not kept): build/td/. Logs: logs/M0-TD.log, M0-TD.giant.out, M0-TD.massive.out.

## Session 2 (2026-12-10, same model)
The lead ran the two owed runs on linux-pc's RTX 5090: Massive 27,448 steps (t 211.6, until=met, ending neutron_star 3,958 sb) and Sun-like
170,836 steps (t 1,804.6, until=met, ending white_dwarf 2,549 sb); frames and events.jsonl in images/td/massive_world and sun_world.
Sun-like's o_burn/si_burn/iron_core before the dwarf are the documented road (readouts.md). New flag: a faint four-lobed grid-aligned
shadow around the dwarf at step 170,500 (demo.md item 3). Block reopened BLOCKED → IN PROGRESS → DONE.
