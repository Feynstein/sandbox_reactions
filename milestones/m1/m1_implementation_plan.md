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
For M1-TP, by the question tool, four per call at most:
1. **The goal and the size class.** The paragraph above, and L.
2. **R25's four limits.** M0-TZ proposed the numbers; the lead gave the idea, not the figures.
3. **The sweep's cost.** The first phase-closing check re-arms every planted bug on record: about 42 h of runs on linux-pc, half of it
   in two scopes. Recommended: M1-TR1 first, to make those arms short. Without it, M1-V1's sweep is the lead's 42 h run.
4. **Two ideas with no place yet.** The world's size picked at the start by graphics card (proposed: M6) and the player's choice
   of a life's pace (proposed: M2).

## Flow
| Task | Type | Goal | Order | Status |
|---|---|---|---|---|
| M1-TE1 | BUILD | The harness and the launchers write to M1's folders | FIRST | TODO |
| M1-TP | PLAN + LEAD answers | Red-team the plan | AFTER M1-TE1 | TODO |
| M1-TC | PLAN + LEAD answers | The M1 contract — what Phase 1 changes, on top of M0's | AFTER M1-TP | TODO |
| M1-TB | PLAN | Task-size, token and rating pass | AFTER M1-TC | TODO |
| M1-R1 | BUILD | Spin and the friction disk — what they take in this engine, and what they cost | AFTER M1-TB | TODO |
| M1-R2 | BUILD | The black hole's look — bent light and a glowing disk in a flat world | AFTER M1-R1 | TODO |
| M1-R3 | BUILD | Where a frame's time goes, and what can be won | AFTER M1-R2 | TODO |
| M1-TJ1 | PLAN + LEAD answers | Stop or go — spin and the black hole | AFTER M1-R3 | TODO |
| M1-T1 | BUILD | Painting from and past the world's edge | AFTER M1-TJ1 | TODO |
| M1-T2 | BUILD | «Surface» stops dropping to 10 K | AFTER M1-T1 | TODO |
| M1-T3 | BUILD | The age line when a stage's clock stands still | AFTER M1-T2 | TODO |
| M1-D1 | BUILD | «Mass» falls by a third in one read when a star's cloud splits | AFTER M1-T3 | TODO |
| M1-D2 | BUILD | «Core» swings by a factor of a hundred from one read to the next on a neutron star | AFTER M1-D1 | TODO |
| M1-D3 | BUILD | One dark cell on the neutron star, a different one each time | AFTER M1-D2 | TODO |
| M1-T4 | BUILD | A Heat and Cool gentle enough to use | AFTER M1-D3 | TODO |
| M1-T5 | BUILD | A probe that plays a life in the browser and reads it | AFTER M1-T4 | TODO |
| M1-T6 | BUILD | Three lives in Chrome, measured | AFTER M1-T5 | TODO |
| M1-TR1 | BUILD | The sweep made short — the whole-life scopes' plants armed on short runs | AFTER M1-T6 | DEFERRED (wake: the lead's yes at M1-TP to § Resolve with the lead first, item 3) |
| M1-TV1 | BUILD | UI/UX pass — the star panel, the edge and the tools | AFTER M1-TR1 | TODO |
| M1-V1 | CHECK | Validation — Phase 1, and what M0 left owed | AFTER M1-TV1 | TODO |
| M1-TG1 | PLAN | Task generation — Phase 2: spin | AFTER the Phase 1 commit gate | TODO |
| M1-TG2 | PLAN | Task generation — Phase 3: the glowing disk and the bent light | AFTER M1-TG1's phase | TODO |
| M1-TG3 | PLAN | Task generation — Phase 4: speed and the browser | AFTER M1-TG2's phase, or M1-V1's gate on a stop | TODO |
| M1-V2 | CHECK | Validation — M1 whole, contract against code | AFTER Phase 4 | TODO |
| M1-TD | BUILD | Show-off demo — what M1 added, staged | AFTER M1-V2 | TODO |
| M1-TW | LEAD walk + CHECK scribe | Live walk — the user gate | AFTER the push that follows M1-V2 and M1-TD | TODO |
| M1-T7 | BUILD | Documentation — the tracker and the docs aligned with what shipped | AFTER M1-TW | TODO |
| M1-TZ | PLAN | Next-plan authoring — M2, everyday matter and chemistry | LAST | TODO |

## Rules
PLAYBOOK.md v13.1 + the instruction file bind every agent. Full text of every rule below: m1_rules.md. Header budget: 600 / 60.
Full-loop budget: 10 min on linux-pc for the scopes that are not ⏱, the ⏱ ones reported beside it (R26). OPT modules: OPT-B, OPT-C.
Grants (OPT-C): R2, R3, R4, each $0. Derogations, dated: none. Sizing bar: §2.1, named exceptions by id: none; E blocks: 0, M1-TB
counts. Gates to builds: 11 to 17, one TG for each later phase among them. What a capture cannot show here: motion, timing, frame rate, input feel.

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
Inherited debt (§2.4): none red. Owed, not red, all to M1-V1: 14 plant arms, M0's forced loop on its last tree, the two 'after'
durations of the v13.1 runner.

