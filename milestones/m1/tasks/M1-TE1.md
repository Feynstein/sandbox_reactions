# M1-TE1 — the harness and the launchers write to M1's folders

## Resumed after M1-D4, 2026-12-22, linux-pc (laserax-ai) — DONE
model=claude-sonnet-5-6 level=high (`rung_record.py now`).

| Check | Result |
|---|---|
| Verify 1 `plan_lint` | GO, 96/0/0 |
| Verify 1 `desktop` | GO — M1-D4's run of the same bytes (10:43), not re-run |
| Verify 2 `plan_lint` | 1/1 RED, 9 s |
| Verify 2 `desktop` | 8/8 RED, 11 min |
| Verify 3 `report` | `added 36 · owed 17 · swept 5`, 28 complete loops: as M0's record |
| Adversarial `--redarm --moved --eta` | 335 → 330 units; only `desktop` 3 → 0 and `plan_lint` 1 → 0 changed — met |

- Verify 2 ran as two calls: `--redarm` names one scope (the line as written is refused, nothing run).
- `desktop`'s arms took 11 min against a ~2 min `--eta`: they queue on the game's port lock (`flock`), on
  lavapipe, with another project's `verify.py` on the box. Past the 10 min line, so it ran in the background to its end.
- `start.ps1` is LF in the working copy under `eol=crlf` (git warns); the committed bytes are LF either way.

The sections below are the first try, kept as measured.

BLOCKED on M1-D4, 2026-12-22, linux-pc (hostname laserax-ai). model=claude-sonnet-5-6 level=high (`rung_record.py now`).

## In the tree
- `logs_dir` → `milestones/m1/logs`: tools/pb/verify.json, tools/pb/launch.json.
- The launcher log path: start.sh, start.ps1 (not run: PowerShell), tests/plants/launcher-start-ignored.patch
  (`git apply --check` passes).
- Docs: docs/agent/testing.md:27 and running.md:21 name the folder; testing.md's `plan_lint` row reads M1's count.
- `plan_lint`: M1's plan and m1_rules.md; its plant flips a `- Status: TODO` (M1 had no `DONE` block).
- Carried: M0's `loop_times.jsonl`, and this task's start (`logs/.baseline/M1-TE1.json`, which lives under
  `logs_dir` — without the copy the claim finds no start). M0's files are untouched.

## Results
| Check | Result |
|---|---|
| Verify 1 `plan_lint` | GO, 97/0/0 |
| Verify 1 `desktop` | NO-GO, 4/1/0: `world` red (10:29 at load 65–97, 10:34 `--force` at load 17) |
| Verify 2 `plan_lint` | GO, `plan-bad-status` RED |
| Verify 2 `desktop` | NOT RUN — a red arm needs a green run of the scope |
| Verify 3 `report` | `added 36 · owed 17 · swept 5`, 28 complete loops: as M0's record |
| `web` (extra: launch.json is in its paths) | GO, 6/0/0, 41 s |
| Claim | none |

`desktop[world]`: not this task's edit, and not load (the first reading here said load, and was wrong). M0-D264
changed «1 steps per frame» to «1 step per frame»; tests/smoke.sh:91 reads only «steps». Filed as M1-D4.

## Adversarial: `--redarm --moved --eta`
Before any edit: 335 units to run, 91 read, ~41 h 52 min. After the `plan_lint` re-arm: 337, 89 read,
~41 h 53 min (basis: each unit's last record on linux-pc; the estimate itself takes 2 min 11 s).
**The count rose by 2 — not met yet.** `desktop` 3 → 6 arms (launcher plants moved by these edits; Verify 2 re-arms
them), `web` 10 → 11 (its clean run; `web` has run GO since), `plan_lint` 1 → 0 and its landing unit. The count was not
re-measured after the `web` run.

## To resume, after M1-D4
Verify 1, Verify 2, the eta again (must be ≤ 335), the claim. Close edits of the plan move `plan_lint`'s plant reach:
arm it after the last plan edit.

## Measured, not acted on
- docs/agent/readouts.md:235 still names M0's `loop_times.jsonl` as where a newer run shows; newer runs are in M1's
  (which holds M0's too). Outside `Deliver:`; no check fails.
- The box carried other work (another project's `verify.py` runs, headless browsers, a Rust build), left alone.

Logs: `milestones/m1/logs/M1-TE1.log` (report and eta, before and after), `M1-TE1.desktop.log`,
`M1-TE1.plan_lint.redarm.log`.
