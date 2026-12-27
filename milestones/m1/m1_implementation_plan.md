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
| M1-D8 | BUILD | A readouts check has been red since the age clock learnt to read a fuel's spending | AFTER M1-T2 | DONE (2026-12-22 17:36, started 17:22) |
| M1-T8 | BUILD | A just-painted stroke reads «Gas cloud» first | AFTER M1-T2 | DONE (2026-12-22 18:28, started 18:23) |
| M1-D1 | BUILD | «Mass» falls by a third in one read when a star's cloud splits | AFTER M1-T8 | DONE (2026-12-22 18:37) |
| M1-D2 | BUILD | «Core» swings by a factor of a hundred from one read to the next on a neutron star | AFTER M1-D1 | DONE (2026-12-22 18:53, started 18:42) |
| M1-T4 | BUILD | A Heat and Cool gentle enough to use | AFTER M1-D2 | DONE (2026-12-22 19:35) |
| M1-D9 | BUILD | The web page advances a few steps a second, so a star cannot be watched to its first light | AFTER M1-T4 | DONE (2026-12-22 20:12, started 20:01) |
| M1-T5a | BUILD | The web page says what it is doing — step, time, stage and ending | AFTER M1-T4 | DONE (2026-12-22 20:32, started 20:13) |
| M1-T5b | BUILD | A script that plays a life in the browser and reads it | AFTER M1-T5a | DONE (2026-12-22 20:41) |
| M1-T6 | BUILD | Three lives in Chrome, measured | AFTER M1-T5b | DONE (2026-12-23 09:19) |
| M1-D10 | BUILD | The web page slows the longer it runs while its memory grows, so no life can be watched to its ending | AFTER M1-T6 | DONE (2026-12-23 10:57, started 09:25) |
| M1-D6 | BUILD | Four planted bugs no longer fit the code, and the phase's sweep would refuse them | AFTER M1-T6 | DONE (2026-12-23 11:53) |
| M1-D11 | BUILD | The massive star's age jumps 13.8 times its usual pace in the main sequence, and `age` is red with no plant | AFTER M1-D6 | DONE (2026-12-23 16:22, started 16:04) |
| M1-D12 | BUILD | The age check splits one visit in two when the clock pauses, and calls an ordinary slowdown a jump | AFTER M1-D11 | DONE (2026-12-23 18:02) |
| M1-TR1a | BUILD | The sweep made short, 1 of 2 — `conservation` and `age` | AFTER M1-D6 | DONE (2026-12-24 10:01) |
| M1-D13 | BUILD | A harness edit keeps the passes already run | AFTER M1-TR1a | DONE (2026-12-24 14:59) |
| M1-D14 | BUILD | A planted-bug check never re-runs a group that passed | AFTER M1-D13 | DONE (2026-12-24 15:07) |
| M1-D15 | BUILD | Tests in copies run side by side | AFTER M1-D14 | DONE (2026-12-24 15:22) |
| M1-D16 | BUILD | Planted-bug checks run side by side | AFTER M1-D15 | DONE (2026-12-24 15:55) |
| M1-D19 | BUILD | The GPU and its CPU twin agree again on the cold disk | AFTER M1-D16 | DONE (2026-12-24 16:25, started 16:07) |
| M1-D20 | BUILD | The one-step frames of a collapse last 19 steps where a test cuts at 20, red since 21 December | AFTER M1-D19 | DONE (2026-12-24 16:49, started 16:27) |
| M1-D17 | BUILD | Tests inside a group run side by side | AFTER M1-D16 | DONE (2026-12-24 17:33) |
| M1-TR1b | BUILD | The sweep made short, 2 of 2 — `touch`, `fit`, `squeeze`, `endings` and `stages` | AFTER M1-TR1a | DONE (2026-12-24 23:17) |
| M1-D18 | BUILD | Why a test step is slow | AFTER M1-TR1b | DONE (2026-12-24 23:36, started 23:22) |
| M1-TV1 | BUILD | UI/UX pass — the star panel, the edge and the tools | AFTER M1-TR1b | DONE (2026-12-25 00:11) |
| M1-D22 | BUILD | A painted stroke is named and aged differently from run to run: a protostar 10 million years old, or «Gas cloud» for good | AFTER M1-TV1 | DONE (2026-12-25 03:35) |
| M1-D23 | BUILD | The massive star's iron core still says it may end as a white dwarf | AFTER M1-D22 | DONE (2026-12-25 04:02) |
| M1-D24 | BUILD | Dropping a second star far away cools the first star's «Surface» by 800 K | AFTER M1-D23 | DONE (2026-12-25 09:10, started 09:00) |
| M1-D25 | BUILD | «Surface» is measured at the star, so a neighbour no longer changes it | AFTER M1-D24 | DONE (2026-12-25 10:25) |
| M1-D26 | BUILD | The plant until-never-met runs a scene to 200,000 steps and times out on a loaded box | AFTER M1-D25 | DONE (2026-12-25 10:29, started 10:28) |
| M1-D21 | BUILD | The ledger reads 77 MB back after every frame and uses a third of it | AFTER M1-D26 | DONE (2026-12-25 10:44, started 10:33) |
| M1-D28 | BUILD | `watch_only` refuses `m_ch_sb`, which the contract lets the step compute | AFTER M1-D21 | DONE (2026-12-25 16:21) |
| M1-D30 | BUILD | `sun_burn` does not see hydrogen burning twice as fast: the `burn-runaway` plant is GREEN | AFTER M1-D28 | DONE (2026-12-25 20:03, started 19:39) |
| M1-D29 | BUILD | `sun_burn`'s two plants are stopped by the calibration guard before anything burns | AFTER M1-D28 | DONE (2026-12-25 20:37, started 20:33) |
| M1-D31 | BUILD | The Massive's silicon burning outlasts its oxygen burning: `squeeze` is red | AFTER M1-D29 | DONE (2026-12-26 08:02, started 07:40) |
| M1-D32 | BUILD | The touched Massive's age reads one step at 10.05 × its visit's median, over the 10 ×: `age` is red | AFTER M1-D31 | DONE (2026-12-26 12:44, started 12:00) |
| M1-T9 | BUILD | A button in the web game goes back to the main Tykun Games page | AFTER M1-D32 | DONE (2026-12-26 13:18) |
| M1-V1 | CHECK | Validation — Phase 1, and what M0 left owed | AFTER M1-TV1 | IN PROGRESS (awaiting: the Sun-like's life in the browser, the lead re-runs this block after a reboot) |
| M1-D27 | BUILD | Six lines of the docs and the contract say what Phase 1 made untrue | AFTER M1-V1 | TODO |
| M1-TC1 | MOVE | Compaction — 45 DONE blocks at Phase 1's close | AFTER M1-D27 | TODO |
| M1-T10 | BUILD | Phase 1 is fit to go live — the commit and the push asked of you, then the ready line, then the word for the Tykun Games site | AFTER M1-TC1 | TODO |
| M1-TG1 | PLAN | Task generation — Phase 2: spin | AFTER the Phase 1 commit gate | TODO |
| M1-D3 | BUILD | One dark cell on the neutron star, a different one each time | AFTER M1-TG1 and its block for the cores that conduct | DEFERRED (wake: M1-TG1 files the block for the cores that conduct) |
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
  10 t.u., the page's attributes, the string table, G-STR) — replaced by m1_contrat.md § 0.3 (M1-TC, 2026-12-22); a ninth, «Mass» after an explosion
  and the select hint, by M1-D1 the same day; a tenth, the visit G-AGE's median is taken over, by M1-D11, 2026-12-23; an eleventh, §0.5 [M0-D286]'s
  share of a cost, by M1-D19, 2026-12-24; a twelfth, the «Fate» line at the iron core and core collapse, by M1-D23, 2026-12-25; a thirteenth, G-WATCH's `m_ch_sb`, by M1-D28, the same day; a
  fourteenth, G-SQUEEZE's durations, timed by what the centre burns, by M1-D31, 2026-12-26; a fifteenth, G-AGE's jump, which must also add over 0.1 % of the age, by M1-D32, the same day; a sixteenth, the top bar and the no-WebGPU page, which gain the way back to Tykun Games on the web, by M1-T9, the same day.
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
- Next task: M1-D27 (Sonnet 5.6, medium)
- Counters: T=10 · D=32 · V=2 · Q=0 · TI=0 · TJ=1 · TV=1 · TC=1 · TR=1 · TM=0 · TG=3 · R=3 · TE=1 · TD=1
- Open D/BLOCKED register: M1-D3 the neutron star's dark cell — DEFERRED to Phase 2 (tasks/M1-D3.md) · M1-D27 the docs' and the contract's lines, blocks nothing
- Outstanding commit gates: Phase 1's, handed by M1-T10 after M1-TC1, then a second short one for the site's ready line: GO, 0 arms owed (M1-V1, 2026-12-26). The work up to M1-V1 was committed and pushed that evening, before a reboot
- Carryover: M1-V1 re-run for one thing, the Sun-like's life in the browser (tasks/M1-V1.md § RE-RUN), holds nothing up; the Massive (neutron star) and the Giant (black hole) ended in the browser, 2026-12-26 (reports/web_life.md)
- Awaiting lead: when convenient, one notch of a real mouse wheel zooms one step (M1-R3 proved it only for a simulated one; the browser is the doubtful route, tasks/M1-R3.md) · pick among the UI choices of reports/review1.md § Triage rows 5, 9 to 13 (M1-TV1)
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
Ordering note (E8 — M1-D21, 2026-12-25, the lead: «update the pipeline if its stale»): M1-D25 met its wake condition, so M1-D21 was set to TODO and moved here from Phase 2 by `plan.py move`; it runs after M1-D26 and before M1-V1.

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
- Status: DONE (2026-12-22 17:36, started 17:22)
- Blocks: M1-V1 (its loop runs `observe_run`)
- Caused by: M0-D256
- Files: crates/sr-engine/tests/gpu/observe.rs:578-624, crates/sr-engine/src/watch.rs:55-97 (`Star`) and :470-500 (where it is filled), crates/sr-physics/src/observe/age.rs:195-235 — opened by M1-T2
- Read: this file (rules + this task) + the files above + milestones/m0/m0_contrat.md §0.5 [M0-D256]
- Symptom: `observe::the_four_readouts_are_the_librarys_for_the_last_frame` fails at observe.rs:617: the Watch's age 28,500,993.9 years, the test's own clock 999,998.8 (RTX 5090); red without M1-T2's change too (Quadro: 26,873,793.7 against 1,000,000.0). `observe_run` was last green at M0-D254 · Repro: `python3 tools/pb/verify.py observe_run --task M1-D8`, 4 min on a loaded linux-pc · Cause, measured: the test feeds its clock objects with a mass and a central hydrogen but no `spend_c`, which since M0-D256 bounds how fast a fuel ages the star, so its clock stands still; given an unlimited `spend_c` it reads 28,937,365.1. The per-frame `Star` record does not carry `spend_c`, so the test has nothing to feed
- Deliver: the test's clock fed the frame's own `spend_c`, by a field on `Star` (serialised nowhere new: check summary.json's keys stay as they are) → Verify 1 · the two ages equal bit for bit, as the test asks, its assertion not loosened → Verify 1
- Verify: 1. `python3 tools/pb/verify.py observe_run --task M1-D8` · Pass: GO, 15 cases · Fail: NO-GO.
  2. `python3 tools/pb/verify.py --redarm observe_run --task M1-D8` · Pass: `age-not-carried` RED · Fail: GREEN
- Adversarial: a tolerance wide enough to pass, or an unlimited `spend_c` in the test, would hide a Watch that feeds its clock wrongly.
- Handoff: `Star` carries the frame's `spend_c` (not serialised, summary.json's keys unchanged); the readouts test feeds it, assertion unchanged. Verify 1 GO, 15 passed (linux-pc, RTX 5090).
  Deviation, Verify 2: `--redarm observe_run` NOT RUN to completion — stopped past 10 min on the first of 8 plants (load 46), no verdict. `age-not-carried` alone applied by hand: its case RED (1 failed), line restored; the scope's arm is owed to M1-V1's sweep (flagged).
  Seen, source only: the test feeds `shown`, the Watch feeds `burning()` — equal over this life, left. Detail: tasks/M1-D8.md.
  Model: claude-sonnet-5-6, high. Next: M1-T8 (Sonnet 5.6, high).

## M1-T8 · A just-painted stroke reads «Gas cloud» first · **BUILD** · Sonnet 5.6, high · switch · (AFTER M1-T2)
- Status: DONE (2026-12-22 18:28, started 18:23)
- Ask (verbatim): the lead, 2026-12-22, at M1-TC: «Gas cloud» at first (Recommended), shown as «It reads «Gas cloud» until it has stayed cold and still for 10 units of game time (about 8 seconds at ×1), then «Failed star». […] The age starts small too. Display only, no physics change.»
- Carried flags: · [M0-TW walk 4] a painted stroke reads «Failed star: too light to ignite … Age: 120 million years» about one second in (walk4.md, TW4-W10) · [M1-TC] source reading only: `Stars::remnants` already keeps the sim time a remnant stage was first shown, but `Stars::update` banks the age before it updates that map · [M1-T2, 2026-12-22] `Stars::update` is now a test-only wrapper: the window calls `Stars::update_ended`, where the age is banked before the remnants map; right.rs's line numbers moved by about 15
- Read: this file (rules + this task) + m1_contrat.md §1.5 and its row in §5 + crates/sr-app/src/ui/right.rs:120-226 and 305-335
- Deliver: the panel's stage and the age's stage by the contract's §1.5, in crates/sr-app/src/ui/right.rs alone → Verify 1 · a case that follows one light object through 9, 11 and 20 t.u., and one whose gas showed a collapse first → Verify 1 · a plant tests/plants/star-failed-at-once.patch (new) with its entry in tools/pb/verify.json → Verify 2 · docs/agent/readouts.md's line → none — read by M1-V1
- Verify: 1. `python3 tools/pb/verify.py ui_star --task M1-T8` · Pass: GO, two cases more than `ui_star` expected when this block started · Fail: NO-GO.
  2. `python3 tools/pb/verify.py --redarm ui_star --task M1-T8` · Pass: the new plant RED · Fail: GREEN
- Adversarial: changing the tracker instead of the panel moves the calibration's endings and the ⏱ scopes. crates/sr-physics stays untouched.
- Handoff: The panel names gas under 10 t.u. of failed_star as the last of cloud, collapsing or protostar it showed («Gas cloud» if none), age banked on it (right.rs alone; fate, ending, tracker unchanged); readouts.md line added. linux-pc: ui_star 24/0 GO; plant star-failed-at-once RED; sweep 6 red, 2 vouched.
  NOT PROVEN (synthetic only): a real painted stroke in the window; a protostar shown first could pass §1.5's 2 million years (source only) — flagged to M1-V1; T5a flagged (srStage reads Facts::stage). Detail tasks/M1-T8.md.
  Seen, not mine: 3 stale plants (M1-D6 holds them); M1-D8's edits to watch.rs and observe.rs sit uncommitted. model=claude-sonnet-5-6 level=high.
  Next: M1-D1 (Opus 5.6, high).

## M1-D1 · «Mass» falls by a third in one read when a star's cloud splits · **BUILD** · Opus 5.6, high · switch · (AFTER M1-T8)
- Status: DONE (2026-12-22 18:37)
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
- Handoff: The lost gas is not the star's: at the split (25,475 to 25,480, M 4,724 to 4,078) 80 % of it is above escape energy and leaving, so the tracker is right and unchanged. The lead picked, two questions, both as recommended: from the supernova on «Mass» and its share read M − M_unb, and the select hint skips objects 3/4 or more unbound (right.rs alone; m1_contrat.md §1.6, Q5, Q6, G-HELD; no new string).
  The split now moves «Mass» by 1.2 % (2.74 to 2.66 Suns), not 13.7 % (3.88 to 2.66). Seen, for the lead: the fall is now at the explosion, 8.12 to 2.76 Suns in the one read that names the supernova, then steady (at most 1.6 % between snapshots).
  linux-pc: ui_star 26/0 GO; plants star-escaping-counted and star-hint-for-escaping RED, the sweep 8 red, 2 vouched. NOT PROVEN in the window: the figures are the panel's formula on replayed snapshots, the code is graded on synthetic summaries.
  Deviations: the fix is in the app, so Verify 2 ran on ui_star, not objects; ninth passage of M0 replaced (§0.3, mirrored in Superseded). No ⏱ scope can move (R26). M1-T2's flag: the light stays the ejecta's, «Surface: no light» stands.
  Left: build/m1-d1, 8.6 GB of dumps, deletable on the lead's word once M1-D2 has read them. 3 stale plants are M1-D6's. Detail tasks/M1-D1.md. model=claude-opus-5-6 level=high.
  Next: M1-D2 (Opus 5.6, high).

## M1-D2 · «Core» swings by a factor of a hundred from one read to the next on a neutron star · **BUILD** · Opus 5.6, high · switch · (AFTER M1-D1)
- Status: DONE (2026-12-22 18:53, started 18:42)
- Carried flags: [M1-D1, 2026-12-22] build/m1-d1/replay/dumps holds the neutron star every 5 steps from 25,405 to 25,600 (RTX 5090, observers beside each dump): the centre's heat can be read from them with no new run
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
- Handoff: No code change: the swing is a real saw-tooth of the centre cell's heat, made by the hold, and the lead put its cure in Phase 2 («Fix it in Phase 2 (Recommended)», 2026-12-22). A held cell keeps its fuel, burning warms it past the release (T 239), it vents in one step and is held again cold (T 5.4, 2,313 K); the kelvin scale only stretches it. It stops when the trapped fuel is spent: step 26,300 on the star followed, before 25,405 on M1-D1's other run (linux-pc, RTX 5090).
  Deviations: no new case and no plant, so Verify 2 has nothing to arm; Verify 1 is the claim, on unchanged code. An average over the core was measured and is no fix (x49 at the release, x10 on the settled star).
  Tried in a scratch copy: dense cores that conduct heat — the big release gone, x2.5 per 100 steps, the collapse's swing kept (x35), steps +13 %. Not tried: a whole life, an ending, a white dwarf.
  Corrected after the lead's answer: my question said Phase 2 changes the physics anyway; spin leaves endings and calibration untouched, so checking the lives and any recalibration (hours) are this fix's own cost. M1-TG1 carries it and tells the lead before filing.
  Flags: M1-TG1 (the fix and its price), M1-D3 (a measured source of a dark cell, with a dump every step). build/m1-d2 holds 20 GB, deletable once M1-D3 is done, on the lead's word.
  Model: claude-opus-5-6, high. Detail: tasks/M1-D2.md. Next: M1-D3 (Opus 5.6, high)

## M1-T4 · A Heat and Cool gentle enough to use · **BUILD** · Sonnet 5.6, medium · switch · (AFTER M1-D2)
- Status: DONE (2026-12-22 19:35)
- Sizing: E
- Carried flags: · [M0-TW walk 3] one second of Heat takes a 3,960 K cell past 3.3 billion K, a 0.3 s tap takes a star's core from 1.44 to 87.1 million K; the lead, 2026-12-15: «Keep, tune in M1 (Recommended)» · [M0-TW walk 5] Heat along a fast stroke is invisible, +2 to 6 K
- Read: this file (rules + this task) + m1_contrat.md (the strength the lead picked) + milestones/m0/tasks/M0-D262.md + crates/sr-app/src/ui/left.rs:465-600 and 814-836 + crates/sr-app/src/desktop.rs:1395-1416 + crates/sr-engine/src/step/edit.rs:320-345
- Deliver: the ruled strength, one constant and one function of the tool and its share in ui/left.rs, called in `Sim::edit` and `Sim::stroke` (desktop.rs) where the share goes to the engine, without a changed key in assets/physics.json, which would make the calibration stale (Hazards) → Verify 1, 3 · the case at left.rs:816 that holds the old figure brought to the new one, at 30, 60 and 390 frames a second, a plant tests/plants/tools-heat-full-strength.patch (new) → Verify 2 · docs/agent/physics.md § Player edits → none — read by M1-V1
- Verify: 1. `python3 tools/pb/verify.py ui_tools edits --task M1-T4` · Pass: GO · Fail: NO-GO.
  2. `python3 tools/pb/verify.py --redarm ui_tools --task M1-T4` · Pass: the new plant RED · Fail: GREEN.
  3. `git diff --stat -- assets/` · Pass: empty · Fail: any line
- Adversarial: a hold must do the same at 30, 60 and 390 frames a second, as M0-D262 made it.
- Handoff: Heat and Cool hand the engine a quarter of the share (left::engine_share, HEAT_COOL_STRENGTH), from Sim::edit and Sim::stroke; Brush, Eraser, engine and assets/ untouched. ui_tools 28/0/0, edits 28/0/0, build GO; redarm ui_tools 9/9 RED, tools-heat-full-strength new (logs/M1-T4.*, tasks/M1-T4.md).
  Not proven: the desktop.rs call is compile-checked only, no window run of a held Heat. A fast Heat stroke is now fainter still (accepted at Q3).
  Smoke: headless-boot, game-xvfb, web ready; game-offscreen (win-laptop's route) not ready within 90 s alone, port held in the full run — not filed: one solo run, cause not measured, not tried without the change. Three stale plants seen are M1-D6's.
  claude-sonnet-5-6, medium, on laserax-ai. Next: M1-T5a (Sonnet 5.6, high).

## M1-D9 · The web page advances a few steps a second, so a star cannot be watched to its first light · **BUILD** · Opus 5.6, high · switch · (AFTER M1-T4)
- Status: DONE (2026-12-22 20:12, started 20:01)
- Blocks: M1-T5a
- Caused by: unknown — not measured on a build without M1-T5a's report; its probes read 61 frames a second with it in
- Files: crates/sr-app/src/desktop.rs (`Sim::frame`, `FRAMES_IN_FLIGHT`), crates/sr-engine/src/step/mod.rs:320-360 (`wall_ms`), crates/sr-physics/src/time.rs (`n_max`, `on_report`), web/smoke.mjs (`life-start`) — all opened
- Read: this file (rules + this task) + tasks/M1-T5a.md + the files above + docs/agent/time_control.md + docs/agent/running.md § The web build
- Symptom: `/?preset=sun&rung=0&slowdown=off` in the smoke's headless Chrome on linux-pc (Quadro RTX 4000) runs about 1.4 to 4 steps a second: step 262 after 120 s, step 491 (`protostar`) after 360 s, never `main_sequence`; first light is step 673 (headless, RTX 5090) · Repro: Verify 1 · Measured: GPU use 0 to 25 %; in the app's page a submit is reported done after a median 434 ms and the 7.7 MB readback maps after 468 ms, where a blank page in the same Chrome with the same flags maps 7.7 MB in 13.6 ms (tasks/M1-T5a_probe/); `rung=0` steps as `rung=1` does · Suspected cause: unmeasured for the delay, which with 2 frames in flight caps the steps; second, from the source only: on wasm32 `wall_ms()` is None and the device asks for no timestamps, so no step cost reaches the clock and Max plans 1 step a frame · Not measured: a visible browser
- Deliver: the delay's cause measured and written in tasks/M1-D9.md → none — read by M1-V1; the smallest fix in the app that brings the case within its 120 s, the desktop unchanged → Verify 1, 2
- Verify: 1. `python3 tools/pb/verify.py web --case life-start --task M1-D9` · Pass: GO, its 120 s unchanged · Fail: NO-GO.
  2. `python3 tools/pb/verify.py web --task M1-D9` · Pass: GO, 7 cases · Fail: NO-GO.
- Refusal: BLOCKED is legitimate where the delay is headless Chrome's own and no change in the app removes it: report the measurement, and the lead decides the case's limit or Chrome's flags (M0 §6.2.3).
- Adversarial: a case made to pass by a longer limit, a smaller world or an earlier stage. The case is M1-T5a's and is not this block's to edit.
- Done when: `life-start` reads GO on linux-pc.
- Handoff: The web page runs 14.5 steps/s, 3.5 before; life-start reads main_sequence 34.0 s after "ready" (limit 120 s, unchanged; one real run, Verify 2 reused it on the same bytes), linux-pc, Quadro RTX 4000. Cause, measured: Chrome spends ~0.4 ms of CPU on each indirect dispatch (direct ~0.005), and P5's multigrid recorded 556 to 1,276 a step. Fix: on wasm32 the multigrid's dispatches are direct and read their own on/off word. Same bits: heat_multigrid's new case (5 now), plus a one-off 700-step sun life on the RTX 5090 and the Quadro. Desktop unchanged. Verify 1, 2 GO; heat_stiff, latch GO; both heat_multigrid plants RED. Deviation: the fix is in sr-engine (heat.wgsl, step/heat.rs, mod.rs, latch.rs), not sr-app, where no change could remove the cost. Not acted on: with no step cost on wasm32, Max plans 1 step a frame (60 steps/s at best; Chrome's CPU is the limit today); a visible browser not measured. Ran on: model=claude-opus-5-6 level=high. Detail: tasks/M1-D9.md. Next: M1-T5a (Sonnet 5.6, high).

## M1-T5a · The web page says what it is doing — step, time, stage and ending · **BUILD** · Sonnet 5.6, high · switch · (AFTER M1-T4)
- Status: DONE (2026-12-22 20:32, started 20:13)
- Carried flags: [M1-T8, 2026-12-22] [M1-T8] `Facts::stage` (ui/right.rs) is the stage the panel names, §1.5's wait included: `srStage` reads it, never the tracker's shown stage · [M1-D9, 2026-12-22] M1-D9 is DONE: life-start reads GO, 34.0 s, so this block is unblocked — left: Verify 1, 2 (the web-stage-unreported arm) and the claim
- Read: this file (rules + this task) + m1_contrat.md §3.1, §3.2 and G-LIFE's row in §5 + docs/agent/running.md § The web build + web/smoke.mjs + tests/web/check.sh + crates/sr-app/src/web.rs + crates/sr-app/src/desktop.rs:183-210 and 405-440 + crates/sr-app/src/ui/right.rs:60-80 and 305-335
- Deliver: m1_contrat.md §3.1's five attributes beside `srState`, srEnding among them, in crates/sr-app/src/web.rs and desktop.rs, the stage's and the ending's ids read from ui/right.rs → Verify 1 · §3.2's URL parameter `slowdown=off` in the same two files, any other value an error that names it → Verify 1 · a `life-start` case, from the drop to the first light, in web/smoke.mjs, tests/web/check.sh and tools/pb/verify.json → Verify 1 · its plant tests/plants/web-stage-unreported.patch (new) → Verify 2 · docs/agent/running.md's attributes → none — read by M1-V1
- Verify: 1. `python3 tools/pb/verify.py web --task M1-T5a` · Pass: GO, 7 cases · Fail: NO-GO.
  2. `python3 tools/pb/verify.py --redarm web --task M1-T5a` · Pass: the new plant RED · Fail: GREEN
- Adversarial: an attribute written once and never again reads as alive. The case reads `srStep` twice, 5 s apart, and it must have risen.
- Handoff: The web page writes srStep, srTime, srFps, srStage and srEnding, reads slowdown=off, and case life-start plays drop to first light (web: 7); running.md has them. web GO, 7 of 7, linux-pc (M1-D9's run on these bytes); redarm web 11 of 11 RED, web-stage-unreported among them. Deviation: that sweep took 18 min, past the 10 a run may take before it is the lead's (load from other programs). No code changed this session. Not acted on, flagged to M1-V1: testing.md's web row reads 6 cases; slowdown=off's effect has no case. 3 stale plants are M1-D6's. Detail: tasks/M1-T5a.md. Ran on: model=claude-sonnet-5-6 level=high. Next: M1-T5b (Sonnet 5.6, high).

## M1-T5b · A script that plays a life in the browser and reads it · **BUILD** · Sonnet 5.6, high · switch · (AFTER M1-T5a)
- Status: DONE (2026-12-22 20:41)
- Carried flags: [M1-T5a, 2026-12-22] the web page ran about 1.4 to 4 steps a second in the smoke's headless Chrome on linux-pc, step 491 after 360 s (M1-D9); at that rate no life ends within --minutes 60: read M1-D9's handoff first · [M1-T5a, 2026-12-22] [M1-T5a] D9 is DONE, so the 1.4 to 4 steps a second above no longer holds: the web page reached main_sequence 33 to 49 s after "ready" at about 61 fps, headless, linux-pc, Quadro RTX 4000; Max still plans 1 step a frame on wasm32 (M1-D9's handoff)
- Read: this file (rules + this task) + m1_contrat.md §3.1 to §3.3 + docs/agent/running.md § The web build + web/smoke.mjs + M1-T5a's handoff
- Deliver: web/life.mjs (new) by m1_contrat.md §3.3: opens the page with a preset at Max, writes one line every 5 s to a log, stops at the ending or at `--minutes`, says GO only when an ending was read → Verify 1, 2 · its call in docs/agent/running.md → none — read by M1-V1
- Verify: 1. `python3 tools/pb/launch.py start web && node web/life.mjs --preset giant --minutes 3 --log milestones/m1/logs/M1-T5b.life.log; python3 tools/pb/launch.py stop web` · Pass: the log's `step=` rises from line to line, and the verdict is NO-GO, `no ending in 3 min` · Fail: GO with no ending, or a step that stands. An ending inside the 3 minutes is GO, and the run is made again with `--minutes 1`.
  2. `grep -cE "^life [0-9.]+ step=[0-9]+ time=[0-9.]+ fps=[0-9]+ stage=[a-z_]* ending=[a-z_-]+ visible=(yes|no)$" milestones/m1/logs/M1-T5b.life.log` · Pass: ≥ 12 · Fail: fewer
- Adversarial: a hidden page may be slowed by Chrome itself, and that is not what a visitor sees. Say in the log whether the page was visible to Chrome, and on which card it drew.
- Handoff: web/life.mjs plays a preset at Max and writes a life line every 5 s (§3.3); its call is in running.md. Verify 1 NO-GO 'no ending in 3 min' as expected, step 108 to 2269 rising on all 36 lines; Verify 2 counts 36; claim web GO 7 of 7 (it counts 10 arms owed, names none, not traced; plan_lint left to the V); linux-pc, Chrome on nvidia turing. GO on an ending, a page error, the time limit and a standing step: NOT PROVEN (synthetic page only). Deviation: the Verify command lacks --task, which launch.py demands; run with it. Seen: about 12.6 steps/s on the giant (flagged to M1-V1); each run logs a favicon 404. Detail: tasks/M1-T5b.md. Ran on: model=claude-sonnet-5-6 level=high. Next: M1-T6 (Sonnet 5.6, high).

## M1-T6 · Three lives in Chrome, measured · **BUILD** · Sonnet 5.6, high · switch · (AFTER M1-T5b)
- Status: DONE (2026-12-23 09:19)
- Read: this file (rules + this task) + docs/agent/running.md § The web build + the log format M1-T5b left (m1_contrat.md §3.3)
- Deliver: the lead's command for the three presets to their endings, one after the other, with its time from a 3-minute run → none — the lead's run, over 10 min [NOT RUN — for you] · reports/web_life.md: each life's ending, its wall time, frames a second early, mid-life and at the ending, beside the desktop's on the same card, and memory at the start and at the end → Verify 1 · each thing that is broken a D, each thing that is slow a flag to M1-TG3 → none — the lint reads them
- Verify: 1. `grep -cE "^\| (Sun-like|Massive|Giant) " milestones/m1/reports/web_life.md` · Pass: 3, each with an ending or the reason it has none · Fail: fewer
- Adversarial: a life that ends on the RTX 5090 says little about a visitor's PC. Read one life on the Quadro as well, or say it was not.
- Handoff: reports/web_life.md: no life reached its ending in the browser. Sun-like (the lead's run): step 14,551 of ~170,836 after 11 h 53 min, 15 to 0.08 steps/s, Chrome 2.0 to 6.0 GB → filed M1-D10. Massive, Giant: 3 min only. Desktop figures on the same Quadro in the report. Verify 1: 3 rows, none with an ending, each with its reason. Deviation: memory sampled by a wrapper (tasks/M1-T6_probe/three_lives.sh), life.mjs untouched; RTX 5090 one 1-min trial on a shared card, not a reading. Not acted on: favicon 404 (cosmetic). Owed: the three lives rerun after D10 (flagged M1-V1). No scope touched, no claim. Ran on: model=claude-sonnet-5-6 level=high. Next: M1-D10 (Opus 5.6, high).

## M1-D10 · The web page slows the longer it runs while its memory grows, so no life can be watched to its ending · **BUILD** · Opus 5.6, high · switch · (AFTER M1-T6)
- Status: DONE (2026-12-23 10:57, started 09:25)
- Caused by: unknown — not measured on an older build
- Files: web/life.mjs, tasks/M1-T6_probe/three_lives.sh — opened; no file of the app was opened for this
- Read: this file (rules + this task) + reports/web_life.md § The slowdown + tasks/M1-D9.md + docs/agent/running.md § The web build
- Symptom: `/?preset=sun&rung=0&slowdown=off` in headless Chrome on linux-pc (Quadro RTX 4000) falls from 15 steps a second at 2 min to 0.51 at 1 h and 0.08 at 11 h 53 min (step 14,551, `main_sequence`), frames 61 → 6; Chrome's memory 2.0 → 6.0 GB resident, the GPU process 4.7 GB of it at 98 % of one core; the Quadro's memory level (logs/M1-T6.sun.overnight.{life,mem}.log) · Repro: Verify 1 (that the short form shows it on a quiet box is not yet run) · Suspected cause: unmeasured · Not measured: a visible browser, another card, the Massive or the Giant past 3 min; the first hour ran under other projects' load
- Deliver: the growth's cause measured and written in tasks/M1-D10.md → none — read by M1-V1; the smallest fix in the app that holds the page's memory and step rate, the desktop unchanged → Verify 1
- Verify: 1. `bash milestones/m1/tasks/M1-T6_probe/three_lives.sh 9 sun` on a box with load average under 8 (9 min; it ends NO-GO «no ending», which is expected) · Pass: in logs/M1-T6.sun.mem.log the last `rss_mib` is at most 100 above the one at t≈60, and in logs/M1-T6.sun.life.log the steps a second over the last 120 s are at least 0.9 of those of the 120 s before them (the lead, 2026-12-23: «Change the bound, close DONE»; it was 0.8 of those from 60 s to 180 s, missed at 0.74, a step's own cost rising 20.7 → 70 ms as the star grows) · Fail: either bound missed.
- Refusal: BLOCKED is legitimate where the growth is headless Chrome's own and no change in the app removes it: report the measurement, and the lead decides.
- Adversarial: a fix that only moves the fall past 9 minutes. Read the memory's slope, not its level alone.
- Handoff: Headless Chrome 159 with our Vulkan flags kept ~13 KB of its GPU process for every frame a WebGPU canvas gave it, and each step paid for them: Chrome's leak, not the app's (a bare page has it, headed Chrome does not). Fix, web/index.html alone: the app draws on an OffscreenCanvas and hands each frame to the page's canvas as a bitmap; desktop unchanged. Verify 1 on linux-pc (Quadro): memory +70 MiB in 9 min (385 before), then level; steps/s of the last 120 s 1.00 of the 120 s before. Deviation: the block's first rate bound (0.8 of 60-180 s) was missed at 0.74, because a step costs 20.7 ms of card at step 1,500 and 70 ms at 5,000, desktop too; the lead changed the bound (2026-12-23). Cost: headless frames now wait for the card, 61 to about 15-25 a second; headed runs as fast either way. Not measured: a visible browser on a real desktop, other browsers, past 9 min. Not filed: P4 hydro is 48 of a grown star's 70 ms, a speed matter for M1-TG3. Owed, the lead's: M1-T6's three lives to their endings. Scopes web and strings GO. Model claude-opus-5-6, level high. Detail: tasks/M1-D10.md. Next: M1-D6 (Sonnet 5.6, high).

## M1-D6 · Four planted bugs no longer fit the code, and the phase's sweep would refuse them · **BUILD** · Sonnet 5.6, high · switch · (AFTER M1-T6)
- Status: DONE (2026-12-23 11:53)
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
- Handoff: no-grav-work, capture-paint-ignored and capture-zoom-ignored re-cut, same bug each; only paint's removed line differs (the call now passes a share, 1.0). state-renorm-skip was M1-D7's.
  Verify 1: 0 stale plants. Verify 2 on linux-pc: `capture` 3/0/0, its redarm 9/9 RED (paint: 0 pixels changed; zoom: never reached the view); `state` met by M1-D7, not re-run.
  no-grav-work is not armed: it applies (not stale), and only M1-TR1a's run proves it turns `conservation` red. Detail: tasks/M1-D6.md. Ran on claude-sonnet-5-6, level high.
  Next: M1-TR1a (Sonnet 5.6, high).

## M1-D11 · The massive star's age jumps 13.8 times its usual pace in the main sequence, and `age` is red with no plant · **BUILD** · Opus 5.6, high · switch · (AFTER M1-D6; filed by M1-TR1a)
- Status: DONE (2026-12-23 16:22, started 16:04)
- Blocks: M1-TR1a
- Caused by: unknown
- Files: crates/sr-engine/tests/gpu/age.rs:56 (`JUMP` = 10), :267-350 (`tally`, the check), :751-765 (the case); crates/sr-physics/src/observe/age.rs (the clock)
- Read: this file (rules + this task) + the files above + milestones/m0/tasks/M0-D256.md + docs/agent/testing.md (the row `age`)
- Symptom: `age::the_age_of_the_massive_star_never_falls_and_never_jumps_under_a_paint_and_an_erase` fails at age.rs:760: «the age jumped in main_sequence (shown he_core) at step 7440: 6.8817e4 years per t.u., 13.8 × the median 4.9982e3 of this visit of the stage (bound 10 ×)». The other three `age` cases pass. Measured once, 2026-12-23 15:43, linux-pc, RTX 5090, a fresh copy of the tree with no plant (logs/M1-TR1a.age.redarm.log:47-48). So `age`'s three plants cannot be armed (the clean copy is red), and the loop M1-V1 runs would end red on it.
- Repro: `python3 tools/pb/verify.py age --force --task M1-D11` [NOT RUN — for the task's lead] ~1 h 17 min — basis: today's clean copy on linux-pc; ⏱, the lead's terminal (R26).
- Suspected cause: not measured. The case last passed whole in M0-V16-r2 (2026-12-08), before M0-D256 changed the clock to count burned fuel (2026-12-11); no completed `age` run since is on record. The engine also carries M1's uncommitted changes (step/heat.rs, heat.wgsl, step/latch.rs, step/mod.rs, watch.rs). M1-TR1a's 8,000-step window of the same life passed today, grading falls only, so it says nothing about this jump.
- Deliver: the jump explained by what the ticks around step 7440 hold (age, X_H,c, the reactions' spending, the stage), and repaired where the cause lies → Verify 1
- Verify: 1. the lead's run, `python3 tools/pb/verify.py age --task M1-D11` [NOT RUN — for you] ~1 h 17 min — basis: the clean copy of 2026-12-23 on linux-pc · Pass: GO, 4 cases · Fail: NO-GO, or fewer cases.
- Adversarial: a wider `JUMP`, or grading from a later step, would turn the case green and keep the jump.
- Handoff: The clock is right and nothing leaps; the age check misreads a slowdown. After the paint's helium flash the hot core burns hydrogen fast, then slows smoothly as it cools. Under 28 K the burning stops and the clock pauses, which ended the visit: its median came from 19 increments of the slowdown, and an ordinary one read 13.8 x. At step 7440 the fall of X_H,c is within what the reactions could spend, and the clock from before M0-D256 gives the same pace.
  Ruling (the lead, 2026-12-23): «A pause keeps the visit (Recommended)», in m1_contrat.md § 0.2 Q7, § 0.3 and § 5 G-AGE. No code changed.
  Split: M1-D12 builds it, since that is the check that grades this block, and carries this block's Verify 1: NOT RUN here, `age` stays red until then.
  Not proven: the merged visit's ratio (under 3 x by arithmetic), and any jump after step 8,000, since the check stops at the first. Not measured: which hydro change since 2026-12-08 lets the core cool to 23.6 K instead of about 30.
  Deviation: the probe took 13 min on linux-pc, over the 10-minute line; I had expected about 2. Scratch copy: /tmp/claude-1000/s/698326261775/scratchpad/m1d11.
  Model: claude-opus-5-6, high. Detail: tasks/M1-D11.md. Next: M1-D12 (Sonnet 5.6, high).

## M1-D12 · The age check splits one visit in two when the clock pauses, and calls an ordinary slowdown a jump · **BUILD** · Sonnet 5.6, high · switch · (AFTER M1-D11; filed by M1-D11)
- Status: DONE (2026-12-23 18:02)
- Blocks: M1-TR1a
- Caused by: M0-D229 (a visit is a run of ticks with one banked stage, any break ends it); it shows since M0's hydro changes after 3452a6f9 let the core cool under 28 K
- Files: crates/sr-engine/tests/gpu/age.rs: the module doc's «No jump», `Visit`, `tally`, `grade_series`, `graders_are_graded`; tools/pb/verify.json (`age`); tests/plants/burn-clock-skips-all.patch (the pattern to follow; it patches `tally`) — all opened by M1-D11
- Read: this file (rules + this task) + the files above + tasks/M1-D11.md + m1_contrat.md § 0.2 Q7 and § 5 G-AGE
- Symptom: the touched Massive's `age` case is red at step 7440, 13.8 × a median of 4.9982e3. The clock banks main_sequence over ticks 7,344–7,648, then he_core with the age standing at 5.814110602e6 years, then main_sequence again by tick 7,936. The first part alone is graded: 19 increments, all of them the flash's slowdown · Repro: logs/M1-D11.touch-window.csv, the life's first 8,000 steps · Cause: measured, tasks/M1-D11.md · Ruling: the lead, 2026-12-23, «A pause keeps the visit (Recommended)»
- Deliver: `tally` keeps a visit open across a pause as § 5 G-AGE words it: same object, every interval between banked to another stage with no age gained, then the same stage again. The pause's own zero intervals stay in their own stage, out of the visit's median → Verify 1, 2 · hand-made cases in `graders_are_graded`: a slowdown, a pause and a long steady burn pass, the same with a real jump after the pause is red, a pause in which the age grew by any amount still cuts, another object cuts → Verify 1 · plant `age-pause-cuts-visit`, its patch, its `cmd` on the graders case, in `plants` and `paths` → Verify 2 · testing.md's row `age`: the reading, four cases, the plant → none — read by the V
- Verify: 1. `bash tests/gpu.sh age physics the_graders` · Pass: 1 passed · Fail: anything else.
  2. the new plant and `burn-clock-skips-all` (re-cut if `python3 tools/pb/verify.py list | grep " · stale - "` names it), each by hand in a scratch copy with Verify 1's command · Pass: both RED · Fail: GREEN.
  3. the lead's run, `python3 tools/pb/verify.py age --force --task M1-D12` [NOT RUN — for you] ~1 h 17 min — basis: the clean copy of 2026-12-23 on linux-pc · Pass: GO, 4 cases · Fail: NO-GO, or fewer cases. Set `SR_AGE_DUMP=<abs dir>` on it: the grader names only the first jump, so a later one in this life would show here for the first time.
- Refusal: BLOCKED is legitimate if Verify 3 is red on another visit: report the visit's ticks, and do not widen the rule to cover it.
- Adversarial: `JUMP` stays 10, no tick leaves the grading, and a pause that adds even a little age cuts. A rule that merges any two visits of a stage would hide a jump behind another stage's burn.
- Handoff: A pause of the clock (other stages banked, no age gained, same object) no longer ends a visit in the age check; four hand-made cases; plant age-pause-cuts-visit; testing.md's age row now says four cases.
  Verify 1 PASS; Verify 2 PASS (both plants RED by hand); Verify 3 PASS, the lead's run: GO, 4/0, 1 h 04 min, linux-pc. main_sequence's worst is 5.4 × its visit's median.
  Owed: the new plant has no harness arm (M1-TR1a's --redarm age is its first). No separate claim: the run is the scope's proof on this tree.
  Not acted on: the touched life's erase took 20.6 % of the mass against a 20 % floor (34.2 % on 2026-11-30); passes, cause not measured. Detail: tasks/M1-D12.md.
  Model: claude-sonnet-5-6, high. Next: M1-TR1a (Sonnet 5.6, high).

## M1-TR1a · The sweep made short, 1 of 2 — `conservation` and `age` · **BUILD** · Sonnet 5.6, high · switch · (AFTER M1-D6)
- Status: DONE (2026-12-24 10:01)
- Carried flags: [M1-TB, 2026-12-22] the runner already takes a narrower run for a plant alone: its own `cmd` in tools/pb/verify.json (PLAYBOOK §A.2, «A plant's own `cmd`»), the scope's whole run kept for the healthy arm; no plant uses it yet. The healthy arm is 2 h 08 min for `conservation`, 2 h 11 min for `age` (M0-V16-r2's loop), so it runs once, before the plants, and the sweep reads that pass · [M1-D6, 2026-12-23] no-grav-work is re-cut on the tree and no longer stale, not armed (removed line identical to the old patch's): your run of conservation's plants is its first proof · [M1-D11, 2026-12-23] you wait on M1-D12, not M1-D11: the clock is right, the age check changes; its plant age-pause-cuts-visit makes age 4 plants · [M1-D12, 2026-12-23] M1-D12 built the pause rule: `age` now has 4 plants, and age-pause-cuts-visit (cmd: the graders case) is RED by hand only — your --redarm age is its first harness proof; its row in testing.md says four cases now. You wait on the lead's `age` run (M1-D12's Verify 3) · [M1-D12, 2026-12-23] M1-D12 is DONE: you are unblocked. `age` was GO 4/0 on linux-pc, 1 h 04 min (the lead's run, logs/M1-D12.age.log), before any harness arm of its 4th plant; its erase reads 20.6 % against a 20 % floor
- Read: this file (rules + this task) + docs/agent/testing.md (the rows `conservation`, `age`) + m1_rules.md § R26 + milestones/m0/reports/test_time_1.md
- Deliver: each of the eight plants of `conservation` (5) and `age` (3) armed on the shortest run that turns it red — a dump and a window, or the one case it breaks — through its own `cmd`, the scope's whole run unchanged → Verify 1, 2, 3 · a plant that no short run turns red stays long, named with its time → none — the handoff
- Verify: 1. after the last edit, the lead's run, `python3 tools/pb/verify.py conservation age --force --task M1-TR1a` [NOT RUN — for you] ~2 h 11 min — basis: `age`, the longer of the two, took 7,832 s beside the others in M0-V16-r2's loop on linux-pc · Pass: GO, 7 and 4 cases · Fail: NO-GO, or fewer cases.
  2. `python3 tools/pb/verify.py --redarm conservation --task M1-TR1a`, then `age` the same way · Pass: every plant RED · Fail: GREEN; an arm over 10 min is the lead's.
  3. `python3 tools/pb/verify.py --redarm --moved --eta --task M1-TR1a | grep -E "^(conservation|age) "` · Pass: no healthy arm on either line, or no line at all, the plants proven · Fail: `the clean copy` still named
- Pass: the eight arms of Verify 2 add up to under 2 h 20 min in logs/loop_times.jsonl, against 17 h 10 min for the same eight on 2026-12-22's estimate. Fail: more
- Adversarial: a short run that goes red for another reason than the planted bug. The failing check must be the one the plant names.
- Handoff: Each plant of `conservation` (5) and `age` (4) has a short `cmd`, the whole runs unchanged; 9/9 RED on the check each names, both clean copies GO (lead's runs, 2026-12-23, linux-pc, RTX 5090).
  Arms 50 min 44 s in all (Pass < 2 h 20 min), read from the redarm logs; Verify 3 «not moved»; claim GO: `conservation` 7/0, `age` 4/0 read from M1-D12's run.
  Deviation: Verify 1 was not re-run with --force — the claim and M1-D12's run are the two whole runs on the tree.
  Weak spot: a `cmd` plant has no unplanted arm; after a physics change, run its command unplanted before trusting its red (testing.md says it).
  Not acted on: the runner's ETA prices an unrecorded `cmd` arm at the whole scope. Detail: tasks/M1-TR1a.md.
  Model: claude-sonnet-5-6, high. Next: M1-TR1b (Sonnet 5.6, high).

## M1-D13 · A harness edit throws away every pass, so hours of green runs are run again · **BUILD** · Opus 5.6, high · switch · (AFTER M1-TR1a; filed by M1-TR1b)
- Status: DONE (2026-12-24 14:59)
- Carried flags: [M1-TR1b, 2026-12-24] run this one first: D14 to D17 edit the runner or its scripts and each ends on the command built here. logs/M1-TR1b.passes.json holds, taken before any harness edit, the per-file hashes behind the 14 standing passes (M1-TR1b's five, 3 h 37 min, among them), the runner's hash and each armed scope's check_key
- Ask (verbatim): the lead, 2026-12-24, «I dont want to re-run stuff we already ran, make sure the tasks do that. We ran it for a long time, this is not supposed to happen again if the tests already passed» and «I want all the optimizations we can before we run the whole thing again»
- Blocks: M1-TR1b
- Caused by: unknown
- Files: tools/pb/verify.py (`fingerprint`, `check_key`, `plant_reach`, `green_state`, `plant_proofs`) · tools/pb/proposals.md · logs/M1-TR1b.passes.json
- Read: this file (rules + this task) + the files above
- Symptom: a pass is keyed on the whole of verify.py and on every script its commands name (tests/gpu.sh), and a plant's proof on verify.py too: one edit to either voids every group's pass and proof, though no game or test file moved · Cause: measured, read from `fingerprint` and `check_key`
- Deliver: a carry call (`verify.py carry --from <record> --task <ID>`, or a better shape you name) that keeps a pass, a plant proof standing when the only files moved since are harness files from a declared list (tools/pb/verify.py, tests/gpu.sh, tests/cargo.sh), written as its own record naming what it carried from, any other file or manifest entry moved: not carried, the file named. This block's own edit carried the same way → Verify 1, 2, 3 · a plant that carries past a moved test file, red → Verify 2 · the proposal row, `asked` → none — a row
- Verify: 1. `python3 tools/pb/verify.py tools_selftest --task M1-D13` · Pass: GO · Fail: NO-GO.
  2. `python3 tools/pb/verify.py --redarm tools_selftest --task M1-D13` · Pass: every plant RED · Fail: GREEN.
  3. after the carry, `python3 tools/pb/verify.py touch fit squeeze endings stages --eta --task M1-D13 | tail -3` · Pass: 0 units to run, 5 read and not run · Fail: any unit to run. Never `--force`, never a game group.
- Refusal: BLOCKED is legitimate if a pass cannot be carried without trusting a moved game or test file.
- Adversarial: a harness edit that changes what a test runs (a filter, a flag, an env var) would be carried as if it had not. Carry nothing whose command line or manifest entry reads differently.
- Handoff: `verify.py carry --from <passes.json> --task <ID>` keeps passes and red arms past an edit to verify.py, tests/gpu.sh or tests/cargo.sh (declared in verify.json, `harness`), nothing run, about 15 s. Any other file or the entry moved: not carried, named.
  Done for this block's own edit: 13 passes and 127 red arms carried; touch, fit, squeeze, endings, stages: 0 to run (linux-pc). tools_selftest 13 of 13, 8 of 8 plants RED, `carry-moved` new. Detail: tasks/M1-D13.md.
  Deviations: verify.json gains `harness` and a skip class for the proposals; docs/agent/testing.md gains the call's row; the self-test's first run was red on an old stub, fixed.
  Limit: a script's inside is not compared, so whoever edits gpu.sh or cargo.sh shows the same tests run first (flagged to D15, D17).
  Measured, not filed: `--redarm --moved --eta` takes over two minutes, re-reading the records for each scope; it only estimates.
  Proposal: tools/pb/proposals.md, asked, for the phase's V. Model: claude-opus-5-6, high. Next: M1-D14 (Opus 5.6, high).

## M1-D14 · A planted-bug check first re-runs its whole group in a copy, though the group just passed · **BUILD** · Opus 5.6, high · switch · (AFTER M1-D13; filed by M1-TR1b)
- Status: DONE (2026-12-24 15:07)
- Carried flags: [M1-D13, 2026-12-24] carry with --from milestones/m1/logs/M1-D13.passes.json, after your last edit to verify.py; it writes logs/M1-D14.passes.json for D15. tools_selftest always runs again. Your proposal row goes beside M1-D13's in tools/pb/proposals.md: a row's md5 is the whole file's, so M1-D13's stops matching once you edit and yours must hold the final md5
- Ask (verbatim): the lead, 2026-12-24, «I dont want to re-run stuff we already ran, make sure the tasks do that. We ran it for a long time, this is not supposed to happen again if the tests already passed» and «I want all the optimizations we can before we run the whole thing again»
- Blocks: M1-TR1b
- Caused by: unknown
- Files: tools/pb/verify.py (`redarm`, `copy_proof`, `clean_proof`, `campaign_eta`) · tools/pb/proposals.md
- Read: this file (rules + this task) + the files above + tasks/M1-TR1b.md
- Symptom: `--redarm` skips the unplanted copy run only with BOTH a pass on these bytes and an older « copy record »; M0-V16-r2's records are keyed on the whole entry, so M1-TR1b's plant edits voided all five and each arm set began with a full re-run (about 10 to 16 h) right after 3 h 37 min of GO · Repro: `python3 tools/pb/verify.py --redarm touch --eta --task M1-D14` reads « the clean copy + 1 plant(s), ~7 h 14 min » · Cause: measured
- Deliver: when a whole-group pass stands on these bytes, no unplanted copy run, with or without a record. In its place a check of no test time: each file the pass is keyed on is in the copy, byte for byte, one missing or different is NO-GO naming it, never a silent re-run. `--with-clean` still runs one when asked. No standing pass: as today → Verify 1, 2, 3 · a plant for the copy that lacks a file → Verify 2 · carry (M1-D13) → Verify 3 · the proposal row → none — a row
- Verify: 1. `python3 tools/pb/verify.py tools_selftest --task M1-D14` · Pass: GO · Fail: NO-GO.
  2. `python3 tools/pb/verify.py --redarm tools_selftest --task M1-D14` · Pass: every plant RED · Fail: GREEN.
  3. after the carry, `python3 tools/pb/verify.py --redarm touch --eta --task M1-D14` · Pass: 1 arm to run, no clean copy · Fail: a clean copy listed.
- Adversarial: a file a test reads that git ignores and no `paths` names is absent from the copy and reds every plant falsely. A RED counts only if its failing check is the one the plant names.
- Handoff: Where the whole group's pass stands on these bytes, `--redarm` arms the plants only, copy record or not. Each arm's fresh copy is compared byte for byte with the files that pass is keyed on; one missing or different is NO-GO naming it. No standing pass, `--with-clean` and `outside` scopes: as before.
  linux-pc: tools_selftest GO 13 of 13; 9 of 9 plants RED, `copy-lacks` new, red on its own checks; carry 13 passes and 127 red arms; `touch` 1 arm, no clean copy, ~3 h 33 min (was ~7 h 14 min); fit, squeeze, endings, stages: no clean copy either. Detail: tasks/M1-D14.md.
  Limit: a file git ignores that no `paths` names is not compared. With no copy record a RED line prints the failing checks its log names, and the arming task judges them (flagged to M1-TR1b): verify.json does not say which check a plant names.
  Deviations: verify.json gains the plant, docs/agent/testing.md its two rows; 15 self-test cases pinned to the old rule were rewritten, none dropped.
  Proposal: tools/pb/proposals.md, asked, its diff on top of M1-D13's, for the phase's V. For M1-D15: carry --from logs/M1-D14.passes.json.
  Model: claude-opus-5-6, high. Next: M1-D15 (Opus 5.6, high).

## M1-D15 · Tests in scratch copies wait for each other: the shared build lock is held while they run · **BUILD** · Opus 5.6, high · switch · (AFTER M1-D14; filed by M1-TR1b)
- Status: DONE (2026-12-24 15:22)
- Carried flags: [M1-D13, 2026-12-24] carry with --from the newest logs/M1-D<n>.passes.json, after your last edit. It trusts the inside of tests/cargo.sh and tests/gpu.sh: show that the same tests run with the same flags before you carry
- Ask (verbatim): the lead, 2026-12-24, «I dont want to re-run stuff we already ran, make sure the tasks do that. We ran it for a long time, this is not supposed to happen again if the tests already passed» and «I want all the optimizations we can before we run the whole thing again»
- Blocks: M1-TR1b
- Caused by: M0-D9
- Files: tests/cargo.sh (`sr_in_shared_target`, the `cargo` wrapper) · tests/gpu.sh
- Read: this file (rules + this task) + the files above + docs/agent/testing.md § Cargo scopes
- Symptom: in a copy, `cargo test` runs inside the flock on the shared target, so two arms, or a group's eight cases, run one after another · measured 2026-12-24: M1-TR1b's seven short binaries, built one at a time and run side by side by hand, took about 15 min against 58 min one after another · Cause: read from tests/cargo.sh
- Deliver: the lock covers the build only, the built test binary is copied into the copy's own build folder and run outside the lock, as `sr_build_app` already does for the app → Verify 1, 2 · carry (M1-D13) → Verify 3
- Verify: 1. two scratch copies, each the shortest test (`bash tests/gpu.sh squeeze physics the_sun_like_main_sequence_keeps_tau_kh`, 33 s), started together · Pass: their test times overlap in the two logs · Fail: the second starts after the first ends.
  2. one of the two planted (`q-h-tiny`), the other clean, three times · Pass: planted RED and clean GREEN each time · Fail: one runs the other's binary.
  3. after the carry, `python3 tools/pb/verify.py touch fit squeeze endings stages --eta --task M1-D15 | tail -3` · Pass: 0 units to run · Fail: any.
- Adversarial: M0-D9's fault back: a clean arm running a plant's binary out of the shared folder. No whole group is run to prove this block.
- Handoff: In a scratch copy the build lock now covers the build only: tests/cargo.sh copies the test binary into the copy's own build/target/redarm-tests/ under the lock, frees it, then runs that copy. Same cargo line and flags; gpu.sh, cpu.sh and the real tree's path unchanged.
  Verify 1 PASS, linux-pc: two copies' tests ran side by side for 16 s (before: the second began 12 s after the first ended). Verify 2 PASS: planted RED and clean GREEN, 3 of 3. Verify 3 PASS: 0 units to run after the carry. The harness's own `--redarm ending`: 2 of 2 RED.
  Deviations: other short tests than the named one, whose 33 s is its planted time; clean it is a life of over an hour (Verify 1 on endings' failed-star cloud, Verify 2 on a burn test that holds Q_H by hand). docs/agent/testing.md § Cargo scopes brought up to date.
  Limits: builds still queue, about 12 s each for sr-engine; one test binary per cargo test call, a second is refused; without flock (Git Bash) the tests still run inside the lock.
  No gain in the harness until M1-D16 raises arms_at_once. Carry on with --from logs/M1-D15.passes.json. Detail: tasks/M1-D15.md.
  Model: claude-opus-5-6, high. Next: M1-D16 (Opus 5.6, high).

## M1-D16 · Planted-bug checks run one at a time, and the sweep takes one group after another · **BUILD** · Opus 5.6, high · switch · (AFTER M1-D15; filed by M1-TR1b)
- Status: DONE (2026-12-24 15:55)
- Carried flags: [M1-D13, 2026-12-24] carry with --from the newest logs/M1-D<n>.passes.json, after your last edit to verify.py. arms_at_once is in no key, so raising it voids nothing · [M1-D15, 2026-12-24] tests now run outside the build lock, builds still queue (about 12 s each for sr-engine): an arm's timeout_s must hold the builds queued ahead of it, and a measure of tests side by side needs tests longer than that. Carry --from logs/M1-D15.passes.json
- Ask (verbatim): the lead, 2026-12-24, «I dont want to re-run stuff we already ran, make sure the tasks do that. We ran it for a long time, this is not supposed to happen again if the tests already passed» and «I want all the optimizations we can before we run the whole thing again»
- Blocks: M1-TR1b
- Caused by: unknown
- Files: tools/pb/verify.json (`arms_at_once`, 91 of 102 groups at 1) · tools/pb/verify.py (`moved_sweep`) · tools/pb/proposals.md
- Read: this file (rules + this task) + the files above + docs/agent/testing.md:257 (M0-D108) + m1_rules.md § R26
- Symptom: the last sweep estimate was 41 h 52 min of arms in a row on a machine with 32 cores and a 32 GB card · Cause: `arms_at_once: 1` and `moved_sweep`'s loop, read; how many GPU tests fit at once is not measured
- Deliver: measure a test process's card memory and its slow-down at 2, 4, 6 side by side, with short tests → none — numbers, in the task file · `arms_at_once` raised where those numbers allow, never for a timing or frame-paced check (M0-D108, MV-6) → Verify 1 · `--redarm --moved` runs groups side by side within one machine-wide limit → Verify 2, 3 · carry (M1-D13) → Verify 4
- Verify: 1. two plants of one group armed side by side · Pass: both RED, their times overlap · Fail: GREEN, or one after the other.
  2. `python3 tools/pb/verify.py tools_selftest --task M1-D16` · Pass: GO · Fail: NO-GO.
  3. `python3 tools/pb/verify.py --redarm tools_selftest --task M1-D16` · Pass: every plant RED (one of them: the limit ignored) · Fail: GREEN.
  4. after the carry, `python3 tools/pb/verify.py touch fit squeeze endings stages --eta --task M1-D16 | tail -3` · Pass: 0 units to run · Fail: any.
- Adversarial: a test that reds from a full card or a timeout reads as a caught plant. Raise the limit only on numbers, and read each RED's failing check.
- Handoff: The sweep (`--redarm --moved`) now runs groups side by side within one limit of 8 slots, longest first, then the clock-graded ones and those that declare nothing, each alone. `arms_at_once` is 4 on 53 GPU groups, 8 on 27 CPU groups, 2 on held_core and sun_burn, still 1 on 8 clock-graded groups and build.
  Measured, linux-pc, RTX 5090: four lives side by side do 1.5 times the work of one after another, six barely more. Memory is not the limit: 2.5 GiB at most a process, of 32.
  Verify 1 to 4 PASS: stages' two plants RED side by side on their own checks, tools_selftest 13 of 13 and 10 of 10 RED, 0 units to run after the carry. A real sweep of eos, rates, grav_selfforce and fft: 7 of 7 RED, 3 min. My first claim read each raised `arms_at_once` as a changed check and began arming those groups again: stopped, fixed in verify.py (adapter, age_clock, booking, box, burn_order armed RED on the way). None of these arms runs again.
  Sweep estimate: 13 h 06 min before, 5 h 05 min now, a thin basis: arms run slower side by side, and touch, fit and squeeze are priced at their whole scope.
  Measured, not filed (its gain is not measured): builds queue one at a time, 13 to 26 s each, so short groups gain nothing side by side and about 295 arms wait over an hour on them; several build folders would lift it.
  Filed M1-D19: `cpu_gpu` is red, and has been since a35ba1cd (2026-12-21). It would red M1-V1's loop. Proposal M1-D16.diff, asked. Detail: tasks/M1-D16.md. Carry on with --from logs/M1-D16.passes.json.
  Model: claude-opus-5-6, high. Next: M1-D19 (Opus 5.6, high).

## M1-D19 · The GPU and its CPU twin disagree on the cold disk's energy since 21 December · **BUILD** · Opus 5.6, high · switch · (AFTER M1-D16; filed by M1-D16)
- Status: DONE (2026-12-24 16:25, started 16:07)
- Ask (verbatim): none, found by M1-D16 while measuring
- Blocks: M1-V1 (its loop reads `cpu_gpu` red, and the sweep cannot arm `cfl-gpu`)
- Caused by: unknown (one of the blocks committed together in a35ba1cd: M0-D281 … M0-D297)
- Files: crates/sr-engine/shaders/hydro.wgsl and crates/sr-physics/src/reference/hydro.rs (the HLLC face flux, `face_work`, `heat_at`): suspects, their diff read · crates/sr-engine/tests/gpu/cpu_gpu.rs, its head read
- Read: this file (rules + this task) + the files above + milestones/m0/tasks/M0-D285.md + milestones/m0/tasks/M0-D286.md + docs/agent/testing.md:105 + m1_rules.md § R13
- Symptom: `bash tests/gpu.sh cpu_gpu physics` · `the_collapsing_disk_gpu_against_the_twin` fails: relative L1 in E 2.896e-3, the band 1e-3; the two other cases pass. The same figure on every run, linux-pc, RTX 5090. Green at 3452a6f9, ab35a065 and b98a8466, red at a35ba1cd (2026-12-21), e5280005, 5cd09d97, e2a00020 and on the tree of 2026-12-24, so neither the driver nor an M1 task. Its last run in the loop is of 2026-12-10 · Suspected cause: M0-D286 shares a face's cost by the two cells' heat above their floors, a small difference of large numbers in f32 on a cold disk; not measured
- Deliver: which of the commit's changes parts the two, and where on the disk → none — evidence, in the handoff · the smallest fix, on the twin and the shader alike → Verify 1, 2 · the scopes and red arms the fix voids, counted before it is kept: a fix that voids a long life's pass is asked first → none — the handoff
- Verify: 1. `python3 tools/pb/verify.py cpu_gpu twin face_work --task M1-D19` · Pass: GO · Fail: NO-GO.
  2. `python3 tools/pb/verify.py --redarm cpu_gpu --task M1-D19` · Pass: `cfl-gpu` RED on the clocks' line · Fail: GREEN.
- Refusal: the 1e-3 band is the contract's (§5.1). Where the difference is honest f32 rounding, the band is a question to the lead, never loosened here.
- Handoff: The GPU and its twin agree on the cold disk: E 6.0e-5 against 1e-3 (was 2.9e-3). Cause: M0-D286 shares a face's cost by heat above the floor, which at the floor is rounding, in the rim first. Not a port error.
  Fix, twin and shader: away from a held core each cell's weight gains 1 % of its floor's heat (`FLOOR_SHARE`). Verify 1 GO (3, 6, 6 cases); Verify 2 `cfl-gpu` RED on the clocks, new plant `share-floor-off` RED on E. linux-pc, RTX 5090.
  Override of M0's contract, §0.5 [M0-D286]: m1_contrat.md §0.2 Q8 and §0.3. The lead, 2026-12-24: «(a) Keep it, no extra run (Recommended)».
  Voided: 80 scopes (302 plants) are keyed on the two files; all twelve ⏱ scopes could have moved, seven of them passed before the fix. No life has run with it: M1-V1's forced loop does.
  By hand in a scratch copy, same code: jeans, collapse, sod green, held_core 23 of its 33 cases; the other ten NOT RUN.
  Filed: M1-D20, a `calibrate_bisect` case red since a35ba1cd, not from this fix. Detail: tasks/M1-D19.md.
  Model: claude-opus-5-6, high. Next: M1-D20 (Opus 5.6, high).

## M1-D20 · The one-step frames of a collapse last 19 steps where a test cuts at 20, red since 21 December · **BUILD** · Opus 5.6, high · switch · (AFTER M1-D19; filed by M1-D19)
- Status: DONE (2026-12-24 16:49, started 16:27)
- Ask (verbatim): none, found by M1-D19 while measuring
- Blocks: M1-V1 (its loop reads `calibrate_bisect` red)
- Caused by: unknown (suspect M0-D281, committed in a35ba1cd)
- Files: crates/sr-engine/tests/gpu/calibrate_bisect.rs:1040-1110, read · crates/sr-engine/shaders/react.wgsl and crates/sr-physics/src/reference/react.rs, their diff in a35ba1cd read
- Read: this file (rules + this task) + the files above + milestones/m0/tasks/M0-D281.md + the row `calibrate_bisect` of docs/agent/testing.md
- Symptom: `bash tests/gpu.sh calibrate_bisect physics a_life_steps_one_at_a_time` fails at line 1102: 19 one-step frames, at least 20 asserted, 22 measured at M0-D87; the core collapse gives way to `iron_core` at the 19th. Green at b98a8466, red at a35ba1cd, e2a00020 and on the tree of 2026-12-24, with and without M1-D19's fix (linux-pc, RTX 5090, 5 s) · Suspected cause: M0-D281 lets iron breakup draw heat only down to the hold's band, so the collapse ends sooner; the scene runs gravity and reactions alone, no flow; not measured
- Deliver: the change that shortened the stretch, by taking it out alone in a scratch copy → none — evidence, in the handoff · if it is M0-D281's ruled physics, the test's scene or its cut moved so that the cut still falls inside the stretch, never the assertion dropped → Verify 1, 2 · if it is a defect, its own fix, asked first where it voids a long life's pass → Verify 1
- Verify: 1. `python3 tools/pb/verify.py calibrate_bisect --task M1-D20` · Pass: GO, 20 cases · Fail: NO-GO, or fewer cases.
  2. the plants of `calibrate_bisect` that grade this case, by `python3 tools/pb/verify.py --redarm calibrate_bisect --task M1-D20` · Pass: RED · Fail: GREEN; an arm over 10 min is the lead's.
- Adversarial: a lower number that passes and no longer tests the cut. The checkpoint must still land inside the stretch of one-step frames.
- Handoff: The one-step case passes again: only the test's scene moved, no law or shader, and every assertion stands. Cause: M0-D281's cap on the iron breakup's heat, taken out alone in a scratch copy, makes the old scene pass.
  Its cold block sat on the hold's band, where the booked heat is an f32 residue, so rounding picked the collapse's last step (the filed 19 was 18 in a row and one stray).
  Fix: the block starts at T 3,000 instead of 1 and pays the whole cost. The stretch is 27 frames, steps 2 to 28, and the cut at 20 falls 8 steps inside. Aligned: docs/agent/testing.md, the scope's desc in verify.json.
  Verify 1 GO, 20 cases, 2 min. Verify 2 GO, 12 of 12 plants RED, `calibrate-one-step-never` on this case. linux-pc, RTX 5090.
  Deviation: the red arm ran 15 min, past the 10 min that are the lead's; the harness had estimated 5.
  Not filed, NOT PROVEN (source only): in a life on the band, «core collapse» could show again for a frame. Seen only in this test's bare scene. Detail: tasks/M1-D20.md.
  Model: claude-opus-5-6, high. Next: M1-D17 (Sonnet 5.6, high).

## M1-D17 · `touch`, `fit` and `squeeze` run their tests one after another inside a group · **BUILD** · Sonnet 5.6, high · switch · (AFTER M1-D16; filed by M1-TR1b)
- Status: DONE (2026-12-24 17:33)
- Carried flags: [M1-D13, 2026-12-24] carry with --from the newest logs/M1-D<n>.passes.json, after your last edit to tests/gpu.sh. It trusts the inside of the script: your Verify 1 (the same tests listed) comes before the carry · [M1-D16, 2026-12-24] arms_at_once 4 counts one GPU test a process. Tests side by side inside one gain about 1.5 times at four, each 2.6 times slower, nothing past that: hold touch, fit and squeeze to that, and lower their arms_at_once if their planted commands run several tests at once. Carry --from the newest logs/M1-D<n>.passes.json (M1-D16's, or M1-D19's) · [M1-D19, 2026-12-24] The gas physics moved after the 24 December passes (M1-D19). Carry them all the same: the lead chose no re-run before M1-V1's forced loop
- Ask (verbatim): the lead, 2026-12-24, «I dont want to re-run stuff we already ran, make sure the tasks do that. We ran it for a long time, this is not supposed to happen again if the tests already passed» and «I want all the optimizations we can before we run the whole thing again»
- Blocks: M1-TR1b
- Caused by: unknown
- Files: tests/gpu.sh (`--test-threads=1`)
- Read: this file (rules + this task) + tests/gpu.sh + logs/M1-TR1b.{touch,fit,squeeze}.log
- Symptom: on 2026-12-24 `touch` took 3 h 33 min (2 tests), `fit` 2 h 17 min (3), `squeeze` 1 h 37 min (5), each test waiting for the one before · Cause: `--test-threads=1`, read; why it is 1 and what side by side saves are not measured
- Deliver: those three modules' tests run side by side, the commands and manifest entries unchanged, output still readable and the counts unchanged → Verify 1, 2 · a test that shares a folder, a file or a counter keeps its module at 1, named → none — the handoff · carry (M1-D13) → Verify 3
- Verify: 1. `bash tests/gpu.sh squeeze physics the` before and after, `--list` only · Pass: the same tests · Fail: one gained or lost.
  2. the two shortest tests of one module side by side · Pass: both pass, as alone · Fail: any difference. The first whole run side by side is the next one a code change forces: none is run for this block.
  3. after the carry, `python3 tools/pb/verify.py touch fit squeeze endings stages --eta --task M1-D17 | tail -3` · Pass: 0 units to run · Fail: any.
- Refusal: BLOCKED or « kept at 1 » is legitimate where the tests share state.
- Handoff: touch, fit and squeeze now run their tests side by side (4 at most, tests/gpu.sh); other modules stay at 1; commands, manifest and counts unchanged. None kept at 1: folders are per life; the engine's one-per-process output capture and heat-warning count are shared but none of the three grades them (some heat warnings may print).
  Verify 1 PASS (same tests). Verify 3 PASS after the carry (0 units to run). 4 passes not carried (classify, conservation, ending, objects): M1-D19's hydro files, not this edit.
  Verify 2 PASS, the lead's run on laserax-ai: fit's massive and giant whole, together, 2 passed in 28 min; before it, both cut at 2,500 steps printed the same lines alone and together. The saving on whole lives is not measured. Scratch copy /tmp/claude-1000/s/959571002465/scratchpad/d17.
  Seen, not filed (no defect): squeeze gains little, its giant life still waits for the Sun-like's (squeeze.rs, outside Files). Detail: tasks/M1-D17.md. Ran on: model=claude-sonnet-5-6 level=high. Next: M1-TR1b (Sonnet 5.6, high), its blockers all done.

## M1-TR1b · The sweep made short, 2 of 2 — `touch`, `fit`, `squeeze`, `endings` and `stages` · **BUILD** · Sonnet 5.6, high · switch · (AFTER M1-TR1a)
- Status: DONE (2026-12-24 23:17)
- Carried flags: [M1-TB, 2026-12-22] `touch`, `fit` and `squeeze` have one command, so a plant narrows through its own `cmd`, as in M1-TR1a; `endings` and `stages` have cases, so a plant names its `case`, or a new short case, and a `cmd` is refused there. The healthy arms: 3 h 37 min `touch`, 2 h 18 min `fit`, 1 h 21 min `squeeze` (M0-V16-r2's loop); `stages`' own is proven · [M1-TR1a, 2026-12-24] M1-TR1a's measures: a short run is not always enough — three energy plants stay green on 2,000 steps and need their one case; per-arm seconds are in the redarm log (`-- <scope> · exit= · N s`), loop_times.jsonl holds campaign totals; with no standing clean-copy GO the red arm runs the whole scope first, so plan the lead's run with it; the ETA overprices an unrecorded `cmd` arm · [M1-TR1b, 2026-12-24] Verify 1 is MET and is never run again, never with --force: GO, 2, 3, 5, 8 and 3 cases, the lead's run, 2026-12-24 14:38 (logs/M1-TR1b.<group>.log). D13 to D17 keep it standing. Left once they are DONE: Verify 2 (the planted arms only, no whole run), Verify 3, R26, the claim (reads the standing GO), the close. If a harness change leaves it not standing, stop and say so: do not re-run it · [M1-D14, 2026-12-24] `--redarm` runs no clean copy on the five scopes now. No copy has passed under their new entries, so each RED line ends with the failing checks its log names: check each against its plant's in tasks/M1-TR1b.md before counting it; a red on a missing file is the copy's, not the plant's · [M1-D16, 2026-12-24] stages' two arms are done, both RED on the plants' own checks (logs/M1-D16.stages.redarm.log): not to be armed again. The sweep now runs groups side by side; its estimate still prices touch, fit and squeeze at the whole scope until each is armed once, so arm those before reading Verify 3 · [M1-D19, 2026-12-24] The gas physics moved after your Verify 1 (M1-D19, 2026-12-24); the lead chose no re-run, M1-V1's forced loop covers it. Your planted arms run on the new physics: read each RED's failing check, as one could come from the physics and not the plant
- Read: this file (rules + this task) + M1-TR1a's handoff + docs/agent/testing.md (the rows `touch`, `fit`, `squeeze`, `endings`, `stages`) + m1_rules.md § R26
- Deliver: each of the six plants — `edit-ignored`, `preset-wide`, `q-h-tiny`, `fate-swap`, `stage-hold-one`, `stage-hold-long` — armed on the shortest run that turns it red, the scopes' whole runs unchanged → Verify 1, 2, 3 · a plant that no short run turns red stays long, named with its time → none — the handoff · R26's last figures brought up to date in m1_rules.md → none — read by M1-V1
- Verify: 1. after the last edit, the lead's run, `python3 tools/pb/verify.py touch fit squeeze endings stages --force --task M1-TR1b` [NOT RUN — for you] ~3 h 37 min — basis: M0-V16-r2's whole forced loop, these five side by side in it, on linux-pc · Pass: GO, 2, 3, 5, 8 and 3 cases · Fail: NO-GO, or fewer cases.
  2. `python3 tools/pb/verify.py --redarm <scope> --task M1-TR1b`, once for each of the five · Pass: every plant RED · Fail: GREEN; an arm over 10 min is the lead's.
  3. `python3 tools/pb/verify.py --redarm --moved --eta --task M1-TR1b | tail -2` · Pass: under 8 h, against 41 h 50 min on 2026-12-22 · Fail: more
- Adversarial: a short run that goes red for another reason than the planted bug. The failing check must be the one the plant names.
- Handoff: Each of the six plants runs on a short run and is RED on its own check; the whole runs are unchanged (linux-pc, RTX 5090). No plant stays on a whole scope.
  Arms: q-h-tiny 42 s, preset-wide 3 min 17 s, stage-hold-one, -long 5 min 41 s, 5 min 31 s (M1-D16), fate-swap 15 min 16 s, edit-ignored 21 min 40 s (the last two the lead's, side by side).
  Verify 1 PASS (lead's run, 3 h 33 min, before M1-D19's gas change, not re-run); 2 PASS; 3 PASS: sweep about 4 h 06 min, thin basis, against 41 h 50 min. R26 updated.
  Not proven: touch_window has not run unplanted since M1-D19, which testing.md asks for. Its red shows the trigger passed (X_H,c 0.386 under 0.5) with no edit landing; flagged to M1-V1.
  Detail: tasks/M1-TR1b.md. Claim: touch fit squeeze endings stages, reading the standing passes.
  Model: claude-sonnet-5-6, high. Next: M1-D18 (Opus 5.6, high).

## M1-D18 · A step costs about 35 ms inside the tests and 2.7 ms in the engine alone · **BUILD** · Opus 5.6, high · switch · (AFTER M1-TR1b; filed by M1-TR1b)
- Status: DONE (2026-12-24 23:36, started 23:22)
- Carried flags: [M1-D16, 2026-12-24] `ledger` alone keeps the 5090 21 to 34 % busy, another project's share included; two life windows side by side 71 %, four 85 %; one alone was not read (logs/M1-D16.log)
- Ask (verbatim): the lead, 2026-12-24, «I dont want to re-run stuff we already ran, make sure the tasks do that. We ran it for a long time, this is not supposed to happen again if the tests already passed» and «I want all the optimizations we can before we run the whole thing again»
- Blocks: nothing
- Caused by: unknown
- Files: crates/sr-engine/src/headless.rs (a frame every 16 steps under `--until`), crates/sr-engine/src/watch.rs, crates/sr-engine/tests/gpu/endings.rs: suspects, not opened for this
- Read: this file (rules + this task) + the files above + m1_rules.md:81
- Symptom: `endings`' Sun-like life: 171,009 steps in 6,039 s, 35 ms a step, beside other groups; the Sun-like alone in the engine is 2.68 ms a step (M1-TP, 2026-12-22). The touch window alone: 55 ms a step · Suspected cause: the observers read the state back every 16 steps; not measured
- Deliver: the time of a test step split between physics, read-back, observers, ledger and the rest, from runs under 10 min → none — a report · a D block for the fix, filed to land with the first block that changes engine code anyway, so that no pass is voided for speed alone → none — evidence. No source edit here.
- Verify: 1. `git status --short crates` before and after · Pass: the same · Fail: a source moved.
- Handoff: A test step is slow because of the ledger's read-back, not the observers: after every frame `take_booked` copies 30 whole-world planes (77 MB) off the card and adds them up on the processor, 93 to 220 ms.
  That is 6 to 14 ms a step in frames of 16, and 96 ms a step while an edit waits for its trigger, which is the touch window. The 2.7 ms was the card's own time; by the wall clock the engine alone takes 15 ms on that dump.
  The remedy, tried in a scratch copy: 17.5 to 5.0 ms a step mid-life, 107 to 18.5 with an edit waiting, the ledger and the final dump the same bytes in five pairs. Filed as M1-D21 (Sonnet 5.6, high: cause measured, sums in the same order), DEFERRED to the first block that changes the engine; flagged to M1-TG1.
  Limits: the 35 ms was not reproduced (nearest 20.1 and 31.6, box loaded); no whole-life time after the fix is given. If a fix from M1-TV1 changes crates/sr-engine before M1-V1's sweep, M1-D21 goes with it.
  Measured, not filed: recording 256 steps at once costs 5.6 to 12 ms a step against 1.3 to 1.8 at 16; it slows long --steps runs only, and the chunk also sets when the ledger is read (tasks/M1-D18.md).
  Verify 1 PASS on linux-pc: git status of crates the same before and after, every file's hash too. No scope run: nothing a scope reads changed.
  Model claude-opus-5-6, high. Next: M1-TV1 (Sonnet 5.6, high).

## M1-TV1 · UI/UX pass — the star panel, the edge and the tools · **BUILD** · Sonnet 5.6, high · switch · (AFTER M1-TR1b)
- Status: DONE (2026-12-25 00:11)
- Carried flags: [M1-T1, 2026-12-22] a capture's paint action edits cells directly and never goes through left::Button, so it cannot show §1.1's margin press or flick past the edge; both are unproven with a real pointer (tasks/M1-T1.md)
- Read: this file (rules + this task) + docs/agent/running.md § Captures + m1_contrat.md
- Deliver: every state Phase 1 changed captured into images/tv1/ and looked at — a star with a second object beside it, an iron core's age line, a just-painted stroke at 5 and at 12 units of game time (its name and its age), strokes from and past each edge, one second and one tap of Heat, the neutron star at zoom 8 — each filed as a D, flagged for the lead or passed with one line → Verify 1 · a page with only the captures that need the lead's eyes, the remarks verbatim in reports/review1.md, then triaged → Verify 1
- Verify: 1. `ls milestones/m1/images/tv1/*.png | wc -l` · Pass: ≥ 11, one for each state above, every one named in tasks/M1-TV1.md · Fail: fewer, or a capture with no verdict
- Pass: every state captured, looked at and triaged. Fail: a state missing, or a remark not tied to a capture
- Adversarial: the neutron star's dark cell and the core's swing move with time; one still that looks right proves nothing. Take five, spread over the life.
- Handoff: 60 captures in images/tv1/ (git-ignored), each with a verdict in tasks/M1-TV1.md · remarks: an Opus agent (high) in the lead's place, at the lead's word, verbatim with the triage in reports/review1.md · scripts in tasks/M1-TV1_probe/
  Filed: M1-D22 painted stroke's name and age · M1-D23 iron core «white dwarf» (asks the lead first) · M1-D24 a second star cools the first's «Surface» · flags to M1-D3, M1-TG1, M1-D24
  Passed with a real X pointer: strokes from and past all four edges; Heat tap 937 K, 1 s 1,730 K · NOT PROVEN (static capture): motion, timing, feel, the blast; a real mouse and the browser
  Not filed, the lead's choices (reports/review1.md § Triage): selection mark, faint paint in Glow, cross-shaped spread, Suns vs %, wording, ring at zoom 8, ignition banner
  Deviation: one sub-agent (the reviewer), on the lead's words; no code changed · model=claude-sonnet-5-6 level=high · Next: M1-D22 (Opus 5.6, high)

## M1-D22 · A painted stroke is named and aged differently from run to run: a protostar 10 million years old, or «Gas cloud» for good · **BUILD** · Opus 5.6, high · switch · (AFTER M1-TV1; filed by M1-TV1)
- Status: DONE (2026-12-25 03:35)
- Blocks: nothing
- Caused by: unknown
- Files: crates/sr-app/src/ui/right.rs (`wait_stage`, `early`, the `banked` closure of `update_ended`) · crates/sr-physics/src/observe/stages.rs (the `FailedStar` row, `settled`, `steps_back`), read
- Read: this file (rules + this task) + the files above + m1_contrat.md §0.2 Q4 and §1.5 + tasks/M1-T8.md + tasks/M1-TV1.md + tasks/M1-TV1_probe/pointer.py + reports/review1.md
- Symptom: one gesture (the button held, swept over 60 × 26 cells, Hydrogen, brush 8, ×1; `python3 milestones/m1/tasks/M1-TV1_probe/pointer.py stroke <n>` from the root, about 50 s a run, linux-pc, RTX 5090), 10 runs: 1 read «Protostar: contracting» at once (2.44 million years, 10.0 million at 5 units of game time, «Failed star» and 261 million at 12; images/tv1/stroke-a-*.png) · 1 other was «Failed star» by 12 · of the 9 read at 20 units or later, 7 still read «Gas cloud», the age standing at 1.00 million years, as far as 60 units (images/tv1/stroke-b-*.png), and running it then says «Age stands still until the next stage» · Suspected cause: the protostar row holds on the first frames and §1.5's «last of cloud, collapsing and protostar» keeps it, its clock banking the protostar's years (tasks/M1-T8.md § Readings); a spreading cold cloud rarely reads `settled`, so `FailedStar` never comes
- Deliver: a painted stroke reads «Gas cloud», under 2 million years old, until it is named, in every run (Q4, the lead's words) → Verify 1, 2 · whether gas that only spreads is ever named «Failed star», and what its age line says meanwhile, is a product choice: ask the lead → none — the lead's answer · a case in `ui_star` and one plant → Verify 1
- Verify: 1. `python3 tools/pb/verify.py ui_star strings --task M1-D22`, then `--redarm ui_star` · Pass: GO, one case more, the new plant RED · Fail: NO-GO, or GREEN. 2. ten runs of the gesture above · Pass: none reads «Protostar» or an age past 2 million before «Failed star» · Fail: one does.
- Done when: Verify 1 and 2 pass, on linux-pc
- Handoff: A painted stroke reads «Gas cloud», 1.00 million years at most, until it has been still for 10 t.u., then «Failed star» (the lead: «Gas cloud» until at rest; the age line keeps «Age stands still until the next stage»). Cause: a stroke's first three results fall under the «at rest» bar by chance and the tracker never steps back; with no light they read protostar. ui/right.rs alone now names from what the gas reads each frame; stages.rs untouched, no ⏱ scope can move.
  Verify 1: GO, 27 cases (one more), both new plants RED. Verify 2, linux-pc, RTX 5090, a trace-printing build of the same code: ten strokes, no «Protostar», no age over 1.00 million; in 4 the tracker had latched failed_star, the fault itself. Six stopped 47 to 58 t.u. after the stroke, not 60. One followed further: still at 75, named at 85.
  Deviations: two plants, not one; star-failed-at-once re-cut; m1_contrat.md §0.2 (Q9, Q10), §1.5 and G-NAME amended; a protostar is named only after a collapse (my reading).
  Not filed: the FailedStar row's strict L_H < 0.01 L fails in a frame with no light, so the tracker can read protostar for a frame; it is M0's §1.9.3 row, out of this block's files, and no longer reaches the panel. A latched protostar was not caught live: that arm is the synthetic case's.
  Model claude-opus-5-6, level high. Detail: tasks/M1-D22.md. Next: M1-D23 (rung in its heading).

## M1-D23 · The massive star's iron core still says it may end as a white dwarf · **BUILD** · Opus 5.6, high · switch · (AFTER M1-D22; filed by M1-TV1)
- Status: DONE (2026-12-25 04:02)
- Blocks: nothing
- Caused by: unknown
- Files: crates/sr-physics/src/observe/ending.rs (`Prediction`, its close-call band) · milestones/m0/m0_contrat.md §1.9.5 and §0.5 [M0-D253], read
- Read: this file (rules + this task) + the files above + tasks/M1-TV1.md + reports/review1.md
- Symptom: «Massive star — 15 Suns · ends in a supernova» at its iron core (about step 19,900, mass 8.85 then 8.73 Suns) reads «Supergiant: iron core» over «Fate: white dwarf or supernova, then a neutron star (close call)» (images/tv1/iron-core-paused.png; `bash milestones/m1/tasks/M1-TV1_probe/cap.sh life`, about 12 min) · Cause, read from M0 §1.9.5: within 10 % in sandbox mass of a calibrated threshold the panel names both fates, and it reads today's mass; M0-D253 makes the line sure only from the supernova on
- Deliver: ask the lead first, since it changes M0's §1.9.5 (PLAYBOOK §9): from the iron core on, name the collapse's fate alone, or keep the close call → none — the lead's answer · then that answer, with its override line in m1_contrat.md §0.3, a case and a plant → Verify 1
- Verify: 1. `python3 tools/pb/verify.py ui_star ending --task M1-D23`, then `--redarm` of the scope changed · Pass: GO, the new plant RED · Fail: NO-GO, or GREEN.
- Done when: the lead's answer is on screen for an iron-core star, or N/A on «keep it», on linux-pc
- Handoff: The lead, asked first (Q11): «Name the explosion alone». At iron_core the «Fate» line names one fate, the supernova from √(m_ch · m_up) = 4,484 sb up, else the white dwarf; core_collapse reads as the supernova stage. Contract §0.2, §0.3, §1.7, G-FATE. Seen in the real app at 9.11 Suns (images/M1-D23.fate.png), the iron core painted, not the Massive's own (12 min, not replayed). Wider than filed, same line: a cloud of 1.25 M_up is 5.39 Suns at its iron core and read «white dwarf» alone before exploding (replay in two windows, 9 min 55 s and the rest; the first call refused, exit 4). The cut is my choice inside a measured gap, 3,736 to 4,969 sb; NOT PROVEN for clouds nearer M_up or heavily edited stars. Kept: the supernova / black hole close call at the iron core. Plants: ending-iron-close-call, ending-collapse-names-mass, star-iron-close-call new; ending-band-swap and ending-remnant-names-mass re-cut; ending red-armed whole, ui_star too save two plants the harness vouched for (red at M1-T2). Left to the V: the complete loop. Model claude-opus-5-6, level high. Detail: tasks/M1-D23.md. Next: M1-D24

## M1-D24 · Dropping a second star far away cools the first star's «Surface» by 800 K · **BUILD** · Opus 5.6, high · switch · (AFTER M1-D23; filed by M1-TV1)
- Status: DONE (2026-12-25 09:10, started 09:00)
- Carried flags: [M1-TV1, 2026-12-25] «Surface: no light» reads on a shining neutron star and later reads 24,000 K (images/tv1/late1-world.png, late2-world.png, ns5-world.png); the stand-in reviewer suspects the same light sharing, not measured
- Blocks: nothing
- Caused by: unknown
- Files: unverified — the executing task confirms where `credit_light` shares the light outside every object (crates/sr-physics/src/observe/, crates/sr-engine/src/)
- Read: this file (rules + this task) + tasks/M1-T2.md + m1_contrat.md §1.3 + milestones/m0/m0_contrat.md §0.5 [M0-D53] + tasks/M1-TV1.md
- Symptom: a Sun-like star at about step 5,000, 300 steps on, reads «Surface: 4,760 K» alone and «3,970 K» with a second Sun-like dropped 230 cells to its left (4,200 K after 30 steps); core, mass and stage unchanged. Repro: `bash milestones/m1/tasks/M1-TV1_probe/cap.sh one` and `… two`, about 1 min each, linux-pc, RTX 5090 · Suspected cause: M0 §0.5 [M0-D53] gives the light outside every object whole to the nearest one, so the new cloud takes part of the first star's halo (M1-T2 § cause 2)
- Deliver: measure each object's L with and without the second star → none — evidence, in the handoff · then, as §1.3 allows («shares still add up to all the light in the box, and an object's own light stays its own»), the smallest change that leaves the first star's reading where it was, with its line in m1_contrat.md §0.3, a case and a plant → Verify 1, 2; if L then moves for a star alone, ask the lead (§1.3)
- Verify: 1. `python3 tools/pb/verify.py ui_star --task M1-D24` and the scope holding the light shares, each then `--redarm` · Pass: GO, the new plant RED · Fail: NO-GO, or GREEN. 2. the two captures above · Pass: the first star's «Surface» within 100 K of each other at 300 steps · Fail: further apart.
- Done when: Verify 2 passes, on linux-pc, or the lead keeps the rule
- Handoff: Not fixed here: the cause is measured, the lead ruled, and M1-D25, filed right after, builds it. Cause: by step 5,000 the star's thin halo fills the world, so all its light leaves at the world's border, and the nearest-object rule gives 46 % of it to the second cloud, which in fact takes light in. No share can meet Verify 2: all the light in the box still reads 4,588 K against 4,708 K alone. The star itself does not change: its light through a circle of 30 cells stays within 3 % (1.1 % at 300 steps). The lead (Q12): «Measure at the star». Contract: §0.2, §0.3, new §1.8, G-OUTFLOW. Deviations: Verify 1 and 2 NOT RUN, moved to M1-D25; no code, case or plant. Told to the lead with 250 K for two settled stars, the log's largest gap is 320 K. Not measured: the neutron star's «no light» (flag moved to M1-D25), flashes. Flags: M1-D21 can wake after M1-D25; M1-V1, the whole-life passes are on older engine code. Claim: strings, the one scope that reads the contract. Model claude-opus-5-6, level high. Detail: tasks/M1-D24.md. Next: M1-D25 (Opus 5.6, high)

## M1-D25 · «Surface» is measured at the star, so a neighbour no longer changes it · **BUILD** · Opus 5.6, high · switch · (AFTER M1-D24; filed by M1-D24)
- Status: DONE (2026-12-25 10:25)
- Carried flags: · [M1-TV1, by M1-D24] «Surface: no light» reads on a shining neutron star, later 24,000 K (images/tv1/late1-world.png, late2-world.png): §1.8 gives it its own outflow; look at it once in the app · [M1-D24] a cold cloud that takes in more light than it gives will read «Surface: no light» (§1.8), where it reads about 3,200 K today: say so to the lead in the handoff
- Ask (verbatim): the lead, 2026-12-25, «(a) Measure at the star (Recommended)» (m1_contrat.md §0.2, Q12)
- Blocks: nothing
- Caused by: M0-D53
- Files: crates/sr-engine/shaders/summary.wgsl (`summary_book`, 5 of 8 storage buffers bound) · crates/sr-engine/src/summary.rs (`Block`, 46 of 48 words used) · crates/sr-engine/src/watch.rs (`report`) · crates/sr-physics/src/observe/mod.rs (`BlockData`) · crates/sr-physics/src/observe/tracker.rs (`Object`, `measure`, `keep_powers`, `snapshot`, `restore`) · crates/sr-app/src/ui/right.rs:453 (`surface_kelvin`) · a `Block { … }` written out in full, one line each: right.rs and banner.rs (tests), crates/sr-engine/tests/gpu/observe.rs and ledger.rs
- Read: this file (rules + this task) + m1_contrat.md §1.3 and §1.8 + tasks/M1-D24.md + the files above by the names given
- Symptom: a Sun-like star's «Surface» falls from 4,760 K to 3,970 K when a second one is dropped 230 cells away, and read 10,015 K while that one ignited · Cause, measured by M1-D24: the light leaves at the world's border, where the nearest-object rule splits it by place, not by whose it is; the star's own outflow stays within 3 %
- Deliver: each block of the summary reports its net heat outflow from `side.flux`, in a spare word, 0 where the run has no heat → Verify 1 · the object's outflow, its member blocks' sum, kept over a frame where no step ended, and a snapshot without it still restores, `OBSERVERS_VERSION` unchanged → Verify 1 · the panel's «Surface» reads it, while the object's L and everything else that reads L stay as they are → Verify 1, 2, 3 · a GPU case (a star's outflow equals the flux through its outer sides, summed from the dump's flux plane) and a panel case (a second object and light at the border move L but not «Surface»), a plant each → Verify 1 · if an after-explosion case of `ui_star` asserts the old words, re-cut it to §1.8 → Verify 1
- Verify: 1. `python3 tools/pb/verify.py observe_run objects ui_star --task M1-D25`, then `--redarm` of the scopes the plants sit in · Pass: GO, the two new plants RED · Fail: NO-GO, or GREEN.
  2. the captures `one` and `two` of tasks/M1-TV1_probe/ (about 1 min each, linux-pc, RTX 5090), by a copy of cap.sh that writes to build/m1-d25/ · Pass: the first star's «Surface» within 100 K of each other at 300 steps · Fail: further apart.
  3. the same capture `one` · Pass: the lone star within 100 K of 4,760 K at 300 steps, as the lead was told · Fail: further, then ask before going on.
- Done when: Verify 1, 2 and 3 pass on linux-pc
- Adversarial: `side.flux` is the last step's, not the frame's sum, and a step held across two frames has not written it yet: show what a held step reads. A plant's patch goes in the scope's `paths` too (Hazards).
- Sizing: about 150 new lines; six files carry the change, the rest take one line each because `Block` has no default.
- Handoff: «Surface» now reads the heat flowing out of the star itself. Beside a second star it reads 4,760 K against 4,750 K alone at 300 steps, and within 10 K at all ten points (Verify 2 and 3 pass). The neutron star that read «no light» reads 21,300 K (M1-TV1's flag, closed). L, stages, ages and summary.json keep today's light. For the lead: a collapsing cloud takes in more light than it gives, so it reads «Surface: no light» even while it is drawn white, up to its ignition (images/d25/two-other.png); that is §1.8 as ruled. Deviation: while a step is held, side.flux holds P4's push, not the last F, even in a frame that ended other steps, so the summary now says «held» and the object keeps its last outflow (one more field, a third plant). Two old plants re-cut: star-dark-as-ten-kelvin, ledger-w-start-phi. Verify 1: the scopes GO (17, 35, 29), the three new plants RED, and every other plant of the three scopes but one. The claim is NO-GO on that one: until-never-met, an M0 plant, timed out at 900 s three times; this block does not slow it (5.0 s for 3,000 steps with and without), filed as M1-D26. Not measured: how often play holds a step, flashes, the web. Model claude-opus-5-6, level high. Detail: tasks/M1-D25.md. Next: M1-D26 (Sonnet 5.6, high), then M1-D21 (Sonnet 5.6, high), its wake condition now met, before M1-V1

## M1-D26 · The plant until-never-met runs a scene to 200,000 steps and times out on a loaded box · **BUILD** · Sonnet 5.6, high · switch · (AFTER M1-D25; filed by M1-D25)
- Status: DONE (2026-12-25 10:29, started 10:28)
- Carried flags: none
- Ask (verbatim): none — a defect measured by M1-D25
- Blocks: nothing; M1-V1's sweep ends on it if it is still there
- Caused by: M0-T60
- Files: tools/pb/verify.json (the scope `observe_run`, its plant `until-never-met`) · docs/agent/testing.md (the row `observe_run`) · tests/plants/until-never-met.patch, read · crates/sr-engine/tests/gpu/observe.rs (`until_a_stage_stops_at_the_frame_that_shows_it`, `until_sim_time_stops_at_the_first_step_past_it`), read
- Read: this file (rules + this task) + the files above by the names given + tasks/M1-D25.md § Runs
- Symptom: `python3 tools/pb/verify.py --redarm observe_run` ends NO-GO, « until-never-met: timed out after 900 s … an error, not a red », three times for M1-D25 on 2026-12-25 (linux-pc, RTX 5090, load 50 to 200 from other projects), the last with that arm alone; it took 599 s for M1-D8 and read ERROR four times in October · Cause: the plant makes no condition ever met, so the case `until_sim_time…` runs its scene to its cap of 200,000 steps, over 5 min at the 5 s per 3,000 steps measured, after the scope's 16 other cases; each arm that stopped was in that case. Not M1-D25's change: 3,000 steps take 5.0 s with its sum and 5.1 s without
- Deliver: the plant's entry gets its own `cmd` and `expected`, as `squeeze`'s and `age`'s have, on one case that goes red in seconds (`until_a_stage…` caps at 2,000 steps); the time limit, the patch and the cases stay as they are → Verify 1 · the testing.md row says which case it runs → none, read
- Verify: 1. `python3 tools/pb/verify.py --redarm observe_run --task M1-D26` · Pass: until-never-met RED on that case, under 2 min · Fail: GREEN, ERROR, or longer.
- Done when: Verify 1 passes on linux-pc
- Sizing: about 5 lines in two files.
- Handoff: `until-never-met` has its own `cmd` (`bash tests/gpu.sh observe physics until_a_stage`) and `expected` 1; docs/agent/testing.md's `observe_run` row names the case. Time limit, patch and cases unchanged.
  Verify 1 PASS on linux-pc (RTX 5090): `--redarm observe_run` GO in 52 s; this plant RED (1 failed: exit 2, the stage unmet at the 2,000-step cap), the other 8 vouched from M1-D25, not re-run. Log: logs/M1-D26.log.
  Deviations: none. Model: claude-sonnet-5-6, high.
  Next: M1-D21 (Sonnet 5.6, high), which still reads DEFERRED and sits below M1-V1 in the file; then M1-V1 (Opus 5.6, xhigh).

## M1-D21 · The ledger reads 77 MB back after every frame and uses a third of it · **BUILD** · Sonnet 5.6, high · switch · (with the first block that changes crates/sr-engine; filed by M1-D18)
- Status: DONE (2026-12-25 10:44, started 10:33)
- Carried flags: [M1-D24, 2026-12-25] wake: M1-D25 changes crates/sr-engine/src (summary.rs, watch.rs) before M1-V1's sweep, so this block can run right after it (tasks/M1-D18.md, Limits) · [M1-D25, 2026-12-25] wake condition met: M1-D25 changed crates/sr-engine/src (summary.rs, step/latch.rs, step/mod.rs, watch.rs); ledger-w-start-phi was re-cut there
- Ask (verbatim): the lead, 2026-12-24, «I want all the optimizations we can before we run the whole thing again»
- Blocks: nothing
- Caused by: unknown
- Files: crates/sr-engine/src/ledger.rs (`take_booked`) · crates/sr-engine/src/headless.rs (its one caller in the engine) · crates/sr-engine/src/state.rs (`BOOK_GROUPS`, `book_totals`), read · crates/sr-engine/tests/gpu/edit.rs:698, the other caller, seen by grep
- Read: this file (rules + this task) + the files above + tasks/M1-D18.md + tasks/M1-D18_probe/probe.patch (`take_needed`, the change as tried)
- Symptom: after every frame `take_booked` copies all 30 whole-world planes and adds them up on the processor: 93 to 220 ms a frame, 6 to 14 ms a step, and 96 ms a step while an edit waits for its trigger (linux-pc, RTX 5090) · Cause, measured by M1-D18: the 10 accumulator planes are read and dropped, and the 11 tool planes (`booking.tools_mass`, `booking.tools_energy`, `booking.edit_potential`) are zero in a run with no edits file
- Deliver: `take_booked` reads only the groups that hold no accumulator, the tool groups only when the run has P0's edits, into one staging buffer kept between calls, summed from the mapped bytes in `book_totals`' order → Verify 1, 3, 4 · a case in the `ledger` scope: `take_booked` equals `book_totals` of the whole readback, bit for bit, with every booked group non-zero, and one plant that skips a group in use → Verify 1, 2
- Verify: 1. `python3 tools/pb/verify.py ledger edits edits_file --task M1-D21` · Pass: GO, `ledger` one case more than before (8 today) · Fail: NO-GO, or fewer.
  2. `python3 tools/pb/verify.py --redarm ledger --task M1-D21` · Pass: the new plant RED on the new case · Fail: GREEN.
  3. three windows on the binary built before the edit and on the new one, by the arguments in tasks/M1-D18_probe/win.sh: the Giant from build/m1-d7/run/dumps/s_9200.bin (first step 500, 260 steps), the Massive from build/d285/massive/dumps/s_20000.bin (700 steps), the Massive from build/m1-t6/massive_mid/dumps/s_13700.bin with `--edits scenes/touch_erase.json` (200 steps) · Pass: `ledger` and `objects` of summary.json equal and the final dumps the same bytes · Fail: any difference.
  4. `headless --scene preset:massive --edits scenes/touch_erase.json --until sim_time:1000000 --max-steps 300 --adapter "RTX 5090"`, timed · Pass: under 12 s (34 s before, 7 s as tried, load 25) · Fail: more; read the load before calling it.
- Adversarial: a group left out that a pass does write reads as mass or energy lost, and the ledger blames the physics. Name each group's writer pass, never a list of what was zero in one run.
- Handoff: `take_booked` takes a `BookedReader` (group list + one kept staging buffer) and reads only what a pass of the run writes; tool groups and edit_potential only with P0's edits (writers: tasks/M1-D21.md). `ledger` 8 → 9, plant `ledger-booked-held-unread` RED.
  linux-pc, RTX 5090: ledger 9/0/0, edits 28/0/0, edits_file 6/0/0; three windows old vs new binary: `ledger`, `objects` equal, final dumps same bytes.
  Verify 4: 11.4 s under the 12 s bar, a small margin (binary before the edit 54.3 s, both at load 160).
  Also: docs/agent/{readouts,testing}.md follow. The new case writes the booking by hand (NOT PROVEN synthetic for the passes; the windows cover them).
  Seen, not filed: `cargo clippy --all-targets` fails on lints in test code not changed here; no scope runs it.
  Model claude-sonnet-5-6, level high. Next: M1-V1 (Opus 5.6, xhigh).

## M1-D28 · `watch_only` refuses `m_ch_sb`, which the contract lets the step compute · **BUILD** · Sonnet 5.6, medium · switch · (AFTER M1-TV1; filed by M1-V1)
- Status: DONE (2026-12-25 16:21)
- Sizing: E
- Blocks: M1-V1
- Caused by: M0-D273
- Files: tests/watch/check.py (`EXEMPT`, :31) · tools/pb/verify.json (`watch_only`) · crates/sr-engine/src/step/mod.rs:58, :926, :951 · crates/sr-engine/shaders/floors.wgsl:25, :76, :102 · crates/sr-physics/src/reference/floors.rs:51-66 · milestones/m0/m0_contrat.md:560 ([M0-D90]), :1872 ([M0-D273]), :3609 (G-WATCH) — all opened
- Read: this file (rules + this task) + tests/watch/check.py + m0_contrat.md:560-563 and :1872-1876 + docs/agent/testing.md:70
- Symptom: `python3 tests/watch/check.py` names 6 mentions of `m_ch_sb` in the step code and ends NO-GO · Repro: that command, 0.1 s, on any box, no GPU · Cause, measured: M0-D273 (ab35a065, 2026-12-16) gave the iron hold its gate, `floors::m_ch_sb`, computed from the run's own physics as [M0-D273] rules; G-WATCH's exemption list still holds `m_tov_sb` alone. The scope last ran on 2026-12-10 (M0-V17, GO); since then every claim listed it as `left to the V` · Not at fault: the step's code; it reads nothing of assets/calibration.json
- Deliver: `EXEMPT` gains `m_ch_sb`, citing [M0-D273], on the ground the lead gave for `m_tov_sb` on 2026-10-23 (computed by the step, never read) → Verify 1 · one override line in m1_contrat.md § 0, tagged [M1-D28], for G-WATCH, as [M0-D90] wrote its own → Verify 3 · a third plant, `calibration-key-in-step`: a key with no exemption (`m_up_sb`) named in step/sinks.rs, since neither plant today shows that a key is still refused → Verify 2 · docs/agent/testing.md:70 names the second exemption and the plant → Verify 3
- Verify: 1. `python3 tools/pb/verify.py watch_only --task M1-D28` · Pass: GO, 1 passed · Fail: any name listed.
  2. `python3 tools/pb/verify.py --redarm watch_only --task M1-D28` · Pass: GO, 3 plants, 3 red · Fail: a GREEN plant.
  3. `grep -c "M1-D28" milestones/m1/m1_contrat.md; grep -c "calibration-key-in-step" docs/agent/testing.md` · Pass: 1 or more for each · Fail: a 0.
- Adversarial: an exemption that opens the measured file. The step must still not name `calibration`: `calibration-in-step` has to stay red.
- Handoff: `watch_only` GO (1 passed): `m_ch_sb` exempt by [M0-D273]; third plant `calibration-key-in-step` (`m_up_sb`), redarm 3 plants 3 red; on linux-pc.
  Override row [M1-D28] in m1_contrat.md § 0.3, mirrored in Superseded; testing.md row and check.py docstring name both. Deviations: none. Findings not acted on: none. Detail: tasks/M1-D28.md.
  model=claude-sonnet-5-6 level=medium. Next: M1-D29 (Sonnet 5.6, high), then M1-V1.

## M1-D30 · `sun_burn` does not see hydrogen burning twice as fast: the `burn-runaway` plant is GREEN · **BUILD** · Opus 5.6, high · switch · (AFTER M1-D28; filed by M1-D29)
- Status: DONE (2026-12-25 20:03, started 19:39)
- Sizing: E
- Blocks: M1-D29
- Caused by: unknown (M0-D50 measured 1e-3 as a runaway; which change since ended that is not measured)
- Files: tests/plants/burn-runaway.patch · tests/plants/stall-constants.patch · crates/sr-engine/tests/gpu/sunburn.rs · tools/pb/verify.json (`sun_burn`, its `desc` names the plant's value) · docs/agent/testing.md (the scope's row) — all but the last opened
- Read: this file (rules + this task) + sunburn.rs + the two plants + tasks/M1-D29.md
- Symptom: with a_h_burn 1e-3 (twice the shipped 5e-4) and a matching hash the star burns steadily and all 4 tests pass · Repro: `python3 tools/pb/verify.py --redarm sun_burn --with-clean --task M1-D30`, 3 min on linux-pc (RTX 5090) · Cause, measured: every reading stays inside its bound — X_H,c falls 0.01109 (clean 0.00666; least 0.002, no most), L_nuc/L 0.93 (clean 0.76; band 0.5 to 2), bound 99.3 % (least 95 %), T_max 35.6 (under 50)
- Deliver: `burn-runaway` gets an a_h_burn that fails one of the three star tests on its own assertion, measured, with that asset's `physics_hash`, no bound in sunburn.rs moves, and the scope's `desc` and testing.md name the value, and say that twice the rate passes → Verify 1, 2
- Verify: 1. `python3 tools/pb/verify.py --redarm sun_burn --with-clean --task M1-D30` · Pass: GO, 2 plants, 2 red (`stall-constants` has not been graded on a run that burns) · Fail: a GREEN plant.
  2. `grep -c "calibration out of date" milestones/m1/logs/M1-D30.sun_burn.redarm.log` · Pass: 0 · Fail: 1 or more.
- Refusal: BLOCKED is legitimate if no a_h_burn up to 100 times the shipped one fails a test, or if `stall-constants` is GREEN. The other route, a most on X_H,c's fall, is a new bound: the lead's word first.
- Adversarial: a red from a run that never burns, or from a crash. Quote the assertion each plant fails on.
- Handoff: `burn-runaway` is now a_h_burn 5e-3 (ten times the shipped rate) with its physics_hash ab6ae793…; the scope's desc, testing.md's row and sunburn.rs's header name it and say twice the rate passes; no bound moved. Verify 1 GO: 2 plants, 2 red, each on the three star tests' own assertions (burn-runaway: «the bound gas holds 0.8247 of the preset's mass at step 3000 (< 0.95)»; stall-constants: «X_H,c fell 0.00000 from step 3000 to 4000, under 0.001: no steady burn»); Verify 2: 0. It burns: the flash releases 5.3 times the clean run's nuclear energy by step 3,000, then the star is too cool to burn. 2e-3 (4 times) is red too, by thin margins, so not taken. Not acted on: sun_burn cannot see a rate up to twice the shipped one (a most on X_H,c's fall is a new bound, the lead's word); which change since M0-D50 calmed 1e-3 is not measured. Next teammate, M1-D29: its Verify 1 needs --with-clean. Ran on claude-opus-5-6, high. Detail: tasks/M1-D30.md. Next: M1-D29 (Opus 5.6, high)

## M1-D29 · `sun_burn`'s two plants are stopped by the calibration guard before anything burns · **BUILD** · Opus 5.6, high · switch · (AFTER M1-D28; filed by M1-V1)
- Status: DONE (2026-12-25 20:37, started 20:33)
- Carried flags: [M1-D29, 2026-12-25] try on Sonnet 5.6, high ended: the claim read NO-GO (burn-runaway GREEN), so rated (usual). Done: both plants carry physics_hash and apply; Verify 2 reads 0. Left: Verify 1 with --with-clean, after M1-D30 (tasks/M1-D29.md) · [M1-D30, 2026-12-25] M1-D30 is done: burn-runaway is a_h_burn 5e-3, hash ab6ae793340f5883d5cd85d0c1dbd465f608a73c09a3f0d14fb1a50b1f4dafe5 (not the b5fcd3b9… of your Deliver), and both plants are RED on a run that burns or stalls, 0 «calibration out of date» (logs/M1-D30.sun_burn.redarm.log). Left: your Verify 1 with --with-clean, 4 min, and the two assertions, quoted in tasks/M1-D30.md
- Sizing: E
- Blocks: M1-V1
- Caused by: unknown (the plants date from M0-D50, the guard came later)
- Files: tests/plants/stall-constants.patch · tests/plants/burn-runaway.patch · tests/plants/q-h-tiny.patch (the model) · crates/sr-engine/tests/gpu/sunburn.rs · crates/sr-physics/src/calibration.rs:169-215 · tools/pb/verify.json (`sun_burn`) — opened, sunburn.rs through its log only
- Read: this file (rules + this task) + the three plants + sunburn.rs + reports/v1.md § The sweep
- Symptom: both plants read RED, but 3 of the 4 tests stop within 0.06 s on «SR-ERROR calibration out of date», and no gas burns: nothing shows that `sun_burn` catches a wrong burn rate · Repro: `python3 tools/pb/verify.py --redarm sun_burn --task M1-D29`, then logs/M1-D29.sun_burn.redarm.log · Cause, measured: each plant edits assets/physics.json alone, so its hash no longer matches `physics_hash` in assets/calibration.json. `q-h-tiny` edits both files, and its run does burn. The scope passes on the real assets (4 of 4, 2026-12-25)
- Deliver: each plant also sets `physics_hash` in assets/calibration.json to its own assets' hash, as `q-h-tiny` does (stall-constants 8f869ec6b783846ba25cdb82452a4dcf8f190075762f7d3a8c25279c5979e3f9, burn-runaway b5fcd3b9370b8cc94cfe3e2c5c4a648b66c27b7fc55768509d2f382d7744bb72) → Verify 1, 2
- Verify: 1. `python3 tools/pb/verify.py --redarm sun_burn --task M1-D29` · Pass: GO, 2 plants, 2 red · Fail: a GREEN plant: the test does not see that burn rate. Stop, report it, and do not move a bound.
  2. `grep -c "calibration out of date" milestones/m1/logs/M1-D29.sun_burn.redarm.log` · Pass: 0 · Fail: 1 or more.
- Refusal: BLOCKED is legitimate if a plant goes GREEN once it burns: the test's window or the plant's size is then a second thread.
- Adversarial: a red for a third reason. Read the assertion each plant fails on, and quote it in the handoff.
- Handoff: `sun_burn` now catches a wrong burn rate for the right reason: both plants carry their assets' physics_hash, run their 5,000 steps, and fail the three star tests. No bound moved, no file edited in this try but the plan and tasks/M1-D29.md.
  Verify 1 GO on linux-pc, RTX 5090, 4 min: 2 plants, 2 red, clean 4 of 4. Verify 2: 0.
  `stall-constants` fails on «X_H,c fell 0.00000 from step 3000 to 4000, under 0.001: no steady burn», «L_nuc/L = 0.0000 over the window (L 68.9, L_nuc 0.0), outside (0.5, 2.0)» and «the bound gas holds 0.9488 of the preset's mass at step 3000 (< 0.95)», this last one by 0.0012 only.
  `burn-runaway` fails on «X_H,c fell -0.00019 from step 3000 to 4000, under 0.001: no steady burn», «L_nuc/L = 0.0000 over the window (L 1481.2, L_nuc 0.0), outside (0.5, 2.0)» and «the bound gas holds 0.8247 of the preset's mass at step 3000 (< 0.95)».
  Deviations: Verify 1 ran with --with-clean; burn-runaway's hash is M1-D30's ab6ae793…, not the Deliver's b5fcd3b9…, its rate being 5e-3 now.
  Not acted on: a rate up to twice the shipped one still passes; a most on X_H,c's fall is a new bound, the lead's (tasks/M1-D30.md).
  model=claude-opus-5-6 level=high. Next: M1-V1 (Opus 5.6, xhigh): D28 and D29 are both done.

## M1-D31 · The Massive's silicon burning outlasts its oxygen burning: `squeeze` is red · **BUILD** · Opus 5.6, high · switch · (AFTER M1-D29; filed by M1-V1)
- Status: DONE (2026-12-26 08:02, started 07:40)
- Blocks: M1-V1
- Caused by: M0-D285, by the records (its face flux; not isolated on today's tree); M1-D19 took the last 0.5 % of margin (measured)
- Files: crates/sr-engine/tests/gpu/squeeze.rs:177 (`chain_holds`), :425-440 · milestones/m0/m0_contrat.md:3539-3543 (G-SQUEEZE) · milestones/m0/reports/contact_flux.md § 4 · milestones/m0/tasks/M0-D285.md · milestones/m1/reports/v1.md § The forced loop — all opened. The physics to change, if any: unverified, the executing task confirms first
- Read: this file (rules + this task) + the files above, each by the lines named
- Symptom: the Massive shows o_burn for 12.750 t.u. and si_burn for 12.836, where G-SQUEEZE asks H > He > C > {Ne, O} > Si · Repro: `bash tests/gpu.sh squeeze physics the_massive_stage_durations`, about 19,825 steps, ~5 min — basis: M0-D285's Massive life to its collapse, 20,640 steps in 4 min 30 s on linux-pc (RTX 5090), alone on the card · It repeats: five Massive lives since M1-D19 (`endings` and `squeeze`), alone or side by side, read the same two numbers, so neither R22 nor M1-D17 explains it
- Suspected cause: HLLC (M0-D285) keeps composition steps sharp, and silicon then lasts longer. o_burn / si_burn: 12.27 / 10.27 on 2026-12-08 · 12.23 / 10.10 in the runs continued from M0-D237's life · 12.85 / 15.87 in M0-D284's and M0-D285's own lives from scratch (another cadence and edge than the test's) · 12.750 / 12.690 on 2026-12-24 before M1-D19, a pass by 0.5 % · 12.750 / 12.836 since. `squeeze` did not run between M0-D285 and 2026-12-24. Also: the star just over M_up (7,815 sb), which no check grades, already read 10.34 / 11.16 on 2026-12-08, 10.94 / 13.64 today. `python3 -I milestones/m1/tasks/M1-V1_probe/stage_durations.py` prints every saved life
- Deliver: first the measurement: si_burn's 12.836 t.u. split by what the centre really burns (the clock's own stage, `banked`, beside the shown one), so a display that says silicon while hydrogen burns is told from silicon that burns longer, the table in tasks/M1-D31.md → Verify 1 · then, a wrong display: the smallest fix → Verify 2 · silicon that truly burns longer: no fix before the lead's word, asked once with the table, then the pick built: either the burn rates tuned, which changes assets/physics.json and makes the lead run the calibration again, for hours, or G-SQUEEZE's order for O and Si changed by the lead in m1_contrat.md § 0.3 → Verify 2
- Verify: 1. the split's parts add up to the shown si_burn · Pass: within 0.01 t.u. · Fail: any gap, unexplained.
  2. `bash tests/gpu.sh squeeze physics the_massive_stage_durations` · Pass: 1 passed · Fail: any other result. A margin under 5 % is written in the handoff: a pass by 0.5 % is how this red came to be.
- Refusal: IN PROGRESS (awaiting) on the lead's pick is legitimate. Relaxing `chain_holds` without it is not.
- Adversarial: a fix that moves the Massive and turns another life. Name in the handoff which of R26's twelve scopes it could have moved: M1-V1's forced loop runs again whole if the engine or the physics changed.
- Handoff: The silicon burning is fine; the test timed the wrong thing. Of the 12.836 t.u. shown as silicon, the centre burns silicon for 3.877 and leaked hydrogen for 8.959, in a nearly all-iron core; the parts add up exactly. The label cannot step back (M0-D227), so it stays on silicon.
  Ruling (the lead, 2026-12-26): «(a) Test reads the burn (Recommended)», m1_contrat.md § 0.2 Q13 and § 0.3. `squeeze` now times the stage the age clock banks; `chain_holds` is untouched. No engine, physics, assets or screen text changed.
  Verify 1 PASS, gap 0. Verify 2 PASS, 1 passed, linux-pc, RTX 5090: H 108.94 > He 36.89 > O 12.75 > Si 3.88; the closest margin is 189 %.
  Plants `squeeze-label-sum` and `squeeze-label-tick`, both RED by hand in scratch copies. No claim run: on `squeeze` it takes ~3 h, so the harness's arms and the whole scope are M1-V1's.
  Not proven: the main-sequence order for the Sun-like under the new reading (Massive 108.9 > Giant 38.1 measured). Of R26's twelve scopes only `squeeze` could have moved.
  Not acted on: the cause is M0-D227's ladder (3.6 → 10.5 t.u. in its own record), not M0-D285 as filed; the panel still says «burning silicon» for those 9 t.u., option (b), not picked.
  Model: claude-opus-5-6, high. Detail: tasks/M1-D31.md. Next: M1-D32, Opus 5.6, high.

## M1-D32 · The touched Massive's age reads one step at 10.05 × its visit's median, over the 10 ×: `age` is red · **BUILD** · Opus 5.6, high · switch · (AFTER M1-D31; filed by M1-V1)
- Status: DONE (2026-12-26 12:44, started 12:00)
- Carried flags: [M1-D31, 2026-12-26] the gas and the burn rates are unchanged, so your life is the one M1-V1 read. The same leak of hydrogen into an iron centre under the held si_burn label is measured on the untouched Massive, tick by tick: tasks/M1-D31.md and tasks/M1-D31_probe/massive.csv
- Blocks: M1-V1
- Caused by: M1-D19, by elimination (the one gas change between the pass of 2026-12-23 and this red; not isolated)
- Files: crates/sr-engine/tests/gpu/age.rs:59 (`JUMP`), :183 (`SR_AGE_DUMP`), :270 (`tally`), :330 (`grade_series`), :800-815 · milestones/m1/m1_contrat.md § 0.2 Q7 and § 5 G-AGE · milestones/m1/tasks/M1-D11.md, M1-D12.md · milestones/m1/logs/M1-V1.age.log, M1-V1.age_touch_alone.log — all opened. crates/sr-physics/src/observe/age.rs (the clock): unverified, the executing task confirms first
- Read: this file (rules + this task) + the files above, each by the lines named
- Symptom: «the age jumped in main_sequence (shown si_burn) at step 22210: 8.9505e4 years per t.u., 10.0 × the median 8.9070e3 of this visit of the stage (bound 10 ×)», 10.05 × in full; 3 of 4 cases pass. On 2026-12-23 the worst reading of the same life was 5.4 × (M1-D12) · Repro: the command below, ~12 min — basis: 25,587 of its 30,163 steps in 600 s on linux-pc (RTX 5090), alone on the card; over 10 min, so the lead's run · It repeats: a second play, alone, printed the loop's 8 readings digit for digit up to step 25,587; it was cut before the verdict, so the red itself has been read once
- Suspected cause (not measured): M1-D11's family. Silicon burns, hydrogen falls back to the centre (X_H,c 0.001 to 0.002), the clock banks main_sequence while the panel shows si_burn, and the visit's median is low because most of it is a burn that fades. The reading is not large in itself: the same life ran at 2.4 to 3.8 × 10⁵ years per t.u. near step 7,400 (M1-D11), and one 16-step reading at 8.95 × 10⁴ adds about 0.06 % to the age. The check stops at the first jump, so a later one is not known
- Deliver: the life's ticks read around step 22,210 with the probe tasks/M1-V1_probe/age_visits.py (tested on a made-up series only), the table in tasks/M1-D32.md: is it a leap of the clock, or the ordinary start of a fading burn? → Verify 1 · a leap: the smallest fix in the clock → Verify 2 · a fading burn: the lead's pick first, asked once with the table, then built → Verify 2. Already ruled, so not to be proposed as new: the 10 × stays, and skipping a slowdown was not taken (Q7, M1-D11)
- Verify: 1. [NOT RUN — for you] ~12 min, one visible terminal: `SR_AGE_DUMP=$PWD/build/m1-d32 bash tests/gpu.sh age physics the_age_of_the_massive`, then `python3 -I milestones/m1/tasks/M1-V1_probe/age_visits.py build/m1-d32/touch.csv 22050 22480` · Pass: the probe names step 22210 at 10.05 × and every other reading over 10 × · Fail: another step or ratio, so the probe does not cut visits as `tally` does.
  2. the first command again · Pass: 1 passed · Fail: any other result. The worst ratio goes in the handoff.
- Refusal: IN PROGRESS (awaiting) on the lead's pick is legitimate. Moving `JUMP` is not.
- Adversarial: M1-D31 may change the gas or the burn rates, and then this life is another one: run Verify 1 on the tree M1-D31 leaves, and if nothing is over 10 × there, say by how much it passes.
- Handoff: Not a leap: the clock is right. Step 22,210 (10.05 ×, reproduced, the life's only reading over 10 ×) is leaked hydrogen burning out; its long trickle pulls the visit's median down. It adds 9,904 years, 0.063 % of the age.
  The lead's pick, 2026-12-26: «(a) A jump must be visible (Recommended)». Over 10 × is a jump only if it also adds more than 0.1 % of the age; one under it is printed. age.rs alone, with verify.json, testing.md and the contract (Q14, § 0.3, § 5). No engine, physics or screen change.
  Verify 2 [ALREADY RUN — PASS on linux-pc], 14 min 49 s, on the lead's word: 1 passed; worst graded ratio 10.05 ×, let through at 0.063 %. Plants by hand in scratch copies: age-jump-never-visible (new), burn-clock-skips-all (re-cut), age-pause-cuts-visit, all RED.
  Claim not finished: its clean run of `age` whole was estimated at 3 h 23 min, so I stopped it (NO-GO, stopped by SIGINT); `strings` 3/0 and `plan_lint` had passed. Not run: the rest of `age` and the harness's arms, M1-V1's; age-burn-unbounded is not armed under the new rule. The rule lets a leap under 0.1 % print without failing.
  Seen, not filed: M1-V1_probe/age_visits.py takes another median (7.32 × here), use M1-D32_probe/visits.py · the erase takes 22.0 % against its 20 % floor, thin, as M1-D12 found.
  Filed on the lead's ask: M1-T9, the web game's button back to the main Tykun Games page, its two choices ruled.
  Model: claude-opus-5-6, high. Detail: tasks/M1-D32.md. Next: M1-T9, Sonnet 5.6, high.

## M1-T9 · A button in the web game goes back to the main Tykun Games page · **BUILD** · Sonnet 5.6, high · switch · (AFTER M1-D32)
- Status: DONE (2026-12-26 13:18)
- Ask (verbatim): the lead, 2026-12-26, during M1-D32: «Add a task after yours so we can add a button to go back to the main tykungames page»
- Carried flags: none
- Files: crates/sr-app/src/ui/topbar.rs:138 (`TopBar`), :178 (`view`) · crates/sr-app/src/desktop.rs:741 (`draw_top_bar`, the bar of the window and of the web) · crates/sr-app/src/web.rs:225 (the web's `ui`) · crates/sr-app/src/strings.rs · web/index.html (`#sr-no-webgpu`) · milestones/m1/m1_contrat.md §0.2, §4.1, §4.2, §5
- Read: this file (rules + this task) + the files above, each by the lines named + m0_contrat.md §4.2, §4.9 + tests/web/check.sh and web/smoke.mjs by the case you extend
- Facts, read 2026-12-26: the site serves the game at https://tykungames.com/sandbox-reactions/ then /v<n>/, so the main page is `/` of the same address, never a path relative to the game's folder. `/` is the site's English page, and the game is English only. Circuits has had the same link since 2026-12-24, in its top bar, «All the games», to `/` (../tykun_games/milestones.md, `M4-T15`). The M0 bar is full left to right, 1760 px wide at the default window; its room in a narrow browser is not measured. Nothing is saved in M1: leaving the page loses the star
- Ruled by the lead, 2026-12-26, in the session of M1-D32, so not to be asked again: «1. As circuits does it and 2. Yes it asks first». Question 1 was the button's words, so it reads «All the games»; question 2 was a click while a star is in the world, so a dialog like Clear's opens first. Copy both into the contract's §0.2, and the strings into §4.1
- Readings of M1-D32's, not the lead's words, cheap to reverse: an empty world leaves at once · the dialog says «Leave the game? Everything in the world will be lost.», with «Leave» and Clear's own «Cancel» (`world.clear_no`)
- Deliver: the button at the bar's left end, on the web only, opening `/` in the same tab → Verify 1, 3 · the dialog before it leaves, whose Cancel keeps the star → Verify 1, 3 · the desktop window's bar unchanged → Verify 1 · the same way back, a plain link, on the page shown without WebGPU → Verify 3 · the strings in the contract, strings.rs and web/index.html together → Verify 2 · a row G-HOME in the contract's §5, two plants with their entries in tools/pb/verify.json: `topbar-home-on-desktop` (the button drawn in the window) and `web-home-relative` (`./` for `/`) → Verify 4 · docs/agent/running.md § The web build, one line → none — read by M1-V1
- Verify: 1. [NOT RUN — for you] `python3 tools/pb/verify.py ui_topbar --task M1-T9` · Pass: GO, three cases more than the 15 of today: the bar whole at 1024 px wide with the button in it, the button on the web alone, and the dialog (opens over a star, Cancel keeps it, an empty world opens none) · Fail: NO-GO.
  2. [NOT RUN — for you] `python3 tools/pb/verify.py strings --task M1-T9` · Pass: GO, 3 cases · Fail: NO-GO.
  3. [NOT RUN — for you] `python3 tools/pb/verify.py web --task M1-T9` · Pass: GO, a click on the button then on «Leave», and one on the no-WebGPU link, both land on `/` of the server's address from a page served under /sandbox-reactions/v1/ · Fail: any other address, or NO-GO.
  4. [NOT RUN — for you] `python3 tools/pb/verify.py --redarm ui_topbar --task M1-T9` and the same with `web` · Pass: the two new plants RED · Fail: GREEN
- Adversarial: the local server has no site at `/`, so a check that only sees a page load proves nothing: read the address. A game embedded in another site's frame would open `/` inside the frame: say what happens, do not build for it.
- Not yours: ../tykun_games and every deploy (R20). The button reaches players with the next web build marked ready.
- Handoff: «All the games» opens the web bar and goes to `/`: over matter it asks (Cancel keeps the star), an empty world leaves at once; the no-WebGPU page has the link; contract Q15–Q17, §3.1, §4.3, G-HOME.
  Deviation: the bar was already 1373 px without the button (1487 with), so 1024 px could not hold; asked, the lead: «Wrap to two rows (Recommended)» — web only. New page attributes srHome, srLeave, srStay for the smoke.
  linux-pc claim GO: ui_topbar 18, ui_world 7, strings 3, web 7, ui_banner 24, ui_theme 8, ui_star 29; topbar-home-on-desktop and web-home-relative RED. Arm owed to M1-V1: smoke-no-sandbox, star-paused-edit-unread (re-cut).
  Not acted: at 1024 px the world and legend do not fit between the panels (older than T9; no contract promises a narrow window). In another site's frame `/` opens inside the frame. Players get the button with the next web build marked ready. Detail: tasks/M1-T9.md.
  model=claude-sonnet-5-6 level=high. Next: M1-V1 (Opus 5.6, xhigh).

## M1-V1 · Validation — Phase 1, and what M0 left owed · **CHECK** · Opus 5.6, xhigh · switch · (AFTER M1-TV1)
- Status: IN PROGRESS (awaiting: the Sun-like's life in the browser, the lead re-runs this block after a reboot)
- RE-RUN: do ONLY the three steps of tasks/M1-V1.md § RE-RUN (the Sun-like's life in the browser); that section is your whole Read. Everything below, flags, Deliver and Verify, is already done and GO: no loop, no sweep, no review again
- Carried flags: · [M0-TE-V13.1, M0-TW] owed from M0: 12 plant arms by the harness's count, plus `stage-hold-one` and `stage-hold-long`; M0's forced loop on its last tree (M0-V17-r2, never run) and `touch age` after M0-D270 — this block's sweep and forced loop discharge all four · [M0-TH-adopt-c] the v13.1 runner's 'after' durations, against M0-V16-r2's loop of 3 h 37 min and `endings`' red arm of 2 h 34 min · [M1-TB, 2026-12-22] the healthy runs of the seven whole-life scopes are made by the lead at M1-TR1a and M1-TR1b, touch and age after M0-D270 among them, so your sweep reads those passes and arms plants only. If one of those test files changed since, that scope runs its healthy arm again, up to 3 h 37 min for touch · [M1-D8, 2026-12-22] [M1-D8, 2026-12-22] observe_run's 8 plants have no proof on this tree: --redarm was stopped past 10 min on the first (until-never-met, load 46), age-not-carried alone shown RED by hand (tasks/M1-D8.md). Count the sweep's time for it: 885 s for the scope at M0-D103 (RTX 4090) · [M1-T8, 2026-12-22] [M1-T8] §1.5 is proven on synthetic summaries alone: watch a real painted stroke in the window — its name before «Failed star» and its age at the change (a protostar shown first could pass 2 million years; tasks/M1-T8.md) · [M1-D1, 2026-12-22] in the window, a Massive's «Mass» falls from about 8.1 to 2.8 Suns in the one read that names the supernova, by the lead's choice (m1_contrat.md §1.6); not seen in a window yet, only computed from snapshots · [M1-D3, 2026-12-22] M1-D3 left Phase 1 on the lead's word (2026-12-22): it is deferred to Phase 2 with no code built, so leave it out of this block's «M1-D1 to M1-D3» and do not stub it · [M1-T4, 2026-12-22] desktop.rs's two calls to left::engine_share are compile-checked only; no test or window run of a held Heat or Cool grades them (tasks/M1-T4.md) · [M1-T5a, 2026-12-22] [M1-T5a] not acted on, outside Deliver: docs/agent/testing.md's web row reads 6 cases, the scope has 7; no case asserts that ?slowdown=off takes effect (source only: the page's attributes do not say the checkbox's state) · [M1-T5b, 2026-12-22] web/life.mjs on linux-pc (Quadro, headless, giant, 3 min): step 2269, t=11.456, stage he_core, about 12.6 steps a second at 57 to 61 fps; no real ending has been read by it (GO arm synthetic only), and whether a life ends within --minutes 60 is not measured (tasks/M1-T5b.md) · [M1-T6, 2026-12-23] no life has been read to its ending in the browser: after M1-D10, the lead's run of tasks/M1-T6_probe/three_lives.sh 720 is owed, its endings into reports/web_life.md; its time is not known until D10 is fixed · [M1-D10, 2026-12-23] M1-T6's three lives to their endings are still owed: the lead's run of three_lives.sh 720, possible since the page holds its rate (2026-12-23); past 9 min that is not measured, read the memory's slope first · [M1-D19, 2026-12-24] M1-D19 changed the gas physics on 2026-12-24 (m1_contrat.md §0.2 Q8). The passes of touch, fit, squeeze, endings, stages, conservation and age are from before it, and the harness still reads them GO: only your Verify 2, with --force, runs the lives on this physics, by the lead's choice. Do not drop --force, and compare the endings with the passes before · [M1-D17, 2026-12-24] [M1-D17, 2026-12-24] touch, fit and squeeze now run their tests side by side (tests/gpu.sh, 4 at most): your forced loop is their first whole run that way, tried only on fit's massive and giant cut at 2,500 steps. A case red there that passes alone: set that module back to 1 and file a D (tasks/M1-D17.md) · [M1-D17, 2026-12-24] [M1-D17, 2026-12-24] after the lead's run: fit's massive and giant have now passed whole side by side (28 min); touch, squeeze and fit's Sun-like have not · [M1-TR1b, 2026-12-24] touch's plant edit-ignored now arms on its own cmd (touch_window), which no unplanted arm runs and which last ran unplanted before M1-D19's gas change. Your forced touch runs the same erase case unplanted: if its edit lands, the red of 2026-12-24 stands; if not, run bash tests/gpu.sh touch_window physics before trusting it · [M1-D24, 2026-12-25] M1-D25 changes crates/sr-engine after M1-TR1's whole-life runs, so those passes are on older code: read what the harness still vouches for before the sweep. M1-D21 may run between M1-D25 and you · [M1-D25, 2026-12-25] observe_run's plant until-never-met timed out at 900 s for M1-D25 (599 s for M1-D8 on 2026-12-22): the box was at load 100 to 200 from other projects; two more arms stopped with it, dt-empty-box-unbounded and wisp-cut-nominal. Sweep on a quiet box, or the time limit goes up · [M1-D25, 2026-12-25] that timeout is filed as M1-D26; the two arms stopped with it have since read RED · [M1-D21, 2026-12-25] the claim's 4 FLAG oracle lines are the Deliver's case (tests/gpu/ledger.rs), its plant and their registration (verify.json), plus tests/gpu/edit.rs, which only passes the new BookedReader to take_booked (no assert changed); 9 arms owed · [M1-D31, 2026-12-26] squeeze.rs changed: run squeeze whole (its Sun-like > Massive > Giant order is unproven under the new reading) and arm its two new plants, squeeze-label-sum and squeeze-label-tick, RED by hand only; the engine and assets did not change here · [M1-D32, 2026-12-26] [2026-12-26] M1-T9 (the web game's button back to the main Tykun Games page, the lead's ask of this day) now stands before you: contract against code covers it too, and the web build you offer should carry it · [M1-D32, 2026-12-26] [2026-12-26] G-AGE's jump changed (Q14): `age` whole and its five arms are yours, `age-burn-unbounded` first, not armed under the new rule. The touched case is green on this tree. Read visits with tasks/M1-D32_probe/visits.py, not your own age_visits.py, whose median is not the check's · [M1-T9, 2026-12-26] M1-T9 re-cut two plants whose code moved, same faults, arm owed: web smoke-no-sandbox and ui_star star-paused-edit-unread. The `web` scope's preset and no-webgpu pages are now served under /sandbox-reactions/v1/ (G-HOME).
- Read: m1_contrat.md + the handoffs of M1-TE1 to M1-TV1 + the delivered files, each by the section it covers + PLAYBOOK.md §14.3 (the V template)
- Deliver: reports/v1.md: contract against code for M1-T1 to M1-T6, M1-T8, M1-D1 to M1-D3 and M1-D6, each defect its own D → Verify 1 · the sweep, then the forced loop, both the lead's runs [NOT RUN — for you] → Verify 1, 2 · the phase's stubs, the header's budget, `rung_record.py report`'s table and `verify.py copies` → none — in the report and the lint
- Verify: 1. `python3 tools/pb/verify.py --redarm --moved --task M1-V1` · Pass: GO and ` · 0 arms owed` · Fail: a GREEN plant, a D each.
  2. `python3 tools/pb/verify.py --all --force --phase M1-TE1 --task M1-V1` · Pass: GO, every scope present · Fail: NO-GO, a D each; R22 reads an outcome rounding moved
- Done when: the verdict is recorded, its D's filed, the register updated, and the web build of the closed tree offered to the lead for the site (R20)
- Adversarial: an all-green loop on readouts nobody looked at. Name what was measured and what was only seen.
- Handoff: RE-RUN = ONLY the Sun-like's life in the browser (the lead, 2026-12-26: « when I re-run V1 it only does that one »): tasks/M1-V1.md § RE-RUN, three steps; the run and its 20 h limit are granted. Nothing below is done again.
  linux-pc, RTX 5090; model=claude-opus-5-6 level=xhigh (rung_record now, the heading's rung). Verdict DEFECTS(5), four fixed, M1-D27 left (text, blocks nothing): Phase 1 can close; reports/v1.md.
  Verify 1 [ALREADY RUN — PASS on linux-pc]: GO, 0 arms owed. age-burn-unbounded, vouched on a red older than M1-D32's rule, armed by hand: RED.
  Verify 2 [ALREADY RUN — FAIL (bench), then PASS on linux-pc], 1 h 07 min, not forced (no engine or asset moved since the forced loop of 2026-12-26): 102 of 102 GO, 1,296 passed. bench 6 of 7 at 14:08 on an overloaded box, 7 of 7 alone at 15:45: timing, waived by the lead 2026-12-25.
  squeeze 5 of 5, the main sequences' order proven (1,541 > 109 > 38 t.u.); age 4 of 4, its erase thin (22.0 % for 20 %). Looked at: «All the games» at three widths. Flagged: two more lines to M1-D27, the world cropped at 1280 × 800 to M1-TG3.
  Browser lives: the Massive ended as a neutron star after 2 h 15 min; the Giant in reports/web_life.md; the Sun-like not started, owed. The web build: « yes », handed over by M1-T10.
  Next: M1-D27, Sonnet 5.6, medium; it does not wait for the Sun-like.

## M1-D27 · Six lines of the docs and the contract say what Phase 1 made untrue · **BUILD** · Sonnet 5.6, medium · switch · (AFTER M1-V1; filed by M1-V1)
- Status: TODO
- Carried flags: [M1-D30, 2026-12-25] docs/agent/physics.md, the a_h_burn row, cites «M0-D50's runaway bound»: 1e-3 is a steady burn on today's tree, the runaway starts between 2 and 4 times the shipped 5e-4 (tasks/M1-D30.md) · [M1-V1, 2026-12-26] [2026-12-26] two more lines M1-T9 made untrue: testing.md:48 gives ui_topbar 15 cases (18; topbar-home-on-desktop not named) and the web row lacks web-home-relative too, so rows.py now names 4 scopes; m1_contrat.md § 3.1 says the attributes are absent until srState is ready and names «the other three», but srHome is written from the first drawn bar and srLeave and srStay with the dialog (desktop.rs:769, :1001; source only) · [M1-V1, 2026-12-26] M1-V1 is open again for the Sun-like's life in the browser alone: you do not wait for it. While tmux m1v1-lives runs, no run of the web scope with --force (it rebuilds web/dist under the life)
- Sizing: E
- Blocks: nothing
- Caused by: M1-T5a (the `web` row; the others: M1-T1 and M1-T4, M1-D21, M1-R3, M1-TE1)
- Files: docs/agent/testing.md:45, :54, :129 · docs/agent/running.md:275-280 · docs/agent/readouts.md:259 · milestones/m1/m1_contrat.md § 2, first line · assets/calibration.json — all opened
- Read: this file (rules + this task) + the lines above + reports/v1.md § Defect
- Symptom: testing.md gives `web` 6 cases (7: `life-start`, with its plant `web-stage-unreported`, is not in the row), `ui_tools` 26 (28; `tools-edge-in`, `tools-edge-out` and `tools-heat-full-strength` missing) and `ledger` 8 (9) · running.md says the real `--measure-ui` run is owed and that `assets/calibration.json` holds no `render_reserve_ms`; it holds 1.267 since M1-R3 (2026-12-22, RTX 5090, Xvfb) · readouts.md sends the reader to M0's loop_times.jsonl for newer runs; they are written to milestones/m1/logs/ since M1-TE1 · m1_contrat.md § 2 says `git diff -- assets/` stays empty; `git diff 5cd09d97 HEAD -- assets/` shows that one key · Repro: Verify 1 to 3 · Cause: measured, each block changed the code and left the line
- Deliver: the three rows of testing.md, the lines of running.md and readouts.md → Verify 1, 2 · § 2's sentence amended in place, tagged [M1-R3]: that one key, a measured time and no physics, outside the physics hash → Verify 3
- Verify: 1. `python3 -I milestones/m1/tasks/M1-V1_probe/rows.py` · Pass: `0 off`, exit 0 · Fail: any scope named (3 on 2026-12-25).
  2. `grep -c "holds no .render_reserve_ms. yet\|milestones/m0/logs/loop_times.jsonl" docs/agent/running.md docs/agent/readouts.md` · Pass: 0 for both files · Fail: 1 or more.
  3. `grep -c "\[M1-R3\].*render_reserve_ms" milestones/m1/m1_contrat.md` · Pass: 1 or more · Fail: 0.
- Adversarial: a row given the new count and not what the new case checks. Read each case before describing it.
- Handoff: <placeholder>

## M1-TC1 · Compaction — 45 DONE blocks at Phase 1's close · **MOVE** · Sonnet 5.6, medium · switch · (AFTER M1-D27; filed by M1-V1)
- Status: TODO
- Carried flags: [M1-V1, 2026-12-26] [2026-12-26] your title and Deliver count 45 DONE blocks; there are 51 today, M1-D31, M1-D32 and M1-T9 among them, then M1-V1 and M1-D27 · [M1-V1, 2026-12-26] the lead, 2026-12-26: the Phase 1 commit gate is no longer handed at your close. M1-T10, right after you, checks the build, then asks for the commit and push: your Next: names M1-T10 (Sonnet 5.6, medium), and it stays whole, being TODO · [M1-V1, 2026-12-26] M1-V1 is open again for one thing, the Sun-like's life in the browser (up to 20 h): do not wait for it; still IN PROGRESS at your turn, it stays whole and is stubbed later
- Read: this file (rules + this task) + milestones/m0/plan_archive*.md as the shape to keep
- Deliver: `plan.py stub` over every DONE block of Phases 0 and 1 (45, and M1-V1 and M1-D27 once DONE, but not M1-D3, which is DEFERRED and stays whole) → Verify 1 · the Pipeline state back to a register of pointers → Verify 1 · Repo facts de-duplicated, every moved line diffed byte for byte, counts reported, `plan.py header` before and after in the handoff → none — read by M1-TG1
- Verify: 1. `python3 tools/pb/plan.py lint --plan milestones/m1/m1_implementation_plan.md` · Pass: GO, no «stub it» warning, the header within budget · Fail: NO-GO, a TODO block touched, a rule reworded or a fact dropped
- Adversarial: a flag carried by a stubbed block that a later block still needs. Grep each open block's `Carried flags:` for the ids before stubbing.
- Handoff: <placeholder>

## M1-T10 · Phase 1 is fit to go live — the commit and the push asked of you, then the ready line, then the word for the Tykun Games site · **BUILD** · Sonnet 5.6, medium · switch · (AFTER M1-TC1)
- Status: TODO
- Sizing: E
- Ask (verbatim): the lead, 2026-12-26, asked whether the web build of that day goes to the site: « yes, tell TC1 to tell me to commit and push and ill notify tykun_games » · then: « wait, maybe you just write a task for that after TC1, so were safe, look at how tykun_machines in ../does his go live tasks » · « also look at singularity maybe its a better fit »
- Carried flags: [M1-V1, 2026-12-26] the word « ready » is given (Ask): never asked again · the shape is tykun_singularity's M1-T172, a small go-live task of its own per phase, with one difference: the site's pattern (`../tykun_games/tools/site_review.py:184`, read 2026-12-26) takes one plain commit hash and refuses the `hash+hash` tree ids singularity writes, so here the push comes first and the line names the pushed commit · our only ready line so far (`milestones.md`, 2026-12-21, a35ba1cd) is indented and wraps: the site reads none; it stays as history · the build is the one M1-T9's `web` run made on 2026-12-26 at 13:07 and M1-V1's loop read, GO 102 of 102; `web/dist` is git-ignored, so it exists on linux-pc alone · the browser lives (tmux `m1v1-lives`) play from `web/dist` and write under `milestones/m1/logs/` every 5 s: never rebuild it while they run; paths left uncommitted under `milestones/` hold nothing up, the site names the checkout dirty and reads it · [M1-V1, 2026-12-26] the lives were stopped after the Giant on the lead's word, for a reboot; M1-V1's re-run plays the Sun-like alone, in the same tmux m1v1-lives, from web/dist: do not wait for it, and never rebuild web/dist while it runs. Your message to the site says which lives have ended (reports/web_life.md) · [M1-V1, 2026-12-26] on the lead's word, 2026-12-26 evening, an agent committed and pushed Phase 1's work before a reboot, ahead of M1-D27 and M1-TC1: your first commit then carries those two blocks' changes, and the gate line under you still stands. That push is not the web build's hand-over: no ready line was written
- Read: this file (rules + this task: R20) + reports/v1.md § Verdict and § Owed + reports/web_life.md § The lives to their endings, after M1-D10 + milestones.md, its entries from 2026-12-21 on + the Pipeline state's open-D line
- Deliver: the build checked, not rebuilt: the graded bytes, no source newer → Verify 1 · scope `web` GO on them → Verify 2 · the open-D register read, no open D or BLOCKED block naming the web build, quoted in the handoff → none — a read · the lead asked for the Phase 1 commit and push, the gate line under this block handed whole in one fence, with the count of changed paths, any file over 10 MB, and « 0 arms owed » from M1-V1, then waited for, `Status: IN PROGRESS (awaiting: the Phase 1 commit and push)` if the turn must end → Verify 3 · `milestones.md` (edit): one entry that Phase 1 is closed, then the ready line, unwrapped, at the very start of a line, in R20's form and led by « - »: folder `web/dist`, the pushed commit's plain hash, the day, then what a player sees changed since a35ba1cd, in one clause without a backtick, « < », « > » or « … », each point re-read in its block's handoff first: the « All the games » button (M1-T9), Heat and Cool a quarter as strong (M1-T4), painting from and past the edge (M1-T1), steadier « Surface », « Mass », « Core » and age (M1-T2, M1-D25, M1-D1, M1-D2, M1-T3), the page keeping its pace as it runs (M1-D9, M1-D10) → Verify 4 · tasks/M1-T10.md: a message the lead can paste to ../tykun_games: the commit, the folder and its three sha256, what changed, what is not proven (the browser lives still owed, the frame rate), what is known (the world cropped at 1280 × 800, v1.md O4), and the request to say when the build is staged → none — the lead sends it · M1-TG1 flagged: `web/dist` is not rebuilt until the site has staged it, or the lead says otherwise → none — a flag · this block closed, then the second commit handed with the message, both in the last reply: `git add -A && git commit -m "Web build ready: Phase 1, for ../tykun_games" && git push` → none — the lead's
- Verify:
  1. `find crates assets web scenes Cargo.toml Cargo.lock rust-toolchain.toml -type f -newer web/dist/sandbox-reactions_bg.wasm -not -path 'web/dist/*' -not -path '*/node_modules/*'; sha256sum web/dist/*` · Pass: no path listed; `index.html` e6f841babf79…, `sandbox-reactions_bg.wasm` 04f1ce70da3d…, `sandbox-reactions.js` bd4f8e0cb396… · Fail: a source newer than the build, or another hash: see Refusal
  2. `python3 tools/pb/verify.py web --task M1-T10` (a second when nothing moved: it reads the pass and builds nothing) · Pass: GO, 7 cases · Fail: NO-GO
  3. `git status -sb | head -1 && git log -1 --format='%h %s' && git status --porcelain | grep -v ' milestones/' ; true` · Pass: `main...origin/main` with no « ahead », the Phase 1 commit on top, no path outside `milestones/` · Fail: « ahead », or a path outside `milestones/` left uncommitted
  4. `python3 -c "import re,sys,datetime as d,subprocess as s;R=re.compile(r'^(?:- )?Web build ready: web/dist · ([0-9a-f]{7,40}) · (20\d\d-\d\d-\d\d) · [^<>…\x60]*[^<>…\x60\s][^<>…\x60]*$');L=[m for m in map(R.match,open('milestones.md',encoding='utf-8').read().splitlines()) if m];t=L[-1][1] if L else 'none';g=lambda *a:s.run(['git','--no-optional-locks',*a],capture_output=True).returncode==0;ok=bool(L) and L[-1][2]==d.date.today().isoformat() and g('merge-base','--is-ancestor',t,'origin/main') and g('diff','--quiet',t,'--','crates','assets','web','scenes','Cargo.toml','Cargo.lock','rust-toolchain.toml');print('ready lines the site can read:',len(L),'- commit:',t);print('=== GO ===' if ok else '=== NO-GO: no line dated today on a pushed commit that holds these sources ===');sys.exit(not ok)"` · Pass: GO, one line · Fail: NO-GO
- Refusal: a source moved after the build (M1-D27 or M1-TC1 touched one) → no line and no commit asked; wait for the browser lives to end, run `verify.py web --force --task M1-T10`, record the new hashes, and send the moved scopes back to a V if a file under `crates/` or `assets/` is among them. An open D that names the web build → no line; the lead is told which.
- Adversarial: a line that names a commit without the graded sources. The hash is read from `git log` after the push, never typed from memory, and Verify 4 compares that commit's sources with the disk.
- Handoff: <placeholder>

> **Commit gate (lead) — Phase 1:** `git add -A && git commit -m "M1 Phase 1: the walks' flaws fixed, spin and the black hole decided" && git push`

# Phase 2 — spin that can be given, seen and counted (only on M1-TJ1's go)
Ordering note (E8 — M1-D3, 2026-12-22, the lead: «Move to Phase 2 (Recommended)», «move D3 to where it will be able to run»): M1-D3 moved here
from Phase 1 by `plan.py move`; M1-T4 now follows M1-D2. M1-TG1 files the block for the cores that conduct above M1-D3, then sets M1-D3 to TODO.

## M1-TG1 · Task generation — Phase 2: spin · **PLAN** · Opus 5.6, xhigh · switch · (AFTER the Phase 1 commit gate)
- Status: TODO
- Carried flags: · [M0-TB] two near-ceiling blocks of M0's first plan kept a part that had its own check, and two tuning blocks kept checks that needed the recalibration their own tuning forced: cut one notch smaller than the ceiling (milestones/m0/reports/size_pass.md §4) · [M0-R14] the order: the angular momentum ledger, spin at the drop, a Stir tool, a view and a readout that show it — off by default, the presets' endings and calibration untouched · [M1-TB, 2026-12-22] M1-TB found three blocks to cut in Phase 1 (R1, T5, TR1), each with two subjects or two kinds of file, and one order fault: M1-T2 needed a string only M1-T3 makes legal. Before you file, ask of every block: does it use a string, a scope or an attribute that a later block adds? And a time bar must count the healthy arm too: M1-TR1's «under 8 h» left out 11 h 30 min of them (reports/size_pass.md § Splits) · [M1-R1b, 2026-12-22] the Giant reaches a disk in play only through spin at the drop (S1) at 1 % of support, edge speed 2.17 cells/t.u.; 0.3 % leaves nothing turning. The Massive at 1 % lost its neutron star (M0-R14, not re-run), so one strength does not suit every preset (reports/spin_disk.md § Spun from the start) · [M1-TJ1, 2026-12-22] the lead's go, 2026-12-22: «Go, picture first (Recommended)» (reports/stop_or_go.md). Phase 2 holds what the picture needs: the count of turning motion (S4), then spin at the drop (S1). The Stir tool (S2) and the view that shows motion (S3) go behind Phase 3's window and friction, if days are left. This replaces the order in M0-R14's flag above. About 21 tasks to the picture, 5 days at M0's pace since 5 November (4.0 a day, not the 7.2 of R25's basis), 8 to 10 at its slowest: count against 4.0. The look is C, a tilted window. S4's cost is not measured, and +2 % is only 0.05 ms on the RTX 5090: book it only where something spins · [M1-D2, 2026-12-22] the core's saw-tooth (tasks/M1-D2.md): the lead, 2026-12-22, «Fix it in Phase 2 (Recommended)» — degenerate matter conducts heat (an opacity from a cited source, R8; the experiment's patch is in tasks/M1-D2_probe/). Tried: the big release gone, x2.5 per 100 steps against x1,000,000, the collapse's swing stays (x35), steps +13 %. My question said Phase 2 changes the physics anyway; M0-R14's flag above says spin leaves endings and calibration untouched, so the lives' check and a possible recalibration (hours) are this fix's own cost: tell the lead before filing it · [M1-D3, 2026-12-22] the neutron star's dark cell joins the block for the cores that conduct (lead, 2026-12-22, «Move to Phase 2»): try 2 of tasks/M1-D3.md (entropy repaid, twin only) together with conduction, the presets' lives checked once for both. Its Done when counts dense cells only (Σ ≥ 20 within three cells of the centre, 5,000 K). Hard starts and the prototype: tasks/M1-D3.md § Where to start in Phase 2. Neither cure works alone; together not measured · [M1-D3, 2026-12-22] M1-D3 now sits right after this block: file the block for the cores that conduct above it, then set M1-D3 to TODO (the ordering note under Phase 2) · [M1-D18, 2026-12-24] M1-D21 (the ledger's read-back, 6 to 14 ms of every test step) sleeps until a block changes crates/sr-engine: place it just before or after your first one, the count of turning motion, which adds booked terms to the same function (tasks/M1-D18.md) · [M1-TV1, 2026-12-25] the neutron star's «Core» still swings in the window at step 33,200 (91 M, 169 M, 404 M, 1.05 billion K at steps 29,300 to 33,200, images/tv1/late*-world.png); M1-D2's handoff, from a headless run, had it stop at 26,300
- Read: this file (rules + Phases 1 to 3) + m1_rules.md § R25 + reports/{stop_or_go,spin_disk,size_pass}.md
- Deliver: first act, R25's end date written: this block's start day plus 10 → Verify 2 · PLAYBOOK §2.2's TG for Phase 2 alone: its contract clauses in m1_contrat.md, its blocks sized to §2.1, its TV, and a closing V that reads R25's four limits on the real build before its sweep → Verify 1 · every block's `Read:` names m1_rules.md § R25, and the first BUILD block keeps the base binary → Verify 3 · the blocks of Phases 2 and 3 counted against the days left, and where they do not fit the lead is told before anything is built → none — the lead's word
- Verify: 1. `python3 tools/pb/plan.py lint --plan milestones/m1/m1_implementation_plan.md` · Pass: GO · Fail: NO-GO.
  2. `grep -cE "^- \*\*End date:\*\* 20[0-9]{2}-[0-9]{2}-[0-9]{2}" milestones/m1/m1_rules.md` · Pass: 1, ten days after this block's start stamp · Fail: 0, or another date.
  3. `sed -n '/^# Phase 2 /,/^# Phase 3 /p' milestones/m1/m1_implementation_plan.md | grep -E "^- Read:" | grep -vc "R25"` · Pass: 0 · Fail: any block that does not read R25
- Adversarial: spin that changes a preset's ending without the player asking for it.
- Handoff: <placeholder>

## M1-D3 · One dark cell on the neutron star, a different one each time · **BUILD** · Opus 5.6, high · switch · (AFTER M1-TG1 and its block for the cores that conduct)
- Status: DEFERRED (wake: M1-TG1 files the block for the cores that conduct)
- Carried flags: [M0-TZ, 2026-12-21] tasks/M0-D292.md and M0-D296.md name build/d287, deleted on the lead's word. The one dump they start from is kept: build/kept_d286_d287/d287/dumps/s_23700.bin, with its observers file; M0-D296's life from there, every 100 steps, is in build/d296/gpu/life28400/dumps · [M1-D2, 2026-12-22] one source of a dark cell is measured: the centre cell, let go by the hold when its trapped fuel has heated it, vents its heat in one step (22,930 -> 22,931, T 239 -> 5.4, 2,313 K) and is held again cold, under 5,000 K for about 100 steps. build/m1-d2/release/dumps has it every step, tasks/M1-D2_probe/cells.py prints the cells round it. Whether it is walk 6's 986 K and 1,010 K cells is not checked; the free cell at 10.0 K is something else. The lead put the cure (cores that conduct) in Phase 2 · [M1-D16, 2026-12-24] its Verify 1 names cpu_gpu, red since a35ba1cd for another reason: M1-D19 first · [M1-TV1, 2026-12-25] in the window two dark cells show at once on the neutron star, in two separate runs (images/tv1/ns5-zoom8.png, late1-zoom8.png)
- Ask (verbatim): the lead, 2026-12-21, at M0-TW's walk 6: «Send to M1 (Recommended)»
- Blocks: nothing
- Caused by: unknown
- Files: crates/sr-physics/src/reference/hydro.rs and crates/sr-engine/shaders/hydro.wgsl (`face_work`) — a source reading by M0-TW, not a measurement
- Read: this file (rules + this task) + m1_rules.md § R25 + tasks/M1-D3.md + milestones/m0/reports/walk6.md (TW6-W11) + milestones/m0/tasks/M0-D292.md + milestones/m0/tasks/M0-D296.md + milestones/m0/reports/face_work_share.md
- Symptom: three of five looks at the Massive's remnant show one dark cell: held at 986 K, held at 1,010 K, and a free cell at 10.0 K beside the centre, its neighbours at millions · Suspected cause: when neither side of a face can pay gravity's work, the rest is shared by density and one cell is driven to the floor; not measured
- Deliver: the pass that cools the cell, found on a replay from a dump just before it (under 10 min) → none — evidence, in the handoff · the smallest fix, on the CPU twin first and then the shader, with a case and a plant → Verify 1, 2
- Verify: 1. `python3 tools/pb/verify.py face_work held_core twin cpu_gpu --task M1-D3` · Pass: GO, with the new case · Fail: NO-GO.
  2. `python3 tools/pb/verify.py --redarm face_work --task M1-D3` · Pass: the new plant RED · Fail: GREEN
- Done when: on linux-pc no dense cell (Σ ≥ 20; the lead, 2026-12-22, «Dense cells only (Recommended)») within three cells of the remnant's centre reads under 5,000 K on five dumps spread over 7,000 steps. The ⏱ scopes it could move are named (R26)
- Adversarial: M0 fixed this family four times, and each fix moved the cold cell elsewhere. Look at every cell round the core, not at the one that was dark. After two failed tries, stop and tell the lead what it costs.
- Handoff: **Cause found, no cure yet; no game code changed; Verify 1 and 2 NOT RUN (nothing was built). Detail: tasks/M1-D3.md, logs/M1-D3.log (CPU twin, linux-pc, from RTX 5090 dumps).**
  P4 is the pass: in dense cells beside the held core it leaves heat under the least entropy of the cell and its inflow, step after step, and light does not make up for it. Not rare: a dense cell (Σ ≥ 20) under 5,000 K within three cells of the centre in 139 of 208 dumps of today's physics.
  Two tries on the twin, both short: gravity's cost shared by heat (better, still reaches the floor; M0 measured it failing held_core's 900 disk), and the entropy shortfall repaid by the neighbours (clean from 22,000 and 25,650, but the cold spreads from 24,300 and 24,400). Stopped there, as the block says.
  M1-D2's conducting cores alone leave a dense cold cell in 13 of 20 dumps; the two together are not measured.
  **Lead, 2026-12-22:** «Move to Phase 2» with the cores that conduct, the lives checked once; the finish line counts «Dense cells only» (Σ ≥ 20), thin falling gas may stay cold. Flagged to M1-TG1.
  Model and level: claude-opus-5-6, high. Next: M1-T4 (Sonnet 5.6, medium).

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
- Carried flags: [M1-R3, 2026-12-22] reports/speed.md § Levers: L1 (copy back only the box's blocks) first, then L2 with L3; L1's gain is measured on a Quadro in a PCIe x1 link, so another machine gains less; the 5090 at Max is processor-bound, 50 to 72 ms a frame over a day · [M1-T6, 2026-12-23] web, headless, linux-pc Quadro, early in a life: about 16 / 12 / 11 steps/s (sun / massive / giant) against about 64 / 45 / 47 on the desktop on the same card; Max plans 1 step a frame on wasm32 (M1-D9); the long-run collapse is M1-D10, measure speed again after it (reports/web_life.md) · [M1-D10, 2026-12-23] on the Quadro a grown Sun-like (step 5,000) costs 70 ms of card a step against 20.7 at step 1,500, P4 hydro 48.2 of it, P5 heat 11.9 (tasks/M1-D10.md) · [M1-V1, 2026-12-25] no check shows that the page's slowdown=off takes effect: life-start would pass without it, and the page publishes no speed (reports/v1.md, O2). If the speed work touches the page, have it publish the speed and grade that. · [M1-V1, 2026-12-25] render_reserve_ms = 1.267 was measured on the RTX 5090 and ships to every card, the browser included, as M0 §1.8.3 asks (reports/v1.md, O3). Measure it on the Quadro before planning a frame with it there. · [M1-V1, 2026-12-26] [2026-12-26] the web page crops the world in a common browser size: at 1280 x 800 the 800-px world stands from y = -14 to 786 under a 68-px bar, its top, its bottom and the temperature scale out of sight (images/v1/home-1280.png); at 1024 its sides go too. As M0 §1.11 rules (scale at least 1), so no defect: whether the page should shrink the world is the lead's question, with the browser's speed · [M1-V1, 2026-12-26] [2026-12-26] the three browser lives run since 15:47 in tmux m1v1-lives (tasks/M1-V1.md § The browser lives): if reports/web_life.md holds no ending yet, read their logs first. On a box busy with other work the page falls to 2 steps a second though the card is idle: it waits on the processor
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
