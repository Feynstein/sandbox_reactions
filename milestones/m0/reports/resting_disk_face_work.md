# The resting cold disk's face work under HLLC: the split and the candidates (M0-D287)

Box: linux-pc (hostname laserax-ai), 2026-12-21. Twin: CPU f64, a scratch copy of the tree (/home/ybelanger/private/sr-d287-scratch,
`tools/pb/scratch_copy.sh`) whose hydro.rs alone took a probe (per-face and per-cell sums, env-gated) and what-ifs (env `D287_MODE`,
`D287_FLUX`, `D287_K`, `D287_SLIP`), floors.rs a per-cell floor sum; with no env set, bit for bit the tree. GPU: NVIDIA GeForce RTX 5090
(Vulkan), the same copy's hydro.wgsl with three constants (`D287_FLUX`, `D287_MODE`, `D287_K`), one binary per candidate in
build/d287/bin; `base` (all 0) is bit for bit the build (the Repro's s_26000.bin `cmp`-equal to build/d286/after's). Nothing in the
tree was changed for §§ 1–3 (§ 4 is the build). Every run: logs/M0-D287.log; the run outputs build/d287/ (git-ignored).

## 1. The split (twin, held_core's disk_m900: the cold C/O SCF disk at M 900, 64 × 64, bounce, gravity and hydro, 16 held cells)
Over steps 1,000–10,000 on the build (heat share, HLLC) — floor_added 184:
| term | sum over the window |
|---|---|
| D = Δt(q − ½(p_l + p_h))Δφ, all faces | −8.90 × 10⁴ (costs −8.96 × 10⁴, gains +575; 473,804 cost / 175,002 gain face-steps) |
| Δt·q·Δφ (the work the mass flux did) | −72 |
| Δt·½(p_l + p_h)·Δφ (the work the half-step momenta claimed) | **+8.90 × 10⁴** |
| c (paid by the relative motion, §0.5 [M0-D68]) | 692 |

**Where it lands.** The disk is a 4 × 4 held core (Σ 15.8–115) with one ring of free cells (Σ 0.3–1.9) and vacuum (10⁻⁸) beyond.
Every face with a cost sits on that ring: the 16 worst are the faces between ring cells and the ring cells' faces to the
next ring, each a cost in **9,000 of 9,000 steps**, D ≈ −1.04 per step on the worst (x face (32,34)→(33,34): Σ D −8.41 × 10³,
Σ Δt·q·Δφ +1.23, Σ Δt·½(p_l + p_h)·Δφ +8.41 × 10³). The ring cells slide along the held core toward its axes (u up to ±3) and
meet at stagnation faces where HLLC's s* is 0 and no mass crosses (q ≈ 0 in every step); the floored cells are the ring's eight
corner-adjacent cells (25–40 each, 140 of the 184) and their neighbours.

**s* against the predictor's kick.** The half-step momenta that claim the work come from the predictor's half kick on cold free
cells whose pressure cannot balance gravity's pull along the core's surface; HLLC holds the stagnation with no dissipation, so
the claim recurs every step and no mass ever moves. Stopping every free cell beside the core after each step (a no-slip wall,
`D287_SLIP=noslip`) leaves D at −4.98 × 10⁴ and the floor at 178: the half kick alone, from rest, makes the claim. Under the
heat share the claim's cost lands on whichever cell holds heat (the thin corner cells, w = 1.000 in the traced face), which
cannot pay it: P8 refills them. Under Σ the dense ring cells pay it (942).

