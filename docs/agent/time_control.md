# Time control — the rungs and Max, the frame plan, the cap, pause and step, the slow-down

Written by M0-T27 (2026-10-11), Max by M0-T123 (2026-10-18), from `milestones/m0/m0_contrat.md` §1.8, §3.2, §4.3 and the handoffs of M0-T22–M0-T24.
The contract owns every number, formula and string; this page names the parts and points to the section that fixes
them, never a value §1.8 or `assets/calibration.json` holds. The app's frame loop is wired by M0-T84 (the frame loop), M0-T85 (the top bar), M0-T86 (the banner)
and M0-T87 (the world's actions); § The frame loop in the app says how. The step side of a frame — `encode_frame`, the
latch, `poll` — is in `docs/agent/architecture.md` § A frame and the latch.

## Where it lives — `sr_physics::time`, pure logic (§1.8, §3.2)
`crates/sr-physics/src/time.rs` (M0-T24): no GPU, no wall clock of its own, no engine type. The app hands it each frame's
wall time and each read-back frame; it hands back how many steps the next frame runs. Time never touches the physics
(§1.8.7): nothing here reaches Δt, a pass or a label — only the count of steps a frame runs (G-WARP, M0-T110).

| §3.2 | `TimeControl` |
|---|---|
| the rungs, from calibration's top rung | `TimeControl::new(top_rung, render_reserve_ms)` — both `Option`s from calibration (§2.11); `rungs()`, `rung()` |
| `select(k)`, `faster()`, `slower()` | the same; keys 1…n are `select(0…n−1)`, out of range ignored; the ends hold |
| `toggle_pause()`, `step_once()` | the same; `paused()` |
| `plan_frame(estimates) → {steps, f_target}` | `plan_frame(Estimates { wall_s }) → Plan { steps, f_target, slow_down }` |
| `on_report(report)` | `on_report(&Report { steps_run, advanced, dt_next, step_ms, latch_fired })` |
| `on_event(event)` | `on_event(Event::{Ignition, IronBreakup, CoreCollapse, Supernova})`; `banner()` |
| `speed_text()` | `speed_text() → SpeedText { rung, running, paused }` |
| the slow-down setting | `slow_down()`, `set_slow_down(on)` — on at start (§1.8.5) |

Helpers: `top_rung_from_life(life_sun_sb)` (§1.8.2's TOP, which caps the numbered rungs) and `sig2(x)` (two significant
digits, §4.12 — `{actual}`). `Plan` carries `slow_down` so the engine's `FramePlan { steps, slow_down }` is built from it alone.

## The rungs (§1.8.1, §1.8.2)
- ×1 is one sandbox time unit per wall second (§1.8.1). The ladder is `time::LADDER` (value, label), §1.8.2's list.
- **Before calibration** (`top_rung` none): the whole ladder, then **Max**. **After**: the ladder rungs below TOP / 1.5
  (TOP from `life_sun_sb`, §1.8.2, §2.11 — it caps the numbered rungs and is no rung), then Max. A top rung that is not
  a positive finite number is refused (`new` returns `Err`), as is a negative or non-finite render reserve.
- **Max** (M0-TJ2, §1.8.2) is the last rung of `rungs()`: label `MAX_LABEL` ("Max"), value `f64::INFINITY`, so it sorts
  above every numbered rung for `select`, `faster`, `slower` and the slow-down's "only ever slower". Key 0 is the app's:
  `select(rungs().len() − 1)`. `faster` at Max stays; `slower` leaves it for the numbered rung below.
- The game starts at ×1, running, the slow-down on. The labels are what `time.rung` shows (§4.3), not thousands-grouped
  (§4.12's "ladder rungs as written").

## A frame — the plan (§1.8.3)
Each frame, running: `owed += rung / f_target`; `N = min(N_max, ⌈owed / Δt_est⌉)`; the plan's steps go to the engine,
and the frame's report, when it comes back (≤ 2 frames late, `Step::poll`), books what was actually advanced. **At Max
none of that is owed**: N = N_max in every frame, `owed` is 0 and stays 0 (set on selecting Max, never added to, its
reports book nothing), whatever sim time the steps advance. Max's infinite value is never put through the arithmetic
(⌈∞ / Δt⌉ would plan `u32::MAX` steps, ∞ − ∞ a NaN).
- **Δt_est** is the last `dt_next` read back. None before the first report and while the world is empty (an empty box's
  Δt is the largest f32, M0-T21): then one step a frame while anything is owed, and an empty world's frame resets owed
  instead of booking its sim time.
- **owed is booked latency-safe** (M0-T24's default 1, `milestones/m0/tasks/M0-T24.md`): `plan_frame` takes N·Δt_est
  off owed when it plans; `on_report` gives that back and takes the advanced sim time — over time exactly §1.8.3's
  `owed −= advanced`, but a frame in flight is never planned twice. Reports arrive once per frame that ran steps, in
  order.
- **owed is bounded** to [−Δt_est, one frame's sim time]: the lower bound is §1.8.3's; the upper is M0-T24's default 2 —
  what the cap or the latch left unrun is shown by the readout, never repaid later at another rung.
- **N_max** = max(1, ⌊(1000 / f_target − R_reserve) / c_step⌋), c_step the mean cost per step over the last frames
  §1.8.3 names (`COST_FRAMES`), R_reserve calibration's `render_reserve_ms` or `RENDER_RESERVE_MS` until it exists. The
  cost comes from `FrameReport.cost` (M0-T23, `Step::set_timing`); a latch-stopped frame's cost is skipped. **N_max is 1
  until a cost is read back** (M0-T24's default 3) — so the app must turn timing on, or feed its own `step_ms`: the web
  build without `timestamp-query` has no cost (M0-T23; flagged to M0-T84).
- **Slow motion** (less than one step a frame owed): §1.8.3's interpolation α is the renderer's, computed by the app —
  § The frame loop in the app.

## The cap is never silent (§1.8.4)
A frame **binds** when N_max < ⌈owed / Δt_est⌉. When it bound in at least `CAP_BINDS` of the last `CAP_WINDOW` frames
(§1.8.4's counts), `speed_text().running` is `Some(actual)`: the sim time the last reports advanced ÷ the wall time of the
last running plans, through `sig2` — the readout "Speed ×{rung} (running ×{actual})" (`time.speed_capped`, §4.3).
**At Max the readout always carries it** (`running` is `Some`, "0" before any frame advanced), the string being
`time.speed_max` (§4.3, M0-T125). A rung change, by the player or the slow-down, clears the cap's window and
`{actual}`'s and sets f_target (60 at a numbered rung, 30 at Max, from Max's first frame); the cost window is kept (cost
per step is the physics', not the rung's).

## Pause and step (§1.8.5)
- `toggle_pause()` stops stepping: a paused `plan_frame` plans 0 steps and records nothing in any window. Edits made while
  paused still land, in the next frame with no step (`Step::apply_edits`, §0.5 [M0-D255]).
- `step_once()` while paused queues exactly one step, which the next plan runs (one per frame, one per press); while
  running, it pauses. A single step owes nothing.

## The slow-down and the latch (§1.8.5)
- `on_event` with the setting on: ignition → ×1; iron breakup, core collapse and supernova → ×0.1 — only ever slower (an event
  whose rung is not below the current one does nothing), never an automatic return; `banner()` names the event until the
  rung actually changes (`slower` at the lowest rung keeps it). With the setting off, `on_event` does nothing. **One exception
  to «nothing»** (M0-D127, contract §0.5 [M0-V12], [M0-D252]): while the iron-breakup banner is up, a core collapse or a
  supernova takes it over, and while the core-collapse banner is up a supernova does — the rung unchanged, where the earlier
  event put it; a later, lesser event never replaces the banner, and a player-chosen ×0.1 shows none.
- **The latch** is the engine's (`step::latch`): an armed set with `Plan.slow_down` on stops the frame on the GPU, and the
  report says `latch_fired`. Time control then clamps owed to ≤ 0 — the stopped steps are never owed — and the app sends
  `on_event(Event::IronBreakup)` (the drop to ×0.1, `banner.iron_breakup`: a star can break up iron without ever collapsing,
  §0.5 [M0-D252] — § The frame loop in the app). With the setting off the frame runs through, and any shortfall shows in
  `running ×`.
- **Once per star** (§0.5 [M0-D265], `time::IronCuts`): a cut belongs to the objects the observers saw absorb power into N_Fe
  over the cut frame (L_N < 0), else to the objects holding a sink, else to none, and slows the game only when one of them had
  no earlier cut. A cut no object claims slows only as the world's first (§0.5 [M0-D295]).
- Ignition, core collapse and supernova are the observers' events (§1.9.4), not the latch's: the app feeds the `Watch`'s events to
  `on_event` (M0-T86). An ignition whose slow-down shows no banner — the setting off, or the rung already at ×1 or slower — is
  told by the app's **notice** instead, which never touches the rung (§ The frame loop in the app, M0-D139).
- **G-LATCH's scenario** is graded since M0-T111 (§ The bench and the frame budget, the latch's scenario below): the
  `latch` scope proves the mechanism on a test hook and the contract's scenario on the Massive preset's iron-core dump.

## The 30 frames at Max (§1.8.6 — FROZEN, Q2; M0-TJ2)
f_target is 60 at every numbered rung (`F_TARGET`) and 30 at Max (`F_TARGET_MAX`) — no switch, no window: selecting Max
sets it, leaving Max sets it back, so N_max = ⌊(1000 / 30 − R_reserve) / c_step⌋ from Max's first frame. The sim time per
wall second at Max is what the card advances, shown by the readout; no performance number stops the build or holds a
lot (the lead, 2026-10-18, M0-TJ2: «we do not block anything on performance»). The earlier 30-frames switch at TOP
(`F_TARGET_TOP`, `QUIET_FRAMES`, the 30-of-60 and 120-quiet counts) is removed.

## The bench and the frame budget (§3.3's `bench`, §1.8.3, §1.8.6, §5.3; M0-T109–M0-T113, M0-T124; `crates/sr-engine/src/bench.rs`)
The bench is the frame loop of this page with no window: `sandbox-reactions bench` (the flags are in `running.md` § The
binary) runs `TimeControl`'s plan, the steps, an offscreen Glow drawing and the report read-back as **one submission waited
for per frame**, `frame_ms` that frame's wall time, and hands the clock the next `wall_s` the window would hold. It is the
only place the frame budget is measured; the window's own cost (the panels) is `R_reserve`, read by `--measure-ui`
(`running.md`). Every figure below names its adapter (R13) and none is restated here — the numbers are in the run's
`bench.json`, in `docs/agent/testing.md`'s rows and in M0-V16's report, and a figure copied into this page is stale at
the next bench.

- **The cap.** A numbered rung plans N = min(N_max, ⌈owed / Δt_est⌉) steps (§1.8.3); `bench.json`'s `off_cap` counts the
  frames whose plan exceeded that frame's N_max. It is **graded**: 0 at every rung (`fps`, G-FPS; the plant `no-clamp`
  ignores N_max and reads 599 of 600).
- **Max at 30 frames** (§1.8.6, M0-TJ2). No sim time is owed: every frame plans exactly N_max at `f_target` 30, so at Max
  `off_cap` counts every frame whose plan *differs* from N_max (`top_speed`, G-TOP; the plant `max-half` plans ⌊N_max / 2⌋
  and reads every frame off). There is no 30-frames switch to engage; `f_target_switches` stays 0 unless the slow-down
  drops a Max life to a numbered rung (§1.8.5), and then it counts that move.
- **Reported, never graded** (M0-TJ2: «we do not block anything on performance»). p50, p95 and the slowest `frame_ms` are
  printed beside 16.7 ms (numbered rungs), 33.3 ms (Max) and 50 ms, and `life_wall_s` (Σ max(frame_ms, 1000 / f_target) /
  1000, the wall time the life would take on screen) and the mean speed (`sim_time` ÷ `life_wall_s`) as `SR-FPS` and
  `SR-TOP` lines; a frame over its target is a line, never a NO-GO and never a D. `fps` and `top_speed` run on any hardware card, every
  line naming it (R13, R21), and refuse only a software adapter (`refuses_a_software_adapter`).
- **What the budget does not cover.** N_max holds the *steps* of a frame, not the frame: a frame of one or more steps costs a
  fixed overhead before its first step (`tasks/M0-T112.md` § Read from the figures — cause not separated: the bench's
  wait, the clock ramp or P9), so the frame can be over its target with N_max = 1. The step's own cost by pass, and the
  one cut that changes no physics (`mg_coarse`'s coarsest sweeps in workgroup memory, M0-T124), are in
  `milestones/m0/reports/step_cost.md` § The burning star; the cuts that would change the physics (a box cut to the star,
  the gravity cadence) are routed past M0 (§1.8.6) — there is no cadence lever (M0-T114 is N/A).
- **The warps' scenario** (G-WARP, `warp`; M0-T110): 2,000 steps of the Sun-like preset at ×0.1, ×1 and Max, the slow-down on
  and off, through `bench::execute_steps` (each frame's plan cut to the steps left, so every run stops at exactly step 2,000 —
  a frame overshooting would compare dumps of different steps), the six dumps bit-identical on one adapter (§1.8.7).
- **The latch's scenario** (G-LATCH, `latch`; M0-T111): the Massive preset from the iron-core dump
  (`m0-d237_massive_iron_core_s21400.bin` in `~/.cache/sandbox-reactions/dumps/`, made by M0-D237 on today's physics and the
  default world — the case refuses a dump whose observers' `physics_hash` is not the calibration's or whose world is not
  800 × 800; N_Fe off at the dump's step, on at step 21,430) at Max with the slow-down on, through `bench::execute_traced` (a trace per frame: planned, `steps_run`,
  `latch_fired`, rung, banner): no step runs after the first step whose N_Fe rate is > 0, and the next frame is planned at
  ×0.1 with `banner.iron_breakup`, or with `banner.core_collapse` where this dump's collapse is read back with the cut. Its twin with the slow-down off asserts no cut and Max throughout. Run on the RTX 5090
  (the latch is physics, not timing); the plant `latch-off` (M0-D238: `zero_sizes` rewrites each fixed-size slot as it was, so a
  stopped frame's later dispatches stay open; every binding still in use, so the shader validates) fails six of the scope's seven
  cases on their own assertions, the contract case on «a dump at a step's end only: a step's P5 is carried over» — only the
  slow-down-off 40-step case stays green, the latch never firing there.
- **Not proven**: exit 5 in the bench (no scene makes a non-finite value); the real Max → numbered `f_target` move on a
  full life; the window's frame rate (the bench draws offscreen at the world's size). Who runs which of these, and
  where, is `running.md` § Long runs.

## The frame loop in the app (§1.8.3, §1.8.5, §3.1, §4.2; `crates/sr-app/src/desktop.rs` `mod sim`, `ui/banner.rs`)
M0-T84–M0-T87. `sr_physics::time` stays pure; the app owns the wall clock, the engine and the texture. `Sim` holds the
`TimeControl`, the engine's `Step` on **eframe's own device** (one `RenderState`), a second `State` for α, the cell image
registered as a native egui texture (nearest filtering) and `ui::banner::Frames` — the routing of the frames read back, which owns
the `Watch` (the observers the headless run uses) and the banner's `Feed` (M0-D122).
- **One pass, in order** (`SandboxApp::ui`, once per egui pass; `Sim::frame(now, frozen)` is its last step):
  0. `banner::views(&mut sim)` — **before anything else reads the clock** (M0-D120): `Sim::poll` never blocks and hands back the
     frames read back, in order, through `Frames::read_back` — each report goes to `TimeControl::on_report` whatever world the
     frame ran in (a **forced** frame's — a capture's `steps` — with `steps_run` 0: its Δt only, it owes nothing); a planned frame
     the latch cut goes to `Feed::latch`, and the block summary to `Watch::update` with each fresh event to `Feed::event` — both
     only for a frame of the **current** world (see Clear below). Then, from that one clock state, `topbar::view(&TimeControl,
     &WorldBar)` and `banner::view`: the pass that reads an event draws the new banner beside the rung it slowed to, never
     beside the one it replaced.
  1. The commands reach the clock: the keys and the bar's buttons (`Sim::command`), before the pass plans its frame.
  2. The plan: `plan_frame(Estimates { wall_s })` with the wall time since the last pass (1/60 s on the first). A capture's
     forced steps replace it (chunks of `FORCED_CHUNK`, slow-down off so the latch never cuts them).
  3. α (below), then, when steps > 0, the state is copied to the previous-state buffers **before** `encode_frame(&FramePlan
     { steps, slow_down })`; the frame is queued as in flight (`Frames::submitted`, forced or not) so its report is told apart.
  4. `render` draws the active view into the texture with α, one submit. The image is drawn by the central panel, the banner
     over it; the status bar's steps per frame is the **mean of the frames that ran any steps in the last second** (a mean over
     every frame reads 0 at ×1, where a Sun-like star is owed less than one step a frame).
- **Interpolation α (§1.8.3, TW-E4)**: when the rung owes less than one step a frame (per-frame sim time `rung / f_target` below
  Δt_est) and the clock runs, α = 1 + owed / Δt_est, clamped to [0, 1] — the previous state just after a step, the current one
  when the next is due; otherwise α = 1 (any rung owing a step or more a frame, Max, paused, a forced frame, no Δt yet). The app
  **mirrors** `TimeControl`'s owed (no accessor) with the same bounds: [−Δt_est, one frame's sim time]. The contract's
  owed / Δt_est is ≤ 0 under its own bound; the `1 +` is the app's reading, declared by M0-T84.
- **Empty world**: Δt is the floor gas's (≈ 0.45 t.u., M0-D96), so the clock steps once per ~27 frames at ×1 and an edit
  (a drop) lands at the next step, ≤ ~0.45 s later. A new world starts empty, at ×1, running, the slow-down on.
- **The commands** reach the clock before the frame (step 1): the top bar's buttons and the keys (`ui::topbar::apply`, running.md
  § The window) — Pause/Play, Step (`step_once`: one step the next plan runs; while running it pauses), a rung, Max, ±, the
  slow-down. The world's two (`WorldBar::apply`) do not touch the clock: the edge choice goes to `Step::set_edge_mode`, Clear to
  an engine `Edit::Clear` for the next P0.
- **The banner (§1.8.5)**: `ui/banner.rs` is a view model — `view(&TimeControl) → Option<Banner>` is the text of
  `TimeControl::banner()`'s event (`banner.ignition`, `banner.iron_breakup`, `banner.core_collapse`, `banner.supernova`,
  byte-exact) — and `Feed`, the door of the slow-down's two sources. `Feed::cut(time, objects)` is a frame the engine's latch
  cut (iron breakup, ×0.1, once per star through `IronCuts`); `Feed::event(time, object, kind, wall)` takes the observers'
  `ignition`, `core_collapse` and `supernova` (`sink_formed` and `ending` are ignored), each (object, event) booked once
  (§1.9.4). A core collapse is the observers' own event, never a second name for the cut: it takes the banner over from the
  iron breakup's (§ The slow-down and the latch). The clock stays the one place that says only-slower, the rung and the
  setting off; the banner shows until the player's own rung change — **no automatic return** — save the take-overs.
  `banner::views` reads it with the bar, right after the pass's read-back (step 0), so an event read back in this pass has
  slowed the clock already when both are built, and `desktop.rs` draws it over the world's top centre.
