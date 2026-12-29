# M1-TG2 · Task generation, Phase 3: the glowing disk and the bent light — detail (linux-pc, 2026-12-28)

Seventeen blocks filed: M1-TB3, M1-T18 to M1-T20, M1-TV3 above M1-D33, then M1-T21 to M1-T29, M1-TV4 and M1-V4 below M1-T15c. Contract: §1.11 to §1.14, §2.2, §3.5, six rows
in §5, three in §0.3. No question went to the lead: every choice left is cheap to undo, and M1-TV3 puts the picture in front of them before anything is built on it.

## The days
Now: 2026-12-28, 21:00. R25's end date: 2027-01-06, 07:51, so 8.4 days.

| | Tasks | At 4.0 a day (M0's pace) | At 10.3 a day (Phase 2: 16 tasks in 1.55 days) |
|---|---|---|---|
| **To the picture**: M1-TB3, three builds, M1-TV3, and 6 fixes at M0's ratio of 2.15 a build | 11 | **2.8 days, 31 December** | 1.1 days |
| The same with Phase 2's own ratio (3 fixes for 7 builds) | 6 to 7 | 1.7 days | 0.7 day |
| All of Phase 3: 22 blocks, 18 of them builds or fixes, and 39 fixes more at M0's ratio | 61 | 15 days, 13 January | 5.9 days, 3 January |
| The same with Phase 2's ratio, 8 fixes | 30 | 7.5 days, 5 January | 2.9 days |

**It fits.** The date is about the picture alone, and the picture leaves 5 days to spare at the slowest pace. The Stir tool and the motion view are «if days are left»: M1-T25 asks
the lead if it starts after the date. At M0's pace and ratio both would miss it.

## The size table (§2.1 on my own blocks)
Files are those changed, new ones included; verify.json, plant patches and one-line edits are not counted. Lines are estimates, for M1-TB3 to check.

| Block | Files | ≈ lines | Failure classes | Note |
|---|---|---|---|---|
| M1-T18 | 1 | 300 | the table and the meetings | the formulas are the prototype's |
| M1-T19 | 4 | 570 | the pass · its picture in a headless run | the bleed is its cut line; it is the fullest block |
| M1-T20 | 5 | 400 | the place · the presses | plus the contract's row |
| M1-T21 | 1 | 400 | the law | |
| M1-T22a | 4 | 500 | the pass · its opening and closing | `(usual)`: a step that can be stopped half way |
| M1-T22b | 5 | 180 | the key · the cost script | `(usual)`: a schema |
| M1-T23 | 6 | 200 | the booking | `(usual)`: a persisted format |
| M1-T24 | 1 | 20 | the pictures | ends on the lead's answer |
| M1-T25 | 6 | 300 | the booking | `(usual)`: a persisted format |
| M1-T26 | 5 | 250 | the tool | |
| M1-T27 | 3 | 120 | the button | |
| M1-T28 | 4 | 200 | the view | plus one line in each of four app files |
| M1-T29 | 5 | 200 | the button · the legend | |

`E` blocks: none. Each string enters §4.1's table and strings.rs in the same block, because the `strings` check compares the two both ways.

## Choices I took, each cheap to undo
- **The side view:** lower right corner of the world, 320 × 190, in every view, a click folds it; the caption «Side view · hole drawn 35,000× its size». The look and its sizes are the
  lead's pick C; the corner, the words and the fold are mine.
- **Left out of the prototype's picture:** slow motion's blend (three storage buffers too many) and the gas's own mass in the circular speed (1.3 % at most within 25 cells).
- **Friction acts round every hole**, a still Giant's too, once the hole is there. It cannot move an ending.
- **Stir:** clockwise round the cursor, 2 cells a unit of time more at the rim for each second held, key S. M0-R14's S2 left the strength open.
- **Motion view:** seen from the bottom edge, as the side view; blue comes down, red goes up; F5. M0-R14's S3 also named a spin readout: not filed, nobody asked for it since.

## The gas round the hole that M1-TV2 saw lopsided
`[ALREADY RUN — PASS on linux-pc]` RTX 5090, headless, 21,012 steps: a spun Giant dropped at (400.5, 400.5), the cell's middle where the window drops it, half a cell off the world's
centre (tasks/M1-TG2_probe/window_drop.json; dumps in build/m1-tg2/window_drop).

| | Fine unevenness of the gas, 36 to 40 cells out, upper half · lower half | The hole |
|---|---|---|
| Window's cell, step 12,000 | 0.64 % · 0.99 % | at the drop's own place |
| Window's cell, step 21,000 | 0.94 % · 1.45 % | at the drop's own place |
| M1-V3's life, dropped at the world's centre, step 12,000 | 0.14 % · 0.17 % | 0.8 cell from the centre |
| M1-V3's life, step 19,320 | 0.75 % · 0.78 % | 0.7 cell from the centre |

- The half cell makes faint streaks (images/tg2/window_drop-12000.png), a little stronger in the lower half. M1-TV2's are strong and in the upper half only, and its hole has lost an arm of
  its plus sign. So they come from a life played in the window, not from the place of the drop and not from the drawing alone.
- **Cause not found.** What still differs is the drop into a running game, and frames of several steps. M1-TV3 looks again and files a D if they are back. One window life, one headless run.

## The numbers behind the blocks
logs/M1-TG2.probe.log; scripts in tasks/M1-TG2_probe/ (table.py reads M1-R2's table code). Computed on the processor, nothing run on the game.
- **The path table:** one RK4 step an entry stays within 1.5 × 10⁻⁷ of the prototype's 24, no entry's fate changed: 3 million evaluations, 0.05 s in numpy. The hole is drawn 35,109 times too large.
- **The friction scheme against the textbook**, hole of 6,881 sb: push and heat within 0.8 % from 6 cells out, 0.1 % from 15; turning passed across radii of 20 to 30 cells of Lynden-Bell and
  Pringle's ring at τ 0.1 within 0.8 %; no force on gas that turns as one piece; momentum and energy kept to rounding, turning to 0.25 % of what the pass moves (the scheme's own, not graded).
- **Why not the ring's spread, as M1-R1a proposed:** its ring of 20 to 30 cells widened from 5.3 to 12.1 cells in 34 units of time with no friction at all (logs/M1-R1a.log). Pressure does that, so a
  full run cannot grade the law. The turning passed across a radius is the same textbook's quantity, and friction alone sets it.

## Not done
- NOT PROVEN (source only): the sizes, the side view's cost in the game with its bleed, and that the browser draws it.
- R25's limits were not read again: nothing is built since M1-V3 (Giant +0.05 / −0.09 %, Sun-like −0.06 / −0.04 %).
