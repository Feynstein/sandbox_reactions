# M1 — Spin, a black hole to look at, and a steadier game (size class: L)
M1 tries the look the lead asked for: gas that spins, a disk round the black hole that heats by friction and glows, and light
bent round the hole. Research comes first, then a stop-or-go decision on measured numbers (R25): if it slows the game or takes too
long to build, the black hole work stops there and everyday matter and chemistry, M2, come sooner. Either way M1 also fixes what M0's
six walks met and left: a surface temperature that drops to 10 K for a moment, an age line that reads "0.00 milliseconds", a
mass that jumps in one read, a core temperature that swings, a dark cell on the neutron star, painting from outside the
world's edge, and a Heat and Cool too strong to use gently. It plays a whole star's life in the browser for the first time and
measures it there, and it makes the game faster where the physics does not change. M0's laws hold: every stage comes out of the
physics, never a script, and a drawing that is not physics says so. Out of M1: saving, sound, chemistry, jets, story, Steam and
the Windows laptop (reports/direction.md § 3; R24).
Models: Claude Code — Fable 5.2, xhigh · Fable 5.2, high · Fable 5.1, high · Opus 5.6, max · Opus 5.6, xhigh (gate) · Opus 5.6, high (usual) · Sonnet 5.6, high · Sonnet 5.6, medium — strongest first; read 2026-12-21 from platform.claude.com's live models, pricing and effort pages, the probe and the lead's word, all at M0-TM22 the same day (Fable 5.2 $8/$40, Fable 5.1 $10/$50, Opus 5.6 $4/$20, Sonnet 5.6 $2/$10 per MTok; no Haiku, the lead's word of 2026-10-28) · LEAD go on Fable 5.2, high (v13.1 §0)
Changes by asking: every block — the lead at bootstrap, 2026-10-08, "Any task, by asking you": physics formulas need tuning as they get built; never a bypass that makes a failing check pass
Launch prompt: « Read milestones/m1/m1_implementation_plan.md and execute M1-<id> yourself — you
are the task agent, not an orchestrator. Grep for your own heading first. »

## Resolve with the lead first
Resolved by M1-TP, 2026-12-22, the answers verbatim in reports/plan_redteam.md § Ruling: the goal and size L stand · R25's limits are
the lead's · M1-TR1 (cut by M1-TB into M1-TR1a and b) runs before M1-V1's sweep · the world's size by graphics card waits in M6, the pace of a life in M2.

## Flow
| Task | Type | Goal | Order | Status |
|---|---|---|---|---|
| M1-D4 | BUILD | The window check fails when the game runs one step a frame | FIRST | DONE (2026-12-22 10:42, started 10:41) |
| M1-TE1 | BUILD | The harness and the launchers write to M1's folders | AFTER M1-D4 | DONE (2026-12-22 11:05, started 10:48) |
| M1-TP | PLAN + LEAD answers | Red-team the plan | AFTER M1-TE1 | DONE (2026-12-22 11:26, started 11:09) |
| M1-D5 | BUILD | One planted bug's file belongs to no scope, and the phase's long loop would end red on it | AFTER M1-TP | DONE (2026-12-22 11:33, started 11:32) |
| M1-TC | PLAN + LEAD answers | The M1 contract — what Phase 1 changes, on top of M0's | AFTER M1-D5 | DONE (2026-12-22 11:46, started 11:38) |
| M1-TB | PLAN | Task-size, token and rating pass | AFTER M1-TC | DONE (2026-12-22 12:05, started 11:58) |
| M1-R1a | BUILD | Gas turning round the black hole — does a disk last, and what its friction costs | AFTER M1-TB | DONE (2026-12-22 13:15) |
| M1-D7 | BUILD | gas turning round a black hole no longer stops the game | AFTER M1-R1a | DONE (2026-12-22 13:47) |
| M1-R1b | BUILD | The Giant spun from its birth — does it still leave a black hole with gas turning round it | AFTER M1-R1a | DONE (2026-12-22 14:43, started 13:49) |
| M1-R2 | BUILD | The black hole's look — bent light and a glowing disk in a flat world | AFTER M1-R1b | DONE (2026-12-22 15:00, started 14:48) |
| M1-R3 | BUILD | Where a frame's time goes, and what can be won | AFTER M1-R2 | DONE (2026-12-22 15:43, started 15:09) |
| M1-TJ1 | PLAN + LEAD answers | Stop or go — spin and the black hole | AFTER M1-R3 | DONE (2026-12-22 16:07, started 15:54) |
| M1-T1 | BUILD | Painting from and past the world's edge | AFTER M1-TJ1 | DONE (2026-12-22 16:25, started 16:16) |
| M1-T3 | BUILD | The age line when a stage's clock stands still | AFTER M1-T1 | DONE (2026-12-22 16:36, started 16:32) |
| M1-T2 | BUILD | «Surface» stops dropping to 10 K | AFTER M1-T3 | DONE (2026-12-22 16:58, started 16:42) |
| M1-D8 | BUILD | A readouts check has been red since the age clock learnt to read a fuel's spending | AFTER M1-T2 | TODO |
| M1-T8 | BUILD | A just-painted stroke reads «Gas cloud» first | AFTER M1-T2 | TODO |
| M1-D1 | BUILD | «Mass» falls by a third in one read when a star's cloud splits | AFTER M1-T8 | TODO |
| M1-D2 | BUILD | «Core» swings by a factor of a hundred from one read to the next on a neutron star | AFTER M1-D1 | TODO |
| M1-D3 | BUILD | One dark cell on the neutron star, a different one each time | AFTER M1-D2 | TODO |
| M1-T4 | BUILD | A Heat and Cool gentle enough to use | AFTER M1-D3 | TODO |
| M1-T5a | BUILD | The web page says what it is doing — step, time, stage and ending | AFTER M1-T4 | TODO |
| M1-T5b | BUILD | A script that plays a life in the browser and reads it | AFTER M1-T5a | TODO |
| M1-T6 | BUILD | Three lives in Chrome, measured | AFTER M1-T5b | TODO |
| M1-D6 | BUILD | Four planted bugs no longer fit the code, and the phase's sweep would refuse them | AFTER M1-T6 | TODO |
| M1-TR1a | BUILD | The sweep made short, 1 of 2 — `conservation` and `age` | AFTER M1-D6 | TODO |
| M1-TR1b | BUILD | The sweep made short, 2 of 2 — `touch`, `fit`, `squeeze`, `endings` and `stages` | AFTER M1-TR1a | TODO |
| M1-TV1 | BUILD | UI/UX pass — the star panel, the edge and the tools | AFTER M1-TR1b | TODO |
| M1-V1 | CHECK | Validation — Phase 1, and what M0 left owed | AFTER M1-TV1 | TODO |
| M1-TG1 | PLAN | Task generation — Phase 2: spin | AFTER the Phase 1 commit gate | TODO |
| M1-TG2 | PLAN | Task generation — Phase 3: the glowing disk and the bent light | AFTER M1-TG1's phase | TODO |
| M1-TG3 | PLAN | Task generation — Phase 4: speed and the browser | AFTER M1-TG2's phase, or a stop by R25 whenever it falls | TODO |
| M1-V2 | CHECK | Validation — M1 whole, contract against code | AFTER Phase 4 | TODO |
| M1-TD | BUILD | Show-off demo — what M1 added, staged | AFTER M1-V2 | TODO |
| M1-TW | LEAD walk + CHECK scribe | Live walk — the user gate | AFTER the push that follows M1-V2 and M1-TD | TODO |
| M1-T7 | BUILD | Documentation — the tracker and the docs aligned with what shipped | AFTER M1-TW | TODO |
| M1-TZ | PLAN | Next-plan authoring — M2, everyday matter and chemistry | LAST | TODO |

## Rules
PLAYBOOK.md v13.1 + the instruction file bind every agent. Full text of every rule below: m1_rules.md. Header budget: 600 / 60.
Full-loop budget: 10 min on linux-pc for the scopes that are not ⏱, the ⏱ ones reported beside it (R26). OPT modules: OPT-B, OPT-C.
Grants (OPT-C): R2, R3, R4, each $0. Derogations, dated: none. Sizing bar: §2.1, named exceptions by id: none; E blocks: 2, M1-D5
and M1-T4 (M1-TB). Gates to builds: 11 to 24, one TG for each later phase among them. What a capture cannot show here: motion, timing, frame rate, input feel.

| # | Rule (one line — the annex carries the text) |
|---|---|
| R1 | A git-ignored `.venv/` at the repo root when a task needs packages |
| R2 | Grant, BUILD lane: compile, run the deterministic suites and smokes, fetch approved libraries; $0 |
| R3 | Grant, installs: the approved table's tools, user-level; $0 |
| R4 | Grant, DEBUG lane: your own build headless or in a private Xvfb; never acceptance; $0 |
| R6 | Modules: OPT-B and OPT-C on, the rest off |
| R7 | No copyleft code in the game |
| R8 | A physics behaviour passes only against a cited reference within a tolerance |
| R11 | Scopes: one GPU test binary, `tests/gpu.sh` and `tests/cpu.sh` |
| R12 | ⏱ scopes over 10 minutes are the lead's runs |
| R13 | Every GPU number names its adapter; the CPU twin comes before the shader |
| R17 | Scope names: letters, digits and `_` |
| R20 | The site and every deploy are `../tykun_games`'s; a build is marked ready on the lead's word |
| R21 | Any GPU of the Linux boxes runs any scope |
| R22 | An outcome rounding can move is dropped, never chased |
| R23 | Naming the next task names its model and level |
| R24 | Boxes: linux-pc and laserax-ai-server; the Windows laptop paused until Steam |
| R25 | Stop or go on spin and the black hole: the limits, and what a stop does |
| R26 | An owed ⏱ run carries `--force`; the loop's budget counts the other scopes |

## Superseded / retired (§2.6)
- M0's R5, R9, R10, R14, R15, R16, R18 and R19 — replaced, asleep or retired one by one in milestones/m0/tasks/M0-TZ.md § The
  inheritance ledger (M0-TZ, 2026-12-21).
- Every check owed on win-laptop since 2026-10-30 — N/A, superseded by the lead's "Pause it until Steam" (2026-12-21, reports/direction.md
  § 1, answer 4; R24). Not retired: the Windows routes in the code.
- Eight passages of M0's contract (the press at the world's edge, Heat and Cool, «Surface», the age line, a failed star's first
  10 t.u., the page's attributes, the string table, G-STR) — replaced by m1_contrat.md § 0.3 (M1-TC, 2026-12-22).
Inherited debt (§2.4): none red. Owed, not red, all to M1-V1: 14 plant arms, M0's forced loop on its last tree, the two 'after'
durations of the v13.1 runner.

## Repo facts (so you don't explore)
Measured on linux-pc by M0-TZ, 2026-12-21, unless a line says otherwise.
- Tracker: `milestones.md`. In this plan `reports/`, `tasks/`, `logs/` and `images/` sit under `milestones/m1/`; an M0 file is named by
  its whole path. Every command runs from the repo root.
- Product: Sandbox Reactions, a falling-sand physics sandbox. The interface, plans and handoffs are in English.
- Repo: remote `origin` = git@github.com:Feynstein/sandbox_reactions.git, branch `main`; pushed through e5280005 (2026-12-22).
- Stack: Rust 1.99.0, wgpu 30, eframe 0.36 (egui). Crates: `sr-physics` (laws, the CPU twin, the observers), `sr-engine` (GPU
  passes, `shaders/`, headless), `sr-app` (window, web entry, panels). About 44,000 lines of Rust and WGSL.
- Contracts: `milestones/m1/m1_contrat.md`, read by the section your block names. `milestones/m0/m0_contrat.md` is closed, read-only,
  and still the law wherever M1's says nothing. It is about 412 KB: read it by section, never whole. The approved dependency table is its §1.2.
- Docs: docs/agent/{architecture,physics,readouts,running,testing,time_control}.md, aligned by M0-T116 on 2026-12-21.
- linux-pc: hostname laserax-ai, Ubuntu 24.04.5, kernel 7.0.0-44, 32 threads, 188 GiB RAM; RTX 5090 32 GB and Quadro RTX 4000 8 GB
  (driver 595.112.07). Bash.
- laserax-ai-server: ybelanger@192.168.1.134 over SSH with a key; RTX 4090 and RTX 3060 (driver 595.112.07), 483 GB free. Its
  checkout, `~/workspace/sandbox_reactions`, is at 255ec37 of 2026-10-23: bring the tree up first (`git push`, then the rsync line
  in milestones/m0/m0_rules.md § Boxes).
- Tools on linux-pc: cargo 1.99.0 and trunk 0.21.14 in `~/.cargo/bin`, Python 3.12.3, Node 24.21.0, npm 11.19.0, Chrome 159.
- Agent: Claude Code (the environment names 2.1.354), the switch `pb-switch@pb` installed (`rung_record.py now` reads
  `plugin=installed`). It must stay at 12.3.14, the version that knows the 5.6 models; never reinstall it from `tools/pb/switch.mjs`.
- Time zone for run and output folder names: America/Toronto; instants inside files are UTC-Z.
- Harness: `tools/pb/verify.json`, 102 scopes; what each costs is in docs/agent/testing.md. Tool copies: 13 of 13 equal the
  playbook's, no proposal open.