- **The ignition notice (§0.5 [M0-D139], the lead: «for large stars it goes so quick that I dont know when the gas cloud actually
  becomes a star»)**: an ignition the slow-down's banner does not name shows `banner.ignition_notice` in the banner's slot, in its
  tokens, for `NOTICE_SECONDS` of wall time (5 s, egui's clock; `Feed::notice(now)`, `views_at(app, now)`). `Feed::event` books it for
  an ignition after `on_event` when `time.banner()` is not the ignition — so with the setting off, or the rung at ×1 or slower — and
  for an ignition only (not a core collapse, not a supernova). **It never changes the rung**: the slow-down, its rungs, its banners and
  their end are as above. The slow-down's banner, when there is one, takes the slot over the notice, and a Clear ends the notice with
  the old world's feed. Graded by `ui_banner` (plant `banner-notice-tied-to-setting`); seen in the window by M0-TW
  (`reports/walk1.md` TW-W23).
- **Clear starts the watch over** (M0-D122): `Sim::clear` queues `Edit::Clear` and calls `Frames::clear`, which starts the next
  world. Frames are read back ≤ 2 frames late, so a Clear finds the old world's frames in flight; each frame is tagged with the
  world it was submitted in, **always** reports to `on_report` (Δt and sim time are the engine's, whatever the world), and an
  older world's latch cut and block summary are dropped — otherwise the new observers would take the old star's objects for new
  ones and fire their ignition again. The new `Watch` and `Feed` are built at the new world's first frame read back, from the
  old world's last sim time (not the click's). The window repro held in M0-TW's walk 1.
- **Not proven**: the core-collapse banner on screen (the supernova takes it over within steps; the ignition and supernova banners
  were seen, `reports/walk1.md`); `Watch::update`'s
  per-frame cost on a real GPU (it decodes the whole block summary every frame; nothing blocks on it, M0-TJ2); fps at ×1 off
  lavapipe (25 there, linux-pc, M0-T84). The readout's `{actual}` is written as `sig2` writes it, **ungrouped** (×4200) — the lead's ruling at M0-V12
  (contract §0.5 [M0-V12], "Ungrouped, ×4200"); format.rs's unread helpers (`actual_number` and the speed formatters) were removed
  by M0-D126.

## What grades it
The `time_control` scope (`bash tests/cpu.sh sr-physics time`, no GPU; R17 spells §5's `time-control` so) — 27 cases
over §1.8 and §3.2 with a zero-latency driver, plants `slowdown-auto-return`, `slowdown-supernova-no-takeover` (the takeover
dropped, M0-D127), `slowdown-unclaimed-after-star` (M0-D295) and `time-max-paced` (Max paced like a numbered rung, `docs/agent/testing.md`). The app side is graded by
`ui_topbar` (15 cases, the bar, its fixed widths and the keys), `ui_banner` (24, `views`' pass order, `Frames`' routing and the ignition notice),
`ui_world` (7) and `ui_theme` (8, the window's colours and the status line's 12 px), all without a window, and the `capture` scope's
`actions` case (the bar on screen) and the `desktop` scope's `world` case (the loop drawing) — `docs/agent/testing.md`. The bench's
scopes grade the loop with no window (§ The bench and the frame budget): `bench` (the mechanism), `warp` (G-WARP), `latch` (G-LATCH),
and, ⏱ timing on a hardware card, named (R21), `fps` (G-FPS) and `top_speed` (G-TOP).
