# Readouts — the block summary, the ledger, objects, stages, events, and the observers in a headless run

Written by M0-T64 (2026-10-16) from `milestones/m0/m0_contrat.md` §1.9, §2.9, §2.12.2, §3.3 and the handoffs of
M0-T56–M0-T63. The contract owns every number, threshold, formula and string; this page names the parts and points to
the section that fixes them, never a value §1.9, §2.7 or `assets/calibration.json` holds. What waits for later lots is
said where it comes up: the mass and temperature translations (§1.10.1–§1.10.3) are § Translations (M0-T69, M0-T71); the predicted ending (§1.9.5) is § The predicted ending (M0-T72); the age clock (§1.10.4) is § The age clock (M0-T73); the number formats (§4.12) are § Number formats (M0-T75); the selected star (§1.9.6) and the readout panel are `crates/sr-app/src/ui/right.rs` (`running.md` § Tools and presets).

The one rule (I2, G-WATCH): **observers watch, never drive.** Everything here reads what a step produced and changes
nothing in it. The boundary is in `docs/agent/architecture.md` § The observer boundary.

## The pipeline, in one line
```
 Step::encode_frame ─► summary.wgsl (GPU, per frame) ─► Frame {report, summary} (poll_frames, ≤ 2 frames late)
 Step::run (headless, bare steps) ─► Step::summarise after each chunk ─► the same block summary, read at once
      ─► ledger.rs (f64, + take_booked)           ─► summary.json `ledger`
      ─► watch.rs: Report (f64) ─► Tracker ─► StageTracker ─► objects · stages · events ─► summary.json, events.jsonl
```
| Part | Where | Contract |
|---|---|---|
| block summary | `sr_engine::summary` (`BlockSummary`, `Block`, `Frame`) and `shaders/summary.wgsl` | §1.9.1 |
| ledger | `sr_engine::ledger` (`Ledger`, `Record`, `take_booked`) | §2.9 |
| the f64 hand-over | `sr_engine::watch::report` → `sr_physics::observe::Report` | §1.9, §3.1 |
| objects | `sr_physics::observe::tracker` (`Tracker`, `Object`) | §1.9.2 |
| stages and events | `sr_physics::observe::stages` (`classify`, `ROWS`, `StageTracker`) | §1.9.3, §1.9.4 |
| the run's observers | `sr_engine::watch` (`Watch`, `Until`; the hold `sr_physics::observe::stages::ending_hold`) and `sr_engine::headless` | §2.12.2, §3.3 |

