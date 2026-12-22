# M1-R1a — Gas turning round a black hole: does a disk last, and what its friction costs

2026-12-22 · linux-pc · RTX 5090 and Quadro RTX 4000 · model=claude-sonnet-5-6 level=high. Raw lines: logs/M1-R1a.log.
Probe sources and the scratch engine's diff: tasks/M1-R1a_probe/. No product code changed.

**First line: every disk below exists because the gas was set turning by hand, in a scratch build that carries a one-line
fix for an engine defect.** Whether a star spun from its birth leaves such a disk: § Spun from the start.

## Problem
- **Today nothing turns round the black hole.** In both kept states of the Giant's hole the gas falls straight in: its angular
  momentum is under 1 where a circular orbit needs 80 to 2,000.
- **The shipped engine cannot run a turning disk.** Given a turning motion, the young state dies after 132 steps with a non-finite
  energy beside the hole, the old state after about 950. Cause, measured: the gas flow's HLLC energy flux divides a pressure by a
  quantity that can be 0 (crates/sr-engine/shaders/hydro.wgsl:823; the CPU twin has the same formula). Filed as **M1-D7**. It is
  a blocker for any spin, and small.
- **The fix used here** (scratch only): that one term reads 0 when its divisor is 0. From the unspun state, 100 steps are bit for
  bit the shipped engine's.

## Measured
**Setup.** «young» is build/d276/giant2/dumps/s_8700 (hole 6,881 sb), «old» is build/td/giant/dumps/s_25416 (hole 9,026 sb).
«Spun»: the gas within 64 cells of the hole gets f × the circular speed, its radial speed removed. 800 × 800, every pass on,
no friction law unless said. 1 t.u. of the young disk is about 200 steps.

**Does a disk last, with no friction law?** Yes, from the young state. «Within 64» counts the gas inside 64 cells of the hole.

| run | t.u. run | gas within 64, sb | half its mass within, cells | 10 % to 90 % of it, cells | the hole gained, sb |
|---|---|---|---|---|---|
| young, unspun (as kept) | 26 | 749 → 86 | 43 → 42 | 17 – 60 | 1,774 in 26 t.u. |
| young, spun f 1.0 | 43 | 935 → 1,757 | 42 → 13 | 6 – 26 | 491 |
| young, spun f 1.0, run on | 82 | → 1,290 | 15 | 7 – 32 | 1,386 |
| young, spun f 0.5 | 38 | 921 → 634 | 40 → 9 | 5 – 17 | 1,463 |
| old, spun f 1.0 | 39 | 72 → 111 → 17 | 35 → 7 → 41 | 4 – 47 | 335 |

- **How wide:** the young disk settles to a ring from about 6 to 30 cells radius: **20 to 25 cells across its width, about 60 cells
  from side to side.** It turns at 0.85 to 0.88 of the circular speed; pressure carries the rest.
- **How fast it drains:** still 1,290 sb after 82 t.u. (about 20 turns at 15 cells); from t.u. 40 to 82 after the start it loses
  about 12 sb a t.u. The outer gas, which does not turn, falls in and feeds it during the first 25 t.u.
- **How fast it heats:** the mean internal energy within 64 cells goes 23 → 61 (at 40 t.u., as the gas piles inward) → 43 (at
  82 t.u.). The whole world radiated 1.37e6 in the first 43 t.u., against 7.9e5 in the unspun run's 26.
- **The old state's disk does not last:** 72 sb against a 9,026 sb hole, gone within about 38 t.u. of the start.
- **Screen time** (rough, steps only): 82 t.u. is about 17,000 steps, about 5 min on the RTX 5090 and 37 min on the Quadro.
- **The step gets longer:** the young state's Δt is 3.2 to 3.5e-3 unspun and 4.6 to 6e-3 spun, so fewer steps a t.u.

**The grid's own friction** (the law off, measured first): one ring of gas, Σ 0.05, sound speed about 1, in an empty 256 × 256
world round the young hole, 40 t.u. «Into the hole» is the ring's share the hole swallowed.

| ring, cells | turns in 40 t.u. | no law: into the hole · angular momentum kept | α 0.01 | α 0.1 |
|---|---|---|---|---|
| 8 – 12 | 17 | 28 % · 86 % | 26 % · 86 % | 39 % · 72 % |
| 20 – 30 | 4 | 1.3 % · 98 % | 1.0 % · 98 % (35 t.u.) | 13 % · 86 % |
| 45 – 55 | 1.5 | 0 % · 100 % | — | 0.3 % · (a further 10 % spread past what was counted) |

- Inside about 12 cells the grid alone drains a disk. It does so by the resolution, not by any physical law, so it cannot be
  graded against a reference (R8).
