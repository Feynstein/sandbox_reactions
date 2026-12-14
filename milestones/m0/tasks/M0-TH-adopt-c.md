# M0-TH-adopt-c — the v13.1 tool swap (2026-12-13, linux-pc `laserax-ai`)

Logs: logs/M0-TH-adopt-c.log (every run, in order), logs/M0-TH-adopt-c.toolkit_diff.log (the nine raw diffs, project
build → v13.1 annex, 8,068 lines). Backup: .pb-backup/2026-12-13/tools/pb/ (the nine replaced files, each byte-identical
to HEAD 82635cd9). D filed: M0-D259. Model: claude-opus-5-5, level high (rung_record.py now, at the launch and the close).

## Verify 1 — the annex extracted into a temp folder
§B.4's one line, PLAYBOOK.md (v13.1) → /tmp/claude-1000/s/032876923235/scratchpad/annex: `extracted: 13 - refused: 0`,
GO.

## The copies before the swap (md5 of each copy CRLF-stripped, against both annexes' markers)
| Tool | copy | v13 marker | v13.1 marker | Fate |
|---|---|---|---|---|
| plan.py | a9e78f2b0bfd | = | 8ebb3e1e0ee1 | swapped |
| verify.py | 81f41a7988fb | = | 5e4c5ad64a0b | swapped |
| launch.py | 8c316af46d0a | = | 008a4d71d1e2 | swapped |
| review_page.py | 63ce7adc0a2b | = | 8e5944a8e57b | swapped |
| capture_web.mjs | 83d9cb4b8ba1 | = | 98467184bb6e | swapped |
| status_page.py | 1f1b0776fe6e | = | 4cae912f8fd0 | swapped |
| rung_record.py | 62b01fb330c8 | = | a5155fe61a68 | swapped |
| capture_web.py | 1eb0c4429595 | = | 070c85305409 | swapped |
| reconnect.py | b3a070c090f0 | = | bc63d8ed45b1 | swapped |
| scratch_copy.sh, content_gate.py, switch.mjs, plants.py | = v13.1 | | | kept byte for byte |

**The difference kept:** each of the nine project builds equals v13's annex marker exactly, so its difference from the
v13.1 annex build is the annex's own v13 → v13.1 change, no local fix — nothing to carry, nothing to propose. The raw
diffs are in logs/M0-TH-adopt-c.toolkit_diff.log. No census row is this project's (§15 (3)); `tools/pb/proposals.md`
absent, no open proposal — none written. No tool is new to the project (13 annex files, 13 present before): no
`tools_selftest` case added, verify.json untouched.

## Verify 2 — the selftests
| Tool | temp folder (annex build) | swapped file in place |
|---|---|---|
| plan.py | checks=364 failed=0 · plants=105, GO | the same, GO |
| verify.py | checks=961 · failed=0 · plants=392/392 red, 30 jobs on 4 workers, 29 s, GO | the same, 30 s, GO |
| launch.py | GO (the Windows arms NOT RUN, owed on a Windows box) | GO (the same) |
| review_page.py | checks 54 · passed 54, GO | the same, GO |
| capture_web.mjs | checks=139 · failed=0 · plants=71 · live=0, GO (live tier NOT RUN) | the same, GO |
| status_page.py | checks 53 · passed 53, GO | the same, GO |
| rung_record.py | checks=138 passed=138 · plants red 56/56, GO | the same, GO |
| capture_web.py | passed=216 · failed=0 · not_run=6 · plants_red=125/125, GO (live tier NOT RUN: playwright missing) | the same, GO |
| reconnect.py | checks: 18 · failed: 0 · plants: 11 · red: 11, GO | the same, GO |

`verify.py copies` after the swap: `13 files · OK 13 · PROPOSED 0 · DRIFT 0 · ADOPTION OWED 0 · ABSENT 0`, GO.

## Verify 3 — `verify.py list`, before and after (one manifest: tools/pb/verify.json; no tools/pb/tracks/)
- Before (v13 build): `list: 101 scopes · 101 runnable · 0 placeholder(s) · 0 NOT RUN · 101 with paths · 101 with plants ·
  0 rerun mark(s) (exempt nothing since v13) · tree_extra 0 file(s): 0 in every key, 0 in some, 0 in none · 0 function
  plant(s) with no reach on this box (each arms once)` — NO-GO on `desktop · plant world-not-drawn · stale` alone (M0-D258).
- After (v13.1 build): the same counts line, byte for byte. NO-GO on M0-D258's plant and three new stale plants of
  `tools_selftest`, all on the replaced verify.py: `tools-selftest-arms-at-once` (@@ -3080), `tools-selftest-sigint`
  (@@ -9956), `progress-step` (tests/plants/tools-selftest-progress.patch, @@ -1244) → **M0-D259**, right after this block.
  Each fault's line still exists in v13.1's verify.py, moved (3818, 13521, 1711; `clock_text` now `duration_text`).
