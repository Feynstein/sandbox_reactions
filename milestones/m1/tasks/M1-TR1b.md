# M1-TR1b — the sweep made short, `touch`, `fit`, `squeeze`, `endings` and `stages`

## Built (2026-12-24, linux-pc, RTX 5090)
- tools/pb/verify.json: the six plants narrowed, the five whole runs and their `expected` unchanged.
- New: `crates/sr-engine/tests/gpu/touch_window.rs` (`touch::` does not match it), `window_edit_lands` in touch.rs (the erase case
  literal moved into `erase_case()`, `Life` gains `last_x_h_c`), one `mod` line in main.rs, `touch`'s `paths`.
- docs/agent/testing.md: the five rows.

## Each short run, planted and unplanted
By hand: one scratch copy a plant, the seven test binaries side by side on the 5090 while another project's red-arm ran, so every
time is an upper bound. Log: logs/M1-TR1b.plants.log. Not yet armed by the harness.

| Plant | Short run | Red on | Time, loaded |
|---|---|---|---|
| edit-ignored | `cmd` … touch_window physics | no edit ever landed, 8,997 steps, X_H,c 0.386 (the trigger passed) | 908 s |
| preset-wide | `cmd` … fit physics the_giant_life | 14.5 cells from an edge, step 3601 | 176 s |
| q-h-tiny | `cmd` … squeeze physics the_sun_like_main_sequence_keeps_tau_kh | failed_star at step 545 before any main_sequence | 33 s |
| fate-swap | `case` massive | the prediction at the drop is Sure(BlackHole), not Supernova | 737 s |
| stage-hold-one | `case` giant | displayed without 3 identical raw results | 338 s |
| stage-hold-long | `case` giant | protostar is missing | 369 s |

No plant stays long.

Unplanted: `touch_window` green on its final bytes (915 s loaded; the edit lands at step 7,056, the window is 9,000). The other five
short runs are tests or cases of their scope's whole run, so Verify 1 is their unplanted arm.

## The lead's run (not run yet)
One line: Verify 1, then Verify 2 on its clean copies.

    python3 tools/pb/verify.py touch fit squeeze endings stages --force --task M1-TR1b; for s in touch fit squeeze endings stages; do python3 tools/pb/verify.py --redarm $s --task M1-TR1b; done

No change to the five scopes' `paths` between the two.

## What is left after it
1. Each plant RED on the check above, read in logs/M1-TR1b.<scope>.redarm.log.
2. Verify 3: `python3 tools/pb/verify.py --redarm --moved --eta --task M1-TR1b | tail -2`, under 8 h. Before the run: 20 h 59 min,
   14 h 31 min of it `touch`, `fit` and `squeeze` priced at the whole scope for want of seconds on record.
3. R26's «What the last measurements say» in m1_rules.md.
4. Claim `touch fit squeeze endings stages` (reads the run's GO on the same bytes), close.

## 2026-12-24 — the full runs passed, the arms were stopped
- Verify 1: GO, the lead's run, 11:05 to 14:38, linux-pc: `touch` 2, `fit` 3, `squeeze` 5, `endings` 8, `stages` 3 cases. **Do not run it again.**
- Verify 2: stopped at its first second (`--redarm touch`). Every `--redarm` would have re-run its whole group in a copy first: no usable copy record,
  M0-V16-r2's being keyed on the whole entry, plants included.
- The lead: «I dont want to re-run stuff we already ran». Filed M1-D13 (keep passes across harness edits), D14 (no copy re-run), D15 (the build lock),
  D16 (arms side by side), D17 (tests side by side) above this block, D18 (step time) after it.
- `logs/M1-TR1b.passes.json`: taken at 14:4x before any harness edit; per-file hashes of the 14 standing passes, the runner's hash, each armed group's check key.

## 2026-12-24 — Verify 2 by the harness, after D13 to D17 and D19
linux-pc, RTX 5090, another project loading the box (load about 35 on 32 threads). No whole run, no clean copy.

| Plant | Arm | Verdict | Failing check, read in the arm's log |
|---|---|---|---|
| q-h-tiny | 42 s | RED | failed_star at step 545 before any main_sequence: the plant's |
| preset-wide | 197 s | RED | 14.5 cells from an edge at step 3,601: the plant's |
| stage-hold-one, -long | 341 s, 331 s | RED (M1-D16) | the plants' own (logs/M1-D16.stages.redarm.log), not armed again |
| edit-ignored | 1,300 s | RED | no edit ever landed in 8,996 steps, X_H,c 0.386 (the trigger passed): the plant's |
| fate-swap | 916 s | RED | the prediction at the drop is Sure(BlackHole), not Supernova: the plant's |

The last two were the lead's runs, side by side: each scope has its own log and copy, and the record in loop_times.jsonl is one appended line an arm (read in verify.py).

Verify 3 PASS: `--redarm --moved --eta` reads 264 units to run, 163 read and not run, about 4 h 06 min, a thin basis (logs/M1-TR1b.log).

Limit: `touch_window` was last run unplanted before M1-D19 changed the gas physics, and testing.md asks for that run before its red is
trusted after a physics change. Not run (over 10 min, the lead's). The red's own line shows the trigger passed with no edit landing, D19
changed the face flux only, and M1-V1's forced `touch` runs the same erase case unplanted on the new gas. `fit`'s Giant, the unplanted
side of `preset-wide`, did pass on the new gas (M1-D17's lead run).
