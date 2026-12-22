# The post-collapse floor beside the held core: §1.4.2's face work, its share measured (M0-D286)

Box: linux-pc (hostname laserax-ai), 2026-12-20/21. Twin: CPU f64, M0-D284's probe copied to build/d286/probe (git-ignored),
its HLLC species line set to the tree's form (M0-D285), so `flux=hllc` is bit for bit today's twin (`CHECK … 0 of 229376 plane
values differ`), plus two what-ifs (`dshare=cap`, `rel=`) and a SPLIT line. GPU: NVIDIA GeForce RTX 5090 (Vulkan), from a scratch
copy of the tree (/home/ybelanger/private/sr-d286-scratch, `tools/pb/scratch_copy.sh`) whose hydro.rs `face_work` (env
`D286_MODE`) and hydro.wgsl `face_work` (a `D286_MODE` constant, one binary per mode in build/d286/bin) alone were changed; mode 0
is bit for bit the build (the Repro's s_26000.bin `cmp`-equal to build/d285/after's). Nothing in the tree was changed. Every run:
logs/M0-D286.log.

## The candidates (the cost D + c left after the relative motion, §0.5 [M0-D68])
| id | the rest of a cost | 
|---|---|
| base | shared by Σ (shipped, §0.5 [M0-D68]) |
| heat | shared by the two cells' heat above their floors at the step's start, A = Σ(ε_th − T_floor/μ) (M0-D282's `dshare=heat`); Σ when neither has any |
| cap | Σ share, each side's part capped at ¼ of its A, the excess to the other side up to its ¼, what neither can take by Σ |
| rel1 | the relative motion may pay its whole kinetic energy ½Δu²/(1/Σ_l + 1/Σ_h) before the Σ share (shipped: half) |
| caprel | cap and rel1 together |
| down / up | the rest booked whole to the cell the mass enters / leaves (M0-D284's (c)) |
| Σu·g | no D: each cell keeps ½Δt·p·Δφ per face, which sums to the time-centred Σu·g (§1.4.2 before §0.5 [M0-D64]) |

## 1. The term split on the build's trajectory (twin crop 336,336,128, 96-step windows, `hold=shipped`)
R = the build's Repro (build/d285/after), L = HLLC's own life (build/d284/life2, bit for bit the build's). Floored cells Σ ≥ 10:
| window | cells | heat held at window start | face-work D share (all costs) | floor | 
|---|---|---|---|---|
| R 21,800 | 8 | 1.27 × 10⁵ | −3.64 × 10⁶ | 2.19 × 10⁵ |
| R 22,200 | 8 | 4.17 × 10⁴ | −2.45 × 10⁶ | 2.08 × 10⁵ |
| R 22,600 | 3 | 4.85 × 10⁴ | −1.99 × 10⁶ | 2.21 × 10⁵ |
| R 23,000 | 5 | 9.85 × 10⁴ | −3.88 × 10⁶ | 5.12 × 10⁵ |
| R 23,500 | 4 | 1.32 × 10⁴ | −4.91 × 10⁵ | 5.07 × 10³ |
| R 24,000 | 7 | 5.59 × 10⁴ | −1.58 × 10⁶ | 1.43 × 10⁵ |
| R 24,600 | 8 | 2.24 × 10⁴ | −9.76 × 10⁵ | 5.06 × 10⁴ |
| L 20,200 | 15 | 1.52 × 10⁵ | −8.14 × 10⁵ | 2.54 × 10⁵ |
| L 21,200 | 11 | 7.64 × 10⁴ | −2.63 × 10⁶ | 3.10 × 10⁵ |
| L 21,800 | 9 | 3.42 × 10⁴ | −1.58 × 10⁶ | 6.10 × 10⁴ |
| L 22,400 | 6 | 1.31 × 10⁵ | −3.08 × 10⁶ | 1.20 × 10⁵ |
| L 22,800 | 9 | 3.13 × 10⁴ | −2.15 × 10⁶ | 1.69 × 10⁵ |
| L 23,600 | 6 | 145 | −9.75 × 10⁵ | 3.06 × 10⁴ |
| L 24,400 | 1 | 0.03 | −4.84 × 10⁵ | 2.05 × 10⁴ |
| L 25,200 | 5 | 2.63 × 10⁴ | −9.65 × 10⁵ | 6.16 × 10⁴ |
The floored cells pay a D share **10–40× the heat they hold** (in every window the share is a cost); P4's other parts pay most of
it back, and P8 refills 5–30 %. **Causal, on the in-tree repro** (the scratch twin's held_core `disk_m900_rests_held`): the cost
dropped (not energy-conserving, a diagnostic) floors −0.95, D dropped whole −1 × 10⁻⁴, against 942: the face work's cost is the
whole of that floor.

## 2. Each candidate's floor
| reading | base | heat | cap | rel1 | caprel | down | up | Σu·g |
|---|---|---|---|---|---|---|---|---|
| twin crop, R's 7 windows | 1.47 × 10⁶ | 26 % | 30 % | 58 % | 19 % | 376 % | 211 % | — |
| twin crop, L's 8 windows | 1.06 × 10⁶ | 26 % | 34 % | 83 % | 36 % | 551 % | 235 % | — |
| GPU Repro 21,100–26,000 | 7.52 × 10⁶ | **4.43 × 10⁶ (59 %)** | 4.93 × 10⁶ (66 %) | 3.00 × 10⁶ (40 %)¹ | 3.64 × 10⁶ (48 %)¹ | — | — | 0 |
| GPU life 20,100–25,600 | 1.12 × 10⁷ | **1.80 × 10⁶ (16 %)** | 5.53 × 10⁶ (49 %) | 6.03 × 10⁶ (54 %) | 6.31 × 10⁶ (56 %) | — | — | 0 |
| energy invariant over the Repro / life, of \|W\| | −2.7 / −4.8 × 10⁻⁶ | −3.7 / −2.6 × 10⁻⁶ | −5.1 / −2.7 × 10⁻⁶ | −0.5 / −2.6 × 10⁻⁶ | −0.6 / −3.6 × 10⁻⁶ | — | — | **+24.7 / +24.7** |
| core_collapse, Repro / life | 21,100 / 20,700 | 21,100 / 20,400 | 21,100 / 20,400 | 22,400 / 21,000 | 22,700 / 21,000 | — | — | 22,300 / 21,700 |
| held_core disk_m900 (twin; bound 10, HLL 4.05) | 942 | 184 | 213 | 648 | 883 | — | — | −1 × 10⁻⁴ |
| held_core dab rim d 7/8/9 (twin; bound 4) | 2.61/2.74/6.86 | 2.76/2.86/6.62 | 2.72/2.86/6.71 | 3.46/2.25/5.71 | 3.54/2.51/6.06 | — | — | 1.34/0.42/6.91 |
| jeans (GPU; J ≤ 1.01 × start) | GO, Σ_max 106.034 | GO, ×1.0000, Σ_max 113.466 | GO, ×1.0000, Σ_max 106.033 | — | — | — | — | — |
¹ its collapse 1,300–1,600 steps later, so its post-collapse span is shorter.
disk_m1800 is GO in every mode (floor ≈ −6 × 10⁻⁴). down/up were measured on the twin alone: 2–5× the base, as M0-D284 found on
HLL's trajectory, not offered. Σu·g's zero floor is energy made outright, 24.7 |W| over 5,000 steps (§0.5 [M0-D64]'s defect
back, larger under HLLC), not offered.

## Reading
- **The term:** §1.4.2's face work beyond the mean momentum (§0.5 [M0-D68]'s D), shared by Σ, falls on the dense cold free cells
  beside the held core, which hold a tenth to a fortieth of it as heat. HLL's numerical heat used to pay it; HLLC conducts none.
- **Heat share** is the best measured form: the Repro's floor 59 %, the life's 16 %, the twin windows' 26 %, disk_m900 942 →
  184, jeans still GO (J × 1.0000 — §0.5 [M0-D68]'s objection to heat shares does not come back, the relative motion paying first),
  the invariant unchanged. **Cap** leaves today's numbers wherever the Σ share is affordable (jeans to 10⁻⁶) but does less (66 %,
  49 %, 213). **rel1** pays most on the Repro but moves the collapse by 1,300 steps and does least on disk_m900.
- **What no share reaches:** held_core stays red under every energy-conserving form. disk_m900 is a cold CO disk with almost no
  heat anywhere, so a share can only move the cost between cold cells; its rest is the D a resting HLLC disk keeps charging (its
  floor goes to 0 only when D is not charged). **The dab's rim is not this term**: d 9 reads 5.7–6.9 sb in every mode, with D
  dropped too (6.91), and its floor is ≈ 0 — HLLC piles the infall at the held core's rim, a second thread.

## Not measured
- The life from scratch under any candidate (the life is the continuation from the build's s_20000, as M0-D284's life2).
- stages, ledger, collapse and the other scopes under a candidate: owed to the build.
- Why a resting HLLC disk keeps a net D cost (the hydrostatic balance of the predictor's half kick against s*): not split.
