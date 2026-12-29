# M1 Contract — spin, a black hole to look at, and a steadier game   [sections marked FROZEN are immutable]

Authored by M1-TC on 2026-12-22, on linux-pc, for Phase 1's build blocks (M1-T1 to M1-T5, and M1-T8). [M1-TB, 2026-12-22] M1-T5 is
now M1-T5a (§3.1, §3.2, G-LIFE) and M1-T5b (§3.3); the clauses are unchanged. Phases 2 to 4 add their clauses
here through M1-TG1, M1-TG2 and M1-TG3, each tagged with its block's id. §0 to §5 cover what they cover in M0's contract; the numbers under them are this file's own. « M0 §… » points to milestones/m0/m0_contrat.md, any other § to this file, save
in §0.3's first column, which is M0's throughout.

## §0 Conventions & precedence
- **0.1 How it sits on M0's.** M0's contract is closed and read-only, and it stays the law wherever this file says nothing. This
  file only adds or replaces: a clause that replaces one of M0's is listed in §0.3 with the passage it replaces, and everything
  else in that passage stands as written, its `[M0-…]` marks included. M0 §0.2 to §0.4 hold here too: a ruling changes only by a
  new question to the lead, an amendment lands in place tagged `[M1-<id>]`, and a measured number never lives in a contract.
- **0.2 The lead's rulings, 2026-12-22**, by the question tool, one call. The answers are verbatim; the text after « shown as » is
  the option's own, as it was on screen.

| # | Question (shortened) | The lead's answer | Clause |
|---|---|---|---|
| Q1 | What does «Surface» say when no light was counted, and for a star that has gone dark? | «Surface: no light» (Recommended), shown as «Says exactly what was measured, with no made-up number. A star that really goes dark reads the same. If a single-moment gap remains after the fix, the words would blink once.» | §1.3 |
| Q2 | What does the age line say while the age stands? | «Age stands still until the next stage» (Recommended), shown as «Explains why the age is not moving and what will restart it. It replaces the «1 s ≈ …» line only while the rate would read zero.» | §1.4 |
| Q3 | How strong are Heat and Cool? (shown with §1.2's M1 columns, two of its M0 figures in the question) | A quarter of today (Recommended), shown as «One second roughly doubles the game's inner temperature. A tap is a nudge, and holding for 2 to 3 seconds still makes gas glow.» The question said that a weaker tool also makes a fast stroke of Heat a little fainter. | §1.2 |
| Q4 | What is a just-painted stroke called? | «Gas cloud» at first (Recommended), shown as «It reads «Gas cloud» until it has stayed cold and still for 10 units of game time (about 8 seconds at ×1), then «Failed star». The game already waits that long before it announces an ending. The age starts small too. Display only, no physics change.» | §1.5 |
| [M1-D1] Q5, asked by M1-D1 the same day | What should «Mass» show once a star has exploded? (80 % of the gas the split takes is escaping) | Only what it holds (Recommended), shown as «From the explosion on, gas that is escaping no longer counts. […] The big fall then comes during the explosion itself, when the gas is thrown off; I have not replayed that part yet. No new words. Before the explosion nothing changes.» | §1.6 |
| [M1-D1] Q6, the same call | Should the select hint ignore gas that is mostly escaping? | Ignore escaping gas (Recommended), shown as «The hint shows only when there are two or more objects that hold together. Two real stars drifting apart still show it. The escaping cloud can still be right-clicked.» | §1.6 |
| [M1-D11] Q7, asked by M1-D11 on 2026-12-23 | How should the age check treat a pause of the clock in the middle of a visit? | «A pause keeps the visit (Recommended)», shown as «If the clock leaves a stage, adds no years, then returns to that stage, it counts as one visit. […] The limit stays at 10 times, and every reading graded today is still graded.» | §5, G-AGE |
| [M1-D19] Q8, asked by M1-D19 on 2026-12-24 | May the fix of the noise-split cost be kept, though the 7 long life groups passed on the physics before it? | «(a) Keep it, no extra run (Recommended)», shown as «The fix goes in now. The 7 groups are not re-run for it: M1-V1's planned full run (--all --force, about 3 h 37 min) already runs every life once on the final code, and would show any change. Until then their passes are marked as measured before the fix.» | §0.3, its last row |
| [M1-D22] Q9, asked by M1-D22 on 2026-12-25 | What should the panel call a light dab of hydrogen while it is still spreading? | «(a) «Gas cloud» until at rest (Recommended)», shown as «It becomes «Failed star» once it has been cold and still for 10 units, which is your earlier ruling word for word. […] Gas that never comes to rest stays «Gas cloud».» | §1.5 |
| [M1-D22] Q10, the same call | What should the line under the age say while the dab is a gas cloud and its age stands at 1.00 million years? | «(a) Keep today's sentence (Recommended)», shown as ««Age stands still until the next stage». It is true here, you already approved the words, and nothing new is needed.» | §1.4, unchanged |
| [M1-D23] Q11, asked by M1-D23 on 2026-12-25 | What should the «Fate» line say once a massive star has built its iron core? | «(a) Name the explosion alone (Recommended)», shown as «From the iron core on, a star heavy enough to explode reads «Fate: supernova, then a neutron star», with no «white dwarf» and no «close call». A light star, like the Sun-like one, still reads «Fate: white dwarf» there. Before the iron core nothing changes. Display only, no physics change, no new words.» | §1.7 |
| [M1-D24] Q12, asked by M1-D24 on 2026-12-25 | A second star makes the first star's «Surface» wrong, and no way of splitting the light that leaves at the world's border can fix it. What should «Surface» do? | «(a) Measure at the star (Recommended)», shown as ««Surface» reads the light flowing out of the star itself, so a neighbour no longer changes it […]. A star alone in its world also moves: about 1 % in light, some 15 K, when steady; during flashes and collapses the number would react sooner, by an amount I have not measured. Only this line changes: stages, ages and physics keep today's light.» | §1.8 |
| [M1-D31] Q13, asked by M1-D31 on 2026-12-26 | The Massive shows «burning silicon» for 12.84 t.u. and «burning oxygen» for 12.75, though its centre burns silicon for 3.88 of them and leaked hydrogen for 8.96. What should change? | «(a) Test reads the burn (Recommended)», shown as «The test times what the centre really burns, as the age clock and its test already do since 2026-11-29. Oxygen 12.75 against silicon 3.88, a wide pass. One line in the M1 contract says so. The order itself stays as strict as today. No physics and no screen text changes: the panel still says «burning silicon» during those 9 units.» | §0.3, its G-SQUEEZE row |
| [M1-T9] Q15, asked in M1-D32's session, 2026-12-26 | What does the button back to the main Tykun Games page read? | «1. As circuits does it», so «All the games» (the words Circuits' own button has) | §4.3 |
| [M1-T9] Q16, the same session | What does a click on it do while a star is in the world? | «2. Yes it asks first» | §4.3 |
| [M1-T9] Q17, asked by M1-T9 on 2026-12-26 | The bar is 1373 px without the new button and 1487 with it, and T9 wants it whole at 1024 px. What should it do? | «Wrap to two rows (Recommended)», shown as «Only when the window is narrower than the bar, it takes a second row, so every control stays reachable down to 1024 px and T9's check passes as written. The world gets about 30 px less height in those windows. Wide windows look as planned.» | §4.3 |
| [M1-D32] Q14, asked by M1-D32 on 2026-12-26 | One reading of the touched Massive's age is 10.05 times its visit's typical pace (limit 10): leaked hydrogen burning out, 9,904 years on 15.8 million, the clock right. What should change? | «(a) A jump must be visible (Recommended)», shown as «The limit stays at 10 times, but a reading over it fails only if it also adds more than 0.1 % of the star's age, which is at most one step of the last digit shown. The screen and physics do not change. Cost: a real leap smaller than that would only be printed, not fail.» | §5, G-AGE |
| [M1-TG1] Q18, asked by M1-TG1 on 2026-12-27 | How should a player give a star its spin? | «One tick box (Recommended)», shown as ««Make it spin» above the three stars. Ticked, the next star you drop turns slowly, at the 1 % that was measured. The least to build and check before the picture. More strengths can come later with the Stir tool.» | §1.9 |
| [M1-TG1] Q19, the same call | The «Fate» line reads the mass alone, so for a spinning star it can be wrong. What should the panel say? | «Add a warning line (Recommended)», shown as «Under «Fate», a star dropped with the spin on also shows «Spinning: the ending may differ». Stars dropped without spin show nothing new. One small task.» | §1.10 |
| [M1-TG1] Q20, the same call | When should the neutron star's two flaws be fixed (its «Core» that jumps, and the dark cell)? | «After the picture (Recommended)», shown as «The black hole's picture first, then this, still in M1. The ten days (to 6 January) go to the picture alone […].» | the plan's order: M1-D33 and M1-D3, in Phase 3 |

