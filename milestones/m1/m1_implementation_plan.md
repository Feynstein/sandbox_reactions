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
| M1-V1 | CHECK | Validation — Phase 1, and what M0 left owed | AFTER M1-TV1 | DONE (2026-12-27 02:55) |
| M1-D27 | BUILD | Six lines of the docs and the contract say what Phase 1 made untrue | AFTER M1-V1 | DONE (2026-12-27 04:40, started 04:39) |
| M1-TC1 | MOVE | Compaction — 45 DONE blocks at Phase 1's close | AFTER M1-D27 | DONE (2026-12-27 06:58, started 06:57) |
| M1-T10 | BUILD | Phase 1 is fit to go live — the commit and the push asked of you, then the ready line, then the word for the Tykun Games site | AFTER M1-TC1 | DONE (2026-12-27 07:04) |
| M1-TG1 | PLAN | Task generation — Phase 2: spin | AFTER the Phase 1 commit gate | DONE (2026-12-27 10:25, started 07:51) |
| M1-TB2 | PLAN | Task-size and rating re-run — Phase 2's blocks and the cores that conduct | AFTER M1-TG1 | DONE (2026-12-27 12:13, started 10:55) |
| M1-T11a | BUILD | The game's own binary kept aside, and the script that reads R25's two step limits | AFTER M1-TB2 | DONE (2026-12-27 14:55) |
| M1-T11b | BUILD | Turning motion counted: the gas, the holes, the edge and the hold | AFTER M1-T11a | DONE (2026-12-27 18:06, started 17:32) |
| M1-T13 | BUILD | A star's cloud that turns, in a scene file and in a run without a window | AFTER M1-T11b | DONE (2026-12-27 19:20, started 19:11) |
| M1-T14 | BUILD | A turning star dropped into a running game | AFTER M1-T13 | DONE (2026-12-27 20:42, started 20:35) |
| M1-T15a | BUILD | The box «Make it spin» above the three stars | AFTER M1-T14 | DONE (2026-12-27 22:22) |
| M1-D34 | BUILD | `smoke` refuses `game-offscreen` on the port `game-xvfb` just left | AFTER M1-T15a | DONE (2026-12-28 00:14) |
| M1-T15b | BUILD | The spin box set by a capture script | AFTER M1-T15a | DONE (2026-12-28 02:30, started 02:25) |
| M1-T16 | BUILD | «Spinning: the ending may differ» under a spun star's «Fate» | AFTER M1-T15b | DONE (2026-12-28 02:42) |
| M1-TV2 | BUILD | UI/UX pass — the spin box, the turning star and its warning | AFTER M1-T16 | DONE (2026-12-28 12:39) |
| M1-D35 | BUILD | The left panel no longer fits its window since the spin box | AFTER M1-TV2 | DONE (2026-12-28 13:02, started 12:52) |
| M1-V3 | CHECK | Validation — Phase 2: spin | AFTER M1-TV2 | DONE (2026-12-28 20:01, started 15:19) |
| M1-T17 | BUILD | One number for how far a whole run is, in the loop and in the sweep | AFTER M1-V3 | TODO |
| M1-D36 | BUILD | `warp` goes red when the card is busy: it compares frame counts | AFTER M1-V3 | TODO |
| M1-TC2 | MOVE | Compaction — the 14 DONE blocks at Phase 2's close | AFTER M1-V3 | TODO |
| M1-TG2 | PLAN | Task generation — Phase 3: the glowing disk and the bent light | AFTER M1-TG1's phase | TODO |
| M1-D33 | BUILD | The neutron star's «Core» still jumps: dense, cold matter does not conduct its heat away | AFTER M1-TG2 | TODO |
| M1-D3 | BUILD | One dark cell on the neutron star, a different one each time | AFTER M1-D33 | BLOCKED-D33 |
| M1-T12a | BUILD | What a hole swallows, 1 of 2: its turning motion on the CPU twin | AFTER M1-D3 | TODO |
| M1-T12b | BUILD | What a hole swallows, 2 of 2: booked on the graphics card and in the ledger | AFTER M1-T12a | TODO |
| M1-T15c | BUILD | The spin box set by the web page's address | AFTER M1-T12b | TODO |
| M1-TG3 | PLAN | Task generation — Phase 4: speed and the browser | AFTER M1-TG2's phase, or a stop by R25 whenever it falls | TODO |
| M1-V2 | CHECK | Validation — M1 whole, contract against code | AFTER Phase 4 | TODO |
| M1-TD | BUILD | Show-off demo — what M1 added, staged | AFTER M1-V2 | TODO |
| M1-TW | LEAD walk + CHECK scribe | Live walk — the user gate | AFTER the push that follows M1-V2 and M1-TD | TODO |
| M1-T7 | BUILD | Documentation — the tracker and the docs aligned with what shipped | AFTER M1-TW | TODO |
| M1-TZ | PLAN | Next-plan authoring — M2, everyday matter and chemistry | LAST | TODO |

## Rules
PLAYBOOK.md v13.1 + the instruction file bind every agent. Full text of every rule below: m1_rules.md. Header budget: 600 / 60.
Full-loop budget: 10 min on linux-pc for the scopes that are not ⏱, the ⏱ ones reported beside it (R26). OPT modules: OPT-B, OPT-C.
Grants (OPT-C): R2, R3, R4, each $0. Derogations, dated: none. Sizing bar: §2.1, named exceptions by id: none; E blocks: 3, M1-D5
and M1-T4 (M1-TB), M1-T12a (M1-TB2). Gates to builds: 11 to 24, one TG for each later phase among them. What a capture cannot show here: motion, timing, frame rate, input feel.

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
  fourteenth, G-SQUEEZE's durations, timed by what the centre burns, by M1-D31, 2026-12-26; a fifteenth, G-AGE's jump, which must also add over 0.1 % of the age, by M1-D32, the same day; a sixteenth, the top bar and the no-WebGPU page, which gain the way back to Tykun Games on the web, by M1-T9, the same day; a
  seventeenth, «at rest» for a preset dropped with a spin, with the ledger terms, keys, flags and panel lines a spin adds, by M1-TG1, 2026-12-27.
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
- Next task: M1-T17 (Sonnet 5.6, high)
- Counters: T=18 · D=36 · V=3 · Q=0 · TI=0 · TJ=1 · TV=2 · TC=2 · TR=1 · TM=0 · TG=3 · R=3 · TE=1 · TD=1 · TB=2
- Open D/BLOCKED register: M1-D36 `warp` red on a busy card, TODO after M1-T17 · M1-D33 the neutron star's core that jumps, TODO in Phase 3 · M1-D3 its dark cell, BLOCKED-D33 (tasks/M1-D3.md)
- Outstanding commit gates: Phase 2's, ready since M1-V3 (102 of 102 GO, 0 arms owed); its line stands after M1-TC2
- Carryover: none from M1-V1: all three lives ended in the browser as on the desktop, 2026-12-27 (reports/web_life.md)
- Awaiting lead: when convenient, one notch of a real mouse wheel zooms one step (M1-R3 proved it only for a simulated one; the browser is the doubtful route, tasks/M1-R3.md) · pick among the UI choices of reports/review1.md § Triage rows 5, 9 to 13 (M1-TV1) · from the spin UI pass (M1-TV2, reports/review2.md § Triage rows 1, 3, 8): should «Spinning: the ending may differ» go once the first line reads «Black hole»? · a minimum window size, and the top bar in a narrow window? · an empty tick box you can see?
- Model ratings: 2026-12-27 by M1-TB2 (tasks/M1-TB2.md § Sizes and ratings); before it, 2026-12-22 by M1-TB (reports/size_pass.md § The rating)

# Tasks

# Phase 0 — the tools moved to M1, then the opening gates

## M1-D4 · The window check fails when the game runs one step a frame · **BUILD** · Sonnet 5.6, high · switch · (FIRST)
- Status: DONE (2026-12-22 10:42, started 10:41) · archived by M1-TC1, 2026-12-27
- Handoff (one line): tests/smoke.sh:91 reads both status-line shapes (`steps? per frame`); the `steps < 1` refusal at :94 is unchanged.
- Full block: plan_archive.md § M1-D4

## M1-TE1 · The harness and the launchers write to M1's folders · **BUILD** · Sonnet 5.6, high · switch · (AFTER M1-D4)
- Status: DONE (2026-12-22 11:05, started 10:48) · archived by M1-TC1, 2026-12-27
- Handoff (one line): The harness and both launchers write under milestones/m1/: logs_dir (verify.json, launch.json), start.sh and start.ps1 (ps1 not run), the launcher-start-ignored plant, testing.md, running.md; plan_lint reads M1's plan and rules, its plant flips a TODO; M0's loop_times.jsonl copied.
- Full block: plan_archive.md § M1-TE1

## M1-TP · Red-team the plan · **PLAN + LEAD answers** · Opus 5.6, xhigh · switch · (AFTER M1-TE1)
- Status: DONE (2026-12-22 11:26, started 11:09) · archived by M1-TC1, 2026-12-27
- Handoff (one line): The plan is red-teamed and corrected; the record is reports/plan_redteam.md: 19 claims, 12 fixed, filed or flagged, the lead's eight answers verbatim (2026-12-22).
- Full block: plan_archive.md § M1-TP

## M1-D5 · One planted bug's file belongs to no scope, and the phase's long loop would end red on it · **BUILD** · Sonnet 5.6, medium · switch · (AFTER M1-TP)
- Status: DONE (2026-12-22 11:33, started 11:32) · archived by M1-TC1, 2026-12-27
- Handoff (one line): tests/plants/edit-share-ignored.patch is in the `edits` scope's `paths` (tools/pb/verify.json, that change only; the file's other uncommitted lines were there before this task). On linux-pc: anchor 0 unclassified (was 1); edits GO 28/28, 18 s. Deviation, declared: Verify 1's grep prints 2, not 1, while anchor ends NO-GO, because its NO-GO line repeats "0 unclassified"; read as met on the `anchor:` counts line.
- Full block: plan_archive.md § M1-D5

## M1-TC · The M1 contract — what Phase 1 changes, on top of M0's · **PLAN + LEAD answers** · Opus 5.6, xhigh · switch · (AFTER M1-D5)
- Status: DONE (2026-12-22 11:46, started 11:38) · archived by M1-TC1, 2026-12-27
- Handoff (one line): The M1 contract exists, m1_contrat.md: the lead's four answers verbatim (§0.2), the eight M0 passages it replaces (§0.3), three corrections to M0's text (§0.4), a clause for each of M1-T1 to M1-T5, two new strings, the guarantees each block arms (§5). Verify 1: 6, PASS on linux-pc.
- Full block: plan_archive.md § M1-TC

## M1-TB · Task-size, token and rating pass · **PLAN** · Opus 5.6, xhigh · switch · (AFTER M1-TC)
- Status: DONE (2026-12-22 12:05, started 11:58) · archived by M1-TC1, 2026-12-27
- Handoff (one line): Phases 0 and 1 are sized and every open block is rated; the record is reports/size_pass.md. 72 Deliver: paths checked against the disk, 0 wrong. Verify 1, the plan lint: GO on linux-pc.
- Full block: plan_archive.md § M1-TB

> **Commit gate (lead) — Phase 0** (the arms owed stay owed to M1-V1): `git add -A && git commit -m "M1 Phase 0: the tools moved, the plan red-teamed, the contract" && git push`

# Phase 1 — the black hole tried on paper and decided, and the walks' flaws fixed
Ordering note (E8 — M1-D21, 2026-12-25, the lead: «update the pipeline if its stale»): M1-D25 met its wake condition, so M1-D21 was set to TODO and moved here from Phase 2 by `plan.py move`; it runs after M1-D26 and before M1-V1.

## M1-R1a · Gas turning round the black hole — does a disk last, and what its friction costs · **BUILD** · Sonnet 5.6, high · switch · (AFTER M1-TB)
- Status: DONE (2026-12-22 13:15) · archived by M1-TC1, 2026-12-27
- Handoff (one line): reports/spin_disk.md: turned by hand, the young state's disk lasts ≥ 82 t.u. (ring 6–32 cells); the old state's thin one is gone in ~38. α law +0.22 ms (RTX 5090) / +1.50 ms (Quadro) on the Giant, +1.2 / +1.1 %; α 0.01 does not show over the grid's own friction, 0.1 does.
- Full block: plan_archive.md § M1-R1a

## M1-D7 · Gas turning round a black hole stops the game with a non-finite energy · **BUILD** · Opus 5.6, high · switch · (AFTER M1-R1a)
- Status: DONE (2026-12-22 13:47) · archived by M1-TC1, 2026-12-27
- Handoff (one line): Spun gas no longer ends the run: when m_K = 0, `hll` returns the pressure alone (`wall`), its exact limit, in hydro.wgsl and the twin. Zero is c, not Σ: a cell's face Π rounds to 0 in f32 beside a cell the hole emptied (0/0, not Π/0).
- Full block: plan_archive.md § M1-D7

## M1-R1b · The Giant spun from its birth — does it still leave a black hole with gas turning round it · **BUILD** · Sonnet 5.6, high · switch · (AFTER M1-R1a)
- Status: DONE (2026-12-22 14:43, started 13:49) · archived by M1-TC1, 2026-12-27
- Handoff (one line): reports/spin_disk.md § Spun from the start: the Giant at β 0, 0.001, 0.003, 0.01 all end in a black hole; only 1 % leaves a disk (81 sb turning at the ending, 106 at t 206, 137 t.u. after the hole formed, end not seen), 17-30 cells across. «Reached in play: yes», from spin at the drop (S1, not built).
- Full block: plan_archive.md § M1-R1b

## M1-R2 · The black hole's look — bent light and a glowing disk in a flat world · **BUILD** · Sonnet 5.6, high · switch · (AFTER M1-R1b)
- Status: DONE (2026-12-22 15:00, started 14:48) · archived by M1-TC1, 2026-12-27
- Handoff (one line): reports/hole_look.md: three looks (A from above · B tilted 75° · C today's view + a tilted window), pictures images/r2/, path tables checked against closed forms; recommended C. Drawn scale is a choice: r_s 3 cells per 7,000 sb, ~30,000 x the sandbox's own.
- Full block: plan_archive.md § M1-R2

## M1-R3 · Where a frame's time goes, and what can be won · **BUILD** · Sonnet 5.6, high · switch · (AFTER M1-R2)
- Status: DONE (2026-12-22 15:43, started 15:09) · archived by M1-TC1, 2026-12-27
- Handoff (one line): reports/speed.md: frame split on both cards, causes, 8 levers. Quadro's extra ms = the whole 7.7 MB summary copied back every frame (box only: Sun ×1 20 → 11 ms). Half speed = painted gas grows the box, not time open.
- Full block: plan_archive.md § M1-R3

## M1-TJ1 · Stop or go — spin and the black hole · **PLAN + LEAD answers** · Opus 5.6, xhigh · switch · (AFTER M1-R3)
- Status: DONE (2026-12-22 16:07, started 15:54) · archived by M1-TC1, 2026-12-27
- Handoff (one line): Go. The lead, 2026-12-22: «Go, picture first (Recommended)». The record is reports/stop_or_go.md; detail in tasks/M1-TJ1.md.
- Full block: plan_archive.md § M1-TJ1

## M1-T1 · Painting from and past the world's edge · **BUILD** · Sonnet 5.6, high · switch · (AFTER M1-TJ1)
- Status: DONE (2026-12-22 16:25, started 16:16) · archived by M1-TC1, 2026-12-27
- Handoff (one line): A press from the margin paints from where it enters; a stroke past the edge, held or released, paints to the edge, a zoomed view's too; side panels, bars and Glow's colour bar still paint nothing (contract §1.1). ui_tools 28/0/0, 8/8 plants RED, clippy clean, wasm check OK, laserax-ai, claim as my last call.
- Full block: plan_archive.md § M1-T1

## M1-T3 · The age line when a stage's clock stands still · **BUILD** · Sonnet 5.6, high · switch · (AFTER M1-T1)
- Status: DONE (2026-12-22 16:36, started 16:32) · archived by M1-TC1, 2026-12-27
- Handoff (one line): Done on linux-pc (model claude-sonnet-5-6, level high): a rate under 0.01 ms/s reads «Age stands still until the next stage» (ui/right.rs); both M1 §4.1 rows are in strings.rs, and `strings` reads M1's table over M0's. Verify 1 GO (ui_star 20 · strings 3 · formats 23); Verify 2: ui_star 5/5 RED, new plant star-rate-still-as-zero included; 2 older plants my edit staled (star-rate-while-paused, star-hole-surface) re-cut.
- Full block: plan_archive.md § M1-T3

## M1-T2 · «Surface» stops dropping to 10 K · **BUILD** · Opus 5.6, high · switch · (AFTER M1-T3)
- Status: DONE (2026-12-22 16:58, started 16:42) · archived by M1-TC1, 2026-12-27
- Handoff (one line): Done on linux-pc. Cause, measured on real stars replayed frame by frame (RTX 5090): a step whose heat solve is carried into the next frame put its time in one frame and its light in the next, so both read no light. All 170 dark frames were that; with the fix the same starts show none. The powers are now divided by the time of the steps that ended in the frame, and a frame that ended none keeps the last ones.
- Full block: plan_archive.md § M1-T2

## M1-D8 · A readouts check has been red since the age clock learnt to read a fuel's spending · **BUILD** · Sonnet 5.6, high · switch · (AFTER M1-T2)
- Status: DONE (2026-12-22 17:36, started 17:22) · archived by M1-TC1, 2026-12-27
- Handoff (one line): `Star` carries the frame's `spend_c` (not serialised, summary.json's keys unchanged); the readouts test feeds it, assertion unchanged. Verify 1 GO, 15 passed (linux-pc, RTX 5090).
- Full block: plan_archive.md § M1-D8