## Repo facts (so you don't explore)
Measured on linux-pc by M0-TZ, 2026-12-21, unless a line says otherwise.
- Tracker: `milestones.md`. In this plan `reports/`, `tasks/`, `logs/` and `images/` sit under `milestones/m1/`; an M0 file is named by
  its whole path. Every command runs from the repo root.
- Product: Sandbox Reactions, a falling-sand physics sandbox. The interface, plans and handoffs are in English.
- Repo: remote `origin` = git@github.com:Feynstein/sandbox_reactions.git, branch `main`; pushed through 5460dec9.
- Stack: Rust 1.99.0, wgpu 30, eframe 0.36 (egui). Crates: `sr-physics` (laws, the CPU twin, the observers), `sr-engine` (GPU
  passes, `shaders/`, headless), `sr-app` (window, web entry, panels). About 44,000 lines of Rust and WGSL.
- Contracts: `m1_contrat.md` once M1-TC writes it. `milestones/m0/m0_contrat.md` is closed, read-only, and still the law wherever
  M1's says nothing. It is about 412 KB: read it by section, never whole. The approved dependency table is its §1.2.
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
- 2026-12-21 · **The disk fills with runs: 77 % full, 211 GB free of 937**, 96 % before the lead had M0's run outputs and scratch copies
  deleted that day (`build/` 168 GB → 5.5 GB). M0's records name dumps that are gone: their scripts, logs and tables stay, the few dumps M1
  starts from too (M1-R1's and M1-D3's flags). `build/target/debug` went as well, so the first test run compiles it again. Read the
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
- Next task: M1-TE1 (Sonnet 5.6, high)
- Counters: T=7 · D=3 · V=2 · Q=0 · TI=0 · TJ=1 · TV=1 · TC=0 · TR=1 · TM=0 · TG=3 · R=3 · TE=1 · TD=1
- Open D/BLOCKED register: M1-D1 the mass jump · M1-D2 the core's swing · M1-D3 the neutron star's dark cell — all TODO, none blocks
- Outstanding commit gates: M0's close and this plan (M0-TZ, 2026-12-21)
- Carryover: none
- Awaiting lead: linux-pc desk run, from M0: `build/target/release/sandbox-reactions --adapter "Quadro RTX 4000" --measure-ui 600`, then a rebuild · one notch of a
  real mouse wheel zooms by one step (5 s) ·
  M0-D283's leftovers, refused to the agent: tests/plants/hll-species-upwinded.patch (untracked, unused) and `~/.cache/sandbox-reactions/dumps/m0-d283_*`
- Model ratings: 2026-12-21 by M0-TZ, by type alone (the three D blocks: cause not measured) — M1-TB rates the rest

# Tasks

# Phase 0 — the tools moved to M1, then the opening gates

## M1-TE1 · The harness and the launchers write to M1's folders · **BUILD** · Sonnet 5.6, high · switch · (FIRST)
- Status: TODO
- Read: this file (rules + this task) + tools/pb/verify.json (its head: `logs_dir` and the `plan_lint` scope) + docs/agent/testing.md (the rows `plan_lint`, `strings`)
- Deliver: `logs_dir` → `milestones/m1/logs` in tools/pb/verify.json and tools/pb/launch.json, the log path printed by start.sh:10 and start.ps1:9, and the same line in tests/plants/launcher-start-ignored.patch, which patches start.sh → Verify 1, 2 · the log folder named in docs/agent/testing.md:27 and running.md:21 → none — read by M1-V1 · the `plan_lint` scope read on M1's plan and m1_rules.md, its plant's text changed to a status word M1's plan holds (today it needs a `DONE` block, and M1 has none yet) → Verify 1, 2 · the record carried: `milestones/m0/logs/loop_times.jsonl` copied to `milestones/m1/logs/`, M0's file left as it is → Verify 3 · the `strings` and any other scope that reads `milestones/m0/m0_contrat.md` left on it → none — M0's contract is still the law
- Verify: 1. `python3 tools/pb/verify.py plan_lint desktop --task M1-TE1` · Pass: GO, its log under milestones/m1/logs/ · Fail: NO-GO, or a log under m0.
  2. `python3 tools/pb/verify.py --redarm plan_lint desktop --task M1-TE1` · Pass: every plant RED · Fail: GREEN, or the plant cannot land.
  3. `python3 tools/pb/verify.py report` · Pass: the `arms:` line reads as on M0's record (2026-12-21: added 36, owed 17, swept 5), and the complete loops are still listed · Fail: a report that starts from zero
- Adversarial: with an empty record every past proof is lost, and M1-V1's sweep arms everything again. Compare `--redarm --moved --eta` before and after: the count to run must not rise.
- Handoff: <placeholder>