- **0.3 Passages of M0's contract replaced** (PLAYBOOK §9 — passage · what replaces it · why · built by):

| M0 passage | Replaced by | Why | Built by |
|---|---|---|---|
| §0.5 [M0-D277] «the pointer leaving the world, ends the press», [M0-D293] «the pointer leaving the world still ends the press, and a press begun outside the world, or come back into it, starts at its own cell» | §1.1 | the lead at M0-TW, 2026-12-21: «M1 makes it paint (Recommended)», «Send to M1 (Recommended)» | M1-T1 |
| §1.12 «Heat / Cool: multiplies ε_th by `heat_factor` / `cool_factor`» as [M0-D262] reads it, for a tool held in the app only | §1.2 | Q3 | M1-T4 |
| §1.10.3 «under 10 K 10 K», for an object with no light or no radius; §4.6 `star.surface` in that case | §1.3 | Q1 | M1-T2 |
| §4.6 «`star.rate` (hidden while paused)» | §1.4 | Q2 | M1-T3 |
| §4.6 «the stage label» and §1.10.4 «remnant stages add 1 × 10⁸ years per t.u.», for a failed star's first 10 t.u. in the app | §1.5 | Q4 | M1-T8 |
| [M1-D1] §4.6 `star.mass` as the object's M (§1.9.2) and [M0-D268]'s share of it, once a star has exploded; §4.6 `star.select_hint` «with several» | §1.6 | Q5, Q6 | M1-D1 |
| §3.5's list of attributes and URL parameters | §3.1, §3.2 (added, none removed) | M1 plays a whole life in the browser | M1-T5a |
| §4.1 «Every user-visible string … is one row of the block below» | §4.1: the rows of both blocks together | two new strings | M1-T3 |
| §5.4 G-STR «strings.rs equals §4.1's block both ways» | §5, G-STR | the same | M1-T3 |
| [M1-D11] §5.4 G-AGE «no summary adds more than 10 × its stage's median increment», the visit its median is taken over (M0-T107's «Per-visit, to core collapse», M0-D229) | §5, G-AGE | Q7 | M1-D12 |
| [M1-D19] §0.5 [M0-D286] «w_i = A_i/(A_i + A_j), by Σ when both are 0» | away from a held core w_i = B_i/(B_i + B_j), B = A + 0.01·Σ·T_floor/μ (`FLOOR_SHARE`, the twin and the shader); by Σ when both are 0; beside a held core [M0-D296] unchanged | at the floor A is rounding alone, so noise split the cost and the GPU left G-REF's band · Q8 | M1-D19 |
| [M1-D23] §1.9.5's bands and its «Within ±10 % … the readout names both, "(close call)"» between a white dwarf and a supernova, for the panel's line at the stage iron_core; §0.5 [M0-D253]'s «the supernova stage names the ending the supernova leaves», which core_collapse now does too | §1.7 | Q11 | M1-D23 |
| [M1-D24] §1.10.3's L, the object's light with §0.5 [M0-D53]'s share of the light outside every object, for the panel's «Surface» line; [M0-D53] itself stands for everything else | §1.8 | Q12 | M1-D25 |
| [M1-D28] §5.4 G-WATCH «names … a calibration value other than the physics hash», as [M0-D90] reads it | the step may also name `m_ch_sb`, the iron hold's gate ([M0-D273]), which `floors::m_ch_sb` computes in-process from the run's physics, never read; the step still names no `calibration` (any case); scan tests/watch/check.py's EXEMPT, plant `calibration-key-in-step` | the ground the lead gave for `m_tov_sb` at M0-D90, 2026-10-23 | M1-D28 |
| [M1-D31] §5.2 G-SQUEEZE «the Massive preset's stage durations H > He > C > {Ne, O} > Si; main-sequence durations Sun-like > Massive > Giant», read since M0-T98b off the displayed stage | the durations are the sim time by the stage the age clock banks (§0.5 [M0-D228], `ObjectStage::burning`), up to the first core_collapse shown; both orders stay exact, and the display, the ladder ([M0-D227]) and `stage_durations_sb` stay as they are; plants `squeeze-label-sum`, `squeeze-label-tick` | Q13 | M1-D31 |
| [M1-D32] §5.4 G-AGE «no summary adds more than 10 × its stage's median increment» | §5, G-AGE: over 10 × is a jump only when that summary's interval adds more than 0.1 % of the age; the 10 ×, the median, the visits and [M0-D231]'s skip stay; plant `age-jump-never-visible` | Q14 | M1-D32 |
| [M1-T9] §4.2 «**Top bar** (44 px), left to right: Pause/Play · …», for the web page alone (a new first button; two rows in a narrow window), and §4.9 «Without WebGPU (Q4): …», which gains a link | §4.3 | the lead, 2026-12-26: «we can add a button to go back to the main tykungames page» | M1-T9 |
| [M1-TG1] §2.10 «at rest», for a preset's cloud given a spin | §1.9 | Q18 | M1-T13, M1-T14 |
| [M1-TG1] §2.9's terms and invariants, with them §2.12.2's ledger records (added, none removed) | §2.1 | a spin nobody counts cannot be checked | M1-T11b, M1-T12a, M1-T12b |
| [M1-TG1] §2.12.1's keys of a `preset` object, §2.12.2's keys, §3.3's headless flags and capture actions (added, none removed) | §3.4 | the same spin, in a run without a window | M1-T13, M1-T15b (the capture action) |
| [M1-TG1] §4.2's «`presets.heading` — three buttons, each with its note» and §4.6's star lines (one control and one line added) | §1.9, §1.10 | Q18, Q19 | M1-T15a, M1-T16 |
| [M1-D34] §3.6 `game-offscreen` «the same as `game` plus `--offscreen-window`», on Linux alone | on Linux it is `game` under launch.py's private Xvfb, without the flag; on Windows §3.6 stands | X11 calls a window outside the screen covered, egui then draws no frame, so /status stayed « booting »; the Xvfb already hides the window | M1-D34 |
| [M1-TG2] §4.2 «**Centre:** the world at integer scale s (§1.11), centred on `bg.space`» (the side view lies over one corner of it), §3.3's headless frames and capture actions (added, none removed) | §1.11, §3.5 | the lead's look C, «we go with c» (M1-TJ1, 2026-12-22) | M1-T19a, M1-T19b, M1-T20 |
| [M1-TG2] §1.3.2's table of passes, for a world with a hole: friction runs after P4's own work and before P5; §2.12.1's scene keys, §2.9's terms and §2.12.2's ledger records (added, none removed) | §1.12, §2.2, §3.5 | the lead's go: «then friction, its strength picked by the lead on pictures» (R25) | M1-T22a, M1-T22b, M1-T23 |
| [M1-TG2] §4.4 «Brush, Eraser, Heat and Cool», §4.2's lists of tools and of views, §4.10's keys, §1.12's tools, §1.11's views, §2.12.5's edits (added, none removed) | §1.13, §1.14, §3.5 | «then the Stir tool and the view that shows motion, if days are left» (R25) | M1-T25 to M1-T29 |