## M1-T8 · A just-painted stroke reads «Gas cloud» first · **BUILD** · Sonnet 5.6, high · switch · (AFTER M1-T2)
- Status: DONE (2026-12-22 18:28, started 18:23) · archived by M1-TC1, 2026-12-27
- Handoff (one line): The panel names gas under 10 t.u. of failed_star as the last of cloud, collapsing or protostar it showed («Gas cloud» if none), age banked on it (right.rs alone; fate, ending, tracker unchanged); readouts.md line added. linux-pc: ui_star 24/0 GO; plant star-failed-at-once RED; sweep 6 red, 2 vouched.
- Full block: plan_archive.md § M1-T8

## M1-D1 · «Mass» falls by a third in one read when a star's cloud splits · **BUILD** · Opus 5.6, high · switch · (AFTER M1-T8)
- Status: DONE (2026-12-22 18:37) · archived by M1-TC1, 2026-12-27
- Handoff (one line): The lost gas is not the star's: at the split (25,475 to 25,480, M 4,724 to 4,078) 80 % of it is above escape energy and leaving, so the tracker is right and unchanged. The lead picked, two questions, both as recommended: from the supernova on «Mass» and its share read M − M_unb, and the select hint skips objects 3/4 or more unbound (right.rs alone; m1_contrat.md §1.6, Q5, Q6, G-HELD; no new string).
- Full block: plan_archive.md § M1-D1

## M1-D2 · «Core» swings by a factor of a hundred from one read to the next on a neutron star · **BUILD** · Opus 5.6, high · switch · (AFTER M1-D1)
- Status: DONE (2026-12-22 18:53, started 18:42) · archived by M1-TC1, 2026-12-27
- Handoff (one line): No code change: the swing is a real saw-tooth of the centre cell's heat, made by the hold, and the lead put its cure in Phase 2 («Fix it in Phase 2 (Recommended)», 2026-12-22). A held cell keeps its fuel, burning warms it past the release (T 239), it vents in one step and is held again cold (T 5.4, 2,313 K); the kelvin scale only stretches it. It stops when the trapped fuel is spent: step 26,300 on the star followed, before 25,405 on M1-D1's other run (linux-pc, RTX 5090).
- Full block: plan_archive.md § M1-D2

## M1-T4 · A Heat and Cool gentle enough to use · **BUILD** · Sonnet 5.6, medium · switch · (AFTER M1-D2)
- Status: DONE (2026-12-22 19:35) · archived by M1-TC1, 2026-12-27
- Handoff (one line): Heat and Cool hand the engine a quarter of the share (left::engine_share, HEAT_COOL_STRENGTH), from Sim::edit and Sim::stroke; Brush, Eraser, engine and assets/ untouched. ui_tools 28/0/0, edits 28/0/0, build GO; redarm ui_tools 9/9 RED, tools-heat-full-strength new (logs/M1-T4.*, tasks/M1-T4.md).
- Full block: plan_archive.md § M1-T4

## M1-D9 · The web page advances a few steps a second, so a star cannot be watched to its first light · **BUILD** · Opus 5.6, high · switch · (AFTER M1-T4)
- Status: DONE (2026-12-22 20:12, started 20:01) · archived by M1-TC1, 2026-12-27
- Handoff (one line): The web page runs 14.5 steps/s, 3.5 before; life-start reads main_sequence 34.0 s after "ready" (limit 120 s, unchanged; one real run, Verify 2 reused it on the same bytes), linux-pc, Quadro RTX 4000. Cause, measured: Chrome spends ~0.4 ms of CPU on each indirect dispatch (direct ~0.005), and P5's multigrid recorded 556 to 1,276 a step. Fix: on wasm32 the multigrid's dispatches are direct and read their own on/off word. Same bits: heat_multigrid's new case (5 now), plus a one-off 700-step sun life on the RTX 5090 and the Quadro. Desktop unchanged. Verify 1, 2 GO; heat_stiff, latch GO; both heat_multigrid plants RED. Deviation: the fix is in sr-engine (heat.wgsl, step/heat.rs, mod.rs, latch.rs), not sr-app, where no change could remove the cost. Not acted on: with no step cost on wasm32, Max plans 1 step a frame (60 steps/s at best; Chrome's CPU is the limit today); a visible browser not measured. Ran on: model=claude-opus-5-6 level=high. Detail: tasks/M1-D9.md. Next: M1-T5a (Sonnet 5.6, high).
- Full block: plan_archive.md § M1-D9