- Launchers: `start.sh`, and `tools/pb/launch.json` for the services. Builds go to `build/target/`; the web build to `web/dist/`.
- The live site has this game's build of 2026-11-30 as an early version. The build of 2026-12-21 (commit a35ba1cd) is marked ready.
- Git: agents write none (PLAYBOOK §10) unless the lead asks in the session; each phase ends with the lead's commit gate.

### Using the tools — the calls a task needs (never the tool's code or its help)
- The plan, `python3 tools/pb/plan.py`: `show <ID>` (your start read; it records your start) · `status <ID> "<STATUS>"` · `close <ID>
  --status "<STATUS>" --text "<handoff>" [--set "<Key>=<value>"]` · `flag <ID> "<text>" --from <ID>` · `append <block.md> --after
  <ID>` · `file-d <D.md> --above <ID>` · `move <ID> --after <ID2>` · `stub <ID>... --by <ID>` · `register --set "<Key>=<value>"` ·
  `lint --plan milestones/m1/m1_implementation_plan.md`. While M0's plan is open too, give `--plan` before the call's name.
- The harness, `python3 tools/pb/verify.py`, always with `--task <ID>`: `<scope>` · `<scope> --case <id>` · `--redarm <scope>` ·
  `<scope>… --claim` (your last call) · `touched` · `list` · `report` · `copies`. A phase-closing V alone: `--redarm --moved`, then
  `--all --force --phase <the phase's first task>`.
- The rest: `launch.py` (start, stop, status, smoke) · `scratch_copy.sh <src> <dest>` · `rung_record.py now` (alone in its call, after
  `sleep 2`) · `review_page.py` and `capture_web.mjs` (the TV and TW blocks).

### Hazards (dated, root-caused — carried forward by TZ until retired with a reason)
- 2026-12-22 · **A new plant's patch goes in two places**: the scope's `plants` list and, where that scope names its patches one by one
  (`objects`, `classify`, `ending`, `held_core`, `face_work`, `readouts`, `edits`), its `paths` too; else `anchor` reads it unclassified and
  M1-V1's loop ends red (M1-D5). `ui_tools`, `ui_star`, `web` and `strings` take theirs by a glob: the name must fit it (`tools-*`,
  `star-*`, `web-*`, `string-*`).
- 2026-12-22 · **A plant goes stale when the code under it moves**: four did in M0 (M1-D6), and the sweep refuses such a plant. After
  editing a file that patches name, `python3 tools/pb/verify.py list | grep " · stale - "` names yours in a second: re-cut it in the same task.
- 2026-12-21 · **The disk fills with runs**: 57 % full, 388 GB free of 937 on 2026-12-22, but 96 % before the lead had M0's run outputs and
  scratch copies deleted the day before (`build/` 168 GB → 5.5 GB). M0's records name dumps that are gone: their scripts, logs and tables stay, the few dumps M1
  starts from too (M1-R1a's and M1-D3's flags). `build/target/debug` went as well, so the first test run compiles it again. Read the
  free space before a run that dumps; deleting is the lead's word.
- 2026-12-21 · **A change to assets/physics.json makes the calibration stale**, and the engine then refuses to start. The file's hash is
  over the whole of elements, reactions and physics, so even a tool's strength counts. Recalibrating is hours, the lead's.
- 2026-12-21 · **The browser's canvas reads back blank** in a hidden Chrome (`page.screenshot`, `drawImage`): a capture cannot tell a
  star from an empty world. `web/smoke.mjs` reads `toDataURL`, which works (docs/agent/running.md § The web build).
- 2026-12-21 · **On the web, forced steps run one a frame**: several in one submit closed Chrome's GPU process (M0-T94).
- 2026-10-08 · **linux-pc's display runs on the Quadro**, so a default adapter may not be the 5090: name the adapter. Not re-measured
  on 2026-12-21 (the shell had no display).
- 2026-10-08 · **The desktop session is Wayland** with XWayland. Checks draw offscreen or in a private Xvfb, never on the lead's
  desktop. Not re-measured on 2026-12-21.
- 2026-10-08 · **Claude Code's auto mode can refuse** extracting the playbook's tools or writing the instruction files. A refusal goes
  to the lead as a question, never around it.
- 2026-10-08 · **Cargo may be off the PATH** in a shell that reads no rc file; it was on the agent's PATH on 2026-12-21. Scripts source
  `tests/cargo.sh`, which finds it either way.
- 2026-10-08 · **Git keeps no empty folder**: `.gitkeep` holds `milestones/m1/{logs,tasks,images}/`.
- The six win-laptop hazards of 2026-10-08 sleep with R24: milestones/m0/m0_rules.md § Hazards: the six win-laptop entries.

## Pipeline state (a register of one-line pointers — never a handoff or a history)
- Next task: M1-D8 (Sonnet 5.6, high)
- Counters: T=8 · D=8 · V=2 · Q=0 · TI=0 · TJ=1 · TV=1 · TC=0 · TR=1 · TM=0 · TG=3 · R=3 · TE=1 · TD=1
- Open D/BLOCKED register: M1-D8 a readouts check red since M0-D256, before M1-V1 · M1-D1 the mass jump · M1-D2 the core's swing · M1-D3 the neutron star's dark cell · M1-D6 three planted bugs that no longer fit (the fourth re-cut by M1-D7) — TODO, none blocks before M1-TR1a
- Outstanding commit gates: none due; Phase 0's is pushed (5cd09d97), the work since M1-D7 goes with Phase 1's
- Carryover: none
- Awaiting lead: when convenient, one notch of a real mouse wheel zooms one step (M1-R3 proved it only for a simulated one; the browser is the doubtful route, tasks/M1-R3.md)
- Model ratings: 2026-12-22 by M1-TB, every open block (reports/size_pass.md § The rating)

# Tasks

# Phase 0 — the tools moved to M1, then the opening gates

## M1-D4 · The window check fails when the game runs one step a frame · **BUILD** · Sonnet 5.6, high · switch · (FIRST)
- Status: DONE (2026-12-22 10:42, started 10:41)
- Blocks: M1-TE1 (its Verify 1 and 2 need `desktop` green) — so filed above it; ordering note: run this first, then M1-TE1 again
- Caused by: M0-D264
- Files: tests/smoke.sh (line 91) · crates/sr-app/src/strings.rs (lines 139–140) — both opened
- Read: this file (rules + this task) + tests/smoke.sh:27-100 + crates/sr-app/src/strings.rs:139-140
- Symptom: `desktop[world]` NO-GO, «the world is not in the window», on the current tree (M1-TE1, linux-pc, twice on 2026-12-22, load 65–97 then 17: `running … · 3 fps` then `13 fps · 1 step per frame`) · Repro: Verify 2 · Cause, measured: smoke.sh:91 matches `steps per frame` only; at 1 the app writes `status.line_one_step`, «1 step per frame», since M0-D264 (2026-12-14). Not load: all 219 `running` lines in M0's desktop logs read one step, and passed while they said «1 steps» (milestones/m0/logs/M0-D258.desktop.log); no `desktop` run is on record after 2026-12-14
- Deliver: smoke.sh:91 accepts both status-line shapes, `steps per frame > 0` still required → Verify 1, 2
- Verify: 1. `python3 -I -c "import re,pathlib;p=re.search(r're\.search\(r\"(\^SR-CAPTURE-STATUS running .*?)\", text', pathlib.Path('tests/smoke.sh').read_text(encoding='utf-8')).group(1);t='SR-CAPTURE-STATUS running a · 3 fps · 1 step per frame · 800 × 800 cells';assert re.search(p,t,re.M) and re.search(p,t.replace('1 step','2 steps'),re.M)"` · Pass: exit 0 · Fail: an assert, or the pattern is not found
  2. `python3 tools/pb/verify.py desktop --case world --task M1-D4` · Pass: GO · Fail: NO-GO
- Adversarial: a line with no step count, or `0 steps per frame`, must still fail the case.
- Handoff: tests/smoke.sh:91 reads both status-line shapes (`steps? per frame`); the `steps < 1` refusal at :94 is unchanged.
  Measured on laserax-ai: Verify 1 exit 0; six synthetic lines through the script's own lines pass or fail as expected (0 steps and no count fail); Verify 2 `desktop[world]` GO 54 s, 1 step per frame at 8 fps, load 56→71 (logs/M1-D4.log).
  No deviation, no new plant, no finding. My last call is the claim, `verify.py desktop --claim`; a NO-GO reopens this block.
  Ran on claude-sonnet-5-6, high. Next: M1-TE1 again (Sonnet 5.6, high).

## M1-TE1 · The harness and the launchers write to M1's folders · **BUILD** · Sonnet 5.6, high · switch · (AFTER M1-D4)
- Status: DONE (2026-12-22 11:05, started 10:48)
- Read: this file (rules + this task) + tools/pb/verify.json (its head: `logs_dir` and the `plan_lint` scope) + docs/agent/testing.md (the rows `plan_lint`, `strings`)
- Deliver: `logs_dir` → `milestones/m1/logs` in tools/pb/verify.json and tools/pb/launch.json, the log path printed by start.sh:10 and start.ps1:9, and the same line in tests/plants/launcher-start-ignored.patch, which patches start.sh → Verify 1, 2 · the log folder named in docs/agent/testing.md:27 and running.md:21 → none — read by M1-V1 · the `plan_lint` scope read on M1's plan and m1_rules.md, its plant's text changed to a status word M1's plan holds (today it needs a `DONE` block, and M1 has none yet) → Verify 1, 2 · the record carried: `milestones/m0/logs/loop_times.jsonl` copied to `milestones/m1/logs/`, M0's file left as it is → Verify 3 · the `strings` and any other scope that reads `milestones/m0/m0_contrat.md` left on it → none — M0's contract is still the law
- Verify: 1. `python3 tools/pb/verify.py plan_lint desktop --task M1-TE1` · Pass: GO, its log under milestones/m1/logs/ · Fail: NO-GO, or a log under m0.
  2. `python3 tools/pb/verify.py --redarm plan_lint desktop --task M1-TE1` · Pass: every plant RED · Fail: GREEN, or the plant cannot land.
  3. `python3 tools/pb/verify.py report` · Pass: the `arms:` line reads as on M0's record (2026-12-21: added 36, owed 17, swept 5), and the complete loops are still listed · Fail: a report that starts from zero
