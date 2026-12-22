# A contact that stays sharp — the face flux's candidates, measured (M0-D284)

Box: linux-pc (hostname laserax-ai), 2026-12-20. Twin runs: CPU f64, M0-D282's probe copied to build/d284/probe (git-ignored) with
three what-ifs added (`flux=hllc`, `flux=hllcw`, `gshare=down|up`) and two test modes (`contact=`, `sod=`); the unchanged copy is
bit-for-bit today's twin (`CHECK … 0 of 229376 plane values differ`). GPU runs: NVIDIA GeForce RTX 5090 (Vulkan), from a scratch
copy of the tree (/home/ybelanger/private/sr-d284-scratch, `tools/pb/scratch_copy.sh`) whose hydro.wgsl alone was changed — the
HLLC shader kept as build/d284/hydro.hllc.wgsl, the cold=up shader in the scratch copy. Nothing in the tree was changed. Every
run, its arguments and its output: logs/M0-D284.log.

## The candidates
| id | the face flux | species | energy |
|---|---|---|---|
| today | HLL, Davis speeds (§2.3.4) | the HLL mass flux × the upwind side's X | HLL's |
| (a) `hllc` | Toro's HLLC: the same Davis speeds, the contact speed s* from both sides' momentum jumps; F = F_K + s_K(U*_K − U_K), K the side x/t = 0 lies in (s* ≥ 0: L) | the HLLC mass flux × side K's X — upwinded by s* | side K's, through U*_K's energy E_K/Σ_K + (s* − u_K)(s* + Π_K/(Σ_K(s_K − u_K))) |
| (a′) `hllcw` | (a) on free and edge faces, the held wall's mirror flux HLL's as §2.3.4 words it | as (a) | as (a) |
| (b) `cold=up` | HLL (M0-D282's what-if) | as today | HLL's, the downwind side's E taken at the upwind side's composition in its ε_cold |
| (c) `gshare=down` / `up` | (a), and §1.4.2's face work beyond the mean momentum booked whole to the cell the face's mass enters / leaves instead of shared by Σ (the measurement below pointed at it) | as (a) | as (a) |
| ref. `spec=hll` | HLL (M0-D283, reverted) | HLL's own formula on Σ X_i | HLL's |

## 1. Contacts on a strip (twin; 128 × 4 or 512 × 4 cells, leave edges, shipped constants, P4 + P8 only)
A composition jump under one pressure, Π = (1 + a) × the larger cold pressure: **shell** — Σ 414, X_Fe 0.75, X_n 0.25 | Σ 264,
X_Fe 0.32, X_Si 0.68 (M0-D282's worst face, a = 0.05); **fesi** — Σ 300 Fe | Σ 300 Si (a = 0.05); **hhe** — Σ 1 H | Σ 0.25 He
(a = 0.5). Width: cells with the marker species' φ in (0.01, 0.99) (a sharp step: 0); wiggle: max |Π/Π0 − 1| and max |u|/c
within 24 cells of the contact.

**At rest** (c·t = 200 at 1000 steps, 400 at 2000):
| pair, steps | today | (a) hllc | (b) cold=up | spec=hll |
|---|---|---|---|---|
| shell, 1000 | width 2 · wiggle 0.6–2.7 % · \|u\| 0.65–1.0 % c · **a cell at T_floor, floor_added 1.88 × 10⁴** | **width 0 · wiggle 0 · \|u\| 0 · T_min unchanged** | width 2 · wiggle 6.2–6.8 % · \|u\| 3 % c · T_min 34 → 1.9 | width 7 → 11 (grows) · wiggle ≤ 8.8 × 10⁻⁴ |
| fesi, 2000 | width 1 · wiggle 0.9 % · T_min 50.6 → 0.69 | width 0 · wiggle 0 | width 2 · wiggle 1.1–1.3 % | width 12 · wiggle 10⁻⁶ |
| hhe, 2000 | width 3 · wiggle 1.6 × 10⁻⁴ | width 0 · wiggle 0 | width 3 · wiggle 3.5 × 10⁻³ | width 12 · wiggle 4 × 10⁻⁵ |

Today's flux floors a resting composition contact by itself, with no gravity and no burning: M0-D282's mechanism (HLL moves mass
and energy across the jump while species stay with their side) shown on a strip.

**Moving** (Mach 0.3, 512 × 4, contact from x = 200, 500 steps, c·t 87 — before the edge's disturbance arrives):
| pair | today | (a) hllc | (b) cold=up | spec=hll |
|---|---|---|---|---|
| shell | width 7 · wiggle 1.9 × 10⁻⁴ | width 7 · wiggle 4.1 × 10⁻⁵ | width 7 · wiggle 5.1 × 10⁻⁴ | width 9 · wiggle 5.2 × 10⁻⁵ |
| hhe | width 8 · wiggle 1.2 × 10⁻⁴ | width 7 · wiggle 1.1 × 10⁻⁴ | width 8 · wiggle 1.1 × 10⁻⁴ | width 9 · wiggle 1.2 × 10⁻⁴ |

**A smooth composition extremum** (M0-D283's finding: shell's Σ 414 everywhere, a Gaussian of the Fe/n mix on the Fe/Si one,
σ = 6 cells, at rest, 2000 steps): the peak kept — today 1.0000, (a) 1.0000 (wiggle 7 × 10⁻¹⁵), (b) 0.9999 (wiggle 6.2 × 10⁻⁴),
spec=hll **0.906**.

**Sod** (scenes/sod.json's states, cold off, 400 × 4, t = 60, against reference::riemann): today L1/cell Σ 1.97 × 10⁻³, u 2.41 × 10⁻³,
Π 9.26 × 10⁻⁴; (a) 1.76 × 10⁻³, 2.38 × 10⁻³, 9.05 × 10⁻⁴; the contact's 10–90 % width 5 cells both — HLLC is correct, and
the same scheme on a moving contact.

## 2. The twin crop (M0-D282's windows: crop 336,336,128, 96 steps from each dump, `hold=shipped`)
floor_added over the crop per window:
| window | today | (a) hllc | (a′) hllcw | (b) cold=up | (c) hllc + gshare=down | hllc + gshare=up | spec=hll |
|---|---|---|---|---|---|---|---|
| 21,100 | 2.88 × 10⁵ | 1.46 × 10³ | 1.46 × 10³ | 0 | 1.59 × 10⁴ | 4.74 × 10³ | 0 |
| 21,430 | 1.67 × 10⁶ | 0 | 0 | 0 | 3.20 × 10⁴ | 2.46 × 10⁴ | 0 |
| 21,500 | 3.33 × 10⁵ | 3.09 × 10⁴ | 3.09 × 10⁴ | 1.32 × 10⁵ | 4.81 × 10⁵ | 2.35 × 10⁵ | 0 |
| 21,800 | 1.11 × 10⁶ | 1.62 × 10³ | 1.62 × 10³ | 1.07 × 10³ | 2.58 × 10⁴ | 9.56 × 10⁴ | 454 |
| 21,900 | 6.71 × 10⁵ | 4.66 × 10⁵ | 4.66 × 10⁵ | 4.18 × 10⁵ | 5.98 × 10⁵ | 5.98 × 10⁵ | 0 |
| 22,000 | 4.11 × 10⁵ | 2.55 × 10³ | 2.55 × 10³ | 1.83 × 10⁵ | 3.97 × 10⁵ | 4.78 × 10⁵ | 43 |
| 22,100 | 3.57 × 10⁵ | 4.09 × 10⁵ | 4.09 × 10⁵ | 3.48 × 10⁵ | 5.04 × 10⁵ | 6.04 × 10⁵ | 0 |
| 22,300 | 9.42 × 10⁴ | 1.76 × 10⁵ | 1.80 × 10⁵ | 591 | 6.24 × 10⁵ | 6.20 × 10⁵ | 2.23 × 10⁴ |
| 22,600 | 5.79 × 10⁴ | 2.00 × 10⁵ | 2.01 × 10⁵ | 2.34 × 10⁴ | 5.51 × 10⁵ | 5.48 × 10⁵ | 2.04 × 10⁴ |
| 23,000 | 3.98 × 10⁴ | 2.26 × 10⁵ | 2.23 × 10⁵ | 6.58 × 10⁴ | 5.66 × 10⁵ | 3.98 × 10⁵ | 3.74 × 10⁴ |
| 24,000 | 7.38 × 10⁴ | 3.06 × 10³ | 3.06 × 10³ | 6.29 × 10⁴ | 1.39 × 10⁵ | 1.62 × 10⁵ | 8.62 × 10⁴ |
| **sum 21,100–22,100** | 4.83 × 10⁶ | **9.11 × 10⁵ (19 %)** | 9.11 × 10⁵ | 1.08 × 10⁶ (22 %) | 2.05 × 10⁶ | 2.04 × 10⁶ | 497 |
| **sum 22,300–24,000** | 2.66 × 10⁵ | **6.05 × 10⁵ (228 %)** | 6.10 × 10⁵ | 1.53 × 10⁵ (57 %) | 1.88 × 10⁶ | 1.73 × 10⁶ | 1.66 × 10⁵ |

today, cold=up and spec=hll repeat M0-D282's columns exactly. The held wall's flux is not a part: (a′) = (a) to 2 %. Booking the
face work to one side, (c), floors 2–7× more than the Σ share in every late window, whichever side: not a candidate. With HLL
and gshare=down (`based`) it is worse still (7.9 × 10⁶ over the windows).
**The late windows under (a):** the floored cells are the dense, cold free cells beside the held centre (23,000: (64,62) Σ 558,
(63,63) Σ 486, (65,63) Σ 508, each T_floor, beside thin hot cells at T ≈ 360), their leading loss §1.4.2's face work beyond the
mean momentum (`g-work-diff` −2.2 × 10³ per unit mass per t.u. on (64,62)), as it leads today's floored cells too
(−1.4 × 10⁶ to −5.0 × 10⁶ over a window's floored cells). Under HLL the jump's numerical heat conduction from the hot cells fed
those cells. HLLC conducts no heat across a contact. Not split further: the floored cells differ between the runs (R22).

## 3. The GPU Repro (RTX 5090): the Massive from M0-D237's s_21000 to 26,000, 100-step dumps
| reading | today (build/d281/after) | (a) hllc (build/d284/after) | (b) cold=up (build/d284/after_cu) | spec=hll (build/d283/after) |
|---|---|---|---|---|
| floor_added 21,100–21,400 | 9.12 × 10⁵ | 3.38 × 10⁴ | 4.94 × 10⁵ | 0 |
| 21,400–21,600 | 1.84 × 10⁶ | 6.68 × 10⁴ | 3.52 × 10⁵ | 3.58 × 10³ |
| 21,600–22,400 | 3.48 × 10⁶ | 1.95 × 10⁶ | 1.53 × 10⁶ | 1.71 × 10⁵ |
| 22,400–26,000 | 1.38 × 10⁶ | **5.47 × 10⁶** | 2.51 × 10⁶ | 3.86 × 10⁴ |
| **21,400–26,000** | **6.70 × 10⁶** | **7.48 × 10⁶ (112 %)** | **4.38 × 10⁶ (65 %)** | 2.13 × 10⁵ (3.2 %) |
| core_collapse · supernova (100-step cadence) | 21,500 · 21,600 | 21,100 · 21,200 | 21,100 · 21,200 | 21,100 · 21,200 |
| neutron_star | 25,800 | 25,400 | 25,200 | 25,300 |

M0-D282's window method (each GPU interval × its window's ratio) estimated (a) at 77–80 % and (b) at 35–37 %; the GPU reads
112 % and 65 %. The late floor moves with the trajectory, and the method does not follow it.

## 4. Whole lives (RTX 5090): the Massive from scratch to core_collapse, 1000-step dumps
Centre (densest cell) X_H, and the stages from the last dump's observers:
| step | today¹ | (a) hllc (build/d284/massive) | (b) cold=up (build/d284/massive_cu) | spec=hll (build/d283/massive) |
|---|---|---|---|---|
| 10,000 | 0.312 | 0.317 | 0.314 | 0.603 |
| 14,000 | 0.083 | 0.099 | 0.104 | 0.434 |
| 17,000 | 0.0092 | 0.041 | 0.057 | 0.303 |
| 18,000 | 5.0 × 10⁻⁴ | 0.029 | 0.083 | 0.274 |
| 19,000 | 2.0 × 10⁻⁴ | 0.011 | 0.112 (held, X_O 0.67) | 0.268 |
| 20,000 | 0.059 (infall) | 0.035 (infall) | 0.112 (held) | 0.265 |
| iron_core | 17,516 | **19,784** | **none** (no o_burn, si_burn) | none |
| core_collapse, its mass | 21,432, 5,809 sb | 20,640, 6,239 sb | 22,048, 5,705 sb | 20,896, 8,297 sb |
| floor_added by 20,000 | 5.35 × 10⁵ | 4.13 × 10⁵ | 5.73 × 10⁵ | −810 |
¹ M0-D237's run (build/m0-d237/massive), the life M0-D283 compared against; today's tree differs from it in later blocks'
changes (M0-D273 … M0-D281), not in P4's flux.
(a)'s stages: protostar 33 → main_sequence 721 → he_core 10,784 → o_burn 15,464 → si_burn 17,224 → iron_core 19,784 →
core_collapse 20,640. Continued from its s_20000 (100-step dumps, build/d284/life2): core_collapse 20,700 → supernova 20,800 →
neutron_star 25,100, floor_added 1.02 × 10⁷ over 20,700–25,600 (2.5, 3.0, 2.2, 1.5 × 10⁶ per 1000 steps).
(b)'s stages: protostar 33 → main_sequence 721 → he_core 10,752 → core_collapse 22,048 — the centre stalls oxygen-rich (X_O 0.67, X_Si 0.11, Σ 299), is held from 19,000 on (its state frozen in the dumps) while the H around it climbs back to X_H,c 0.11; the collapse comes with no iron. (b) is not a whole-life candidate.

## Reading
- **(a) HLLC is the form that keeps a contact.** A resting composition jump stays a step, to f64 rounding: no width, no pressure
  wiggle, no floor. Today's flux floors that contact alone, and cold=up (b) keeps it 2 cells wide but wiggles 6–7 %. Mass,
  species and energy cross together, side K's, so the mechanism M0-D282 found has no room. A smooth composition extremum is kept,
  so M0-D283's whole-star mixing does not come back: the life tracks today's, iron_core is reached, and the main sequence's
  X_H,c is within 0.005 of today's to step 10,000. The burst floor of the twin's early windows and of the Repro's 21,100–21,600 goes
  (1.0 × 10⁵ against 2.75 × 10⁶).
- **What (a) uncovers:** the post-collapse floor is higher (Repro 22,400–26,000: 5.47 × 10⁶ against 1.38 × 10⁶; its own life
  1.02 × 10⁷ over 4,900 steps). On the twin the floored cells are dense, cold free cells beside the held centre, led by §1.4.2's
  face work beyond the mean momentum, shared by Σ, which HLL's numerical heat conduction had been paying. That is a second term,
  outside the face flux's form. The one fix this block measured for it, booking the face work to one side, made it worse.
- **(b) cold=up** halves the early burst on the GPU (21,100–21,600: 8.5 × 10⁵ against 2.75 × 10⁶), raises the late floor less
  than (a) (2.51 × 10⁶), totals 65 % — but its whole life from scratch fails: the centre stalls oxygen-rich and is held, no o_burn, si_burn or iron_core, core_collapse at 22,048 without iron. Its contact is today's or worse (2 cells, wiggle 6–7 %).
