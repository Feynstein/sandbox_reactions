# M1-R2 — The black hole's look: bent light and a glowing disk in a flat world

2026-12-22 · linux-pc · drawn on the RTX 5090, timed on the Quadro RTX 4000 · model=claude-sonnet-5-6 level=high.
Raw lines: logs/M1-R2.log. Probe sources: tasks/M1-R2_probe/. No product code changed.

**First line: the hole is drawn about 30,000 times larger than the sandbox's own physics makes it.** At the sandbox's
speed of light the Giant's hole has 2GM/c² = 0.0001 cell and bends passing light by 0.00002 rad: nothing a screen can show.
Every look below picks a drawing scale, then does the light honestly at that scale.

## Problem
**What bending light means for a sheet seen from above.** The sheet is a flat plane of gas, and the screen is what a far
eye sees of it. Near a hole, the light from a cell no longer travels straight to that eye, so the cell appears somewhere
else on the screen, can appear twice, or not at all.

- **The path.** Light round a hole that does not spin (Schwarzschild), with u = 1/r, φ the angle swept and M = GM/c²:
  d²u/dφ² + u = 3Mu². Source: the standard null geodesic, e.g. [this derivation](https://arxiv.org/pdf/2608.12423).
- **What follows from it.** Rays that pass closer than b = 3√3 M (2.6 × the radius r_s = 2M) fall in: a black disc.
  A far ray bends by 4M/b. Light from the far side of the disk and from its underside reaches the eye round the hole
  (Luminet 1979, [his own account](https://arxiv.org/pdf/1902.11196)).
- **Colour and brightness.** Light climbing out of the hole's pull is reddened, and gas moving toward the eye is brightened:
  observed temperature g·T, brightness g⁴, with g = √(1−r_s/r) · √(1−β²) / (1 − β·b_z·√(1−r_s/r)/r) (β the gas's speed
  against light, b_z the ray's angular momentum about the disk's axis). For circular orbits this is Luminet's shift.
- **Checked here** (tasks/M1-R2_probe/build_tables.py, ring.py): capture at 3√3 M (±0.01 M); bending 0.04122 rad at b = 100 M
  against 0.04118 to second order; rings at r = 6, 10, 20 M drawn by the shader at 6.94, 10.96, 20.98 M, the integrator's
  6.93, 10.96, 20.98.
- **From straight above it is a small effect.** A ring at radius r appears at about r + M: everything moves out by half of
  r_s. What shows is the black disc, the dimming toward it, and a thin ring of light. Tilted, it is large.

## Looks
All three are one pass over the screen reading a table of light paths, built once, valid for every mass and every tilt.
Each picture has three panels: the Giant's hole at step 15,000 (7,134 sb) with 1,850 sb of turning gas, radius 6 to 28
cells; the same gas with the hole made twice as heavy (a what-if, to show mass alone); and the other real hole (8,897 sb)
with the small disk a 1 % spin at the drop left by itself.

| | look | picture | what you see | tools (paint, inspector) | blocks (estimate) |
|---|---|---|---|---|---|
| A | **From above**: the game's own view, the light bent round the hole | [images/r2/A_above.png](../images/r2/A_above.png) | black disc, gas dimming and reddening toward it, a thin ring where the gas is thin enough to see through | keep working: the same table turns a cursor into a cell | 3 |
| B | **Tilted** 75° from straight above (the jets' view of M0-R14) | [images/r2/B_tilted.png](../images/r2/B_tilted.png) | the far side of the disk lifted over the hole, its underside below, one side much brighter | need a tilted inverse, or are off while tilted | 4 |
| C | **The world as today, with a tilted window** on the hole in a corner | [images/r2/C_window.png](../images/r2/C_window.png) | today's picture untouched, plus B's image of the hole | keep working, untouched | 3 |

- The blocks, in each: the path table and its CPU twin, tested against the numbers above (R13); the pass in the renderer,
  with the gas's temperature and turning handed to it. Then A: blending into the flat view far out, and the cursor. B: the
  tilted view's switch and controls, and the cursor. C: the window in the interface. The counts are a judgement, not measured.
- **The sticker test.** With no gas there is nothing to see: a black disc on a near-black sky. Every ring, arc and bright side
  is made of the sheet's cells.
- **Mass.** The black disc's true edge is at 7.9, 15.9 and 9.9 cells radius in the three panels, left to right, in step with the hole's mass.
- **Gas.** The third panel's thin disk shows a brown inner ring and a see-through underside that the thick disk hides.

## Physics and drawing

| | physics, at the drawn scale | drawing: a choice, nothing measured behind it |
|---|---|---|
| all | the light paths; the black disc's size; the gravitational reddening; which cells are seen, and where; the gas's own temperature, density and sense of turning | **the scale: r_s = 3 cells for a 7,000 sb hole, in proportion to mass** (the one free number); g⁴ mapped to screen brightness with an exposure of 0.75; the Glow view's colours, haze and bloom; the cell's emissivity used as its opacity |
| A | bending seen face-on | the blend into the flat view far from the hole (not built) |
| B | the far side lifted, the underside image, the Doppler brightening | the camera's tilt; a sheet with no thickness treated as a thin disk |
| C | B's | the window itself, its place and size |

Where the drawing departs from the sandbox's numbers or from a real hole:
- **Speed.** The sheet's gas moves at about 0.3 % of its own c. The drawn Doppler takes the gas's *fraction* of the circular
  speed (0.75 to 1.1 in the disk) times the circular speed at the drawn scale. Gas that does not turn gets no bright side.
  Radial motion is left out.
- **The inner edge.** The sheet's gas reaches 2 cells from the hole, inside the drawn 3 r_s. A real disk does not orbit there;
  here it is drawn where it is, and strongly reddened. Gas inside the drawn r_s (about 3 cells) is not seen.
- **The disk is one colour.** The hand-spun disk is 10⁴ to 10⁶·⁵ K, past the colour table's blue end, so its structure comes from
  the reddening and the brightness, not from its temperature.
- **The disk itself.** The first two panels' disk was set turning by hand (tasks/M1-R1a_probe/make.py); nothing in the game
  spins a cloud yet. Light's travel time is ignored, the hole does not spin, and motion was not looked at.

## Cost
The prototype pass (tasks/M1-R2_probe/lens.wgsl), Quadro RTX 4000, median of 200 runs after 20 warm-up, ms a frame.
R25 allows **+1 ms**.

| drawn at | 1 sample a pixel | 4 samples a pixel | used by |
|---|---|---|---|
| 320 × 190 | 0.02 – 0.03 | 0.07 | C's window |
| 800 × 622 | 0.09 – 0.10 | 0.29 | B |
| 800 × 800 | 0.10 – 0.11 | 0.38 | A, the whole 800-cell world |
| 1080 × 1080 | 0.17 – 0.19 | 0.56 | A, a maximised window |
| 1920 × 1080 | 0.31 – 0.33 | **1.06** | B, full screen |

- The ranges are across the three panels' inputs; the p10–p90 spread of a run is under 0.01 ms.
- **Not in these numbers:** the prototype reads each cell's temperature and turning ready-made. In the game the render pass
  would write them (two more numbers a cell, over 640,000 cells); not measured. Nor: the bloom over B or C's image, the
  browser build, the time to build the table (3 MB, 1536 × 512, once at start).
- The pass is drawing: it adds nothing to a simulation step.

## Recommendation
**C: the world as today, with a tilted window on the hole.** It gives the picture that reads as a black hole (B's) without
touching the view the player paints in, costs the least to draw (0.02 ms at one sample), and needs no cursor work. What it gives
up: the hole in the main view stays the small dot it is today, and the window is small.

If the hole should change in the main view itself, take **A**: the same pass and table, a quieter picture. B as a full view is
the most striking and the dearest: it is a second way to look at the whole game, with the tools to redo.