## M1-TP · Red-team the plan · **PLAN + LEAD answers** · Opus 5.6, xhigh · switch · (AFTER M1-TE1)
- Status: TODO
- Read: this file (whole) + m1_rules.md + reports/direction.md + milestones/m0/tasks/M0-TZ.md (the inheritance ledger) + milestones.md
- Deliver: PLAYBOOK §2.1 step 1 → reports/plan_redteam.md: every Repo-facts line a finding rests on re-measured, the carry from M0 checked against the ledger's counts, the ratio of gates to builds → Verify 2 · § Resolve with the lead first put to the lead, four questions, the answers verbatim in the report and applied: R25's limits written as ruled, M1-TR1 woken or N/A, the two unplaced ideas placed in milestones.md → Verify 1
- Verify: 1. `python3 tools/pb/plan.py lint --plan milestones/m1/m1_implementation_plan.md` · Pass: GO · Fail: NO-GO.
  2. `grep -cE "^## (Findings|The carry|Ruling)$" milestones/m1/reports/plan_redteam.md` · Pass: 3 · Fail: fewer
- Adversarial: a plan that quietly keeps the black hole work alive past its limits. Read R25 as the lead would: could any block delay the stop?
- Handoff: <placeholder>

## M1-TC · The M1 contract — what Phase 1 changes, on top of M0's · **PLAN + LEAD answers** · Opus 5.6, xhigh · switch · (AFTER M1-TP)
- Status: TODO
- Carried flags: · [M0-V17] M0's contract text, to correct here: §5's G-HEAT2 and G-STAGES rows lack their [M0-TJ4] and [M0-T103] marks (O1); §6.2.4's «the twin … never shipped» is false, the binary ships it — word it by the lead's ruling, «no CPU fallback in the game» (O2); the physics hash rests on serde_json's float parse (O3) · [M0-TW walk 4] a painted stroke reads «Failed star … Age: 120 million years» one second in, as §1.10.4's remnant clock specifies
- Read: this file (rules + M1-T1 to M1-T5) + milestones/m0/m0_contrat.md §0.4, §0.5's [M0-D262], [M0-D267], [M0-D268], [M0-D277] and [M0-D293] lines, §1.9.2, §1.10.3, §1.10.4, §1.12, §3.5, §4.1, §4.6 + milestones/m0/reports/v17.md § Observations
- Deliver: m1_contrat.md (new): §0 how it sits on M0's contract, with one line for each passage it replaces, then the clause each of M1-T1 to M1-T5 builds from, M1-T5's page attributes and every new string, exact → Verify 1 · four questions to the lead, answers verbatim beside their clause: (1) what «Surface» shows in a frame where no light is read, (2) the words of the age line while a stage's clock stands, (3) how strong Heat and Cool are, from a table of what one second and one tap do, (4) what a just-painted stroke is called → Verify 1
- Verify: 1. `grep -cE "^## §(0|1|2|3|4|5) " milestones/m1/m1_contrat.md` · Pass: 6 · Fail: fewer, or a clause of M1-T1 to M1-T5 missing from it
- Adversarial: a clause that restates M0's in new words forks the law. M1's contract only adds or replaces, and names the passage.
- Handoff: <placeholder>

## M1-TB · Task-size, token and rating pass · **PLAN** · Opus 5.6, xhigh · switch · (AFTER M1-TC)
- Status: TODO
- Read: this file (whole) + PLAYBOOK.md §0 (the rubric) and §2.1 (TB) + milestones/m0/reports/size_pass.md §4
- Deliver: PLAYBOOK §2.1 step 2 over Phases 0 and 1 → reports/size_pass.md: every `Deliver:` path grep-verified and counted, splits applied, `E` blocks marked, every open block rated by the rubric with its reason named, the `Gate rung:` line → Verify 1 (the edits); the report → none — the record M1-TG1 reads
- Verify: 1. `python3 tools/pb/plan.py lint --plan milestones/m1/m1_implementation_plan.md` · Pass: GO · Fail: NO-GO
- Adversarial: a pass that finds nothing because it opened nothing. The count of paths verified is in the report.
- Handoff: <placeholder>

# Phase 1 — the black hole tried on paper and decided, and the walks' flaws fixed