- Adversarial: with an empty record every past proof is lost, and M1-V1's sweep arms everything again. Compare `--redarm --moved --eta` before and after: the count to run must not rise.
- Handoff: The harness and both launchers write under milestones/m1/: logs_dir (verify.json, launch.json), start.sh and start.ps1 (ps1 not run), the launcher-start-ignored plant, testing.md, running.md; plan_lint reads M1's plan and rules, its plant flips a TODO; M0's loop_times.jsonl copied.
  Measured on linux-pc (laserax-ai): Verify 1 GO (plan_lint 96/0/0; desktop on M1-D4's run of the same bytes); Verify 2 plan_lint 1/1 RED, desktop 8/8 RED; Verify 3 added 36 · owed 17 · swept 5, 28 loops, as M0's.
  Adversarial met: sweep units 335 before any edit, 330 now; no scope rose.
  Deviations: Verify 2 run as two calls (--redarm takes one scope); desktop's arms took 11 min against a ~2 min estimate (queued on the port lock), let finish.
  Not acted on: docs/agent/readouts.md:235 still names M0's loop_times.jsonl (outside Deliver:, fails no check). Detail: tasks/M1-TE1.md.
  My last call is the claim, verify.py plan_lint desktop web --claim; a NO-GO reopens this block.
  Ran on claude-sonnet-5-6, high. Next: M1-TP (Opus 5.6, xhigh).

## M1-TP · Red-team the plan · **PLAN + LEAD answers** · Opus 5.6, xhigh · switch · (AFTER M1-TE1)
- Status: DONE (2026-12-22 11:26, started 11:09)
- Read: this file (whole) + m1_rules.md + reports/direction.md + milestones/m0/tasks/M0-TZ.md (the inheritance ledger) + milestones.md
- Deliver: PLAYBOOK §2.1 step 1 → reports/plan_redteam.md: every Repo-facts line a finding rests on re-measured, the carry from M0 checked against the ledger's counts, the ratio of gates to builds → Verify 2 · § Resolve with the lead first put to the lead, four questions, the answers verbatim in the report and applied: R25's limits written as ruled, M1-TR1 woken or N/A, the two unplaced ideas placed in milestones.md → Verify 1
- Verify: 1. `python3 tools/pb/plan.py lint --plan milestones/m1/m1_implementation_plan.md` · Pass: GO · Fail: NO-GO.
  2. `grep -cE "^## (Findings|The carry|Ruling)$" milestones/m1/reports/plan_redteam.md` · Pass: 3 · Fail: fewer
- Adversarial: a plan that quietly keeps the black hole work alive past its limits. Read R25 as the lead would: could any block delay the stop?
- Handoff: The plan is red-teamed and corrected; the record is reports/plan_redteam.md: 19 claims, 12 fixed, filed or flagged, the lead's eight answers verbatim (2026-12-22).
  Ruled and applied: goal and size L kept; R25's four limits as proposed, its 10 days counted from M1-TG1, one +10 % over both phases, read before every black hole block and before each V's sweep; M1-TR1 woken; the two loose ideas in M6 and M2 (milestones.md); after a stop, speed and browser, then chemistry.
  Measured on linux-pc, box loaded, cards idle: the Giant with its black hole costs 131 ms a step on the Quadro and 18.2 on the RTX 5090, before any spin; now in M1-R3's scope. The sweep's estimate, asked again: 41 h 50 min.
  Changed in other blocks, with the lead's yes: M1-R1, M1-R3, M1-TJ1, M1-TG1 to TG3, M1-T7's checks, Phase 0's commit gate. Deleted on the lead's word: M0-D283's two leftovers.
  Filed: M1-D5, a planted bug's file no scope names, which would end M1-V1's forced loop red. Deviation: M0-TZ's ledger counts 31 flags, the block has 32; the uncounted one is on M1-V1. Not re-measured: the live site's build.
  Next teammate: M1-TB splits M1-TR1 (its flag). The lead's desk run and mouse wheel come before M1-R3.
  Ran on model=claude-opus-5-6 level=xhigh. My last call is the claim, verify.py plan_lint --claim; a NO-GO reopens this block. Next: M1-D5 (Sonnet 5.6, medium).

## M1-D5 · One planted bug's file belongs to no scope, and the phase's long loop would end red on it · **BUILD** · Sonnet 5.6, medium · switch · (AFTER M1-TP)
- Status: DONE (2026-12-22 11:33, started 11:32)
- Sizing: E
- Blocks: M1-V1 (its Verify 2 checks every path of the phase, and a path no scope names is NO-GO, as M0-D247 met it after hours of runs)
- Caused by: M0-D262
- Files: tools/pb/verify.json (the `edits` scope's `paths` and its plant list) — opened
- Read: this file (rules + this task) + milestones/m0/m0_implementation_plan.md:3317-3322 (M0-D247)
- Symptom: `anchor` reads `1 unclassified`: tests/plants/edit-share-ignored.patch · Repro: Verify 1 · Cause, measured: the `edits` scope lists eleven plants and names the files of ten in its `paths`; this one is missing, so a change to it moves no scope
- Deliver: tests/plants/edit-share-ignored.patch added to the `edits` scope's `paths` in tools/pb/verify.json, nothing else → Verify 1, 2
- Verify: 1. `python3 tools/pb/verify.py anchor --task M1-D5 | grep -c " 0 unclassified "` · Pass: 1 · Fail: 0. The call's own NO-GO on stale and never checked paths is not this block's: runs clear those.
  2. `python3 tools/pb/verify.py edits --task M1-D5` · Pass: GO, at least 28 cases · Fail: NO-GO
- Adversarial: a skip class would silence the line and hide the file. It is a live plant: it goes in its scope's paths.
- Handoff: tests/plants/edit-share-ignored.patch is in the `edits` scope's `paths` (tools/pb/verify.json, that change only; the file's other uncommitted lines were there before this task). On linux-pc: anchor 0 unclassified (was 1); edits GO 28/28, 18 s. Deviation, declared: Verify 1's grep prints 2, not 1, while anchor ends NO-GO, because its NO-GO line repeats "0 unclassified"; read as met on the `anchor:` counts line.
  Not acted on: anchor's 2 never checked and 61 stale paths (the block leaves them to runs); the edits plants were not re-armed (none added or changed), left to M1-V1. Log: logs/M1-D5.log. No agent commit.
  Ran on model=claude-sonnet-5-6 level=medium. My last call is the claim, verify.py edits plan_lint --claim; a NO-GO reopens this block. Detail: tasks/M1-D5.md. Next: M1-TC (Opus 5.6, xhigh).

## M1-TC · The M1 contract — what Phase 1 changes, on top of M0's · **PLAN + LEAD answers** · Opus 5.6, xhigh · switch · (AFTER M1-D5)
- Status: DONE (2026-12-22 11:46, started 11:38)
- Carried flags: · [M0-V17] M0's contract text, to correct here: §5's G-HEAT2 and G-STAGES rows lack their [M0-TJ4] and [M0-T103] marks (O1); §6.2.4's «the twin … never shipped» is false, the binary ships it — word it by the lead's ruling, «no CPU fallback in the game» (O2); the physics hash rests on serde_json's float parse (O3) · [M0-TW walk 4] a painted stroke reads «Failed star … Age: 120 million years» one second in, as §1.10.4's remnant clock specifies
- Read: this file (rules + M1-T1 to M1-T5) + milestones/m0/m0_contrat.md §0.4, §0.5's [M0-D262], [M0-D267], [M0-D268], [M0-D277] and [M0-D293] lines, §1.9.2, §1.10.3, §1.10.4, §1.12, §3.5, §4.1, §4.6 + milestones/m0/reports/v17.md § Observations
- Deliver: m1_contrat.md (new): §0 how it sits on M0's contract, with one line for each passage it replaces, then the clause each of M1-T1 to M1-T5 builds from, M1-T5's page attributes and every new string, exact → Verify 1 · four questions to the lead, answers verbatim beside their clause: (1) what «Surface» shows in a frame where no light is read, (2) the words of the age line while a stage's clock stands, (3) how strong Heat and Cool are, from a table of what one second and one tap do, (4) what a just-painted stroke is called → Verify 1
- Verify: 1. `grep -cE "^## §(0|1|2|3|4|5) " milestones/m1/m1_contrat.md` · Pass: 6 · Fail: fewer, or a clause of M1-T1 to M1-T5 missing from it
- Adversarial: a clause that restates M0's in new words forks the law. M1's contract only adds or replaces, and names the passage.
- Handoff: The M1 contract exists, m1_contrat.md: the lead's four answers verbatim (§0.2), the eight M0 passages it replaces (§0.3), three corrections to M0's text (§0.4), a clause for each of M1-T1 to M1-T5, two new strings, the guarantees each block arms (§5). Verify 1: 6, PASS on linux-pc.
  Ruled, all as recommended: «Surface: no light» · «Age stands still until the next stage» · Heat and Cool at a quarter of today · a fresh stroke reads «Gas cloud» for its first 10 units of game time.
  Filed: M1-T8 after M1-T3, because the fourth answer had no block to build it (display only, right.rs alone).
  Assumed, reversible by one edit (§0.5): slowdown=off in the page's address and the attribute srEnding, both for M1-T5; without the first, a life at Max drops to ×1 at its first light and stays there. Flagged to M1-T5, M1-T1 and M1-TB.
  Declared override: §0.3's eight passages, mirrored in Superseded. No code and no asset changed; the strength table is arithmetic, checked against M0-D262's window readings; the new strings' widths come from the font file, not the window (M1-TV1 sees them).
  Not settled: why a burning star's light reads 0, M1-T2's to measure; §1.3 says what it may change.
  Ran on model=claude-opus-5-6 level=xhigh. Detail: tasks/M1-TC.md. My last call is the claim, verify.py plan_lint --claim; a NO-GO reopens this block. Next: M1-TB (Opus 5.6, xhigh).

## M1-TB · Task-size, token and rating pass · **PLAN** · Opus 5.6, xhigh · switch · (AFTER M1-TC)
- Status: DONE (2026-12-22 12:05, started 11:58)
- Carried flags: [M1-TP, 2026-12-22] M1-TR1 is woken (the lead, 2026-12-22) and too big as written: seven scopes, 14 plants, seven test files. Split it: conservation and age (8 plants, 21 h 29 min of the sweep) in one block, touch, fit, squeeze, endings and stages (6 plants, 16 h 29 min) in the other · [M1-TC, 2026-12-22] M1-TC filed M1-T8 after M1-T3 (the lead's answer on a fresh stroke's name had no builder): one file, two cases, one plant. Rated Sonnet 5.6, high by its type alone; rate and size it with the rest
- Read: this file (whole) + PLAYBOOK.md §0 (the rubric) and §2.1 (TB) + milestones/m0/reports/size_pass.md §4
- Deliver: PLAYBOOK §2.1 step 2 over Phases 0 and 1 → reports/size_pass.md: every `Deliver:` path grep-verified and counted, splits applied, `E` blocks marked, every open block rated by the rubric with its reason named, the `Gate rung:` line → Verify 1 (the edits); the report → none — the record M1-TG1 reads
- Verify: 1. `python3 tools/pb/plan.py lint --plan milestones/m1/m1_implementation_plan.md` · Pass: GO · Fail: NO-GO
- Adversarial: a pass that finds nothing because it opened nothing. The count of paths verified is in the report.
- Handoff: Phases 0 and 1 are sized and every open block is rated; the record is reports/size_pass.md. 72 Deliver: paths checked against the disk, 0 wrong. Verify 1, the plan lint: GO on linux-pc.
  With the lead's yes, one call of the question tool: M1-R1, M1-T5 and M1-TR1 cut in two (a and b); M1-T3 moved before M1-T2, which uses a string only M1-T3 makes legal; M1-T8 added to M1-TV1 and M1-V1; two Hazards lines on planted bugs.
  M1-TR1's «under 8 h» could not be met: the healthy runs alone take 11 h 34 min one after the other. The lead now makes them side by side at M1-TR1a (~2 h 11 min) and M1-TR1b (~3 h 37 min), and the sweep reads them. Not proven: that short runs turn all 14 plants red.
  Filed: M1-D6, four planted bugs that no longer fit the code and that M1-V1's sweep would refuse; it runs before M1-TR1a.
  Ratings: M1-T2 up to Opus 5.6, high (a defect whose cause is not measured); M1-T4 down to Sonnet 5.6, medium (an edit job). Ladder re-read today, unchanged. Gate rung: keep Opus 5.6, xhigh, on a record of two gate blocks.
  Authoring defect, 3 splits found: blocks were sized alone, not for what they need from later ones; flagged to M1-TG1. Block names in m1_contrat.md follow the T5 split, no clause changed.
  Ran on model=claude-opus-5-6 level=xhigh. Phase 0's commit gate is now the lead's. My last call is the claim, verify.py plan_lint --claim; a NO-GO reopens this block. Next: M1-R1a (Sonnet 5.6, high).

> **Commit gate (lead) — Phase 0** (the arms owed stay owed to M1-V1): `git add -A && git commit -m "M1 Phase 0: the tools moved, the plan red-teamed, the contract" && git push`

# Phase 1 — the black hole tried on paper and decided, and the walks' flaws fixed

## M1-R1a · Gas turning round the black hole — does a disk last, and what its friction costs · **BUILD** · Sonnet 5.6, high · switch · (AFTER M1-TB)
- Status: DONE (2026-12-22 13:15)
- Carried flags: [M0-TZ, 2026-12-21] star states kept for M1 when M0's runs were deleted (each a .bin with its .observers.json; for M1-R1a, R2, R3): the Giant with its black hole, build/d276/giant2/dumps/s_8700 (young, 2026-12-21) and build/td/giant/dumps/s_25416 (old, 2026-12-10, before M0-D285's gas flow); the Sun-like early and mid-life, build/m0-t124/life/dumps/s_5000 and s_68417; the ends of the Massive and the Sun-like, build/td/{massive,sun}/dumps; the Massive before its fall, build/d285/massive/dumps/s_20000 · [M1-TP, 2026-12-22] rotation_jets.md was measured at c_sb 400; assets/physics.json holds 12,800 today, so its speeds against light and its jet costs are stale. In M0-R14's lives, 1 % of rotational support removed the Massive's neutron star and 20 % stopped the collapse; the Giant was never spun
- Ask (verbatim): the lead, 2026-10-15: "in M1 id like to maybe try and do the light bending effect of a black hole and the light emission from friction in the accretion disk. Lets see if we can reproduce the kind of look there is in the movie "interstellar". Gravity lensing and all. ahh. its true that we're not in 3D... hum maybe we could only do the friction in the accretion disk or something... lets tell TZ about that so that he can write R tasks so we can figure out what well do." — then, on the friction heat: "alright lets tell TZ I want that after a research task" — 2026-12-21: "I'd like to try the spin and black hole pi if it degrades performance or takes too long to build, we quickly move to everyday chemistry stuff."
- Read: this file (rules + this task) + milestones/m0/reports/rotation_jets.md + milestones/m0/m0_contrat.md §1.4.1, §2.3, §2.6, §2.9 + docs/agent/physics.md § Gas flow and § Sinks + milestones/m0/tasks/M0-R14_probe/
- Deliver: reports/spin_disk.md, from runs of ≤ 10 min each in a scratch copy, no product code changed → Verify 1: **Measured** — gas set turning round the Giant's black hole: does a disk last, how many cells wide, how fast it drains or heats with no friction law at all, and the step's cost today on the RTX 5090 and the Quadro, on R25's dumps → Verify 2. The star spun from its birth is M1-R1b's. **Candidates** — a friction law for a thin sheet (constant or α), solved explicitly with its limit on Δt or implicitly beside P5, then the angular momentum ledger, spin at the drop, a Stir tool and a view that shows motion, from M0-R14's S1 to S5. **Cost** — each candidate in ms a step and in blocks, read against R25 → Verify 2
- Verify: 1. `grep -cE "^## (Problem|Measured|Candidates|Cost|Recommendation)$" milestones/m1/reports/spin_disk.md` · Pass: 5 · Fail: fewer.
  2. `grep -cE "^\|.*(RTX 5090|Quadro RTX 4000).*ms" milestones/m1/reports/spin_disk.md` · Pass: ≥ 4, a figure for each card today and with friction · Fail: fewer · Refusal: a card busy with another project's run — NOT RUN, named
