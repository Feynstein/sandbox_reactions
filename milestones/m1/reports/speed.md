# M1-R3 — Where a frame's time goes, and what can be won

2026-12-22 · linux-pc · RTX 5090 and Quadro RTX 4000 (driver 595.112.07) · model=claude-sonnet-5-6 level=high.
Raw lines: logs/M1-R3.log. Probe: tasks/M1-R3_probe/. No product code changed.

**Short answer.** On the Quadro most of the time beyond the steps is one thing: every frame copies a 7.7 MB summary of the
whole world back to the processor, although only the part around the star is used. It costs 11.5 ms and can be cut to under
1 ms without touching the physics. None of the three slownesses comes from the physics itself: two are the game's clock, the
third is painted gas far from the star.

## Problem
- Three slownesses from M0's walks (TW-W16, W9, W27): an empty world at Max runs 8 to 10 frames a second; ×0.1 runs at
  ×0.08 and says nothing; the same star runs half as fast in a game left open a long time. Plus M0-V16's: about 13 ms a frame
  beyond the steps on the Quadro, 2.4 on the RTX 5090, cause not separated.
- **How it was measured.** `bench` (the game's frame loop without a window, one frame waited for), 300 frames, the first 30
  dropped, slow-down off, the drawing reserve 1.267 ms. A scratch copy added processor timers and six graphics-card time marks
  a frame; the steps' passes come from `headless --timing`, 200 steps. The repo's own build, without the marks, gives the same
  frame on the Quadro (Sun ×1 21.1 ms, Max 52.6) and on the 5090 at ×1 (6.9).
- **Card load.** Every figure in the two tables below was started with its card at 0 % and no other program on it. Runs that
  overlapped another project's browser tests on the 5090 (step cost up 25 to 90 %) were thrown out and repeated.
- **What this does not cover.** The window's panels; the app's star readout, which runs a second copy of the observers. In the
  window the processor and the graphics card overlap more than in `bench`.
- **This box's Quadro is in a PCIe link 1 lane wide** (the card takes 16; `nvidia-smi`). Its step times are not affected.
  Its read-back times are: 7.7 MB takes 11.5 ms here. Another machine with this card would likely pay far less. Why the link
  is narrow was not checked.

## Measured
Milliseconds a frame, means (p95 of the whole frame in brackets). «Card» columns are time on the graphics card; «processor»
columns are the game's own thread. **The two overlap, so a row does not add up to its frame.**

| Card · case | frame | steps a frame | card: steps | card: summary + copy back | card: drawing + state copy | processor: record + send | processor: unpack + observers |
|---|---|---|---|---|---|---|---|
| Quadro · empty, Max | 73.6 (89) | 7.0 | 31.4 | 11.6 | 0.6 | 54.7 | 1.0 |
| Quadro · Sun ×0.1, a frame with a step (1 in 7) | 19.1 (20) | 1 | 4.2 | 11.7 | 0.6 | 1.2 | 1.5 |
| Quadro · Sun ×0.1, a frame without | 0.5 (0.7) | 0 | 0 | 0 | 0.3 | 0.1 | 0 |
| Quadro · Sun ×1 (two runs) | 20.0–21.8 (23–26) | 1.46 | 5.8 | 11.7 | 0.6 | 1.0–1.9 | 0.8–1.8 |
| Quadro · Sun Max | 50.8 (56) | 6.9 | 30.7 | 11.7 | 0.6 | 6.4 | 1.4 |
| Quadro · Giant ×1 | 152 (157) | 1 | 130.5 | 13.9 | 0.6 | 4.1 | 16.7 |
| Quadro · Giant Max | 153 (156) | 1 | 130.4 | 13.9 | 0.6 | 5.3 | 17.7 |
| 5090 · empty, Max (two runs) | 108–119 (140) | 13 | 30.5 | 0.9 | 0.1 | 102–112 | 1.3–1.5 |
| 5090 · Sun ×0.1, a frame with a step | 3.3–5.4 (4–7) | 1 | 1.2 | 0.6–0.8 | 0.1 | 0.7–1.6 | 0.7–1.8 |
| 5090 · Sun ×1 (two runs) | 5.8–6.5 (8–9) | 1.46 | 1.6 | 0.7–0.8 | 0.1 | 1.9–2.2 | 1.6–1.7 |
| 5090 · Sun Max (two runs) | 52–54 (65–70) | 28.8 | 31.5 | 0.65 | 0.1 | 36–38 | 1.2–1.4 |
| 5090 · Giant ×1 (two runs) | 26.7–27.2 (30) | 1 | 18.1 | 0.75 | 0.1 | 5.2–5.7 | 15.2 |
| 5090 · Giant Max (two runs) | 26.6–27.6 (30) | 1 | 18.1 | 0.77 | 0.1 | 5.1–5.8 | 14.9–16.9 |

The 5090 at Max waits on the processor, so it moves with the machine's other work: Sun Max read 50 to 72 ms over the day.

**Inside one step** (ms; `headless`, 200 steps from the same dumps). «Sun + dab» is the Sun-like after one brush dab of
radius 6 in a far corner.

| Card · case | step | gravity | sinks | gas flow | heat | reactions | the rest |
|---|---|---|---|---|---|---|---|
| 5090 · empty | 2.59 | 0.02 | 0.06 | 0.04 | **2.40** | 0.00 | 0.05 |
| 5090 · Sun | 2.69 | 0.04 | 0.10 | 0.25 | 2.15 | 0.07 | 0.05 |
| 5090 · Sun + dab | 4.00 | 0.09 | 0.19 | 1.27 | 2.26 | 0.09 | 0.07 |
| 5090 · Giant | 18.14 | 0.25 | 0.43 | 5.22 | 11.63 | 0.46 | 0.12 |
| Quadro · empty | 4.48 | 0.07 | 0.09 | 0.11 | **3.96** | 0.01 | 0.07 |
| Quadro · Sun | 6.46 | 0.27 | 0.18 | 1.74 | 3.76 | 0.24 | 0.13 |
| Quadro · Sun + dab | 13.18 | 1.06 | 0.59 | 5.74 | 4.61 | 0.69 | 0.35 |
| Quadro · Giant | 131.15 | 3.70 | 1.66 | 51.47 | 69.34 | 4.03 | 0.80 |

Sun and Giant match M1-TP's figures before any spin (2.68 · 6.46 · 18.2 · 131 ms), so R25's starting point stands.

## Causes
**The time beyond the steps** (13 ms on the Quadro, 2.4 on the 5090).
- The block summary itself takes 0.1 to 0.2 ms on the card. The rest of that column is the copy of the whole 7.7 MB buffer to
  the processor's memory, for the whole world, every frame with a step. The box's blocks sit at its start: 0.25 MB for the Sun.
- Tried in the scratch copy, copying only those: Quadro Sun ×1 20.0–21.8 → 10.7–10.9 ms, Max 50.8 → 41.5 ms. 5090 summary
  column 0.75 → 0.05 ms.
- The processor then unpacks all 7.7 MB too (0.6 to 2.8 ms a frame, `summary.rs` `decode`), box or not.
- On the Giant the box is the whole world, so nothing is saved there. Its extra cost is the observers: 12.5 to 14.9 ms of
  processor a frame following one object across 40,000 blocks.

**1 · The empty world at Max.** Two causes, both measured.
- **The clock counts only the card's time.** It plans as many steps as fit 33 ms of `step` time read from the card's own
  timestamps. Recording and sending those steps also costs processor time it never sees: here more than the card's time.
  The same error makes the Sun at Max miss 30 frames a second on the 5090 (52 ms where 33 is aimed at).
- **The heat solve records 128 rounds in an empty world.** The engine lowers that number from what recent steps used, and
  learns nothing from a step that used none (`heat.rs` `learn`, `most > 0`). So a world with no gas keeps the first guess,
  and heat is 2.4 of its 2.6 ms step on the 5090. Forced to 8 rounds: step 2.34 → 0.33 ms (5090), 4.45 → 0.75 (Quadro).
  The frame does not improve by itself, because the clock then plans more steps (95 a frame on the 5090, 85 ms). That matches
  the walk's «84 steps per frame, ≈ 110 ms».

**2 · ×0.1 running at ×0.08.** The clock adds `rung / 60` of sim time each frame, however long the frame took. A window that
manages 49 frames a second therefore runs at 49/60 of the rung, and the «running» note never shows, because it watches only
the step limit. Driven in a test: 60 frames a second → 0.100, 49 → 0.082, 30 → 0.050, no note in any of them. This is what
the contract says to do (§1.8.3), so it is a design choice to change, not a slip.

**3 · Half speed in a game left open.** Not the time open: **the gas painted in it.** The game computes over one box around
all the gas. One small dab far from the star grew the box from 20,736 cells to about 215,000, the Sun's step from 2.69 to
4.00 ms (5090) and 6.46 to 13.18 ms (Quadro), and cut the steps a second at Max from about 540 to 215 (5090) and 137 to 48
(Quadro). The walk's long game had the scribe's paint in it; the fresh one had none (TW-W27).
- Ruled out by reading the code: a history that grows each frame (the observers' tracker, stage lists and age samples are
  pruned or bounded; the read-back buffers are reused), and loss of precision in the sim time (64-bit).
- Not run: hours with the window open. Heat or desktop effects over hours are therefore not excluded.

## Levers
Gains are per frame unless they say per step. «Blocks» is a judgement of the build size.

| # | Lever | Gain, measured | Blocks | Physics |
|---|---|---|---|---|
| L1 | Copy back and unpack only the box's blocks | Quadro −9 to −11 ms; 5090 −0.7 ms on the card, and up to −1.5 ms of processor; nothing when the box is the whole world | 1 | changes nothing |
| L2 | The clock counts the processor's time for a step, not only the card's | Max frames back to 33 ms: 5090 Sun from 52–54, empty from 108–119; Quadro empty from 74, Sun from 51. No step gets faster | 1, with a contract line (§1.8.3) | changes nothing |
| L3 | A world with no gas records 8 heat rounds, not 128 | per step −2.0 ms (5090), −3.7 ms (Quadro), empty world only; shows in the frame only with L2 | in L2's | changes nothing |
| L4 | Faster observers on a large box, or off the frame's thread (desktop only) | up to −12 to −15 ms of processor on the Giant | 1–2 | changes nothing |
| L5 | The clock follows the frame's real length, or says «running» when frames are slow | no ms; ×0.1 at 49 frames a second runs 0.100, not 0.082 | 1 | changes nothing |
| L6 | Box cut to the star: gas outside it is frozen | per step, the dab case: up to −1.3 ms (5090), −6.7 ms (Quadro). M0-T124 read −39.9 ms early in a life (M0, not re-measured) | 2 | asks the lead |
| L7 | Gravity computed every few steps | per step under gravity's own cost: Giant 0.25 ms (5090), 3.7 ms (Quadro) | 1–2 | asks the lead |
| L8 | A looser heat solve | not measured; its ceiling is heat's own cost: Giant 11.6 ms (5090), 69 ms (Quadro) | 1–2, then calibration | asks the lead |

## Recommendation
1. **L1 first.** The largest measured gain on the mid-range card, one block, nothing about the physics. The browser makes the
   same copy; its gain there was not measured.
2. **Then L2 with L3**, one block: Max and the empty world hold their frame rate. After L1, so the clock does not give up steps
   to pay for a copy that is about to go.
3. L5 when the top bar is next touched. L4 only if the Giant's frames still matter after the stop-or-go on spin.
4. L6, L7 and L8 change the physics and stay where the lead put them («maybe later in another milestone»). L8 is the only one
   that could matter for the Giant on the Quadro, where one step is 131 ms.