## M1-R1 · Spin and the friction disk — what they take in this engine, and what they cost · **BUILD** · Sonnet 5.6, high · switch · (AFTER M1-TB)
- Status: TODO
- Carried flags: [M0-TZ, 2026-12-21] star states kept for M1 when M0's runs were deleted (each a .bin with its .observers.json; for M1-R1, R2, R3): the Giant with its black hole, build/d276/giant2/dumps/s_8700 (young, 2026-12-21) and build/td/giant/dumps/s_25416 (old, 2026-12-10, before M0-D285's gas flow); the Sun-like early and mid-life, build/m0-t124/life/dumps/s_5000 and s_68417; the ends of the Massive and the Sun-like, build/td/{massive,sun}/dumps; the Massive before its fall, build/d285/massive/dumps/s_20000
- Ask (verbatim): the lead, 2026-10-15: "in M1 id like to maybe try and do the light bending effect of a black hole and the light emission from friction in the accretion disk. Lets see if we can reproduce the kind of look there is in the movie "interstellar". Gravity lensing and all. ahh. its true that we're not in 3D... hum maybe we could only do the friction in the accretion disk or something... lets tell TZ about that so that he can write R tasks so we can figure out what well do." — then, on the friction heat: "alright lets tell TZ I want that after a research task" — 2026-12-21: "I'd like to try the spin and black hole pi if it degrades performance or takes too long to build, we quickly move to everyday chemistry stuff."
- Read: this file (rules + this task) + milestones/m0/reports/rotation_jets.md + milestones/m0/m0_contrat.md §1.4.1, §2.3, §2.6, §2.9 + docs/agent/physics.md § Gas flow and § Sinks + milestones/m0/tasks/M0-R14_probe/
- Deliver: reports/spin_disk.md, from runs of ≤ 10 min each in a scratch copy, no product code changed → Verify 1: **Measured** — gas set turning round the Giant's black hole: does a disk last, how many cells wide, how fast it drains or heats with no friction law at all, and the step's cost today on the RTX 5090 and the Quadro, on R25's dumps → Verify 2. **Candidates** — a friction law for a thin sheet (constant or α), solved explicitly with its limit on Δt or implicitly beside P5, then the angular momentum ledger, spin at the drop, a Stir tool and a view that shows motion, from M0-R14's S1 to S5. **Cost** — each candidate in ms a step and in blocks, read against R25 → Verify 2
- Verify: 1. `grep -cE "^## (Problem|Measured|Candidates|Cost|Recommendation)$" milestones/m1/reports/spin_disk.md` · Pass: 5 · Fail: fewer.
  2. `grep -cE "^\|.*(RTX 5090|Quadro RTX 4000).*ms" milestones/m1/reports/spin_disk.md` · Pass: ≥ 4, a figure for each card today and with friction · Fail: fewer · Refusal: a card busy with another project's run — NOT RUN, named
- Adversarial: the scheme's own smearing already acts like friction. Measure it with the law off first, or the law gets the credit.
- Handoff: <placeholder>

## M1-R2 · The black hole's look — bent light and a glowing disk in a flat world · **BUILD** · Sonnet 5.6, high · switch · (AFTER M1-R1)
- Status: TODO
- Ask (verbatim): M1-R1's, whose first sentence is this block's.
- Read: this file (rules + this task) + reports/spin_disk.md + milestones/m0/reports/black_hole.md + milestones/m0/m0_contrat.md §1.11 + crates/sr-engine/shaders/{render,glow}.wgsl
- Deliver: reports/hole_look.md → Verify 1: what bending light around a hole means for a sheet seen from above, with its formula and source, then two to four looks — at least one seen from above and one tilted, as the lead picked for jets in M0-R14 — each saying which part is physics and which is drawing, its cost a frame on the Quadro, its blocks · one still picture of each look, made in a scratch copy from a real dump of the Giant's hole, in images/r2/ → Verify 2
- Verify: 1. `grep -cE "^## (Problem|Looks|Physics and drawing|Cost|Recommendation)$" milestones/m1/reports/hole_look.md` · Pass: 5 · Fail: fewer.
  2. `ls milestones/m1/images/r2/*.png | wc -l` · Pass: ≥ 2, one for each look named in the report · Fail: fewer
- Adversarial: a pretty ring that any black disc would get is a sticker. A look must change with the hole's mass and with the gas around it; show two masses.
- Handoff: <placeholder>

## M1-R3 · Where a frame's time goes, and what can be won · **BUILD** · Sonnet 5.6, high · switch · (AFTER M1-R2)
- Status: TODO
- Carried flags: · [M0-TW walk 1] an empty world at Max runs 8 to 10 frames a second, 84 steps a frame, about 110 ms: the step cost the controller times leaves out the overhead around each step; ×0.1 runs at ×0.08 with no «running» note; the same star at Max runs half as fast in a game left open for hours · [M0-V16] on the Quadro a frame costs about 13 ms beyond its steps (about 2.4 on the RTX 5090), its cause not separated · [M0-TJ2] the lead: «maybe later in another milestone will we optimize further but not now» — the levers M0-T124 named, the box cut to the star among them (−39.9 ms a step early in a life); shortcut jumps; the gravity cadence
- Read: this file (rules + this task) + milestones/m0/reports/top_speed.md § Routed + milestones/m0/reports/v16.md § Frame figures + docs/agent/time_control.md + milestones/m0/reports/walk1.md (TW-W9, TW-W16, TW-W27)
- Deliver: reports/speed.md → Verify 1: the frame's time split pass by pass, steps and the rest, on the RTX 5090 and the Quadro, for an empty world at Max and the Sun-like mid-life at ×0.1, ×1 and Max, then the cause of each of the three flagged slownesses, or what was ruled out → Verify 1 · a table of levers — gain in ms, blocks, and whether it changes the physics → Verify 2. A lever that changes the physics is marked «asks the lead»
- Verify: 1. `grep -cE "^## (Problem|Measured|Causes|Levers|Recommendation)$" milestones/m1/reports/speed.md` · Pass: 5 · Fail: fewer.
  2. `sed -n '/^## Levers/,/^## /p' milestones/m1/reports/speed.md | grep -cE "^\|.*(changes nothing|asks the lead)"` · Pass: ≥ 4 · Fail: fewer