## 2. The candidates on disk_m900 (twin; bound 10)
| id | face flux | a cost's rest shared by | disk_m900 |
|---|---|---|---|
| base | HLLC | heat (shipped, §0.5 [M0-D286]) | 184 |
| sig | HLLC | Σ (§0.5 [M0-D68], M0-D285's) | 942 |
| claim | HLLC | the cells' own claims ½Δt·p·Δφ > 0 (each pays back what its momentum claimed), after the relative motion | 1,206 (1,000–5,000; ≈ 0 after 6,000) |
| claimnc | HLLC | claims, no relative-motion payment | −1.4 × 10⁻⁴ |
| claimx | HLLC | claims for the claimed part, heat for Δt·q·Δφ < 0 | 11.9 |
| nod (diagnostic) | HLLC | D not charged (not energy-conserving) | −1.1 × 10⁻⁴ |
| hll | HLL everywhere (M0-D285's before) | heat / Σ | 117 / 4.04 |
| hllconv | HLL on a supersonically converging face (u_L − u_R > max c) | heat / Σ | 337 / 940 |
| hllcomp | HLL on a converging face (u_L − u_R > k·max c), k = 0 | heat / Σ / claim | 103 / 4.05 / 3.65 |
| hllcomp, k sweep | as above, Σ | — | k 0.01: 4.06 · 0.03: 819 · 0.1: 877 · 0.3: 1,158 · 1: 944 |
| hllcomp by side | gas faces only / vacuum-edge faces only, Σ | — | 4.05 / 944 |
| hllsame | hllcomp k 0.01 on faces whose composition agrees (max ΔX ≤ 10⁻³), Σ | — | 4.06 (C/O alone) |
| near_sig | HLL on a converging face **beside the held core** (either cell has a held face-neighbour), k 0.01 | Σ | 4.07 |
| near_heat | as near_sig | heat | 93.7 |
| **near_nearsig** | HLL on a converging face beside the held core, k 0 (k 0.01: 4.07; k 0.03: 819) | **Σ on a face beside the held core, heat elsewhere** | **4.07** |
| noslip | HLLC, every free cell beside the core stopped after the step | heat | 178 |

## 3. Every candidate offered or carried to the GPU (RTX 5090)
Repro = M0-D237's s_21000 → 26,000 (floor_added 21,100–26,000, as M0-D286); life = HLLC's life from build/d285's s_20000 →
25,640 (20,100–25,600). Twin held_core = its 14 twin cases.
| id | GPU disk_m900 (bound 10) | Repro | life | jeans (GPU) | twin held_core | energy invariant R / L (\|W\|) |
|---|---|---|---|---|---|---|
| base (the build) | **non-finite at step 1,920, cell (29, 33), E** | 4.43 × 10⁶ | 1.80 × 10⁶ | GO, Σ_max 113.466 | 12/2 (disk_m900 184, dab rim d 9 6.62) | −3.7 / −2.6 × 10⁻⁶ |
| claim | — | **2.62 × 10⁶ (59 %)** | 3.65 × 10⁶ (203 %) | — | 11/3 (+ iron dab: floor 114, bound 23) | +5.9 × 10⁻⁸ / −5.3 × 10⁻⁷ |
| claimnc | 4.7 × 10⁻⁵ | 3.09 × 10⁶ (70 %) | 3.34 × 10⁶ (186 %) | **NO-GO: J 0.865 (≤ ¼, ≤ 1.01 × 0.1286)** | 12/2 (iron dab 56; dab d 9 8.55) | −1.2 × 10⁻⁹ / −2.6 × 10⁻⁶ |
| hllcomp k 0, heat | — | 5.26 × 10⁶ (119 %) | 2.83 × 10⁶ (157 %) | — | 13/1 (disk_m900 103) | −3.1 / −5.1 × 10⁻⁶ |
| hllcomp k 0, Σ | — | 7.40 × 10⁶ (167 %) | — | — | **14/0** | −5.9 × 10⁻⁷ |
| hllcomp k 0, claim | — | 7.77 × 10⁶ (175 %) | — | — | 13/1 (iron dab 125) | −6.3 × 10⁻⁷ |
| hllcomp k 0.01, Σ | 4.05 | 6.11 × 10⁶ (138 %) | 4.27 × 10⁶ (237 %) | GO, J ≤ 0.129 | 13/1 (dab d 8–9 5.26 / 6.00) | −3.1 / −2.9 × 10⁻⁶ |
| hllsame k 0.01, Σ | — | 6.75 × 10⁶ (152 %) | 1.55 × 10⁷ (860 %) | — | 13/1 (dab d 8–9 5.26 / 6.00) | −1.9 / −4.4 × 10⁻⁶ |
| near_sig k 0.01 | 4.05 | **1.99 × 10⁶ (45 %)** | 4.73 × 10⁶ (263 %) | GO, Σ_max 106.034 | 13/1 (dab d 9 7.00) | −1.5 / −2.1 × 10⁻⁶ |
| near_nearsig k 0.01 | 4.05 | 3.20 × 10⁶ (72 %) | 2.87 × 10⁶ (160 %) | GO, identical to base | 13/1 (dab d 9 6.54) | −3.2 / −3.4 × 10⁻⁶ |
| **near_nearsig k 0** | **4.05** | **2.99 × 10⁶ (67 %)** | **3.10 × 10⁶ (172 %)** | **GO, identical to base** | **13/1 (dab d 9 6.41)** | −2.3 / −2.2 × 10⁻⁶ |
Repro + life: base 6.23 × 10⁶; near_nearsig k 0 6.08 × 10⁶ (98 %), k 0.01 6.07 × 10⁶, near_sig 6.72 × 10⁶, claim 6.27 × 10⁶,
claimnc 6.43 × 10⁶, hllcomp k 0.01 Σ 1.04 × 10⁷. Spans: build/d287/gpu/*.log and logs/M0-D287.log (`spans.py`).
near_nearsig on the GPU, both k: held_core 31/2 (the dab's rim alone, twin and GPU: d 9 6.41 / 6.55 sb — M0-D288's thread;
the build reads 29/4), sod 19/0, jeans 6/0 (bit for bit the build's Σ_max and J: no held core there). hllcomp k 0 smeared
the GPU's resting composition contact (|ΔX| 0.31) and broke its rows' and axes' symmetry (f32 noise reads as compression);
k 0.01 restores sod 19/0 on the GPU — near the held core alone, k 0 changes nothing on sod.

## Reading
- **The term:** the work the half-step momenta claim, ½Δt(p_l + p_h)Δφ, on faces of the ring beside the held core where no mass
  moves — the predictor's half kick on cold cells that cannot hold themselves up along the core's surface, held at HLLC's
  stagnation with no dissipation. The cost is real energy bookkeeping (the claim is paid to the cells' E each step); its
  distribution is what floors.
- **Shares alone** cannot fix it without breaking something measured: paying the claim back by its claimants holds the disk only
  without M0-D68's relative motion, which brings jeans' entropy loss back (J 0.865); with it, the disk's transient floors 1,206.
- **Dissipation at the stagnation fixes it**: HLL on the barely converging gas faces (k < 0.03 of c) turns the ring's standing
  motion into heat the ring then holds (disk 4.05, GPU and twin). Everywhere, HLL brings M0-D282's composition-contact floor back
  in the collapse (Repro 138–175 %); confined to the faces beside the held core it does not.
- **near_nearsig** (HLL on a converging face beside the held core; the cost's rest by Σ on those faces, by heat elsewhere): the
  only form measured GO on disk_m900 twin and GPU with jeans, sod and the iron dab GO, the Repro 67 %, the life 172 %, the sum 98 %;
  it also clears the build's non-finite GPU disk_m900. Its life floor is the regression: post-collapse 3.09 × 10⁶ against the
  heat share's 1.77 × 10⁶.

## Not measured
- stages, ledger, collapse, latch, burn_cell, edges under a candidate: owed to the build (ledger and collapse have no held core,
  so near_nearsig cannot reach them; latch's Massive does).
- The life from scratch under any candidate (the life is the continuation from s_20000, as M0-D284/D286).

## 4. The build (the lead's pick, 2026-12-21: «Near-core HLL + Σ (Recommended)» = near_nearsig at k 0)
In the tree: hydro.rs (`beside`, `hll(…, near)`, `face_work(…, near)`, 2 new twin tests), hydro.wgsl (`beside_held`, the same),
plants `near-hll-off` and `near-share-heat` (new), six re-cut on the new lines (face-work-mass-share, held-wall-pressure-only,
held-wall-gpu-pressure-only, hll-for-hllc, hll-swap, ledger-cell-grav-work), contract §0.5 [M0-D287]. On linux-pc (laserax-ai),
RTX 5090:
- face_work 5/0 GO; `--redarm face_work` 3/3 red (face-work-mass-share 2 failed, near-hll-off 1, near-share-heat 1).
- held_core 31/2 NO-GO: disk_m900 4.0714 (twin) / 4.0474 (GPU), disk_m1800 −6.2 × 10⁻⁴, the iron dab GO on both; the two red are
  the walk's dab rim at d 9 6.409 / 6.408 sb (bound 4), M0-D288's.
- sod 19/0, riemann 8/0, edges 7/0, ledger 8/0, collapse 6/0, burn_cell 22/0, jeans 6/0, build 2/0: GO.
- latch 6/1 NO-GO: with_the_slow_down_off_the_frames_run_whole_through_the_collapse_and_stay_at_max panics in `resume_records`
  (bench's end-of-run dump on a step whose P5 is carried over); with both near plants applied it passes 1/0 — the trajectory
  moved onto a latent bench defect, filed as M0-D289.
- Not run: held_core's red-arm (its ~20 plants one at a time, past 10 min: the re-cut ones `arm owed` to the phase-closing V;
  the two new plants are shown red in face_work), stages (~42 min, the lead's).

[ALREADY RUN — FAIL (6/1, the slow-down-off case; logs/M0-D287.latch.log) on linux-pc]
```
python3 tools/pb/verify.py latch --task M0-D287
```
[ALREADY RUN — PASS (1/0 with near-hll-off + near-share-heat applied; logs/M0-D287.latch_probe.log) on linux-pc]
```
bash tests/gpu.sh latch physics with_the_slow_down_off_the_frames_run_whole
```
~42 min — basis: M0-D281's stages run on linux-pc, 2026-12-20
[NOT RUN — for you]
```
python3 tools/pb/verify.py stages --task M0-D287
```