- Adversarial: the scheme's own smearing already acts like friction. Measure it with the law off first, or the law gets the credit.
- Handoff: reports/spin_disk.md: turned by hand, the young state's disk lasts ≥ 82 t.u. (ring 6–32 cells); the old state's thin one is gone in ~38. α law +0.22 ms (RTX 5090) / +1.50 ms (Quadro) on the Giant, +1.2 / +1.1 %; α 0.01 does not show over the grid's own friction, 0.1 does.
  Filed M1-D7 above M1-R1b: spun gas ends the shipped run with a NaN (HLLC divides by 0). Every disk figure is from a scratch copy with a one-line guard (100 unspun steps bit-identical). Recommended: α law, explicit, within 64 cells.
  Not measured: the cost of spin's ledger and view, F3 (an estimate), the CPU twin with friction; jet costs in rotation_jets.md are stale (in the report). Verify 1: 5, Verify 2: 4; no scope, so no --claim.
  Scratch: /tmp/claude-1000/s/927219320334/scratchpad/scratch_M1-R1a (run dumps deleted); probe: tasks/M1-R1a_probe/. model=claude-sonnet-5-6 level=high. Next: M1-D7

## M1-D7 · Gas turning round a black hole stops the game with a non-finite energy · **BUILD** · Opus 5.6, high · switch · (AFTER M1-R1a)
- Status: DONE (2026-12-22 13:47)
- Blocks: M1-R1b
- Caused by: M0-D285
- Files: crates/sr-engine/shaders/hydro.wgsl:823 (`hll`'s star-state energy), crates/sr-physics/src/reference/hydro.rs:593 (the twin, the same formula), crates/sr-engine/shaders/sinks.wgsl `take`, milestones/m1/tasks/M1-R1a_probe/{make.py,common.py}, build/d276/giant2/dumps/s_8700.bin — all opened
- Read: this file (rules + this task) + reports/spin_disk.md § Problem + milestones/m0/m0_contrat.md §2.3.4
- Symptom (it would stop Phases 2 and 3 too): gas given a turning motion round the Giant's black hole ends the run with `SR-ERROR non-finite value in the state at step 8832, cell (397, 400), channel energy` (exit 5), 132 steps after the start, on the shipped build (RTX 5090; the scratch build on the Quadro too) · Repro: from the repo root, `mkdir -p build/m1-d7 && python3 -B milestones/m1/tasks/M1-R1a_probe/make.py spin build/d276/giant2/dumps/s_8700.bin build/m1-d7/spun.bin 64 1.0 && build/target/release/sandbox-reactions headless --scene preset:giant --load-dump build/m1-d7/spun.bin --steps 500 --adapter "RTX 5090" --out build/m1-d7/run` · Cause, measured: the HLLC energy flux computes `k.p.pi / mk`, mk = Σ(s_K − u_n) of the chosen side; with mk = 0, fac = 0 and Π/mk = ∞, so E = 0 × ∞ = NaN while mass and momentum stay finite. `select(k.p.pi / mk, 0.0, mk == 0.0)` alone removes it, and 100 steps from the unspun dump stay bit for bit (scratch copy, reports/spin_disk.md). Not measured: whether Σ or the sound speed is what makes mk zero; the twin (source only)
- Deliver: the flux finite at mk = 0 in the shader and the twin → Verify 1, 2 · a case in scope `sod` that builds such a face on the twin and on the GPU, red without the guard, and its plant → Verify 2
- Verify: 1. the Repro line above · Pass: `SR-HEADLESS DONE steps=500`, exit 0 · Fail: SR-ERROR.
  2. `python3 tools/pb/verify.py sod state --claim --task M1-D7` · Pass: GO, 20 and 12 cases or more · Fail: NO-GO, or fewer cases.
  3. `python3 tools/pb/verify.py --redarm sod --task M1-D7` · Pass: every plant RED · Fail: GREEN, or a refusal.
- Adversarial: a guard that also changes a flux with mk ≠ 0, or hides a face that should not exist. A dump 100 steps from the unspun state must keep its md5 (a223e2d431eb6af2cc5fc0c9376778e2 on the RTX 5090, 2026-12-22), and the case must show which of Σ or c is zero.
- Handoff: Spun gas no longer ends the run: when m_K = 0, `hll` returns the pressure alone (`wall`), its exact limit, in hydro.wgsl and the twin. Zero is c, not Σ: a cell's face Π rounds to 0 in f32 beside a cell the hole emptied (0/0, not Π/0).
  Linux-pc, RTX 5090: the Repro DONE at 500 steps (2,000 too), the old spun state DONE at 1,500; unspun, young Giant 100 steps, old Giant 300 and Massive 300 keep their md5. `sod` 21/21, two new cases along ±x and ±y; --redarm sod 6 of 6 RED, state 2 of 2 RED.
  Deviations: `wall` instead of the block's one-term guard, which is exact only when Π_K = 0; hll-swap and hll-for-hllc re-cut (their lines moved); docs/agent/physics.md and testing.md updated; state-renorm-skip re-cut here, not by M1-D6, on the lead's word « Yes fix it » (it alone had made the first claim NO-GO).
  Not acted on: Π is not bracketed as Σ is (M0-D44), the deeper cause, since that would move faces with m_K ≠ 0; m_L = m_R = 0 stays a loud NaN, no route to it found by reading; the other three stale plants are M1-D6's.
  Ran on model=claude-opus-5-6 level=high. My last call is the claim, verify.py sod state --claim; a NO-GO reopens this block. No commit. Detail: tasks/M1-D7.md. Next: M1-R1b (Sonnet 5.6, high).

## M1-R1b · The Giant spun from its birth — does it still leave a black hole with gas turning round it · **BUILD** · Sonnet 5.6, high · switch · (AFTER M1-R1a)
- Status: DONE (2026-12-22 14:43, started 13:49)
- Carried flags: [M1-R1a, 2026-12-22] a spun state dies in the shipped engine until M1-D7 is in (filed above you). tasks/M1-R1a.md has the probe scripts; read_run.py reads a run's disk. Speeds: the young hole's disk turns at up to about 40 cells/t.u. and lasts at least 82 t.u. when turned by hand · [M1-D7, 2026-12-22] M1-D7 is in: the engine runs spun gas; a scratch copy made from this tree needs no guard of its own
- Read: this file (rules + this task) + reports/spin_disk.md + milestones/m0/reports/rotation_jets.md + milestones/m0/tasks/M0-R14_probe/
- Deliver: reports/spin_disk.md gains § Spun from the start, from runs of ≤ 10 min each in a scratch copy, no product code changed: the Giant's cloud given a slow spin at the start, three strengths, 1 % of support the largest, each run to its ending (about 3 min each on the RTX 5090), beside the same cloud with no spin: does it still leave a black hole, how much gas turns round it, for how long? → Verify 1 · the line «Reached in play:» in that report's § Recommendation: yes, no, or only with spin given to the gas later → Verify 2
- Verify: 1. `grep -cE "^\| β [0-9.]+ \|.*(black hole|no black hole)" milestones/m1/reports/spin_disk.md` · Pass: ≥ 4, the cloud with no spin and one row for each strength · Fail: fewer.
  2. `sed -n '/^## Recommendation/,/^## /p' milestones/m1/reports/spin_disk.md | grep -c "Reached in play:"` · Pass: 1 · Fail: 0
- Adversarial: M0-R14 measured the Massive alone: 1 % took its neutron star away. A disk that only a dump set turning by hand can show is not one a player will meet; say so in the first line.
- Handoff: reports/spin_disk.md § Spun from the start: the Giant at β 0, 0.001, 0.003, 0.01 all end in a black hole; only 1 % leaves a disk (81 sb turning at the ending, 106 at t 206, 137 t.u. after the hole formed, end not seen), 17-30 cells across. «Reached in play: yes», from spin at the drop (S1, not built).
  Every spin was written by hand into the step-1 dump. Most of the disk is inside the 12 cells where the grid alone drains gas; one run each; not measured: its look or brightness, friction on it, spins above 1 %, the Massive.
  Verify 1: 4, Verify 2: 1; no scope, so no --claim. Kept for M1-R2: build/m1-r1b/ (2 dumps). Scratch: /tmp/claude-1000/s/332335697205/scratchpad/scratch_R1b. Detail: tasks/M1-R1b.md. model=claude-sonnet-5-6 level=high. Next: M1-R2 (Sonnet 5.6, high)

## M1-R2 · The black hole's look — bent light and a glowing disk in a flat world · **BUILD** · Sonnet 5.6, high · switch · (AFTER M1-R1b)
- Status: DONE (2026-12-22 15:00, started 14:48)
- Carried flags: [M1-TP, 2026-12-22] at the sandbox's own scale (G 1, c_sb 12,800) the Giant's hole, 6,881 sb, has 2GM/c² = 0.0001 cell, and light passing 10 cells away bends by 0.00002 rad: nothing a screen can show. The gas is swallowed within 2 cells (r_acc). So any visible bending is drawn at a chosen scale, and the report says so · [M1-R1a, 2026-12-22] a real dump of the hole with a disk round it is made by tasks/M1-R1a_probe/make.py (tasks/M1-R1a.md § A disk for M1-R2's pictures); without it every kept hole state has no turning gas · [M1-R1b, 2026-12-22] a disk the life made by itself, no hand on it after step 1: build/m1-r1b/s_19544.bin (the ending, 81 sb turning) and s_37000.bin (t 206, 106 sb), 17 to 30 cells across, with observers.json; far smaller than make.py's hand-made one (reports/spin_disk.md § Spun from the start)
- Ask (verbatim): M1-R1a's, whose first sentence is this block's.
- Read: this file (rules + this task) + reports/spin_disk.md + milestones/m0/reports/black_hole.md + milestones/m0/m0_contrat.md §1.11 + crates/sr-engine/shaders/{render,glow}.wgsl
- Deliver: reports/hole_look.md → Verify 1: what bending light around a hole means for a sheet seen from above, with its formula and source, then two to four looks — at least one seen from above and one tilted, as the lead picked for jets in M0-R14 — each saying which part is physics and which is drawing, its cost a frame on the Quadro, its blocks · one still picture of each look, made in a scratch copy from a real dump of the Giant's hole, in images/r2/ → Verify 2
- Verify: 1. `grep -cE "^## (Problem|Looks|Physics and drawing|Cost|Recommendation)$" milestones/m1/reports/hole_look.md` · Pass: 5 · Fail: fewer.
  2. `ls milestones/m1/images/r2/*.png | wc -l` · Pass: ≥ 2, one for each look named in the report · Fail: fewer
- Adversarial: a pretty ring that any black disc would get is a sticker. A look must change with the hole's mass and with the gas around it; show two masses.
- Handoff: reports/hole_look.md: three looks (A from above · B tilted 75° · C today's view + a tilted window), pictures images/r2/, path tables checked against closed forms; recommended C. Drawn scale is a choice: r_s 3 cells per 7,000 sb, ~30,000 x the sandbox's own.
  Lens pass on the Quadro, 1 sample: 0.02-0.33 ms a frame by size (4 samples full screen 1.06, over R25's 1 ms). Not in it: the render pass handing over temperature and turning, bloom, the browser. Block counts (3 · 4 · 3) are a judgement.
  Verify 1: 5, Verify 2: 3 pictures; no product code, so no scope and no --claim. Notes: tasks/M1-R2.md, probe tasks/M1-R2_probe/; scratch /tmp/claude-1000/s/291663941352/scratchpad/scratch_M1-R2. model=claude-sonnet-5-6 level=high.
  Next: M1-R3 (Sonnet 5.6, high), after the lead's desk run (register: Awaiting lead).

## M1-R3 · Where a frame's time goes, and what can be won · **BUILD** · Sonnet 5.6, high · switch · (AFTER M1-R2)
- Status: DONE (2026-12-22 15:43, started 15:09)
- Carried flags: · [M0-TW walk 1] an empty world at Max runs 8 to 10 frames a second, 84 steps a frame, about 110 ms: the step cost the controller times leaves out the overhead around each step; ×0.1 runs at ×0.08 with no «running» note; the same star at Max runs half as fast in a game left open for hours · [M0-V16] on the Quadro a frame costs about 13 ms beyond its steps (about 2.4 on the RTX 5090), its cause not separated · [M0-TJ2] the lead: «maybe later in another milestone will we optimize further but not now» — the levers M0-T124 named, the box cut to the star among them (−39.9 ms a step early in a life); shortcut jumps; the gravity cadence · [M1-TP, 2026-12-22] before the first run, hand the lead the desk run and wait for its number («Before the speed research (Recommended)», 2026-12-22): the command and the rebuild are in docs/agent/running.md § Measuring the UI; and one notch of a real mouse wheel, which must zoom by one step · [M1-TP, 2026-12-22] measured 2026-12-22 on linux-pc, 200 steps from each dump: the Giant with its black hole 18.2 ms a step on the RTX 5090 and 131 ms on the Quadro (heat 69, gas flow 51); the Sun-like mid-life 2.68 and 6.46. The Giant's active box is the whole 800 × 800 world, the Sun-like's 144 × 144 · [M1-TB, 2026-12-22] the third slowness, half the speed in a game left open for hours, needs a run of hours: hand the lead the command, or write what the source reading ruled out. The other two are read off the same frame split
- Read: this file (rules + this task) + milestones/m0/reports/top_speed.md § Routed + milestones/m0/reports/v16.md § Frame figures + docs/agent/time_control.md + milestones/m0/reports/walk1.md (TW-W9, TW-W16, TW-W27)
- Deliver: reports/speed.md → Verify 1: the frame's time split pass by pass, steps and the rest, on the RTX 5090 and the Quadro, for an empty world at Max, the Sun-like mid-life at ×0.1, ×1 and Max, and the Giant with its black hole at ×1 and Max (R25's dump), then the cause of each of the three flagged slownesses, or what was ruled out → Verify 1 · a table of levers — gain in ms, blocks, and whether it changes the physics → Verify 2. A lever that changes the physics is marked «asks the lead»
- Verify: 1. `grep -cE "^## (Problem|Measured|Causes|Levers|Recommendation)$" milestones/m1/reports/speed.md` · Pass: 5 · Fail: fewer.
  2. `sed -n '/^## Levers/,/^## /p' milestones/m1/reports/speed.md | grep -cE "^\|.*(changes nothing|asks the lead)"` · Pass: ≥ 4 · Fail: fewer
- Adversarial: a timing read while another project uses the card. Record the card's load beside every figure, and repeat the one that decides.
- Handoff: reports/speed.md: frame split on both cards, causes, 8 levers. Quadro's extra ms = the whole 7.7 MB summary copied back every frame (box only: Sun ×1 20 → 11 ms). Half speed = painted gas grows the box, not time open.
  Empty world at Max: the clock counts card time only, and P5 records 128 rounds with no gas. ×0.1 = owed per frame, not per second (as §1.8.3 writes). Recommended: L1, then L2+L3, all «changes nothing». Verify 1: 5 · 2: 8.
  Desk items, the lead's «run that yourself»: --measure-ui on Xvfb, RTX 5090 (the Quadro cannot present there): render_reserve_ms 1.267 now in assets/calibration.json. Wheel: one event, one step; xdotool's click is two (winit). Real mouse NOT PROVEN.
  Seen, not filed: a browser's wheel notch may zoom two (source only). Not run: an hours-long game; the window itself (bench only). The Quadro here is in a PCIe x1 link. Claim: measure_ui calibration bench desktop.
  Detail tasks/M1-R3.md; scratch /tmp/claude-1000/s/363407565979/scratchpad/scratch_M1-R3. model=claude-sonnet-5-6 level=high.
  Next: M1-TJ1 (Opus 5.6, xhigh).

## M1-TJ1 · Stop or go — spin and the black hole · **PLAN + LEAD answers** · Opus 5.6, xhigh · switch · (AFTER M1-R3)
- Status: DONE (2026-12-22 16:07, started 15:54)
- Carried flags: [M1-R2, 2026-12-22] The lead picked the look early, in M1-R2's session, 2026-12-22: «we go with c» — C, the world as today with a tilted window on the hole (reports/hole_look.md). M1-R2's reading: the look is picked; R25's go or stop is not yet said, since M1-R3's numbers are not in, so TJ1 asks only that and does not re-ask the look. · [M1-R3, 2026-12-22] reports/speed.md: today's step times equal M1-TP's (Sun 2.69 · 6.46 ms, Giant 18.1 · 131, RTX 5090 · Quadro), so R25's starting point stands. This box's Quadro sits in a PCIe x1 link: step times hold, frame times carry 11.5 ms of read-back
- Read: this file (rules + this task + Phases 2 to 4) + reports/{spin_disk,hole_look,speed}.md + m1_rules.md § R25
- Deliver: reports/stop_or_go.md: R25's four limits, each beside the research's number, then the pictures, from which the lead picks a look and says go or stop → Verify 2 · **go** — M1-TG1 and M1-TG2 flagged with the look and the friction law, R25's 10 days starting only at M1-TG1 → Verify 1 · **stop** — R25's stop: M1-TG1 and M1-TG2 N/A, the plan goes on at M1-T1 and then M1-TG3, M2's line in milestones.md brought forward → Verify 1
- Verify: 1. `python3 tools/pb/plan.py lint --plan milestones/m1/m1_implementation_plan.md` · Pass: GO · Fail: NO-GO.
  2. `grep -cE "^## (Numbers against R25|The lead's words|What follows)$" milestones/m1/reports/stop_or_go.md` · Pass: 3 · Fail: fewer
- Adversarial: numbers read kindly. An estimate that sits under a limit only by its thin basis is told to the lead as over.
- Handoff: Go. The lead, 2026-12-22: «Go, picture first (Recommended)». The record is reports/stop_or_go.md; detail in tasks/M1-TJ1.md.
  Order: the count of turning motion, spin at the drop, the window (look C), then friction with its strength picked on pictures, then Stir and the motion view if days are left. Flagged to M1-TG1 and M1-TG2; R25 has the go.
  Against R25, on linux-pc: Giant's step +1.2 % / +1.1 % (friction's pass, RTX 5090 / Quadro) and drawing 0.07 ms, both under. Nothing spins: +0.9 % on the Quadro, under; RTX 5090 told as over, the card being loaded by another program (the shipped build itself went 2.69 → 7.09 ms). 10 days: told as over, the whole plan about 9 days at M0's pace since 5 November (4.0 tasks a day, not 7.2); picture first, about 5.
  Found: on the 1 % spin's own disk, friction α 0.1 adds 12 % light and leaves 61 sb turning against 88 (20 t.u., one run each).
  Assumed: a reading of R25 counts only when the «off» runs agree within 1 % (m1_rules.md § R25), because of that load; reversible by deleting the line. No limit changed. No product code changed.
  Verify 1: GO · Verify 2: 3, both on linux-pc. Ran on model=claude-opus-5-6 level=xhigh.
  Next: M1-T1 (Sonnet 5.6, high).

## M1-T1 · Painting from and past the world's edge · **BUILD** · Sonnet 5.6, high · switch · (AFTER M1-TJ1)
- Status: DONE (2026-12-22 16:25, started 16:16)
- Carried flags: [M1-TC, 2026-12-22] ui_tools' case a_still_press_is_unchanged_and_the_world_edge_still_ends_one asserts the old rule in its last lines (left.rs, near line 973): re-cut them to m1_contrat.md §1.1, keep its first half
- Ask (verbatim): the lead, 2026-12-21, at M0-TW's walk 6: «M1 makes it paint (Recommended)» for a press begun outside the world, «Send to M1 (Recommended)» for a flick released past the edge
- Read: this file (rules + this task) + m1_contrat.md (its clause) + milestones/m0/reports/walk6.md (TW6-W2, TW6-W3) + crates/sr-app/src/ui/left.rs:480-600 + crates/sr-app/src/desktop.rs:600-660
- Deliver: a press begun on the black margin and dragged in paints from the cell where it enters → Verify 1 · a stroke released past the edge paints up to the edge → Verify 1 · in crates/sr-app/src/ui/left.rs and desktop.rs, two cases in the `ui_tools` scope, two plants tests/plants/tools-edge-in.patch and tools-edge-out.patch (new) with their entry in tools/pb/verify.json → Verify 2
- Verify: 1. `python3 tools/pb/verify.py ui_tools --task M1-T1` · Pass: GO, at least 28 cases · Fail: NO-GO.
  2. `python3 tools/pb/verify.py --redarm ui_tools --task M1-T1` · Pass: both new plants RED · Fail: one GREEN
- Adversarial: a press on a panel dragged over the world must still paint nothing. Test it beside the margin's press.
- Handoff: A press from the margin paints from where it enters; a stroke past the edge, held or released, paints to the edge, a zoomed view's too; side panels, bars and Glow's colour bar still paint nothing (contract §1.1). ui_tools 28/0/0, 8/8 plants RED, clippy clean, wasm check OK, laserax-ai, claim as my last call.
  Margin presses are told by position (egui gives them to no world widget): left.rs `Centre`, `Hold::stroke(now, button, &centre)`; desktop.rs builds it. Plants: tools-edge-in/out new, stroke-head-lost and tail-lost re-cut.
  Readings: a press made while armed or under the Clear dialog stays dead if held after; button down with no pointer position keeps the press, painting restarts where it returns. The old world-edge case is renamed, first half unchanged.
  NOT PROVEN (synthetic): no real mouse, window or browser; egui events with no window. Still stale, not mine (M1-D6's): capture-paint-ignored, capture-zoom-ignored, no-grav-work.
  Model claude-sonnet-5-6, level high. Detail: tasks/M1-T1.md. Next: M1-T3 (Sonnet 5.6, high).

## M1-T3 · The age line when a stage's clock stands still · **BUILD** · Sonnet 5.6, high · switch · (AFTER M1-T1)
- Status: DONE (2026-12-22 16:36, started 16:32)
- Carried flags: · [M0-TW walks 1 to 6] «1 s ≈ 0.00 milliseconds» while the age stands for minutes, from the iron core to the neutron star · [M0-TZ] source reading only: as specified — an iron core lasts about a day in the age table (crates/sr-physics/src/observe/age.rs, `tau_row`) and a timed stage stops at its end, so the rate is truly 0 and the words are what is wrong
- Read: this file (rules + this task) + m1_contrat.md (the string) + crates/sr-app/src/ui/right.rs:85-120 + crates/sr-app/src/format.rs:125-150 + crates/sr-app/tests/strings.rs
- Deliver: the contract's words in place of a rate that rounds to zero, in right.rs → Verify 1 · both rows of m1_contrat.md §4.1 in crates/sr-app/src/strings.rs (`star.surface_dark` is used by M1-T2, right after) → Verify 1 · crates/sr-app/tests/strings.rs reads M1's string table on top of M0's, m1_contrat.md added to `strings`' paths → Verify 1 · a plant (new) → Verify 2
- Verify: 1. `python3 tools/pb/verify.py ui_star strings formats --task M1-T3` · Pass: GO · Fail: NO-GO.
  2. `python3 tools/pb/verify.py --redarm ui_star --task M1-T3` · Pass: the new plant RED · Fail: GREEN
- Adversarial: a paused game also has a rate of 0 and shows no such line today. Both cases, side by side.
- Handoff: Done on linux-pc (model claude-sonnet-5-6, level high): a rate under 0.01 ms/s reads «Age stands still until the next stage» (ui/right.rs); both M1 §4.1 rows are in strings.rs, and `strings` reads M1's table over M0's. Verify 1 GO (ui_star 20 · strings 3 · formats 23); Verify 2: ui_star 5/5 RED, new plant star-rate-still-as-zero included; 2 older plants my edit staled (star-rate-while-paused, star-hole-surface) re-cut.
  Deviation: right.rs also withholds the rate before two instants and after 1 s with no frame (§1.4 row 2): AgeClock::rate returns 0 there, against its own «None before two instants» (age.rs, source reading; not edited).
  NOT PROVEN (synthetic): not seen on a real star's life or in the window. Stale, left to M1-D6: capture-paint-ignored, capture-zoom-ignored, no-grav-work.
  Next: M1-T2, at the rung its heading names.

## M1-T2 · «Surface» stops dropping to 10 K · **BUILD** · Opus 5.6, high · switch · (AFTER M1-T3)
- Status: DONE (2026-12-22 16:58, started 16:42)
- Carried flags: · [M0-TW walks 1 to 6] «Surface: 10.0 K» for one read on a burning star, on 28 of 153 reads of the Massive in walk 6, and in walk 4 for eight reads in a row, exactly while a second object showed · [M0-TZ] source reading only: `surface_temperature_sb` gives 0 when the light is not positive and `surface_kelvin` floors that at 10 K (crates/sr-physics/src/observe/translate.rs:182, 213); the light outside every object goes whole to the nearest one (crates/sr-physics/src/observe/tracker.rs, `credit_light`), so a second object can take a star's halo light and leave it none · [M1-T3, 2026-12-22] [M1-T3] star.surface_dark is already in crates/sr-app/src/strings.rs, and the `strings` scope reads m1_contrat.md §4.1 over M0's: use the key, add no row
- Read: this file (rules + this task) + m1_contrat.md (its clause) + milestones/m0/reports/walk4.md (TW4-W24, TW4-W26) + the two functions above + docs/agent/readouts.md § Objects
- Deliver: the cause measured on a dump or a replay that shows the drop, one line in the handoff → none — evidence · the panel shows what the contract's clause says in such a frame, the fix in tracker.rs or in crates/sr-app/src/ui/right.rs, wherever the cause is → Verify 1 · a case with two objects and a halo, a plant (new) → Verify 2 · docs/agent/readouts.md's line → none — read by M1-V1
- Verify: 1. `python3 tools/pb/verify.py objects ui_star strings --task M1-T2` · Pass: GO, one case more than `objects` or `ui_star` expected when this block started · Fail: NO-GO.
  2. `python3 tools/pb/verify.py --redarm <the scope of the new plant> --task M1-T2` · Pass: RED · Fail: GREEN
- Adversarial: hiding the zero instead of finding it. A star that truly stops shining, a cooling remnant, must still read cold.
- Handoff: Done on linux-pc. Cause, measured on real stars replayed frame by frame (RTX 5090): a step whose heat solve is carried into the next frame put its time in one frame and its light in the next, so both read no light. All 170 dark frames were that; with the fix the same starts show none. The powers are now divided by the time of the steps that ended in the frame, and a frame that ended none keeps the last ones.
  The walks' runs of reads with a second object are another cause: the ejecta fill the world and all the light leaves through their own blocks. By §1.3 an object's own light stays its own, so the neutron star reads «Surface: no light» for about 1,100 steps there. `credit_light` was not the cause: unchanged, no line in §0.3.
  Verify 1 GO: objects 34, ui_star 22 (one and two new cases), strings already GO. Verify 2: objects 13/13 and ui_star 7/7 RED, new plants star-held-step-dark (both scopes) and star-dark-as-ten-kelvin. star-rate-while-paused and star-hole-surface re-cut, staled by my edit. ui_banner and classify GO.
  Deviation: the fix is in tracker.rs, but watch.rs and banner.rs pass it on, so the slow-down's observers get it too: the two must see the same frames. In the window the stages no longer read zero burning around a held step; headless is unchanged.
  Found, filed as M1-D8: observe_run is red (14 of 15), and was without my change; the test never followed M0-D256. Flags left on M1-D1 (the same split) and M1-T8 (`Stars::update` renamed).
  NOT PROVEN (synthetic) for the panel's words: not seen in the window. Not acted on: crates/sr-engine/src/bench.rs:451 still feeds the old call; it reads events only. Stale plants left to M1-D6: capture-paint-ignored, capture-zoom-ignored, no-grav-work.
  Ran on model=claude-opus-5-6 level=high. My last call is the claim, verify.py objects ui_star strings --claim; a NO-GO reopens this block. No commit. Detail: tasks/M1-T2.md. Next: M1-D8 (Sonnet 5.6, high).

## M1-D8 · A readouts check has been red since the age clock learnt to read a fuel's spending · **BUILD** · Sonnet 5.6, high · switch · (AFTER M1-T2)
- Status: TODO
- Blocks: M1-V1 (its loop runs `observe_run`)
- Caused by: M0-D256
- Files: crates/sr-engine/tests/gpu/observe.rs:578-624, crates/sr-engine/src/watch.rs:55-97 (`Star`) and :470-500 (where it is filled), crates/sr-physics/src/observe/age.rs:195-235 — opened by M1-T2
- Read: this file (rules + this task) + the files above + milestones/m0/m0_contrat.md §0.5 [M0-D256]
- Symptom: `observe::the_four_readouts_are_the_librarys_for_the_last_frame` fails at observe.rs:617: the Watch's age 28,500,993.9 years, the test's own clock 999,998.8 (RTX 5090); red without M1-T2's change too (Quadro: 26,873,793.7 against 1,000,000.0). `observe_run` was last green at M0-D254 · Repro: `python3 tools/pb/verify.py observe_run --task M1-D8`, 4 min on a loaded linux-pc · Cause, measured: the test feeds its clock objects with a mass and a central hydrogen but no `spend_c`, which since M0-D256 bounds how fast a fuel ages the star, so its clock stands still; given an unlimited `spend_c` it reads 28,937,365.1. The per-frame `Star` record does not carry `spend_c`, so the test has nothing to feed
- Deliver: the test's clock fed the frame's own `spend_c`, by a field on `Star` (serialised nowhere new: check summary.json's keys stay as they are) → Verify 1 · the two ages equal bit for bit, as the test asks, its assertion not loosened → Verify 1
- Verify: 1. `python3 tools/pb/verify.py observe_run --task M1-D8` · Pass: GO, 15 cases · Fail: NO-GO.
  2. `python3 tools/pb/verify.py --redarm observe_run --task M1-D8` · Pass: `age-not-carried` RED · Fail: GREEN
- Adversarial: a tolerance wide enough to pass, or an unlimited `spend_c` in the test, would hide a Watch that feeds its clock wrongly.
- Handoff: <placeholder>

## M1-T8 · A just-painted stroke reads «Gas cloud» first · **BUILD** · Sonnet 5.6, high · switch · (AFTER M1-T2)
- Status: TODO
- Ask (verbatim): the lead, 2026-12-22, at M1-TC: «Gas cloud» at first (Recommended), shown as «It reads «Gas cloud» until it has stayed cold and still for 10 units of game time (about 8 seconds at ×1), then «Failed star». […] The age starts small too. Display only, no physics change.»
- Carried flags: · [M0-TW walk 4] a painted stroke reads «Failed star: too light to ignite … Age: 120 million years» about one second in (walk4.md, TW4-W10) · [M1-TC] source reading only: `Stars::remnants` already keeps the sim time a remnant stage was first shown, but `Stars::update` banks the age before it updates that map · [M1-T2, 2026-12-22] `Stars::update` is now a test-only wrapper: the window calls `Stars::update_ended`, where the age is banked before the remnants map; right.rs's line numbers moved by about 15
- Read: this file (rules + this task) + m1_contrat.md §1.5 and its row in §5 + crates/sr-app/src/ui/right.rs:120-226 and 305-335
- Deliver: the panel's stage and the age's stage by the contract's §1.5, in crates/sr-app/src/ui/right.rs alone → Verify 1 · a case that follows one light object through 9, 11 and 20 t.u., and one whose gas showed a collapse first → Verify 1 · a plant tests/plants/star-failed-at-once.patch (new) with its entry in tools/pb/verify.json → Verify 2 · docs/agent/readouts.md's line → none — read by M1-V1
- Verify: 1. `python3 tools/pb/verify.py ui_star --task M1-T8` · Pass: GO, two cases more than `ui_star` expected when this block started · Fail: NO-GO.
  2. `python3 tools/pb/verify.py --redarm ui_star --task M1-T8` · Pass: the new plant RED · Fail: GREEN
- Adversarial: changing the tracker instead of the panel moves the calibration's endings and the ⏱ scopes. crates/sr-physics stays untouched.
- Handoff: <placeholder>

## M1-D1 · «Mass» falls by a third in one read when a star's cloud splits · **BUILD** · Opus 5.6, high · switch · (AFTER M1-T8)
- Status: TODO
- Carried flags: [M1-T2, 2026-12-22] the same split leaves the neutron star with no light: from step 25,500 to 26,500 of build/d296/gpu/life28400 all the light leaves through the second object's own blocks (the ejecta, spread over the whole world), so the panel reads «Surface: no light» for about 1,100 steps; if the cloud stays the star's, its light does too (tasks/M1-T2.md)
- Blocks: nothing
- Caused by: unknown
- Files: crates/sr-physics/src/observe/tracker.rs (1,730 lines: an object is its touching blocks above a density) — not opened past `credit_light`; the task confirms
- Read: this file (rules + this task) + milestones/m0/m0_contrat.md §1.9.2 + docs/agent/readouts.md § Objects + milestones/m0/reports/walk6.md (TW6-W12) + milestones/m0/reports/walk4.md (TW4-W26)
- Symptom: on the Massive's neutron star «Mass» goes 4.15 → 2.76 Suns between two reads (steps 26,235 and 26,384), with the select hint for nine reads; the same split in walks 3, 4 and 5 · Suspected cause: the cloud round the remnant drops under the object density along a line and becomes a second object, so mass that is still there leaves the star's count
- Deliver: the split measured on a replay of that window (a stage dump and 400 steps, under 10 min): is the lost third still bound to the star? → none — evidence, in the handoff · if it is, it stays in the star's mass, by the smallest change to the tracker, with a case and a plant → Verify 1, 2 · if it is not, the readout says so, in words the lead picks → Verify 1
- Verify: 1. `python3 tools/pb/verify.py objects classify ending --task M1-D1` · Pass: GO, with the new case · Fail: NO-GO.
  2. `python3 tools/pb/verify.py --redarm objects --task M1-D1` · Pass: the new plant RED · Fail: GREEN
- Done when: on linux-pc the replay's mass moves by no more than 5 % between two frames, or the lead ruled otherwise. The ⏱ scopes it could move are named (R26)
- Adversarial: two real stars that drift apart must still read as two.
- Handoff: <placeholder>

## M1-D2 · «Core» swings by a factor of a hundred from one read to the next on a neutron star · **BUILD** · Opus 5.6, high · switch · (AFTER M1-D1)
- Status: TODO
- Blocks: nothing
- Caused by: unknown
- Files: crates/sr-physics/src/observe/translate.rs (the temperature scale), crates/sr-physics/src/reference/{hydro,heat}.rs and their shaders — not opened; the task confirms
- Read: this file (rules + this task) + milestones/m0/m0_contrat.md §1.10.2, §2.7 + milestones/m0/reports/walk5.md (TW5-W12) + milestones/m0/reports/held_core.md
- Symptom: at the same density and mix the neutron star's centre reads 33.7 million, then over 3.3 billion kelvins (walk 5); the Giant's core did the same in walk 4 · Suspected cause: a small real swing of the cell's heat, stretched by a scale that is very steep there; or a real saw-tooth from the floor
- Deliver: the cell's heat step by step over 200 steps, in the sandbox's own units and in kelvins, which says which of the two it is → none — evidence, in the handoff · then the smallest fix on that side, with a case and a plant → Verify 1, 2 · a swing that is real physics goes to the lead with its price, and nothing is smoothed over it → none — the lead's answer
- Verify: 1. `python3 tools/pb/verify.py held_core readouts --task M1-D2` · Pass: GO, with the new case · Fail: NO-GO.
  2. `python3 tools/pb/verify.py --redarm <the scope of the new plant> --task M1-D2` · Pass: RED · Fail: GREEN
- Done when: on linux-pc two reads 100 steps apart differ by less than a factor of 2 on the same dump, or the lead ruled otherwise
- Adversarial: an average that also hides a real collapse. The core's fall before a supernova must still show.
- Handoff: <placeholder>

## M1-D3 · One dark cell on the neutron star, a different one each time · **BUILD** · Opus 5.6, high · switch · (AFTER M1-D2)
- Status: TODO
- Carried flags: [M0-TZ, 2026-12-21] tasks/M0-D292.md and M0-D296.md name build/d287, deleted on the lead's word. The one dump they start from is kept: build/kept_d286_d287/d287/dumps/s_23700.bin, with its observers file; M0-D296's life from there, every 100 steps, is in build/d296/gpu/life28400/dumps
- Ask (verbatim): the lead, 2026-12-21, at M0-TW's walk 6: «Send to M1 (Recommended)»
- Blocks: nothing
- Caused by: unknown
- Files: crates/sr-physics/src/reference/hydro.rs and crates/sr-engine/shaders/hydro.wgsl (`face_work`) — a source reading by M0-TW, not a measurement
- Read: this file (rules + this task) + milestones/m0/reports/walk6.md (TW6-W11) + milestones/m0/tasks/M0-D292.md + milestones/m0/tasks/M0-D296.md + milestones/m0/reports/face_work_share.md
- Symptom: three of five looks at the Massive's remnant show one dark cell: held at 986 K, held at 1,010 K, and a free cell at 10.0 K beside the centre, its neighbours at millions · Suspected cause: when neither side of a face can pay gravity's work, the rest is shared by density and one cell is driven to the floor; not measured
- Deliver: the pass that cools the cell, found on a replay from a dump just before it (under 10 min) → none — evidence, in the handoff · the smallest fix, on the CPU twin first and then the shader, with a case and a plant → Verify 1, 2
- Verify: 1. `python3 tools/pb/verify.py face_work held_core twin cpu_gpu --task M1-D3` · Pass: GO, with the new case · Fail: NO-GO.
  2. `python3 tools/pb/verify.py --redarm face_work --task M1-D3` · Pass: the new plant RED · Fail: GREEN
- Done when: on linux-pc no cell within three cells of the remnant's centre reads under 5,000 K on five dumps spread over 7,000 steps. The ⏱ scopes it could move are named (R26)
- Adversarial: M0 fixed this family four times, and each fix moved the cold cell elsewhere. Look at every cell round the core, not at the one that was dark. After two failed tries, stop and tell the lead what it costs.
- Handoff: <placeholder>

## M1-T4 · A Heat and Cool gentle enough to use · **BUILD** · Sonnet 5.6, medium · switch · (AFTER M1-D3)
- Status: TODO
- Sizing: E
- Carried flags: · [M0-TW walk 3] one second of Heat takes a 3,960 K cell past 3.3 billion K, a 0.3 s tap takes a star's core from 1.44 to 87.1 million K; the lead, 2026-12-15: «Keep, tune in M1 (Recommended)» · [M0-TW walk 5] Heat along a fast stroke is invisible, +2 to 6 K
- Read: this file (rules + this task) + m1_contrat.md (the strength the lead picked) + milestones/m0/tasks/M0-D262.md + crates/sr-app/src/ui/left.rs:465-600 and 814-836 + crates/sr-app/src/desktop.rs:1395-1416 + crates/sr-engine/src/step/edit.rs:320-345
- Deliver: the ruled strength, one constant and one function of the tool and its share in ui/left.rs, called in `Sim::edit` and `Sim::stroke` (desktop.rs) where the share goes to the engine, without a changed key in assets/physics.json, which would make the calibration stale (Hazards) → Verify 1, 3 · the case at left.rs:816 that holds the old figure brought to the new one, at 30, 60 and 390 frames a second, a plant tests/plants/tools-heat-full-strength.patch (new) → Verify 2 · docs/agent/physics.md § Player edits → none — read by M1-V1
- Verify: 1. `python3 tools/pb/verify.py ui_tools edits --task M1-T4` · Pass: GO · Fail: NO-GO.
  2. `python3 tools/pb/verify.py --redarm ui_tools --task M1-T4` · Pass: the new plant RED · Fail: GREEN.
  3. `git diff --stat -- assets/` · Pass: empty · Fail: any line
- Adversarial: a hold must do the same at 30, 60 and 390 frames a second, as M0-D262 made it.
- Handoff: <placeholder>

## M1-T5a · The web page says what it is doing — step, time, stage and ending · **BUILD** · Sonnet 5.6, high · switch · (AFTER M1-T4)
- Status: TODO
- Read: this file (rules + this task) + m1_contrat.md §3.1, §3.2 and G-LIFE's row in §5 + docs/agent/running.md § The web build + web/smoke.mjs + tests/web/check.sh + crates/sr-app/src/web.rs + crates/sr-app/src/desktop.rs:183-210 and 405-440 + crates/sr-app/src/ui/right.rs:60-80 and 305-335
- Deliver: m1_contrat.md §3.1's five attributes beside `srState`, srEnding among them, in crates/sr-app/src/web.rs and desktop.rs, the stage's and the ending's ids read from ui/right.rs → Verify 1 · §3.2's URL parameter `slowdown=off` in the same two files, any other value an error that names it → Verify 1 · a `life-start` case, from the drop to the first light, in web/smoke.mjs, tests/web/check.sh and tools/pb/verify.json → Verify 1 · its plant tests/plants/web-stage-unreported.patch (new) → Verify 2 · docs/agent/running.md's attributes → none — read by M1-V1
- Verify: 1. `python3 tools/pb/verify.py web --task M1-T5a` · Pass: GO, 7 cases · Fail: NO-GO.
  2. `python3 tools/pb/verify.py --redarm web --task M1-T5a` · Pass: the new plant RED · Fail: GREEN
- Adversarial: an attribute written once and never again reads as alive. The case reads `srStep` twice, 5 s apart, and it must have risen.
- Handoff: <placeholder>

## M1-T5b · A script that plays a life in the browser and reads it · **BUILD** · Sonnet 5.6, high · switch · (AFTER M1-T5a)
- Status: TODO
- Read: this file (rules + this task) + m1_contrat.md §3.1 to §3.3 + docs/agent/running.md § The web build + web/smoke.mjs + M1-T5a's handoff
- Deliver: web/life.mjs (new) by m1_contrat.md §3.3: opens the page with a preset at Max, writes one line every 5 s to a log, stops at the ending or at `--minutes`, says GO only when an ending was read → Verify 1, 2 · its call in docs/agent/running.md → none — read by M1-V1
- Verify: 1. `python3 tools/pb/launch.py start web && node web/life.mjs --preset giant --minutes 3 --log milestones/m1/logs/M1-T5b.life.log; python3 tools/pb/launch.py stop web` · Pass: the log's `step=` rises from line to line, and the verdict is NO-GO, `no ending in 3 min` · Fail: GO with no ending, or a step that stands. An ending inside the 3 minutes is GO, and the run is made again with `--minutes 1`.
  2. `grep -cE "^life [0-9.]+ step=[0-9]+ time=[0-9.]+ fps=[0-9]+ stage=[a-z_]* ending=[a-z_-]+ visible=(yes|no)$" milestones/m1/logs/M1-T5b.life.log` · Pass: ≥ 12 · Fail: fewer
- Adversarial: a hidden page may be slowed by Chrome itself, and that is not what a visitor sees. Say in the log whether the page was visible to Chrome, and on which card it drew.
- Handoff: <placeholder>

## M1-T6 · Three lives in Chrome, measured · **BUILD** · Sonnet 5.6, high · switch · (AFTER M1-T5b)
- Status: TODO
- Read: this file (rules + this task) + docs/agent/running.md § The web build + the log format M1-T5b left (m1_contrat.md §3.3)
- Deliver: the lead's command for the three presets to their endings, one after the other, with its time from a 3-minute run → none — the lead's run, over 10 min [NOT RUN — for you] · reports/web_life.md: each life's ending, its wall time, frames a second early, mid-life and at the ending, beside the desktop's on the same card, and memory at the start and at the end → Verify 1 · each thing that is broken a D, each thing that is slow a flag to M1-TG3 → none — the lint reads them
- Verify: 1. `grep -cE "^\| (Sun-like|Massive|Giant) " milestones/m1/reports/web_life.md` · Pass: 3, each with an ending or the reason it has none · Fail: fewer
- Adversarial: a life that ends on the RTX 5090 says little about a visitor's PC. Read one life on the Quadro as well, or say it was not.
- Handoff: <placeholder>

## M1-D6 · Four planted bugs no longer fit the code, and the phase's sweep would refuse them · **BUILD** · Sonnet 5.6, high · switch · (AFTER M1-T6)
- Status: TODO
- Carried flags: [M1-D7, 2026-12-22] hydro.wgsl's lines moved down by 5 below `hll` (your 1273-1275); still the same four stale plants after M1-D7 · [M1-D7, 2026-12-22] state-renorm-skip is re-cut and proven RED (the lead's word): three of your four are left, no-grav-work, capture-paint-ignored, capture-zoom-ignored; your Verify 2 on `state` is already met
- Blocks: M1-TR1a (`no-grav-work` is one of its eight plants)
- Caused by: unknown — `no-grav-work` by a commit after b98a8466 (it fits there and not at a35ba1cd), the other three before b98a8466
- Files: tests/plants/{no-grav-work,state-renorm-skip,capture-paint-ignored,capture-zoom-ignored}.patch, and the code each names: crates/sr-engine/shaders/hydro.wgsl:1273-1275, crates/sr-engine/shaders/floors.wgsl:123 and :298, crates/sr-app/src/desktop.rs:273-287 — all opened
- Read: this file (rules + this task) + the four patches + the lines above
- Symptom: M1-V1's sweep would end NO-GO, a stale plant being refused: the runner says `stale … its anchor occurs 0 times in the file … refused, never armed` for `conservation`'s no-grav-work, `state`'s state-renorm-skip and `capture`'s capture-paint-ignored and capture-zoom-ignored · Repro: Verify 1, which prints 9 on 2026-12-22 on linux-pc, each plant named more than once · Cause, measured: the lines round each planted change were edited since (hydro.wgsl's `face_work` calls carry more arguments; desktop.rs's `edit` takes a share). M0-D277, M0-D290 and M0-D293 saw the `capture` pair and left it
- Deliver: the four patches re-cut on the code as it reads, each planting the same bug as before, and any other plant Verify 1 names by then → Verify 1, 2
- Verify: 1. `python3 tools/pb/verify.py list | grep -c " · stale - "` · Pass: 0 · Fail: any other number.
  2. `python3 tools/pb/verify.py --redarm state --task M1-D6`, then `capture` the same way · Pass: the three re-cut plants RED · Fail: GREEN, or a refusal. `no-grav-work` is armed by M1-TR1a.
- Adversarial: a patch that lands but plants nothing, or another bug. Read each re-cut diff against the old one, removed line for removed line.
- Handoff: <placeholder>

## M1-TR1a · The sweep made short, 1 of 2 — `conservation` and `age` · **BUILD** · Sonnet 5.6, high · switch · (AFTER M1-D6)
- Status: TODO
- Carried flags: [M1-TB, 2026-12-22] the runner already takes a narrower run for a plant alone: its own `cmd` in tools/pb/verify.json (PLAYBOOK §A.2, «A plant's own `cmd`»), the scope's whole run kept for the healthy arm; no plant uses it yet. The healthy arm is 2 h 08 min for `conservation`, 2 h 11 min for `age` (M0-V16-r2's loop), so it runs once, before the plants, and the sweep reads that pass
- Read: this file (rules + this task) + docs/agent/testing.md (the rows `conservation`, `age`) + m1_rules.md § R26 + milestones/m0/reports/test_time_1.md
- Deliver: each of the eight plants of `conservation` (5) and `age` (3) armed on the shortest run that turns it red — a dump and a window, or the one case it breaks — through its own `cmd`, the scope's whole run unchanged → Verify 1, 2, 3 · a plant that no short run turns red stays long, named with its time → none — the handoff
- Verify: 1. after the last edit, the lead's run, `python3 tools/pb/verify.py conservation age --force --task M1-TR1a` [NOT RUN — for you] ~2 h 11 min — basis: `age`, the longer of the two, took 7,832 s beside the others in M0-V16-r2's loop on linux-pc · Pass: GO, 7 and 4 cases · Fail: NO-GO, or fewer cases.
  2. `python3 tools/pb/verify.py --redarm conservation --task M1-TR1a`, then `age` the same way · Pass: every plant RED · Fail: GREEN; an arm over 10 min is the lead's.
  3. `python3 tools/pb/verify.py --redarm --moved --eta --task M1-TR1a | grep -E "^(conservation|age) "` · Pass: no healthy arm on either line, or no line at all, the plants proven · Fail: `the clean copy` still named
- Pass: the eight arms of Verify 2 add up to under 2 h 20 min in logs/loop_times.jsonl, against 17 h 10 min for the same eight on 2026-12-22's estimate. Fail: more
- Adversarial: a short run that goes red for another reason than the planted bug. The failing check must be the one the plant names.
- Handoff: <placeholder>

## M1-TR1b · The sweep made short, 2 of 2 — `touch`, `fit`, `squeeze`, `endings` and `stages` · **BUILD** · Sonnet 5.6, high · switch · (AFTER M1-TR1a)
- Status: TODO
- Carried flags: [M1-TB, 2026-12-22] `touch`, `fit` and `squeeze` have one command, so a plant narrows through its own `cmd`, as in M1-TR1a; `endings` and `stages` have cases, so a plant names its `case`, or a new short case, and a `cmd` is refused there. The healthy arms: 3 h 37 min `touch`, 2 h 18 min `fit`, 1 h 21 min `squeeze` (M0-V16-r2's loop); `stages`' own is proven
- Read: this file (rules + this task) + M1-TR1a's handoff + docs/agent/testing.md (the rows `touch`, `fit`, `squeeze`, `endings`, `stages`) + m1_rules.md § R26
- Deliver: each of the six plants — `edit-ignored`, `preset-wide`, `q-h-tiny`, `fate-swap`, `stage-hold-one`, `stage-hold-long` — armed on the shortest run that turns it red, the scopes' whole runs unchanged → Verify 1, 2, 3 · a plant that no short run turns red stays long, named with its time → none — the handoff · R26's last figures brought up to date in m1_rules.md → none — read by M1-V1
- Verify: 1. after the last edit, the lead's run, `python3 tools/pb/verify.py touch fit squeeze endings stages --force --task M1-TR1b` [NOT RUN — for you] ~3 h 37 min — basis: M0-V16-r2's whole forced loop, these five side by side in it, on linux-pc · Pass: GO, 2, 3, 5, 8 and 3 cases · Fail: NO-GO, or fewer cases.
  2. `python3 tools/pb/verify.py --redarm <scope> --task M1-TR1b`, once for each of the five · Pass: every plant RED · Fail: GREEN; an arm over 10 min is the lead's.
  3. `python3 tools/pb/verify.py --redarm --moved --eta --task M1-TR1b | tail -2` · Pass: under 8 h, against 41 h 50 min on 2026-12-22 · Fail: more
- Adversarial: a short run that goes red for another reason than the planted bug. The failing check must be the one the plant names.
- Handoff: <placeholder>

## M1-TV1 · UI/UX pass — the star panel, the edge and the tools · **BUILD** · Sonnet 5.6, high · switch · (AFTER M1-TR1b)
- Status: TODO
- Carried flags: [M1-T1, 2026-12-22] a capture's paint action edits cells directly and never goes through left::Button, so it cannot show §1.1's margin press or flick past the edge; both are unproven with a real pointer (tasks/M1-T1.md)
- Read: this file (rules + this task) + docs/agent/running.md § Captures + m1_contrat.md
- Deliver: every state Phase 1 changed captured into images/tv1/ and looked at — a star with a second object beside it, an iron core's age line, a just-painted stroke at 5 and at 12 units of game time (its name and its age), strokes from and past each edge, one second and one tap of Heat, the neutron star at zoom 8 — each filed as a D, flagged for the lead or passed with one line → Verify 1 · a page with only the captures that need the lead's eyes, the remarks verbatim in reports/review1.md, then triaged → Verify 1
- Verify: 1. `ls milestones/m1/images/tv1/*.png | wc -l` · Pass: ≥ 11, one for each state above, every one named in tasks/M1-TV1.md · Fail: fewer, or a capture with no verdict
- Pass: every state captured, looked at and triaged. Fail: a state missing, or a remark not tied to a capture
- Adversarial: the neutron star's dark cell and the core's swing move with time; one still that looks right proves nothing. Take five, spread over the life.
- Handoff: <placeholder>

## M1-V1 · Validation — Phase 1, and what M0 left owed · **CHECK** · Opus 5.6, xhigh · switch · (AFTER M1-TV1)
- Status: TODO
- Carried flags: · [M0-TE-V13.1, M0-TW] owed from M0: 12 plant arms by the harness's count, plus `stage-hold-one` and `stage-hold-long`; M0's forced loop on its last tree (M0-V17-r2, never run) and `touch age` after M0-D270 — this block's sweep and forced loop discharge all four · [M0-TH-adopt-c] the v13.1 runner's 'after' durations, against M0-V16-r2's loop of 3 h 37 min and `endings`' red arm of 2 h 34 min · [M1-TB, 2026-12-22] the healthy runs of the seven whole-life scopes are made by the lead at M1-TR1a and M1-TR1b, touch and age after M0-D270 among them, so your sweep reads those passes and arms plants only. If one of those test files changed since, that scope runs its healthy arm again, up to 3 h 37 min for touch
- Read: m1_contrat.md + the handoffs of M1-TE1 to M1-TV1 + the delivered files, each by the section it covers + PLAYBOOK.md §14.3 (the V template)
- Deliver: reports/v1.md: contract against code for M1-T1 to M1-T6, M1-T8, M1-D1 to M1-D3 and M1-D6, each defect its own D → Verify 1 · the sweep, then the forced loop, both the lead's runs [NOT RUN — for you] → Verify 1, 2 · the phase's stubs, the header's budget, `rung_record.py report`'s table and `verify.py copies` → none — in the report and the lint
- Verify: 1. `python3 tools/pb/verify.py --redarm --moved --task M1-V1` · Pass: GO and ` · 0 arms owed` · Fail: a GREEN plant, a D each.
  2. `python3 tools/pb/verify.py --all --force --phase M1-TE1 --task M1-V1` · Pass: GO, every scope present · Fail: NO-GO, a D each; R22 reads an outcome rounding moved
- Done when: the verdict is recorded, its D's filed, the register updated, and the web build of the closed tree offered to the lead for the site (R20)
- Adversarial: an all-green loop on readouts nobody looked at. Name what was measured and what was only seen.
- Handoff: <placeholder>

> **Commit gate (lead) — Phase 1:** `git add -A && git commit -m "M1 Phase 1: the walks' flaws fixed, spin and the black hole decided" && git push`

# Phase 2 — spin that can be given, seen and counted (only on M1-TJ1's go)

## M1-TG1 · Task generation — Phase 2: spin · **PLAN** · Opus 5.6, xhigh · switch · (AFTER the Phase 1 commit gate)
- Status: TODO
- Carried flags: · [M0-TB] two near-ceiling blocks of M0's first plan kept a part that had its own check, and two tuning blocks kept checks that needed the recalibration their own tuning forced: cut one notch smaller than the ceiling (milestones/m0/reports/size_pass.md §4) · [M0-R14] the order: the angular momentum ledger, spin at the drop, a Stir tool, a view and a readout that show it — off by default, the presets' endings and calibration untouched · [M1-TB, 2026-12-22] M1-TB found three blocks to cut in Phase 1 (R1, T5, TR1), each with two subjects or two kinds of file, and one order fault: M1-T2 needed a string only M1-T3 makes legal. Before you file, ask of every block: does it use a string, a scope or an attribute that a later block adds? And a time bar must count the healthy arm too: M1-TR1's «under 8 h» left out 11 h 30 min of them (reports/size_pass.md § Splits) · [M1-R1b, 2026-12-22] the Giant reaches a disk in play only through spin at the drop (S1) at 1 % of support, edge speed 2.17 cells/t.u.; 0.3 % leaves nothing turning. The Massive at 1 % lost its neutron star (M0-R14, not re-run), so one strength does not suit every preset (reports/spin_disk.md § Spun from the start) · [M1-TJ1, 2026-12-22] the lead's go, 2026-12-22: «Go, picture first (Recommended)» (reports/stop_or_go.md). Phase 2 holds what the picture needs: the count of turning motion (S4), then spin at the drop (S1). The Stir tool (S2) and the view that shows motion (S3) go behind Phase 3's window and friction, if days are left. This replaces the order in M0-R14's flag above. About 21 tasks to the picture, 5 days at M0's pace since 5 November (4.0 a day, not the 7.2 of R25's basis), 8 to 10 at its slowest: count against 4.0. The look is C, a tilted window. S4's cost is not measured, and +2 % is only 0.05 ms on the RTX 5090: book it only where something spins
- Read: this file (rules + Phases 1 to 3) + m1_rules.md § R25 + reports/{stop_or_go,spin_disk,size_pass}.md
- Deliver: first act, R25's end date written: this block's start day plus 10 → Verify 2 · PLAYBOOK §2.2's TG for Phase 2 alone: its contract clauses in m1_contrat.md, its blocks sized to §2.1, its TV, and a closing V that reads R25's four limits on the real build before its sweep → Verify 1 · every block's `Read:` names m1_rules.md § R25, and the first BUILD block keeps the base binary → Verify 3 · the blocks of Phases 2 and 3 counted against the days left, and where they do not fit the lead is told before anything is built → none — the lead's word
- Verify: 1. `python3 tools/pb/plan.py lint --plan milestones/m1/m1_implementation_plan.md` · Pass: GO · Fail: NO-GO.
  2. `grep -cE "^- \*\*End date:\*\* 20[0-9]{2}-[0-9]{2}-[0-9]{2}" milestones/m1/m1_rules.md` · Pass: 1, ten days after this block's start stamp · Fail: 0, or another date.
  3. `sed -n '/^# Phase 2 /,/^# Phase 3 /p' milestones/m1/m1_implementation_plan.md | grep -E "^- Read:" | grep -vc "R25"` · Pass: 0 · Fail: any block that does not read R25
- Adversarial: spin that changes a preset's ending without the player asking for it.
- Handoff: <placeholder>

# Phase 3 — the disk's friction and the hole's look (only on M1-TJ1's go)

## M1-TG2 · Task generation — Phase 3: the glowing disk and the bent light · **PLAN** · Opus 5.6, xhigh · switch · (AFTER M1-TG1's phase)
- Status: TODO
- Carried flags: [M1-TJ1, 2026-12-22] the lead's go, 2026-12-22: «Go, picture first (Recommended)»; look C, «we go with c» (reports/stop_or_go.md). File the window's blocks first, then friction, then the Stir tool and the motion view, if days are left. Friction: M1-R1a's F2, the α law, explicit, within 64 cells of a hole, not run at all where there is no hole; its strength is the lead's pick, on pictures, α 0 among them. On the 1 % spin's own disk α 0.1 added 12 % light and left 61 sb turning against 88 after 20 t.u. (one run each). Until friction is in, the disk's glow is the heat of gas falling in: physics, not drawing
- Read: this file (rules + Phases 2 and 3) + m1_rules.md § R25 + reports/{stop_or_go,spin_disk,hole_look}.md
- Deliver: PLAYBOOK §2.2's TG for Phase 3 alone: the friction law with its oracle (R8), its heat in the ledger, the look the lead picked, their TV, and a closing V that reads R25's four limits before its sweep, the +10 % over both phases together → Verify 1 · every block's `Read:` names m1_rules.md § R25 → Verify 2 · the blocks counted against the days left to R25's end date, and where they do not fit the lead is told before anything is built → none — the lead's word
- Verify: 1. `python3 tools/pb/plan.py lint --plan milestones/m1/m1_implementation_plan.md` · Pass: GO · Fail: NO-GO.
  2. `sed -n '/^# Phase 3 /,/^# Phase 4 /p' milestones/m1/m1_implementation_plan.md | grep -E "^- Read:" | grep -vc "R25"` · Pass: 0 · Fail: any block that does not read R25
- Adversarial: a glow painted on rather than earned. The disk's colour comes from the friction's heat, or the block says it is drawing.
- Handoff: <placeholder>

# Phase 4 — speed and the browser

## M1-TG3 · Task generation — Phase 4: speed and the browser · **PLAN** · Opus 5.6, xhigh · switch · (AFTER M1-TG2's phase, or a stop by R25 whenever it falls)
- Status: TODO
- Carried flags: [M1-R3, 2026-12-22] reports/speed.md § Levers: L1 (copy back only the box's blocks) first, then L2 with L3; L1's gain is measured on a Quadro in a PCIe x1 link, so another machine gains less; the 5090 at Max is processor-bound, 50 to 72 ms a frame over a day
- Read: this file (rules + Phases 1 and 4) + reports/{speed,web_life}.md + m1_rules.md § R20, § R26
- Deliver: PLAYBOOK §2.2's TG for Phase 4 alone: after a stop, R25's removal D first, if one was filed, then one block for each lever that changes nothing in the physics, the best first, then the browser's faults, then each lever that changes the physics put to the lead with its gain, before its block → Verify 1
- Verify: 1. `python3 tools/pb/plan.py lint --plan milestones/m1/m1_implementation_plan.md` · Pass: GO · Fail: NO-GO
- Adversarial: a gain measured on the RTX 5090 alone. The lead's target is a mid-range card: the Quadro decides.
- Handoff: <placeholder>

# Phase 5 — the close

## M1-V2 · Validation — M1 whole, contract against code · **CHECK** · Opus 5.6, xhigh · switch · (AFTER Phase 4)
- Status: TODO
- Read: m1_contrat.md + every phase's V report + the delivered files, each by the section it covers + PLAYBOOK.md §14.3 (the V template)
- Deliver: reports/v2.md: every clause of m1_contrat.md read in the code, each defect a D → none — the report is the record · the sweep and the forced loop of this phase, the lead's runs [NOT RUN — for you] → Verify 1, 2
- Verify: 1. `python3 tools/pb/verify.py --redarm --moved --task M1-V2` · Pass: GO and ` · 0 arms owed` · Fail: a D each.
  2. `python3 tools/pb/verify.py --all --force --phase <Phase 4's first task> --task M1-V2` · Pass: GO · Fail: a D each
- Done when: the verdict is recorded, its D's filed, the register updated
- Adversarial: a clause marked built because its phase's V said so. Read it in the code.
- Handoff: <placeholder>

## M1-TD · Show-off demo — what M1 added, staged · **BUILD** · Sonnet 5.6, high · switch · (AFTER M1-V2)
- Status: TODO
- Read: this file (rules + this task) + milestones/m0/reports/demo.md + m1_contrat.md
- Deliver: reports/demo.md: the walk's script, one step for each thing M1 added, with what the lead should see → Verify 1 · the pictures of each step in images/td/, looked at → Verify 1
- Verify: 1. `ls milestones/m1/images/td/*.png | wc -l` · Pass: at least one for each step of reports/demo.md · Fail: fewer
- Adversarial: a script that avoids what is still wrong. List it at the end.
- Handoff: <placeholder>

> **Commit gate (lead) — before the walk:** `git add -A && git commit -m "M1 built, before the walk" && git push`

## M1-TW · Live walk — the user gate · **LEAD walk + CHECK scribe** · Opus 5.6, xhigh · switch · (AFTER the push that follows M1-V2 and M1-TD)
- Status: TODO
- Read: this file (rules + this task) + reports/demo.md + docs/agent/running.md § Captures
- Deliver: the lead drives the game from start.sh and plays one star's life in Chrome, and the scribe writes each defect and friction as a numbered line in reports/walk1.md, then triages them → none — the lead's words are the record. All six of M0's walks were driven by an agent on the lead's word: ask the lead once whether they drive this one
- Pass: the walk done, the journal triaged, the lead's approval in their words. Fail: the game does not start, or the approval is withheld
- Adversarial: an agent's walk cannot judge motion or feel. If the lead hands it over again, those stay NOT PROVEN, and the report says so.
- Handoff: <placeholder>

## M1-T7 · Documentation — the tracker and the docs aligned with what shipped · **BUILD** · Sonnet 5.6, high · switch · (AFTER M1-TW)
- Status: TODO
- Carried flags: [M1-TP, 2026-12-22] docs/agent/readouts.md:235 names milestones/m0/logs/loop_times.jsonl; the harness writes M1's since M1-TE1 (its finding, not acted on)
- Read: this file (rules + this task + the handoffs since M1-TE1) + docs/agent/ + milestones.md
- Deliver: milestones.md's M1 row and worklist say what M1 shipped and what the walk found → Verify 1 · each of the six docs/agent pages re-read against the code it describes, one table row a page in tasks/M1-T7.md: the page, the code files opened, the names not found, what was fixed → Verify 2
- Verify: 1. `grep -nE "^\| M1 \|.*DONE 20[0-9]{2}-" milestones.md` · Pass: the row reads the walk's verdict and its date · Fail: no line.
  2. `grep -cE "^\| (architecture|physics|readouts|running|testing|time_control)\.md \|.*(crates|tests|web|tools)/" milestones/m1/tasks/M1-T7.md` · Pass: 6 · Fail: fewer, a page nobody checked
- Adversarial: a page that describes the plan instead of the code. Grep each name it gives.
- Handoff: <placeholder>

## M1-TZ · Next-plan authoring — M2, everyday matter and chemistry · **PLAN** · Opus 5.6, xhigh · switch · (LAST)
- Status: TODO
- Read: this file (whole) + milestones.md + reports/direction.md § 3 + reports/walk1.md + milestones/m0/reports/sandbox_interview.md §4 (B22 to B25, B34)
- Deliver: PLAYBOOK §2.4's TZ → milestones/m2/: the plan, its rules and its folders, the facts re-measured, every rule, grant and hazard carried, retired or replaced in a ledger → Verify 1 · this plan closed clean → Verify 1
- Verify: 1. `python3 tools/pb/plan.py lint --plan milestones/m2/m2_implementation_plan.md` · Pass: GO · Fail: NO-GO
- Adversarial: a fact, a hazard or a grant dropped in silence. The ledger counts them.
- Handoff: <placeholder>