- Adversarial: a timing read while another project uses the card. Record the card's load beside every figure, and repeat the one that decides.
- Handoff: <placeholder>

## M1-TJ1 · Stop or go — spin and the black hole · **PLAN + LEAD answers** · Opus 5.6, xhigh · switch · (AFTER M1-R3)
- Status: TODO
- Read: this file (rules + this task + Phases 2 to 4) + reports/{spin_disk,hole_look,speed}.md + m1_rules.md § R25
- Deliver: reports/stop_or_go.md: R25's four limits, each beside the research's number, then the pictures, from which the lead picks a look and says go or stop → Verify 2 · **go** — the date written into R25 as the start of its build time, M1-TG1 and M1-TG2 flagged with the look and the friction law → Verify 1 · **stop** — M1-TG1 and M1-TG2 N/A by R25, the next milestone's line in milestones.md brought forward → Verify 1
- Verify: 1. `python3 tools/pb/plan.py lint --plan milestones/m1/m1_implementation_plan.md` · Pass: GO · Fail: NO-GO.
  2. `grep -cE "^## (Numbers against R25|The lead's words|What follows)$" milestones/m1/reports/stop_or_go.md` · Pass: 3 · Fail: fewer
- Adversarial: numbers read kindly. An estimate that sits under a limit only by its thin basis is told to the lead as over.
- Handoff: <placeholder>

## M1-T1 · Painting from and past the world's edge · **BUILD** · Sonnet 5.6, high · switch · (AFTER M1-TJ1)
- Status: TODO
- Ask (verbatim): the lead, 2026-12-21, at M0-TW's walk 6: «M1 makes it paint (Recommended)» for a press begun outside the world, «Send to M1 (Recommended)» for a flick released past the edge
- Read: this file (rules + this task) + m1_contrat.md (its clause) + milestones/m0/reports/walk6.md (TW6-W2, TW6-W3) + crates/sr-app/src/ui/left.rs:480-600 + crates/sr-app/src/desktop.rs:600-660
- Deliver: a press begun on the black margin and dragged in paints from the cell where it enters → Verify 1 · a stroke released past the edge paints up to the edge → Verify 1 · in crates/sr-app/src/ui/left.rs and desktop.rs, two cases in the `ui_tools` scope, two plants tests/plants/tools-edge-in.patch and tools-edge-out.patch (new) with their entry in tools/pb/verify.json → Verify 2
- Verify: 1. `python3 tools/pb/verify.py ui_tools --task M1-T1` · Pass: GO, at least 28 cases · Fail: NO-GO.
  2. `python3 tools/pb/verify.py --redarm ui_tools --task M1-T1` · Pass: both new plants RED · Fail: one GREEN
- Adversarial: a press on a panel dragged over the world must still paint nothing. Test it beside the margin's press.
- Handoff: <placeholder>

## M1-T2 · «Surface» stops dropping to 10 K · **BUILD** · Sonnet 5.6, high · switch · (AFTER M1-T1)
- Status: TODO
- Carried flags: · [M0-TW walks 1 to 6] «Surface: 10.0 K» for one read on a burning star, on 28 of 153 reads of the Massive in walk 6, and in walk 4 for eight reads in a row, exactly while a second object showed · [M0-TZ] source reading only: `surface_temperature_sb` gives 0 when the light is not positive and `surface_kelvin` floors that at 10 K (crates/sr-physics/src/observe/translate.rs:182, 213); the light outside every object goes whole to the nearest one (crates/sr-physics/src/observe/tracker.rs, `credit_light`), so a second object can take a star's halo light and leave it none
- Read: this file (rules + this task) + m1_contrat.md (its clause) + milestones/m0/reports/walk4.md (TW4-W24, TW4-W26) + the two functions above + docs/agent/readouts.md § Objects
- Deliver: the cause measured on a dump or a replay that shows the drop, one line in the handoff → none — evidence · the panel shows what the contract's clause says in such a frame, the fix in tracker.rs or in crates/sr-app/src/ui/right.rs, wherever the cause is → Verify 1 · a case with two objects and a halo, a plant (new) → Verify 2 · docs/agent/readouts.md's line → none — read by M1-V1
- Verify: 1. `python3 tools/pb/verify.py objects ui_star --task M1-T2` · Pass: GO, one case more than 33 or 19 · Fail: NO-GO.
  2. `python3 tools/pb/verify.py --redarm <the scope of the new plant> --task M1-T2` · Pass: RED · Fail: GREEN