- **0.4 Corrections to M0's text** — read these where M0's file says otherwise; nothing in the code changes:
  - M0 §5.1 **G-HEAT2** still names the scope `heat-rkl2` and the plant `rkl2-s-minus-one`. In force since [M0-TJ4]: scope
    `heat_implicit`, plant `solve-two-rounds`, and the check [M0-TJ4]'s line in M0 §0.5 describes (M0-V17's O1).
  - M0 §5.2 **G-STAGES** still names the plant `no-push`. In force since [M0-T103]: plants `stage-hold-one` and
    `stage-hold-long` (M0-V17's O1).
  - M0 §6.2.4 «(the CPU f64 twin is a test oracle, never shipped)» is false: the binary carries it, behind `headless
    --cpu-reference`, and the engine calls parts of it to set itself up. What is in force is the lead's ruling, **no CPU fallback
    in the game**: a browser without WebGPU gets the «needs WebGPU» page, and no player's game ever runs on the twin
    (reports/contract_rulings.md, M0's Q4; M0-V17's O2). The ruling itself stays FROZEN.
- **0.5 Readings of mine** — each cheap to reverse, none asked: the 0.01-millisecond threshold and the « no frame » case of §1.4 ·
  the stage shown during §1.5's wait when the gas already had one · `srEnding` and `slowdown=off` in §3, which the plan's list of
  attributes did not name · that headless runs keep M0's readout (§1.5) · [M1-D1] §1.6's three quarters, and that «exploded» is the stage Supernova having been shown ·
  [M1-D23] §1.7's cut, and that the close call between a supernova and a black hole stays at the iron core: the question named the 8-Sun limit alone ·
  [M1-T9] §4.3's «an empty world leaves at once», the leave dialog's words, and that empty means no cell at or over Σ_vac and no sink. ·
  [M1-TG1] §1.9's sense of turning, and that the box stays as the player leaves it, a drop included · §1.10's mark, given at the drop and not read
  from the gas (after a collapse an unspun star's own count is as large as a spun one's, M0-R14) · §2.1's count about the world's centre, and
  that the tools' share waits for the Stir tool · §3.4's `--spin` with no value ·
  [M1-TG2] §1.11's corner, caption, fold and widening frame, and that the side view shows in all the views and draws the last step alone · that the gas's
  own pull is left out of its circular speed · §1.12's nearest pull when there are several holes, and that friction acts round every hole, spun or not ·
  §1.13's strength, sense and key · §1.14's line of sight, scale, colours and key. The lead sees each of them in M1-TV3 or M1-TV4.

## §1 Architecture & registries — what the tools do and what the readout says
Source layout, dependencies, passes, gravity and registries: M0 §1.1 to §1.8, unchanged. No clause of this section changes the
physics, a file in `assets/`, or a headless run. [M1-TG1] §1.9 alone reaches the engine, and only where a spin was asked for. [M1-TG2] §1.12
changes the gas round a black hole, once its strength is above 0, and §1.13 acts where a player stirs; §1.11 and §1.14 only draw.

### 1.1 Painting across the world's edge (M1-T1)
- **The path is cut at the edge.** While the left button is held, each frame's tool covers the part of the pointer's path that lies
  over the world. The path is M0's ([M0-D277], [M0-D293]): press point to first frame, last landed cell to this frame, last landed
  cell to release point; where the pointer was outside the world on the last frame, it starts at that outside point instead.
- **Coming in.** A press begun on the black margin and dragged in paints from the cell where the path enters. A press that left the
  world and comes back with the button still down does the same, from where it comes back in.
- **Going out.** A frame whose path leaves the world paints up to the cell where it leaves, whether the button is still down or
  came up outside.
- **Straight across.** A frame that starts and ends outside and crosses the world between paints the crossing.
- **Outside, nothing:** no edit, no share, nothing owed.
- **The margin** is the centre of the window around the world: not the bars, not the side panels, and not Glow's colour bar,
  which keeps its own press. A press begun on any of those and dragged over the world paints nothing, as today; so does any press
  while a preset is armed or the Clear dialog is open.
- **The edge** is the edge of the world as drawn. Zoomed in, it is the edge of the view.
- **Strength.** M0's shares, unchanged: the first frame that lands counts 1, each later one its own wall time × 60. A frame that
  lands after the pointer was outside is a first frame.
- **Unchanged, bit for bit:** a still press, a tap, and any stroke that never leaves the world. The Brush, the Eraser, Heat and
  Cool all follow this clause.
- `ui_tools`' case `a_still_press_is_unchanged_and_the_world_edge_still_ends_one` asserts the old rule in its last lines: they
  are re-cut to this one, its first half stays.

### 1.2 The strength of Heat and Cool (M1-T4)
- **A quarter of M0's.** A held Heat or Cool stands for ¼ of the frame's share: ε_th × `heat_factor`^(¼ × share), or
  `cool_factor`^(¼ × share), floored at T_floor. For one 1/60-s frame that is × 1.01227 or × 0.98726; for a button held t seconds
  and not moved, × 1.05^(15 t + ¼) or × 0.95^(15 t + ¼) — at 1 s, × 2.10 or × 0.457.
- **Where.** In the app, where it hands the engine an edit, after the hold's clock: a share the engine refused is owed in M0's units
  and is never quartered twice. The factor is a constant of the app. `heat_factor` and `cool_factor` keep their values in
  assets/physics.json, whose change would make the calibration stale.
- **Not touched:** the Brush, the Eraser, the engine's `Step::queue_edit`, `queue_held` and `queue_stroke`, and every headless
  `--edits` file. M0's `edits` scope keeps its figures.
- **A moving stroke** spreads the quartered share over the swept cells as [M0-D277] does.
- **What it does** — the lead saw the M1 columns, and those of a tenth and a half beside them. Figures from M0 §1.10.2's map and
  assets/calibration.json, the world paused so that nothing answers the edit. A tap is 0.3 s. The readout caps at «over 3.3 billion
  K» and stops at 10 K.

| Start | Tool | M0, tap | M0, 1 s | M1, tap | M1, 1 s | M1, 3 s |
|---|---|---|---|---|---|---|
| Fresh paint, 725 K | Heat | 2,130 K | 3.48 million K | 949 K | 1,720 K | 55,700 K |
| Fresh paint, 725 K | Cool | 234 K | 19 K | 546 K | 292 K | 49 K |
| A cell at 3,960 K | Heat | 148,000 K | over 3.3 billion K | 5,180 K | 55,200 K | 73.1 million K |
| A cell at 3,960 K | Cool | 1,280 K | 105 K | 2,980 K | 1,600 K | 267 K |
| A star's core, 1.44 million K | Heat | 94.6 million K | over 3.3 billion K | 5.01 million K | 47.9 million K | over 3.3 billion K |
| A star's core, 1.44 million K | Cool | 7,600 K | 502 K | 388,000 K | 21,400 K | 1,280 K |

### 1.3 «Surface» with no light (M1-T2)
- **The words.** Where the object's light L is not above 0, or its radius is not, the panel shows `star.surface_dark` in the place of
  `star.surface`. No number stands for a light that was not read.
- **With light**, M0 §1.10.3 as it is, its 10-K floor included: a cooling remnant reads its falling temperature down to
  «Surface: 10.0 K», and `star.surface_dark` only once it gives no light at all.
- **At the stage Black hole**, neither line, as [M0-D267] rules.
- **The words do not replace the fix.** M1-T2 first measures why a burning star's light reads 0. A case with a burning star, a
  second object and a halo must read the star's temperature, not the words.
- **If the cause is how light is shared out** (M0 §0.5 [M0-D53]: the light outside every object goes whole to the nearest one),
  M1-T2 may replace that rule with one line in §0.3, on two conditions: the shares still add up to all the light in the box, and
  an object's own light stays its own. If L then moves for a star alone in its world, that is the lead's question.

### 1.4 The age line while the age stands (M1-T3)
With r the rate of M0 §1.10.4 («1 s ≈ …»), in years per wall second:

| Case | The line |
|---|---|
| The game is paused | none, as M0 |
| The clock has no rate yet, or no frame was read in the last wall second (a resume, a stall) | none |
| r under 0.01 milliseconds (3.169 × 10⁻¹³ years) | `star.rate_still` |
| Any other r | `star.rate`, as M0 |

- `star.age` above it is unchanged, and so is the clock: a stage with a set length stops the age at that length on purpose.
- The rule reads the rate, not the stage. It is meant for the iron core and the supernova, whose length is used up long before
  the stage ends.

### 1.5 What just-painted gas is called (M1-T8)
- **The wait.** [M1-D22] While the tracker shows `failed_star` but the gas has not yet read it, frame after frame, for 10 t.u. (M0
  §1.9.5's own minimum), the panel shows the furthest of cloud, collapsing and protostar this object has read, and «Gas cloud»
  (`stage.cloud`) if none. From 10 t.u. on it shows «Failed star: too light to ignite», for as long as the tracker shows that stage.
- **The count** [M1-D22] runs in sim time on what the gas reads each frame, not on the stage shown, which never steps back: from the
  third `failed_star` result in a row, starting over once another stage has read three in a row. So gas that spreads is a «Gas
  cloud» until it is at rest (Q9). It does not move while the game is paused.
- **A protostar** [M1-D22] is named only after a collapse: until the gas has read collapsing three frames in a row, a shown protostar
  reads «Gas cloud», its age a cloud's. A stroke's first results can read protostar by chance: `failed_star`'s row needs some light.
- **The age** during the wait is banked on the stage the panel shows. The 1 × 10⁸ years per t.u. start with the name. So a new
  stroke is under 2 million years old when it is first called a failed star (a cloud and a collapse, 1 million each at most).
- **Unchanged:** `star.fate`, which still says «failed star (too light to ignite)» from the start, and `star.ending` with its own hold
  counted from the first frame the tracker shows `failed_star`. A failed star already named keeps its name when more gas is painted on.
- **Where.** In the app's readout alone (crates/sr-app/src/ui/right.rs). The tracker, M0 §1.9.3's rows, the slow-down's observers,
  `summary.json` and the calibration keep reading `failed_star` as M0 does, so no ⏱ scope can move.

### 1.6 «Mass» once a star has exploded, and the select hint (M1-D1)
- **The mass.** From the first frame an object shows Supernova, and for as long as it then shows core collapse, Supernova, Neutron star
  or Black hole, `star.mass` reads M − M_unb (M0 §1.9.2's own two quantities): what the star holds. Before that, and for a star
  that collapsed with no supernova, it reads M as M0 does.
- **The share** is that same mass over the most M the id has held ([M0-D268]'s peak, unchanged).
- **It falls once, at the explosion**, in the read where the name becomes Supernova: the gas is counted as leaving from then on.
- **The hint.** `star.select_hint` counts the objects with M_unb under three quarters of M. The others are gas on its way out; a right
  click still selects them, and they read all of their own M.
- **Unchanged:** the fate, the ending, the Supergiant names, the age and which object is the default all read M. An object's light stays
  its own (§1.3), so the neutron star still reads «Surface: no light» while the thrown-off gas is an object.
- **Where.** In the app's readout alone (crates/sr-app/src/ui/right.rs); the tracker, `summary.json` and the calibration keep M, so no
  ⏱ scope can move.

### 1.7 «Fate» from the iron core on (M1-D23)
- **At the stage iron_core**, a star M0 §1.9.5 reads as a white dwarf, or as the close call between a white dwarf and a supernova,
  names one fate from its mass M now: `fate.supernova` from √(m_ch_sb · m_up_sb) up, `fate.white_dwarf` below.
- **Why not m_up_sb:** it is the mass of a cloud, and a star that explodes has lost about a third of its own by its iron core. The cut is midway, as
  a ratio, between the heaviest white dwarf and the lightest cloud that explodes; both come from calibration, so it follows them.
- **At core_collapse** the line reads as at the supernova ([M0-D253]): the mass at core collapse, never a white dwarf or a failed star.
- **Unchanged:** every stage before the iron core; a heavier star's fate, its close call to a black hole included; the engine's `ending`,
  `predicted_ending` in `summary.json` and the calibration. It is the panel's line alone (`Predictor::shown_readout`), so no ⏱ scope can move.

### 1.8 «Surface» is measured at the star (M1-D24, built by M1-D25)
- **The light it reads.** `star.surface` reads the object's outflow: the heat flowing out through the outer sides of its member blocks, less what flows in,
  from the engine's own heat flux F (M0 §2.2's `side.flux`) at the frame's last step. Each block reports the net flux through its four sides, a side's
  flux the mean of F in the cells on its two sides, so the sides two member blocks share cancel and the object's outflow is its blocks' sum.
- **The rest is M0 §1.10.3 as it is:** the same radius, the same scale (5,772 K at `t_eff_sun_sb`, not recalibrated), the 10-K floor.
- **No outflow:** where it is not above 0, §1.3's words. So a cold cloud that takes in more light than it gives reads «Surface: no light».
- **A frame in which no step ended** keeps the outflow the object had, as its powers do.
- **After an explosion** the neutron star reads its own outflow, whatever object the thrown-off gas is; this replaces §1.6's last words on it.
- **Why:** a settled star's thin halo fills the world, so its light leaves at the world's border, 400 cells away, where nothing tells whose it is.
- **Unchanged:** the object's L, its shares ([M0-D53]) and all that reads them: the stages, ignition, the age, `summary.json`, the calibration.

### 1.9 Spin given at the drop (M1-T13 the cloud, M1-T14 the drop in a running game, M1-T15a the box)
- **What it is.** The preset's cloud turns as one piece about its own centre, at Ω = √(β π² G Σc / (2a)), Σc and a the cloud's (M0 §2.10). β is the
  share of gravity's pull the turning holds up, the same at every radius (SM-E6's disk). A cell gets the momentum Σ Ω × r, r from the cloud's
  centre to the cell's, and its energy gains ½ Σ Ω² r². Mass, heat and composition are the still cloud's.
- **One strength:** β = 0.01, the constant `SPIN_SHARE` of crates/sr-engine/src/scene.rs. Never a key of assets/physics.json: a new key there changes
  the physics hash, the engine then refuses to start, and recalibrating takes hours.
- **Sense:** clockwise on the screen, as in the picture the lead chose (reports/hole_look.md, look C).
- **Without a spin, M0 bit for bit:** the loaded cloud, the dropped cloud, `calibrate`, `bench` and every file of scenes/.
- **The drop in a running game.** The gas lands with its own velocity: a cell's mass, momentum and energy are sums, as `Scene::planes` adds objects that
  overlap. `energy.tools.preset` books all the energy the drop brought, the turning's included. `Edit::drop_preset` stays as it is, without a
  spin; `Edit::drop_preset_spinning` takes β.
- **The box.** Between `presets.heading` and the three buttons, a tick box «Make it spin» (key `presets.spin`), and under it, in the notes' size and colour,
  «Turns slowly · its ending may change» (key `presets.spin_note`). Off when the game starts. A drop, Esc and Clear leave it as it is. It is read
  at the click that drops the star; the outline under the cursor does not change.
- **What came of it so far:** the Giant ends as a black hole with gas turning round it, the Massive had no neutron star when its run was cut
  (reports/spin_disk.md, milestones/m0/reports/rotation_jets.md). No ending is promised for a spun star.

### 1.10 The «Fate» of a star dropped with a spin (M1-T16)
- Right under `star.fate`, a marked star reads «Spinning: the ending may differ» (key `star.spin`). Never under `star.ending`, never for a star
  without the mark. `star.fate` itself is M0's.
- **The mark.** In the first frame read after a drop with a spin lands, every object whose centre lies within the cloud's radius of the drop's cell is
  marked. The mark goes with the object's id, which the piece holding the centre keeps (M0 §0.5 [M0-D97]); a piece that leaves with a
  new id has none. Clear forgets every mark.
- **Where.** In the app's readout alone (crates/sr-app/src/ui/right.rs): no observer and no `summary.json` reads it, so no ⏱ scope can move.

### 1.11 The side view of a black hole (M1-T18 the light's paths, M1-T19a the drawing, M1-T19b its bleed, M1-T20 its place in the window)
- **What it is.** Look C: the world as it is today, and over one corner of it a small picture of the heaviest hole, seen from the side with the light bent
  round it. It is there whenever the last summary holds a hole, in every view.
- **The eye** stands far off, 75° from straight above, over the world's bottom edge. Gas that moves down the screen comes toward it.
- **The frame.** 50 cells across, the hole in its middle, drawn 320 × 190 points at the screen's own pixels, 4 samples a pixel. For a hole over 10,000 sb it is
  50 × m / 10,000 cells across, so the black disc never fills it.
- **How large the hole is drawn.** M_d = 1.5 × m / 7,000 cells stands for GM/c²: a radius 2 M_d of 3 cells at 7,000 sb, about 35,000 times 2Gm/c_sb²,
  whatever the mass. This is the one free number, and it is drawing.
- **The path of light** (Schwarzschild; sources in reports/hole_look.md). u = M_d / r, ψ the angle swept from the eye's direction, b the ray's distance from the
  hole in the picture: u″ + u = 3u², u(0) = 0, u′(0) = M_d / b. u ≥ ½ is inside the hole, u ≤ 0 has left for good.
- **The table.** u over 1,536 values of b / M_d, 0.05 to 60 spaced as tasks/M1-R2_probe/build_tables.py's `b_of`, and 512 of ψ, 0 to 3π, by one RK4 step an entry.
  Between entries bilinear; the nearest entry where one of the four has left or is inside. Past 60 M_d, u = (M_d / b) sin ψ + (M_d / b)² (1 − cos ψ)². One table for
  every mass, made once at the start, on the CPU.
- **What a point shows.** (X, Y) in cells from the hole, Y up, b = √(X² + Y²), θ = 75°, o = (0, −sin θ, cos θ), n = (X, Y cos θ, Y sin θ) / b. The ray meets the
  sheet at ψ_k = atan2(cos θ, −Y sin θ / b) + kπ, k = 0, 1, 2, ψ_k ≤ 3π, at r_k (cos ψ_k · o + sin ψ_k · n) from the hole. A meeting off the world, or with gas
  under Σ_vac, shows nothing and the ray goes on. A ray that meets nothing is `bg.space`; one that falls in having met nothing is black.
- **The shift.** g = s √(1 − β²) / (1 − β b_z s / r), s = √(1 − 2M_d / r), b_z = −X sin θ, β = f √(M_d / (r − 2M_d)) kept within ±0.99. f is the gas's speed round
  the hole, anticlockwise on the screen positive, over the circular speed about the hole alone, √(m r² / (r² + r_acc²)^{3/2}), kept within ±1.2.
- **The colour.** T′ = max(g · T_K, 10 K). With Glow's own blackbody colour B, brightness b, emissivity ε and haze H (M0 §1.11, S the player's setting) and l = b(T′) · ε:
  the first gas met gives lin(B l + H (1 − l)) × (1 + l (0.75 g⁴ − 1)); each gas behind it adds lin(B) · l · 0.75 g⁴, times the (1 − ε) of all in front. Then Glow's bleed,
  its passes and constants, on the picture brought down to one texel a cell.
- **The state drawn** is the last step's, never slow motion's blend: a shader may bind 8 storage buffers, and the state before would take three more.
- **Earned, at the drawn size:** the light's paths, the black disc, which gas is seen and where, its reddening, and the gas's own temperature, density and
  sense of turning. **Drawing:** the hole's size, the eye's place, the gas's speed (its share of the circular speed, put on the drawn hole), the 0.75, Glow's colours,
  a sheet with no thickness. No colour is added: with no gas it is a black disc on the sky's colour. Until §1.12 is on, the disk's light is the heat of gas falling in.
- **Its place.** The lower right corner of the part of the world that shows, 8 points in, a 1-px `border.panel` line round it, the caption on a `bg.panel` strip
  above it. When the hole itself would lie under it, the upper left corner. It never covers the legend.
- **The caption** (key `side.caption`): «Side view · hole drawn 35,000× its size».
- **A click on it** folds it to its caption, a click on the caption opens it. A press on either is its own: no tool, no drop, no selection, no inspector. It stays as the
  player left it until the game closes.

### 1.12 The friction of gas round a black hole (M1-T21 the twin, M1-T22a the GPU, M1-T22b the scene key, M1-T24 its strength)
- **The law.** The α law of Shakura and Sunyaev (1973): ν = α c² / Ω. c² is P4's own squared wave speed; Ω² = m / (d² + r_acc²)^{3/2} about the hole whose pull on the cell is
  the strongest, d the cell's distance to it. ν never passes 0.2 / Δt, the explicit scheme's limit, so friction never shortens a step.
- **The stress.** τ_xx = Σν(∂_x u − ∂_y v) = −τ_yy, τ_xy = Σν(∂_y u + ∂_x v), taken on the faces: Σ the harmonic mean of the two cells, ν their mean, the slope along the
  face the mean of the two cells' central differences, 0 where one of the four cells it needs carries none. The scheme is tasks/M1-R1a_probe/friction_probe.wgsl's.
- **What it does.** The faces' stress moves momentum, its work τ·u moves energy. Mass and composition do not move, both sums are kept, and the motion lost
  stays in the cell as heat, which P5 then carries off as light. That heat is what the disk earns its glow with.
- **Where.** On a face whose two cells both lie within 64 cells of a hole, both at or over Σ_vac, neither held. Any other face carries nothing.
- **When.** After P4's commit, on the gas it left, before P5. With no hole, no pass runs and the state is today's bit for bit; likewise at α = 0.
- **Its strength:** α is the constant `FRICTION_ALPHA` of crates/sr-engine/src/step/friction.rs, 0 until the lead picks it on pictures (M1-T24), 0 among the choices. Never a key of
  assets/physics.json, for §1.9's reason.
- **Below α 0.01 it cannot be told** from the grid's own smearing (reports/spin_disk.md), which no reference grades. No clause promises how fast a disk drains.

### 1.13 The Stir tool (M1-T25 the count, M1-T26 the engine, M1-T27 the button)
- **What it does.** While it is held, the gas in the brush's disk is turned about the cursor, clockwise as §1.9's stars. A frame's share s (M0 §1.12's, a moving stroke spread as
  the Brush's) adds to a cell at d from the cursor's cell, |d| ≤ R, the velocity s · `STIR_SPEED` / 60 · (−d_y, d_x) / R. `STIR_SPEED` = 2: held still for a second, it leaves the
  disk's rim 2 cells a unit of time faster, about the edge speed of a star dropped with a spin.
- **What it leaves:** mass, heat and composition. The cell's energy gains the motion's own, booked `energy.tools.stirred`. Gas under Σ_vac and held cells are not touched.
- **The button:** `tools.stir`, «Stir», the fifth tool, key S. The element list does not matter to it.

### 1.14 The view that shows motion (M1-T28 the drawing, M1-T29 the button)
- **What it shows.** The gas's speed along one line of sight, the side view's own: from the world's bottom edge, up the screen. Gas that moves down the screen comes toward the
  eye and is blue; gas that moves up is red. A star that turns is blue on one side and red on the other.
- **The colour.** k = min(asinh(|v_y| / 0.5) / asinh(100), 1), so 50 cells a unit of time and more is full. The cell is `#1B2233` · (1 − k) + C · k in linear RGB, C `#5B8CFF` down and
  `#FF6B5B` up, times Element's own dimming by Σ (M0 §1.11). A cell under Σ_vac is black.
- **The button:** `views.motion`, «Motion», the fifth view, key M ([M1-TB3]: F5 reloads the browser's page), with no control of its own, as Element. Its legend: the title `legend.motion`, «Motion · blue comes down, red goes
  up», and the scale from 50 up through 0 to 50 down, with no mark for the cursor.
- **It is drawing alone:** no step, no summary and no observer reads it.

## §2 Data model
- Phase 1 changes nothing in M0 §2: no channel, constant, preset, file format or saved data. [M1-R3] One key is added under `assets/`: `calibration.json`'s `render_reserve_ms` (1.267), a measured time and no physics, outside the physics hash; `git diff 5cd09d97 HEAD -- assets/` shows that key alone.
- [M1-TG1] Phase 2 adds §2.1's count to the ledger and nothing else: no channel, no file under `assets/`, no saved data.
- **The physics hash** (M0 §2.11), stated because M0 does not say it: the hash is taken over numbers as Rust's serde_json reads
  them, and it reads `He_burn`'s `q_ratio` one unit in the last place high. A hash computed outside Rust must read them the same
  way or it will not match a correct file (M0-V17's O3).

### 2.1 The count of turning motion (M1-T11b, M1-T12a, M1-T12b)
- **The quantity:** L = Σ m (x·v_y − y·v_x), x and y measured from the world's centre (W / 2, H / 2), x to the right and y down, so a positive L turns
  clockwise on the screen. In f64 on the CPU, cumulative since the ledger started, as M0 §2.9's terms.

| Term | What it holds | Read from | Block |
|---|---|---|---|
| `grid` | the gas | each summary block's own turning about its centre, a new f32 in the block's pad word (word 47 of 48), plus the block's centre × its momentum, in f64 | M1-T11b |
| `sinks` | the holes on their paths, Σ r × M v | the summary's sinks | M1-T11b |
| `escaped` | what crossed the world's edge, bounce's walls' push, and what the vacuum reset removed | `escaped.mom_*` at its boundary face's centre, `vacuum_reset.mom_*` at its cell's | M1-T11b |
| `held` | what the hold took | `held.mom_*` and `held.spared.mom_*` at their cell's centre | M1-T11b |
| `swallowed` | what a hole took and its path does not show: (cell − hole) × the momentum taken, when it forms and when it feeds; and what is lost when two holes become one | a new booked term, `angular.swallowed`, one slot a cell, written by P3 alone and appended last to `TERMS` | M1-T12a (the twin), M1-T12b (the GPU, `TERMS`) |

- **Invariant:** grid + sinks + escaped + held + swallowed. `summary.json`'s ledger records carry the terms and the invariant as `angular`, beside
  `momentum`. A record or a snapshot written before reads 0 for each term it lacks.
- [M1-TB2] **Until M1-T12b**, in Phase 3, `swallowed` reads 0: the invariant holds in a world without a hole, and jumps when one forms, feeds or merges.
- **It is not constant by construction.** The flow keeps momentum exactly, turning only as well as the grid allows (M0-R14's S6): what the
  invariant moves by is the scheme's own torque. §5's G-TURN bounds it.
- **Not counted yet:** the turning the tools bring or take (a drop with a spin in a running game, the Eraser, Clear). The Stir tool's block books it. M0's
  ledger leaves out the Eraser's momentum too. A headless preset spins before its ledger starts, so its count is whole.
- **Cost:** nothing in a step without a hole. The block's sum is made once a frame, outside `step_ms_mean`.

### 2.2 What friction heats, and what the tools bring (M1-T23, M1-T25)
- **`friction.heat`** (M1-T23): the heat §1.12's pass leaves in each cell, its energy's change less its motion's, booked by that pass alone and appended last to `TERMS`. Its sum
  is the motion friction took. `summary.json`'s ledger records carry it as `energy.friction_heat`, cumulative as M0 §2.9's terms. It is a reading, never part of the energy
  invariant: the energy stayed in the gas.
- **`tools.mom_x`, `tools.mom_y`** (M1-T25): the momentum every edit brings to a cell or takes from it, the cell's after less its before, for each tool, a drop and the
  Eraser. With `energy.tools.stirred` (§1.13, 0 until M1-T26) they are appended after it, in one booking buffer of P0's.
- **`angular.tools`** (M1-T25) is their Σ r × p, and §2.1's invariant takes it off: grid + sinks + escaped + held + swallowed − tools. M0's `momentum` invariant stays as it is. Clear needs
  none: it restarts the ledger.
- A record or a snapshot written before reads 0 for each term it lacks.

## §3 The engine's interfaces — the web page
### 3.1 Page attributes (M1-T5a)
On `document.body.dataset`, beside M0 §3.5's `srState`, `srAdapter`, `srWorld`, `srError` and `srErrorDetail`:

| Attribute | Value | Read from |
|---|---|---|
| `srStep` | steps submitted since the page opened, a whole number | the figure the desktop's `/status` gives as `step` |
| `srTime` | sim time in t.u., 3 decimals | the same, `sim_time` |
| `srFps` | frames a second, a whole number | the status bar's |
| `srStage` | the id (M0 §1.9.3) of the stage the Star panel names, §1.5's wait included; empty with no object | the selected star (M0 §1.9.6) |
| `srEnding` | `failed_star`, `white_dwarf`, `neutron_star` or `black_hole` once the panel shows `star.ending`; empty before | the same star |
| [M1-T9] `srHome` | the place of §4.3's button, "x y w h" in CSS px, as `srWorld` | the drawn bar |
| [M1-T9] `srLeave`, `srStay` | the places of the leave dialog's yes and no; absent while it is shut | the drawn dialog |

- The five from `srStep` to `srEnding` are absent until `srState` is `"ready"`. `srStage` and `srEnding` are written on the frame
  they change, `srStep`, `srTime` and `srFps` once a wall second. [M1-T9] `srHome`, `srLeave` and `srStay` do not wait for
  "ready": each is written from the first frame that draws its button, and again when the button moves.
- They only report. The app never reads them back, and no text of the page shows them.

### 3.2 URL parameter (M1-T5a)
- `slowdown=off` clears «Slow down for big events» before anything runs, through the checkbox's own command. Any other value is an
  error naming the parameter, as M0's are. Without it the page keeps M0's default, on.
- Why: the slow-down is on by default and leaves the speed at ×1 or ×0.1 after each event until a player presses +, so a life
  nobody watches would crawl from its first light on.
- [M1-TG1] `spin=on` (built by M1-T15c) ticks §1.9's box before `preset` drops anything. Any other value is an error naming the parameter.

### 3.3 `web/life.mjs` (M1-T5b)
- **Call:** `node web/life.mjs --preset <sun|massive|giant> [--minutes <n>, default 60] [--base <url>, default
  http://127.0.0.1:47840] [--log <file>]`. It opens `/?preset=<p>&rung=0&slowdown=off` in the box's Chrome with M0 §6.2.3's flags,
  and never starts or stops the server.
- **First lines:** Chrome's version, both adapters as web/smoke.mjs prints them (`SR-ADAPTER`, `SR-CHROME-ADAPTER`), and
  `visible <yes|no>`, from the page's own `document.visibilityState`.
- **Then one line every 5 s**, on screen and in the log: `life <wall seconds> step=<srStep> time=<srTime> fps=<srFps>
  stage=<srStage> ending=<srEnding, or -> visible=<yes|no>`.
- **It stops** at the first of: an ending, `--minutes`, an `srState` of `"error"`, or `srStep` not rising for 60 s.
- **Verdict:** `ending <id> after <wall time>` then `=== GO ===` only when an ending was read; else `=== NO-GO: <reason> ===`, one
  of `no ending in <n> min`, `the step stands at <n>`, or the page's error.

### 3.4 Spin in scene files, headless runs and captures (M1-T13; the capture action M1-T15b)
- **Scene file:** a `preset` object takes `"spin": β`, a number from 0 to 1, 0 when absent. Anything else is refused by its path (exit 4).
- **`headless --spin`**, with no value: `--scene preset:<name>`'s cloud gets `SPIN_SHARE`. With a scene file, or with `--load-dump`, it is refused (exit 4):
  the file has its own key, the dump its own motion.
- **`summary.json`** carries `"spin": <β>` beside `scene` when β is above 0, and no such key otherwise.
- **Capture action** `{"spin": true|false}` sets the box, as a click does.

### 3.5 Phase 3's additions (each by the block named)
- **Frames** (M1-T19b): with `--frames-every`, a state that holds a hole also writes `frames/h_<step>.png`, §1.11's side view at 640 × 380 pixels, whatever `--view` says.
- **Scene file** (M1-T22b): a top-level `"friction": α`, a number from 0 to 1, in the place of `FRICTION_ALPHA`. Anything else is refused by its path (exit 4). `summary.json` carries
  `"friction": <α>` when the scene gave one, and no such key otherwise. [M1-TB3] It stands with `--load-dump`, a dump keeping no strength of its own; `--cpu-reference` refuses one above 0
  by its path (exit 4), the twin's step having no friction.
- **Edits file** (M1-T26): the kind `stir`, with M0 §2.12.5's keys and no species.
- **Capture actions:** `{"side_view": true|false}` opens or folds the side view (M1-T20); `tool` takes `stir` (M1-T27) and `view` takes `motion` (M1-T29).
- **`--view motion`** (M1-T28).

## §4 UI — exact English strings
### 4.1 The string table, M1's rows
The app's table is M0 §4.1's block plus this one. A key in both blocks takes this block's text; there is none today. Characters as
M0 §4.1 lists them.
```strings
star.spin = "Spinning: the ending may differ"
star.surface_dark = "Surface: no light"
star.rate_still = "Age stands still until the next stage"
web.all_games = "All the games"
home.confirm = "Leave the game? Everything in the world will be lost."
home.yes = "Leave"
presets.spin = "Make it spin"
presets.spin_note = "Turns slowly · its ending may change"
```
[M1-TG2] Four rows more, each written here and in strings.rs by the block that shows it, since G-STR compares the two both ways: `side.caption` (M1-T20), `tools.stir` (M1-T27),
`views.motion` and `legend.motion` (M1-T29), with the words of §1.11, §1.13 and §1.14.

### 4.2 The Star panel's lines
Order and layout as M0 §4.6. `star.surface_dark` takes `star.surface`'s place and `star.rate_still` takes `star.rate`'s, so no line
moves when the words change. Both fit on one line: at 14 px in the app's own font they
take 218 and 101 px of the panel's 284 (M1-TC, 2026-12-22, from the font file, not in the window). No colour, size or token is new.

### 4.3 The way back to Tykun Games (M1-T9)
- **On the web only**, the top bar opens with `web.all_games`, ahead of Pause/Play and its own separator. The window's bar is M0
  §4.2's, unchanged.
- A click leaves for `/` of the address that serves the game, in the same tab — never a path relative to the game's folder.
- Over a world that holds matter a dialog opens first, modal as Clear's: `home.confirm`, then `home.yes` and `world.clear_no`.
  Its no keeps the world; its yes leaves. An empty world is left at once, with no dialog. Empty: the last frame read back holds
  no cell at or over Σ_vac and no sink, or a Clear was asked since.
- **A window narrower than the web bar** shows it in two rows, the panel 68 px high instead of 44: `web.all_games` to the
  speed readout, then the slow-down, the edge and Clear. Whole down to 1024 px (Q17). The window's bar never wraps.
- The page without WebGPU (M0 §4.9) shows `web.all_games` as a plain link to `/`, under its two paragraphs.
- The page inside another site's frame: `/` opens inside the frame. Nothing is built for it.

## §5 Non-regression guarantees
M0 §5 stands, read with §0.4. Each row below is added or replaced by M1. A plant's name is a proposal its block may change; the
row is frozen once its plant has been seen red.

| Guarantee | Says | Scope | Plants | Block |
|---|---|---|---|---|
| G-EDGE | A press from the margin paints from the cell it enters at; a stroke past the edge paints to the edge; a press from a side panel or a bar paints nothing (§1.1) | `ui_tools` | `tools-edge-in`, `tools-edge-out` | M1-T1 |
| G-SURFACE | A burning star with a halo and a second object reads its temperature; no light reads the words; a dim remnant reads its number (§1.3) | `objects` or `ui_star`, where the fix is | one, named by its block | M1-T2 |
| G-STILL | §1.4's table, all four cases side by side | `ui_star` | `star-rate-still-as-zero` | M1-T3 |
| G-STR (replaces M0's) | crates/sr-app/src/strings.rs equals M0 §4.1's block with M1 §4.1's laid over it, both ways, byte for byte; web/index.html as M0 | `strings` | M0's `string-typo` | M1-T3 |
| G-NAME | A light stroke reads «Gas cloud» at 9 t.u. and «Failed star» at 11, its age under 2 million years at the change; its fate and its ending as M0 (§1.5). [M1-D22] So does one whose first results read protostar or failed star by chance and that then spreads, the 10 t.u. counted from when it is still | `ui_star` | `star-failed-at-once`, `star-protostar-unfallen`, `star-spreading-named` | M1-T8, M1-D22 |
| G-HELD | [M1-D1] After a blast the gas's split into its own object moves «Mass» by under 5 % and brings no hint; before a blast M is whole; two real stars that drift apart read as two (§1.6) | `ui_star` | `star-escaping-counted`, `star-hint-for-escaping` | M1-D1 |
| G-FATE | [M1-D23] A star that explodes names the supernova alone at its iron core and its core collapse, even lighter than M_up's close call; a light star's iron core names its white dwarf; the stages before read as M0 (§1.7) | `ending`, `ui_star` | `ending-iron-close-call`, `ending-collapse-names-mass`, `star-iron-close-call` | M1-D23 |
| G-OUTFLOW | [M1-D24] A second object in the world, or the light leaving at its border, does not move a star's «Surface»; the object's L is as M0 (§1.8) | `observe_run`, `ui_star` | `outflow-own-cell`, `star-surface-from-light`, `star-held-push-read` | M1-D25 |
| G-HEATCOOL | 1 s of Heat multiplies ε_th by 1.05^15.25 and of Cool by 0.95^15.25, alike at 30, 60 and 390 frames a second; the Brush as M0 (§1.2) | `ui_tools` | `tools-heat-full-strength` | M1-T4 |
| G-LIFE | `/?preset=sun&rung=0&slowdown=off` reaches `srStage` `main_sequence` within 120 s with `srStep` rising (§3.1, §3.2) | `web`, case `life-start` | `web-stage-unreported` | M1-T5a |
| G-HOME | [M1-T9] The web bar opens with «All the games», whole at 1024 px; a click over a star asks, Cancel keeps the star, «Leave» lands on `/` from a page served under /sandbox-reactions/v1/; an empty world leaves at once; the no-WebGPU link lands there too; the window's bar is unchanged (§4.3) | `ui_topbar`, `web` | `topbar-home-on-desktop`, `web-home-relative` | M1-T9 |
| G-AGE (adds to M0's) | [M1-D11] A visit of a stage goes on across a pause: the clock banks other stages, the age does not grow at all, and the clock comes back to that stage on the same object. An interval that adds any age ends the visit, as before. The 10 ×, the ticks graded and [M0-D231]'s skip are M0's. [M1-D32] A summary over 10 × is a jump only when its interval adds more than 0.1 % of the age at its end; one that adds less is printed with its step, ratio and share | `age` | `age-pause-cuts-visit`, `age-jump-never-visible` | M1-D12, M1-D32 |
| G-TURN | [M1-TG1] A cloud turning at β 0.2, with no collapse, keeps §2.1's invariant within 0.5 % of the turning it started with over 500 steps, in a world it stays inside and in one whose edge it leaves by; P3 alone keeps it to 10⁻⁶ of the turning it took, on the twin and on the GPU, when a hole feeds, forms and merges. 0.5 %: *UNVERIFIED*, from M0-R14's 0.4 % over 2,633 steps at β 0.2; a tree that misses it is a question to the lead, never a wider number (R13) | `ledger`, `sink` | `ledger-turn-no-escaped`, `sink-turn-twin-unbooked`, `sink-turn-unbooked` | M1-T11b, M1-T12a, M1-T12b |
| G-SPIN | [M1-TG1] The turning given is (2/5) M a² Ω within 0.5 % (the exact disk's, SM-E6); at β 1, Ω² r balances the grid's own gravity within 2 % from r = 5 cells to a − 5 (G-GRAV1's band); the cloud dropped in a running game is the loaded one; without a spin both are M0's bit for bit (§1.9) | `preset_cloud`, `scene`, `edits` | `preset-spin-double`, `scene-spin-ignored`, `edit-spin-lost` | M1-T13, M1-T14 |
| G-TICK | [M1-TG1] The box is off when the game starts and stays as left through a drop, Esc and Clear; a star dropped with it off is M0's (§1.9); a capture's `spin` sets it; the page's `spin=on` ticks it, and `spin=yes` is refused by name (§3.2, §3.4) | `ui_presets`, `capture`, `web` | `preset-spin-on-at-start`, `capture-spin-ignored`, `web-spin-ignored` | M1-T15a, M1-T15b, M1-T15c |
| G-WARN | [M1-TG1] A marked star reads the warning right under «Fate» and not under «Ending»; an unmarked star, a piece that split off and a star dropped after Clear never do (§1.10) | `ui_star` | `star-spin-on-all`, `star-spin-kept-at-clear` | M1-T16 |
| G-LENS | [M1-TG2] The paths, on the twin: a ray falls in under b = 3√3 M_d and not over it, within 0.01 M_d; at 100 M_d it bends by 4/100 + 15π/(4 × 100²) rad within 0.5 %; a ring seen from above at 6, 10 and 20 M_d shows at its radius + M_d within 0.1 M_d; with no hole r = b / sin ψ; gas on a circular orbit seen from above has g = √(1 − 3M_d / r). The picture, on the GPU: each pixel is the twin's within 2 levels of 255 but on the edges of what it meets; the black disc's radius is 3√3 M_d within a pixel; the side that comes toward the eye is the brighter, and it swaps when the turn does; no gas adds no colour. [M1-TB3] Those lines are read before the bleed; the bleed is Glow's own at one texel a cell, within 1 level of its CPU model, and adds nothing where no part is bright enough for Glow (§1.11) | `lens_path`, `lens` | `lens-half-bend`, `lens-doppler-sign`, `lens-bleed-narrow` | M1-T18, M1-T19a, M1-T19b |
| G-SIDE | [M1-TG2] The side view is there with a hole and never without; it leaves the corner the hole is under; a press on it or on its caption paints, drops, selects and inspects nothing, and one beside it does as before; it folds and opens and stays so (§1.11) | `ui_side` | `side-press-paints`, `side-without-hole` | M1-T20 |
| G-FRICTION | [M1-TG2] On the twin, gas of even Σν on circular orbits, from 6 cells out: the push is −¾ Σν √m r^{−5/2} a unit area and the heat 9/4 Σν Ω², within 1 %. Across a radius R of 20 to 30 cells of Lynden-Bell and Pringle's ring (1974; r₀ 25, τ 0.1, as Speith and Kley write it), the turning passed on is 3π Σν √(mR) within 1 %. Gas turning as one piece feels nothing; momentum and energy sums are kept to 10⁻¹²; past 64 cells, beside vacuum and beside a held cell, nothing. The GPU gives the twin's change within 10⁻³ of its largest (*UNVERIFIED*: a miss is a question to the lead, never a wider number, R13); with no hole, or at α 0, 200 steps are today's bit for bit; a step the latch stopped applies nothing; a scene's `friction` stands in the constant's place, and a bad one is refused by its path (§1.12, §3.5) | `friction_law`, `friction`, `scene` | `friction-shear-half`, `friction-gate-open`, `friction-left-open`, `scene-friction-ignored` | M1-T21, M1-T22a, M1-T22b |
| G-FRICHEAT | [M1-TG2] The booked `friction.heat` is the motion the pass took within 10⁻³, positive in sum, and 0 with no hole; the energy invariant does not move with it (§2.2) | `friction`, `ledger` | `friction-heat-unbooked` | M1-T23 |
| G-STIR | [M1-TG2] A still Stir of one second gives the rim `STIR_SPEED` within 1 % and the disk ½ Σ (πR⁴) `STIR_SPEED` / R of turning, clockwise; mass, heat and composition stay; `angular.tools` takes a stir, a drop with a spin and the Eraser out of the invariant to 10⁻⁶ of what they brought (§1.13, §2.2) | `edits`, `ledger`, `ui_tools` | `stir-turns-back`, `ledger-tools-turn-unbooked`, `tools-stir-quartered` | M1-T25, M1-T26, M1-T27 |
| G-MOTION | [M1-TG2] Gas that moves down is blue, up red, still gas neither; a cloud that turns clockwise is blue on its right; the four older views are bit for bit theirs (§1.14) | `views`, `ui_display`, `ui_legend` | `views-motion-swapped`, `legend-motion-reversed` | M1-T28, M1-T29 |
