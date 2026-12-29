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
| M1-T17 | BUILD | One number for how far a whole run is, in the loop and in the sweep | AFTER M1-V3 | DONE (2026-12-28 20:18) |
| M1-D36 | BUILD | `warp` goes red when the card is busy: it compares frame counts | AFTER M1-V3 | DONE (2026-12-28 20:57, started 20:24) |
| M1-TC2 | MOVE | Compaction — the 14 DONE blocks at Phase 2's close | AFTER M1-V3 | DONE (2026-12-28 20:59, started 20:58) |
| M1-TG2 | PLAN | Task generation — Phase 3: the glowing disk and the bent light | AFTER M1-TG1's phase | DONE (2026-12-28 21:20, started 21:04) |
| M1-TB3 | PLAN | Task-size and rating re-run — Phase 3's blocks | AFTER M1-TG2 | DONE (2026-12-28 21:40, started 21:23) |
| M1-T18 | BUILD | The path of light past the hole: its table and its check on the processor | AFTER M1-TB3 | DONE (2026-12-28 21:55, started 21:52) |
| M1-T19a | BUILD | The black hole seen from the side, drawn from the game's gas | AFTER M1-T18 | DONE (2026-12-28 22:58) |
| M1-T19b | BUILD | The side view's soft light, and its picture from a run with no window | AFTER M1-T19a | DONE (2026-12-29 10:33) |
| M1-D37 | BUILD | Single lit pixels inside the side view's black disc | AFTER M1-T19b | TODO |
| M1-T20 | BUILD | The side view in a corner of the game's world | AFTER M1-T19b | TODO |
| M1-TV3 | BUILD | UI/UX pass — the black hole on screen, and the lead's look at it | AFTER M1-T20 | TODO |
| M1-D33 | BUILD | The neutron star's «Core» still jumps: dense, cold matter does not conduct its heat away | AFTER M1-TG2 | TODO |
| M1-D3 | BUILD | One dark cell on the neutron star, a different one each time | AFTER M1-D33 | BLOCKED-D33 |
| M1-T12a | BUILD | What a hole swallows, 1 of 2: its turning motion on the CPU twin | AFTER M1-D3 | TODO |
| M1-T12b | BUILD | What a hole swallows, 2 of 2: booked on the graphics card and in the ledger | AFTER M1-T12a | TODO |
| M1-T15c | BUILD | The spin box set by the web page's address | AFTER M1-T12b | TODO |
| M1-T21 | BUILD | The friction of a disk: the law and its check against the textbook, on the processor | AFTER M1-T15c | TODO |
| M1-T22a | BUILD | Friction round a hole on the graphics card, off until the lead picks its strength | AFTER M1-T21 | TODO |
| M1-T22b | BUILD | A strength of friction for one run | AFTER M1-T22a | TODO |
| M1-T22c | BUILD | What friction costs a step, read by the script | AFTER M1-T22b | TODO |
| M1-T23 | BUILD | The heat friction makes, booked in the ledger | AFTER M1-T22c | TODO |
| M1-T24 | BUILD | How strong the friction is: the lead's pick, on pictures | AFTER M1-T23 | TODO |
| M1-T25 | BUILD | What the tools bring to the count of turning motion | AFTER M1-T24 | TODO |
| M1-T26 | BUILD | Stirring the gas, in the engine | AFTER M1-T25 | TODO |
| M1-T27 | BUILD | The Stir tool in the panel | AFTER M1-T26 | TODO |
| M1-T28 | BUILD | The view that shows motion, drawn | AFTER M1-T27 | TODO |
| M1-T29 | BUILD | The motion view's button, key and legend | AFTER M1-T28 | TODO |
| M1-TV4 | BUILD | UI/UX pass — the disk with its friction, the Stir tool, the motion view and the web page | AFTER M1-T29 | TODO |
| M1-V4 | CHECK | Validation — Phase 3: the glowing disk and the bent light | AFTER M1-TV4 | TODO |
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
and M1-T4 (M1-TB), M1-T12a (M1-TB2). Gates to builds: 15 to 49 (M1-TB3), one TG for each later phase among them. What a capture cannot show here: motion, timing, frame rate, input feel.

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
  seventeenth, «at rest» for a preset dropped with a spin, with the ledger terms, keys, flags and panel lines a spin adds, by M1-TG1, 2026-12-27; an eighteenth,
  what Phase 3 adds to the world's corner, the passes of a step with a hole, the ledger, the tools, the views and the keys, by M1-TG2, 2026-12-28.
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
- Next task: M1-D37 (Opus 5.6, high)
- Counters: T=30 · D=37 · V=4 · Q=0 · TI=0 · TJ=1 · TV=4 · TC=2 · TR=1 · TM=0 · TG=3 · R=3 · TE=1 · TD=1 · TB=3
- Open D/BLOCKED register: M1-D37 lit dots in the side view's black disc, TODO · M1-D33 the neutron star's core that jumps, TODO in Phase 3 · M1-D3 its dark cell, BLOCKED-D33 (tasks/M1-D3.md)
- Outstanding commit gates: none: Phase 2's is committed and pushed (0f4a8b71, 2026-12-28); Phase 3's comes with M1-V4
- Carryover: none from M1-V1: all three lives ended in the browser as on the desktop, 2026-12-27 (reports/web_life.md)
- Awaiting lead: when convenient, one notch of a real mouse wheel zooms one step (M1-R3 proved it only for a simulated one; the browser is the doubtful route, tasks/M1-R3.md) · pick among the UI choices of reports/review1.md § Triage rows 5, 9 to 13 (M1-TV1) · from the spin UI pass (M1-TV2, reports/review2.md § Triage rows 1, 3, 8): should «Spinning: the ending may differ» go once the first line reads «Black hole»? · a minimum window size, and the top bar in a narrow window? · an empty tick box you can see?
- Model ratings: 2026-12-28 by M1-TB3 (tasks/M1-TB3.md § Sizes and ratings); before it, 2026-12-27 by M1-TB2 (tasks/M1-TB2.md § Sizes and ratings) and 2026-12-22 by M1-TB (reports/size_pass.md § The rating)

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
- Status: DONE (2026-12-27 06:58, started 06:57) · archived by M1-TC2, 2026-12-28
- Handoff (one line): 53 DONE blocks of Phases 0 and 1 stubbed (51 plus M1-V1 and M1-D27): 832 lines verified byte for byte by the tool, into plan_archive.md (46) and plan_archive_2.md (7); against a copy taken before, no open block's text changed by the stubs. M1-TB's gate line stays under its stub. Plan 1227 → 607 lines, header 204/600 → 204/600, lint GO with 0 warnings (linux-pc). Flagged M1-T7 and M1-T10: handoffs are now in the archives. Repo facts: no duplicate found, 0 lines moved; its «pushed through e5280005» is stale (a MOVE does not reword; M1-TZ re-measures). D register unchanged (M1-D3). model=claude-sonnet-5-6 level=medium. Next: M1-T10 (Sonnet 5.6, medium).
- Full block: plan_archive_2.md § M1-TC1

## M1-T10 · Phase 1 is fit to go live — the commit and the push asked of you, then the ready line, then the word for the Tykun Games site · **BUILD** · Sonnet 5.6, medium · switch · (AFTER M1-TC1)
- Status: DONE (2026-12-27 07:04) · archived by M1-TC2, 2026-12-28
- Handoff (one line): Phase 1 closed: committed and pushed as f40c6230 on the lead's word, the ready line in milestones.md (Verify 1 to 4 GO, linux-pc; web 7/0, M1-T9's pass reused).
- Full block: plan_archive_2.md § M1-T10

> **Commit gate (lead) — Phase 1:** `git add -A && git commit -m "M1 Phase 1: the walks' flaws fixed, spin and the black hole decided" && git push`

# Phase 2 — spin that can be given, seen and counted (only on M1-TJ1's go)
Ordering note (E8 — M1-D3; M1-TG1, 2026-12-27, the lead: «After the picture (Recommended)»): M1-D3, here since 2026-12-22, moved on to Phase 3 by
`plan.py move`, under M1-D33, the cores that conduct. Phase 2 holds what the picture needs, and the warning line.
Ordering note (E8 — M1-T12a, M1-T12b, M1-T15c; M1-TB2, 2026-12-27, the lead: «Swallowed count + web (Recommended)»): what a hole swallows and the
web page's `spin=on`, not needed for the picture, wait in Phase 3 after M1-D3. Until then the count of turning motion has a gap once a hole forms.

## M1-TG1 · Task generation — Phase 2: spin · **PLAN** · Opus 5.6, xhigh · switch · (AFTER the Phase 1 commit gate)
- Status: DONE (2026-12-27 10:25, started 07:51) · archived by M1-TC2, 2026-12-28
- Handoff (one line): Phase 2 is planned and nothing is built. End date written: 2027-01-06. Filed: M1-TB2, M1-T11 to M1-T16 (T15 cut in two), M1-TV2, M1-V3; clauses §1.9, §1.10, §2.1, §3.4 and four gates in m1_contrat.md; detail in tasks/M1-TG1.md.
- Full block: plan_archive_2.md § M1-TG1

## M1-TB2 · Task-size and rating re-run — Phase 2's blocks and the cores that conduct · **PLAN** · Opus 5.6, xhigh · switch · (AFTER M1-TG1)
- Status: DONE (2026-12-27 12:13, started 10:55) · archived by M1-TC2, 2026-12-28
- Handoff (one line): Phase 2's blocks and M1-D33 are sized and rated again; nothing is built. Three were too big and are cut, on the lead's «Cut all three (Recommended)»: M1-T11 → T11a, T11b · M1-T12 → T12a, T12b · M1-T15b → T15b, T15c. On «Swallowed count + web (Recommended)», T12a, T12b and T15c stand in Phase 3, after M1-D3. Verify 1: `plan.py lint` GO, 0 failed [ALREADY RUN — PASS on linux-pc].
- Full block: plan_archive_2.md § M1-TB2

## M1-T11a · The game's own binary kept aside, and the script that reads R25's two step limits · **BUILD** · Sonnet 5.6, high · switch · (AFTER M1-TB2)
- Status: DONE (2026-12-27 14:55) · archived by M1-TC2, 2026-12-28
- Handoff (one line): Built: build/r25/base + base.txt (f08cbb0d, crates and assets clean before the build) and tasks/M1-T11a_probe/r25.sh (--judge, --card <5090|4000>).
- Full block: plan_archive_2.md § M1-T11a

## M1-T11b · Turning motion counted: the gas, the holes, the edge and the hold · **BUILD** · Opus 5.6, high · switch · (AFTER M1-T11a)
- Status: DONE (2026-12-27 18:06, started 17:32) · archived by M1-TC2, 2026-12-28
- Handoff (one line): summary.json's ledger records and the observers' snapshot carry `angular` {grid, sinks, escaped, held, invariant} beside `momentum`, from the summary block's word 47 and `take_booked`'s new `Booked` struct; older ones read 0. Verify 1 GO 11, 8, 4, 24 cases; Verify 2 `ledger-turn-no-escaped` RED; Verify 3 four OK on quiet cards, changes -0.33 to +0.04 % (5090 and Quadro, linux-pc). G-TURN: the invariant moves 0.03 % inside the world, 0.07 % leaving by an edge (band 0.5 %).
- Full block: plan_archive_2.md § M1-T11b