## M1-T5a · The web page says what it is doing — step, time, stage and ending · **BUILD** · Sonnet 5.6, high · switch · (AFTER M1-T4)
- Status: DONE (2026-12-22 20:32, started 20:13) · archived by M1-TC1, 2026-12-27
- Handoff (one line): The web page writes srStep, srTime, srFps, srStage and srEnding, reads slowdown=off, and case life-start plays drop to first light (web: 7); running.md has them. web GO, 7 of 7, linux-pc (M1-D9's run on these bytes); redarm web 11 of 11 RED, web-stage-unreported among them. Deviation: that sweep took 18 min, past the 10 a run may take before it is the lead's (load from other programs). No code changed this session. Not acted on, flagged to M1-V1: testing.md's web row reads 6 cases; slowdown=off's effect has no case. 3 stale plants are M1-D6's. Detail: tasks/M1-T5a.md. Ran on: model=claude-sonnet-5-6 level=high. Next: M1-T5b (Sonnet 5.6, high).
- Full block: plan_archive.md § M1-T5a

## M1-T5b · A script that plays a life in the browser and reads it · **BUILD** · Sonnet 5.6, high · switch · (AFTER M1-T5a)
- Status: DONE (2026-12-22 20:41) · archived by M1-TC1, 2026-12-27
- Handoff (one line): web/life.mjs plays a preset at Max and writes a life line every 5 s (§3.3); its call is in running.md. Verify 1 NO-GO 'no ending in 3 min' as expected, step 108 to 2269 rising on all 36 lines; Verify 2 counts 36; claim web GO 7 of 7 (it counts 10 arms owed, names none, not traced; plan_lint left to the V); linux-pc, Chrome on nvidia turing. GO on an ending, a page error, the time limit and a standing step: NOT PROVEN (synthetic page only). Deviation: the Verify command lacks --task, which launch.py demands; run with it. Seen: about 12.6 steps/s on the giant (flagged to M1-V1); each run logs a favicon 404. Detail: tasks/M1-T5b.md. Ran on: model=claude-sonnet-5-6 level=high. Next: M1-T6 (Sonnet 5.6, high).
- Full block: plan_archive.md § M1-T5b

## M1-T6 · Three lives in Chrome, measured · **BUILD** · Sonnet 5.6, high · switch · (AFTER M1-T5b)
- Status: DONE (2026-12-23 09:19) · archived by M1-TC1, 2026-12-27
- Handoff (one line): reports/web_life.md: no life reached its ending in the browser. Sun-like (the lead's run): step 14,551 of ~170,836 after 11 h 53 min, 15 to 0.08 steps/s, Chrome 2.0 to 6.0 GB → filed M1-D10. Massive, Giant: 3 min only. Desktop figures on the same Quadro in the report. Verify 1: 3 rows, none with an ending, each with its reason. Deviation: memory sampled by a wrapper (tasks/M1-T6_probe/three_lives.sh), life.mjs untouched; RTX 5090 one 1-min trial on a shared card, not a reading. Not acted on: favicon 404 (cosmetic). Owed: the three lives rerun after D10 (flagged M1-V1). No scope touched, no claim. Ran on: model=claude-sonnet-5-6 level=high. Next: M1-D10 (Opus 5.6, high).
- Full block: plan_archive.md § M1-T6

## M1-D10 · The web page slows the longer it runs while its memory grows, so no life can be watched to its ending · **BUILD** · Opus 5.6, high · switch · (AFTER M1-T6)
- Status: DONE (2026-12-23 10:57, started 09:25) · archived by M1-TC1, 2026-12-27
- Handoff (one line): Headless Chrome 159 with our Vulkan flags kept ~13 KB of its GPU process for every frame a WebGPU canvas gave it, and each step paid for them: Chrome's leak, not the app's (a bare page has it, headed Chrome does not). Fix, web/index.html alone: the app draws on an OffscreenCanvas and hands each frame to the page's canvas as a bitmap; desktop unchanged. Verify 1 on linux-pc (Quadro): memory +70 MiB in 9 min (385 before), then level; steps/s of the last 120 s 1.00 of the 120 s before. Deviation: the block's first rate bound (0.8 of 60-180 s) was missed at 0.74, because a step costs 20.7 ms of card at step 1,500 and 70 ms at 5,000, desktop too; the lead changed the bound (2026-12-23). Cost: headless frames now wait for the card, 61 to about 15-25 a second; headed runs as fast either way. Not measured: a visible browser on a real desktop, other browsers, past 9 min. Not filed: P4 hydro is 48 of a grown star's 70 ms, a speed matter for M1-TG3. Owed, the lead's: M1-T6's three lives to their endings. Scopes web and strings GO. Model claude-opus-5-6, level high. Detail: tasks/M1-D10.md. Next: M1-D6 (Sonnet 5.6, high).
- Full block: plan_archive.md § M1-D10

## M1-D6 · Four planted bugs no longer fit the code, and the phase's sweep would refuse them · **BUILD** · Sonnet 5.6, high · switch · (AFTER M1-T6)
- Status: DONE (2026-12-23 11:53) · archived by M1-TC1, 2026-12-27
- Handoff (one line): no-grav-work, capture-paint-ignored and capture-zoom-ignored re-cut, same bug each; only paint's removed line differs (the call now passes a share, 1.0). state-renorm-skip was M1-D7's.
- Full block: plan_archive.md § M1-D6

## M1-D11 · The massive star's age jumps 13.8 times its usual pace in the main sequence, and `age` is red with no plant · **BUILD** · Opus 5.6, high · switch · (AFTER M1-D6; filed by M1-TR1a)
- Status: DONE (2026-12-23 16:22, started 16:04) · archived by M1-TC1, 2026-12-27
- Handoff (one line): The clock is right and nothing leaps; the age check misreads a slowdown. After the paint's helium flash the hot core burns hydrogen fast, then slows smoothly as it cools. Under 28 K the burning stops and the clock pauses, which ended the visit: its median came from 19 increments of the slowdown, and an ordinary one read 13.8 x. At step 7440 the fall of X_H,c is within what the reactions could spend, and the clock from before M0-D256 gives the same pace.
- Full block: plan_archive.md § M1-D11

## M1-D12 · The age check splits one visit in two when the clock pauses, and calls an ordinary slowdown a jump · **BUILD** · Sonnet 5.6, high · switch · (AFTER M1-D11; filed by M1-D11)
- Status: DONE (2026-12-23 18:02) · archived by M1-TC1, 2026-12-27
- Handoff (one line): A pause of the clock (other stages banked, no age gained, same object) no longer ends a visit in the age check; four hand-made cases; plant age-pause-cuts-visit; testing.md's age row now says four cases.
- Full block: plan_archive.md § M1-D12

## M1-TR1a · The sweep made short, 1 of 2 — `conservation` and `age` · **BUILD** · Sonnet 5.6, high · switch · (AFTER M1-D6)
- Status: DONE (2026-12-24 10:01) · archived by M1-TC1, 2026-12-27
- Handoff (one line): Each plant of `conservation` (5) and `age` (4) has a short `cmd`, the whole runs unchanged; 9/9 RED on the check each names, both clean copies GO (lead's runs, 2026-12-23, linux-pc, RTX 5090).
- Full block: plan_archive.md § M1-TR1a

## M1-D13 · A harness edit throws away every pass, so hours of green runs are run again · **BUILD** · Opus 5.6, high · switch · (AFTER M1-TR1a; filed by M1-TR1b)
- Status: DONE (2026-12-24 14:59) · archived by M1-TC1, 2026-12-27
- Handoff (one line): `verify.py carry --from <passes.json> --task <ID>` keeps passes and red arms past an edit to verify.py, tests/gpu.sh or tests/cargo.sh (declared in verify.json, `harness`), nothing run, about 15 s. Any other file or the entry moved: not carried, named.
- Full block: plan_archive.md § M1-D13

## M1-D14 · A planted-bug check first re-runs its whole group in a copy, though the group just passed · **BUILD** · Opus 5.6, high · switch · (AFTER M1-D13; filed by M1-TR1b)
- Status: DONE (2026-12-24 15:07) · archived by M1-TC1, 2026-12-27
- Handoff (one line): Where the whole group's pass stands on these bytes, `--redarm` arms the plants only, copy record or not. Each arm's fresh copy is compared byte for byte with the files that pass is keyed on; one missing or different is NO-GO naming it. No standing pass, `--with-clean` and `outside` scopes: as before.
- Full block: plan_archive.md § M1-D14

## M1-D15 · Tests in scratch copies wait for each other: the shared build lock is held while they run · **BUILD** · Opus 5.6, high · switch · (AFTER M1-D14; filed by M1-TR1b)
- Status: DONE (2026-12-24 15:22) · archived by M1-TC1, 2026-12-27
- Handoff (one line): In a scratch copy the build lock now covers the build only: tests/cargo.sh copies the test binary into the copy's own build/target/redarm-tests/ under the lock, frees it, then runs that copy. Same cargo line and flags; gpu.sh, cpu.sh and the real tree's path unchanged.
- Full block: plan_archive.md § M1-D15

## M1-D16 · Planted-bug checks run one at a time, and the sweep takes one group after another · **BUILD** · Opus 5.6, high · switch · (AFTER M1-D15; filed by M1-TR1b)
- Status: DONE (2026-12-24 15:55) · archived by M1-TC1, 2026-12-27
- Handoff (one line): The sweep (`--redarm --moved`) now runs groups side by side within one limit of 8 slots, longest first, then the clock-graded ones and those that declare nothing, each alone. `arms_at_once` is 4 on 53 GPU groups, 8 on 27 CPU groups, 2 on held_core and sun_burn, still 1 on 8 clock-graded groups and build.
- Full block: plan_archive.md § M1-D16

## M1-D19 · The GPU and its CPU twin disagree on the cold disk's energy since 21 December · **BUILD** · Opus 5.6, high · switch · (AFTER M1-D16; filed by M1-D16)
- Status: DONE (2026-12-24 16:25, started 16:07) · archived by M1-TC1, 2026-12-27
- Handoff (one line): The GPU and its twin agree on the cold disk: E 6.0e-5 against 1e-3 (was 2.9e-3). Cause: M0-D286 shares a face's cost by heat above the floor, which at the floor is rounding, in the rim first. Not a port error.
- Full block: plan_archive.md § M1-D19

## M1-D20 · The one-step frames of a collapse last 19 steps where a test cuts at 20, red since 21 December · **BUILD** · Opus 5.6, high · switch · (AFTER M1-D19; filed by M1-D19)
- Status: DONE (2026-12-24 16:49, started 16:27) · archived by M1-TC1, 2026-12-27
- Handoff (one line): The one-step case passes again: only the test's scene moved, no law or shader, and every assertion stands. Cause: M0-D281's cap on the iron breakup's heat, taken out alone in a scratch copy, makes the old scene pass.
- Full block: plan_archive.md § M1-D20

## M1-D17 · `touch`, `fit` and `squeeze` run their tests one after another inside a group · **BUILD** · Sonnet 5.6, high · switch · (AFTER M1-D16; filed by M1-TR1b)
- Status: DONE (2026-12-24 17:33) · archived by M1-TC1, 2026-12-27
- Handoff (one line): touch, fit and squeeze now run their tests side by side (4 at most, tests/gpu.sh); other modules stay at 1; commands, manifest and counts unchanged. None kept at 1: folders are per life; the engine's one-per-process output capture and heat-warning count are shared but none of the three grades them (some heat warnings may print).
- Full block: plan_archive.md § M1-D17

## M1-TR1b · The sweep made short, 2 of 2 — `touch`, `fit`, `squeeze`, `endings` and `stages` · **BUILD** · Sonnet 5.6, high · switch · (AFTER M1-TR1a)
- Status: DONE (2026-12-24 23:17) · archived by M1-TC1, 2026-12-27
- Handoff (one line): Each of the six plants runs on a short run and is RED on its own check; the whole runs are unchanged (linux-pc, RTX 5090). No plant stays on a whole scope.
- Full block: plan_archive.md § M1-TR1b

## M1-D18 · A step costs about 35 ms inside the tests and 2.7 ms in the engine alone · **BUILD** · Opus 5.6, high · switch · (AFTER M1-TR1b; filed by M1-TR1b)
- Status: DONE (2026-12-24 23:36, started 23:22) · archived by M1-TC1, 2026-12-27
- Handoff (one line): A test step is slow because of the ledger's read-back, not the observers: after every frame `take_booked` copies 30 whole-world planes (77 MB) off the card and adds them up on the processor, 93 to 220 ms.
- Full block: plan_archive.md § M1-D18

## M1-TV1 · UI/UX pass — the star panel, the edge and the tools · **BUILD** · Sonnet 5.6, high · switch · (AFTER M1-TR1b)
- Status: DONE (2026-12-25 00:11) · archived by M1-TC1, 2026-12-27
- Handoff (one line): 60 captures in images/tv1/ (git-ignored), each with a verdict in tasks/M1-TV1.md · remarks: an Opus agent (high) in the lead's place, at the lead's word, verbatim with the triage in reports/review1.md · scripts in tasks/M1-TV1_probe/
- Full block: plan_archive.md § M1-TV1

## M1-D22 · A painted stroke is named and aged differently from run to run: a protostar 10 million years old, or «Gas cloud» for good · **BUILD** · Opus 5.6, high · switch · (AFTER M1-TV1; filed by M1-TV1)
- Status: DONE (2026-12-25 03:35) · archived by M1-TC1, 2026-12-27
- Handoff (one line): A painted stroke reads «Gas cloud», 1.00 million years at most, until it has been still for 10 t.u., then «Failed star» (the lead: «Gas cloud» until at rest; the age line keeps «Age stands still until the next stage»). Cause: a stroke's first three results fall under the «at rest» bar by chance and the tracker never steps back; with no light they read protostar. ui/right.rs alone now names from what the gas reads each frame; stages.rs untouched, no ⏱ scope can move.
- Full block: plan_archive.md § M1-D22

## M1-D23 · The massive star's iron core still says it may end as a white dwarf · **BUILD** · Opus 5.6, high · switch · (AFTER M1-D22; filed by M1-TV1)
- Status: DONE (2026-12-25 04:02) · archived by M1-TC1, 2026-12-27
- Handoff (one line): The lead, asked first (Q11): «Name the explosion alone». At iron_core the «Fate» line names one fate, the supernova from √(m_ch · m_up) = 4,484 sb up, else the white dwarf; core_collapse reads as the supernova stage. Contract §0.2, §0.3, §1.7, G-FATE. Seen in the real app at 9.11 Suns (images/M1-D23.fate.png), the iron core painted, not the Massive's own (12 min, not replayed). Wider than filed, same line: a cloud of 1.25 M_up is 5.39 Suns at its iron core and read «white dwarf» alone before exploding (replay in two windows, 9 min 55 s and the rest; the first call refused, exit 4). The cut is my choice inside a measured gap, 3,736 to 4,969 sb; NOT PROVEN for clouds nearer M_up or heavily edited stars. Kept: the supernova / black hole close call at the iron core. Plants: ending-iron-close-call, ending-collapse-names-mass, star-iron-close-call new; ending-band-swap and ending-remnant-names-mass re-cut; ending red-armed whole, ui_star too save two plants the harness vouched for (red at M1-T2). Left to the V: the complete loop. Model claude-opus-5-6, level high. Detail: tasks/M1-D23.md. Next: M1-D24
- Full block: plan_archive.md § M1-D23

## M1-D24 · Dropping a second star far away cools the first star's «Surface» by 800 K · **BUILD** · Opus 5.6, high · switch · (AFTER M1-D23; filed by M1-TV1)
- Status: DONE (2026-12-25 09:10, started 09:00) · archived by M1-TC1, 2026-12-27
- Handoff (one line): Not fixed here: the cause is measured, the lead ruled, and M1-D25, filed right after, builds it. Cause: by step 5,000 the star's thin halo fills the world, so all its light leaves at the world's border, and the nearest-object rule gives 46 % of it to the second cloud, which in fact takes light in. No share can meet Verify 2: all the light in the box still reads 4,588 K against 4,708 K alone. The star itself does not change: its light through a circle of 30 cells stays within 3 % (1.1 % at 300 steps). The lead (Q12): «Measure at the star». Contract: §0.2, §0.3, new §1.8, G-OUTFLOW. Deviations: Verify 1 and 2 NOT RUN, moved to M1-D25; no code, case or plant. Told to the lead with 250 K for two settled stars, the log's largest gap is 320 K. Not measured: the neutron star's «no light» (flag moved to M1-D25), flashes. Flags: M1-D21 can wake after M1-D25; M1-V1, the whole-life passes are on older engine code. Claim: strings, the one scope that reads the contract. Model claude-opus-5-6, level high. Detail: tasks/M1-D24.md. Next: M1-D25 (Opus 5.6, high)
- Full block: plan_archive.md § M1-D24

## M1-D25 · «Surface» is measured at the star, so a neighbour no longer changes it · **BUILD** · Opus 5.6, high · switch · (AFTER M1-D24; filed by M1-D24)
- Status: DONE (2026-12-25 10:25) · archived by M1-TC1, 2026-12-27
- Handoff (one line): «Surface» now reads the heat flowing out of the star itself. Beside a second star it reads 4,760 K against 4,750 K alone at 300 steps, and within 10 K at all ten points (Verify 2 and 3 pass). The neutron star that read «no light» reads 21,300 K (M1-TV1's flag, closed). L, stages, ages and summary.json keep today's light. For the lead: a collapsing cloud takes in more light than it gives, so it reads «Surface: no light» even while it is drawn white, up to its ignition (images/d25/two-other.png); that is §1.8 as ruled. Deviation: while a step is held, side.flux holds P4's push, not the last F, even in a frame that ended other steps, so the summary now says «held» and the object keeps its last outflow (one more field, a third plant). Two old plants re-cut: star-dark-as-ten-kelvin, ledger-w-start-phi. Verify 1: the scopes GO (17, 35, 29), the three new plants RED, and every other plant of the three scopes but one. The claim is NO-GO on that one: until-never-met, an M0 plant, timed out at 900 s three times; this block does not slow it (5.0 s for 3,000 steps with and without), filed as M1-D26. Not measured: how often play holds a step, flashes, the web. Model claude-opus-5-6, level high. Detail: tasks/M1-D25.md. Next: M1-D26 (Sonnet 5.6, high), then M1-D21 (Sonnet 5.6, high), its wake condition now met, before M1-V1
- Full block: plan_archive.md § M1-D25

## M1-D26 · The plant until-never-met runs a scene to 200,000 steps and times out on a loaded box · **BUILD** · Sonnet 5.6, high · switch · (AFTER M1-D25; filed by M1-D25)
- Status: DONE (2026-12-25 10:29, started 10:28) · archived by M1-TC1, 2026-12-27
- Handoff (one line): `until-never-met` has its own `cmd` (`bash tests/gpu.sh observe physics until_a_stage`) and `expected` 1; docs/agent/testing.md's `observe_run` row names the case. Time limit, patch and cases unchanged.
- Full block: plan_archive.md § M1-D26

## M1-D21 · The ledger reads 77 MB back after every frame and uses a third of it · **BUILD** · Sonnet 5.6, high · switch · (with the first block that changes crates/sr-engine; filed by M1-D18)
- Status: DONE (2026-12-25 10:44, started 10:33) · archived by M1-TC1, 2026-12-27
- Handoff (one line): `take_booked` takes a `BookedReader` (group list + one kept staging buffer) and reads only what a pass of the run writes; tool groups and edit_potential only with P0's edits (writers: tasks/M1-D21.md). `ledger` 8 → 9, plant `ledger-booked-held-unread` RED.
- Full block: plan_archive.md § M1-D21

## M1-D28 · `watch_only` refuses `m_ch_sb`, which the contract lets the step compute · **BUILD** · Sonnet 5.6, medium · switch · (AFTER M1-TV1; filed by M1-V1)
- Status: DONE (2026-12-25 16:21) · archived by M1-TC1, 2026-12-27
- Handoff (one line): `watch_only` GO (1 passed): `m_ch_sb` exempt by [M0-D273]; third plant `calibration-key-in-step` (`m_up_sb`), redarm 3 plants 3 red; on linux-pc.
- Full block: plan_archive.md § M1-D28

## M1-D30 · `sun_burn` does not see hydrogen burning twice as fast: the `burn-runaway` plant is GREEN · **BUILD** · Opus 5.6, high · switch · (AFTER M1-D28; filed by M1-D29)
- Status: DONE (2026-12-25 20:03, started 19:39) · archived by M1-TC1, 2026-12-27
- Handoff (one line): `burn-runaway` is now a_h_burn 5e-3 (ten times the shipped rate) with its physics_hash ab6ae793…; the scope's desc, testing.md's row and sunburn.rs's header name it and say twice the rate passes; no bound moved. Verify 1 GO: 2 plants, 2 red, each on the three star tests' own assertions (burn-runaway: «the bound gas holds 0.8247 of the preset's mass at step 3000 (< 0.95)»; stall-constants: «X_H,c fell 0.00000 from step 3000 to 4000, under 0.001: no steady burn»); Verify 2: 0. It burns: the flash releases 5.3 times the clean run's nuclear energy by step 3,000, then the star is too cool to burn. 2e-3 (4 times) is red too, by thin margins, so not taken. Not acted on: sun_burn cannot see a rate up to twice the shipped one (a most on X_H,c's fall is a new bound, the lead's word); which change since M0-D50 calmed 1e-3 is not measured. Next teammate, M1-D29: its Verify 1 needs --with-clean. Ran on claude-opus-5-6, high. Detail: tasks/M1-D30.md. Next: M1-D29 (Opus 5.6, high)
- Full block: plan_archive_2.md § M1-D30

## M1-D29 · `sun_burn`'s two plants are stopped by the calibration guard before anything burns · **BUILD** · Opus 5.6, high · switch · (AFTER M1-D28; filed by M1-V1)
- Status: DONE (2026-12-25 20:37, started 20:33) · archived by M1-TC1, 2026-12-27
- Handoff (one line): `sun_burn` now catches a wrong burn rate for the right reason: both plants carry their assets' physics_hash, run their 5,000 steps, and fail the three star tests. No bound moved, no file edited in this try but the plan and tasks/M1-D29.md.
- Full block: plan_archive_2.md § M1-D29

## M1-D31 · The Massive's silicon burning outlasts its oxygen burning: `squeeze` is red · **BUILD** · Opus 5.6, high · switch · (AFTER M1-D29; filed by M1-V1)
- Status: DONE (2026-12-26 08:02, started 07:40) · archived by M1-TC1, 2026-12-27
- Handoff (one line): The silicon burning is fine; the test timed the wrong thing. Of the 12.836 t.u. shown as silicon, the centre burns silicon for 3.877 and leaked hydrogen for 8.959, in a nearly all-iron core; the parts add up exactly. The label cannot step back (M0-D227), so it stays on silicon.
- Full block: plan_archive_2.md § M1-D31

## M1-D32 · The touched Massive's age reads one step at 10.05 × its visit's median, over the 10 ×: `age` is red · **BUILD** · Opus 5.6, high · switch · (AFTER M1-D31; filed by M1-V1)
- Status: DONE (2026-12-26 12:44, started 12:00) · archived by M1-TC1, 2026-12-27
- Handoff (one line): Not a leap: the clock is right. Step 22,210 (10.05 ×, reproduced, the life's only reading over 10 ×) is leaked hydrogen burning out; its long trickle pulls the visit's median down. It adds 9,904 years, 0.063 % of the age.
- Full block: plan_archive_2.md § M1-D32

## M1-T9 · A button in the web game goes back to the main Tykun Games page · **BUILD** · Sonnet 5.6, high · switch · (AFTER M1-D32)
- Status: DONE (2026-12-26 13:18) · archived by M1-TC1, 2026-12-27
- Handoff (one line): «All the games» opens the web bar and goes to `/`: over matter it asks (Cancel keeps the star), an empty world leaves at once; the no-WebGPU page has the link; contract Q15–Q17, §3.1, §4.3, G-HOME.
- Full block: plan_archive_2.md § M1-T9

## M1-V1 · Validation — Phase 1, and what M0 left owed · **CHECK** · Opus 5.6, xhigh · switch · (AFTER M1-TV1)
- Status: DONE (2026-12-27 02:55) · archived by M1-TC1, 2026-12-27
- Handoff (one line): linux-pc; model=claude-opus-5-6 level=xhigh (rung_record now, the heading's rung). Verdict DEFECTS(5), four fixed, M1-D27 left (text, blocks nothing): Phase 1 can close; reports/v1.md.
- Full block: plan_archive_2.md § M1-V1

## M1-D27 · Six lines of the docs and the contract say what Phase 1 made untrue · **BUILD** · Sonnet 5.6, medium · switch · (AFTER M1-V1; filed by M1-V1)
- Status: DONE (2026-12-27 04:40, started 04:39) · archived by M1-TC1, 2026-12-27
- Handoff (one line): Docs and contract match Phase 1: testing.md rows web 7, ui_topbar 18, ui_tools 28, ledger 9, new cases and plants described from their code; running.md, readouts.md, m1_contrat.md §2 and, from the flags, §3.1 and physics.md's a_h_burn row. rows.py 0 off, Verify 2 and 3 pass (linux-pc). §3.1 (srHome/srLeave/srStay not gated on ready) is NOT PROVEN (source only). No file under crates/, assets/ or web/ touched. Claim: strings + plan_lint. model=claude-sonnet-5-6 level=medium. Next: M1-TC1 (Sonnet 5.6, medium).
- Full block: plan_archive_2.md § M1-D27

## M1-TC1 · Compaction — 45 DONE blocks at Phase 1's close · **MOVE** · Sonnet 5.6, medium · switch · (AFTER M1-D27; filed by M1-V1)
- Status: DONE (2026-12-27 06:58, started 06:57)
- Carried flags: [M1-V1, 2026-12-26] [2026-12-26] your title and Deliver count 45 DONE blocks; there are 51 today, M1-D31, M1-D32 and M1-T9 among them, then M1-V1 and M1-D27 · [M1-V1, 2026-12-26] the lead, 2026-12-26: the Phase 1 commit gate is no longer handed at your close. M1-T10, right after you, checks the build, then asks for the commit and push: your Next: names M1-T10 (Sonnet 5.6, medium), and it stays whole, being TODO · [M1-V1, 2026-12-26] M1-V1 is open again for one thing, the Sun-like's life in the browser (up to 20 h): do not wait for it; still IN PROGRESS at your turn, it stays whole and is stubbed later
- Read: this file (rules + this task) + milestones/m0/plan_archive*.md as the shape to keep
- Deliver: `plan.py stub` over every DONE block of Phases 0 and 1 (45, and M1-V1 and M1-D27 once DONE, but not M1-D3, which is DEFERRED and stays whole) → Verify 1 · the Pipeline state back to a register of pointers → Verify 1 · Repo facts de-duplicated, every moved line diffed byte for byte, counts reported, `plan.py header` before and after in the handoff → none — read by M1-TG1
- Verify: 1. `python3 tools/pb/plan.py lint --plan milestones/m1/m1_implementation_plan.md` · Pass: GO, no «stub it» warning, the header within budget · Fail: NO-GO, a TODO block touched, a rule reworded or a fact dropped
- Adversarial: a flag carried by a stubbed block that a later block still needs. Grep each open block's `Carried flags:` for the ids before stubbing.
- Handoff: 53 DONE blocks of Phases 0 and 1 stubbed (51 plus M1-V1 and M1-D27): 832 lines verified byte for byte by the tool, into plan_archive.md (46) and plan_archive_2.md (7); against a copy taken before, no open block's text changed by the stubs. M1-TB's gate line stays under its stub. Plan 1227 → 607 lines, header 204/600 → 204/600, lint GO with 0 warnings (linux-pc). Flagged M1-T7 and M1-T10: handoffs are now in the archives. Repo facts: no duplicate found, 0 lines moved; its «pushed through e5280005» is stale (a MOVE does not reword; M1-TZ re-measures). D register unchanged (M1-D3). model=claude-sonnet-5-6 level=medium. Next: M1-T10 (Sonnet 5.6, medium).

## M1-T10 · Phase 1 is fit to go live — the commit and the push asked of you, then the ready line, then the word for the Tykun Games site · **BUILD** · Sonnet 5.6, medium · switch · (AFTER M1-TC1)
- Status: DONE (2026-12-27 07:04)
- Sizing: E
- Ask (verbatim): the lead, 2026-12-26, asked whether the web build of that day goes to the site: « yes, tell TC1 to tell me to commit and push and ill notify tykun_games » · then: « wait, maybe you just write a task for that after TC1, so were safe, look at how tykun_machines in ../does his go live tasks » · « also look at singularity maybe its a better fit »
- Carried flags: [M1-V1, 2026-12-26] the word « ready » is given (Ask): never asked again · the shape is tykun_singularity's M1-T172, a small go-live task of its own per phase, with one difference: the site's pattern (`../tykun_games/tools/site_review.py:184`, read 2026-12-26) takes one plain commit hash and refuses the `hash+hash` tree ids singularity writes, so here the push comes first and the line names the pushed commit · our only ready line so far (`milestones.md`, 2026-12-21, a35ba1cd) is indented and wraps: the site reads none; it stays as history · the build is the one M1-T9's `web` run made on 2026-12-26 at 13:07 and M1-V1's loop read, GO 102 of 102; `web/dist` is git-ignored, so it exists on linux-pc alone · the browser lives (tmux `m1v1-lives`) play from `web/dist` and write under `milestones/m1/logs/` every 5 s: never rebuild it while they run; paths left uncommitted under `milestones/` hold nothing up, the site names the checkout dirty and reads it · [M1-V1, 2026-12-26] the lives were stopped after the Giant on the lead's word, for a reboot; M1-V1's re-run plays the Sun-like alone, in the same tmux m1v1-lives, from web/dist: do not wait for it, and never rebuild web/dist while it runs. Your message to the site says which lives have ended (reports/web_life.md) · [M1-V1, 2026-12-26] on the lead's word, 2026-12-26 evening, an agent committed and pushed Phase 1's work before a reboot, ahead of M1-D27 and M1-TC1: your first commit then carries those two blocks' changes, and the gate line under you still stands. That push is not the web build's hand-over: no ready line was written · [M1-TC1, 2026-12-27] the handoffs you re-read for each point of the ready line are stubbed: full text in milestones/m1/plan_archive.md (M1-T1 to T4, D1, D2, D9, D10, D25) and plan_archive_2.md (M1-T9)
- Read: this file (rules + this task: R20) + reports/v1.md § Verdict and § Owed + reports/web_life.md § The lives to their endings, after M1-D10 + milestones.md, its entries from 2026-12-21 on + the Pipeline state's open-D line
- Deliver: the build checked, not rebuilt: the graded bytes, no source newer → Verify 1 · scope `web` GO on them → Verify 2 · the open-D register read, no open D or BLOCKED block naming the web build, quoted in the handoff → none — a read · the lead asked for the Phase 1 commit and push, the gate line under this block handed whole in one fence, with the count of changed paths, any file over 10 MB, and « 0 arms owed » from M1-V1, then waited for, `Status: IN PROGRESS (awaiting: the Phase 1 commit and push)` if the turn must end → Verify 3 · `milestones.md` (edit): one entry that Phase 1 is closed, then the ready line, unwrapped, at the very start of a line, in R20's form and led by « - »: folder `web/dist`, the pushed commit's plain hash, the day, then what a player sees changed since a35ba1cd, in one clause without a backtick, « < », « > » or « … », each point re-read in its block's handoff first: the « All the games » button (M1-T9), Heat and Cool a quarter as strong (M1-T4), painting from and past the edge (M1-T1), steadier « Surface », « Mass », « Core » and age (M1-T2, M1-D25, M1-D1, M1-D2, M1-T3), the page keeping its pace as it runs (M1-D9, M1-D10) → Verify 4 · tasks/M1-T10.md: a message the lead can paste to ../tykun_games: the commit, the folder and its three sha256, what changed, what is not proven (the browser lives still owed, the frame rate), what is known (the world cropped at 1280 × 800, v1.md O4), and the request to say when the build is staged → none — the lead sends it · M1-TG1 flagged: `web/dist` is not rebuilt until the site has staged it, or the lead says otherwise → none — a flag · this block closed, then the second commit handed with the message, both in the last reply: `git add -A && git commit -m "Web build ready: Phase 1, for ../tykun_games" && git push` → none — the lead's
- Verify:
  1. `find crates assets web scenes Cargo.toml Cargo.lock rust-toolchain.toml -type f -newer web/dist/sandbox-reactions_bg.wasm -not -path 'web/dist/*' -not -path '*/node_modules/*'; sha256sum web/dist/*` · Pass: no path listed; `index.html` e6f841babf79…, `sandbox-reactions_bg.wasm` 04f1ce70da3d…, `sandbox-reactions.js` bd4f8e0cb396… · Fail: a source newer than the build, or another hash: see Refusal
  2. `python3 tools/pb/verify.py web --task M1-T10` (a second when nothing moved: it reads the pass and builds nothing) · Pass: GO, 7 cases · Fail: NO-GO
  3. `git status -sb | head -1 && git log -1 --format='%h %s' && git status --porcelain | grep -v ' milestones/' ; true` · Pass: `main...origin/main` with no « ahead », the Phase 1 commit on top, no path outside `milestones/` · Fail: « ahead », or a path outside `milestones/` left uncommitted
  4. `python3 -c "import re,sys,datetime as d,subprocess as s;R=re.compile(r'^(?:- )?Web build ready: web/dist · ([0-9a-f]{7,40}) · (20\d\d-\d\d-\d\d) · [^<>…\x60]*[^<>…\x60\s][^<>…\x60]*$');L=[m for m in map(R.match,open('milestones.md',encoding='utf-8').read().splitlines()) if m];t=L[-1][1] if L else 'none';g=lambda *a:s.run(['git','--no-optional-locks',*a],capture_output=True).returncode==0;ok=bool(L) and L[-1][2]==d.date.today().isoformat() and g('merge-base','--is-ancestor',t,'origin/main') and g('diff','--quiet',t,'--','crates','assets','web','scenes','Cargo.toml','Cargo.lock','rust-toolchain.toml');print('ready lines the site can read:',len(L),'- commit:',t);print('=== GO ===' if ok else '=== NO-GO: no line dated today on a pushed commit that holds these sources ===');sys.exit(not ok)"` · Pass: GO, one line · Fail: NO-GO
- Refusal: a source moved after the build (M1-D27 or M1-TC1 touched one) → no line and no commit asked; wait for the browser lives to end, run `verify.py web --force --task M1-T10`, record the new hashes, and send the moved scopes back to a V if a file under `crates/` or `assets/` is among them. An open D that names the web build → no line; the lead is told which.
- Adversarial: a line that names a commit without the graded sources. The hash is read from `git log` after the push, never typed from memory, and Verify 4 compares that commit's sources with the disk.
- Handoff: Phase 1 closed: committed and pushed as f40c6230 on the lead's word, the ready line in milestones.md (Verify 1 to 4 GO, linux-pc; web 7/0, M1-T9's pass reused).
  Deviations: the line leaves out «Core» (M1-D2 changed no code; its cure is Phase 2's); a co-author trailer added to the gate line's message.
  Open-D: M1-D3 only, DEFERRED, not about the web build.
  Lead owes: the second commit, and the message of tasks/M1-T10.md to ../tykun_games. web/dist is not rebuilt until staged (M1-TG1 flagged).
  model=claude-sonnet-5-6 level=medium. Next: M1-TG1 (Opus 5.6, xhigh).

> **Commit gate (lead) — Phase 1:** `git add -A && git commit -m "M1 Phase 1: the walks' flaws fixed, spin and the black hole decided" && git push`

# Phase 2 — spin that can be given, seen and counted (only on M1-TJ1's go)
Ordering note (E8 — M1-D3; M1-TG1, 2026-12-27, the lead: «After the picture (Recommended)»): M1-D3, here since 2026-12-22, moved on to Phase 3 by
`plan.py move`, under M1-D33, the cores that conduct. Phase 2 holds what the picture needs, and the warning line.
Ordering note (E8 — M1-T12a, M1-T12b, M1-T15c; M1-TB2, 2026-12-27, the lead: «Swallowed count + web (Recommended)»): what a hole swallows and the
web page's `spin=on`, not needed for the picture, wait in Phase 3 after M1-D3. Until then the count of turning motion has a gap once a hole forms.

## M1-TG1 · Task generation — Phase 2: spin · **PLAN** · Opus 5.6, xhigh · switch · (AFTER the Phase 1 commit gate)
- Status: DONE (2026-12-27 10:25, started 07:51)
- Carried flags: · [M0-TB] two near-ceiling blocks of M0's first plan kept a part that had its own check, and two tuning blocks kept checks that needed the recalibration their own tuning forced: cut one notch smaller than the ceiling (milestones/m0/reports/size_pass.md §4) · [M0-R14] the order: the angular momentum ledger, spin at the drop, a Stir tool, a view and a readout that show it — off by default, the presets' endings and calibration untouched · [M1-TB, 2026-12-22] M1-TB found three blocks to cut in Phase 1 (R1, T5, TR1), each with two subjects or two kinds of file, and one order fault: M1-T2 needed a string only M1-T3 makes legal. Before you file, ask of every block: does it use a string, a scope or an attribute that a later block adds? And a time bar must count the healthy arm too: M1-TR1's «under 8 h» left out 11 h 30 min of them (reports/size_pass.md § Splits) · [M1-R1b, 2026-12-22] the Giant reaches a disk in play only through spin at the drop (S1) at 1 % of support, edge speed 2.17 cells/t.u.; 0.3 % leaves nothing turning. The Massive at 1 % lost its neutron star (M0-R14, not re-run), so one strength does not suit every preset (reports/spin_disk.md § Spun from the start) · [M1-TJ1, 2026-12-22] the lead's go, 2026-12-22: «Go, picture first (Recommended)» (reports/stop_or_go.md). Phase 2 holds what the picture needs: the count of turning motion (S4), then spin at the drop (S1). The Stir tool (S2) and the view that shows motion (S3) go behind Phase 3's window and friction, if days are left. This replaces the order in M0-R14's flag above. About 21 tasks to the picture, 5 days at M0's pace since 5 November (4.0 a day, not the 7.2 of R25's basis), 8 to 10 at its slowest: count against 4.0. The look is C, a tilted window. S4's cost is not measured, and +2 % is only 0.05 ms on the RTX 5090: book it only where something spins · [M1-D2, 2026-12-22] the core's saw-tooth (tasks/M1-D2.md): the lead, 2026-12-22, «Fix it in Phase 2 (Recommended)» — degenerate matter conducts heat (an opacity from a cited source, R8; the experiment's patch is in tasks/M1-D2_probe/). Tried: the big release gone, x2.5 per 100 steps against x1,000,000, the collapse's swing stays (x35), steps +13 %. My question said Phase 2 changes the physics anyway; M0-R14's flag above says spin leaves endings and calibration untouched, so the lives' check and a possible recalibration (hours) are this fix's own cost: tell the lead before filing it · [M1-D3, 2026-12-22] the neutron star's dark cell joins the block for the cores that conduct (lead, 2026-12-22, «Move to Phase 2»): try 2 of tasks/M1-D3.md (entropy repaid, twin only) together with conduction, the presets' lives checked once for both. Its Done when counts dense cells only (Σ ≥ 20 within three cells of the centre, 5,000 K). Hard starts and the prototype: tasks/M1-D3.md § Where to start in Phase 2. Neither cure works alone; together not measured · [M1-D3, 2026-12-22] M1-D3 now sits right after this block: file the block for the cores that conduct above it, then set M1-D3 to TODO (the ordering note under Phase 2) · [M1-D18, 2026-12-24] M1-D21 (the ledger's read-back, 6 to 14 ms of every test step) sleeps until a block changes crates/sr-engine: place it just before or after your first one, the count of turning motion, which adds booked terms to the same function (tasks/M1-D18.md) · [M1-TV1, 2026-12-25] the neutron star's «Core» still swings in the window at step 33,200 (91 M, 169 M, 404 M, 1.05 billion K at steps 29,300 to 33,200, images/tv1/late*-world.png); M1-D2's handoff, from a headless run, had it stop at 26,300 · [M1-T10, 2026-12-27] web/dist is ../tykun_games's until it is staged (ready line f40c6230, 2026-12-27): do not rebuild it, a web scope that builds included, until the site has staged it or the lead says otherwise · [M1-T10, 2026-12-27] the lead, 2026-12-27: «It's online now» — the build of f40c6230 is live on the site, so the hold on rebuilding web/dist is over
- Read: this file (rules + Phases 1 to 3) + m1_rules.md § R25 + reports/{stop_or_go,spin_disk,size_pass}.md
- Deliver: first act, R25's end date written: this block's start day plus 10 → Verify 2 · PLAYBOOK §2.2's TG for Phase 2 alone: its contract clauses in m1_contrat.md, its blocks sized to §2.1, its TV, and a closing V that reads R25's four limits on the real build before its sweep → Verify 1 · every block's `Read:` names m1_rules.md § R25, and the first BUILD block keeps the base binary → Verify 3 · the blocks of Phases 2 and 3 counted against the days left, and where they do not fit the lead is told before anything is built → none — the lead's word
- Verify: 1. `python3 tools/pb/plan.py lint --plan milestones/m1/m1_implementation_plan.md` · Pass: GO · Fail: NO-GO.
  2. `grep -cE "^- \*\*End date:\*\* 20[0-9]{2}-[0-9]{2}-[0-9]{2}" milestones/m1/m1_rules.md` · Pass: 1, ten days after this block's start stamp · Fail: 0, or another date.
  3. `sed -n '/^# Phase 2 /,/^# Phase 3 /p' milestones/m1/m1_implementation_plan.md | grep -E "^- Read:" | grep -vc "R25"` · Pass: 0 · Fail: any block that does not read R25
- Adversarial: spin that changes a preset's ending without the player asking for it.
- Handoff: Phase 2 is planned and nothing is built. End date written: 2027-01-06. Filed: M1-TB2, M1-T11 to M1-T16 (T15 cut in two), M1-TV2, M1-V3; clauses §1.9, §1.10, §2.1, §3.4 and four gates in m1_contrat.md; detail in tasks/M1-TG1.md.
  The lead, 2026-12-27: «One tick box», «Add a warning line», «After the picture» (all «(Recommended)»). So M1-D3 moved to Phase 3 under M1-D33 (new, the cores that conduct), its price told to the lead first, as M1-D2 asked.
  The days: 39 tasks to the picture, 9.8 days of the 10 at M0's 4.0 a day, 3.5 at Phase 1's 11. Nothing to spare at the slow pace; Phases 2 and 3 whole, about 61 tasks, do not fit, but only the picture counts against the date.
  Readings taken, cheap to reverse (m1_contrat.md §0.5): clockwise on the screen; the box stays as left; the «Fate» mark is given at the drop; the tools' share of the count waits for the Stir tool. G-TURN's 0.5 % is UNVERIFIED.
  Deviations: block texts and ordering notes by the edit tool (plan.py has no such call); a TB counter added to the register. M1-D21, flagged to me, was already done on 2026-12-25.
  Verify 1 to 3 [ALREADY RUN — PASS (lint GO, 180 checks; end date 1; blocks without R25 0) on linux-pc]; strings 3/0 after the contract edit. No GPU run, no game code changed, not committed.
  model=claude-opus-5-6 level=xhigh. Next: M1-TB2 (Opus 5.6, xhigh).

## M1-TB2 · Task-size and rating re-run — Phase 2's blocks and the cores that conduct · **PLAN** · Opus 5.6, xhigh · switch · (AFTER M1-TG1)
- Status: DONE (2026-12-27 12:13, started 10:55)
- Read: this file (rules + Phases 2 and 3) + m1_rules.md § R25 + PLAYBOOK.md §0 (the rubric) and §2.1 (TB) + reports/size_pass.md + tasks/M1-TG1.md § The size table
- Deliver: PLAYBOOK §2.1 step 2 over M1-T11 to M1-V3 and M1-D33, the re-run that filing three blocks or more fires: every path of a `Deliver:` or `Files:` checked on the disk, or marked new, and counted, the splits applied, each block rated by the rubric with its reason named, and no plant, string or scope used before the block that adds it → Verify 1 (the edits) · the table in tasks/M1-TB2.md → none — the record M1-TG2 reads
- Verify: 1. `python3 tools/pb/plan.py lint --plan milestones/m1/m1_implementation_plan.md` · Pass: GO · Fail: NO-GO
- Adversarial: a split is one more task out of the days R25 leaves. Split only where a test of §2.1 fails, and name the test.
- Handoff: Phase 2's blocks and M1-D33 are sized and rated again; nothing is built. Three were too big and are cut, on the lead's «Cut all three (Recommended)»: M1-T11 → T11a, T11b · M1-T12 → T12a, T12b · M1-T15b → T15b, T15c. On «Swallowed count + web (Recommended)», T12a, T12b and T15c stand in Phase 3, after M1-D3. Verify 1: `plan.py lint` GO, 0 failed [ALREADY RUN — PASS on linux-pc].
  Days to the picture: 36 tasks, 9.0 at 4 a day, against M1-TG1's 39 and 9.8. The date stays 2027-01-06.
  Ratings changed: M1-T13 → Opus 5.6, high (a schema) · M1-D3 → Opus 5.6, xhigh (two tries short). New blocks and reasons: tasks/M1-TB2.md. Contract: block names, G-TURN's third plant, and one line in §2.1: until M1-T12b the turning invariant jumps once a hole forms.
  Deviation: one of my own flags (M1-D33's) held a wrong fact, corrected with a one-line script and not the edit tool.
  Not acted on: M1-TC1 and M1-T10 are not stubs yet (two lint warnings), the next compaction's work. NOT PROVEN (source only): sizes are estimates, no build or graphics card run.
  Next teammate: M1-T11a builds the base binary before any edit, from a clean `crates` and `assets`; the plan edits of M1-TG1 and M1-TB2 are not committed. Ran on Opus 5.6, xhigh.
  Next: M1-T11a (Sonnet 5.6, high)

## M1-T11a · The game's own binary kept aside, and the script that reads R25's two step limits · **BUILD** · Sonnet 5.6, high · switch · (AFTER M1-TB2)
- Status: DONE (2026-12-27 14:55)
- Carried flags: [M1-TB2, 2026-12-27] cut from M1-T11 (the lead, 2026-12-27: «Cut all three (Recommended)»). Today both binaries are the same build, so all four lines must read about 0 %: that is the script's proof on the real cards
- Read: this file (rules + this task) + m1_rules.md § R25 + tasks/M1-R1a_probe/timing.sh
- Deliver: before any edit, `~/.cargo/bin/cargo build --release --locked -p sr-app` on the clean tree, its binary copied to build/r25/base with the commit's hash in build/r25/base.txt → Verify 1 · tasks/M1-T11a_probe/r25.sh (new): R25's How, the kept binary and the tree's in turn, 3 runs each way, on both dumps and both cards, one line `r25 | <card> | <giant or sun> | base <ms> | new <ms> | <±%> | OK, OVER or NOT QUIET` each (OVER past +2 % for the Sun-like and +10 % for the Giant, NOT QUIET when the base runs, the first set aside, differ by more than 1 %), and `--judge <giant or sun> <base ms> <new ms>`, which prints the verdict alone → Verify 1, 2
- Verify: 1. `bash milestones/m1/tasks/M1-T11a_probe/r25.sh | tee milestones/m1/logs/M1-T11a.r25.log | grep -cE "^r25 \| .* \| (giant|sun) \| .* \| OK$"` · Pass: 4, each within ± 1 %, ~5 min — basis: R25's step times × 24 runs on linux-pc · Fail: fewer, or a line past ± 1 % on two equal binaries · Refusal: NOT QUIET, a card another program is using: taken again, never read as under or over.
  2. `for a in "sun 2.687 2.760" "giant 18.17 20.10" "sun 2.687 2.700"; do bash milestones/m1/tasks/M1-T11a_probe/r25.sh --judge $a; done | tr '\n' ' '` · Pass: `OVER OVER OK ` · Fail: anything else
- Adversarial: a base binary built after the first edit measures nothing. `git status --short crates assets` is empty in the log before the build.
- Handoff: Built: build/r25/base + base.txt (f08cbb0d, crates and assets clean before the build) and tasks/M1-T11a_probe/r25.sh (--judge, --card <5090|4000>).
  Verify 1 PASS (4 OK, within ±0.21 %, 315 s, RTX 5090 + Quadro RTX 4000) · Verify 2 PASS · linux-pc.
  The lead's «Warm the card first (Recommended)»: the Quadro runs the Giant unread until it settles (7 runs here); the 1 % rule unchanged. Takes 1–5, before it, failed (tasks/M1-T11a.md).
  Beyond the block: the script builds the tree's binary, checks which card ran, and reads both cards at once.
  Measured, not acted on (R25 is the lead's): the quiet rule reads the base only; a Quadro Sun line once read OK at -1.22 % on equal binaries. The warm-up has passed in one take so far.
  Ran on claude-sonnet-5-6, high.
  Next: M1-T11b (Opus 5.6, high).

## M1-T11b · Turning motion counted: the gas, the holes, the edge and the hold · **BUILD** · Opus 5.6, high · switch · (AFTER M1-T11a)
- Status: DONE (2026-12-27 18:06, started 17:32)
- Carried flags: [M1-TG1, 2026-12-27] the summary's block has 48 words and uses 47: word 47 is the free one, so its size does not change. The app reads the summary and never the ledger. tasks/M1-R1b_probe/disk.py's first lines call a positive count counter-clockwise on the screen: y runs down there (m0_contrat.md §2.12.4), so it is clockwise · [M1-TB2, 2026-12-27] a field more in the summary's `Block` stops three files outside the engine's source from compiling, because they build one by hand: crates/sr-app/src/ui/right.rs:800, crates/sr-app/src/ui/banner.rs:575, tests/gpu/observe.rs:693 (one line each, named below) · [M1-TB2, 2026-12-27] `take_booked` gives each booked term's plain sum; `escaped` and `held` need the sum with each slot's position. Return both in one struct and `Ledger::update`'s callers (src/headless.rs:1247, tests/gpu/edit.rs:700) stay as they are · [M1-TB2, 2026-12-27] no scene file can turn a cloud before M1-T13: the two cases write their start with `Dump::write` and load it with `--load-dump`, as tests/gpu/held_core.rs:1710 does · [M1-TB2, 2026-12-27] `(usual)` by the rubric's rule (3), «a schema»: summary.json's ledger records and the observers' snapshot beside a dump gain a key · [M1-T11a, 2026-12-27] r25.sh warms the Quadro before reading (the lead, 2026-12-27): a full reading takes about 5 min; NOT QUIET on an idle card: tasks/M1-T11a.md
- Read: this file (rules + this task) + m1_rules.md § R25 + m1_contrat.md §2.1 and §5's G-TURN + milestones/m0/m0_contrat.md §2.9 + crates/sr-engine/src/{ledger,summary}.rs + crates/sr-engine/shaders/summary.wgsl + M1-T11a's handoff
- Deliver: m1_contrat.md §2.1's terms `grid`, `sinks`, `escaped` and `held`, with their sum, in crates/sr-engine/shaders/summary.wgsl, src/summary.rs and src/ledger.rs, `angular` beside `momentum` in every ledger record, an older record or snapshot read as 0 → Verify 1 · two cases of a cloud turning at β 0.2 over 500 steps, one inside its world and one whose edge it leaves by (tests/gpu/ledger.rs), one case of the summary's count against the sum over the cells (tests/gpu/summary.rs) → Verify 1 · the one line the new field costs in crates/sr-app/src/ui/right.rs, crates/sr-app/src/ui/banner.rs and tests/gpu/observe.rs → Verify 1 · tests/plants/ledger-turn-no-escaped.patch (new) and tools/pb/verify.json (`ledger` expects 11, `summary` 8) → Verify 2 · R25's two step limits read on this tree → Verify 3
- Verify: 1. `python3 tools/pb/verify.py ledger summary booking ui_banner --task M1-T11b` · Pass: GO, 11, 8, 4 and 24 cases · Fail: NO-GO.
  2. `python3 tools/pb/verify.py --redarm ledger --task M1-T11b` · Pass: `ledger-turn-no-escaped` RED · Fail: GREEN.
  3. `bash milestones/m1/tasks/M1-T11a_probe/r25.sh | tee milestones/m1/logs/M1-T11b.r25.log | grep -cE "^r25 \| .* \| (giant|sun) \| .* \| OK$"` after a release build · Pass: 4, the Sun-like within +2 % and the Giant within +10 % · Fail: an OVER, and R25's stop applies · Refusal: NOT QUIET, a card another program is using: taken again, never read as under or over
- Adversarial: a count that only ever saw a still cloud: the plant must turn a turning case red.
- Handoff: summary.json's ledger records and the observers' snapshot carry `angular` {grid, sinks, escaped, held, invariant} beside `momentum`, from the summary block's word 47 and `take_booked`'s new `Booked` struct; older ones read 0. Verify 1 GO 11, 8, 4, 24 cases; Verify 2 `ledger-turn-no-escaped` RED; Verify 3 four OK on quiet cards, changes -0.33 to +0.04 % (5090 and Quadro, linux-pc). G-TURN: the invariant moves 0.03 % inside the world, 0.07 % leaving by an edge (band 0.5 %).
  Deviations: `swallowed` is not written until M1-T12b; the test cloud is T 9.2, so that it does not collapse.
  Measured, not filed: a contracting cloud (T 4) moves 0.76 %, one the edge already cuts at the start 1.8 %, both over 0.5 % but outside G-TURN's case; without gravity the cut one holds to 0.25 %, so the count is right and the scheme's own torque moves it.
  R25: three Quadro takes refused, another project's Chrome test on the card; docs/agent/readouts.md does not name `angular` yet (M1-T7). Detail: tasks/M1-T11b.md. Ran on claude-opus-5-6, high.
  Next: M1-T13 (Opus 5.6, high)

## M1-T13 · A star's cloud that turns, in a scene file and in a run without a window · **BUILD** · Opus 5.6, high · switch · (AFTER M1-T11b)
- Status: DONE (2026-12-27 19:20, started 19:11)
- Carried flags: [M1-TG1, 2026-12-27] the clause's numbers, computed: the Giant at 1 % has Ω 0.02277, an edge speed of 2.167 cells a unit of time (M1-R1b measured 2.17) and a count of 1.564 × 10⁶; the cells' own sum gives (2/5) M a² Ω within 0.05 % for all three stars (tasks/M1-TG1.md § The numbers) · [M1-TB2, 2026-12-27] `(usual)` by the rubric's rule (3), «a schema»: a scene file's `preset` object (m0_contrat.md §2.12.1) and summary.json each gain a key. The `angular` record Verify 3 reads is M1-T11b's
- Read: this file (rules + this task) + m1_rules.md § R25 + m1_contrat.md §1.9, §3.4 and §5's G-SPIN + milestones/m0/m0_contrat.md §2.10 and §2.12.1 + crates/sr-engine/src/scene.rs:260-300 and 440-697 + crates/sr-engine/src/headless.rs:125-235
- Deliver: m1_contrat.md §1.9's turning cloud and `SPIN_SHARE` in crates/sr-engine/src/scene.rs, with `"spin"` read in a `preset` object → Verify 1 · `headless --spin`, its two refusals and `"spin"` in summary.json, in src/headless.rs → Verify 1, 3 · three cases in tests/gpu/preset.rs (the turning given, β 1 against the grid's own gravity, without a spin M0 bit for bit), two in tests/gpu/scene.rs (the key read, a bad one refused by its path), and one line each in tests/gpu/multi.rs and edit.rs, which build a preset by hand → Verify 1 · tests/plants/preset-spin-double.patch and scene-spin-ignored.patch (new), and tools/pb/verify.json (`preset_cloud` expects 8, `scene` 10) → Verify 2
- Verify: 1. `python3 tools/pb/verify.py preset_cloud scene multi --task M1-T13` · Pass: GO, 8, 10 and 5 cases · Fail: NO-GO.
  2. `python3 tools/pb/verify.py --redarm preset_cloud scene --task M1-T13` · Pass: `preset-spin-double` and `scene-spin-ignored` RED · Fail: one GREEN.
  3. `build/target/release/sandbox-reactions headless --scene preset:giant --spin --steps 1 --adapter "RTX 5090" --out build/m1-t13` after a release build · Pass: the first ledger record's `angular` grid within 0.5 % of 1.564 × 10⁶ · Fail: outside, or 0
- Adversarial: spin that reaches a star nobody asked to spin. `calibrate`, `bench` and every file of scenes/ load the still cloud; a case reads that, not this sentence.
- Handoff: a preset's cloud can turn (m1_contrat.md §1.9): `"spin"` in a scene file's preset, `headless --spin` (β 0.01), `spin` in summary.json. Verify 1 GO 8, 10, 5 cases; Verify 2 `preset-spin-double` and `scene-spin-ignored` RED; Verify 3 the Giant's first `angular.grid` 1.56422 × 10⁶, 0.014 % off (RTX 5090, linux-pc). The turning is within 0.015 % of (2/5) M a² Ω for all three stars; at β 1 it balances the grid's gravity within 0.41 % (band 2 %). Without a spin, M0's bits, against fingerprints taken before the first edit.
  Readings taken: with several presets `spin` is the largest β; the observers' snapshot carries `spin` so that a continued life keeps it, a key §3.4 does not name.
  Deviations: one line in calibrate.rs and three in tests/gpu/calibrate_bisect.rs (they build `Args` by hand); a slow case of `preset_cloud` finds its peak once instead of once a cell, same assertion; Verify 2 run as two calls, the harness takes one scope each.
  Left: docs/agent pages (M1-T7); the 13 `edit` cases named `a_…` pass, the whole `edits` scope is left to the V. R25: 2026-12-27, inside the end date and the step limits. Detail: tasks/M1-T13.md. Ran on claude-opus-5-6, high.
  Next: M1-T14 (Sonnet 5.6, high)

## M1-T14 · A turning star dropped into a running game · **BUILD** · Sonnet 5.6, high · switch · (AFTER M1-T13)
- Status: DONE (2026-12-27 20:42, started 20:35)
- Carried flags: [M1-TG1, 2026-12-27] the drop's record has 24 words and words 21 to 23 are free: Ω and the centre fit there without a wider record. `deposit` in edit.wgsl adds gas at rest: the drop needs its momentum and its ½ Σ Ω² r² beside it. `edits` lists its patches one by one, so a new one goes in its `plants` and in its `paths` · [M1-T13, 2026-12-27] scene.rs: `preset_cloud` still builds its object with `spin: 0.0`; `spin_rate(mass, β)` is Ω, and `Turning` (private) gives a cell's velocity, clockwise. `Scene::with_spin(β)` makes the loaded cloud to compare the drop with. preset.rs pins the still dropped cloud's Σ and T, not the edit's own bits
- Read: this file (rules + this task) + m1_rules.md § R25 + m1_contrat.md §1.9 and §5's G-SPIN + crates/sr-engine/src/step/edit.rs:130-330 + crates/sr-engine/shaders/edit.wgsl + M1-T13's handoff
- Deliver: `Edit::drop_preset_spinning` in crates/sr-engine/src/step/edit.rs, its cloud from src/scene.rs, the gas landing with its velocity in shaders/edit.wgsl, all of its energy in `energy.tools.preset` → Verify 1 · three cases in tests/gpu/edit.rs (the dropped cloud is the loaded one, a drop on gas already moving adds mass, momentum and energy, `Edit::drop_preset` is M0's bit for bit) → Verify 1 · tests/plants/edit-spin-lost.patch (new) and tools/pb/verify.json (`edits` expects 31) → Verify 2
- Verify: 1. `python3 tools/pb/verify.py edits preset_cloud ledger --task M1-T14` · Pass: GO, 31 cases in `edits` · Fail: NO-GO.
  2. `python3 tools/pb/verify.py --redarm edits --task M1-T14` · Pass: `edit-spin-lost` RED · Fail: GREEN
- Adversarial: a star dropped half over the world's edge or onto another star. The turning is about the cloud's own centre, not the middle of what landed.
- Handoff: a running game can take a turning star: `Edit::drop_preset_spinning(preset, mass, β, cell, …)`, Ω and the cloud's centre in the drop record's words 21–23, the gas landing with its velocity (m1_contrat.md §1.9). The app does not call it yet (M1-T15a).
  Verify 1 GO: `edits` 31, `preset_cloud` 8, `ledger` 11. Verify 2: `edit-spin-lost` RED (9 RED, 3 vouched, 0 GREEN). linux-pc, RTX 5090.
  Readings: onto moving gas, momentum and energy are sums, so the difference of the two velocities becomes heat; the still drop stays M0's. The drop's turning is not in the ledger's `angular` (§2.1, the Stir block).
  `Edit::drop_preset`'s bits are pinned on the RTX 5090 and the Quadro (they differ); on any other card that one comparison prints NOT RUN.
  R25: 2026-12-27, inside the end date; steps not re-timed (the new code runs only on a step that applies a drop). Detail: tasks/M1-T14.md. Ran on claude-sonnet-5-6, high.
  Next: M1-T15a (Sonnet 5.6, high)

## M1-T15a · The box «Make it spin» above the three stars · **BUILD** · Sonnet 5.6, high · switch · (AFTER M1-T14)
- Status: DONE (2026-12-27 22:22)
- Carried flags: [M1-TG1, 2026-12-27] measured in the app's font: the note is 193 px wide at 12 px and the left panel has 220; the box's words are 74 px. The left panel does not scroll, and this adds two lines to it: M1-TV2 looks at a small window · [M1-TG1, 2026-12-27] the hold on the web build is over (the lead, 2026-12-27: «It's online now») · [M1-T14, 2026-12-27] `Edit::drop_preset_spinning` takes (preset, mass, share, cell, world, physics, elements): share before cell, `scene::SPIN_SHARE` in the game; its refusals are `drop_preset`'s
- Ask (verbatim): the lead, 2026-12-27, on how a player gives a star its spin: «One tick box (Recommended)»
- Read: this file (rules + this task) + m1_rules.md § R25 + m1_contrat.md §1.9, §4.1 and §5's G-TICK + crates/sr-app/src/ui/left.rs:300-460 and its `presets_tests` + crates/sr-app/src/desktop.rs:880-990 and 1545-1600 + crates/sr-app/tests/strings.rs
- Deliver: the box and its note by m1_contrat.md §1.9 in crates/sr-app/src/ui/left.rs, and a drop with it ticked goes through `Edit::drop_preset_spinning` in src/desktop.rs → Verify 1 · `presets.spin` and `presets.spin_note` in src/strings.rs and, in the same edit, as rows of m1_contrat.md §4.1's table → Verify 1 · two cases in `presets_tests` (off at the start with M0's drop, and ticked, then unchanged by a drop, Esc and Clear) → Verify 1 · tests/plants/preset-spin-on-at-start.patch (new) and tools/pb/verify.json (`ui_presets` expects 9) → Verify 2
- Verify: 1. `python3 tools/pb/verify.py ui_presets strings --task M1-T15a` · Pass: GO, 9 and 3 cases · Fail: NO-GO.
  2. `python3 tools/pb/verify.py --redarm ui_presets --task M1-T15a` · Pass: `preset-spin-on-at-start` RED · Fail: GREEN
- Adversarial: a preset picked with the box off, then the box ticked, then the drop. The box is read at the click that drops the star.
- Handoff: [linux-pc, model=claude-sonnet-5-6 level=high] «Make it spin» and its note sit above the three stars, off at start: `PresetCommand::Spin(on)`, `Presets::spin_share()` read by `Sim::place` at the click, now through `drop_preset_spinning`. `placed()` keeps the box (it reset the whole state). Strings and §4.1 rows in.
  ui_presets 9, strings 3 GO; `preset-spin-on-at-start` RED; `preset-no-disarm` re-cut (went stale), RED. wasm32 `cargo check` passes, its 3 warnings elsewhere.
  Not proven: the box not seen on screen (M1-TV2); `Sim::place`'s call is source only, the cases grade the share and the edit it takes; Clear keeps the box by construction (it never reaches `Presets`).
  Smoke NO-GO: headless-boot, game-xvfb, web ready; game-offscreen refused its port → M1-D34 filed.
  Next: M1-D34 (Opus 5.6, high).

## M1-D34 · `smoke` refuses `game-offscreen` on the port `game-xvfb` just left · **BUILD** · Opus 5.6, high · switch · (AFTER M1-T15a)
- Status: DONE (2026-12-28 00:14)
- Blocks: none
- Caused by: unknown
- Files: tools/pb/launch.json, opened: `game`, `game-xvfb` and `game-offscreen` all declare port 47811.
- Read: this file (rules + this task) + tools/pb/launch.json + docs/agent/running.md § the launcher's services (from line 280)
- Symptom: `python3 tools/pb/launch.py smoke --task M1-T15a` on linux-pc ends NO-GO, 3 runs of 3 on 2026-12-27: «game-offscreen: port 47811 held by a process we did not start», headless-boot, game-xvfb and web ready (logs/M1-T15a.smoke.log; M1-T4.smoke.log has the same line) · Suspected cause, not measured to the end: `game-xvfb`'s status probes leave TIME-WAIT sockets on 47811 (seen with `ss -tan` after the run, no listener) and the port probe of the next service counts them as held. launch.py was not read
- Deliver: the cause shown by one run of `game-offscreen` with the port free, then the smallest cure: a port of its own in tools/pb/launch.json with every reader of 47811 that drives it, or, if the probe is the fault, the annex's way (PLAYBOOK §15) → Verify 1
- Verify: 1. `python3 tools/pb/launch.py smoke --task M1-D34`, twice in a row · Pass: GO both times, every service ready · Fail: NO-GO.
- Adversarial: a stack someone else runs on the port must still be refused, never reused or stopped.
- Handoff: `smoke` is GO on linux-pc, twice in a row, 4 of 4 services ready. Two faults, one behind the other.
  1. The port: launch.py said « stopped » when the game's main thread ended, while its last threads held 47811 ~30 ms more. Not TIME-WAIT, measured. `stop` now waits for the last thread; the port probe is unchanged. launch.py is an annex tool: proposal M1-D34 in tools/pb/proposals.md, `asked`, for M1-V3.
  2. `game-offscreen` never got ready on Linux, port free or not: X11 calls a window outside the screen covered, and egui draws no frame for it. On Linux the service now runs without `--offscreen-window`, its private Xvfb hiding it; Windows unchanged. Override line in m1_contrat.md §0.3 (it was seen at M0-D293 and M1-T4, never filed).
  Verify 1 GO, GO. Adversarial: another process's listener on 47811 is refused and lives on. tools_selftest 13, desktop 5 GO; 11 plants, 11 RED, the new one `tools-selftest-launch-last-thread`.
  Reading taken: no port of its own, since tests/smoke.sh's lock and cases stand on 47811. Win-laptop NOT RUN (R24). Detail: tasks/M1-D34.md. Ran on model=claude-opus-5-6 level=high.
  Next: M1-T15b (Sonnet 5.6, high).

## M1-T15b · The spin box set by a capture script · **BUILD** · Sonnet 5.6, high · switch · (AFTER M1-T15a)
- Status: DONE (2026-12-28 02:30, started 02:25)
- Carried flags: [M1-TB2, 2026-12-27] the web page's half left for M1-T15c (the lead, 2026-12-27: «Cut all three (Recommended)»). The scope `capture` counts runs, not steps: a step more in its `actions` run leaves it at 3 cases, and tests/capture/check.sh counts the steps (`SR-CAPTURE DONE 24`) · [M1-T15a, 2026-12-27] the box's door is `self.sim.preset_command(left::PresetCommand::Spin(on))`, and the panel's `presets.spin.ticked` shows it; a drop leaves it ticked, so a later step's drop spins too
- Read: this file (rules + this task) + m1_rules.md § R25 + m1_contrat.md §3.4 and §5's G-TICK + crates/sr-app/src/capture.rs:80-150 + crates/sr-app/src/desktop.rs:215-260 + tests/capture/check.sh
- Deliver: the capture action `{"spin": true|false}` in crates/sr-app/src/capture.rs and src/desktop.rs, a bad value refused by name as the others are → Verify 1 · one step of it in tests/capture/actions.json and its check in tests/capture/check.sh: the left panel after the step differs from the step before, 25 steps → Verify 1 · tests/plants/capture-spin-ignored.patch (new) in tools/pb/verify.json → Verify 2 · the action in docs/agent/running.md's list → none — read by M1-V3
- Verify: 1. `python3 tools/pb/verify.py capture ui_presets --task M1-T15b` · Pass: GO, 3 and 9 cases · Fail: NO-GO.
  2. `python3 tools/pb/verify.py --redarm capture --task M1-T15b` · Pass: `capture-spin-ignored` RED · Fail: GREEN
- Adversarial: a script that drops a star and then ticks the box. The box is read at the drop, so that star stays still.
- Handoff: Capture action {"spin": true|false} sets «Make it spin» through the box's own door (PresetCommand::Spin); a non-boolean is refused by name. Step `spin` is last in actions.json (25 steps), so no dropped star turns; check.sh reads the left panel against drop-no-room's. Plant capture-spin-ignored; running.md row and counts.
  Added beyond the Deliver's words: one `expect` line in check.sh's refuse case for the bad value.
  linux-pc: capture 3/3, ui_presets 9/9 GO; --redarm capture 10/10 RED, the new plant on its own check.
  Not acted on (outside Deliver): docs/agent/testing.md still reads 24 steps and 9 plants for capture, 7 cases and 1 plant for ui_presets (the harness has 9 and 2).
  Model claude-sonnet-5-6, level high.
  Next: M1-T16 (Sonnet 5.6, high).

## M1-T16 · «Spinning: the ending may differ» under a spun star's «Fate» · **BUILD** · Sonnet 5.6, high · switch · (AFTER M1-T15b)
- Status: DONE (2026-12-28 02:42)
- Carried flags: [M1-TG1, 2026-12-27] the mark is given at the drop, never read from the gas: after a collapse a still star's own count is as large as a spun one's (M0-R14). The line is 195 px wide at 14 px, the right panel has 284. A star's id is kept by the piece that holds its centre (m0_contrat.md §0.5 [M0-D97]) · [M1-T15b, 2026-12-28] a capture script spins a star with {"spin": true} before its `preset`; actions.json's `spin` step is last and leaves the box ticked, so a step appended after it drops spinning stars; check.sh counts 25 steps
- Ask (verbatim): the lead, 2026-12-27, on the «Fate» line of a spinning star: «Add a warning line (Recommended)»
- Read: this file (rules + this task) + m1_rules.md § R25 + m1_contrat.md §1.10, §4.1 and §5's G-WARN + crates/sr-app/src/ui/right.rs:150-420 and its `star_tests` + crates/sr-app/src/desktop.rs:1545-1600 + docs/agent/readouts.md § Objects
- Deliver: the mark and its line by m1_contrat.md §1.10 in crates/sr-app/src/ui/right.rs, the drop's cell and radius handed to it by src/desktop.rs → Verify 1 · `star.spin` in src/strings.rs and, in the same edit, as a row of m1_contrat.md §4.1's table → Verify 1 · three cases in `star_tests` (the line under «Fate» and not under «Ending», none on a still star nor on a piece that split off, none after Clear) → Verify 1 · tests/plants/star-spin-on-all.patch and star-spin-kept-at-clear.patch (new) and tools/pb/verify.json (`ui_star` expects 32) → Verify 2 · docs/agent/readouts.md's line → none — read by M1-V3
- Verify: 1. `python3 tools/pb/verify.py ui_star strings --task M1-T16` · Pass: GO, 32 and 3 cases · Fail: NO-GO.
  2. `python3 tools/pb/verify.py --redarm ui_star --task M1-T16` · Pass: both new plants RED · Fail: one GREEN
- Adversarial: a still star dropped beside a spun one, then the two joined. The mark follows the id that stays; say in the handoff what the player reads.
- Handoff: A star dropped with a spin reads «Spinning: the ending may differ» right under «Fate»; Verify 1 (ui_star 32, strings 3; first NO-GO, a compile error in remnant.rs's test, fixed) and Verify 2 (both new plants RED) on linux-pc.
  Deviation: ui/banner.rs edited too (it alone knows the frames unread and the step count), one field line in ui/remnant.rs's test.
  Joined stars: the heavier id survives, so spun 6000 + still 3000 keeps the line, + still 8000 loses it (measured, as §1.10 says).
  Not run: the window, a capture, the web build's compile; M1-TV2 sees the line. Detail: tasks/M1-T16.md. Ran on claude-sonnet-5-6, high.
  Next: M1-TV2 (Sonnet 5.6, high).

## M1-TV2 · UI/UX pass — the spin box, the turning star and its warning · **BUILD** · Sonnet 5.6, high · switch · (AFTER M1-T16)
- Status: DONE (2026-12-28 12:39)
- Carried flags: [M1-T15b, 2026-12-28] a capture script ticks «Make it spin» with {"spin": true} before its `preset` (running.md § Captures)
- Read: this file (rules + this task) + m1_rules.md § R25 + m1_contrat.md §1.9 and §1.10 + docs/agent/running.md § Captures + tasks/M1-TV1_probe/cap.sh + reports/review1.md
- Deliver: every state Phase 2 changed captured into images/tv2/ and looked at (the box off, on, and on after a drop, the left panel whole at 1760 × 940 and in the smallest window the game allows, the warning under «Fate» while the cloud falls in, in the main sequence, and gone at the ending, a spun Giant beside a still one at the same step, the spun Giant's hole with the gas round it at zoom 1 and 8), each filed as a D, flagged for the lead or passed with one line → Verify 1 · a page with only the captures that need the lead's eyes, the remarks verbatim in reports/review2.md, then triaged → Verify 1
- Verify: 1. `ls milestones/m1/images/tv2/*.png | wc -l` · Pass: ≥ 11, one for each state above, every one named in tasks/M1-TV2.md · Fail: fewer, or a capture with no verdict
- Pass: every state captured, looked at and triaged. Fail: a state missing, or a remark not tied to a capture
- Adversarial: a still cannot show that gas turns. Take two frames of the same star a few steps apart, and say NOT PROVEN for the motion itself. The hole's life in the window may pass 10 minutes: then the run is the lead's, with its time.
- Handoff: 30 captures in images/tv2/, each with a verdict (tasks/M1-TV2.md); the lead's page: images/tv2/review.html, 7 flagged; remarks: an Opus agent (high) at the lead's word, 36, in reports/review2.md with the triage.
  Filed: M1-D35, the spin box pushes the left panel's last buttons off — at 1760 × 940 in Heat and Density, at 1024 × 768 in every view (measured against the build of before Phase 2).
  The warning is under «Fate» while the cloud falls in, in the main sequence and at the collapse, and gone at «Ending: black hole» (step 28,000; still there at 26,000). It stays under «Black hole» until then, as §1.10 writes: the lead's call.
  Flagged to M1-TG2: no still shows turning; the hole is a plus sign; the gas round the spun hole is lopsided, cause not measured (no D: E1).
  Not proven: motion, frame rate, input feel; the web build not captured. late-22000 was shot early (about step 15,360), its caption says so. No code changed.
  R25: 2026-12-28, inside the end date; no step timed. Linux-pc, RTX 5090, private Xvfb. Ran on model=claude-sonnet-5-6 level=high.
  Next: M1-D35 (Sonnet 5.6, high).

## M1-D35 · The left panel no longer fits its window since the spin box · **BUILD** · Sonnet 5.6, high · switch · (AFTER M1-TV2)
- Status: DONE (2026-12-28 13:02, started 12:52)
- Blocks: none
- Caused by: M1-T15a
- Files: crates/sr-app/src/desktop.rs:462-475 (`egui::Panel::left`, no scroll area), opened; crates/sr-app/src/ui/left.rs (`tools_tests`, the `ui_tools` scope).
- Read: this file (rules + this task) + m1_contrat.md §1.9 + crates/sr-app/src/desktop.rs:450-490 + crates/sr-app/src/ui/left.rs:300-460 and its `tools_tests` + docs/agent/running.md § Captures + tasks/M1-TV2.md § The panel
- Symptom: in the default 1760 × 940 window, Heat and Density views, «Fit to view» and «Reset» are cut in half by the status bar (images/tv2/panel-density.png); the build of before Phase 2 shows them whole (panel-density-before.png). At 1024 × 768 all four view buttons are off the panel (small-1024x768.png), where they showed before (small-1024x768-before.png) · Cause, measured on linux-pc, 2026-12-28: the box and its note add about 44 px (the buttons under them sit that much lower in the two pairs) to a panel that does not scroll.
- Deliver: the left panel scrolls when its content is taller than it, so every control is reachable, and nothing moves where it fits → Verify 1, 2 · one case in `ui_tools` drawing the panel at the default height in the Density view and at 768 px, every button inside the panel or reached by scrolling, with a plant (no scroll area) → Verify 1
- Verify: 1. `python3 tools/pb/verify.py ui_tools --task M1-D35` · Pass: 29 or more, 0 failed, and `--redarm ui_tools` shows the new plant red · Fail: a failure, or the plant green
  2. `bash tests/capture/check.sh actions` · Pass: GO · Fail: a region the actions compare has moved
- Adversarial: a scroll area takes the wheel over the panel and may eat the brush-size or zoom wheel; the case shows the wheel over the world still zooms. A scroll bar's width must not push the 193 px note onto two lines in the 220 px panel.
- Handoff: Left panel scrolls (desktop.rs `left_panel`); Verify 1 ui_tools 29/0, plant tools-no-scroll red (10/10); Verify 2 capture actions GO; box laserax-ai.
  Glow panel pixel-identical; Heat/Density at 1760x940 differ only on the cut row (egui's fade). Deviations: bottom margin now inside the scroll; wheel code moved to `wheel_zoom`.
  Seen, not acted: no scroll bar at rest (egui floating, source only), the faded cut row is the cue; 3 wasm-only warnings on lines not mine (cosmetic, not filed).
  NOT PROVEN: input feel, a real wheel or touch, the browser page. Detail: tasks/M1-D35.md. model=claude-sonnet-5-6 level=high
  Next: M1-V3 (Opus 5.6, xhigh).

## M1-V3 · Validation — Phase 2: spin · **CHECK** · Opus 5.6, xhigh · switch · (AFTER M1-TV2)
- Status: DONE (2026-12-28 20:01, started 15:19)
- Carried flags: [M1-TG1, 2026-12-27] R25's date: at 4 tasks a day (M0's pace) Phase 2 closes by 2027-01-02. If you start later, say in your handoff what of Phase 3 no longer fits before 2027-01-06. The +10 % is read again after friction, at Phase 3's V: Phase 2 alone adds nothing to a step but what a hole swallows · [M1-TB2, 2026-12-27] what a hole swallows (M1-T12a, M1-T12b) and the page's `spin=on` (M1-T15c) wait in Phase 3 (the lead, 2026-12-27: «Swallowed count + web (Recommended)»). So Phase 2 adds nothing at all to a step, and in the spun Giant's life the count of turning motion jumps when the hole forms: expected, not a D. G-TURN's hole half and G-TICK's page half are read at Phase 3's V · [M1-T11b, 2026-12-27] R25 on the Quadro was refused three times while another project's headless Chrome test used the card (the unchanged build at 275 ms for 106): look at nvidia-smi first; r25.sh --card 4000 takes that card alone again · [M1-D34, 2026-12-28] tools/pb/launch.py changed: proposal M1-D34 in tools/pb/proposals.md is `asked`, put it to the lead (PLAYBOOK §15). `launch.py smoke` with no service named is GO on linux-pc since M1-D34: a NO-GO there is news.
- Read: m1_contrat.md §1.9, §1.10, §2.1, §3.4 and §5 + m1_rules.md § R25, § R26 + the handoffs of M1-T11a to M1-TV2 + the delivered files, each by the section it covers + PLAYBOOK.md §14.3 (the V template)
- Deliver: first of all, R25's four limits read on the real build, in a table of reports/v3.md (the two step limits by tasks/M1-T11a_probe/r25.sh against build/r25/base, the drawing limit and friction's part of the +10 % «not built yet, Phase 3», today's date against 2027-01-06) → Verify 1 · the spun Giant's whole life from the game's own cloud, `build/target/release/sandbox-reactions headless --scene preset:giant --spin --until ending --dump-every 1000 --adapter "RTX 5090" --out build/m1-v3/giant`, the lead's run [NOT RUN — for you], 12 min — basis: M1-R1b's life at 1 % on linux-pc, with its ending and the turning gas round its hole by tasks/M1-R1b_probe/disk.py → Verify 2 · reports/v3.md: contract against code for M1-T11a to M1-T16, each defect its own D → none — the report is the record · the sweep, then the forced loop, both the lead's runs [NOT RUN — for you] → Verify 3, 4 · the phase's stubs, the header's budget, `rung_record.py report`'s table and `verify.py copies` → none — in the report and the lint
- Verify: 1. `grep -cE "^\| (Giant step|Sun-like step|Drawing|End date) \|" milestones/m1/reports/v3.md` · Pass: 4, written before the sweep starts, none over · Fail: one over, and R25's stop applies before anything else is run.
  2. `python3 milestones/m1/tasks/M1-R1b_probe/disk.py build/m1-v3/giant | tail -5` · Pass: a hole, and gas turning round it within 64 cells · Fail: no hole, or no turning gas: to the lead the same turn, since Phase 3 draws this disk.
  3. `python3 tools/pb/verify.py --redarm --moved --task M1-V3` · Pass: GO and ` · 0 arms owed` · Fail: a GREEN plant, a D each.
  4. `python3 tools/pb/verify.py --all --force --phase M1-TG1 --task M1-V3` · Pass: GO, every scope present · Fail: NO-GO, a D each; R22 reads an outcome rounding moved
- Done when: the verdict is recorded, its D's filed, the register updated, and the spun Giant's dumps named in a flag to M1-TG2
- Adversarial: spin that changes a preset's ending without the player asking for it. The three still stars end as they did at M1-V1: read their lives in the loop, not in the code.
- Handoff: DEFECTS(1), M1-D36, blocks nothing: Phase 2 can close (linux-pc). R25 none over: Giant +0.05 / -0.09 %, Sun-like -0.06 / -0.04 % (5090 / Quadro), drawing and friction Phase 3's.
  End date: 9 days left; 14 tasks to the picture, 17 with M1-T17, M1-D36 and M1-TC2, 4.3 days at 4 a day: all of Phase 3 still fits.
  Spun Giant's life, 4 min 44 s: black hole, 87 sb turning round it at 0.76 of circular; dumps build/m1-v3/giant, flagged to M1-TG2. The eight still starts end as at M1-V1, to the same step.
  Forced loop, 3 h 40 min: 101 of 102, `warp` red (a frame count under a shared card), then green alone on the same files; record read whole: 102 of 102, 1,354 passed. Sweep, 32 min: 66 RED, 0 GREEN, 0 arms owed.
  Contract against code: every built clause confirmed. Lead: launch.py's change approved (proposals.md). Filed: M1-T17 (lead's ask), M1-D36, M1-TC2. Not filed: testing.md's nine stale rows (text, flagged to M1-T7); five blocks left no R25 date (no harm).
  Not seen: a spun Sun-like or Massive life, a spin played to an ending in the browser. model=claude-opus-5-6 level=xhigh. Detail: reports/v3.md.
  Next: M1-T17 (Sonnet 5.6, high).

## M1-T17 · One number for how far a whole run is, in the loop and in the sweep · **BUILD** · Sonnet 5.6, high · switch · (AFTER M1-V3; asked by the lead, 2026-12-28)
- Status: TODO
- Blocks: none
- Files: tools/pb/verify.py: `Pipe.beat` (:1602-1615), `Live` (:1641-1760: `eta`, `text`, `doing`), the campaign's line in `redarm` (:4576-4578), the sweep's `Live` (:4649), the scope's line in `run_scopes` (:5704-5710), the selftest's heartbeat cases (:13075-13160); tests/plants/tools-selftest-progress.patch, opened; tools/pb/verify.json, scope `tools_selftest`.
- Read: this file (rules + this task) + the ranges above + PLAYBOOK.md §15, its bullet on an annex tool + tasks/M1-D13.md, its part on `carry`
- Goal, the lead's words of 2026-12-28, over a picture of the sweep's log: « so that we can have a global progress number ». Read as: one number for the whole run on every line, not for the project's tasks. The shape: `progress: ~73 % · 8/145 · still running touch +7 · elapsed 2 h 25 min · ETA ~54 min`.
- Today: the heartbeat names what runs, the time spent and the ETA; a campaign's line counts its own scope's plants only (`campaign boot 2/2 plants`). The whole is counted already, but shown only in `<logs>/<task>.progress` (`[24/27] web`). A count alone misleads: at 2 h 25 min of the loop of 2026-12-28, 8 of 145 units were done, 6 %, with about 54 min left, so 73 % of the time was spent.
- Deliver: every `progress:` line that `verify.py` prints for a scoped run, a loop or a sweep, and the `.progress` file, carry the whole run's figure at one fixed place, right after `progress: `, in the shape the Goal line shows. The percentage is elapsed / (elapsed + ETA), whole numbers, the ETA the line itself prints, never over 99 % while a unit runs. It may step back when the ETA grows, and is not held up. The count is units done of the total, or in a sweep the scopes swept of those to sweep → Verify 1, 3 · in a sweep the campaign's line keeps its own scope's plants, and adds the planted bugs caught so far over the whole sweep of those it will arm (`19/68 bugs caught`) → Verify 1, 3 · one plant, the percentage read from the count of units, red in `tools_selftest` → Verify 2 · the proposal, tools/pb/proposals/M1-T17.diff and its row `asked` → Verify 4 · the passes and red arms kept across the edit: after the last edit to verify.py, `python3 tools/pb/verify.py carry --from milestones/m1/logs/M1-D17.passes.json --task M1-T17`, about 15 s → Verify 5
- Verify: 1. `python3 tools/pb/verify.py tools_selftest --task M1-T17` · Pass: 13, 0 failed, the selftest's heartbeat cases reading the new lines, a run of long and short units among them where count and percentage differ · Fail: a failure
  2. `python3 tools/pb/verify.py --redarm tools_selftest --task M1-T17` · Pass: the new plant and `tools-selftest-progress` RED · Fail: one GREEN
  3. `python3 tools/pb/verify.py ui_tools ui_star held_core --force --task M1-T17 2>&1 | grep "^progress:"`, about 1 min 30 s — basis: thin, held_core's 6 min 36 s of 2026-12-28 on a card shared by 8 jobs · Pass: every line starts with the percentage and the count, and the last one's count is the total · Fail: a line without them
  4. `python3 tools/pb/verify.py copies` · Pass: GO, verify.py PROPOSED, 0 drifted · Fail: drift
  5. `python3 tools/pb/verify.py --all --eta --task M1-T17` · Pass: the long scopes « read, not run » · Fail: `endings`, `touch` or `conservation` to run again
- Adversarial: a number that lies near the end. One long unit left past its estimate: the line must not sit at 99 % by rounding while its ETA says 40 min; elapsed / (elapsed + ETA) gives the true share, shown by a case. And display only: no verdict, count or record moves, `--json` and `--no-progress` print as before.
- Not here: the project's own progress (tasks done of the plan), the ETA's formula, the live line on a terminal beyond the same figure.
- Handoff: <placeholder>

## M1-D36 · `warp` goes red when the card is busy: it compares frame counts · **BUILD** · Sonnet 5.6, high · switch · (AFTER M1-V3; filed by M1-V3)
- Status: TODO
- Blocks: none
- Caused by: M0-T110
- Files: crates/sr-engine/tests/gpu/warp.rs:113-135 (`the_clocks_really_differ`), opened; crates/sr-engine/src/bench.rs:125-137 (`FrameRec`, `at_max`) and :408, opened; crates/sr-physics/src/time.rs:343-358 (`on_event`), opened; tools/pb/verify.json, scope `warp` (its `desc` names the frame counts).
- Read: this file (rules + this task) + crates/sr-engine/tests/gpu/warp.rs whole + the three ranges above + reports/v3.md § The forced loop
- Symptom: in the forced loop of 2026-12-28 on linux-pc (RTX 5090 shared by 8 jobs and another project's browser tests), `warp` 4 of 5: «Max with the slow-down on took 1890 frames, off 1974: it never slowed down» (warp.rs:131). Alone on the same files, 1 min later than the loop: 5 of 5, 845 frames against 202. The three bit-for-bit cases and the stop at step 2,000 passed both times: the physics is not in question.
- Cause, measured: the check takes « more frames » as the proof that the slow-down fired. The frames Max takes depend on the card's load: with the card shared, N_max falls to 1 to 3 steps a frame and Max takes nearly as many frames as ×1. Frames on against off: 882/212, 948/231 and 845/202 alone; 1,864/1,819 (M0-V16-r2), 1,867/1,807 and 1,720/1,206 (M1-V1), 1,890/1,974 (M1-V3) in a loop. The lines above it lean on the load too: ×1 takes more frames than Max, Max plans over one step a frame, and more than ×1 does.
- Deliver: `the_clocks_really_differ` proves the slow-down from what the clock did, not from how many frames it took: `FrameRec.at_max` is false from the drop on in the Max run with the slow-down on, and true in every frame of the run with it off (a source read, to confirm on a run) → Verify 1, 2 · the other comparisons of that case that a busy card can turn over read a fact load cannot move, or are dropped with the reason on their line, never loosened by a margin → Verify 1, 3 · one plant, the bench not passing the observers' event to the clock, red on this case → Verify 2 · the scope's `desc` in tools/pb/verify.json says what is read now → none — text
- Verify: 1. `python3 tools/pb/verify.py warp --force --task M1-D36` · Pass: 5 or more, 0 failed · Fail: a failure
  2. `python3 tools/pb/verify.py --redarm warp --task M1-D36` · Pass: the new plant and `dt-from-frame` RED · Fail: one GREEN
  3. `for i in 1 2 3 4 5 6; do bash tests/gpu.sh warp physics > milestones/m1/logs/M1-D36.busy$i.log 2>&1 & done; wait; grep -h "test result" milestones/m1/logs/M1-D36.busy*.log`, about 6 min — basis: 64 s alone on linux-pc, times six on one card · Pass: 6 lines, all ok, and one log at least shows Max at 3 steps a frame or fewer · Fail: a FAILED, or no run was slowed that far (then more at once)
- Adversarial: a clock whose slow-down never fires must still go red, on a busy card as on a free one: the plant is armed with the six runs of Verify 3 beside it once.
- Handoff: <placeholder>

## M1-TC2 · Compaction — the 14 DONE blocks at Phase 2's close · **MOVE** · Sonnet 5.6, medium · switch · (AFTER M1-V3; filed by M1-V3)
- Status: TODO
- Read: this file (rules + this task) + milestones/m1/plan_archive_2.md as the shape to keep
- Deliver: `plan.py stub` over the 12 DONE blocks of Phase 2 (M1-TG1, M1-TB2, M1-T11a, M1-T11b, M1-T13, M1-T14, M1-T15a, M1-D34, M1-T15b, M1-T16, M1-TV2, M1-D35), M1-TC1 and M1-T10, and M1-V3, M1-T17 and M1-D36 if DONE → Verify 1 · the Pipeline state still a register of pointers → Verify 1 · every moved line diffed byte for byte, counts reported, `plan.py header` before and after in the handoff → none — read by M1-TG2
- Verify: 1. `python3 tools/pb/plan.py lint --plan milestones/m1/m1_implementation_plan.md` · Pass: GO, no «stub it» warning, the header within budget · Fail: NO-GO, a TODO block touched, a rule reworded or a fact dropped
- Adversarial: a handoff a later block still reads. M1-TG2's Read and flags name Phase 2's handoffs: flag it the archive's file for each one you stub. The Phase 2 commit gate line and the two ordering notes stay where they stand.
- Handoff: <placeholder>

> **Commit gate (lead) — Phase 2:** `git add -A && git commit -m "M1 Phase 2: spin given at the drop, and counted" && git push`

# Phase 3 — the disk's friction and the hole's look (only on M1-TJ1's go)
Ordering note (E8 — M1-D33, M1-D3; M1-TG1, 2026-12-27, the lead: «After the picture (Recommended)»): M1-TG2 files the window's blocks, its look
and the capture the lead sees, above M1-D33; then M1-D33 and M1-D3; then friction, the Stir tool and the motion view below them.
M1-TB2, 2026-12-27: M1-T12a, M1-T12b and M1-T15c stand right after M1-D3 (the lead: «Swallowed count + web (Recommended)»); friction goes below them.

## M1-TG2 · Task generation — Phase 3: the glowing disk and the bent light · **PLAN** · Opus 5.6, xhigh · switch · (AFTER M1-TG1's phase)
- Status: TODO
- Carried flags: [M1-TJ1, 2026-12-22] the lead's go, 2026-12-22: «Go, picture first (Recommended)»; look C, «we go with c» (reports/stop_or_go.md). File the window's blocks first, then friction, then the Stir tool and the motion view, if days are left. Friction: M1-R1a's F2, the α law, explicit, within 64 cells of a hole, not run at all where there is no hole; its strength is the lead's pick, on pictures, α 0 among them. On the 1 % spin's own disk α 0.1 added 12 % light and left 61 sb turning against 88 after 20 t.u. (one run each). Until friction is in, the disk's glow is the heat of gas falling in: physics, not drawing · [M1-TG1, 2026-12-27] the days (tasks/M1-TG1.md § The days): to the picture about 10 builds, 22 fixes at M0's ratio and 7 gates, 39 tasks, 9.8 days at M0's pace of 4.0 a day, against 10. Nothing to spare at that pace; 3.5 days at Phase 1's 11 a day. Keep the window at three builds or fewer. At 4 a day Phase 2 closes by 2027-01-02: later than that, tell the lead before you file · [M1-TG1, 2026-12-27] the order (the lead, 2026-12-27, «After the picture (Recommended)»): the window's blocks and the capture the lead sees, filed above M1-D33, then M1-D33 and M1-D3, then friction, the Stir tool, the motion view. The Stir tool's block books in the count of turning motion what the tools bring or take (m1_contrat.md §2.1, not counted yet). Read R25's +2 % before M1-D33 lands: its conduction costs a step about 13 % on a neutron star, and that is not spin's · [M1-TB2, 2026-12-27] M1-T12a, M1-T12b and M1-T15c stand after M1-D3: file friction below them, and give your TV one look at the web page with `spin=on`. The days (tasks/M1-TB2.md § The days): 36 tasks to the picture, 9.0 days at 4.0 a day, 3.3 at 11; this replaces the 39 and 9.8 above · [M1-TB2, 2026-12-27] M1-TB2 cut three of M1-TG1's blocks, each for files it had not counted. Count from the code, not from the clause: grep every place that builds by hand a struct you add a field to (3 files missed in M1-T11), every test that asserts a list's length (tests/gpu/ledger.rs, missed in M1-T12), and the script that lists a check's cases (tests/web/check.sh, missed in M1-T15b). And a block's start state must be makeable on its own day: M1-T11's turning cloud needed a scene key only M1-T13 adds · [M1-TV2, 2026-12-28] from the spin UI pass (reports/review2.md, rows 4, 5, 7; tasks/M1-TV2.md): in a spun Giant's life no still shows turning (two zoom-8 frames 12 steps apart differ by 4 grey levels at most) and Glow at zoom 1 shows nothing by the hole after step 21,000 · the hole is a plus sign, spun or not · the gas round the spun hole is lopsided, spikes in the upper half only (images/tv2/hole-21000-z8-density.png), cause not measured: look before a disk is drawn on it · [M1-V3, 2026-12-28] the spun Giant's life from the game's own cloud is on disk: build/m1-v3/giant/dumps, 20 dumps, every 1,000 steps and s_19320 at its ending (RTX 5090, headless --spin). The hole forms at step 9,480; s_10000 has the most turning gas (123 sb), s_19320 87 sb, half the gas within 64 cells then within 7 cells of the hole. In it the gas round the hole is not lopsided, so the streaks of M1-TV2's captures belong to the window's drop or its drawing, not measured which: tasks/M1-V3_probe/lopsided.py reads any dump (reports/v3.md)
- Read: this file (rules + Phases 2 and 3) + m1_rules.md § R25 + reports/{stop_or_go,spin_disk,hole_look}.md
- Deliver: PLAYBOOK §2.2's TG for Phase 3 alone: the friction law with its oracle (R8), its heat in the ledger, the look the lead picked, their TV, and a closing V that reads R25's four limits before its sweep, the +10 % over both phases together → Verify 1 · every block's `Read:` names m1_rules.md § R25 → Verify 2 · the blocks counted against the days left to R25's end date, and where they do not fit the lead is told before anything is built → none — the lead's word
- Verify: 1. `python3 tools/pb/plan.py lint --plan milestones/m1/m1_implementation_plan.md` · Pass: GO · Fail: NO-GO.
  2. `sed -n '/^# Phase 3 /,/^# Phase 4 /p' milestones/m1/m1_implementation_plan.md | grep -E "^- Read:" | grep -vc "R25"` · Pass: 0 · Fail: any block that does not read R25
- Adversarial: a glow painted on rather than earned. The disk's colour comes from the friction's heat, or the block says it is drawing.
- Handoff: <placeholder>

## M1-D33 · The neutron star's «Core» still jumps: dense, cold matter does not conduct its heat away · **BUILD** · Opus 5.6, high · switch · (AFTER M1-TG2's blocks for the picture; filed by M1-TG1)
- Status: TODO
- Carried flags: [M1-TG1, 2026-12-27] the lead, 2026-12-27, told that the lives' check is this fix's own cost, with a new calibration (hours) if an ending moved, and about 13 % on a step of the neutron star: «After the picture (Recommended)». That 13 % is not spin's: R25's +2 % is read before this block lands · [M1-TV1, 2026-12-25] in the window the core still swung late, 91 M to 1.05 billion K at steps 29,300 to 33,200 (images/tv1/late*-world.png), where the headless run had stopped at 26,300: look there too · [M1-TG1, 2026-12-27] when you close, M1-D3 (BLOCKED-D33) goes back to TODO: check that the tool did it. The two blocks share one check of the presets' lives, made after M1-D3 · [M1-TB2, 2026-12-27] three things its `Files:` does not say: the shader's face holds, for each of its two cells, T, the heat capacity, κ, 1/μ and κΣ (heat.wgsl:81), so density is there as κΣ / κ and the charge of the nuclei is not · a constant handed to the shader passes through crates/sr-engine/src/step/heat.rs:309 · tests/gpu/heat.rs:1155 asserts `k_cond` 0, because its stage count leaves the conduction out. And the `heat_*` scopes list their patches one by one: a new plant goes in `plants` and in `paths`
- Blocks: M1-D3
- Caused by: unknown
- Files: crates/sr-physics/src/reference/heat.rs (line 263) and crates/sr-engine/shaders/heat.wgsl (line 172), both opened: each already adds a conduction beside light's flux, F_cond = −k_cond ∇T (m0_contrat.md §2.4.1), the same everywhere and switched off (`k_cond` 0 in assets/physics.json)
- Read: this file (rules + this task) + m1_rules.md § R25, § R26 + tasks/M1-D2.md + tasks/M1-D2_probe/conduct_experiment.patch + milestones/m0/m0_contrat.md §2.4.1, §2.4.2 + tasks/M1-D3.md § Where to start in Phase 2
- Symptom: between two reads 100 steps apart the neutron star's centre changes by up to × 1,030,000 (steps 22,875 to 23,050) · Suspected cause: measured by M1-D2: fuel trapped in the held centre burns, light carries away a tenth of the heat at most, and past ε_th = 0.2 ε_cold the hold lets the cell go and it vents. Nothing conducts in degenerate matter; an experiment that divided its opacity by 1,000 there never let the cell go (× 2.5)
- Deliver: the conductivity of dense, cold matter from a source opened and cited, never from memory (R8), in that conduction term, on the CPU twin first, then in the shader (R13) → Verify 1 · a line in m1_contrat.md §0.3 and its clause in §2, on top of M0 §2.4.1, and no value or key of assets/physics.json changed without the lead's yes: its hash would make the calibration stale → none — read by the closing V of Phase 3 · a case of a dense, cold cell that cools at the source's rate, and a plant (new) → Verify 1, 2 · the core from step 22,850 on, in M1-D2's table → Verify 3
- Verify: 1. `python3 tools/pb/verify.py heat_gauss heat_implicit heat_stiff held_core twin cpu_gpu --task M1-D33` · Pass: GO, with the new case · Fail: NO-GO.
  2. `python3 tools/pb/verify.py --redarm <the scope of the new plant> --task M1-D33` · Pass: RED · Fail: GREEN.
  3. `python3 milestones/m1/tasks/M1-D2_probe/swing.py now:<M1-D2's probe output on a run from build/m1-d2/release/dumps/s_22850.bin>` · Pass: the centre's worst change under × 10 · Fail: × 10 or more
- Done when: on linux-pc the centre never changes by × 10 between two reads 100 steps apart from step 22,850 to 26,300, and the ⏱ scopes it could move are named (R26): `endings`, `stages`, `age`, `squeeze` and `fit` are the lead's runs, once, after M1-D3
- Adversarial: the Sun-like's core is dense and cold too, and so is its white dwarf. A cure for the neutron star that moves the Sun-like's helium burning or its ending is a new defect, not a fix.
- Handoff: <placeholder>

## M1-D3 · One dark cell on the neutron star, a different one each time · **BUILD** · Opus 5.6, xhigh · switch · (AFTER M1-D33)
- Status: BLOCKED-D33
- Carried flags: [M0-TZ, 2026-12-21] tasks/M0-D292.md and M0-D296.md name build/d287, deleted on the lead's word. The one dump they start from is kept: build/kept_d286_d287/d287/dumps/s_23700.bin, with its observers file; M0-D296's life from there, every 100 steps, is in build/d296/gpu/life28400/dumps · [M1-D2, 2026-12-22] one source of a dark cell is measured: the centre cell, let go by the hold when its trapped fuel has heated it, vents its heat in one step (22,930 -> 22,931, T 239 -> 5.4, 2,313 K) and is held again cold, under 5,000 K for about 100 steps. build/m1-d2/release/dumps has it every step, tasks/M1-D2_probe/cells.py prints the cells round it. Whether it is walk 6's 986 K and 1,010 K cells is not checked; the free cell at 10.0 K is something else. The lead put the cure (cores that conduct) in Phase 2 · [M1-D16, 2026-12-24] its Verify 1 names cpu_gpu, red since a35ba1cd for another reason: M1-D19 first · [M1-TV1, 2026-12-25] in the window two dark cells show at once on the neutron star, in two separate runs (images/tv1/ns5-zoom8.png, late1-zoom8.png) · [M1-TG1, 2026-12-27] it runs in Phase 3 now, right after M1-D33 (the lead, 2026-12-27, «After the picture (Recommended)»). Dumps made before M1-D33 are the old physics: replay from them, but judge on new ones · [M1-TB2, 2026-12-27] rated one rung up, Opus 5.6, xhigh, by the rubric's rule (1): two tries on Opus 5.6, high, both short (2026-12-22, tasks/M1-D3.md § Two tries). The next try starts from both, on M1-D33's physics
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

## M1-T12a · What a hole swallows, 1 of 2: its turning motion on the CPU twin · **BUILD** · Sonnet 5.6, medium · switch · (AFTER M1-D3)
- Status: TODO
- Sizing: E
- Carried flags: [M1-TB2, 2026-12-27] cut from M1-T12, whose GPU half is M1-T12b, and moved behind the picture (the lead, 2026-12-27: «Cut all three (Recommended)», «Swallowed count + web (Recommended)») · [M1-TB2, 2026-12-27] grade `form`, `accrete` and `merge` one call at a time, never `Sinks::step`: a whole step also kicks the hole with the gas's pull, and the gas's half of that is P4's
- Read: this file (rules + this task) + m1_rules.md § R25 + m1_contrat.md §2.1 and §5's G-TURN + crates/sr-physics/src/reference/sinks.rs:86-141, 192-280 and 285-410 + crates/sr-engine/tests/gpu/sink.rs:40-82, 147-180 and 720-746
- Deliver: a public field `swallowed_turn` beside `swallowed` in crates/sr-physics/src/reference/sinks.rs, added to at three places: in `form`, Σ (cell − hole) × the momentum `take` gives, over the disk's cells (a hole made of its own cell sits at its centre and adds 0), in `accrete`, the same with the `cx` and `cy` it already has, and in `merge`, m_a m_b / (m_a + m_b) × (a − b) × (v_a − v_b), the turning the pair's own path loses → Verify 1 · one case in crates/sr-engine/tests/gpu/sink.rs, a hole off the centre and moving that feeds, one that forms from its disk and two that merge, all in turning gas: grid + holes + `swallowed_turn` kept to 10⁻⁶ of the turning taken at each → Verify 1 · tests/plants/sink-turn-twin-unbooked.patch (new) and tools/pb/verify.json (`sink` expects 36) → Verify 2
- Verify: 1. `python3 tools/pb/verify.py sink --task M1-T12a` · Pass: GO, 36 cases · Fail: NO-GO.
  2. `python3 tools/pb/verify.py --redarm sink --task M1-T12a` · Pass: `sink-turn-twin-unbooked` RED · Fail: GREEN
- Adversarial: a hole at rest in the middle of a ring swallows as much turning on one side as on the other, and its sum is 0 either way. Put the hole off the centre, and moving.
- Handoff: <placeholder>

## M1-T12b · What a hole swallows, 2 of 2: booked on the graphics card and in the ledger · **BUILD** · Opus 5.6, high · switch · (AFTER M1-T12a)
- Status: TODO
- Carried flags: [M1-TG1, 2026-12-27] a shader stage may bind 8 storage buffers at most in the app (`wgpu::Limits::default()`, the browser too) and `sink_update` binds about 6: count them before you add one. A hole forms and feeds in `sink_update`, two holes merge in `sink_kick_merge`, which has no booking buffer bound today · [M1-TG1, 2026-12-27] `Ledger::restore` accepts the booked list at the lengths of older dumps; with one term more, today's 44 becomes one of them, or every dump on the disk is refused · [M1-TB2, 2026-12-27] counted: `sink_update` binds exactly 6 (the hydro planes, two of species, the booking, the holes, the EOS table), `sink_kick_merge` 2, so one more fits in both · [M1-TB2, 2026-12-27] tests/gpu/ledger.rs:640-711 asserts 44 terms, the zeros of an older snapshot's tail and the lengths refused: it goes red with the new term, so it is in your Deliver. s_8700's observers file holds 44 terms, so Verify 3 does test an old list · [M1-TB2, 2026-12-27] on the graphics card P3 also kicks the hole: take the kick off before you grade, as `unkicked` does (tests/gpu/sink.rs) · [M1-TB2, 2026-12-27] `(usual)` by the rubric's rule (3), «a persisted format»: the snapshot's booked list grows (M0-TB2 rated M0-D71b so) · [M1-T11b, 2026-12-27] tests/gpu/ledger.rs's old-snapshot case and src/ledger.rs's restore moved down with M1-T11b: grep `a_snapshot_from_before` and `fn restore`. The escaped and held turning are not in TERMS: the snapshot keeps them under `turning`, take_booked returns them in `Booked`; `swallowed` joins `Angular` and its invariant
- Read: this file (rules + this task) + m1_rules.md § R25 + m1_contrat.md §2.1 and §5's G-TURN + crates/sr-engine/shaders/sinks.wgsl:88-110 and 300-614 + crates/sr-engine/src/step/sinks.rs + crates/sr-engine/src/state.rs:490-640 + crates/sr-engine/src/ledger.rs:285-320 + crates/sr-engine/tests/gpu/ledger.rs:620-711 + M1-T12a's handoff
- Deliver: m1_contrat.md §2.1's `swallowed` in crates/sr-engine/shaders/sinks.wgsl and src/step/sinks.rs, its booked term `angular.swallowed` appended last to src/state.rs's `TERMS` and `BOOK_GROUPS`, read by src/ledger.rs into `angular` and the invariant, a snapshot of 44 terms restored with it 0 → Verify 1, 3 · one case in tests/gpu/sink.rs against M1-T12a's twin, tests/gpu/ledger.rs's old-snapshot case taken to 45 terms, one line in tests/gpu/booking.rs's list → Verify 1 · tests/plants/sink-turn-unbooked.patch (new) and tools/pb/verify.json (`sink` expects 37) → Verify 2
- Verify: 1. `python3 tools/pb/verify.py sink ledger booking twin --task M1-T12b` · Pass: GO, 37, 11, 4 and 6 cases · Fail: NO-GO.
  2. `python3 tools/pb/verify.py --redarm sink --task M1-T12b` · Pass: `sink-turn-unbooked` RED · Fail: GREEN.
  3. `build/target/release/sandbox-reactions headless --scene preset:giant --load-dump build/d276/giant2/dumps/s_8700.bin --steps 20 --adapter "RTX 5090" --out build/m1-t12b` after a release build · Pass: exit 0, `angular` with `swallowed` in the last ledger record of its summary.json · Fail: a dump of 44 terms refused
- Adversarial: a hole at rest in the middle of a ring swallows as much turning on one side as on the other. Put the hole off the centre, and moving.
- Handoff: <placeholder>

## M1-T15c · The spin box set by the web page's address · **BUILD** · Sonnet 5.6, high · switch · (AFTER M1-T12b)
- Status: TODO
- Carried flags: [M1-TB2, 2026-12-27] cut from M1-T15b and moved behind the picture (the lead, 2026-12-27: «Cut all three (Recommended)», «Swallowed count + web (Recommended)»). tests/web/check.sh refuses a case it does not list, so it changes with web/smoke.mjs. A refusal of `spin=yes` alone would pass on a page that never ticks the box: the case reads the tick too, off the canvas's own image (`toDataURL`), the way the `preset` case reads the star · [M1-T15a, 2026-12-27] `open_with` sets the box before it arms the preset or drops, through `preset_command(left::PresetCommand::Spin(true))`; `Sim::place` reads it at the drop
- Read: this file (rules + this task) + m1_rules.md § R25 + m1_contrat.md §3.2 and §5's G-TICK + crates/sr-app/src/web.rs:28-67 + crates/sr-app/src/desktop.rs:186-215 + web/smoke.mjs + tests/web/check.sh:1-45
- Deliver: the page's `spin=on` in crates/sr-app/src/web.rs and in `open_with` of src/desktop.rs, set before the drop → Verify 1 · a case `spin` in web/smoke.mjs and tests/web/check.sh: `/?preset=giant&spin=on` shows the box ticked where `/?preset=giant` shows it empty, and `/?spin=yes` ends in an error naming the parameter → Verify 1 · tests/plants/web-spin-ignored.patch (new) and tools/pb/verify.json (`web` expects 8) → Verify 2 · the parameter in docs/agent/running.md § The web build's parameters → none — read by Phase 3's closing V
- Verify: 1. `python3 tools/pb/verify.py web ui_presets --task M1-T15c` · Pass: GO, 8 and 9 cases · Fail: NO-GO · Refusal: `web` with no Chrome — NOT RUN, named.
  2. `python3 tools/pb/verify.py --redarm web --task M1-T15c` · Pass: `web-spin-ignored` RED · Fail: GREEN
- Adversarial: `/?spin=on&preset=giant` and `/?preset=giant&spin=on` must drop the same star: the box is set before the drop, whatever the order.
- Handoff: <placeholder>

# Phase 4 — speed and the browser

## M1-TG3 · Task generation — Phase 4: speed and the browser · **PLAN** · Opus 5.6, xhigh · switch · (AFTER M1-TG2's phase, or a stop by R25 whenever it falls)
- Status: TODO
- Carried flags: [M1-R3, 2026-12-22] reports/speed.md § Levers: L1 (copy back only the box's blocks) first, then L2 with L3; L1's gain is measured on a Quadro in a PCIe x1 link, so another machine gains less; the 5090 at Max is processor-bound, 50 to 72 ms a frame over a day · [M1-T6, 2026-12-23] web, headless, linux-pc Quadro, early in a life: about 16 / 12 / 11 steps/s (sun / massive / giant) against about 64 / 45 / 47 on the desktop on the same card; Max plans 1 step a frame on wasm32 (M1-D9); the long-run collapse is M1-D10, measure speed again after it (reports/web_life.md) · [M1-D10, 2026-12-23] on the Quadro a grown Sun-like (step 5,000) costs 70 ms of card a step against 20.7 at step 1,500, P4 hydro 48.2 of it, P5 heat 11.9 (tasks/M1-D10.md) · [M1-V1, 2026-12-25] no check shows that the page's slowdown=off takes effect: life-start would pass without it, and the page publishes no speed (reports/v1.md, O2). If the speed work touches the page, have it publish the speed and grade that. · [M1-V1, 2026-12-25] render_reserve_ms = 1.267 was measured on the RTX 5090 and ships to every card, the browser included, as M0 §1.8.3 asks (reports/v1.md, O3). Measure it on the Quadro before planning a frame with it there. · [M1-V1, 2026-12-26] [2026-12-26] the web page crops the world in a common browser size: at 1280 x 800 the 800-px world stands from y = -14 to 786 under a 68-px bar, its top, its bottom and the temperature scale out of sight (images/v1/home-1280.png); at 1024 its sides go too. As M0 §1.11 rules (scale at least 1), so no defect: whether the page should shrink the world is the lead's question, with the browser's speed · [M1-V1, 2026-12-26] [2026-12-26] the three browser lives run since 15:47 in tmux m1v1-lives (tasks/M1-V1.md § The browser lives): if reports/web_life.md holds no ending yet, read their logs first. On a box busy with other work the page falls to 2 steps a second though the card is idle: it waits on the processor · [M1-V1, 2026-12-27] [2026-12-27] the three browser lives are read, none runs any more. The Sun-like on the Quadro, headless, steps a second in quiet minutes: main sequence 14.2, helium core 10.9, iron core 5.6, white dwarf 4.6; so about 4 h a life at Max on a quiet box, computed (6 h 01 min measured on a busy one). Memory flat over 6 h (reports/web_life.md)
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
- Carried flags: [M1-TP, 2026-12-22] docs/agent/readouts.md:235 names milestones/m0/logs/loop_times.jsonl; the harness writes M1's since M1-TE1 (its finding, not acted on) · [M1-TC1, 2026-12-27] the handoffs since M1-TE1 your Read names are now stubs of one line here: their full text is in milestones/m1/plan_archive.md and plan_archive_2.md, each under its own id · [M1-T11b, 2026-12-27] docs/agent/readouts.md § The ledger does not name `angular` (m1_contrat.md §2.1), and testing.md's rows for `ledger` (11 cases) and `summary` (8) are to update · [M1-T13, 2026-12-27] docs/agent/running.md § Headless and sr-app's usage line lack `--spin`; architecture.md's scene file and summary.json lack `spin` (m1_contrat.md §3.4); testing.md's rows for `preset_cloud` (8 cases) and `scene` (10) are to update · [M1-V3, 2026-12-28] docs/agent/testing.md: nine rows are behind the harness; besides the four named above, edits (31 cases), capture (10 plants, 25 steps), ui_tools (29), ui_presets (9) and ui_star (32), each with its new plants unnamed. tasks/M1-V1_probe/rows.py lists them in under a second: 0 off when you are done (reports/v3.md, O1)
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