## The block summary (§1.9.1, M0-T56)
- **What it is.** After a frame's last step, over the active box, one 4 × 4-cell block an invocation: the fields §1.9.1
  lists (mass, first moments, momentum, the three energies, ∫Π dA, the ten species masses, Σm·φ, the max-Σ cell, the
  frame's accumulators summed, the unbound mass, the sinks inside). Two box-sized dispatches (`summary_cells` for the
  state, φ and the max-Σ cell; `summary_book` for the accumulators and the sinks' mask); f32 sums in row-major order, no
  atomics, so two runs agree bit for bit.
- **When it is read.** `encode_frame` records it after `latch_end`, outside the frame's timing, and it rides the frame's own
  readback: `Step::poll_frames()` returns `Frame { report, summary }` (`poll()` is unchanged and still returns the
  `FrameReport` alone). It arrives up to two frames late, and the observers take it as it comes.
- **The accumulators** (radiated, nuclear by group, neutrino lost and deposited) are cleared at the *next* frame's start,
  so the booking holds them between frames; a frame that the latch stopped is summarised as the state stands; a cell with no
  φ reads as 0. The reasons are in `milestones/m0/tasks/M0-T56.md`.
- **Cost, unmeasured:** the whole world's blocks buffer is copied each frame; it is outside the frame's
  cost and nothing has priced it.

## The ledger (§2.9, M0-T57)
- **What it books.** Mass, energy and momentum, each term in f64 from the summary's fixed-order block partials plus the
  booked terms (`take_booked`: the totals `book_totals` would give, the booked groups cleared, the accumulators left to
  `Step::summarise`). The terms and the two invariants (G-CONS) are §2.9's — the page does not restate them. The sinks the
  ledger carries have their ½Mv² in `kinetic`; the box's outside is filled with `sigma_floor` a cell; `cleared` is booked and
  is not in the mass invariant.
- **When it starts.** After the run's first step — the box and φ exist only after step 0 — and cumulative from there;
  *Clear world* restarts it (`Ledger::restart`). A dump does not carry it: a resumed run's ledger starts again.
- **What a run writes.** `summary.json`'s `ledger`: `{start, end}`, each `{step, sim_time, mass, energy, momentum, <every
  term>, invariant}`.
- **What is graded where.** `ledger` (the scope) grades the arithmetic of every term and both invariants on short runs
  (mass and momentum to the limits in `docs/agent/testing.md`'s row); the **energy drift is reported there, never graded**
  — G-CONS grades it over whole lives (M0-T106). Momentum in a `leave` world with gravity is graded wider than the ideal,
  because gravity is a source term (M0-V7 observation 1) and a vacuum reset books its momentum nowhere (§2.7 [M0-T19]).
- **What the read-back copies (M1-D21).** Only the groups a pass of the run writes (`BookedReader`: never the frame
  accumulators; P0's two and `edit_potential` only with an edits file), into one staging buffer kept between calls. A new
  booking group is read in every run unless it is an accumulator's or P0's.
- **Open:** those groups are still copied plane by plane; the GPU partial reduction flagged to M0-T18 is not here.

## Objects (§1.9.2, M0-T58)
- **Entry.** `Tracker::new(TrackerConfig::from_physics(&physics, sun_mass))`, then `update(&Report) -> &[Object]` once per
  summary. `Report`, `BlockData` and `SinkData` (`observe/mod.rs`) are the f64 widenings of the engine's `BlockSummary`;
  `watch::report` makes one (the frame's sim time is `sim_dt`).
- **What an object is.** 8-connected blocks holding a cell at or above the object density (§2.7); a wisp under the
  fraction of the Sun-like mass §1.9.2 names is not listed. Per object: every quantity §1.9.2 lists — mass (gas and sinks),
  centre, R, τ_dyn, the luminosities by group and in total, the neutrino luminosity, the centre's Σ, T and X, the
  degeneracy, v_r, U, K, P, W, the unbound mass, the envelope mass and the sink mass.
- **Identity.** An object inherits the id of the previous frame's object it shares the most block mass with (above the
  fraction §1.9.2 names); else a fresh id. A merge keeps the heavier id; a split gives the larger part the id and the rest
  fresh ones. **Ids are never reused.** A box that moves between frames is handled (blocks are matched in world cells).
- **The spin mark (M1-T16, m1_contrat.md §1.10).** A drop with a spin marks, in the first frame read back that holds it, every object whose
  centre is within the cloud's radius of the drop's cell (`Frames::spun_drop` → `Stars::spun_landed`). A marked star reads `star.spin` under its
  «Fate». The mark goes with the id, so a merge keeps it only when the marked object's id survives, and Clear forgets it. It is what the
  player asked for at the drop, not a reading of the gas: no observer and no `summary.json` knows it.
- **Declared where §1.9.2 is silent** (all in `milestones/m0/tasks/M0-T58.md`, cheap to reverse): a sink's block joins its
  object even under the density threshold; R and R_core are floored at half a block; the identity weight of a block is its
  gas plus its sinks, the shared weight the per-block minimum of the two frames', matched greedily (ties: the lower id); the
  centre's Σ, T, X and d come from the centre's block (the heaviest sink's block, else the max-Σ block); v_r includes the
  sinks; R_core and the envelope are `None` while nothing but N burns.
- **L is the nearest star's** (contract §0.5 [M0-D53], the lead at M0-V18): the light of every block outside the listed
  objects — a halo under the object density, a wisp's blocks — is added whole to the listed object whose member block is
  nearest (block centres; a tie to the heavier object, then the lower id). `luminosity` is that total; `luminosity_own` the
  part that left the object's own blocks. Why: §2.4.4 books light at the last gas before vacuum, and on the Sun-like preset
  that gas is a halo outside the object — its own blocks held 4.4 % of the run's light (`milestones/m0/tasks/M0-D53.md`).
- **A step held across two frames (M1-T2).** In the window a step whose heat solve runs out of rounds ends in the next frame (contract
  §0.5 [M0-TJ4] (6)): its Δt is in the sim time of the frame it began in, its light and burning in the frame it ends in. So the window's
  observers call `Tracker::update_ended(&Report, ended_dt)` (`Watch::` and `Stars::update_ended` pass it on): the powers are the frame's sums
  over `ended_dt`, the Δt of the steps that ended in it (`FrameReport.advanced` where a step is held at either edge), and a frame that ended
  none keeps each object's last powers. `update` divides by the frame's sim time, right wherever every step ends in its frame (headless).
  Before, both frames read L = 0, «Surface: 10.0 K».
- **«Surface» reads the object's outflow, not its L** (m1_contrat.md §1.8, M1-D25). A settled star's halo fills the world, so its light leaves at
  the world's border, where the nearest-object rule splits it by place. `Block::outflow` is the net flux through a block's four sides from
  `side.flux` (F averaged over the two cells of a face; a side on the box's edge reads its own cell), and `Object::outflow` its member blocks' sum:
  the sides they share cancel. Only the panel reads it; the stages, the age, `summary.json` and the calibration keep `luminosity`.
- **Inside a step there is no F to read.** P4 writes its push over `side.flux` and P5 writes F back at the step's end, so a frame that ends with a step
  held says `BlockSummary::held` and each object keeps its last outflow, as it does in a frame where no step ended.
- **An object can give no light at all**: a neutron star inside its own ejecta reads L = 0 while they are an object of their own, because
  all the light leaves the box through their blocks and an object's own light stays its own. The panel says `star.surface_dark` wherever the
  outflow or R is not above 0 (m1_contrat.md §1.3, §1.8; `Facts::surface_kelvin` is then none): a collapsing cloud that takes in more than it gives too.
- **A star's thrown-off gas becomes an object of its own (M1-D1).** About 5,000 steps after the Massive's supernova the gas round the neutron
  star thins under the object density in a ring, and the tracker's M drops in one frame (4,724 → 4,078). 80 % of what leaves is
  unbound, so the split stands. The panel reads M − M_unb from the supernova on (m1_contrat.md §1.6; `Stars::held_mass`), so its «Mass» falls at
  the explosion and hardly moves at the split; `summary.json`'s `mass_sb` is still M.
- **Evidence.** The `objects` scope grades `Tracker` on synthetic block summaries (`NOT PROVEN (synthetic)` on a star);
  the engine's own summary has run it since M0-T60 (below), and the star's own objects across a life are G-STAGES and
  G-END's to grade (lot 15: M0-T103, M0-T104).

## Stages (§1.9.3, M0-T59)
- **The table is `ROWS`** (`observe/stages.rs`, 19 rows) and the contract's §1.9.3 table is its source: **thresholds are not
  copied here** — read §1.9.3, and `ROWS` is checked against it by the `classify` scope. The first matching row wins, so the
  order is part of the rule (black hole first, then supernova, neutron star, core collapse; Si · O · Ne · C on a tie).
- **The neutron star row (§0.5 [M0-D79])** reads the neutronized, degenerate centre: Y_e,c from the centre's X
  (`registry::electron_fraction`, §1.5's Z/A), d_c, no sink — no |v_r| term until M0-D71's well-balanced P4 (a 2-cell
  remnant's grid flow holds |v_r| at 0.05–0.49 √(GM/R)). After supernova, so a supernova's window still shows; before core
  collapse, so N_Fe's gate re-opening for a frame (L_N < 0) does not restart the remnant's ending hold. It also needs the object
  to have passed core collapse (`History::last_collapse`, §0.5 [M0-D88]): a centre that neutronizes inside one frame shows
  core_collapse first, so the event fires, the supernova can follow and calibrate's one-step frames start.
- **m_ch_sb splits the remnant rows (§0.5 [M0-D81], [M0-D92])**: white_dwarf and planetary_nebula read an object of at most
  m_ch_sb, core_collapse one past it (`Watch` computes it from the run's physics; no electrons' cold pressure, no ceiling, none
  refused). A light remnant whose cold centre overshoots into N_Fe's gate shows white_dwarf or planetary_nebula and bounces back
  — the game's slow-down latch (§1.8.5, any N_Fe rate) still fires there.
- **The settled test (§0.5 [M0-D134], [M0-D140])**: `settled(c)` is the protostar row's own test — at rest (|v_r| against √(GM/R)) and near
  virial (2P/|W|), the bounds §1.9.3 gives — and failed_star, white_dwarf and planetary_nebula each need it too, besides their other terms
  (the order and the rest unchanged). Why: a cold cloud's centre is held mostly by the cold pressure while it falls in (failed_star read
  on a Sun-like preset still falling), and the Sun-like's does the same re-expanding after its flash (white_dwarf read while its hydrogen
  was unburnt), so d_c alone makes no remnant. The raw stage reads the rows as written.
- **main_sequence reads the largest burning group (§0.5 [M0-D141])**: an ignited object whose largest L_g is hydrogen, with L_H > 0,
  a tenth of L_nuc at least (`burns(c, G_H, X_H)`) and hydrogen left at the centre — as the other burning rows read theirs. The L_H band
  belongs to the ignition event alone (§1.9.4, § Events), no longer to the row: a Sun-like that burns nothing for a while after its flash
  reads cloud raw, and the display hold below keeps its shown stage.
- **`classify(&Object, &History, now) -> Stage`** is pure. `History` carries what a frame cannot: whether the object ever
  ignited and the last time it classified as core collapse.
- **The display hold.** `StageTracker::update(&[Object], now)` shows a stage only after §1.9.3's count of consecutive
  identical results (core collapse and supernova are shown at once); a different result restarts the count; until one has
  held, the object's displayed stage is none. `StageTracker::stage(id)` returns the raw result, the shown stage and the
  history. An object gone from a frame is forgotten. **The shown stage never steps back** (§0.5 [M0-D134], `steps_back`): an
  ignited object never shows cloud, collapsing or protostar again, before ignition those three go forward only — cloud →
  collapsing → protostar — and no cloud follows a failed star; a raw result that would step back leaves the shown stage where it
  is (a raw cloud keeps the stage shown). Only those three labels are held so; every row is read as written.
- **Readings declared** (`milestones/m0/tasks/M0-T59.md`): the speed scale √(GM/R) is R/τ_dyn; a ratio against L needs L > 0
  where a comparison would read 0 ≥ 0 true, but `L_nuc < c·L` is literal (a remnant radiating nothing is not a white dwarf);
  "the largest L_g" ties in Si, O, Ne, C order; "no carbon burning" is not (L_C > 0 and ≥ a tenth of L_nuc); "passed core
  collapse" is a frame whose result was core collapse, the last such time kept. **Ignition is a band** (§0.5 [M0-D53]): L_H between half
  and twice L — a flash inside a cloud that barely shines does not ignite it; main_sequence no longer reads it ([M0-D141], above). **Collapsing and protostar are disjoint as
  written** (their v_r bands do not meet), so `classify-order` grades the table's order, not a behaviour.
- **Not here:** the fuel column of φ (§1.10.4), the "Supergiant" label and the stage's text (§4.6) — a label and the age
  clock's blocks.

## Events (§1.9.4)
| Kind | Fires when | Notes |
|---|---|---|
| `ignition` | the object's `ignited` flag first turns on: L_H within the band of L that §0.5 [M0-D53] names, or the centre has burned a tenth of its hydrogen (X_H,c ≤ 0.9 × the most it showed, L_H > 0; §0.5 [M0-D78]) | once per object; `ignited` never turns off; `detail.by` names the rule, `light` or `fuel` |
| `core_collapse` | the stage row's own condition, L_N < 0 in an object past m_ch_sb (§0.5 [M0-D92]) | the engine's latch flag is **not** read (G-WATCH); the latch's own P6 condition is L_N < 0 alone |
| `supernova` | the supernova stage is entered | |
| `sink_formed` | the first frame an object has a sink | logged only — the latch covers the slow-down |
| `ending` | an object has *displayed* a remnant stage (black hole, neutron star, white dwarf, failed star) for max(10 t.u., 20 τ_dyn), τ_dyn the object's at that frame (§0.5 [M0-D78]) | added by the engine (`watch.rs`, reading `stages::ending_hold`), not by `StageTracker`; counted between frames' sim times, the remnant unchanged throughout |
Each fires once per object, in object order. An event's JSON is `{step, sim_time, kind, object, detail}`: `detail` is
`{mass_sb}`; for `ignition` `{mass_sb, by}`; for `ending` `{stage, held_t, hold_t, mass_sb}`. **`step` counts from the scene**, as the dumps' `s_<step>.bin` do —
a run resumed from a dump counts on from the dump's step — while `summary.json`'s own `steps` is the steps this run ran.

## The observers in a headless run (§2.12.2, §3.3, M0-T60)
- **Frames.** The observers see the summary of each *frame* — a chunk of steps. `headless::FRAME` is 16 steps with
  `--until` and 256 without (untuned: with 64 or more the cold disk's `collapsing` is never shown, because a stage must
  hold for several frames and the identity rule gives a shrinking cloud a new id). The run's first step is a frame of its
  own (the ledger's start), so a stop is at step 1 + 16k.
- **Files.** `DIR/events.jsonl` (one event a line, equal to `summary.json`'s `events`), and in `summary.json`:
  `events`, `objects` and `until`. Each object: `id`, `stage` (the displayed one — `null` until a stage has held),
  `mass_sb` and `stages` — `[{stage, from_step, sim_time}]` for each stage displayed, from the frame that showed it. The objects
  listed are the last frame's. **The four readouts (M0-D103)**, from the calibration the binary embeds (read as `Scene::with_embedded_masses`
  reads it; all four null with none): `mass_suns` (`MassScale::to_suns`), `predicted_ending` (`Predictor::predict` as a list of fate ids —
  one for a sure call, the close call's two lighter first), `ending` (the ending id once `Predictor::readout` reads `Ended` at the last frame —
  the displayed remnant held `ending_hold` at that frame's τ_dyn — else null) and `age_years` (the Watch's `AgeClock`, updated every frame on
  each object's displayed stage; null before a stage has held). The clock rides in the observers' snapshot (version 3, `watch.ages`; §0.5
  [M0-D103]), so a `--continue`d life writes the unbroken life's ages. The wisp cut is 1 % of the same calibration's `preset_mass_sb.sun`
  (the nominal Sun-like cloud's with none).
- **`--until`** (exactly one of `--steps` / `--until`; refused with `--cpu-reference`): `sim_time:<t>` · `event:<kind>` ·
  `stage:<id>` · `ending`. `--max-steps` bounds either; reaching it with the condition unmet exits 2 and the DONE line reads
  `until=unmet`. `sim_time:<t>` stops at the first step past `t` (the last chunks are single steps); the others are read on a
  frame's summary, so they stop at that frame's end — **up to one frame past the step the condition first held**
  (the scope asserts both, and that the run one frame shorter is `unmet`).
- **What is proven on the engine's own summary** (`observe_run`, M0-T60): the cold disk's `collapsing` at step 49 and the
  `sink_cloud` scene with a sink dropped into a seed dump giving `sink_formed` and, 10.06 t.u. later, `ending` (the scene
  never forms a sink by itself in 20,000 steps — M0-T52's `sink` scope owns real formation). A **star's** whole sequence of stages is not yet
  proven here: the Sun-like preset on the Quadro left the main sequence at step 416 and sat in `cloud` to step 25,000, h_shell
  never met (`reports/step_cost.md`, M0-T63) — measured before M0-D50 retuned the constants (`reports/ignition.md`); a star's sequence is G-STAGES's, lot 15.
- **The preset cloud** (§2.10, M0-T61) is a scene object, not an observer: `Object::Preset { mass }`, `cloud_shape(mass)`
  (radius and Σc), `Scene::preset_mass(name, mass, world)`. The cells hold the mass exactly (so the nominal cloud's Σ is a
  hair under 1); W is one FFT solve of the cells' own, so U_th / |W| is the ratio §2.10 names to six digits. Scope
  `preset_cloud`.
- **G-JEANS** (scope `jeans`, M0-T62) grades the cloud's collapse for artificial fragmentation with the tracker on the
  engine's own summary (exactly one object at the end). It is graded at **U_th = 0.05|W|, not §5.1's 0.1|W|** — the lead's
  ruling, contract §0.5 [M0-T62]: the 0.1|W| Sun-like cloud turns round at Σ_max 62.7 and never meets 100 ×. The preset's own
  collapse to ignition and the heat-on case are G-END's and G-STAGES's to grade, not proven by `jeans`.

## Translations (§1.10.1–§1.10.3, G-READ, M0-T69; `crates/sr-physics/src/observe/translate.rs`)
Display functions only: **the physics never reads them** (G-WATCH, I2). A readout, the inspector and the colours show a sandbox number through
them; nothing a step computes depends on one. They live in `sr_physics::observe::translate` beside the observers and read calibration
(`assets/calibration.json`) and `physics.json`, never the grid.
- **Mass → Suns** (`MassScale::new(m_ign, m_ch, m_up, m_bh)`; `to_suns`, `to_sb`). Four sandbox anchors — calibration's `m_ign_sb`, `m_ch_sb`,
  `m_up_sb`, `m_bh_sb` — paired with the contract's real masses (`MASS_SUNS`, §1.10.1's 0.08, 1.44, 8, 25). `to_sb` is the exact inverse: the preset
  masses are `to_sb` of `PRESET_SUNS` (1, 15, 40 Suns, §2.10), which is how `calibrate` writes `preset_mass_sb`. A mass of 0 reads 0.
- **Temperature → kelvins** (`TempScale::new([t_floor, t_eff_sun_sb, t_h, t_he, t_c, t_ne, t_o, t_si])`; `to_kelvin`, `to_sb`). Eight sandbox
  anchors — `t_floor` and the ladder from `physics.json`, the Sun-like preset's T_eff from calibration — paired with `TEMP_KELVIN` (§1.10.2's
  10 K, 5,772 K and the ladder). At and below T_floor the reading is 10 K, and the inverse of any reading at or under 10 K is T_floor
  (the map is flat there, so "strictly increasing" is graded from T_floor up).
- **Surface temperature** (`surface_temperature_sb(l, r, a_r, c_sb)`; `Translations::surface_kelvin(l, r)`): T_eff from L = 2πRσT⁴ with
  σ = a_r c_sb / 4 (§1.10.3), then translated. A luminosity or radius not positive reads 0
  (10 K through `surface_kelvin`, which the star readout does not ask then: § Objects).
- **`Translations::new(&Calibration, &Physics)`** builds both scales (and σ's two constants) once; it is what the readouts, the inspector and the
  colours hold. A set of anchors that is not finite and positive, or not strictly increasing on either side, is `TranslateError` — which is how
  §1.10.2's "calibration fails otherwise" reads here.
- **The segment rule, declared at M0-T69 (cheap to reverse).** The contract says "piecewise log-linear"; it is read as **ln y straight in ln x**
  on each segment (a power law per segment), the only reading that keeps both sides positive across nine orders of magnitude. The end segments are
  extended (a power law below M_ign and above M_BH; the O–Si segment above T_Si). A midpoint therefore reads the *geometric* mean of the real
  ends, never the linear one — the check `readouts` makes.
- **The anchors' values are the contract's and calibration's** — read `MASS_SUNS`, `TEMP_KELVIN`, §1.10 and `assets/calibration.json`; this page
  copies none. The scope `readouts` (`testing.md`) runs on `Calibration::test_calibration`; its real-calibration case reads
  `assets/calibration.json`.
- **Where it is read.** summary.json's `mass_suns` is the Watch's `MassScale` (M0-D103); in the engine `calibrate` reads the scales too (the preset
  masses, the Sun-like T_eff check), and the game's readout panel holds `Translations`. The age clock (§1.10.4) is § The age clock (M0-T73).

## The predicted ending (§1.9.5; M0-T72)
`sr_physics::observe::ending::Predictor` (built from calibration's M_ign, M_Ch, M_up, M_BH): `predict(mass_sb)` reads the mass in Suns — below 0.08 failed
star, below 8 white dwarf, below 25 supernova then neutron star, else black hole — and a mass within **±10 % in sandbox mass** of M_ign, M_up or M_BH
(the band closed, the nearer threshold if two meet) is `CloseCall(lighter, heavier)`, for `fate.close_call`. `readout(mass_sb, remnant)` shows
`Ended(ending)` instead once the displayed remnant stage (white_dwarf, neutron_star, black_hole, failed_star) has held `stages::ending_hold(τ_dyn)`
= max(10 t.u., 20 τ_dyn) (§0.5 [M0-D78]) — the same function the engine's `ending` event reads. `Fate::key` / `Ending::key` give the strings table's keys
(`fate.*`, `ending.*`); the text lives in `sr-app`'s strings. Display only; summary.json's `predicted_ending` and `ending` write the keys' ids
without the prefix (M0-D103).

**The panel's line reads further** (`Predictor::shown_readout`, §0.5 [M0-D253], the lead: «Remnant names it»): a remnant stage names its
own remnant, the supernova stage names what the mass at core collapse pointed to, and a star that has ignited is never a failed star.
Core collapse reads as the supernova does, and an iron core that M_up's rule would call a white dwarf or a close call names one fate, cut at
√(M_Ch · M_up) (m1_contrat.md §1.7, M1-D23): M_up is a cloud's mass, and a star that explodes has lost about a third of it by then.

## The age clock (§1.10.4; M0-T73)
`sr_physics::observe::age::AgeClock` (built from calibration: `from_calibration`, or `new((M_ign, M_Ch, M_up, M_BH), stage_durations_sb)`): `update(now, wall, &objects, |id| shown_stage)`
once per summary, `age(id)` in years, `rate(id, wall)` the "1 s ≈ …" figure. Per object the age is a **running sum** of `max(Δφ, 0) · τ_s(M_suns)` for the stage it shows — or, where the ladder holds the display above the stage the centre still
burns, that burning stage (`ObjectStage::burning`, §0.5 [M0-D228]; none shown yet → the age waits), so it never decreases and never jumps (G-AGE); a mass change moves τ_s for the Δφ still to come only. φ: a stage with a fuel (main_sequence H, he_core He, c_burn C,
ne_burn Ne, o_burn O, si_burn Si) counts the fuel the reactions burned (§0.5 [M0-D256]): each frame Δφ = b / (X_f,c,start − 10⁻³), b the fall of
X_f,c bounded by what the reactions spend of it, so dilution and painted fuel add nothing until it burns; any other stage sums Δt / its `stage_durations_sb` duration
(log-log in mass, held beyond its pairs, 10 t.u. unmeasured; capped at 1); the four remnant stages add 10⁸ years per t.u. τ_s is §1.10.4's table, log-log in Suns, held under 1 and over 25 (`collapsing` on
the cloud's row). A stage that ends is banked up to the frame that ends it; a stage entered again goes on from where it stood. In the panel alone, gas shown as failed_star is named, and its age banked, as the furthest of cloud, collapsing and protostar it has read («Gas cloud» if none) until it has read failed_star for 10 t.u., so gas that spreads stays a cloud until it is still; a protostar is named only after a collapse (m1_contrat.md §1.5, `Young` in `ui/right.rs`): the fate, the ending, summary.json and the Watch's clock keep failed_star. The panel shows no rate before two instants or after a second with no frame, and `star.rate_still` under 0.01 ms a second (m1_contrat.md §1.4, `ui/right.rs`). The rate is the age gained over the last wall second up to the `wall` asked (0 when
paused). summary.json's `age_years` is the Watch's clock (M0-D103): updated every frame, its instants the frames' sim times (it reads no wall
time — its rate is never read there); `snapshot` / `restore` carry each object's age, last frame and shown stage and each stage's φ, fuel
start, abundance and spending (not the rate's samples) in the observers' snapshot. Display only (G-WATCH).

## Number formats (§4.12; M0-T75; `crates/sr-app/src/format.rs`)
Every number the app shows becomes text here, through the string table's templates (§4.1) — no caller formats a number itself. English: "," groups thousands, "." is the decimal point.
The rules (significant digits, the unit ladders, the cut-offs) are §4.12's; the scope `formats` (`testing.md`) holds each of its examples byte for byte. This page names the parts:
- **Builders.** `mass` (Suns), `temperature` (kelvins: grouped, then million, then billion), `age` and `rate` (the largest unit whose value is ≥ 1, a year 365.25 days, §1.10.4's "1 s ≈ …"), the speeds
  (`rung`, `speed`, `speed_capped`, `speed_max`, `rung_max` — Max is `time.rung_max`, TOP is no longer a rung), `number` (the inspector's), `percent` (mix), `integer` (fps, steps), and the line builders
  `inspect_temperature`, `inspect_density`, `inspect_speed`, `inspect_mix` and `status_line`.
- **The boundary reads the rounded value (declared at M0-T75, cheap to reverse).** A unit or notation switch is decided after rounding to the digits shown, so 999,999 K reads "1.00 million K", never
  "1,000 thousand"; the same for ages and the inspector's scientific cut-offs.
- **Grouping applies to every fixed number**; ladder rungs print as written (×1000, not ×1,000). Zero reads "0.00"; a NaN or an infinity prints as Rust writes it — a bug upstream, not a state.
- **Where it is called.** The readout panel, the inspector, the legend, the top bar and the status line. Display only (G-WATCH).

## Stages over a life
Written by M0-T108 (2026-12-01) from contract §1.9.3–§1.9.5, §5.1, §5.2, §5.4 and the handoffs of M0-T98b, M0-T99b, M0-T100,
M0-T101, M0-T103–M0-T107. **What the whole lives showed when the ⏱ scopes last read them — never what the contract promises.** Each
line below names its run's box, adapter, date and log; a newer run supersedes it (`milestones/m1/logs/loop_times.jsonl` since M1-TE1,
`verify.py report`). The rows that grade a life, who runs them and their plants are `docs/agent/testing.md` (`stages`, `endings`,
`touch`, `conservation`, `age`, `squeeze`, `fit`, `virial`, `thermostat`); each is ⏱ (R12) and, but `virial`, the lead's run —
over 10 minutes, one visible terminal on linux-pc's RTX 5090 (R21). The thresholds, masses and tolerances are the contract's
and calibration's: read there, never here.

**The probe's lives, history only.** `milestones/m0/reports/lives.md` is M0-T97's life probe (2026-11-05, laserax-ai-server's
RTX 4090) and M0-T98a / M0-T99a's tuning (K1, the mass ladder, G-FIT's density floor) — measured on the 600 × 400 world and
calibrations since replaced (§0.5 [M0-D203], 2026-11-23); its stage lists are not today's. Read it for why the ladder is
squeezed as it is; read the scopes for what a life shows now.

**The last verdicts** (M0-T108's read of `loop_times.jsonl`; linux-pc `laserax-ai`, RTX 5090 unless named):
| Scope | Guarantee | Last verdict | Run, log |
|---|---|---|---|
| `stages` | G-STAGES (§5.2 as §0.5 [M0-T103]) | GO 3/0 — the lists below | 2026-11-28, M0-T99b-lpc's claim, logs/M0-T99b-lpc.stages.log |
| `endings` | G-END (§5.2) | GO 9/0 — every life met the ending its case names, the three presets and the six clouds either side of M_ign, M_up and M_BH | 2026-11-28, M0-T99b-lpc, logs/M0-T99b-lpc.endings.log |
| `touch` | G-TOUCH (§5.2) | GO 2/0 — the painted Sun-like's prediction turned from white dwarf to supernova (edit at step 50,616); the erased Massive's from supernova to white dwarf (step 7,053) | 2026-11-28, M0-T99b-lpc, logs/M0-T99b-lpc.touch.log |
| `conservation` | G-CONS (§5.1) | GO 7/0 — the Sun-like in bounce to its white dwarf, the Massive in leave through its supernova | 2026-11-28, M0-T99b-lpc, logs/M0-T99b-lpc.conservation.log |
| `age` | G-AGE (§5.4 as §0.5 [M0-T108]) | GO 3/0 — the touched Massive's age never falls, its 22.7 × burst inside M0-D232's burn-clock skip; the Sun-like white dwarf reads 1.0479 × 10¹⁰ yr, 0.87 × §5.4's target | 2026-11-30, M0-T99b-r4's claim, logs/M0-T99b-r4.age.log |
| `squeeze` | G-SQUEEZE (§5.2) | GO 5/0 — the Sun-like's τ_KH/τ_dyn worst 25.9, τ_nuc/τ_KH worst 15.2; the durations below | 2026-11-28, M0-T99b-lpc, logs/M0-T99b-lpc.squeeze.log |
| `fit` | G-FIT (§5.2) | GO 3/0 — every checkpoint of the three lives fits | 2026-11-27, M0-T99b-lpc, logs/M0-T99b-lpc.fit.log |
| `virial` | G-VIR (§5.1) | GO 1/0 — residual +0.815 % at 20 τ_dyn after ignition | 2026-11-30, M0-T100, logs/M0-T100.virial.log |
| `thermostat` | G-THERMO (§5.1 as §0.5 [M0-T101]) | GO 2/0 — the kick at X_H,c 0.5 back in the band at 0.75 t.u., +0.54 % at 3 τ_KH | 2026-11-30, M0-T101-r2 (the lead's), logs/M0-T101-r2.thermostat.log |
Since the 2026-11-27/28 runs M0-D228–M0-D232 changed the tree (the age clock's stage, the age grader, the runner's progress):
`stages`, `endings`, `touch`, `conservation`, `squeeze` and `fit` were read again after those runs (M0-V16, `reports/v17.md`; `stages` GO 3/0
again 2026-12-21, M0-D297): the newest verdict of each is in `loop_times.jsonl`. laserax-ai-server's
RTX 4090 last read them at M0-V15 (2026-11-26): `stages` and `endings` NO-GO with 0 cases (the 21,600 s cap shared by every
life, reports/v15.md), `touch`, `conservation`, `age`, `squeeze` and `fit` GO; `virial` and `thermostat` did not exist yet.
win-laptop has run none of the nine (R15, owed).

**The stages shown** (the heaviest object's displayed stage, each at the step it first showed — `stages`, 2026-11-28, RTX 5090):
- **Sun-like** (`stages --case sun`, 2026-12-21, RTX 5090, M0-D297; logs/M0-D297.stages.log) — collapsing (65) → main_sequence
  (705) → he_core (144,049) → o_burn (151,249) → si_burn (153,585) → iron_core (157,649) → white_dwarf (169,457). **Not shown:**
  cloud, protostar, h_shell, (he_shell), planetary_nebula — each parenthesised in §5.2's row, so the row holds; he_shell since
  §0.5 [M0-D297]: it showed from 152,865 until M0-D285 … M0-D287, and since then a trace of oxygen and silicon stays in the
  centre, si_burn showing up to iron_core. **Shown though a real 1-Sun star never burns them:**
  o_burn, si_burn, iron_core — §5.2 lets other stages fall between; seen since M0-T103 (tasks/M0-T103.md) and M0-D227's ladder
  (tasks/M0-D227.md), no D filed. The age clock banks these as main_sequence (§0.5 [M0-D228]: the burn the centre still runs).
- **Massive** — protostar (33) → main_sequence (721) → he_core (10,913; the "Supergiant" label, its mass above m_up_sb) → o_burn
  (14,673) → si_burn (16,161) → iron_core (17,537) → core_collapse (21,441) → supernova (21,442) → neutron_star (25,458). **Not
  shown:** cloud, collapsing, h_shell, c_burn, ne_burn — all parenthesised in §5.2's row since §0.5 [M0-T103] and [M0-D169].
- **Giant** — protostar (33) → main_sequence (769) → he_core (1,169) → o_burn (6,961) → si_burn (7,409) → core_collapse (8,481)
  → supernova (8,482) → black_hole (8,562). **Not shown:** cloud, collapsing (parenthesised). Its supernova is parenthesised too,
  and shown.

**How long each stage showed** (`squeeze`, 2026-11-28, RTX 5090; t.u. before the first core_collapse): the Massive's main_sequence
94.4 > he_core 36.3 > o_burn 12.3 > si_burn 10.3 (iron_core 23.9 after them); the main sequences Sun-like 1,506.9 > Massive 94.4 >
Giant 2.1. G-SQUEEZE grades the order only.
Since M1-D31 (2026-12-26) it grades the stage the age clock banks, not this label, which never steps back: the Massive burns oxygen for
12.75 t.u. and silicon for 3.88, and its label then says silicon for 8.96 more, while leaked hydrogen burns in its iron centre.

**The endings** (`endings`, 2026-11-28, RTX 5090; steps to the `ending` event): Sun-like white_dwarf 170,849 · Massive neutron_star
27,458 · Giant black_hole 25,426 · the clouds — under M_ign failed_star 2,241, over it white_dwarf 143,041; under M_up white_dwarf
53,217, over it neutron_star 31,251; under M_BH neutron_star 24,274, over it black_hole 25,202. Every drop read a sure fate (no
close call) and the stand-ins were off (summary.json's `standins`).
