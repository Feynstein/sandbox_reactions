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

- **0.3 Passages of M0's contract replaced** (PLAYBOOK §9 — passage · what replaces it · why · built by):

| M0 passage | Replaced by | Why | Built by |
|---|---|---|---|
| §0.5 [M0-D277] «the pointer leaving the world, ends the press», [M0-D293] «the pointer leaving the world still ends the press, and a press begun outside the world, or come back into it, starts at its own cell» | §1.1 | the lead at M0-TW, 2026-12-21: «M1 makes it paint (Recommended)», «Send to M1 (Recommended)» | M1-T1 |
| §1.12 «Heat / Cool: multiplies ε_th by `heat_factor` / `cool_factor`» as [M0-D262] reads it, for a tool held in the app only | §1.2 | Q3 | M1-T4 |
| §1.10.3 «under 10 K 10 K», for an object with no light or no radius; §4.6 `star.surface` in that case | §1.3 | Q1 | M1-T2 |
| §4.6 «`star.rate` (hidden while paused)» | §1.4 | Q2 | M1-T3 |
| §4.6 «the stage label» and §1.10.4 «remnant stages add 1 × 10⁸ years per t.u.», for a failed star's first 10 t.u. in the app | §1.5 | Q4 | M1-T8 |
| §3.5's list of attributes and URL parameters | §3.1, §3.2 (added, none removed) | M1 plays a whole life in the browser | M1-T5a |
| §4.1 «Every user-visible string … is one row of the block below» | §4.1: the rows of both blocks together | two new strings | M1-T3 |
| §5.4 G-STR «strings.rs equals §4.1's block both ways» | §5, G-STR | the same | M1-T3 |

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
  attributes did not name · that headless runs keep M0's readout (§1.5).

## §1 Architecture & registries — what the tools do and what the readout says
Source layout, dependencies, passes, gravity and registries: M0 §1.1 to §1.8, unchanged. No clause of this section changes the
physics, a file in `assets/`, or a headless run.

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
- **The wait.** While the tracker has shown `failed_star` for less than 10 t.u. without a break (M0 §1.9.5's own minimum), the panel
  shows the last of cloud, collapsing and protostar that this object showed, and «Gas cloud» (`stage.cloud`) if it showed none.
  From 10 t.u. on it shows «Failed star: too light to ignite».
- **The count** runs in sim time from the first frame the tracker shows `failed_star`, and starts over if it shows another stage.
  It does not move while the game is paused.
- **The age** during the wait is banked on the stage the panel shows. The 1 × 10⁸ years per t.u. start with the name. So a new
  stroke is under 2 million years old when it is first called a failed star (a cloud and a collapse, 1 million each at most).
- **Unchanged:** `star.fate`, which still says «failed star (too light to ignite)» from the start, and `star.ending` with its own hold
  counted from the same first frame. A failed star already named keeps its name when more gas is painted on.
- **Where.** In the app's readout alone (crates/sr-app/src/ui/right.rs). The tracker, M0 §1.9.3's rows, the slow-down's observers,
  `summary.json` and the calibration keep reading `failed_star` as M0 does, so no ⏱ scope can move.

## §2 Data model
- Phase 1 changes nothing in M0 §2: no channel, constant, preset, file format or saved data. `git diff -- assets/` stays empty.
- **The physics hash** (M0 §2.11), stated because M0 does not say it: the hash is taken over numbers as Rust's serde_json reads
  them, and it reads `He_burn`'s `q_ratio` one unit in the last place high. A hash computed outside Rust must read them the same
  way or it will not match a correct file (M0-V17's O3).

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

- They are absent until `srState` is `"ready"`. `srStage` and `srEnding` are written on the frame they change, the other three
  once a wall second.
- They only report. The app never reads them back, and no text of the page shows them.

### 3.2 URL parameter (M1-T5a)
- `slowdown=off` clears «Slow down for big events» before anything runs, through the checkbox's own command. Any other value is an
  error naming the parameter, as M0's are. Without it the page keeps M0's default, on.
- Why: the slow-down is on by default and leaves the speed at ×1 or ×0.1 after each event until a player presses +, so a life
  nobody watches would crawl from its first light on.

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

## §4 UI — exact English strings
### 4.1 The string table, M1's rows
The app's table is M0 §4.1's block plus this one. A key in both blocks takes this block's text; there is none today. Characters as
M0 §4.1 lists them.
```strings
star.surface_dark = "Surface: no light"
star.rate_still = "Age stands still until the next stage"
```
### 4.2 The Star panel's lines
Order and layout as M0 §4.6. `star.surface_dark` takes `star.surface`'s place and `star.rate_still` takes `star.rate`'s, so no line
moves when the words change. Both fit on one line: at 14 px in the app's own font they
take 218 and 101 px of the panel's 284 (M1-TC, 2026-12-22, from the font file, not in the window). No colour, size or token is new.

## §5 Non-regression guarantees
M0 §5 stands, read with §0.4. Each row below is added or replaced by M1. A plant's name is a proposal its block may change; the
row is frozen once its plant has been seen red.

| Guarantee | Says | Scope | Plants | Block |
|---|---|---|---|---|
| G-EDGE | A press from the margin paints from the cell it enters at; a stroke past the edge paints to the edge; a press from a side panel or a bar paints nothing (§1.1) | `ui_tools` | `tools-edge-in`, `tools-edge-out` | M1-T1 |
| G-SURFACE | A burning star with a halo and a second object reads its temperature; no light reads the words; a dim remnant reads its number (§1.3) | `objects` or `ui_star`, where the fix is | one, named by its block | M1-T2 |
| G-STILL | §1.4's table, all four cases side by side | `ui_star` | `star-rate-still-as-zero` | M1-T3 |
| G-STR (replaces M0's) | crates/sr-app/src/strings.rs equals M0 §4.1's block with M1 §4.1's laid over it, both ways, byte for byte; web/index.html as M0 | `strings` | M0's `string-typo` | M1-T3 |
| G-NAME | A light stroke reads «Gas cloud» at 9 t.u. and «Failed star» at 11, its age under 2 million years at the change; its fate and its ending as M0 (§1.5) | `ui_star` | `star-failed-at-once` | M1-T8 |
| G-HEATCOOL | 1 s of Heat multiplies ε_th by 1.05^15.25 and of Cool by 0.95^15.25, alike at 30, 60 and 390 frames a second; the Brush as M0 (§1.2) | `ui_tools` | `tools-heat-full-strength` | M1-T4 |
| G-LIFE | `/?preset=sun&rung=0&slowdown=off` reaches `srStage` `main_sequence` within 120 s with `srStep` rising (§3.1, §3.2) | `web`, case `life-start` | `web-stage-unreported` | M1-T5a |
