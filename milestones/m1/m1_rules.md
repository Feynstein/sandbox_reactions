# M1 rules — full text (the plan's `## Rules` is the index)

Binding as if it sat in the plan (PLAYBOOK §11). Numbers are never reused across milestones: R1–R23 are M0's, R24 on are M1's. A
rule carried from M0 states its operative clause here and cites `m0_rules.md § R<n>` for the lead's words and its history; that
file is closed and never edited. A grant is a lane, never a licence: anything paid, a run over 10 minutes, a visible window or
anything irreversible is still asked every time (PLAYBOOK §13 OPT-C). Grants buy execution, never acceptance.

## Carried from M0
- **R1 · The Python venv.** One git-ignored `.venv/` at the repo root when a task needs packages. A package outside the approved
  table still asks. — m0_rules.md § R1
- **R2 · Grant, BUILD lane.** Compile, run the deterministic suites and the smokes, fetch approved libraries, with no ask. Excluded:
  a library outside the approved table, a system-wide install, a run over 10 minutes. Ceiling $0. — m0_rules.md § R2
- **R3 · Grant, installs.** The approved table's tools, user-level, each logged with its version. Excluded: sudo, anything paid or
  outside the table, removing what the lead installed. Ceiling $0. — m0_rules.md § R3
- **R4 · Grant, DEBUG lane.** Run your own build headless or in a private Xvfb display you start and stop, to check your work. Never
  acceptance; a window on the lead's desktop still asks. Ceiling $0. — m0_rules.md § R4
- **R6 · Modules.** OPT-B (the demo) and OPT-C (R2–R4) on; OPT-A, D, E, F and G off. — m0_rules.md § R6
- **R7 · Copyleft.** No GPL-family code enters the game: studied for ideas, never copied, translated or paraphrased. An LGPL library
  only as a separately linked file. — m0_rules.md § R7
- **R8 · Physics oracles.** A physics behaviour passes only against a cited reference (an exact solution, a published relation, a
  measured value) within a stated tolerance, its scope red-armed. A capture that looks right proves looks only. — m0_rules.md § R8
- **R11 · Scopes.** GPU scopes are modules of one test binary, `crates/sr-engine/tests/gpu/`, run as `bash tests/gpu.sh <module>
  physics`; pure-CPU scopes go through `tests/cpu.sh`. Each scope has its row in docs/agent/testing.md. — m0_rules.md § R11
- **R12 · ⏱ scopes.** The whole-life and timing scopes. A run over 10 minutes is the lead's, in one visible terminal. How an owed run
  is called: R26. — m0_rules.md § R12
- **R13 · Physics on the GPU.** Every GPU number names its adapter. Each pass's CPU f64 twin comes before its shader. A red row whose
  tolerance or FROZEN clause is at stake is a D or a question, never a looser number. — m0_rules.md § R13
- **R17 · Scope names** use letters, digits and `_`; a hyphen written in a contract or a block reads `_`. — m0_rules.md § R17
- **R20 · The site is `../tykun_games`'s.** Agents here never deploy, never write on `games-box`, never edit that project. This
  project's web work ends at `web/dist`. On the lead's word that a build is ready, the block that closes on it writes in
  milestones.md: `Web build ready: <folder> · <commit, or tree id> · <date> · <what changed>`. The page needs no cross-origin
  isolation, and nothing of ours computes on the server. — m0_rules.md § R20
- **R21 · Any card runs any scope.** The RTX 5090, the Quadro RTX 4000, and laserax-ai-server's RTX 4090 and RTX 3060. A software
  rasteriser is never a physics or timing card. A timeout is raised, never answered by a re-run elsewhere. — m0_rules.md § R21
- **R22 · Rounding is not a defect.** One case that ends differently, or never ends, on another card or run is dropped with its two
  readings in the handoff: no D, no probe, no re-run. A case wrong everywhere, a broken law, a crash, or a result the code moved
  stays a defect. — m0_rules.md § R22
- **R23 · Naming the next task** names its model and level, read from its heading, and brings the register's `Next task:` up to date
  first. — m0_rules.md § R23
- **Considered and REJECTED (false economy).** M0-TB's ten items stay binding: an agent proposing one asks the lead with new
  evidence, never applies it. — m0_rules.md § Considered and REJECTED

## R24 · Boxes — Windows paused until Steam (the lead, 2026-12-21, at M0-TZ)
- The lead picked "Pause it until Steam", shown as: "M1 is built and checked on the Linux PC only. The owed Windows checks are
  dropped and return with the Steam milestone. Less work now, but Windows problems surface late." It replaces R5; R15's
  win-laptop table sleeps with it.
- **In use:** linux-pc (hostname laserax-ai) and laserax-ai-server (over SSH, GPU runs). A verdict names its box.
- **Paused:** win-laptop. No block runs there, and no handoff lists a check as owed there. Its routes in the code (start.bat,
  start.ps1, `--offscreen-window`, the `Laser2025-20` cases) stay in place: not extended, not deleted.
- **Wake:** the Steam milestone (M6), or the lead's word. Its first task is then a full run on that laptop; the last GO there of each
  scope is in milestones/m0/reports/v17.md § Owed, the laptop's facts and hazards in m0_rules.md.
- **Both Linux boxes, one route each:** a check `laserax-ai-server` cannot run (`toolchain`, `desktop`, `web`, `capture`,
  `measure_ui`) runs on linux-pc.

