# M0 rules — full text (the plan's `## Rules` is the index)

Binding as if it sat in the plan (PLAYBOOK §11). Numbers are never reused across milestones. A
grant states scope · exclusions · ceiling, and is a lane, never a licence: anything paid, a run
over 10 minutes, a visible or foreground-stealing window, or anything irreversible is still asked
every time (§13 OPT-C). Grants buy execution, never acceptance.

## R1 · The Python venv
- Index row, moved verbatim from the plan's Rules table (M0-TC6): A Python `.venv/` at the repo root is allowed when a task needs one (the lead, 2026-10-08)
- The lead, 2026-10-08: "we can create a .venv here in this folder for python if we need it".
- Scope: one `.venv/` at the repo root, git-ignored, created when a task's `Deliver:` needs Python
  packages. The playbook's own tools need none (standard library only, annex §A.0).
- Exclusions: a package outside the approved dependency table still asks (§4 Rule 2); the venv is
  never copied into a scratch copy — `tools/pb/scratch_copy.sh` symlinks it (§11).

## R2 · Grant — BUILD lane (OPT-C)
- Index row, moved verbatim from the plan's Rules table (M0-TC6): Grant, BUILD lane: compile, run the deterministic suites and the smokes, fetch approved libraries — no ask; $0
- The lead, 2026-10-08, picked "Build and test (Recommended)", shown as: "Compile, run the test
  suites and fetch the approved libraries on their own."
- Scope: on linux-pc, and on win-laptop once it is in play: compile the game and its tools; run
  every deterministic suite, the headless smoke and the web build's smoke; fetch the libraries the
  approved dependency table names, through the stack's own package manager. Granted means run —
  handing a granted run back to the lead is the failure this lane closes.
- Exclusions: a library outside the approved table (ask, §4 Rule 2) · a system-wide install (R3
  says which are the agent's) · a run expected to take over 10 minutes (§4 Rule 4: the lead's, in
  one visible terminal) · anything paid.
- Ceiling: $0.

## R3 · Grant — installs, on both PCs
- Index row, moved verbatim from the plan's Rules table (M0-TC6): Grant, installs: the approved table's tools, user-level, on linux-pc and win-laptop; on win-laptop the agent does the setup itself; $0
- The lead, 2026-10-08: "this pc only for now, but I also work on a windows laptop, so when an
  agent finds out hes on windows, he drains the installs and the setup" — my reading: on the
  Windows laptop, the agent does the installs and the setup itself — then picked "Install
  approved tools, both PCs (Recommended)", shown as: "Like your Windows rule: an agent installs
  what the approved list names (e.g. the Rust toolchain in your home folder). Anything paid still
  asks."
- Scope: the tools the approved dependency table names — a compiler toolchain, a build tool, the
  web target's toolchain, an SDK the table lists — installed user-level (the home folder or a
  project-local folder) on linux-pc and win-laptop; on win-laptop, the whole environment setup the
  table implies, the box probed first (§4 Rule 5). Each install is logged in the task's log with
  its version, and the version lands in Repo facts.
- Exclusions: anything paid · anything outside the approved table · a system-wide install that
  needs sudo on linux-pc or an elevation prompt on win-laptop — handed to the lead as one command
  tagged `[NOT RUN — for you]` · removing or downgrading anything the lead installed.
- Ceiling: $0.

## R4 · Grant — DEBUG lane (OPT-C)
- Index row, moved verbatim from the plan's Rules table (M0-TC6): Grant, DEBUG lane: run your own build headless or off-screen to check it — on win-laptop the window placed off-screen, never focused, out of the taskbar (M0-TJ3) — never acceptance; a visible window still asks
- The lead, 2026-10-08, picked "Run the game off-screen (Recommended)", shown as: "Agents run their
  own build headless to check their work — never as your acceptance. Opening a visible window
  still asks you each time."
- Scope: run your own build headless — offscreen rendering, or a private virtual display (Xvfb)
  that the run starts and stops itself — to check your own work before handoff. Its frames are
  evidence for your handoff. [M0-TJ3] On win-laptop, which has no private display, the game's window
  placed outside every monitor's area, never activated and kept out of the taskbar (`--offscreen-window`,
  contract §6.6) counts as off-screen: it never shows on the lead's screen. The lead, 2026-10-08, at
  M0-TJ3, picked "Off-screen window (Recommended)", shown as: "Agents open the game window outside the
  visible screen area (never focused, not in the taskbar) on the laptop's own GPU, and R4 (the debug-run
  grant) is extended to count that as off-screen." (reports/win_laptop.md § Ruling, Q3).
- Exclusions: a window on the lead's desktop (asked each time) · acceptance: a DEBUG run never
  closes a `Pass:` the lead or a V owns · a run over 10 minutes.
- Ceiling: $0.

## R5 · Boxes [amended by M0-TJ3, 2026-10-08 — the old text in the plan's Superseded section]
- Index row, moved verbatim from the plan's Rules table (M0-TC6): Boxes: linux-pc and win-laptop both in play — any block, lot V's included, runs on the box the lead is on (M0-TJ3); probe the box first; every verdict names its box
- The lead, 2026-10-08: "this pc only for now, but I also work on a windows laptop"; then, at M0-TJ3,
  "Build and close lots anywhere", shown as: "A lot can also be validated on the laptop: PC-only checks
  are marked owed, the next validation on the PC runs them, and the final one (M0-V17) runs them all.
  Consequence: nothing waits for the PC, but a PC-only problem can surface a lot or more later."
  (reports/win_laptop.md § Ruling, Q1).
- Two boxes are in play for M0: linux-pc (hostname laserax-ai) and win-laptop (Laser2025-20). Every
  block — BUILD, CHECK or PLAN, the lot V's included — runs on the box the lead is on; how a block
  written for one box reads on the other is R15's. An agent probes its box before phrasing any command
  (§4 Rule 5): `uname -a` on POSIX, `$PSVersionTable` on Windows. A scope only one box can run declares
  `box: <hostname>` in the manifest and reads `owed on <box>` elsewhere, never NO-GO (§8); the next V
  run on that box runs it, and M0-V17 runs every check still owed on linux-pc (R15). Every verdict
  names its box.

## R6 · Modules assumed at bootstrap
- Index row, moved verbatim from the plan's Rules table (M0-TC6): Modules: OPT-B on; OPT-A, D, E, F, G off — assumed at bootstrap, confirmed by the lead at M0-TP (2026-10-08)
- OPT-B (show-off demo) on: the lead asked for the star's life "As a first demo"; M0-TG places a TD
  after the final V.
