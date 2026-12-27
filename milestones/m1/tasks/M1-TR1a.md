# M1-TR1a — the sweep made short, `conservation` and `age`

## Done (2026-12-23, linux-pc, RTX 5090; model claude-sonnet-5-6, high)
Each of the eight plants has its own `cmd` in tools/pb/verify.json (`expected` 1); the two scopes' whole runs are unchanged.
New: `crates/sr-engine/tests/gpu/{conservation,age}_window.rs` (test names `conservation::` / `age::` do not match), their checks
`window_energy`, `window_take_back` (conservation.rs), `window_never_falls` (age.rs), two `mod` lines in main.rs, the scopes'
`paths`, the two rows of docs/agent/testing.md.

## Each narrowed command, unplanted and planted
Unplanted: run on the tree, all green. Planted: by hand in a scratch copy (logs/M1-TR1a.log, logs/M1-TR1a.plants.log). Box loaded
by other work (load average 30 to 67), so the times are upper bounds. Not yet armed by the harness.

| Plant | Narrowed command (`bash tests/gpu.sh …`) | Red on | Arm |
|---|---|---|---|
| no-grav-work | conservation_window physics energy | energy 8.9 > 1e-3 | 72 s |
| mid-predictor-sigma | conservation physics the_supernova…_energy | energy 0.33 | 800 s |
| escaped-potential-unbooked | the same | energy 4.6e-2 | 537 s |
| ledger-w-start-phi | the same | energy 5.3e-2 | 587 s |
| grav-net-self-force | conservation_window physics take_back | take-back 6.5e-2 > 5e-3 | 37 s |
| phi-unclamped | age_window physics the_age_never | age fell, step 7040 to 7056 | 957 s |
| burn-clock-skips-all | age physics the_graders | a jump accepted | 22 s |
| age-burn-unbounded | age physics …iron… | age jumped 1108 ×, step 4640 | 511 s |

Sum of the eight: 58 min 43 s (the Pass line allows 2 h 20 min; it reads loop_times.jsonl, after the harness arms them).
`mid-predictor-sigma`, `escaped-potential-unbooked` and `ledger-w-start-phi` stay green on 2,000 steps (5.7e-5, 1.9e-5, 4.4e-4).
No plant stays on the whole scope. The full `no-grav-work` life never ends, so the whole case goes red on «no ending», not on
energy (M0-D246's log): the window is what makes it red on the check it names.

## Findings, not acted on
- The harness runs no unplanted arm for a plant's own `cmd` (PLAYBOOK §A.2 does for `args` only): a narrowed command that goes red
  on its own after a physics change would read RED. Not changed: `args` needs `cases` / `case_cmd` on the scope.
- Neither scope has a clean-copy record that stands (`--redarm <scope> --eta`: «the clean copy + n plants»), so each red arm runs
  its whole scope in a copy first. A separate Verify 1 would run both scopes a second time.

## What is left
1. The lead's run: `python3 tools/pb/verify.py --redarm conservation --task M1-TR1a; python3 tools/pb/verify.py --redarm age --task M1-TR1a`.
   Its two clean copies are Verify 1 (7 and 4 cases), its plants Verify 2. No change to the tree while it runs.
2. Verify 3: `python3 tools/pb/verify.py --redarm --moved --eta --task M1-TR1a | grep -E "^(conservation|age) "`.
3. Sum the eight arms from logs/loop_times.jsonl; claim `conservation age`; close.

## The lead's run, 2026-12-23 (linux-pc, RTX 5090) — this section is later than the ones above
- `conservation`: clean copy GO (37 min), 5/5 plants RED, each on the check it names (energy 8.9, 3.3e-1, 4.6e-2, 5.3e-2; take-back). The five arms: 24 min 59 (13:23:55 → 14:26:08 is the whole run, 1 h 02).
- `age`: clean copy NO-GO (1 h 17 min; 3 passed, 1 failed) - the massive star's never-falls-never-jumps case, a test this task did not edit: «the age jumped … at step 7440 … 13.8 ×». The three plants were not armed by the harness; by hand they were RED on their named checks (logs/M1-TR1a.plants.log). Filed as M1-D11.
- Left for this task once M1-D11 is DONE: `verify.py --redarm age`, Verify 3, the eight-arm sum (Pass < 2 h 20 min), the claim. `conservation`'s proof holds while its reach does not move.
- Seen, not filed: docs/agent/testing.md's `age` row says three cases, the manifest expects 4 (from M0-D256); the runner's ETA prices a `cmd` plant at the whole scope until it has seconds on record.

## Resumed, 2026-12-23 evening (after M1-D12; claude-sonnet-5-6, high)
- `conservation`'s five arms stand («not moved»). `age`'s four are not armed by the harness; no plant is stale.
- The clean copy runs again: the newest one on record is the 15:43 NO-GO, so M1-D12's GO run is not read in its place.
- The claim runs `conservation` whole on the tree (a red arm's clean copy is not read as a pass) and reads `age` from M1-D12's GO: it is Verify 1.
- `age_window` unplanted was green in M1-D11 (logs/M1-D11.log, 774 s); M1-D12 moved only the visit grouping, which the window does not grade.
- Lead's line, then: each plant's failing check read in the log, Verify 3, the eight-arm sum, the close.

## Closed (2026-12-24; the lead's runs of 2026-12-23, linux-pc, RTX 5090)
- `age` red arm: clean copy GO 4/0, 4/4 RED (logs/M1-TR1a.age.redarm.log), each on its own check: `phi-unclamped` the age fell, step
  7040 to 7056 · `burn-clock-skips-all` a jump accepted · `age-burn-unbounded` 1108.6 × the median, step 4640 · `age-pause-cuts-visit`
  «a pause cut the visit».
- Claim: `conservation` GO 7/0 on the tree, 41 min; `age` read from M1-D12's GO 4/0 on the same bytes. These two are Verify 1
  (not re-run with `--force`).
- Verify 3: both lines «proven by M1-TR1a … not moved».
- Arm seconds, from the two redarm logs: conservation 43 · 484 · 467 · 454 · 41; age 748 · 13 · 758 · 36. Sum of all nine
  (the eight of the block and M1-D12's plant) 50 min 44 s, against the 2 h 20 min allowed.