- Adversarial: hiding the zero instead of finding it. A star that truly stops shining, a cooling remnant, must still read cold.
- Handoff: <placeholder>

## M1-T3 · The age line when a stage's clock stands still · **BUILD** · Sonnet 5.6, high · switch · (AFTER M1-T2)
- Status: TODO
- Carried flags: · [M0-TW walks 1 to 6] «1 s ≈ 0.00 milliseconds» while the age stands for minutes, from the iron core to the neutron star · [M0-TZ] source reading only: as specified — an iron core lasts about a day in the age table (crates/sr-physics/src/observe/age.rs, `tau_row`) and a timed stage stops at its end, so the rate is truly 0 and the words are what is wrong
- Read: this file (rules + this task) + m1_contrat.md (the string) + crates/sr-app/src/ui/right.rs:85-120 + crates/sr-app/src/format.rs:125-150 + crates/sr-app/tests/strings.rs
- Deliver: the contract's words in place of a rate that rounds to zero, in right.rs and crates/sr-app/src/strings.rs → Verify 1 · crates/sr-app/tests/strings.rs reads M1's string table on top of M0's, `strings`' paths with it → Verify 1 · a plant (new) → Verify 2
- Verify: 1. `python3 tools/pb/verify.py ui_star strings formats --task M1-T3` · Pass: GO · Fail: NO-GO.
  2. `python3 tools/pb/verify.py --redarm ui_star --task M1-T3` · Pass: the new plant RED · Fail: GREEN
- Adversarial: a paused game also has a rate of 0 and shows no such line today. Both cases, side by side.
- Handoff: <placeholder>

## M1-D1 · «Mass» falls by a third in one read when a star's cloud splits · **BUILD** · Opus 5.6, high · switch · (AFTER M1-T3)
- Status: TODO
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

## M1-T4 · A Heat and Cool gentle enough to use · **BUILD** · Sonnet 5.6, high · switch · (AFTER M1-D3)
- Status: TODO
- Carried flags: · [M0-TW walk 3] one second of Heat takes a 3,960 K cell past 3.3 billion K, a 0.3 s tap takes a star's core from 1.44 to 87.1 million K; the lead, 2026-12-15: «Keep, tune in M1 (Recommended)» · [M0-TW walk 5] Heat along a fast stroke is invisible, +2 to 6 K
- Read: this file (rules + this task) + m1_contrat.md (the strength the lead picked) + milestones/m0/tasks/M0-D262.md + crates/sr-app/src/ui/left.rs:465-600 + crates/sr-engine/src/step/edit.rs:320-345
- Deliver: the ruled strength, without a changed key in assets/physics.json, which would make the calibration stale (Hazards) → Verify 1, 3 · the cases that hold the old figures brought to the new ones, a plant (new) → Verify 2 · docs/agent/physics.md § Player edits → none — read by M1-V1
- Verify: 1. `python3 tools/pb/verify.py ui_tools edits --task M1-T4` · Pass: GO · Fail: NO-GO.
  2. `python3 tools/pb/verify.py --redarm <the scope of the new plant> --task M1-T4` · Pass: RED · Fail: GREEN.
  3. `git diff --stat -- assets/` · Pass: empty · Fail: any line
- Adversarial: a hold must do the same at 30, 60 and 390 frames a second, as M0-D262 made it.
- Handoff: <placeholder>

## M1-T5 · A probe that plays a life in the browser and reads it · **BUILD** · Sonnet 5.6, high · switch · (AFTER M1-T4)
- Status: TODO
- Read: this file (rules + this task) + m1_contrat.md (the page attributes) + docs/agent/running.md § The web build + web/smoke.mjs + crates/sr-app/src/web.rs + crates/sr-app/src/desktop.rs:405-440
- Deliver: the page says what it is doing — step, sim time, the star's stage, frames a second — as attributes beside `srState`, in crates/sr-app/src/web.rs and desktop.rs → Verify 1 · web/life.mjs (new): opens the page with a preset at Max, writes one line every 5 s to a log, stops at the ending or at `--minutes`, says GO only when an ending was read → Verify 2 · a `life-start` case in tests/web/check.sh and tools/pb/verify.json, from the drop to the first light → Verify 1 · its plant (new) → Verify 3 · docs/agent/running.md → none — read by M1-V1
- Verify: 1. `python3 tools/pb/verify.py web --task M1-T5` · Pass: GO, 7 cases · Fail: NO-GO.
  2. `node web/life.mjs --preset giant --minutes 3` · Pass: a log whose step rises, and NO-GO for want of an ending · Fail: GO with no ending, or a step that stands.
  3. `python3 tools/pb/verify.py --redarm web --task M1-T5` · Pass: the new plant RED · Fail: GREEN