- Off: OPT-A (no measurement campaign yet; a later plan may turn it on for performance work) ·
  OPT-D (no real user data) · OPT-E and OPT-F (one product: story mode and sandbox mode are modes of
  one game) · OPT-G (the lead's own game: "be able to sell it on steam").
- Declared in reports/bootstrap.md §4; confirmed by the lead at M0-TP, 2026-10-08: "Yes, as
  assumed (Recommended)" (reports/plan_redteam.md §8).

## R7 · Copyleft
- Index row, moved verbatim from the plan's Rules table (M0-TC6): No copyleft code (GPL family) in the game: studied for ideas, never copied or translated — the lead's ruling at M0-TP (2026-10-08)
- The lead, 2026-10-08, at M0-TP: "No copyleft code (Recommended)", shown as: "The game stays
  closed-source and sellable on Steam with no duty to publish its code. GPL projects like The
  Powder Toy are studied for ideas only, never copied or translated; an LGPL library only as a
  separately linked file (rule R7 as written)."
- No copyleft source (GPL, AGPL, or an LGPL library linked statically) enters the tree. Copyleft
  projects — The Powder Toy among them, its licence to be read by M0-R1 (UNVERIFIED until then) —
  are studied for ideas and behaviour, never copied, translated or paraphrased line by line.
  Every dependency's licence sits in the approved table, copyleft flagged (§4 Rule 2).
- Why: the lead's "be able to sell it on steam" and the ruling above — a closed-source commercial
  game, which copied copyleft code would oblige to publish its source.

## R8 · Physics oracles
- Index row, moved verbatim from the plan's Rules table (M0-TC6): Physics oracles: a physics behaviour passes only against a cited reference result within a stated tolerance
- Every physics behaviour the contract fixes names its oracle — an analytic solution, a published
  relation or a measured value, with its source — and a tolerance; a harness scope checks the
  engine against it and is red-armed by a planted bug (§8). A capture that looks right is
  evidence of looks only: for physics it is NOT PROVEN (synthetic).
- Why: §8's "Real data, or it is not proven", read for a simulation under the lead's "Real laws,
  squeezed scale" (reports/sandbox_interview.md, answer 1, shown as "Tests check each law's exact
  answers, not the real Sun's numbers"): its real data are each law's exact answers in sandbox
  units, and nature's measured numbers anchor only the readouts' translation to real units
  (re-worded at M0-TP, 2026-10-08, on the lead's "Rewrite them (Recommended)"). The lead wants "as
  much physics as we can"; without oracles, plausibility drifts unnoticed.

## R9 · The routine — one harness, one order (PLAYBOOK §4 Rule 4)
- Written by M0-TH, 2026-10-08. The runner is `tools/pb/verify.py` over `tools/pb/verify.json`; how to add a
  scope, its count parser for this stack and what each scope costs: `docs/agent/testing.md`.
- The order, for every task that builds or changes something checkable: (1) author the artifact and its scope,
  with the scope's planted bugs (`tests/plants/<plant>.patch`, or a command for a file that moves); (2) iterate on
  **your scope alone** until green (`verify.py <scope> --task <ID>`); (3) red-arm **what the task added** — a scope, or
  a plant in an existing scope (`verify.py --redarm
  <scope> --task <ID>`: the plants only; the clean copy is the scope's own green run on this tree (`--with-clean` for a fresh one) — each plant NO-GO; with no green run of the scope on these bytes it refuses, naming
  `verify.py <scope> --task <ID>` [M0-D178]); a plant whose **check the task changed** — its scope's manifest entry, its
  `plants` entry, the script or patch file it runs — is not armed here: (5)'s claim lands it and leaves it `arm owed` to
  the phase-closing V (an explicit `--redarm <scope>` in the task arms it early and clears it) [M0-TE-V13.1, now PLAYBOOK
  §4 Rule 4, v13.1; the old text in m0_superseded.md]; a scope the task only runs is not re-armed, the sweep covers it [M0-TE-V12.3]; (4) make every plan edit through `plan.py`; (5) your claim is your
  **last call**, `verify.py <scope>… --claim --task <ID>` — a smoke: your own scopes once, the plants the block added
  (a proof already on the same bytes stands), a plant whose check it changed landed and left `arm owed` (`<scope> · arm
  owed: <n> plant(s) landed, not armed`, never changing the smoke's verdict; a plant that cannot land ends the claim NO-GO)
  [M0-TE-V13.1], and the flags, every other scope a path you touched
  reaches named `left to the V`; never `verify.py --changed`; read against the task's own start that `plan.py show`
  records, never a commit, so no commit is needed between tasks (R10) [M0-TE-V13; `--claim` arrives with M0-TH-adopt-b's
  swap]; (6) write the handoff from that call; (7) a fix after step 5 is re-verified scoped, one block per scope it could
  have moved; a test the task is not building that fails gets one fix and one re-run, then a D — unless the fault is the
  plan's or the contract's own text, corrected and re-run with no D; a failure on bytes that did not change is read, not
  run again [M0-TE-V13]. The sweep first (`verify.py --redarm --moved`: every plant `arm owed` by a task of the phase
  armed — a GREEN one charged to the task whose claim left it owed, its D filed as usual — and a plant re-armed only when
  a file it reaches moved, a test it runs changed, or it has no proof; NO-GO while an arm stays owed or a plant reads
  GREEN), then the complete loop, forced (`verify.py --all --force --phase <the phase's first task>`: every scope truly
  runs once a phase; it refuses while an arm is owed) [M0-TE-V13.1: the order reversed, now PLAYBOOK §4 Rule 4, §8,
  v13.1; the arm owed from M0-TH-adopt-c's swap], run at phase-closing V and TR blocks, never
  per task — the V files each red as a D naming the task and hands its commit gate only on a GO sweep and ` · 0 arms
  owed`; a commit gate outside a phase-closing V names the arms owed above its line [M0-TE-V13.1]; no green runs twice in any task, and a second green loop on an
  unchanged tree is waste, named in the handoff. Now PLAYBOOK §4 Rule 4's two tiers (v13; the arm owed v13.1); the old text in the plan's
  Superseded section and m0_superseded.md.
- Scope: a scope is a manifest entry, never a second runner. Every task that builds a contract surface adds its
  scope or case; a scope only a plant can turn red is unfinished. A scope without paths is a placeholder.
- Budget: the complete loop's wall clock on linux-pc is held under 600 s (Rule 4's 10-minute line; measured 3.2 s
  warm at M0-TH). Over it, or on the lead's word, a TR measures and files the fixes — no other trigger.
  [M0-TJ3] The same 600 s on win-laptop, in play since M0-TJ3 (R5) — PLAYBOOK §8 states the budget per box;
  measured 97.7 s wall there (3 scopes, 500 passed, M0-TE-win-r2, 2026-10-08). Each V restates its own box's.
  [M0-TE-V12.3] Read at an idle box (now PLAYBOOK §4 Rule 4, v12.3): the loop's seconds normalised by the load it ran
  under, the median of the box's last three counted complete loops against the 600 s, the raw beside it; a loop run
  over the box's CPUs, or with no load sample, is never counted.
  [M0-TE-V13] Stated in plain seconds (now PLAYBOOK §4 Rule 4 and §2.3, v13): no block waits for a quiet box; the loop
  the budget times is the V's forced one — a loop that read a pass or a known red timed part of the tree and is never
  counted — and each run prints its seconds against the 600 s, raw and normalised.
  [M0-TE-V13.1] In hours and minutes (now PLAYBOOK §4 Rule 4, v13.1, items 3 and 5): the budget reads 10 min — 600 s in
  the runner's records, every comparison made on them; «plain» keeps v13's sense, not normalised for load. Every
  duration a person reads — a handoff, a report, an ETA, a budget line — is `<s> s` under a minute, `<m> min`, or
  `<h> h <mm> min`; an estimate is one number with its basis, `~<duration> — basis: <what was measured> on <box>`
  (a thin basis said in one line), never `first run`, `ETA ?` or a range.
- Why: PLAYBOOK §4 Rule 4 — iterating on a moving artifact under a wide loop costs the lead's time, and a check
  nobody has seen red proves nothing.

## R10–R14 · The Build preamble — every build lot's shared rules
- Written by M0-TG (2026-10-08) once above the build lots; hoisted here by M0-TB (2026-10-08), each bullet
  moved byte for byte (logs/M0-TB.log), because a task's start read (`plan.py show`) prints the header and
  its own block, never that preamble. "Below" in R14 reads "in the build lots".

### R10 · The claim run
- **The claim run.** After its scope's GO and, where it added the scope or a plant, its red-arm, every
  BUILD block's last step is R9's claim, `python3 tools/pb/verify.py <its scopes> --claim --task <its ID>` · Pass: GO ·
  Fail: NO-GO — a smoke, never `--changed`: its own scopes once, the plants it added, a plant whose check it changed
  landed and left `arm owed` to the phase-closing V [M0-TE-V13.1, now PLAYBOOK §4 Rule 4, v13.1; from M0-TH-adopt-c's
  swap], the flags,
  the rest its changes touch reading `left to the V`; read against the task's own start that `plan.py show` records,
  never a commit (now PLAYBOOK §4 Rule 4, §A.2, v13); below `(usual)` a NO-GO claim ends the try (PLAYBOOK §0)
  [M0-TE-V13, from M0-TH-adopt-b's swap; the old text in the plan's Superseded section and m0_superseded.md].

### R11 · Scopes
- **Scopes.** GPU scopes are modules of one test binary, crates/sr-engine/tests/gpu/ (M0-T2), each run
  as `cargo test -p sr-engine --release --test gpu <module>::`; pure-CPU scopes as `cargo test -p <crate>
  --release --lib <module>::` (sr-app's with `--bin sandbox-reactions`); both read with
  docs/agent/testing.md's regex parse; scripts source tests/cargo.sh (M0-T1). Each lot's docs block
  writes its scopes' rows into docs/agent/testing.md (contract §7). A path marked (new) did not exist on
  2026-10-08: the tree held no game code (`git ls-files`).

### R12 · ⏱ scopes
- **⏱ scopes** (contract §5.0, §6.4): their `paths` name only their own test and scene files, so
  `--changed` runs them only when those change [M0-TE-V13: no task's claim runs `--changed` since v13 — a ⏱ scope runs
  in the block that builds or changes it and in the lot V's forced loop, once a phase (R9)]; [M0-D240] a ⏱ scope runs on any GPU of the
  project's boxes, the timing scopes (fps, top_speed) included, its `timeout_s` sized to the slowest card that runs it —
  raised, never a re-run on another card (R21); a run over 10 minutes is the lead's, in the lot V's window, one visible
  terminal [NOT RUN — for you].

### R13 · Physics
- **Physics.** Every GPU number names its adapter (Hazards). A physics row passes only against its
  oracle within its tolerance (R8); an UNVERIFIED row (§5.5) that goes red is a D, or a question to the
  lead when a tolerance or a FROZEN clause is at stake — never a looser number (§0.4). Each pass's CPU
  f64 twin comes before its GPU shader (D11, G-REF); the box and the latch are first-lot architecture
  (M0-R3's and M0-TC's flags).

### R14 · Every V
- Index row, moved verbatim from the plan's Rules table (M0-TC6): Every V is done when its verdict is recorded, its D's created and the register updated (PLAYBOOK §14.3); a V that adds to that says so on its own `Done when:` line
- **Every V below** is done when its verdict is recorded, its D's created and the register updated
  (PLAYBOOK §14.3's V template); a V that adds to that says so on its own `Done when:` line.
- [M0-TE-V13.1] A phase-closing V runs R9's sweep first and its forced loop after it, and hands its commit gate only on a
  GO sweep and ` · 0 arms owed` (now PLAYBOOK §4 Rule 4, §8, v13.1); it puts each `asked` row of
  `tools/pb/proposals.md` to the lead, one question per proposal (now PLAYBOOK §15 (2), v13.1).

## R15 · The box pattern — what a block reads on each box (M0-TJ3)
- The lead, 2026-10-08, at M0-TJ3 (reports/win_laptop.md § Ruling): Q1 "Build and close lots anywhere", Q2 "Laptop
  versions (Recommended)", Q3 "Off-screen window (Recommended)". Every block from M0-T1 on reads this rule; a block
  written for linux-pc is never edited one by one for win-laptop where this table suffices.
- **Which box.** A block — BUILD, CHECK or PLAN, the lot V's included — runs on the box the lead is on (R5). On
  win-laptop, a block that names linux-pc's hardware or paths reads them so:

| A block names (linux-pc) | On win-laptop it reads |
|---|---|
| a linux-pc card [M0-D240: any card, R21] — physics scopes, `calibrate`, probes, and the timing ones: G-FPS, G-TOP, per-pass costs, step_cost.md, `--measure-ui`'s render_reserve_ms (R12, contract §6.4) | the RTX 4080 Laptop (`--adapter "RTX 4080"`); every number names its adapter (R13), cross-adapter agreement within G-REF's tolerances (contract §6.7); a timing figure read beside the Quadro's reference, never against it |
| Xvfb, `xvfb-run`, `game-xvfb`, llvmpipe or lavapipe — the window, capture and UI-cost checks | the off-screen window: `--offscreen-window`, the `game-offscreen` service, the box's own adapter (contract §3.3, §3.6, §6.6; R4) |
| start.sh — the lead's double-click, the `launcher` case | start.bat (contract §3.6) |
| /usr/bin/google-chrome and contract §6.2.3's Linux flags | contract §6.2.3's win-laptop line (Chrome under `C:\Program Files\Google\Chrome\Application\`) |
| linux-pc's adapters (M0-T2) | the RTX 4080 Laptop and the Intel Arc (contract §6.6) |
| `python3 tools/pb/<tool> …` | `py -3.12 tools/pb/<tool> …`, in Git Bash — never PowerShell (Hazards, M0-D7) |
| `build/target/release/sandbox-reactions` | the same; the file is `sandbox-reactions.exe` — a script never assumes the suffix away |
| "on linux-pc" in a V's `Deliver:` | the box the V runs on (M0-V17 excepted: linux-pc) |

- **One check, one route per box.** A check that differs by box keeps one scope name and its case names; its script
  picks the box's route from the table above (by `uname -s`), never a second scope. A check only one box can run
  declares `box: <hostname>` in verify.json (`laserax-ai` = linux-pc, `Laser2025-20` = win-laptop) and reads
  `owed on <box>` elsewhere, never NO-GO (PLAYBOOK §8).
- **Both PCs, not the server (M0-D233, 2026-11-30).** v13's runner takes one name in `box`; a check both PCs run and
  laserax-ai-server cannot (`toolchain`, `desktop`, `web`, `capture`, `measure_ui`) declares no `box` and reads
  `owed on laserax-ai-server` by this rule's word, no runner check — no tree ran there from R21's text of 2026-11-15 to
  M0-D240 (the lead: «Drop `box` (Recommended)»); a GPU scope runs there since (R21).
- **Owed checks.** A block's Verify step that only the other box can run is tagged `[NOT RUN — owed on <box>]` in its
  handoff; a block whose `Deliver:` is a Quadro measurement (M0-T63, M0-T112, M0-T113) ran on linux-pc [M0-D240: those figures
  are the reference; a new timing run takes any card, R21]. A V names its
  box and lists every check owed on the other box — the route it did not run included — and flags them into the next
  V (`plan.py flag`); the next V run on that box runs them first; M0-V17 runs on linux-pc and runs every check still
  owed there (Q1: "the final one (M0-V17) runs them all"), and names any owed on win-laptop with its last GO.
- **Switching boxes.** Agents never write git (PLAYBOOK §10): the lead commits and pushes on the box they leave — at a
  commit gate where they can; mid-phase `git add -A`, `git commit -m "M0 WIP: switching boxes after <id>"`, `git push`
  — and runs `git pull` on the box they join. [M0-TE-V12.3] The claim reads each task's own start on the box it runs
  on (R10), never a commit — a start is per box and never committed; the old sentence in the plan's Superseded section.
- **The lead's own runs** (a visible window, a run over 10 minutes) run on the box the block names, else on the box the
  lead is on; the human-run tier double-clicks that box's launcher.

## R16 · The commit line — every block's last message (the lead, 2026-10-10) — N/A, superseded by PLAYBOOK v12.3
- **N/A — superseded by PLAYBOOK v12.3** (2026-10-11, M0-TE-V12.3), ratified for every project at the bump — the lead,
  2026-10-10: *"In V12.3 if we dont need git well have to remove that rule"*. A block's handoff ends without the line;
  a phase's commit gate (PLAYBOOK §10) stays the lead's. The text below is kept as written (the plan's Superseded section).
- The lead, 2026-10-10, after M0-T15: "when an agent is done he gives me one command line to git add -A, commit and
  push. And he must verify if were on windows or not so as to give me the right line."
- **When.** Every block that ends its turn closed — DONE, BLOCKED, N/A, DEFERRED, or a try sent back to TODO — ends its
  last message to the lead with one command line that stages everything, commits and pushes. Agents still never run
  it (PLAYBOOK §10); the line is the lead's, tagged `[NOT RUN — for you]` on the line above its fence, the fence
  holding the line and nothing else.
- **Which box — probed, never assumed.** Read the platform first (`uname -s`: `MINGW*`/`MSYS*`/`CYGWIN*` = Windows;
  `Linux` = linux-pc; or the session's own platform line, `win32`). On Windows the lead's terminal is PowerShell 5.1,
  where `&&` is a parse error; on linux-pc it is bash.
- **The line.** The message is `M0-<ID> <status, lower case>` (`M0-T15 done`, `M0-D16 blocked`), as the commits so far:

| Box | The line |
|---|---|
| Windows (win-laptop) — PowerShell | `git add -A; if ($?) { git commit -m "M0-<ID> done" }; if ($?) { git push }` |
| linux-pc — bash | `git add -A && git commit -m "M0-<ID> done" && git push` |

- A block that ends IN PROGRESS (awaiting the lead) gives no line: nothing is finished to commit.

## R17 · Scope names — letters, digits and `_` (the lead, 2026-10-10, at M0-V2)
- The lead, 2026-10-10, at M0-V2, picked "Yes, rename once (Recommended)", shown as: "I add one override line to the
  contract's §0.5 (those 8 names read with `_` instead of `-`), its mirror in Superseded, and a rule R17 in the plan header
  so every later block sees it. Text only: no code, no check weakened."
- **Why.** `tools/pb/verify.py` takes scope names of letters, digits and `_` only: M0-T16 measured a hyphenated name
  refused and shipped G-WATCH's scope as `watch_only`; M0-V2 measured `verify.py watch-only` → « unknown scope(s):
  watch-only ». Contract §5 wrote 8 scope names with a hyphen and the plan's blocks 30 (2026-10-10: `time-control`,
  `nu-heat`, `ui-tools`, `cpu-gpu`, `calibrate-order`, …), each a refusal waiting for the block that builds it.
- **The reading.** A scope name the contract or a block writes with `-` reads with `_`: `grav-force` is `grav_force`,
  `watch-only` is `watch_only`, `time-control` is `time_control` — in `verify.json`, in every `verify.py` call and in
  testing.md's rows (contract §0.5 [M0-V2]). Only scope names: a case id (`no-webgpu`) and a plant id (`stage-in-step`)
  keep their spelling. The checks, their cases, `expected` counts and plants are unchanged — a rename, never a bypass.
- A block that greps testing.md for its rows (a docs block's Verify) greps the `_` spelling.

## R18 · GPU runs on laserax-ai-server — a block executed on laserax-ai (the lead, 2026-10-22, at M0-D85) — N/A, superseded by R21
- **N/A — superseded by R21** (the lead, 2026-11-15, at M0-D181: «You can write in the plans standing rules that we can move back
  the tests to this PCs 5090 from now on. The tests and calibration, etc etc»). The text below is kept as written (the plan's
  Superseded section).
- The lead, 2026-10-22, at M0-D85: «write as a standing rule in this plan to run everything thats on the gpu, even the tests on
  laserax-ai-server, when executing tasks on laserax-ai». Before it, per task: M0-D80 «use the RTX 4090 to run your tests there»,
  «Push from here», «Iterate there, claim here»; M0-R8 «run everything that requires a gpu on laserax-ai-server, just like D84 did,
  even the tests at the end»; M0-D85 «If you need the gpu use the 4090 on laserax ai server, even for the tests at the end».
- **What runs there.** A block executed on laserax-ai (linux-pc) runs every GPU run on laserax-ai-server's RTX 4090
  (ybelanger@192.168.1.134, repo `~/workspace/sandbox_reactions`; Repo facts): the GPU scopes while iterating, `--redarm`, the claim run
  (`verify.py --changed`), `calibrate`, `headless`, `bench` and every probe — `SR_TEST_ADAPTER="RTX 4090"` before `verify.py` (tests/gpu.sh
  otherwise asks for an RTX 5090, which the server lacks) and `--adapter "RTX 4090"` on the binary. Every number names the RTX 4090 and
  laserax-ai-server (R13). linux-pc keeps the code, the plan, the build and clippy check (no GPU), git, and the lead's own runs.
- **What stays on linux-pc** (my reading, M0-D85 — the lead corrects it if wrong): a check the server cannot run — the Quadro RTX 4000's
  timing (G-FPS, G-TOP, per-pass costs, [M0-T122]), a window, Xvfb or a display capture, a scope declaring `box: laserax-ai`. Those run on
  linux-pc as their block names; nothing else does.
- **A block naming the RTX 5090** reads the RTX 4090 there (as R15's table reads the RTX 4080 Laptop on win-laptop): the same check,
  its bound unchanged, its number named by adapter; a measurement whose `Deliver:` is the 5090's own stays the 5090's and is asked.
- **The route.** The tree goes up by `rsync -a --exclude .git --exclude build --exclude .venv ./
  ybelanger@192.168.1.134:workspace/sandbox_reactions/` (the task's start, `logs/.baseline/<ID>.json`, rides with it). After a run, bring
  back before the next rsync up — which overwrites the server's copies: the task's own logs (`rsync -a <server>:…/milestones/m0/logs/
  --include '<ID>.*' --exclude '*' milestones/m0/logs/`, never the task's main `<ID>.log` over a local one that holds more), the server's
  new `loop_times.jsonl` lines appended to the local file (never the file copied over), and `tools/pb/verify.anchor.json` after the
  claim. The server has no GitHub key: commits are made and pushed from linux-pc (`git push origin main`, then `git push
  ybelanger@192.168.1.134:workspace/sandbox_reactions main`; the server's checkout takes it by `receive.denyCurrentBranch updateInstead`,
  which needs its tracked files clean).
- **Claim.** The claim is the server's run, tagged `[ALREADY RUN — PASS|FAIL (<what>) on laserax-ai-server, RTX 4090]`; the Repo facts'
  «the claim run stays on linux-pc» is superseded (the plan's Superseded section).

## R19 · The Superseded section's full text lives in m0_superseded.md (the lead, 2026-10-23, at M0-TC8)
- The lead, 2026-10-23, at M0-TC8, picked «Superseded to an annex (Recommended)», shown as: "Move Superseded's 51 entries byte
  for byte to a new milestones/m0/m0_superseded.md (binding like m0_rules.md), with a one-line pointer under the plan's Superseded
  heading, and add one Rules line saying future mirrors are written there."
- **Why.** The header read 705 lines against its 600 budget (`plan.py lint`, 2026-10-23); the Flow's 293 rows and Superseded's 182
  lines were neither stubs nor Rules, so PLAYBOOK §11's four moves could not bring it under 600.
- **The reading.** "The plan's Superseded section" (PLAYBOOK §2.6 P3, the TJ bookkeeping, every §9 mirror line, and this annex's
  R5, R9, R10, R15, R16 and R18) reads m0_superseded.md: a new mirror is appended at its end in the same shape, binding as if it
  sat in the plan; the plan's `## Superseded / retired (§2.6)` keeps its one pointer line and the `Inherited debt` line.

## R20 · The site and every live deploy are `../tykun_games`'s (the lead, 2026-10-27, at M0-TJ5)
- **The rule** (M0-TJ5's Deliver 2, verbatim): **The site and every live deploy are `../tykun_games`'s** (the lead,
  2026-10-27; `M0-TJ5`). `https://tykungames.com` — its pages, the game picker, the site's look and the ads — the box
  `games-box` and every upload to it belong to `../tykun_games`, whose own plan runs them. Agents here never deploy, never
  write on `games-box` and never edit `../tykun_games`. This project's web work ends at its own static web build, which runs
  entirely on the player's machine: the box serves files and computes nothing (no backend, database, API or socket of ours at
  run time), and the page needs no cross-origin isolation (COOP/COEP `require-corp` would break the site's ads —
  `milestones/m0/reports/web_hosting.md`; a build that needs it is a fork for the lead). When the lead calls a build ready to
  go live, the block that closes on that word writes one dated line in this project's tracker —
  `Web build ready: <folder> · <commit, or tree id> · <date> · <what changed>` — and `../tykun_games`, which reads this
  project read-only, deploys it. What the site needs from a build — a hook, a size limit, a change to the page around the
  game — arrives as a flag from `../tykun_games` through the lead, and is built here.
- **The lead's words** (2026-10-27, launching the bootstrap of `../tykun_games`, a new project that takes over the website
  `https://tykungames.com`; « In here » is that project — M0-TJ5's Ask): « I want space_tykun, traffic_simulator,
  sandbox_reactions, tykun_circuits live on the website as soon as theyre ready. It might be gradual, maybe we should write a
  task after their last done (or in progress) task so that we tell them were taking over their live deploy. » · « In here I
  will want to rework the website so its more pleasing and ultimately to make it possible to have google adsense in it. » ·
  « What I want for all those games is that the server stays very minimal, right now its the smallest amazon lightsail. If we
  need I can upgrade to the next one or the other one after that but not much. I want it to be client side computation. » ·
  « I want them to know we're taking over the live push of their games and the website itself. » At M0-TJ5 (2026-10-27) the
  lead picked «Confirm, as listed (Recommended)» for the list put to them: what goes to `../tykun_games`, this rule, what stays.
- **What it retired and what it kept:** m0_superseded.md's [M0-TJ5] lines, the negative scope among them, and contract §0.5
  [M0-TJ5] (§6.2.5); M0-TZ carries the routing as its flag [M0-TJ5].
- **The reading** (mine, M0-TJ5 — the lead corrects it if wrong): a deploy is any copy of the web build to an address players
  reach — `games-box`, a CDN, a game portal; serving a build on this machine for a test (the web smoke, `review_page.py
  serve`) is not one, and Steam's desktop release is outside R20 (the negative scope keeps Steam).

## R21 · Any GPU of the project's boxes runs any scope (the lead, 2026-12-07, at M0-V16) [amended by M0-D240 — was «GPU runs on linux-pc's RTX 5090» (the lead, 2026-11-15, at M0-D181); the old text in m0_superseded.md]
- The lead, 2026-12-07, at M0-V16: «what if instead of timing the quadro we time the 3060 on the server», «we run all this in a tmux
  session on the rtx 3060 on the server … I want it all to run.», then «restart it on the 4090, and make sure we dont have so strict
  policies about which gpu can run what, the game needs to work, well optimize later.», and on the ⏱ timeouts «no we dont re-run
  anything, just upgrade the time if its longer on the 4090». It replaces R21's text of 2026-11-15 (the lead at M0-D181: «… we can
  move back the tests to this PCs 5090 from now on. The tests and calibration, etc etc») and R12's card clauses; R18 stays N/A.
- **Any card.** Any GPU of the project's boxes — linux-pc's NVIDIA GeForce RTX 5090 and Quadro RTX 4000, laserax-ai-server's RTX 4090
  and RTX 3060, win-laptop's RTX 4080 Laptop — runs any GPU scope: the scopes while iterating, `--redarm`, the claim (R10), `calibrate`,
  `headless`, `bench`, every probe and the timing scopes (`fps`, `top_speed`, the per-pass costs, `--measure-ui`'s render_reserve_ms).
  The card is picked by `SR_TEST_ADAPTER` (tests/gpu.sh; unset, its default) and `--adapter "<name>"` on the binary. The tests' own
  card guards follow in M0-D241 (fps and top_speed open any hardware card).
- **Still.** Every number names its adapter and its box (R13); a software rasteriser (llvmpipe, lavapipe, SwiftShader, WARP) is never a
  physics or timing run's card (`game-xvfb`'s window checks as contract §3.6 gives them); a run over 10 minutes is the lead's, in one
  visible terminal (R9, R12); a block reads its box's hardware by R15.
- **Timeouts.** A ⏱ scope's `timeout_s` (tools/pb/verify.json) is sized to the slowest card that runs it — raised when a card runs it
  longer, never a re-run on another card (the eleven ⏱ scopes 21,600 → 54,000 s by M0-V16, 2026-12-07, for the RTX 4090). An outcome
  that differs between cards is R22's, never chased.
- **Timing figures.** `fps`'s and `top_speed`'s frame figures are reported beside the targets and never red (contract §5.3, §0.5
  [M0-TJ2]); the Quadro's earlier figures stay a reported reference (reports/top_speed.md; M0-T112, M0-T113, M0-T124) — another
  card's are read beside them, never against them.
- **laserax-ai-server.** A tree reaches it as the Boxes fact gives (`git push …`, then `rsync …`), never into a tree a running run
  reads (a tmux session there, the Pipeline state names it); its logs come back named by card and box; evidence kept there stays
  there.

## R22 · An outcome rounding can move is not a defect — no chase, the case skipped (the lead, 2026-12-07, at M0-V16)
- The lead, 2026-12-07, at M0-V16, on `endings`' `ign_over` case: «ok well we know that rounding errors can give different outcomes
  and this is not a bug. Can we just skip this test? I dont like that were chasing something we know can happen», then «rule it that
  if we ever get that same behaviour again we dont go on a goose chase trying to fix it with never ending tests».
- **The first instance.** endings[ign_over], a Sun-like cloud at m_ign × 1.25: white_dwarf at step 143,040 on linux-pc's RTX 5090
  (M0-D222's probe), still `iron_core` at step 192,001 when 21,600 s ran out on laserax-ai-server's RTX 4090 (M0-T99b-r2,
  2026-11-27). Dropped from `endings` by M0-V16 on 2026-12-07 (tools/pb/verify.json: the case removed, `expected` 9 → 8,
  endings.rs unchanged); the contract's G-END clause follows in M0-D240.
- **What it means (M0-V16's reading of the lead's words — the lead corrects it if wrong):**
  - *The same behaviour*: one case — the same scene, mass, edits and calibration — ends differently, or never ends, on another card,
    box or run, while one reading meets the case. That is the rounding the lead names, not a defect.
  - *No chase*: no D, no fix, no probe, no re-run on another card, no longer timeout and no new test to find out why. The block that
    meets it drops the case — its scope's `cases` entry and `expected` in tools/pb/verify.json, nothing else, the test code kept (a
    write this rule grants any block type) — writes the two readings (outcome, card, step) in its handoff, and moves on; the
    contract clause the case graded is marked by the next block that writes the contract (a §0.5 line). A V grades the case N/A —
    R22, never red.
  - *Not this rule*: a case wrong on every card or run, a law the checks bound broken (conservation, a stage stepping back), a
    crash, or a result that moved because the code changed — those stay defects, filed as before. A case this reading leaves open
    is asked, once, never chased.

## R23 · Naming the next task names its model and level, the Pipeline brought up to date first (the lead, 2026-12-13, at M0-TW)
- The lead, 2026-12-13, after M0-TW's walk 2: «Tell me what's the next task model and effort level. Update the pipeline if it's
  stale.», then «New rule: agents do that and tell me when they tell me the next task.»
- **What it means (M0-TW's reading — the lead corrects it if wrong):** whenever an agent names the next task (a handoff's `Next:`,
  a report, an answer), it gives that task's model and level as its heading rates them (e.g. «M0-D261 — Opus 5.5, high»), and in
  the same turn checks the Pipeline state's `Next task:` line against the plan, setting it by `plan.py register --set "Next
  task=…"` when it is stale — every task the line names with its heading's model and level.

## The Rules paragraph (moved byte for byte from the plan by M0-TC13, 2026-11-02)
PLAYBOOK.md v13.1 + the instruction file bind every agent (cited once, never per block). Full text
of every rule below: m0_rules.md. Header budget: 600 / 60. Rating refresh: 5 flags [M0-TE-V13: history since v13 — a
rating pass fires on the lead's word or at a gate, never on a count of carried flags; now PLAYBOOK §0, §11]. Full-loop
budget: 600 s on each box in play (the 10-minute line of Rule 4) — linux-pc measured 449.7 s wall at M0-V1
(2026-10-09): 10 scopes, 537 cases in 6.1 s, then 443 s red-arming the six scopes new since HEAD (desktop's
287 s); win-laptop 134 s wall at M0-V2 (2026-10-10): 15 scopes, 586 passed, none new since HEAD to red-arm, ≈ 113 s
normalised by the measured load (15.6 % of the box external; per box since M0-TJ3, PLAYBOOK §8) — every lot's V
restates its box's; over it — the median of the box's last three counted complete loops, normalised to an idle box,
the raw beside it (now PLAYBOOK §4 Rule 4, v12.3 [M0-TE-V12.3]; in plain seconds, the V's forced loop alone, v13
[M0-TE-V13] — R9's Budget; stated 10 min, in hours and minutes, v13.1 [M0-TE-V13.1]) — a TR fires. OPT modules: OPT-B (R6, confirmed at
M0-TP), OPT-C (R2–R4). Grants (OPT-C lanes: scope · exclusions · ceiling): R2 BUILD lane, R3
installs, R4 DEBUG lane — each $0. Derogations, dated: none. Sizing bar: §2.1 — ceilings and named
exceptions by id — none declared; E blocks: 7 of 127 open BUILD blocks (M0-T39, M0-T48, M0-T52b,
M0-T91, M0-T93a, M0-T94, M0-T111 — marked by M0-TG, counted by M0-TB, 2026-10-08; M0-T6 unmarked by M0-TJ3:
start.bat and the box route take it past an edit job). Gates to builds: 7:5 at
M0-TP (7:4 at bootstrap, then M0-R2 split); 26:128 after M0-TG's pipeline (2026-10-08 — 17 lot and final
V's, two deferred TJs); 26:132 after M0-TB's four splits; 27:133 with M0-TE-win and M0-TJ3, the
win-laptop pair the lead asked for (2026-10-08). Considered and REJECTED (false
economy): m0_rules.md, binding (M0-TB). What a capture cannot show here: the simulation's motion and
timing (a star evolving, flows, a time warp's smoothness), frame rate and input feel.

## Considered and REJECTED (false economy)
Binding (PLAYBOOK §2.1, §11): a later agent proposing an item below re-opens a closed decision — it asks
the lead with the new evidence, never applies it. Started by M0-TB, 2026-10-08.
- **Merging each lot's docs block into its code blocks** (fewer sessions) — two artifact kinds in one
  block (§2.1 (i)); contract §7 gives each lot its page, and the docs block reads the lot's handoffs whole.
- **Merging a pass's CPU twin and GPU blocks** — the twin before the shader is first-lot architecture
  (R13; D11, G-REF); merged, one block holds two artifacts and the twin's oracle loses its independence.
- **Dropping each block's red-arm Verify step for a citation of R9** — the plant is a `Deliver:` item;
  without its Verify step it becomes an item no check names (§3.2), which the lint flags.
- **Replacing each lot V's phase-close checklist by a citation of PLAYBOOK §14.3** — the inline line
  and a half is cheaper than every V opening the playbook to find it.
- **One TV for the whole milestone** — §8 asks one per phase that adds or changes screens; a late TV
  turns early UI misfits into a wall of D's.
- **The complete loop only at the final V** — it costs seconds today (3.2 s at M0-TH); each phase-closing
  V's loop time is the measurement that fires a TR (R9).
- **Dropping `Adversarial:` lines from build blocks** — mandatory on implementation blocks of an M or L
  milestone (§3.2).
- **One "whole-life" scope for the ⏱ guarantees** — each §5 row is its own scope with its own plant
  (contract §5.0); a merged scope's red cannot name the guarantee that failed.
- **Hoisting the shared tail of `Read:` lines** (`+ docs/agent/testing.md`) — three words a block; a
  `Read:` line lists exactly what its block reads (§3.2).
- **Stepping a near-ceiling block up a rung instead of splitting it** — size is §2.1's: a block too big
  for its rung splits, never steps up (§0, no step up on a guess).

## Repo facts moved byte for byte from the plan by M0-TC14, 2026-11-08 (§11 (iv))

### Hazards: the six win-laptop entries of 2026-10-08
- 2026-10-08 · win-laptop, `bash` is two programs (M0-TE-win): from PowerShell the toolkit's `bash` is
  `C:\WINDOWS\system32\bash.exe`, WSL's relay (no `/bin/bash` in its docker-desktop distro) — `verify.py
  toolchain` read NO-GO 0/3 there; in the Bash tool it is Git's `usr\bin\bash.EXE`. Every toolkit call on
  win-laptop goes through the Bash tool; no PATH edit (it would shadow Windows' find and sort). Since M0-D23 (2026-10-12)
  both shells work: verify.py puts Git's `usr\bin` and `~/bin` first on the PATH of the commands it spawns only, so a plain
  PowerShell window runs every scope (the lead, M0-V3, 2026-10-11: "I shouldnt be forced to use git bash").
- 2026-10-08 · win-laptop, symlinks and rsync (M0-TE-win): Git Bash copies instead of linking unless
  `MSYS=winsymlinks:nativestrict` (Developer Mode is on; a user variable now); Windows has no rsync (installed to
  `~/bin`, the lead's yes). Effect before: scratch_copy.sh's selftest 3/12; now 11/12 (M0-D5 holds the last).
- 2026-10-08 · win-laptop, the disk is 97 % full (31 GiB free of 953 GiB): `build/target`, the red-arm cache,
  trunk's cache and node_modules compete for it — read the free space before a lot's first big build.
- 2026-10-08 · win-laptop, `tools_selftest` read 6 of 10 GO (a Windows file lock, WinError 32, one root cause);
  M0-D2..D5 fixed the four reds and `verify.py --all` re-ran GO there (500 passed, 3/3 scopes, 98 s wall; logs
  M0-TE-win-r2.*). The loop is 75–215 s of case time here. A task's logs committed in a commit gate are never
  appended to — a re-run takes a fresh `--task` id. `tools_selftest[verify]` exit 3221225477 (0xC0000005), no
  output, no WER event, seen twice under the Store `python3` — routed by M0-D7 (the next Hazard).
- 2026-10-08 · win-laptop, `python3` is the Store package's alias (3.13.14), not the python.org 3.12.10 behind
  `python`; `py -3` picks it too (the launcher's default is 3.13). Root cause of M0-D7's suspect: `{python}` is
  `sys.executable`, here the App Execution Alias `…\WindowsApps\PythonSoftwareFoundation.Python.3.13_…\python.exe`,
  for every case and every child a selftest fans out. Effect: on win-laptop every toolkit call is `py -3.12
  tools/pb/<tool> …` (the lead, M0-D7, 2026-10-08); cases run with `PYTHONFAULTHANDLER=1` (verify.py `case_env`),
  so a native crash leaves its stack in the log — one more 0xC0000005 under 3.12 is a D with that stack.

### Agent on win-laptop
- Agent on win-laptop (M0-TE-win, 2026-10-08): Claude Code 2.1.294 (`AI_AGENT=claude-code_2-1-294_agent`); the
  switch plugin `pb-switch@pb` 12.2.1 is installed (`rung_record.py now` → `plugin=installed`). Re-probed 2026-10-11
  by M0-TE-V12.3: Claude Code 2.1.295 (`AI_AGENT=claude-code_2-1-295_agent`), v12.2's `now` → `plugin=installed`.

### Python
- Python: a `.venv/` at the repo root when a task needs packages (R1); the playbook's tools need
  none.

## Repo facts moved byte for byte from the plan by M0-TC15, 2026-11-26 (§11 (iv))

### Product
- Product: Sandbox Reactions — a falling-sand physics sandbox game; sandbox mode first, story mode
  later (reports/bootstrap.md §3). Product language: English (UI strings, element names,
  messages). Plans, reports and handoffs: English.

### Repo
- Repo: green field (2026-10-08) — PLAYBOOK.md v12.2 and the bootstrap's files, no code; the
  bootstrap pushed as 9a07813 and 7acd1fc; remote `origin` =
  git@github.com:Feynstein/sandbox_reactions.git, branch `main`.

### Targets
- Targets: desktop on linux-pc first — built and run on win-laptop too since M0-TJ3 (R5, R15); a tiny
  web build kept alive from the first build lot — the site and its live deploy are `../tykun_games`'s (R20,
  M0-TJ5); Steam later. The lead: "Ideally I would for it to run on a website, or to be able to sell it on steam."

### Boxes
- Boxes (R5): `linux-pc` — this PC, hostname laserax-ai, Ubuntu 24.04.5 LTS, kernel 7.0.0-38,
  bash, 32 CPU threads, 188 GiB RAM; GPUs NVIDIA GeForce RTX 5090 32 GB and Quadro RTX 4000 8 GB
  (driver 595.99.02) and an Intel UHD 770; OpenGL 4.6 (renderer: the Quadro), Vulkan ICDs present,
  Vulkan loader dev 1.3.275; Wayland session with XWayland on DISPLAY=:1 — in play.
  `win-laptop` — the lead's Windows laptop, hostname Laser2025-20, probed by M0-TE-win (2026-10-08): Windows 11
  Pro build 26300, Intel Core Ultra 9 185H (16 cores / 22 threads), 31.5 GiB RAM (disk: Hazards); GPUs Intel
  Arc Graphics (driver 32.0.101.6790) and NVIDIA GeForce RTX 4080 Laptop (32.0.15.8129); shells PowerShell 5.1 and
  Git Bash 5.3.15 (the Bash tool — every toolkit call goes through it, as Hazards gives it, M0-D7) — in play
  for every M0 block, the lot V's included, since M0-TJ3 (R5, R15; reports/win_laptop.md § Box, § Ruling).
  `laserax-ai-server` — ybelanger@192.168.1.134 over SSH from linux-pc (key auth), repo `~/workspace/sandbox_reactions`, probed by
  M0-D80 (2026-10-22): Ubuntu 24.04.5, kernel 7.0.0-38, 20 threads, 125 GiB; NVIDIA RTX 4090 24 GB and RTX 3060 12 GB (driver
  595.99.02); Rust 1.99.0 user-level, off the PATH (tests/cargo.sh finds it); no GitHub key. The lead, 2026-10-22: «use the RTX 4090 to
  run your tests there», «Push from here», «Iterate there, claim here»: an agent iterates GPU tests there (`SR_TEST_ADAPTER="RTX 4090"`,
  the tree by `git push ybelanger@192.168.1.134:workspace/sandbox_reactions main` and `rsync -a --exclude .git --exclude build --exclude
  .venv ./ ybelanger@192.168.1.134:workspace/sandbox_reactions/`); every GPU run of a block executed on laserax-ai, the claim included,
  ran there from R18 (the lead, 2026-10-22; tasks/M0-D80.md § laserax-ai-server) until R21 moved them back to linux-pc's RTX 5090 (2026-11-15); since M0-D240 (2026-12-07) either card there runs any scope
  (R21: `SR_TEST_ADAPTER="RTX 4090"` or `"RTX 3060"`).

### Toolchains on linux-pc
- Toolchains on linux-pc (probed 2026-10-08, re-probed by M0-TP): present — g++/gcc 13.3.0, GNU
  make 4.3, ninja 1.11.1, pkg-config 1.8.1, Python 3.12.3 (uv 0.12.3), Node 20.20.2 + npm 10.8.2,
  git 2.43.0, jq, Xvfb + xvfb-run; Rust 1.99.0 stable (rustup 1.29.1, host target x86_64 only —
  no wasm32 until M0-TH added `wasm32-unknown-unknown` and trunk 0.21.14 — a prebuilt release,
  sha256-checked, in `~/.cargo/bin/trunk`, R3, 2026-10-08, logs/M0-TH.log) in `~/.cargo/bin`,
  installed 2026-10-06, off the PATH (Hazards); Godot 4.7 stable on
  the PATH (`~/.local/bin/godot` → `~/Applications/godot/`) with its 4.7 export templates (web,
  Windows, Linux); dev libraries x11 1.8.7, xcursor, xrandr, xi, wayland-client 1.22.0, xkbcommon
  1.6.0, vulkan 1.3.275, libudev 255, GL, EGL. Missing — clang, cmake, SDL2/SDL3 dev, ALSA dev,
  glfw3 dev, vulkaninfo, emcc, wasm-pack. Installs follow the approved table (m0_contrat.md §1.2,
  cleared by the lead at M0-TC, 2026-10-08) and R3. Also present (probed by M0-TC): clippy and
  rustfmt in the Rust toolchain; Mesa's software Vulkan (lavapipe, `lvp_icd.json`) beside the
  NVIDIA and Intel drivers; Chrome at /usr/bin/google-chrome.

### Agent (the probe)
- Agent (the probe, §B.3, 2026-10-08): Claude Code 2.1.292 (`AI_AGENT=claude-code_2-1-292_agent`,
  `CLAUDECODE=1`). The switch plugin `pb-switch@pb` is installed on linux-pc
  (`~/.claude/plugins/installed_plugins.json` lists it); `rung_record.py now` reads whether it is
  current against this playbook's switch — v12.3's 12.3.1 once M0-TH-adopt-a swaps `tools/pb/switch.mjs`, the
  project's 12.2.1 until then. Every rung of the 2026-10-08 ladder is in its `RUNGS` table; whether the table holds the
  2026-10-11 ladder's new rungs (Fable 5.1, high · Opus 5.5, xhigh · Haiku 5.5, high) is read from `now` after that
  swap (M0-TE-V12.3: NOT RUN before the swap). Re-probed 2026-11-30 by M0-TE-V13: Claude Code 2.1.332
  (`AI_AGENT=claude-code_2-1-332_agent`, `CLAUDECODE=1`), `rung_record.py now` → `plugin=installed`; whether `RUNGS` holds
  the 2026-11-30 ladder's two added rungs (Fable 5.2, xhigh · Fable 5.1, high) and whether the install is current
  against v13's switch are read from `now` after M0-TH-adopt-b's swap (M0-TE-V13: NOT RUN before the swap).
  Re-probed 2026-12-13 by M0-TE-V13.1: Claude Code 2.1.346 (`AI_AGENT=claude-code_2-1-346_agent`, `CLAUDECODE=1`,
  `CLAUDE_EFFORT=xhigh`), `rung_record.py now` → `model=claude-opus-5-5 level=xhigh plugin=installed`; `RUNGS` holds
  every rung of the 2026-12-13 ladder (the 8, and Haiku 5.5, high beside them — the switch's table read that day);
  `switch.mjs` is unchanged at v13.1 (the copy equals its marker), so the install is current.
  Re-probed 2026-12-21 by M0-TM22: Claude Code 2.1.353 (`AI_AGENT=claude-code_2-1-353_agent`, `CLAUDECODE=1`, `CLAUDE_EFFORT=xhigh`), `rung_record.py now` → `model=claude-opus-5-5 level=xhigh plugin=installed` (the launch, before the rename); the switch `pb-switch@pb` 12.3.14 at user scope (`~/.claude/plugins/installed_plugins.json`, updated 2026-12-21T20:52:46Z; `~/.claude/plugins/cache/pb/pb-switch/12.3.14/`) — the playbook's 12.3.13 plus `Opus 5.6, max|xhigh|high` → `claude-opus-5-6` and `Sonnet 5.6, high|medium` → `claude-sonnet-5-6`, the 5.5 rows kept; the project's `tools/pb/switch.mjs` stays the playbook's, never rebuilt or reinstalled from (it would drop the 5.6 rows).

### Toolchains on win-laptop
- Toolchains on win-laptop (M0-TE-win, 2026-10-08, logs/M0-TE-win.log): present — Python 3.13.14 as `python3` (Hazards:
  the Store alias; `python` 3.12.10), Node 26.8.2 + npm 11.19.1 (the table says Node 20; kept, ≥ 20), git
  2.55.0, Git Bash 5.3.15, Chrome 154.0.8037.98 at `C:\Program Files\Google\Chrome\Application\chrome.exe`,
  Visual Studio 2026 Community with MSVC 14.44/14.51 and Windows SDKs; installed by M0-TE-win (R3) — rustc/cargo
  1.99.0 (rustup update; was 1.97.1) with clippy, rustfmt and `wasm32-unknown-unknown`, trunk 0.21.14 (release
  zip, sha256-checked) in `~/.cargo/bin`, and rsync 3.5.1 (outside the table — the lead's yes, GPL-3.0, a dev
  tool) in `~/bin`; user variable for symlinks (Hazards). Missing — playwright-core (arrives with
  web/package.json, M0-T15), the Vulkan SDK. `~/.cargo/bin` is on the PATH here (it is not on linux-pc).

### Folders
- Folders: `milestones/m0/` holds this plan, m0_rules.md, the contract (m0_contrat.md) and
  logs/ reports/ tasks/ images/ (`.gitkeep` holds the empty ones); `tools/pb/` (the toolkit),
  `docs/agent/testing.md`, `tests/toolchain/` (the one-file program) and `tests/plants/` (planted-bug
  patches) arrived with M0-TH, 2026-10-08; no game source tree yet.

### Run commands, harness scopes, launchers
- Run commands, harness scopes, launchers: the harness is `tools/pb/verify.json` (three scopes,
  M0-TH; its loop time is Rules' budget line); no app yet — `tools/pb/launch.json`
  (contract §3.6) arrives with M0-T4 (`headless-boot`), M0-T5 (`game`, `game-xvfb`, `game-offscreen`) and
  M0-T15 (`web`), the double-click launchers start.sh and start.bat (§8, M0-TJ3) with M0-T6; cargo builds into `build/target/` (contract §6.5 as
  amended by M0-TG, the lead's yes, 2026-10-08). Run commands for the toolchain: `~/.cargo/bin/cargo`,
  `~/.cargo/bin/trunk` (off the PATH — Hazards); builds go under the git-ignored `build/`.

### Hazards: the five linux-pc and agent entries of 2026-10-08
- 2026-10-08 · Claude Code's auto mode refused the bootstrap agent (a) extracting the playbook's
  tools to a scratch folder and running them ("Code from External") and (b) writing AGENTS.md,
  CLAUDE.md and GEMINI.md from §C ("Instruction Poisoning"). Root cause: its classifier reads
  code and auto-loaded instruction files taken from PLAYBOOK.md as external content. Effect:
  M0-TH's extraction (§B.4), and any later write of the instruction files or the switch's hook,
  may be refused too — a refusal goes to the lead as a question (approve it, or run the line
  themselves), never around it.
- 2026-10-08 · linux-pc drives its display from the Quadro RTX 4000 (glxinfo: "OpenGL renderer
  string: Quadro RTX 4000/PCIe/SSE2"); the RTX 5090 and an Intel UHD 770 are present too. Root
  cause: three GPUs, the display on the Quadro. Effect: a graphics API's default adapter may not be
  the 5090 — adapter choice is explicit (contract §6), and every GPU test and performance number
  names the adapter it ran on.
- 2026-10-08 · The desktop session is Wayland (`XDG_SESSION_TYPE=wayland`, XWayland on `:1`). Effect:
  windowing behaves differently under Wayland and X11; headless checks use offscreen rendering or
  a private Xvfb display (R4), never the lead's desktop.
- 2026-10-08 · The root filesystem is 82% full (165 GB free of 937 GB). Effect: build caches (a
  compiler's target folder, a web toolchain, shader caches) can take tens of GB — keep them in
  known, git-ignored folders; scratch copies go through `tools/pb/scratch_copy.sh` (§11).
- 2026-10-08 · git keeps no empty folder: `.gitkeep` files, committed in 9a07813, hold
  `milestones/m0/{logs,tasks,images}/`, so a fresh clone (win-laptop) has them for the plan lint.
- 2026-10-08 · Rust is installed user-level but off the PATH: `~/.cargo/bin` holds rustc and cargo
  1.99.0 (rustup, 2026-10-06) and no shell rc file sources `~/.cargo/env` (probed by M0-TP). Root
  cause: the rustup install's PATH line is absent. Effect: a scope, a launcher or an agent calling
  `cargo` bare fails "not found" — call `~/.cargo/bin/cargo` or source `~/.cargo/env` first; a
  PATH edit in the lead's shell files is the lead's.