## M1-T13 · A star's cloud that turns, in a scene file and in a run without a window · **BUILD** · Opus 5.6, high · switch · (AFTER M1-T11b)
- Status: DONE (2026-12-27 19:20, started 19:11) · archived by M1-TC2, 2026-12-28
- Handoff (one line): a preset's cloud can turn (m1_contrat.md §1.9): `"spin"` in a scene file's preset, `headless --spin` (β 0.01), `spin` in summary.json. Verify 1 GO 8, 10, 5 cases; Verify 2 `preset-spin-double` and `scene-spin-ignored` RED; Verify 3 the Giant's first `angular.grid` 1.56422 × 10⁶, 0.014 % off (RTX 5090, linux-pc). The turning is within 0.015 % of (2/5) M a² Ω for all three stars; at β 1 it balances the grid's gravity within 0.41 % (band 2 %). Without a spin, M0's bits, against fingerprints taken before the first edit.
- Full block: plan_archive_2.md § M1-T13

## M1-T14 · A turning star dropped into a running game · **BUILD** · Sonnet 5.6, high · switch · (AFTER M1-T13)
- Status: DONE (2026-12-27 20:42, started 20:35) · archived by M1-TC2, 2026-12-28
- Handoff (one line): a running game can take a turning star: `Edit::drop_preset_spinning(preset, mass, β, cell, …)`, Ω and the cloud's centre in the drop record's words 21–23, the gas landing with its velocity (m1_contrat.md §1.9). The app does not call it yet (M1-T15a).
- Full block: plan_archive_2.md § M1-T14

## M1-T15a · The box «Make it spin» above the three stars · **BUILD** · Sonnet 5.6, high · switch · (AFTER M1-T14)
- Status: DONE (2026-12-27 22:22) · archived by M1-TC2, 2026-12-28
- Handoff (one line): [linux-pc, model=claude-sonnet-5-6 level=high] «Make it spin» and its note sit above the three stars, off at start: `PresetCommand::Spin(on)`, `Presets::spin_share()` read by `Sim::place` at the click, now through `drop_preset_spinning`. `placed()` keeps the box (it reset the whole state). Strings and §4.1 rows in.
- Full block: plan_archive_2.md § M1-T15a

## M1-D34 · `smoke` refuses `game-offscreen` on the port `game-xvfb` just left · **BUILD** · Opus 5.6, high · switch · (AFTER M1-T15a)
- Status: DONE (2026-12-28 00:14) · archived by M1-TC2, 2026-12-28
- Handoff (one line): `smoke` is GO on linux-pc, twice in a row, 4 of 4 services ready. Two faults, one behind the other.
- Full block: plan_archive_2.md § M1-D34

## M1-T15b · The spin box set by a capture script · **BUILD** · Sonnet 5.6, high · switch · (AFTER M1-T15a)
- Status: DONE (2026-12-28 02:30, started 02:25) · archived by M1-TC2, 2026-12-28
- Handoff (one line): Capture action {"spin": true|false} sets «Make it spin» through the box's own door (PresetCommand::Spin); a non-boolean is refused by name. Step `spin` is last in actions.json (25 steps), so no dropped star turns; check.sh reads the left panel against drop-no-room's. Plant capture-spin-ignored; running.md row and counts.
- Full block: plan_archive_2.md § M1-T15b