- **An α of 0.01 adds nothing that can be seen over the grid's own friction.** α 0.1 is clearly visible.

**With α 0.1 on the young state** (41 t.u.): the hole gained 1,060 sb against 491, the disk is wider (half its mass within 24
cells against 13), and the world radiated 2.11e6 against 1.37e6 (+54 %).

**Speeds against light** (M1-TP's flag): c_sb is 12,800 cells/t.u. today, and the disk's fastest gas is about 40 (0.3 % of c).
rotation_jets.md's jet costs are stale: a jet flowing in the sheet at 0.26c would be about 3,300 cells/t.u. and need Δt ≤ 1.2e-4,
about 40 times today's steps, not 1.5 to 2. A jet drawn off the sheet (J1) still costs no step.

## Candidates
**Friction.** The law tried is the α law of Shakura and Sunyaev (1973): ν = α c²/Ω, Ω about the hole. Stress on the cell
faces, so momentum is conserved and the lost motion becomes heat in the same cell.

| | what | for | against |
|---|---|---|---|
| F0 | no law: the grid's own smearing | costs nothing; the disk already drains and heats | the rate is the resolution's; no reference can grade it |
| F1 | constant ν, explicit | cheapest; one number | no physical value for ν; drains far gas as hard as near |
| F2 | α law, explicit, only near the hole (r ≤ 64) | the standard astrophysics knob; needs no solver | needs α ≈ 0.1 to show; needs a sink for Ω |
| F3 | α law, implicit beside P5 | no step limit, works anywhere | more passes, a solver to build and test; not needed if F2 is gated |

- **The explicit step limit** is Δt ≤ about 0.2/ν, applied here as a cap on ν. At α 0.1 it never binds within 64 cells (ν·Δt
  median 0.02 to 0.09), binds on half the mass from 64 to 128 and on all of it past 128. So F2 gated to 64 cells needs no solver.

**Spin itself** (M0-R14's S1 to S5; its block counts, not re-estimated):

| | what | ms a step | blocks |
|---|---|---|---|
| D7 | the engine fix, before anything | 0 (not seen) | 1 |
| S4 | angular-momentum ledger (§2.9 books none today) | a reduction a step, not measured | 1 |
| S1 | spin at the drop | 0, it writes momentum once | 1 |
| S2 | a Stir tool | 0 when idle; while held, not measured | 1 |
| S3 | a view that shows motion (a smooth spinning disk draws as a still one) | drawing, not a step; not measured | 2 |
| S5 | transport: that is F1 to F3 above | below | 2 (F2: the law, its twin, a ring-spreading test against Lynden-Bell and Pringle 1974); F3 one more |

Sources, searched 2026-12-22; only search excerpts were seen, neither paper's full text was opened:
- Shakura and Sunyaev 1973, A&A 24, 337, the α prescription: https://ui.adsabs.harvard.edu/abs/1973A%26A....24..337S/abstract
- Lynden-Bell and Pringle 1974, MNRAS 168, 603, a viscous ring spreading (the reference F2 would be graded against):
  https://ui.adsabs.harvard.edu/abs/1974MNRAS.168..603L/abstract · its constant-ν ring formula as Speith and Kley give it:
  https://web3.arxiv.org/pdf/astro-ph/0212139

## Cost
`headless --steps 200 --timing`, 3 runs of each build in turn, medians (R25's «How»). «Today» is the shipped binary; its figures
match M1-TP's. The friction pass sits in P4, so its cost is P4's increase. The whole step's mean also moved with the law on,
because the heat pass's work follows the gas's state; that move is not the law's cost.

| card · state | today, ms a step | α law adds | constant ν adds | today + α law | share | R25 allows |
|---|---|---|---|---|---|---|
| RTX 5090 · Giant with its hole | 18.17 ms | 0.22 ms | 0.10 ms | 18.39 ms | +1.2 % | +10 % (1.8 ms) |
| Quadro RTX 4000 · Giant with its hole | 131.08 ms | 1.50 ms | 0.47 ms | 132.58 ms | +1.1 % | +10 % (13 ms) |
| RTX 5090 · Sun-like mid-life, nothing spins | 2.69 ms | 0.016 ms | 0.012 ms | 2.70 ms | +0.6 % | +2 % (0.05 ms) |
| Quadro RTX 4000 · Sun-like mid-life, nothing spins | 6.46 ms | 0.065 ms | 0.026 ms | 6.53 ms | +1.0 % | +2 % (0.13 ms) |

- The two Sun-like rows are with the pass running anyway; a build that skips it where there is no hole adds 0.
- F3 (not measured, an estimate): 3 to 4 passes, about 0.7 ms on the RTX 5090 and 5 ms on the Quadro on the Giant.
- The prototype is not tuned: it works each face out twice.
- Cards: the RTX 5090 carried another project's browser tests (about 29 %) early in the session and was idle when the timings
  were started. The load printed beside each run in the log is mostly the run just before it; the shipped binary's figures
  repeat within 0.06 ms.
- Not measured: frames a second, the CPU twin with a friction law (a probe, not product code), angular momentum in the ledger.

## Spun from the start

M1-R1b · 2026-12-22 · linux-pc · RTX 5090 · model=claude-sonnet-5-6 level=high. Raw lines: logs/M1-R1b.log. Probe sources:
tasks/M1-R1b_probe/. No product code changed: the current tree, M1-D7 included, built in a scratch copy.

**First line: every spin here was put in by hand, into a dump one step after the drop; nothing in the game spins a cloud yet, so
today no player meets any of this.** After that step nothing touched the life.

**Setup.** The Giant preset (800 × 800, 18,964 sb, radius 95 cells), every pass on, no friction law. «β» is the share of full
rotational support the cloud is given as a rigid turn about its centre (M0-R14's rule); edge speeds 0.69, 1.19 and 2.17
cells/t.u. Each life ran to its ending. «Turning» is gas within 64 cells of the hole going round it at half the circular speed
or more, in the spin's sense.

| spin | ending | hole formed, t.u. | at the ending: hole, sb | gas within 64, sb | turning, sb | mean turning speed / circular |
|---|---|---|---|---|---|---|
| β 0 | black hole (t 118) | 61.3 | 9,201 | 35 | 0 | 0.00 |
| β 0.001 | black hole (t 118) | 61.7 | 9,167 | 35 | 0 | 0.05 |
| β 0.003 | black hole (t 118) | 63.1 | 9,017 | 34 | 0.1 | 0.08 |
| β 0.01 | black hole (t 117) | 68.2 | 8,440 | 111 | 81 | 0.75 |

- **Every spin still leaves a black hole**, by the same sequence (ignition by light, core collapse, supernova, hole). 1 % delays
  the hole by 7 t.u. and leaves it about 8 % lighter. M0-R14's Massive lost its neutron star at 1 %; the Massive was not re-run.
- **Only the strongest spin leaves a disk.** At 0.3 % the most turning gas seen was 1.5 sb, just after the hole formed.
- **The disk at 1 %, how long:** still there at t 206, **137 t.u. after the hole formed**, where the run was cut; its end was not
  seen. About 8 min on the RTX 5090 from the hole's birth (27,600 steps at § Cost's 18 ms).
- **How much:** 81 sb turning at the ending, 106 at t 206 (about 1 % of the hole's mass), still growing slowly while the outer
  gas keeps falling in (all gas in the world outside 64 cells: 720 sb at the ending, 145 at t 206).

| β 0.01, t.u. | turning, sb | radius holding 10 / 50 / 90 % of it, cells | its speed, cells/t.u. |
|---|---|---|---|
| 80 | 50 | 3 / 4 / 6 | 37 |
| 117 (the ending) | 81 | 4 / 6 / 9 | 34 |
| 206 | 106 | 5 / 10 / 15 | 29 |

- **Small beside the hand-made disk above:** about 17 cells across at the ending and 30 at t 206, in an 800-cell world, against
  about 60 cells and 1,290 sb. Most of it sits inside the 12 cells where the grid alone drains a disk, so its size and its life
  are partly the resolution's.
- **Angular momentum:** the grid holds it while the cloud is whole (1.000 at t 5) and has 0.77 of it left at t 67, after gas has
  left through the open edge. Nothing books it (S4), so how much of the loss is the grid's own is not known.
- Not measured: how bright the disk is or what it looks like in Glow (no picture taken), a friction law on it, spins above 1 %.
  One run each, on one card; the Giant's life is chaotic (M0-D158).

## Recommendation
- **A disk does last** (82 t.u. and still there), when the gas is given the motion. Friction costs about 1 % of a step on both
  cards, inside R25's limits. Spin's own parts (ledger, view) are not measured.
- **Fix M1-D7 first.** Without it no spun world runs.
- **If there is friction, F2:** the α law, explicit, within 64 cells of a hole, α about 0.1. On the young state it doubled
  what the hole swallowed in 41 t.u. and added half again to the light. It needs no implicit solver.
- **Reached in play: yes**, for the Giant, from a spin given at the drop of 1 % of support and nothing added later (§ Spun from the
  start). The drop's spin (S1) is not built, and 0.3 % or less leaves nothing turning. The disk it leaves is small: 81 to
  106 sb, 17 to 30 cells across, about a twelfth of the hand-made one.