- No scope newly `NOT RUN`: no key renamed, no refused form, no D for one.
- The lines answered: function plants with no recorded reach — 0, nothing to arm · `rerun: true` scopes — 0, nothing to
  mark · `tree_extra` files — 0, nothing to name.

## Verify 4 — the plan under the swapped lint
`lint: checks=1043 failed=0 warnings=1 … header=637/600 … plan=3738/4000 · ladder=8 rungs`, GO. The two warnings on
M0-D259's own wording fixed (its `Read:` given line ranges, its `Deliver:` without `;`). The one left: this block's
`Deliver:` item 5 maps no Verify step — §14.3's template wording, not rewritten here.

## Verify 5 — the repository's files
- `.gitignore`: `.pb-backup/` added (with a comment line); `tools/pb/.launch.pid.json.lock` already there (line 21).
  `git check-ignore .pb-backup/x tools/pb/.launch.pid.json.lock` printed both.
- `.gitattributes` exists (M0-TH, 13 rules): `* text=auto eol=lf`, `*.bat text eol=crlf`, `*.ps1 text eol=crlf` read in
  it; **`*.cmd text eol=crlf` missing — named to the lead**, the file not rewritten.
- `git ls-files --eol`, `i/crlf` or `i/mixed` in the index column: none — nothing a next checkout would re-end.
- .pb-backup/2026-11-30/ still holds 10 tracked files (v13's swap); the new ignore line does not untrack them —
  `git rm --cached -r .pb-backup/2026-11-30` is the lead's.

## Verify 7 — the 'before' durations (`verify.py report`, read-only, before the swap; and its `--budget 600` rows)
- **The last complete loop:** M0-V16-r2 on linux-pc (laserax-ai), 2026-12-08T19:12:34-05:00 — **3 h 37 min** raw,
  3 h 28 min at an idle box (13,015.66 s · 12,494.41 s in the record).
- **The slowest `plants` scope's last red arm:** every scope holds plants (101 of 101); that loop's record shows `endings`
  slowest (21,554 s in it). Its last red arm: M0-V16-r2 on linux-pc, 2026-12-09T13:13:37-05:00 — **2 h 34 min**
  (9,226.81 s; `fate-swap` RED, GO).
- **The 'after' durations** — the forced complete loop and the sweep on the v13.1 runner — are owed to the project's next
  phase-closing V (v13.1 item 7). M0 has none left (flagged to M0-TZ by M0-TE-V13.1); the lead's owed run (0),
  `verify.py --all --task M0-V17-r2`, will be the first complete loop on this runner.

## Verify 6 — the `docs/agent/` pages against the swapped tools' annex sections (the last step)
Pages that teach a swapped tool: testing.md (verify.py, plan.py, launch.py, review_page.py, capture_web.mjs), running.md
(launch.py, review_page.py, capture_web.mjs), readouts.md (one `verify.py report` pointer). No page teaches
status_page.py, rung_record.py, capture_web.py or reconnect.py. The pages are the project's — none rewritten.
- **testing.md:11–12** — the claim arms « the plants of a scope you added or changed »: §A.2 « The arm owed » (v13.1 item
  10): a claim lands the plants of a **changed** check and arms none (`arm owed: <n> plant(s) landed, not armed`).
- **testing.md:21** — the `--claim` row, the same « added or changed (a proof already on the same bytes stands) »: the
  same contradiction.
- **testing.md:23** — `python3 tools/pb/verify.py progress [--task <ID>]`: v13.1's runner refuses it (`unknown scope(s):
  progress`, measured); the annex's way is `<logs_dir>/<task>.progress` and the `progress:` lines (§A.2).
- **testing.md:29** — « Nothing of it reaches a pipe »: §A.2 « No silent run on a pipe » (item 4) prints plain
  `progress:` lines and `progress: still running …` after 30 s on a pipe; its forms `≈ <s> by this box's last run` and
  `≈ 14m left` against item 5's `~<duration> — basis: …` and item 3's `14 min`; the `PB_HEARTBEAT_S` heartbeat, the
  `>> <scope> · started` line and the `PB-PROGRESS` step pace exist in neither v13's nor v13.1's runner (grepped).
- **testing.md:170** — « 600 s in plain seconds … each run printing its seconds against the 600 s »: item 3, the runner
  prints the budget as a duration (`budget 10 min`), the records alone in seconds.
- running.md — no contradiction (`launch.py start|stop|status|smoke|list`: `list` answered GO by the swapped build;
  §A.3's new `stop --same-run` is not taught — an absence, not a contradiction). readouts.md:232 — no contradiction.
- Stale against the manifest, not the annex (measured, for M0-T116): testing.md:35's `tools_selftest` row reads 10 cases
  (the manifest: 13) and lists `tools-selftest-box-list` (gone) without `progress-step`, and `live_sigint` (now
  `sigint_default`).

## The claim
Routine step 1, `tools_selftest` alone: 13 passed, 0 failed, 29 s — NO-GO on the three stale plants (M0-D259). The claim
(`tools_selftest plan_lint --claim`) is quoted in the handoff.