## R25 · Stop or go on spin and the black hole (the lead, 2026-12-21, at M0-TZ; the limits ruled 2026-12-22, at M1-TP)
- The lead: "I'd like to try the spin and black hole pi if it degrades performance or takes too long to build, we quickly move to
  everyday chemistry stuff."
- **The limits — the lead's**, «The four proposed limits (Recommended)»:

| Limit | Stop when | Read on |
|---|---|---|
| A step, with spin and friction on | more than +10 % | the Giant with its black hole, build/d276/giant2/dumps/s_8700.bin, on the RTX 5090 and the Quadro RTX 4000 |
| A step, in a world where nothing spins | more than +2 % | the Sun-like mid-life, build/m0-t124/life/dumps/s_68417.bin, on the same two cards |
| Drawing the hole's look | more than +1 ms a frame | the Quadro RTX 4000 |
| Build time | not on screen 10 days after Phase 2's first task starts | the end date below |

- **End date:** not set. M1-TG1 writes it here as its first act: the day of its own `started` stamp plus 10 calendar days («At its
  first own task (Recommended)»). Once written it never moves: not for a D, a long run, a blocked task or a day off.
- **On screen** means: the glowing disk round the Giant's black hole, in the look picked at M1-TJ1, in the game's own window, in a
  capture the lead has seen.
- **Against what.** The +10 % counts spin and friction together, once over Phases 2 and 3: both on against both off, same build, same
  dump. The +2 % is the new build with both off against the build Phase 2 started from, whose binary Phase 2's first BUILD block
  keeps in `build/r25/` before its first edit.
- **How.** `headless --scene preset:<giant|sun> --load-dump <dump> --steps 200 --timing --adapter "<card>"`, 3 runs each way, taken in
  turn, `step_ms_mean`'s medians. At M1-TP three runs of one build spread by up to 1.8 %, the first run the slow one; the medians hold.
- **The lead said go** (M1-TJ1, 2026-12-22, reports/stop_or_go.md): «Go, picture first (Recommended)». The order: the count of turning
  motion, spin at the drop, the window on the hole; then friction, its strength picked by the lead on pictures; then the Stir tool and
  the view that shows motion, if days are left.
- **A quiet card** (M1-TJ1, how to read, no limit changed): on 2026-12-22 another program's load took the unchanged build from 2.69 to
  7.09 ms on the RTX 5090. A reading counts when the «off» runs, the first set aside, agree within 1 %; else it is taken again, never called under or over.
- **Before any spin** (M1-TP, 2026-12-22, linux-pc): the Giant 18.2 ms a step on the RTX 5090 and 131 ms on the Quadro, the Sun-like
  2.68 and 6.46 ms. So +10 % is 1.8 and 13 ms, and +2 % is 0.05 and 0.13 ms.
- **Who reads it, and when.** M1-TJ1, from the research's numbers. Then every block of Phases 2 and 3, before its first edit: today's
  date against the end date, and the last figures on record against the limits. Then each phase-closing V of those phases, all four on
  the real build, **before its sweep**.
- **What a stop does.** The block that reads a limit over says so to the lead in the same turn and marks every black hole block left
  N/A by this rule; any block type may write those marks. It files one D at the head of Phase 4 that takes out what was built, unless
  that is off by default and costs nothing. No "make it faster first" block is filed. The plan goes on: Phase 1 to its end if
  it is still open, then M1-TG3, «Speed and browser, then chemistry (Recommended)» (the lead, 2026-12-22), then M2.
- **Why 10 days.** M0 closed 7.2 blocks a day (543 in 75 days), so 10 days is about 70 blocks, fixes included, against the 12 or so
  builds M0-R14's list implies. A thin basis: M0-R14 counted jets, not this look.
- **Spin changes how stars end** (M0-R14), so spin is off by default and the three presets keep their endings and their calibration.

## R26 · ⏱ runs and the loop's budget (M0-TZ, 2026-12-21; cheap to reverse)
- **An owed run of a ⏱ scope carries `--force`.** Twelve scopes list no engine or physics source in their `paths`: stages, endings,
  touch, conservation, age, squeeze, fit, fps, top_speed, virial, thermostat, sun_burn. After a physics change an unforced run
  answers GO on old bytes, as `stages` did on 2026-12-21 (GO in 0.1 s; forced, NO-GO). A block that changes the engine or the physics names
  in its handoff which of the twelve it could have moved.
- **The budget has two lines.** The scopes that are not ⏱: 10 min on linux-pc, M0's budget, a TR when the median of the last three
  counted loops passes it. The ⏱ scopes: reported beside it and never counted; they are the lead's runs.
- **What the last measurements say** (linux-pc): the last whole forced loop 3 h 37 min (M0-V16-r2, 2026-12-08), its wall set by the ⏱
  lives; the other 92 scopes 47 min summed over 8 jobs. `touch`, `fit`, `squeeze`, `endings` and `stages` whole, in one call: 3 h 33 min
  (M1-TR1b, 2026-12-24, before `touch`, `fit` and `squeeze` ran their own tests side by side, M1-D17). Their plants' short arms, same
  day: `q-h-tiny` 42 s, `preset-wide` 3 min 17 s, `stage-hold-one` 5 min 41 s, `stage-hold-long` 5 min 31 s, `fate-swap` 15 min 16 s,
  `edit-ignored` 21 min 40 s; `conservation`'s and `age`'s nine arms 50 min 44 s in all (M1-TR1a). The sweep of every moved plant is
  estimated at 4 h 06 min (`--redarm --moved --eta`, 2026-12-24, a thin basis), against 41 h 52 min on 2026-12-21.