## M1-T16 · «Spinning: the ending may differ» under a spun star's «Fate» · **BUILD** · Sonnet 5.6, high · switch · (AFTER M1-T15b)
- Status: DONE (2026-12-28 02:42) · archived by M1-TC2, 2026-12-28
- Handoff (one line): A star dropped with a spin reads «Spinning: the ending may differ» right under «Fate»; Verify 1 (ui_star 32, strings 3; first NO-GO, a compile error in remnant.rs's test, fixed) and Verify 2 (both new plants RED) on linux-pc.
- Full block: plan_archive_2.md § M1-T16

## M1-TV2 · UI/UX pass — the spin box, the turning star and its warning · **BUILD** · Sonnet 5.6, high · switch · (AFTER M1-T16)
- Status: DONE (2026-12-28 12:39) · archived by M1-TC2, 2026-12-28
- Handoff (one line): 30 captures in images/tv2/, each with a verdict (tasks/M1-TV2.md); the lead's page: images/tv2/review.html, 7 flagged; remarks: an Opus agent (high) at the lead's word, 36, in reports/review2.md with the triage.
- Full block: plan_archive_2.md § M1-TV2

## M1-D35 · The left panel no longer fits its window since the spin box · **BUILD** · Sonnet 5.6, high · switch · (AFTER M1-TV2)
- Status: DONE (2026-12-28 13:02, started 12:52) · archived by M1-TC2, 2026-12-28
- Handoff (one line): Left panel scrolls (desktop.rs `left_panel`); Verify 1 ui_tools 29/0, plant tools-no-scroll red (10/10); Verify 2 capture actions GO; box laserax-ai.
- Full block: plan_archive_2.md § M1-D35

## M1-V3 · Validation — Phase 2: spin · **CHECK** · Opus 5.6, xhigh · switch · (AFTER M1-TV2)
- Status: DONE (2026-12-28 20:01, started 15:19) · archived by M1-TC2, 2026-12-28
- Handoff (one line): DEFECTS(1), M1-D36, blocks nothing: Phase 2 can close (linux-pc). R25 none over: Giant +0.05 / -0.09 %, Sun-like -0.06 / -0.04 % (5090 / Quadro), drawing and friction Phase 3's.
- Full block: plan_archive_2.md § M1-V3

## M1-T17 · One number for how far a whole run is, in the loop and in the sweep · **BUILD** · Sonnet 5.6, high · switch · (AFTER M1-V3; asked by the lead, 2026-12-28)
- Status: DONE (2026-12-28 20:18) · archived by M1-TC2, 2026-12-28
- Handoff (one line): Every scoped run's, loop's and sweep's `progress:` line and `<task>.progress` now start `~73 % · 8/145`: elapsed / (elapsed + ETA), at most 99 while anything runs; a sweep counts scopes and its campaign line adds `19/68 bugs caught`. Proposal M1-T17 `asked` (tools/pb/proposals/).
- Full block: plan_archive_2.md § M1-T17

## M1-D36 · `warp` goes red when the card is busy: it compares frame counts · **BUILD** · Sonnet 5.6, high · switch · (AFTER M1-V3; filed by M1-V3)
- Status: DONE (2026-12-28 20:57, started 20:24) · archived by M1-TC2, 2026-12-28
- Handoff (one line): `the_clocks_really_differ` reads what each clock did (`at_max`, N_max planned, idle frames), no load-set count or most-steps; plant `bench-deaf-clock`; desc in verify.json. Detail tasks/M1-D36.md.
- Full block: plan_archive_2.md § M1-D36

## M1-TC2 · Compaction — the 14 DONE blocks at Phase 2's close · **MOVE** · Sonnet 5.6, medium · switch · (AFTER M1-V3; filed by M1-V3)
- Status: DONE (2026-12-28 20:59, started 20:58)
- Read: this file (rules + this task) + milestones/m1/plan_archive_2.md as the shape to keep
- Deliver: `plan.py stub` over the 12 DONE blocks of Phase 2 (M1-TG1, M1-TB2, M1-T11a, M1-T11b, M1-T13, M1-T14, M1-T15a, M1-D34, M1-T15b, M1-T16, M1-TV2, M1-D35), M1-TC1 and M1-T10, and M1-V3, M1-T17 and M1-D36 if DONE → Verify 1 · the Pipeline state still a register of pointers → Verify 1 · every moved line diffed byte for byte, counts reported, `plan.py header` before and after in the handoff → none — read by M1-TG2
- Verify: 1. `python3 tools/pb/plan.py lint --plan milestones/m1/m1_implementation_plan.md` · Pass: GO, no «stub it» warning, the header within budget · Fail: NO-GO, a TODO block touched, a rule reworded or a fact dropped
- Adversarial: a handoff a later block still reads. M1-TG2's Read and flags name Phase 2's handoffs: flag it the archive's file for each one you stub. The Phase 2 commit gate line and the two ordering notes stay where they stand.
- Handoff: 17 DONE blocks stubbed (Phase 2's 12, TC1, T10, V3, T17, D36): 261 lines moved into plan_archive_2.md, verified byte for byte by the tool and against a copy taken before; gates, ordering notes and phase titles identical. Plan 932 → 739 lines, header 224/600 → 224/600, lint GO, 0 warnings (linux-pc). M1-T10's Phase 1 gate line stays under its stub. M1-TG2 flagged with the archive's file (its only change). Pipeline state: next task and commit-gate line updated. The Phase 2 commit also carries M1-T17 and M1-D36, landed after M1-V3's sweep. Log: logs/M1-TC2.log. model=claude-sonnet-5-6 level=medium. Next: the lead's Phase 2 commit gate, then M1-TG2 (Opus 5.6, xhigh).

> **Commit gate (lead) — Phase 2:** `git add -A && git commit -m "M1 Phase 2: spin given at the drop, and counted" && git push`

# Phase 3 — the disk's friction and the hole's look (only on M1-TJ1's go)
Ordering note (E8 — M1-D33, M1-D3; M1-TG1, 2026-12-27, the lead: «After the picture (Recommended)»): M1-TG2 files the window's blocks, its look
and the capture the lead sees, above M1-D33; then M1-D33 and M1-D3; then friction, the Stir tool and the motion view below them.
M1-TB2, 2026-12-27: M1-T12a, M1-T12b and M1-T15c stand right after M1-D3 (the lead: «Swallowed count + web (Recommended)»); friction goes below them.
M1-TG2, 2026-12-28: the picture is M1-T18 to M1-TV3, where the lead sees it on screen and R25's step limits are read before M1-D33's conduction. Friction is M1-T21
to M1-T24, its strength the lead's pick. The Stir tool and the motion view, M1-T25 to M1-T29, run «if days are left»: M1-T25 asks the lead if it starts after 2027-01-06.

## M1-TG2 · Task generation — Phase 3: the glowing disk and the bent light · **PLAN** · Opus 5.6, xhigh · switch · (AFTER M1-TG1's phase)
- Status: DONE (2026-12-28 21:20, started 21:04)
- Carried flags: [M1-TJ1, 2026-12-22] the lead's go, 2026-12-22: «Go, picture first (Recommended)»; look C, «we go with c» (reports/stop_or_go.md). File the window's blocks first, then friction, then the Stir tool and the motion view, if days are left. Friction: M1-R1a's F2, the α law, explicit, within 64 cells of a hole, not run at all where there is no hole; its strength is the lead's pick, on pictures, α 0 among them. On the 1 % spin's own disk α 0.1 added 12 % light and left 61 sb turning against 88 after 20 t.u. (one run each). Until friction is in, the disk's glow is the heat of gas falling in: physics, not drawing · [M1-TG1, 2026-12-27] the days (tasks/M1-TG1.md § The days): to the picture about 10 builds, 22 fixes at M0's ratio and 7 gates, 39 tasks, 9.8 days at M0's pace of 4.0 a day, against 10. Nothing to spare at that pace; 3.5 days at Phase 1's 11 a day. Keep the window at three builds or fewer. At 4 a day Phase 2 closes by 2027-01-02: later than that, tell the lead before you file · [M1-TG1, 2026-12-27] the order (the lead, 2026-12-27, «After the picture (Recommended)»): the window's blocks and the capture the lead sees, filed above M1-D33, then M1-D33 and M1-D3, then friction, the Stir tool, the motion view. The Stir tool's block books in the count of turning motion what the tools bring or take (m1_contrat.md §2.1, not counted yet). Read R25's +2 % before M1-D33 lands: its conduction costs a step about 13 % on a neutron star, and that is not spin's · [M1-TB2, 2026-12-27] M1-T12a, M1-T12b and M1-T15c stand after M1-D3: file friction below them, and give your TV one look at the web page with `spin=on`. The days (tasks/M1-TB2.md § The days): 36 tasks to the picture, 9.0 days at 4.0 a day, 3.3 at 11; this replaces the 39 and 9.8 above · [M1-TB2, 2026-12-27] M1-TB2 cut three of M1-TG1's blocks, each for files it had not counted. Count from the code, not from the clause: grep every place that builds by hand a struct you add a field to (3 files missed in M1-T11), every test that asserts a list's length (tests/gpu/ledger.rs, missed in M1-T12), and the script that lists a check's cases (tests/web/check.sh, missed in M1-T15b). And a block's start state must be makeable on its own day: M1-T11's turning cloud needed a scene key only M1-T13 adds · [M1-TV2, 2026-12-28] from the spin UI pass (reports/review2.md, rows 4, 5, 7; tasks/M1-TV2.md): in a spun Giant's life no still shows turning (two zoom-8 frames 12 steps apart differ by 4 grey levels at most) and Glow at zoom 1 shows nothing by the hole after step 21,000 · the hole is a plus sign, spun or not · the gas round the spun hole is lopsided, spikes in the upper half only (images/tv2/hole-21000-z8-density.png), cause not measured: look before a disk is drawn on it · [M1-V3, 2026-12-28] the spun Giant's life from the game's own cloud is on disk: build/m1-v3/giant/dumps, 20 dumps, every 1,000 steps and s_19320 at its ending (RTX 5090, headless --spin). The hole forms at step 9,480; s_10000 has the most turning gas (123 sb), s_19320 87 sb, half the gas within 64 cells then within 7 cells of the hole. In it the gas round the hole is not lopsided, so the streaks of M1-TV2's captures belong to the window's drop or its drawing, not measured which: tasks/M1-V3_probe/lopsided.py reads any dump (reports/v3.md) · [M1-TC2, 2026-12-28] Phase 2's blocks are stubs now: their full text and handoffs are in milestones/m1/plan_archive_2.md § M1-<id>, for M1-TG1, TB2, T11a, T11b, T13, T14, T15a, D34, T15b, T16, TV2, D35, V3, T17 and D36 (and TC1, T10)
- Read: this file (rules + Phases 2 and 3) + m1_rules.md § R25 + reports/{stop_or_go,spin_disk,hole_look}.md
- Deliver: PLAYBOOK §2.2's TG for Phase 3 alone: the friction law with its oracle (R8), its heat in the ledger, the look the lead picked, their TV, and a closing V that reads R25's four limits before its sweep, the +10 % over both phases together → Verify 1 · every block's `Read:` names m1_rules.md § R25 → Verify 2 · the blocks counted against the days left to R25's end date, and where they do not fit the lead is told before anything is built → none — the lead's word
- Verify: 1. `python3 tools/pb/plan.py lint --plan milestones/m1/m1_implementation_plan.md` · Pass: GO · Fail: NO-GO.
  2. `sed -n '/^# Phase 3 /,/^# Phase 4 /p' milestones/m1/m1_implementation_plan.md | grep -E "^- Read:" | grep -vc "R25"` · Pass: 0 · Fail: any block that does not read R25
- Adversarial: a glow painted on rather than earned. The disk's colour comes from the friction's heat, or the block says it is drawing.
- Handoff: Phase 3 is planned, nothing is built: 17 blocks filed, M1-TB3 to M1-TV3 for the picture above M1-D33, then friction (M1-T21 to T24), Stir and the motion view (T25 to T29), M1-TV4 and M1-V4. Contract: §1.11 to §1.14, §2.2, §3.5, six §5 rows, three §0.3 rows (mirrored in Superseded).
  Verify 1 lint GO, 0 failed; Verify 2 reads 0 [ALREADY RUN — PASS on linux-pc].
  Days: 11 tasks to the picture, 2.8 days at M0's 4 a day, against 8.4 left: it fits. All of Phase 3 is 61 tasks at M0's rate of fixes, 13 January; so M1-T25 asks the lead if it starts after 2027-01-06.
  Choices of mine, cheap to undo, nothing asked: the side view's corner, caption and fold, friction round every hole, Stir's strength and key, the motion view's colours and key. The lead sees them in M1-TV3 and M1-TV4.
  Deviation: a ring's spread cannot grade friction (it widens from 5.3 to 12.1 cells by pressure alone), so the blocks grade the turning passed across a radius, from the same 1974 paper. That paper's text was not opened here: M1-T21 opens it.
  Measured, not a D: the streaks of M1-TV2 come only from a life played in the window; a headless drop at the same cell is even to 1.5 %. Cause not found; M1-TV3 looks again. NOT PROVEN (source only): sizes, and the side view's cost with its bleed.
  R25: 2026-12-28, inside the end date, no step timed. Detail: tasks/M1-TG2.md. model=claude-opus-5-6 level=xhigh.
  Next: M1-TB3 (Opus 5.6, xhigh).

## M1-TB3 · Task-size and rating re-run — Phase 3's blocks · **PLAN** · Opus 5.6, xhigh · switch · (AFTER M1-TG2)
- Status: DONE (2026-12-28 21:40, started 21:23)
- Read: this file (rules + Phase 3) + m1_rules.md § R25 + PLAYBOOK.md §0 (the rubric) and §2.1 (TB) + tasks/M1-TG2.md § The size table + tasks/M1-TB2.md § Sizes and ratings
- Deliver: PLAYBOOK §2.1 step 2 over M1-T18 to M1-V4, the re-run that filing three blocks or more fires: every path of a `Deliver:` checked on the disk, or marked new, and counted from the code, the splits applied, each block rated by the rubric with its reason named, and no plant, string or scope used before the block that adds it → Verify 1 (the edits) · the table in tasks/M1-TB3.md → none — the record M1-TG3 reads
- Verify: 1. `python3 tools/pb/plan.py lint --plan milestones/m1/m1_implementation_plan.md` · Pass: GO · Fail: NO-GO
- Adversarial: a split above M1-TV3 is a day taken from the picture. Keep the side view at three builds unless a test of §2.1 fails, and name the test.
- Handoff: Phase 3's blocks are sized and rated, two of them cut, nothing built. Verify 1 lint GO, 0 failed [ALREADY RUN — PASS on linux-pc].
  Cut, both by the lead's answer: M1-T19 (about 780 new lines against 600) into M1-T19a, the drawing, and M1-T19b, its soft light and the headless picture; M1-T22b (a schema and a script) into M1-T22b, the key, and M1-T22c, r25.sh's cost reading. The Adversarial's three builds are four: the test that fails is the size.
  Days: 12 tasks to the picture, 3.0 days at 4 a day, against 8.4 left. Ratings: none of M1-TG2's moved; new M1-T19b and M1-T22c are Sonnet 5.6, high.
  Mine, cheap to undo: the motion view's key is M, not F5, which reloads the browser's page and loses the world (contract §1.14; read in eframe's source, not tried).
  Corrected in the blocks: a plant's name that no scope would pick up (M1-T28), three scopes missing from M1-T24's Verify, one Read past a file's end, places that build a struct by hand (M1-T12b, T20, T22b, T25). Contract: §1.11, §1.14, §3.5, G-LENS and G-MOTION, one Superseded row.
  Not acted on: M1-T22a stands at about 625 lines, its split named in its flags. NOT PROVEN (source only): every size. M1-TG2's sizing defect is flagged to M1-TG3.
  R25: 2026-12-28, inside the end date, no step timed. Detail: tasks/M1-TB3.md. model=claude-opus-5-6 level=xhigh.
  Next: M1-T18 (Sonnet 5.6, high).

## M1-T18 · The path of light past the hole: its table and its check on the processor · **BUILD** · Sonnet 5.6, high · switch · (AFTER M1-TB3)
- Status: DONE (2026-12-28 21:55, started 21:52)
- Carried flags: [M1-TG2, 2026-12-28] measured on the prototype's own code (logs/M1-TG2.probe.log): one RK4 step an entry gives the table of 24 steps within 1.5 × 10⁻⁷, with not one entry's fate changed, 3 million evaluations in all, so it can be made at the start of the game. At b = 100 M_d the light bends by 0.04122 against the formula's 0.04118; rings at 6, 10, 20 M_d show at 6.93, 10.96, 20.98 · [M1-TB3, 2026-12-28] name the plant's patch by its own path in `lens_path`'s `paths`, not `lens-*.patch`: M1-T19a's scope `lens` has patches of that name too, and a shared glob makes each scope re-run on the other's
- Read: this file (rules + this task) + m1_rules.md § R25 + m1_contrat.md §1.11 and §5's G-LENS + tasks/M1-R2_probe/build_tables.py + crates/sr-physics/src/reference/mod.rs:1-40
- Deliver: crates/sr-physics/src/reference/lens.rs (new), in f64: §1.11's table (handed out in f32), the reading between its entries, the sheet's three meetings for a point of the picture, and the shift g → Verify 1 · six cases there, one for each of G-LENS's lines on the twin, none of them the code against itself → Verify 1 · its line in src/reference/mod.rs, tests/plants/lens-half-bend.patch (new, 3u² read as 1.5u²) and the scope `lens_path` in tools/pb/verify.json (`bash tests/cpu.sh sr-physics reference::lens`) → Verify 2
- Verify: 1. `python3 tools/pb/verify.py lens_path --task M1-T18` · Pass: GO, 6 cases · Fail: NO-GO.
  2. `python3 tools/pb/verify.py --redarm lens_path --task M1-T18` · Pass: `lens-half-bend` RED · Fail: GREEN
- Adversarial: a table checked against the code that made it. The bend at 100 M_d, the edge at 3√3 M_d and g = √(1 − 3M_d / r) are formulas from outside: the cases read those.
- Handoff: DONE (linux-pc, model=claude-sonnet-5-6 level=high). New crates/sr-physics/src/reference/lens.rs: Table (1,536 × 512 f32, under 10 ms to build) + read, path, meetings, shift, EYE; scope lens_path GO 6/6, red-arm lens-half-bend RED (4 cases; no-hole and orbit-g do not read the equation). R25 read before the first edit: 2026-12-28 against 2027-01-06, last figures (M1-V3) none over. Deviation: G-LENS's 100 M_d bend is read on the integrator path(100), since the contract's formula past 60 M_d is first order (about 3 % under, picture as §1.11 says); the sixth case (five G-LENS lines) is a path read between rows against u² − 2u³ = (M_d/b)². Not acted on: a ray within 0.03 M_d under 3√3 that shows nothing can read sky, not black (under a pixel, the prototype too). Detail: tasks/M1-T18.md. Next: M1-T19a (Sonnet 5.6, high).

## M1-T19a · The black hole seen from the side, drawn from the game's gas · **BUILD** · Sonnet 5.6, high · switch · (AFTER M1-T18)
- Status: DONE (2026-12-28 22:58)
- Carried flags: [M1-TB3, 2026-12-28] cut from M1-T19, which counted about 780 new lines (the lead: «Two blocks, before picture (Recommended)»): M1-T19b adds Glow's bleed and the picture a headless run writes. Keep the picture without its bleed callable alone, as `Renderer::render_cells` is beside `Renderer::render` (crates/sr-engine/src/render.rs:537-550): your six cases read that one, before and after M1-T19b · [M1-TB3, 2026-12-28] name the plant's patch by its own path in `lens`'s `paths`, not `lens-*.patch`: M1-T18's scope `lens_path` has one of that name too · [M1-TG2, 2026-12-28] a shader may bind 8 storage buffers. This pass needs six: the hydro planes, two of species, the EOS table, the path table; the hole's place and mass come in a uniform. The state before (slow motion's) would add three, so it is left out (§1.11) · [M1-TG2, 2026-12-28] render.wgsl already holds the cell's reading, its temperature in kelvins, Glow's colours and its dimming: compile lens.wgsl with it in front, as it is compiled with eos.wgsl, rather than copy them · [M1-TG2, 2026-12-28] the prototype counted the gas's own mass in the circular speed; §1.11 leaves it out (1.3 % of that speed at most within 25 cells, on M1-V3's dumps of steps 10,000, 12,000 and 19,320) · [M1-T18, 2026-12-28] lens.rs gives the table (Table::new, Table.u, row i = b_of(i); LEFT −1, FELL 1), Table::read (lens.wgsl's reading mirrors it), meetings(table, x, y, EYE, m_d) with its fell flag, and shift(x, r, theta, m_d, turn). Yours to add: M_d = 1.5 × m / 7,000 cells, turn = gas speed over the circular speed about the hole alone (r_acc), whether a meeting shows, the colour (tasks/M1-T18.md)
- Read: this file (rules + this task) + m1_rules.md § R25 + m1_contrat.md §1.11 and §5's G-LENS + tasks/M1-R2_probe/lens.wgsl + crates/sr-engine/src/render.rs:300-560 + crates/sr-engine/shaders/render.wgsl + M1-T18's handoff
- Deliver: crates/sr-engine/src/lens.rs and crates/sr-engine/shaders/lens.wgsl (new): §1.11's picture without its bleed, of a given hole into a texture of a given size, from the state, the Glow setting and M1-T18's table → Verify 1 · crates/sr-engine/tests/gpu/lens.rs (new), six cases: the picture against the twin's, the black disc's radius, the bright side and its swap, no gas, a frame widened for a heavy hole, and `the_cost`, which prints the median of 200 draws at 320 × 190 with its adapter → Verify 1, 3 · one line each in src/lib.rs and tests/gpu/main.rs, tests/plants/lens-doppler-sign.patch (new) and the scope `lens` in tools/pb/verify.json → Verify 2
- Verify: 1. `python3 tools/pb/verify.py lens --task M1-T19a` · Pass: GO, 6 cases · Fail: NO-GO.
  2. `python3 tools/pb/verify.py --redarm lens --task M1-T19a` · Pass: `lens-doppler-sign` RED · Fail: GREEN.
  3. `SR_TEST_ADAPTER="Quadro RTX 4000" bash tests/gpu.sh lens physics the_cost` · Pass: under 1 ms, printed beside the Quadro's name · Fail: 1 ms or more, R25's stop
- Adversarial: a glow painted on rather than earned. Every colour of the picture comes from a cell's own temperature and density, or from the sky; the case with no gas reads it.
- Handoff: DONE (linux-pc, model=claude-sonnet-5-6 level=high). New lens.rs and lens.wgsl: `Lens::render_rays` draws §1.11's picture without its bleed; six GPU cases, scope `lens` GO 6/6, red-arm lens-doppler-sign RED; twin within 0.63 levels; the_cost 0.156 ms on the Quadro RTX 4000 (limit 1 ms), 0.026 ms on the RTX 5090; G-LENS picture lines on hand-made worlds, a star's own disk NOT PROVEN (synthetic). Deviations: render.rs, outside Deliver, gains `lens_bindings` and a pub(crate) shader source; the gas's turn is read relative to the hole's velocity; the pass binds 8 of 8 storage buffers (the state before's three slots hold the current state); about 800 new lines in 8 files against 600 in 6, mostly the test. Detail: tasks/M1-T19a.md. Next: M1-T19b (Sonnet 5.6, high).

## M1-T19b · The side view's soft light, and its picture from a run with no window · **BUILD** · Sonnet 5.6, high · switch · (AFTER M1-T19a)
- Status: DONE (2026-12-29 10:33)
- Carried flags: [M1-TB3, 2026-12-28] cut from M1-T19 (the lead: «Two blocks, before picture (Recommended)»), so that the first picture the lead judges has its soft light · [M1-TG2, 2026-12-28] the prototype's bleed ran on one texel a cell, six cells wide; Glow's struct run as it is on this picture would make it one cell wide. Draw the picture once more at one texel a cell, 50 × 30, run Glow's passes on that and add what they give to the full picture · [M1-TB3, 2026-12-28] `Glow` is private to crates/sr-engine/src/render.rs (354-420) and its last pass writes into a target of the cells' own size: open there what you need, `views` and `glow` unmoved · [M1-TB3, 2026-12-28] tests/gpu/frames.rs:83 stops on any file of `frames/` not named `f_<step>.png`: its worlds hold no hole, so an `h_` file there means one was written with no hole · [M1-TB3, 2026-12-28] `the_cost` draws the picture the game will draw: it takes the bleed in here · [M1-T19a, 2026-12-28] Lens::render_rays(&Renderer, &Sink, target, encoder, timestamps) is the picture without its bleed and what the six cases read: add Lens::render around it, leave it callable alone. Its pass has no free storage buffer (8 of 8). the_cost (0.156 ms on the Quadro) times that pass alone, so the bleed's cost is not yet read (tasks/M1-T19a.md)
- Read: this file (rules + this task) + m1_rules.md § R25 + m1_contrat.md §1.11, §3.5 and §5's G-LENS + crates/sr-engine/src/render.rs:350-560 + crates/sr-engine/shaders/glow.wgsl + crates/sr-engine/src/headless.rs:785-860 and 1290-1320 + crates/sr-engine/tests/gpu/glow.rs:1-20 and 146-235 + M1-T19a's handoff
- Deliver: §1.11's bleed on the side view, in crates/sr-engine/src/lens.rs and shaders/lens.wgsl, with what src/render.rs must open → Verify 1, 3 · `frames/h_<step>.png` in src/headless.rs → Verify 4 · one case more in crates/sr-engine/tests/gpu/lens.rs, the bleed against the CPU model of tests/gpu/glow.rs run at one texel a cell, and not one level added where no part is bright enough for Glow → Verify 1 · tests/plants/lens-bleed-narrow.patch (new, the bleed run on the picture's own pixels) and tools/pb/verify.json (`lens` expects 7) → Verify 2
- Verify: 1. `python3 tools/pb/verify.py lens frames glow views --task M1-T19b` · Pass: GO, 7, 6, 10 and 16 cases · Fail: NO-GO.
  2. `python3 tools/pb/verify.py --redarm lens --task M1-T19b` · Pass: both plants RED · Fail: one GREEN.
  3. `SR_TEST_ADAPTER="Quadro RTX 4000" bash tests/gpu.sh lens physics the_cost` · Pass: under 1 ms with the bleed, printed beside the Quadro's name · Fail: 1 ms or more, R25's stop.
  4. `build/target/release/sandbox-reactions headless --scene preset:giant --load-dump build/m1-v3/giant/dumps/s_12000.bin --steps 1 --frames-every 1 --adapter "RTX 5090" --out build/m1-t19b` after a release build · Pass: one `frames/h_*.png`, looked at beside images/r2/C_window.png's third panel: a black disc, gas over and under it, one side brighter, soft light round the brightest gas · Fail: none, or a hole with no gas round it
- Adversarial: a soft light that lights the black disc from nothing. The bleed comes from gas the picture already shows, and with no gas the picture stays M1-T19a's, bit for bit.
- Handoff: DONE (linux-pc, model=claude-sonnet-5-6 level=high). Lens::render adds Glow's bleed at one texel a cell; headless writes frames/h_<step>.png. lens frames glow views GO 7/6/10/16; both lens plants RED; bleed within 0.64 levels of its CPU model, dim and no gas byte for byte; the_cost with it 0.171 ms on the Quadro RTX 4000 (limit 1 ms). Picture: black disc, gas over and under, right side brighter; the soft light is faint there (at most 7 levels of 255). Deviations: the bleed is a second pass over the stored picture; past a 64,000 sb hole at 320 px its texels exceed a cell; frames-off-by-one re-cut, arm owed to the V. Filed M1-D37 (lit dots in the black disc, from M1-T19a's ray pass); it sits next by the plan's rule, `plan.py move` puts it after M1-T20 if the picture on screen comes first. Detail: tasks/M1-T19b.md. Next: M1-D37 (Opus 5.6, high).

## M1-D37 · Single lit pixels inside the side view's black disc · **BUILD** · Opus 5.6, high · switch · (AFTER M1-T19b; filed by M1-T19b)
- Status: TODO
- Carried flags: none
- Caused by: M1-T19a
- Files: crates/sr-engine/shaders/lens.wgsl (`lens_u`, `lens_trace`), crates/sr-physics/src/reference/lens.rs (the twin's reading, not opened by M1-T19b), crates/sr-engine/tests/gpu/lens.rs
- Read: this file (rules + this task) + m1_contrat.md §1.11 and §5's G-LENS + tasks/M1-T19a.md + tasks/M1-T19b.md § The dots
- Symptom: on the Giant of build/m1-v3 at step 12,001 the black disc holds single lit pixels on black (37 counted; 47 without the bleed, which lifts some out of the count), up to 54 of 255, between 1.3 and 4.3 M_d from the centre, well inside the shadow (5.2 M_d). Repro: `build/target/release/sandbox-reactions headless --scene preset:giant --load-dump build/m1-v3/giant/dumps/s_12000.bin --steps 1 --frames-every 1 --adapter "RTX 5090" --out build/m1-d37`, then `python3 milestones/m1/tasks/M1-T19b_probe/dots.py build/m1-d37/frames/h_12001.png 7717.75`
- Suspected cause: not measured. §1.11's table reading takes the nearest entry where one of the four has left or is inside; near u = ½ that may give a ray that falls in a meeting it does not have, just outside 2 M_d. The twin reads the table the same way and the test leaves edge pixels out, so G-LENS cannot see it
- Deliver: the cause, measured (which reading gives each dot), then its cure in the reading, twin first (R13), with a line in m1_contrat.md §0.3 if §1.11's reading changes → Verify 1, 2 · a case that counts such dots over thin gas all round the hole, and a plant (new) → Verify 1, 3
- Verify: 1. `python3 tools/pb/verify.py lens lens_path --task M1-D37` · Pass: GO, with the new case · Fail: NO-GO.
  2. the repro above · Pass: 0 single lit pixels · Fail: any. A dot that is the gas's own light closes the block N/A, with the measure that shows it.
  3. `python3 tools/pb/verify.py --redarm lens --task M1-D37` · Pass: every plant RED · Fail: one GREEN.
- Done when: the disc of the repro holds no dot, or each is shown to be physics and said so.
- Adversarial: a disc painted black inside a radius. Gas in front of the hole crosses the shadow and stays seen.
- Handoff: <placeholder>

## M1-T20 · The side view in a corner of the game's world · **BUILD** · Sonnet 5.6, high · switch · (AFTER M1-T19b)
- Status: TODO
- Carried flags: [M1-TB3, 2026-12-28] `Hole` (crates/sr-app/src/ui/remnant.rs:46) keeps its mass in Suns, and the side view's frame and size are written in sandbox mass: give it a field `mass`, or read the summary's `sinks`. A field added touches its two builders, right.rs:382 and legend.rs:544 (a test), one line each. `Centre {` is built only at left.rs:1056 and desktop.rs:601, both yours · [M1-TG2, 2026-12-28] `Centre::takes` (crates/sr-app/src/ui/left.rs:573) already keeps a press on Glow's colour bar from painting; the side view needs the same, and also for the preset's click, the right click and the hover, which desktop.rs reads from the world's own response · [M1-TG2, 2026-12-28] the holes are `Stars::holes()` (crates/sr-app/src/ui/right.rs:387), from the last summary; the heaviest one is drawn · [M1-TG2, 2026-12-28] the web page draws through the same code; it is looked at in M1-TV4 · [M1-T19a, 2026-12-28] Lens::new once (device, EosGpu, Table::new(), Physics); it draws from the Renderer it is handed, into an IMAGE_FORMAT storage texture of any size, the hole in the middle; hole = a dump::Sink of the summary, mass positive; lens::frame_cells(m) is the width in cells (tasks/M1-T19a.md) · [M1-T19b, 2026-12-29] Draw with Lens::render(&mut self, renderer, hole, target, encoder, None): the app holds Lens mutably. It keeps the bleed's textures and rebuilds them and Glow's pipelines when the picture's size changes, or when a hole over 10,000 sb grows by 200 sb; that cost is not measured (tasks/M1-T19b.md)
- Read: this file (rules + this task) + m1_rules.md § R25 + m1_contrat.md §1.11, §3.5, §4.1 and §5's G-SIDE + crates/sr-app/src/ui/remnant.rs + crates/sr-app/src/ui/left.rs:535-600 + crates/sr-app/src/desktop.rs:495-640, 1340-1370 and 1680-1700 + crates/sr-app/src/capture.rs:20-200 + the handoffs of M1-T19a and M1-T19b
- Deliver: crates/sr-app/src/ui/side.rs (new): where the side view lies, folded or open, and what a press on it means, with no window needed to test it → Verify 1 · its drawing in src/desktop.rs, its presses kept from the tools, the drop, the selection and the inspector there and in src/ui/left.rs → Verify 1, 3 · the row `side.caption` in src/strings.rs and m1_contrat.md §4.1 → Verify 1 · the capture action `side_view` in src/capture.rs → Verify 3 · one line in src/ui/mod.rs, tests/plants/side-press-paints.patch and side-without-hole.patch (new), and the scope `ui_side` in tools/pb/verify.json (`bash tests/cpu.sh sr-app --bin ui::side::side_tests`) → Verify 2
- Verify: 1. `python3 tools/pb/verify.py ui_side strings ui_tools capture --task M1-T20` · Pass: GO, 7, 3, 29 and 3 cases · Fail: NO-GO.
  2. `python3 tools/pb/verify.py --redarm ui_side --task M1-T20` · Pass: both plants RED · Fail: one GREEN.
  3. `bash milestones/m1/tasks/M1-T20_probe/cap.sh hole` (new, after M1-TV2_probe/cap.sh: a spun Giant at Max to step 10,000, the side view open, then folded) · Pass: both pictures looked at, the hole in the corner's picture and the world whole behind it · Fail: no picture, or one drawn over the legend. About 5 min — basis: M1-TV2's 10 min to step 21,000 on the RTX 5090
- Adversarial: a picture that covers the thing it shows, or eats a stroke that began beside it. The cases put the hole in its corner, and drag a stroke from the world across it.
- Handoff: <placeholder>

## M1-TV3 · UI/UX pass — the black hole on screen, and the lead's look at it · **BUILD** · Sonnet 5.6, high · switch · (AFTER M1-T20)
- Status: TODO
- Carried flags: [M1-TG2, 2026-12-28] this is R25's «on screen»: a capture of the game's own window that the lead has seen, before 2027-01-06 07:51. Ask in the same turn, by the question tool: «Is this the picture you asked for?» · [M1-TG2, 2026-12-28] R25's two step limits are read here, before M1-D33 lands: its conduction costs about 13 % on a neutron star's step and is not spin's · [M1-TG2, 2026-12-28] the streaks in the gas of M1-TV2's captures come only from a life played in the window. A headless Giant dropped at the window's own cell has gas even to 1.5 % in both halves and a hole that stays put, at steps 12,000 and 21,000 (build/m1-tg2/window_drop, tasks/M1-TG2.md). Look for them in the side view; if they show again, file a D that starts from one difference between the two routes, the drop into a running game
- Read: this file (rules + this task) + m1_rules.md § R25 + m1_contrat.md §1.11 + docs/agent/running.md § Captures + tasks/M1-TV2_probe/cap.sh + reports/review2.md + reports/hole_look.md § Physics and drawing + the handoffs of M1-T19a, M1-T19b and M1-T20
- Deliver: every state of the side view captured into images/tv3/ and looked at (at the hole's birth, about step 12,000 and at the ending, for a spun Giant and for a still one, then folded, in Density, in the smallest window the game allows, with the world at zoom 8 and with the hole under its corner), each filed as a D above M1-D33, flagged for the lead or passed with one line → Verify 1 · a page with only the captures that need the lead's eyes, their answer and remarks verbatim in reports/review3.md, then triaged → Verify 1 · R25's four limits in a table there, the drawing by `the_cost` as M1-T19b read it, its bleed in, the date the lead's answer came → Verify 2, 3
- Verify: 1. `ls milestones/m1/images/tv3/*.png | wc -l` · Pass: ≥ 10, every one named in tasks/M1-TV3.md with its verdict · Fail: fewer, or a capture with no verdict.
  2. `bash milestones/m1/tasks/M1-T11a_probe/r25.sh --card 5090` · Pass: `giant` and `sun` OK · Fail: OVER, R25's stop · Refusal: NOT QUIET, taken again. Under 5 min.
  3. `bash milestones/m1/tasks/M1-T11a_probe/r25.sh --card 4000` · Pass, Fail, Refusal: as 2. About 9 min — basis: computed from M1-TP's 131 ms a step on that card
- Pass: every state captured, looked at and triaged, and the lead's answer on record with its date. Fail: a state missing, or no answer: then the picture is not on screen
- Adversarial: a still Giant's hole must not look like a disk that turns. Gas that falls straight in has no bright side: put the two side by side. The windowed lives take about 10 min each (M1-TV2): one over 10 min is the lead's, with its time.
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
- Carried flags: [M1-TG1, 2026-12-27] a shader stage may bind 8 storage buffers at most in the app (`wgpu::Limits::default()`, the browser too) and `sink_update` binds about 6: count them before you add one. A hole forms and feeds in `sink_update`, two holes merge in `sink_kick_merge`, which has no booking buffer bound today · [M1-TG1, 2026-12-27] `Ledger::restore` accepts the booked list at the lengths of older dumps; with one term more, today's 44 becomes one of them, or every dump on the disk is refused · [M1-TB2, 2026-12-27] counted: `sink_update` binds exactly 6 (the hydro planes, two of species, the booking, the holes, the EOS table), `sink_kick_merge` 2, so one more fits in both · [M1-TB2, 2026-12-27] tests/gpu/ledger.rs:640-711 asserts 44 terms, the zeros of an older snapshot's tail and the lengths refused: it goes red with the new term, so it is in your Deliver. s_8700's observers file holds 44 terms, so Verify 3 does test an old list · [M1-TB2, 2026-12-27] on the graphics card P3 also kicks the hole: take the kick off before you grade, as `unkicked` does (tests/gpu/sink.rs) · [M1-TB2, 2026-12-27] `(usual)` by the rubric's rule (3), «a persisted format»: the snapshot's booked list grows (M0-TB2 rated M0-D71b so) · [M1-T11b, 2026-12-27] tests/gpu/ledger.rs's old-snapshot case and src/ledger.rs's restore moved down with M1-T11b: grep `a_snapshot_from_before` and `fn restore`. The escaped and held turning are not in TERMS: the snapshot keeps them under `turning`, take_booked returns them in `Booked`; `swallowed` joins `Angular` and its invariant · [M1-TG2, 2026-12-28] before your first edit, build the release binary and copy it to build/r25/after_d3, with a line in build/r25/after_d3.txt naming its commit and changed files, as M1-T11a did for build/r25/base: M1-D33's conduction costs a step about 13 % on a neutron star, and M1-V4 reads R25's +2 % for what comes after it against your copy (m1_rules.md § R25) · [M1-TB3, 2026-12-28] `Angular {` is also built by hand in tests/gpu/ledger.rs:575 and 616, one line each with `swallowed`. Find the new group by its name: `BOOK_GROUPS`' first group written by `Pass::Sinks` is `energy.swallowed`'s, and a search by writer finds that one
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

## M1-T21 · The friction of a disk: the law and its check against the textbook, on the processor · **BUILD** · Sonnet 5.6, high · switch · (AFTER M1-T15c)
- Status: TODO
- Carried flags: [M1-TG2, 2026-12-28] computed on a grid like the game's (logs/M1-TG2.probe.log): M1-R1a's scheme gives the push of −¾ Σν √m r^{−5/2} within 0.8 % from 6 cells out and 0.1 % from 15, the heat 9/4 Σν Ω² within 0.6 %, and across radii of 20 to 30 cells of the textbook ring at τ 0.1 the turning passed on within 0.8 % · [M1-TG2, 2026-12-28] do not grade a ring's spread in a full run: with no friction at all M1-R1a's ring of 20 to 30 cells went from 5.3 to 12.1 cells wide in 34 units of time, by its own pressure, where the formula gives friction less than one cell (logs/M1-R1a.log). What a radius passes on is the textbook's own quantity, and the pass alone sets it · [M1-TG2, 2026-12-28] the twin's `Step` has no holes (they are in reference/sinks.rs): the law is a function given the holes, called by the cases · [M1-TB3, 2026-12-28] the squared wave speed is `Eos::wave_speed_sq`, public (crates/sr-physics/src/eos.rs:245): nothing in reference/hydro.rs has to be opened. Name the plant's patch by its own path in `friction_law`'s `paths`, not `friction-*.patch`: M1-T22a's scope `friction` has patches of that name too
- Read: this file (rules + this task) + m1_rules.md § R25 + m1_contrat.md §1.12 and §5's G-FRICTION + reports/spin_disk.md § Candidates + tasks/M1-R1a_probe/friction_probe.wgsl + crates/sr-physics/src/reference/hydro.rs:140-240 and 379-420
- Deliver: crates/sr-physics/src/reference/friction.rs (new): §1.12's pass in f64 on a state, its holes, its held cells, Δt and either α or a constant ν (the textbook's ring needs one), returning the heat left in each cell → Verify 1 · seven cases there: the push, the heat, the ring, gas turning as one piece, the sums kept, the three edges (64 cells, vacuum, a held cell), the cap at 0.2 / Δt → Verify 1 · its line in src/reference/mod.rs, tests/plants/friction-shear-half.patch (new) and the scope `friction_law` in tools/pb/verify.json (`bash tests/cpu.sh sr-physics reference::friction`) → Verify 2
- Verify: 1. `python3 tools/pb/verify.py friction_law --task M1-T21` · Pass: GO, 7 cases · Fail: NO-GO.
  2. `python3 tools/pb/verify.py --redarm friction_law --task M1-T21` · Pass: `friction-shear-half` RED · Fail: GREEN
- Adversarial: a law right on average and wrong at every radius. The cases read rings one radius at a time, and the ring's formula is typed from Speith and Kley's paper, opened and cited, never from memory (R8).
- Handoff: <placeholder>

## M1-T22a · Friction round a hole on the graphics card, off until the lead picks its strength · **BUILD** · Opus 5.6, high · switch · (AFTER M1-T21)
- Status: TODO
- Carried flags: [M1-TG2, 2026-12-28] a step the latch stopped still records its passes with their sizes at 0. A pass that sizes itself is `Size::Chained`, opened by a dispatch the latch does reach and closed at its own end, as P7 does (crates/sr-engine/src/step/nuheat.rs, `nu_gate` and `nu_close`); sized any other way it runs a second time on a stopped step. tests/gpu/latch.rs asserts exactly two `Indirect` buffers, so add none · [M1-TG2, 2026-12-28] a stage may bind 8 storage buffers: the hydro planes, two of species, `delta`, the EOS table and the holes' state make 6 · [M1-TG2, 2026-12-28] several holes: one rectangle round all their 64-cell disks, each cell once, never one dispatch a hole · [M1-TB3, 2026-12-28] no test that lists the passes changes, at α 0 or above: box.rs:272, state.rs:150, twin.rs:142, floors.rs:433 and dt.rs:142 build a step with no holes, and timing.rs:63 reads whatever was built. The pass is built only where a step has both holes and P4 · [M1-TB3, 2026-12-28] the way to give another α: a constructor on top of `Step::with_neutrino_heating` that takes it, the old one handing it `FRICTION_ALPHA`, as each constructor of src/step/mod.rs stands on the one before. Not a field of `Passes`, built by hand in 22 files, nor of `SinkSetup`, in 8 · [M1-TB3, 2026-12-28] its dispatches go last in `passes[Pass::Hydro]`, before `Latch::new` reads the lists: a new `Pass` would lengthen arrays of 10 all over the engine · [M1-TB3, 2026-12-28] name both patches by their own path in `friction`'s `paths`, not `friction-*.patch`: M1-T21's scope `friction_law` has one of that name too · [M1-TB3, 2026-12-28] rated `(usual)`, confirmed, by the rubric's rule (3), «numeric semantics»: the law in f32 against f64, on a step that can be stopped half way. About 625 new lines counted, a hair over the size and one failure class: not cut. Past 600 with the first three cases green, hand over the last two as a split
- Read: this file (rules + this task) + m1_rules.md § R25 + m1_contrat.md §1.12 and §5's G-FRICTION + tasks/M1-R1a_probe/friction_probe.wgsl + tasks/M1-R1a_probe/scratch_engine.diff + crates/sr-engine/src/step/mod.rs:120-150 and 560-640 + crates/sr-engine/src/step/nuheat.rs:1-180 + crates/sr-engine/src/step/latch.rs:1-80 + M1-T21's handoff
- Deliver: crates/sr-engine/src/step/friction.rs and crates/sr-engine/shaders/friction.wgsl (new): §1.12's pass after P4, `FRICTION_ALPHA` at 0, and a way to give a step another α before it is built → Verify 1 · its place in src/step/mod.rs → Verify 1 · crates/sr-engine/tests/gpu/friction.rs (new), five cases: the twin's change, two holes whose disks overlap, no hole and α 0 bit for bit over 200 steps, a stopped step, the 64 cells → Verify 1 · one line in tests/gpu/main.rs, tests/plants/friction-gate-open.patch and friction-left-open.patch (new) and the scope `friction` in tools/pb/verify.json → Verify 2
- Verify: 1. `python3 tools/pb/verify.py friction latch twin box --task M1-T22a` · Pass: GO, 5, 7, 6 and 8 cases · Fail: NO-GO.
  2. `python3 tools/pb/verify.py --redarm friction --task M1-T22a` · Pass: both plants RED · Fail: one GREEN
- Adversarial: a pass that costs nothing because it never opens. The first case reads the change it made, not that it ran; and an unspun world must not pay: no hole, no size.
- Handoff: <placeholder>

## M1-T22b · A strength of friction for one run · **BUILD** · Opus 5.6, high · switch · (AFTER M1-T22a)
- Status: TODO
- Carried flags: [M1-TG2, 2026-12-28] rated `(usual)` by the rubric's rule (3), «a schema»: a scene file and summary.json each gain a key, as M1-T13's did. A new field of headless's `Args` would touch src/calibrate.rs, tests/gpu/calibrate_bisect.rs (three places) and tests/gpu/fps.rs, which build it by hand: use the scene file's key · [M1-TB3, 2026-12-28] cut from M1-T22b as first filed (the lead: «Cut in two (Recommended)»): the script that reads what friction costs is M1-T22c · [M1-TB3, 2026-12-28] `Scene` is built by hand at crates/sr-app/src/desktop.rs:1322 and crates/sr-engine/src/calibrate.rs:322: a new field is one line in each · [M1-TB3, 2026-12-28] unlike spin, refused with a dump (headless.rs:222), friction stands with `--load-dump`: it is the step's, not the cloud's. The CPU twin's `Step` has no friction, so `--cpu-reference` refuses a scene that gives one above 0, by its path
- Read: this file (rules + this task) + m1_rules.md § R25 + m1_contrat.md §1.12 and §3.5 + crates/sr-engine/src/scene.rs:260-420 + crates/sr-engine/src/headless.rs:215-236, 975-1010 and 1100-1180 + M1-T22a's handoff
- Deliver: the scene file's `"friction"` in src/scene.rs, handed to the step and written in summary.json by src/headless.rs → Verify 1, 3 · two cases in tests/gpu/scene.rs, the key read and a bad one refused by its path → Verify 1 · tests/plants/scene-friction-ignored.patch (new) and tools/pb/verify.json (`scene` expects 12) → Verify 2 · the key in docs/agent/running.md → none — read by the closing V
- Verify: 1. `python3 tools/pb/verify.py scene friction --task M1-T22b` · Pass: GO, 12 and 5 cases · Fail: NO-GO.
  2. `python3 tools/pb/verify.py --redarm scene --task M1-T22b` · Pass: every plant RED · Fail: one GREEN.
  3. `build/target/release/sandbox-reactions headless --scene milestones/m1/tasks/M1-T22b_probe/a010.json --load-dump build/m1-v3/giant/dumps/s_10000.bin --steps 1000 --dump-every 500 --adapter "RTX 5090" --out build/m1-t22b` (the scene new, α 0.1) · Pass: exit 0, `friction` 0.1 in summary.json · Fail: a non-finite cell, or no key
- Adversarial: a key that is read and never reaches the step. The run at α 0.1 must end in a state that differs from the same run at α 0.
- Handoff: <placeholder>

## M1-T22c · What friction costs a step, read by the script · **BUILD** · Sonnet 5.6, high · switch · (AFTER M1-T22b)
- Status: TODO
- Carried flags: [M1-TB3, 2026-12-28] cut from M1-T22b (the lead: «Cut in two (Recommended)»): a script beside a key of the scene file, and it needs that key finished · [M1-TG2, 2026-12-28] R25's +10 % is «both on against both off, same build, same dump». Spin costs a step nothing (M1-V3), so the pair is α 0 against α 0.1 on s_8700.bin; M1-R1a's prototype added 0.22 ms on the RTX 5090 and 1.50 on the Quadro · [M1-TG2, 2026-12-28] the script reads one binary against build/r25/base. After M1-D33 that base also counts the neutron star's conduction: `--base` names the one M1-T12b keeps, build/r25/after_d3
- Read: this file (rules + this task) + m1_rules.md § R25 + tasks/M1-T11a_probe/r25.sh + M1-T22b's handoff
- Deliver: `--friction` (the tree's binary alone, α 0 against α 0.1, the Giant alone, both cards or the one `--card` names) and `--base <binary>` in tasks/M1-T11a_probe/r25.sh, its head comment with them, every call of today read as before → Verify 1, 2 · the scene files of the two strengths beside it → Verify 1
- Verify: 1. `bash milestones/m1/tasks/M1-T11a_probe/r25.sh --friction` · Pass: both cards OK, under +10 % · Fail: OVER, R25's stop · Refusal: NOT QUIET, taken again. About 9 min — basis: computed from M1-TP's 131 ms a step on the Quadro.
  2. `bash milestones/m1/tasks/M1-T11a_probe/r25.sh --base build/r25/after_d3 --card 5090` · Pass: 2 lines, `giant` and `sun`, the base's path printed above them · Fail: the figures of build/r25/base, or no line. Under 5 min
- Adversarial: a cost read where friction never ran. The «on» run must show the key in its summary.json and end in a state that differs from the «off» run's.
- Handoff: <placeholder>

## M1-T23 · The heat friction makes, booked in the ledger · **BUILD** · Opus 5.6, high · switch · (AFTER M1-T22c)
- Status: TODO
- Carried flags: [M1-TB3, 2026-12-28] find `friction.heat`'s group by its name: `BOOK_GROUPS`' first group written by `Pass::Hydro` is `escaped`, and a search by writer finds that one. `friction-heat-unbooked` goes in `friction`'s `plants` and in its `paths` · [M1-TG2, 2026-12-28] rated `(usual)` by the rubric's rule (3), «a persisted format»: the snapshot's booked list grows from M1-T12b's 45 terms to 46 (M1-TB2 rated M1-T12b so). `Ledger::restore` must take 44 and 45 as well, and tests/gpu/ledger.rs asserts the count and the lengths refused, tests/gpu/booking.rs the list · [M1-TG2, 2026-12-28] a cell's heat is its energy's change less its motion's, both at hand where the pass commits. A cell's share holds the work its neighbours did on it and can be under 0; only the sum is the motion lost
- Read: this file (rules + this task) + m1_rules.md § R25 + m1_contrat.md §2.2 and §5's G-FRICHEAT + crates/sr-engine/src/state.rs:505-645 + crates/sr-engine/src/ledger.rs:150-330 + the handoffs of M1-T12b and M1-T22a
- Deliver: `friction.heat`, last in src/state.rs's `TERMS` and `BOOK_GROUPS`, written by crates/sr-engine/src/step/friction.rs and shaders/friction.wgsl → Verify 1 · `energy.friction_heat` in src/ledger.rs's records, outside the invariant → Verify 1, 3 · one case in tests/gpu/friction.rs, the heat against the motion the pass took, the old-snapshot case of tests/gpu/ledger.rs taken to 46, one line in tests/gpu/booking.rs → Verify 1 · tests/plants/friction-heat-unbooked.patch (new) and tools/pb/verify.json (`friction` expects 6) → Verify 2
- Verify: 1. `python3 tools/pb/verify.py friction ledger booking dump --task M1-T23` · Pass: GO, 6, 11, 4 and 14 cases · Fail: NO-GO.
  2. `python3 tools/pb/verify.py --redarm friction --task M1-T23` · Pass: `friction-heat-unbooked` RED · Fail: GREEN.
  3. `build/target/release/sandbox-reactions headless --scene milestones/m1/tasks/M1-T22b_probe/a010.json --load-dump build/m1-v3/giant/dumps/s_10000.bin --steps 1000 --adapter "RTX 5090" --out build/m1-t23` after a release build · Pass: `energy.friction_heat` above 0 in the last ledger record, and beside it the light radiated over the same steps, both in the handoff · Fail: 0, or a dump of 44 terms refused
- Adversarial: heat counted twice. The energy invariant must move by no more than it did at α 0, and the case reads both.
- Handoff: <placeholder>

## M1-T24 · How strong the friction is: the lead's pick, on pictures · **BUILD** · Sonnet 5.6, high · switch · (AFTER M1-T23)
- Status: TODO
- Carried flags: [M1-TJ1, 2026-12-22] «then friction, its strength picked by the lead on pictures», α 0 among them (R25) · [M1-TG2, 2026-12-28] no more than four strengths, 0, 0.03, 0.1 and 0.3: under 0.01 the grid's own smearing hides it (reports/spin_disk.md). On the 1 % spin's disk α 0.1 added 12 % light and left 61 sb turning against 88 after 20 units of time, one run each; the Giant's life is chaotic, so a small difference between two runs is not a finding · [M1-TG2, 2026-12-28] friction acts round every hole, a still Giant's too, but only once the hole is there, so no ending can move by it. A strength above 0 still makes the ⏱ scopes `endings`, `stages` and `age` stale (R26): name them for M1-V4 · [M1-TB3, 2026-12-28] with a strength above 0 the pass is built into every step that has holes and P4: `sink` (a cloud falls into a hole), `edits` (the whole step) and `timing` build one, so they are in Verify 2
- Read: this file (rules + this task) + m1_rules.md § R25, § R26 + m1_contrat.md §1.12 + reports/spin_disk.md § Spun from the start + tasks/M1-R1b_probe/disk.py + the handoffs of M1-T19b, M1-T22b and M1-T23
- Deliver: the spun Giant from build/m1-v3/giant/dumps/s_10000.bin to step 19,000 at the four strengths, by scene files in tasks/M1-T24_probe/ (new) → Verify 1 · one sheet, images/t24/strengths.png (new): the side view and the world's Glow at each strength, at steps 13,000 and 19,000, each with its turning gas, its light and its friction heat, two lines on what is chance → Verify 1 · the lead's answer by the question tool, verbatim in reports/review3.md and m1_contrat.md §0.2 (Q21) → none — their word · `FRICTION_ALPHA` at that value in crates/sr-engine/src/step/friction.rs → Verify 2
- Verify: 1. `ls build/m1-t24/a*/frames/h_*.png | wc -l` · Pass: ≥ 8, two at each strength · Fail: fewer. About 9 min in all, four runs — basis: M1-V3's 4 min 44 s for 19,320 steps on the RTX 5090.
  2. `python3 tools/pb/verify.py friction scene ledger sink edits timing --task M1-T24` · Pass: GO, 6, 12, 11, 37, 31 and 5 cases · Fail: NO-GO
- Adversarial: a strength picked for its look and called physics. The sheet says what the α law's usual range is in real disks, with a source opened and cited, and where the pick falls.
- Handoff: <placeholder>

## M1-T25 · What the tools bring to the count of turning motion · **BUILD** · Opus 5.6, high · switch · (AFTER M1-T24)
- Status: TODO
- Carried flags: [M1-TG2, 2026-12-28] the Stir tool and the motion view run «if days are left» (the lead, R25). Before 2027-01-06 07:51, go on. After it, the question tool: this block to M1-T29 now, or set aside · [M1-TG2, 2026-12-28] rated `(usual)` by the rubric's rule (3), «a persisted format»: the snapshot's list goes from 46 to 49 terms, once for M1-T25 and M1-T26 together · [M1-TG2, 2026-12-28] `edit_cells` already binds 8 storage buffers, the most a stage may (crates/sr-engine/shaders/edit.wgsl). One small entry that binds the hydro planes and the new booking alone, run before the edits with the sign − and after them with +, books every tool's momentum · [M1-TG2, 2026-12-28] Clear restarts the ledger (`restarts_ledger`): it books nothing here · [M1-TB3, 2026-12-28] settled: the two entries of P0 change none of box.rs:272, state.rs:150, twin.rs:142, floors.rs:433, dt.rs:142 and timing.rs:63, which build no edits. `Booked {` is built by hand in tests/gpu/ledger.rs:595 and 776, `Angular {` at 575 and 616; src/ledger.rs sums the tools over a list of names, which must gain `stirred`
- Read: this file (rules + this task) + m1_rules.md § R25 + m1_contrat.md §2.1, §2.2 and §5's G-STIR + crates/sr-engine/src/step/edit.rs:180-500 + crates/sr-engine/shaders/edit.wgsl:60-200 and 420-447 + crates/sr-engine/src/state.rs:505-645 + the handoffs of M1-T11b and M1-T23
- Deliver: `tools.mom_x`, `tools.mom_y` and `energy.tools.stirred` (0 for now) last in src/state.rs's `TERMS` and `BOOK_GROUPS`, written by src/step/edit.rs and shaders/edit.wgsl → Verify 1 · `angular.tools` and the invariant in src/ledger.rs → Verify 1 · one case in tests/gpu/ledger.rs: a star dropped with a spin in a running game, then a stroke of the Eraser through turning gas, the invariant kept to 10⁻⁶ of what they brought, its old-snapshot case taken to 49, one line in tests/gpu/booking.rs → Verify 1 · tests/plants/ledger-tools-turn-unbooked.patch (new) and tools/pb/verify.json (`ledger` expects 12) → Verify 2
- Verify: 1. `python3 tools/pb/verify.py ledger booking edits dump --task M1-T25` · Pass: GO, 12, 4, 31 and 14 cases · Fail: NO-GO.
  2. `python3 tools/pb/verify.py --redarm ledger --task M1-T25` · Pass: every plant RED · Fail: one GREEN
- Adversarial: a count that balances because both sides miss the same thing. The case works out what the drop brought from its cloud, (2/5) M a² Ω and the cloud's place, not from the ledger.
- Handoff: <placeholder>

## M1-T26 · Stirring the gas, in the engine · **BUILD** · Sonnet 5.6, high · switch · (AFTER M1-T25)
- Status: TODO
- Carried flags: [M1-TG2, 2026-12-28] as M1-T25's first flag: «if days are left» · [M1-TG2, 2026-12-28] `edit_cells` has no storage buffer left. Its energy goes to `energy.tools.stirred`, in M1-T25's new booking: an entry of its own, or a slot freed, is yours to choose · [M1-TG2, 2026-12-28] a step that only stirs moves no mass: the box, the gravity chain after an edit and the Δt re-made after a paint or a drop (edit.rs:311) need nothing from it but the new speeds, which Δt must see · [M1-TB3, 2026-12-28] `edits` and `edits_file` name their patches one by one: `stir-turns-back` goes in `edits`'s `plants` and in its `paths` (Hazard of 2026-12-22) · rated Sonnet 5.6, high: the kind is one more value of a key the edits file has, no new key
- Read: this file (rules + this task) + m1_rules.md § R25 + m1_contrat.md §1.13, §3.5 and §5's G-STIR + crates/sr-engine/src/step/edit.rs:40-200 and 300-460 + crates/sr-engine/shaders/edit.wgsl:90-420 + crates/sr-engine/src/headless.rs:380-440 + M1-T25's handoff
- Deliver: `Edit::Stir` and `STIR_SPEED` in src/step/edit.rs and shaders/edit.wgsl → Verify 1 · the kind `stir` of an edits file in src/headless.rs → Verify 1 · two cases in tests/gpu/edit.rs: one second of a still Stir against §5's numbers, and a stroke that moves, and one in tests/gpu/edits_file.rs, the kind read and a species refused → Verify 1 · tests/plants/stir-turns-back.patch (new) and tools/pb/verify.json (`edits` expects 33, `edits_file` 7) → Verify 2
- Verify: 1. `python3 tools/pb/verify.py edits edits_file ledger --task M1-T26` · Pass: GO, 33, 7 and 12 cases · Fail: NO-GO.
  2. `python3 tools/pb/verify.py --redarm edits --task M1-T26` · Pass: every plant RED · Fail: one GREEN
- Adversarial: a tool held for a minute that breaks the world. Run a Stir of 60 seconds on the Giant's cloud headless and read the steps' Δt: a non-finite cell is a defect, a slow step is said in the handoff.
- Handoff: <placeholder>

## M1-T27 · The Stir tool in the panel · **BUILD** · Sonnet 5.6, high · switch · (AFTER M1-T26)
- Status: TODO
- Carried flags: [M1-TG2, 2026-12-28] as M1-T25's first flag: «if days are left» · [M1-TG2, 2026-12-28] a fifth tool opens a third row in the left panel, which M1-D35 has just made fit: look at its last button at 1760 × 940 and at 1024 × 768, in every view · [M1-TG2, 2026-12-28] `HEAT_COOL_STRENGTH` (left.rs:515) is Heat's and Cool's alone · [M1-TB3, 2026-12-28] every `match` on `Tool` is in left.rs (31, 39, 50, 478, 515, 768); src/capture.rs has only its message and its doc line
- Read: this file (rules + this task) + m1_rules.md § R25 + m1_contrat.md §1.13, §3.5 and §4.1 + crates/sr-app/src/ui/left.rs:15-125, 470-530, 755-780 and 820-980 + crates/sr-app/src/capture.rs:20-200 + the handoffs of M1-D35 and M1-T26
- Deliver: `Tool::Stir`, its button and its key S in crates/sr-app/src/ui/left.rs → Verify 1 · the row `tools.stir` in src/strings.rs and m1_contrat.md §4.1 → Verify 1 · `tool` taking `stir` in src/capture.rs → Verify 2 · one case more in `ui_tools`, the edit a held Stir sends and its share, tests/plants/tools-stir-quartered.patch (new), and tools/pb/verify.json (`ui_tools` expects 30) → Verify 1, 3
- Verify: 1. `python3 tools/pb/verify.py ui_tools strings ui_presets --task M1-T27` · Pass: GO, 30, 3 and 9 cases · Fail: NO-GO.
  2. `bash milestones/m1/tasks/M1-T20_probe/cap.sh stir` (its script new) · Pass: the panel whole with its fifth tool, and gas stirred beside gas left alone, both looked at · Fail: a button cut off. Under 1 min.
  3. `python3 tools/pb/verify.py --redarm ui_tools --task M1-T27` · Pass: every plant RED · Fail: one GREEN
- Adversarial: a tool nobody can see working. In Glow and at rest a stirred cloud looks like the one beside it until it moves: say in the handoff what a player sees in the first three seconds.
- Handoff: <placeholder>

## M1-T28 · The view that shows motion, drawn · **BUILD** · Sonnet 5.6, high · switch · (AFTER M1-T27)
- Status: TODO
- Carried flags: [M1-TG2, 2026-12-28] as M1-T25's first flag: «if days are left» · [M1-TG2, 2026-12-28] a new `View` stops the app from building until every `match` on it has an arm, in crates/sr-app/src/ui/display.rs, legend.rs and left.rs. Give them Element's answer here, one line each; M1-T29 gives the real ones · [M1-TB3, 2026-12-28] the `match`es on `View` with no `_` arm: left.rs:128 · display.rs:70, 112, 196, 237 and its test at 443 · legend.rs:146, 263, 318 · render.rs:556 · tests/gpu/views.rs:281. desktop.rs has none. The plant is named `views-motion-swapped`: `views` takes its patches by the glob `views-*.patch`
- Read: this file (rules + this task) + m1_rules.md § R25 + m1_contrat.md §1.14, §3.5 and §5's G-MOTION + crates/sr-engine/shaders/render.wgsl + crates/sr-engine/src/render.rs:280-560 + crates/sr-engine/src/headless.rs:175-240 + crates/sr-engine/tests/gpu/views.rs:150-260
- Deliver: `View::Motion` in crates/sr-engine/src/render.rs and shaders/render.wgsl → Verify 1 · `--view motion` in src/headless.rs → Verify 3 · two cases in tests/gpu/views.rs, the colours by speed and a turning cloud's two sides, the four older views untouched → Verify 1 · tests/plants/views-motion-swapped.patch (new) and tools/pb/verify.json (`views` expects 18) → Verify 2
- Verify: 1. `python3 tools/pb/verify.py views extents frames build --task M1-T28` · Pass: GO, 18, 7, 6 and 2 cases · Fail: NO-GO.
  2. `python3 tools/pb/verify.py --redarm views --task M1-T28` · Pass: every plant RED · Fail: one GREEN.
  3. `build/target/release/sandbox-reactions headless --scene preset:giant --load-dump build/m1-v3/giant/dumps/s_12000.bin --steps 1 --frames-every 1 --view motion --adapter "RTX 5090" --out build/m1-t28` after a release build · Pass: the picture looked at, blue on the hole's right and red on its left · Fail: one colour, or the sides swapped
- Adversarial: gas that falls in hides the turn: above the hole it comes down blue, below it goes up red, whatever the spin. Say in the handoff whether the turn can still be told on that picture.
- Handoff: <placeholder>

## M1-T29 · The motion view's button, key and legend · **BUILD** · Sonnet 5.6, high · switch · (AFTER M1-T28)
- Status: TODO
- Carried flags: [M1-TG2, 2026-12-28] as M1-T25's first flag: «if days are left» · [M1-TB3, 2026-12-28] the key is M, not F5: in the browser F5 reloads the page and the world is lost, and eframe lets it through on purpose (eframe 0.36.2, src/web/events.rs:242). left.rs:1332's case, F5 does nothing, stays as it is · [M1-TB3, 2026-12-28] `VIEWS` (left.rs:124) is an array of 4: its length changes · [M1-TG2, 2026-12-28] a fifth view opens a third row in the left panel, as the Stir tool did above it: look at the last button in every view at 1760 × 940 and 1024 × 768
- Read: this file (rules + this task) + m1_rules.md § R25 + m1_contrat.md §1.14, §3.5 and §4.1 + crates/sr-app/src/ui/left.rs:120-185 + crates/sr-app/src/ui/legend.rs:1-420 + crates/sr-app/src/ui/display.rs:60-130 + crates/sr-app/src/capture.rs:20-200 + M1-T28's handoff
- Deliver: the button and its key M in crates/sr-app/src/ui/left.rs, no control in src/ui/display.rs → Verify 1 · its legend in src/ui/legend.rs → Verify 1 · the rows `views.motion` and `legend.motion` in src/strings.rs and m1_contrat.md §4.1 → Verify 1 · `view` taking `motion` in src/capture.rs → Verify 3 · one case more in `ui_display` and one in `ui_legend`, tests/plants/legend-motion-reversed.patch (new), and tools/pb/verify.json (`ui_display` expects 12, `ui_legend` 30) → Verify 1, 2
- Verify: 1. `python3 tools/pb/verify.py ui_display ui_legend ui_tools strings --task M1-T29` · Pass: GO, 12, 30, 30 and 3 cases · Fail: NO-GO.
  2. `python3 tools/pb/verify.py --redarm ui_legend --task M1-T29` · Pass: every plant RED · Fail: one GREEN.
  3. `bash milestones/m1/tasks/M1-T20_probe/cap.sh motion` (its script new) · Pass: a spun star with its two sides, the legend read under it, the panel whole · Fail: a button cut off, or a title that runs into the scale. Under 1 min
- Adversarial: a legend that says the opposite of the picture. The capture shows a star known to turn clockwise, and its right side must be the legend's «comes down».
- Handoff: <placeholder>

## M1-TV4 · UI/UX pass — the disk with its friction, the Stir tool, the motion view and the web page · **BUILD** · Sonnet 5.6, high · switch · (AFTER M1-T29)
- Status: TODO
- Carried flags: [M1-TG2, 2026-12-28] if M1-T25 to M1-T29 were set aside, this pass holds the disk, the side view with friction and the web page alone, and Verify 1 passes from 6 captures
- Read: this file (rules + this task) + m1_rules.md § R25 + m1_contrat.md §1.11 to §1.14 + docs/agent/running.md § Captures and § The web build's parameters + reports/review3.md + tasks/M1-TV2_probe/cap.sh + the handoffs of M1-T15c and M1-T24 to M1-T29
- Deliver: every state Phase 3 changed after M1-TV3, captured into images/tv4/ and looked at (the side view at the birth of the hole and at the ending with the lead's strength, beside M1-TV3's, the Stir tool held on a cloud and what comes of it, the motion view on a still star, a spun one, a hole and a stirred cloud, the left panel whole in the five views at 1760 × 940 and 1024 × 768, the neutron star's centre after M1-D33 and M1-D3, and the web page with `spin=on`, its box ticked and its side view) → Verify 1 · a page with only the captures that need the lead's eyes, the remarks verbatim in reports/review4.md, then triaged → Verify 1
- Verify: 1. `ls milestones/m1/images/tv4/*.png | wc -l` · Pass: ≥ 14, every one named in tasks/M1-TV4.md with its verdict · Fail: fewer, or a capture with no verdict
- Pass: every state captured, looked at and triaged. Fail: a state missing, or a remark not tied to a capture
- Adversarial: a web page looked at on the RTX 5090 alone. Its life to a hole takes long on the Quadro: start the look early, or say NOT PROVEN for the side view in the browser and name what is missing.
- Handoff: <placeholder>

## M1-V4 · Validation — Phase 3: the glowing disk and the bent light · **CHECK** · Opus 5.6, xhigh · switch · (AFTER M1-TV4)
- Status: TODO
- Carried flags: [M1-TG2, 2026-12-28] R25's +2 % is read in two parts, because M1-D33's conduction lies between them: M1-TV3's reading against build/r25/base, and yours by `r25.sh --base build/r25/after_d3`, the binary M1-T12b keeps. Their sum is the limit's figure · [M1-TG2, 2026-12-28] the +10 % is `r25.sh --friction`, plus the Giant's two parts read the same way · [M1-TG2, 2026-12-28] «On screen» is read from reports/review3.md: the lead's answer and its date, not the capture's. If M1-T25 to M1-T29 were set aside, their contract rows are marked so, never passed · [M1-TG2, 2026-12-28] look once, on real output, for the disk's heat to be earned: the last ledger record's `energy.friction_heat` beside the light radiated over the same steps
- Read: m1_contrat.md §1.11 to §1.14, §2.1, §2.2, §3.5 and §5 + m1_rules.md § R25, § R26 + the handoffs of M1-T18 to M1-TV4, M1-D33, M1-D3, M1-T12a, M1-T12b and M1-T15c + the delivered files, each by the section it covers + reports/v3.md + PLAYBOOK.md §14.3 (the V template)
- Deliver: first of all, R25's four limits read on the real build, in a table of reports/v4.md, each over both phases together → Verify 1 · reports/v4.md: contract against code for every block of Phase 3, each defect its own D → none — the report is the record · the ⏱ lives M1-D33, M1-D3 and M1-T24 made stale, named with their time, inside the loop → Verify 3 · the sweep, then the forced loop, both the lead's runs [NOT RUN — for you] → Verify 2, 3 · the phase's stubs or a compaction block, the header's budget, `rung_record.py report`'s table and `verify.py copies` → none — in the report and the lint
- Verify: 1. `grep -cE "^\| (Giant step|Sun-like step|Drawing|End date) \|" milestones/m1/reports/v4.md` · Pass: 4, written before the sweep starts, none over · Fail: one over, and R25's stop applies before anything else is run.
  2. `python3 tools/pb/verify.py --redarm --moved --task M1-V4` · Pass: GO and ` · 0 arms owed` · Fail: a GREEN plant, a D each. 32 min — basis: M1-V3's on linux-pc.
  3. `python3 tools/pb/verify.py --all --force --phase M1-TG2 --task M1-V4` · Pass: GO, every scope present · Fail: NO-GO, a D each. 3 h 40 min — basis: M1-V3's on linux-pc
- Done when: the verdict is recorded, its D's filed, the register updated and Phase 3's commit gate handed over
- Adversarial: a phase judged by its picture. The three still stars end as they did at M1-V3 but where M1-D33 and M1-D3 were meant to move them: read their lives in the loop, and a moved ending is the lead's before it is anything else.
- Handoff: <placeholder>

# Phase 4 — speed and the browser

## M1-TG3 · Task generation — Phase 4: speed and the browser · **PLAN** · Opus 5.6, xhigh · switch · (AFTER M1-TG2's phase, or a stop by R25 whenever it falls)
- Status: TODO
- Carried flags: [M1-R3, 2026-12-22] reports/speed.md § Levers: L1 (copy back only the box's blocks) first, then L2 with L3; L1's gain is measured on a Quadro in a PCIe x1 link, so another machine gains less; the 5090 at Max is processor-bound, 50 to 72 ms a frame over a day · [M1-T6, 2026-12-23] web, headless, linux-pc Quadro, early in a life: about 16 / 12 / 11 steps/s (sun / massive / giant) against about 64 / 45 / 47 on the desktop on the same card; Max plans 1 step a frame on wasm32 (M1-D9); the long-run collapse is M1-D10, measure speed again after it (reports/web_life.md) · [M1-D10, 2026-12-23] on the Quadro a grown Sun-like (step 5,000) costs 70 ms of card a step against 20.7 at step 1,500, P4 hydro 48.2 of it, P5 heat 11.9 (tasks/M1-D10.md) · [M1-V1, 2026-12-25] no check shows that the page's slowdown=off takes effect: life-start would pass without it, and the page publishes no speed (reports/v1.md, O2). If the speed work touches the page, have it publish the speed and grade that. · [M1-V1, 2026-12-25] render_reserve_ms = 1.267 was measured on the RTX 5090 and ships to every card, the browser included, as M0 §1.8.3 asks (reports/v1.md, O3). Measure it on the Quadro before planning a frame with it there. · [M1-V1, 2026-12-26] [2026-12-26] the web page crops the world in a common browser size: at 1280 x 800 the 800-px world stands from y = -14 to 786 under a 68-px bar, its top, its bottom and the temperature scale out of sight (images/v1/home-1280.png); at 1024 its sides go too. As M0 §1.11 rules (scale at least 1), so no defect: whether the page should shrink the world is the lead's question, with the browser's speed · [M1-V1, 2026-12-26] [2026-12-26] the three browser lives run since 15:47 in tmux m1v1-lives (tasks/M1-V1.md § The browser lives): if reports/web_life.md holds no ending yet, read their logs first. On a box busy with other work the page falls to 2 steps a second though the card is idle: it waits on the processor · [M1-V1, 2026-12-27] [2026-12-27] the three browser lives are read, none runs any more. The Sun-like on the Quadro, headless, steps a second in quiet minutes: main sequence 14.2, helium core 10.9, iron core 5.6, white dwarf 4.6; so about 4 h a life at Max on a quiet box, computed (6 h 01 min measured on a busy one). Memory flat over 6 h (reports/web_life.md) · [M1-TB3, 2026-12-28] M1-TB3 cut two of M1-TG2's blocks, so size yours harder (PLAYBOOK §2.1). Count a block's tests with its code: the game's first drawing took 495 lines of tests for 697 of code (commit 68240664), and M1-T19 had been put at 570 lines where about 780 stood. Never a script beside a schema in one block: M1-T11 and M1-T22b were both cut for it. And check that a new plant's name fits the glob of its scope in verify.json (tasks/M1-TB3.md)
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
- Carried flags: [M1-TP, 2026-12-22] docs/agent/readouts.md:235 names milestones/m0/logs/loop_times.jsonl; the harness writes M1's since M1-TE1 (its finding, not acted on) · [M1-TC1, 2026-12-27] the handoffs since M1-TE1 your Read names are now stubs of one line here: their full text is in milestones/m1/plan_archive.md and plan_archive_2.md, each under its own id · [M1-T11b, 2026-12-27] docs/agent/readouts.md § The ledger does not name `angular` (m1_contrat.md §2.1), and testing.md's rows for `ledger` (11 cases) and `summary` (8) are to update · [M1-T13, 2026-12-27] docs/agent/running.md § Headless and sr-app's usage line lack `--spin`; architecture.md's scene file and summary.json lack `spin` (m1_contrat.md §3.4); testing.md's rows for `preset_cloud` (8 cases) and `scene` (10) are to update · [M1-V3, 2026-12-28] docs/agent/testing.md: nine rows are behind the harness; besides the four named above, edits (31 cases), capture (10 plants, 25 steps), ui_tools (29), ui_presets (9) and ui_star (32), each with its new plants unnamed. tasks/M1-V1_probe/rows.py lists them in under a second: 0 off when you are done (reports/v3.md, O1) · [M1-D36, 2026-12-28] docs/agent/testing.md:143, the `warp` row, still says the clocks case reads frame counts x0.1 > x1 > Max and that Max on takes more frames than off, and names one plant: it reads FrameRec.at_max now and has two (tools/pb/verify.json's desc is current) · [M1-TG2, 2026-12-28] Phase 3's additions for the docs, each written by the block named in m1_contrat.md §3.5: frames/h_<step>.png, the scene key friction, the edit kind stir, the capture actions side_view, tool stir and view motion, --view motion, and the page's spin=on. M1-T22b writes its own key in running.md, the others leave theirs to you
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