- Adversarial: a hidden page may be slowed by Chrome itself, and that is not what a visitor sees. Say in the log whether the page was visible to Chrome, and on which card it drew.
- Handoff: <placeholder>

## M1-T6 · Three lives in Chrome, measured · **BUILD** · Sonnet 5.6, high · switch · (AFTER M1-T5)
- Status: TODO
- Read: this file (rules + this task) + docs/agent/running.md § The web build + the log format M1-T5 left
- Deliver: the lead's command for the three presets to their endings, one after the other, with its time from a 3-minute run → none — the lead's run, over 10 min [NOT RUN — for you] · reports/web_life.md: each life's ending, its wall time, frames a second early, mid-life and at the ending, beside the desktop's on the same card, and memory at the start and at the end → Verify 1 · each thing that is broken a D, each thing that is slow a flag to M1-TG3 → none — the lint reads them
- Verify: 1. `grep -cE "^\| (Sun-like|Massive|Giant) " milestones/m1/reports/web_life.md` · Pass: 3, each with an ending or the reason it has none · Fail: fewer
- Adversarial: a life that ends on the RTX 5090 says little about a visitor's PC. Read one life on the Quadro as well, or say it was not.
- Handoff: <placeholder>

## M1-TR1 · The sweep made short — the whole-life scopes' plants armed on short runs · **BUILD** · Sonnet 5.6, high · switch · (AFTER M1-T6)
- Status: DEFERRED (wake: the lead's yes at M1-TP to § Resolve with the lead first, item 3)
- Read: this file (rules + this task) + docs/agent/testing.md (the ⏱ rows) + m1_rules.md § R26 + milestones/m0/reports/test_time_1.md
- Deliver: `conservation`, `age`, `touch`, `fit`, `squeeze`, `endings` and `stages`: each plant armed on the shortest run that turns it red — a dump and a window, or the one case it breaks — the clean arm and the scope itself unchanged → Verify 1, 2 · a plant that no short run turns red stays long, named with its time → none — the handoff
- Verify: 1. `python3 tools/pb/verify.py --redarm --moved --eta --task M1-TR1` · Pass: under 8 h, against 41 h 52 min on 2026-12-21 · Fail: more.
  2. for each plant made short, `python3 tools/pb/verify.py --redarm <scope> --task M1-TR1` · Pass: RED · Fail: GREEN; a run over 10 min is the lead's
- Adversarial: a short run that goes red for another reason than the planted bug. The failing check must be the one the plant names.
- Handoff: <placeholder>

## M1-TV1 · UI/UX pass — the star panel, the edge and the tools · **BUILD** · Sonnet 5.6, high · switch · (AFTER M1-TR1)
- Status: TODO
- Read: this file (rules + this task) + docs/agent/running.md § Captures + m1_contrat.md
- Deliver: every state Phase 1 changed captured into images/tv1/ and looked at — a star with a second object beside it, an iron core's age line, strokes from and past each edge, one second and one tap of Heat, the neutron star at zoom 8 — each filed as a D, flagged for the lead or passed with one line → Verify 1 · a page with only the captures that need the lead's eyes, the remarks verbatim in reports/review1.md, then triaged → Verify 1
- Verify: 1. `ls milestones/m1/images/tv1/*.png | wc -l` · Pass: ≥ 9, one for each state above, every one named in tasks/M1-TV1.md · Fail: fewer, or a capture with no verdict
- Pass: every state captured, looked at and triaged. Fail: a state missing, or a remark not tied to a capture
- Adversarial: the neutron star's dark cell and the core's swing move with time; one still that looks right proves nothing. Take five, spread over the life.
- Handoff: <placeholder>

## M1-V1 · Validation — Phase 1, and what M0 left owed · **CHECK** · Opus 5.6, xhigh · switch · (AFTER M1-TV1)
- Status: TODO
- Carried flags: · [M0-TE-V13.1, M0-TW] owed from M0: 12 plant arms by the harness's count, plus `stage-hold-one` and `stage-hold-long`; M0's forced loop on its last tree (M0-V17-r2, never run) and `touch age` after M0-D270 — this block's sweep and forced loop discharge all four · [M0-TH-adopt-c] the v13.1 runner's 'after' durations, against M0-V16-r2's loop of 3 h 37 min and `endings`' red arm of 2 h 34 min
- Read: m1_contrat.md + the handoffs of M1-TE1 to M1-TV1 + the delivered files, each by the section it covers + PLAYBOOK.md §14.3 (the V template)
- Deliver: reports/v1.md: contract against code for M1-T1 to M1-T6 and M1-D1 to M1-D3, each defect its own D → Verify 1 · the sweep, then the forced loop, both the lead's runs [NOT RUN — for you] → Verify 1, 2 · the phase's stubs, the header's budget, `rung_record.py report`'s table and `verify.py copies` → none — in the report and the lint
- Verify: 1. `python3 tools/pb/verify.py --redarm --moved --task M1-V1` · Pass: GO and ` · 0 arms owed` · Fail: a GREEN plant, a D each.
  2. `python3 tools/pb/verify.py --all --force --phase M1-TE1 --task M1-V1` · Pass: GO, every scope present · Fail: NO-GO, a D each; R22 reads an outcome rounding moved
- Done when: the verdict is recorded, its D's filed, the register updated, and the web build of the closed tree offered to the lead for the site (R20)
- Adversarial: an all-green loop on readouts nobody looked at. Name what was measured and what was only seen.
- Handoff: <placeholder>

> **Commit gate (lead) — Phase 1:** `git add -A && git commit -m "M1 Phase 1: the walks' flaws fixed, spin and the black hole decided" && git push`

# Phase 2 — spin that can be given, seen and counted (only on M1-TJ1's go)

## M1-TG1 · Task generation — Phase 2: spin · **PLAN** · Opus 5.6, xhigh · switch · (AFTER the Phase 1 commit gate)
- Status: TODO
- Carried flags: · [M0-TB] two near-ceiling blocks of M0's first plan kept a part that had its own check, and two tuning blocks kept checks that needed the recalibration their own tuning forced: cut one notch smaller than the ceiling (milestones/m0/reports/size_pass.md §4) · [M0-R14] the order: the angular momentum ledger, spin at the drop, a Stir tool, a view and a readout that show it — off by default, the presets' endings and calibration untouched
- Read: this file (rules + Phases 1 to 3) + m1_rules.md § R25 + reports/{stop_or_go,spin_disk,size_pass}.md
- Deliver: PLAYBOOK §2.2's TG for Phase 2 alone: its contract clauses in m1_contrat.md, its blocks sized to §2.1, its TV, and a closing V that reads R25's limits on the real build → Verify 1
- Verify: 1. `python3 tools/pb/plan.py lint --plan milestones/m1/m1_implementation_plan.md` · Pass: GO · Fail: NO-GO
- Adversarial: spin that changes a preset's ending without the player asking for it.
- Handoff: <placeholder>

# Phase 3 — the disk's friction and the hole's look (only on M1-TJ1's go)

## M1-TG2 · Task generation — Phase 3: the glowing disk and the bent light · **PLAN** · Opus 5.6, xhigh · switch · (AFTER M1-TG1's phase)
- Status: TODO
- Read: this file (rules + Phases 2 and 3) + m1_rules.md § R25 + reports/{stop_or_go,spin_disk,hole_look}.md
- Deliver: PLAYBOOK §2.2's TG for Phase 3 alone: the friction law with its oracle (R8), its heat in the ledger, the look the lead picked, their TV, and a closing V that reads R25's limits → Verify 1
- Verify: 1. `python3 tools/pb/plan.py lint --plan milestones/m1/m1_implementation_plan.md` · Pass: GO · Fail: NO-GO
- Adversarial: a glow painted on rather than earned. The disk's colour comes from the friction's heat, or the block says it is drawing.
- Handoff: <placeholder>

# Phase 4 — speed and the browser

## M1-TG3 · Task generation — Phase 4: speed and the browser · **PLAN** · Opus 5.6, xhigh · switch · (AFTER M1-TG2's phase, or M1-V1's gate on a stop)
- Status: TODO
- Read: this file (rules + Phases 1 and 4) + reports/{speed,web_life}.md + m1_rules.md § R20, § R26
- Deliver: PLAYBOOK §2.2's TG for Phase 4 alone: one block for each lever that changes nothing in the physics, the best first, then the browser's faults, then each lever that changes the physics put to the lead with its gain, before its block → Verify 1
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
- Read: this file (rules + this task + the handoffs since M1-TE1) + docs/agent/ + milestones.md
- Deliver: docs/agent/ and milestones.md say what M1 shipped, every name in them found in the code → Verify 1
- Verify: 1. `python3 tools/pb/verify.py plan_lint strings --task M1-T7` · Pass: GO · Fail: NO-GO
- Adversarial: a page that describes the plan instead of the code. Grep each name it gives.
- Handoff: <placeholder>

## M1-TZ · Next-plan authoring — M2, everyday matter and chemistry · **PLAN** · Opus 5.6, xhigh · switch · (LAST)
- Status: TODO
- Read: this file (whole) + milestones.md + reports/direction.md § 3 + reports/walk1.md + milestones/m0/reports/sandbox_interview.md §4 (B22 to B25, B34)
- Deliver: PLAYBOOK §2.4's TZ → milestones/m2/: the plan, its rules and its folders, the facts re-measured, every rule, grant and hazard carried, retired or replaced in a ledger → Verify 1 · this plan closed clean → Verify 1
- Verify: 1. `python3 tools/pb/plan.py lint --plan milestones/m2/m2_implementation_plan.md` · Pass: GO · Fail: NO-GO
- Adversarial: a fact, a hazard or a grant dropped in silence. The ledger counts them.
- Handoff: <placeholder>
