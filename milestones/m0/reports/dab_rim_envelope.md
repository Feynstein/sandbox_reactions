# The walk's dab under HLLC: the rim's d 9 is the fallback's hot envelope, one cell further in (M0-D288)

Box: linux-pc (hostname laserax-ai), 2026-12-21. Twin: CPU f64. GPU: NVIDIA GeForce RTX 5090 (Vulkan). Probe: a scratch copy of
the tree (/home/ybelanger/private/sr-d288-scratch, `tools/pb/scratch_copy.sh`), where hydro.rs gained an env switch on the face
flux (`D288_FLUX`: "" the tree; `hll` HLL on every face; `conv` HLL on every converging face; `vac:<s>` the tree plus HLL on
a converging face whose thinner side has Σ < s), a Δt·flux accumulator per face, and mod.rs gained the state after P4, P5,
P6 and P8. held_core.rs gained `d288_probe`: the dab's +x row d 3–14, every step, and whole planes and T at steps 100–305.
hydro.wgsl got one constant, `D288_CONV`, for the GPU's `conv`. With every switch off the scratch reads the tree bit for bit
(rim 1.824 / 2.282 / 6.409 sb, as the tree's own run). Nothing in the tree was changed. Every run is in
logs/M0-D288.log; the CSVs, dumps and scripts are in build/d288/ (git-ignored).

The tree is M0-D287's build: HLLC, with HLL on a converging face beside the held core and a cost's rest there shared by Σ.
The dab is held_core's `the_walks_dab_rests_on_its_held_core`. It starts with d ≤ 5 held, d 6–8 painted and fading, and d ≥ 9
vacuum (Σ 10⁻⁸). The rim is d 7–9 on the +x axis at step 305, with a bound of 4 sb. U_th = Σε_th, unfloored.

## 1. Where d 9's heat comes from (twin, the +x row, steps 50–305)
| cell | ΔU_th by P4 | by P5 | by P6 / P8 | mass through its x faces (in − out) | T at 305 |
|---|---|---|---|---|---|
| tree d 8 | +6.08 | +1.88 | 0 / 0 | −0.68 + 0.54 | 2.28 |
| tree **d 9** | +3.58 | **+8.82** | 0 / 0 | −0.54 + 0.97 | **6.41** |
| tree **d 10** | **+22.72** | **−15.78** | 0 / 0 | −0.97 + 0.81 | 8.19 |
| HLL d 8 | +6.01 | +0.07 | 0 / 0 | −1.60 + 1.49 | 1.75 |
| HLL d 9 | +4.28 | +0.73 | 0 / 0 | −1.49 + 1.12 | 2.40 |
| HLL d 10 | +0.08 | +3.39 | 0 / 0 | −1.12 + 0.66 | 3.89 |
- **The source is d 10, and the carrier into d 9 is P5.** P4 heats d 10 by 22.7 and P5, the heat pass, carries 15.8 of that out of it, 8.8 into d 9.
  P6 and P8 add nothing: the floor is not involved (floor_added −1.72 over the window).
- **d 10's P4 heat is the fallback's stopping heat.** At step 25 the painted edge's own heat has thrown gas outward
  (d 10 u +9.7, d 11 +11.4). It falls back (d 10 u −5.45 by step 120) and stops on the layer below between steps 121 and 195
  (u −5.45 → +0.35). Over those steps P4 heats d 10 by +20.2 (HLL +4.1 for the same stop, −4.36 → +0.03). Gas stopped from u
  holds ε ≈ ½u², T = ε·μ = u²/4 sb for H (1/μ = 2); u 5.5 gives 7.6 sb, and d 10 reads 8.7–9.3 at steps 150–165. From step
  240 the hot gas keeps falling at u −0.88 into denser layers (d 11 Σ 0.21 → d 10 0.52 → d 9 1.11): P4 +4.7 at d 10, P5 −3.9.
- **HLL's own heat flow.** Under HLL the same fallback heats the layer below instead. Its energy flux through d 9's faces is
  4× the tree's (126 against 29 in through x−), and it moves 3× the mass (1.49 against 0.54). The envelope's base sits at
  d 10–11, cooler (3.9 / 5.6 sb), with d 6–7 hotter (6.39 / 3.16 against 4.88 / 1.82).

## 2. The ring as a whole (twin, step 305)
| annulus | tree mass · ⟨T⟩_m · T_max · cells > 4 sb | HLL | conv (HLL on every converging face) |
|---|---|---|---|
| d 6 | 257.7 · 2.60 · 6.50 · 28/40 | 252.0 · 3.84 · 10.69 · 28/40 | 252.0 · 3.82 · 9.60 · 28/40 |
| d 7 | 136.6 · 2.97 · 4.18 · 12/40 | 132.5 · **5.39 · 7.87 · 20/40** | 132.7 · 5.21 · 7.01 · 20/40 |
| d 8 | 105.8 · 3.43 · 5.64 · 12/48 | 108.8 · 3.81 · 6.14 · 28/48 | 108.9 · 3.64 · 5.37 · 28/48 |
| d 9 | 77.0 · **6.88 · 7.70 · 68/68** | 88.8 · 3.92 · 5.67 · 32/68 | 88.2 · 3.93 · 5.75 · 32/68 |
| d 10 | 30.3 · 7.86 · 8.19 · 56/56 | 33.1 · 4.98 · 6.10 · 52/56 | 32.7 · 5.18 · 6.56 · 56/56 |
| d 11–13 | 7.7–7.0 | 6.1–5.7 | 6.2–5.8 |
| **ring 6.5 ≤ d < 9.5** | **⟨T⟩_m 4.06, T_max 7.70, 92/156 > 4 sb, U_th 1,297** | **4.47, 7.87, 80/156, 1,476** | 4.35, 7.01, 80/156, 1,434 |
- The ring is **cooler** under the tree than under HLL: less heat (1,297 against 1,476) and a lower mass-weighted T. HLL's
  ring has as many hot cells (max 7.87; 20 of d 7's 40 cells over 4 sb). Under HLL and conv the +x axis cells at d 7–9 sit on
  cold ones and miss them; under the tree the whole d 9 annulus is hot (68 of 68), the axis cell with it. The four axis cells
  read the same in every form (the dab's 4-fold symmetry).
- The tree's ring hottest over time is 3.53, 8.63, **9.67**, 8.51, 7.70 at steps 100, 150, 200, 250, 305. HLL's is 4.34,
  4.84, 7.65, 6.88, 7.87. The envelope's infall reaches 7–9 in every form (d 6.5–16, Σ ≥ 10⁻³); its stopping heat is
  12–20 sb.
- What leaves (GPU ledger, steps 50–305): the tree's Δ(E + W) is −502.3, left 501.3, created −1.02. HLL's (M0-D279's run)
  is −64.1, left 66.5. That is the hotter envelope radiating, not energy made.
- **Reading:** the rim's d 9 is the base of the fallback's shock-heated envelope. HLLC keeps the contact between that hot
  thin gas and the cold layer below it sharp at d 8½. HLL conducted the envelope's heat into the layer, numerically, and its
  base sat at d 10. P5 carries the heat into d 9 physically. The bound, on three cells of one axis, grades where the
  envelope's base lands, not how much heat the rim holds.

## 3. The candidates
Repro: M0-D237's s_21000 → 26,000. Life: HLLC's life from build/d285's s_20000 → 25,640. Both are floor_added over the span
named, with the first span (the collapse) in brackets. The tree's Repro and life are M0-D287's runs of the build's form
(build/d287/gpu/R_ and L_near_nearsig_k0), not re-run.
| id | twin dab rim d 7/8/9 · ring's hottest | GPU dab rim · ring · created | Repro 21,100–26,000 (21,100–21,400) | life 20,100–25,600 (20,100–20,700) |
|---|---|---|---|---|
| **tree** | 1.824 / 2.282 / **6.409** · 7.696 | 1.825 / 2.284 / **6.408** · 7.696 · −1.02 | 2.99 × 10⁶ (4.4 × 10³) | 3.10 × 10⁶ (1.2 × 10⁴) |
| **conv**: HLL on every converging face | 3.527 / 1.973 / 2.459 · 7.012 | 3.487 / 1.889 / 2.390 · 7.118 · −0.23 | **4.44 × 10⁶ (149 %) (2.30 × 10⁶)** | 3.24 × 10⁶ (105 %) (**2.10 × 10⁶**) |
| vac:0.3 | 1.693 / 1.928 / 6.229 · 7.709 | — | — | — |
| vac:1 | 1.607 / 2.143 / 7.324 · 7.921 | — | — | — |
| vac:2 | 2.690 / 6.325 / 6.699 · 6.918 | — | — | — |
| vac:4 | 3.478 / 1.955 / 2.478 · 7.027 | — | — | — |
| hll (every face; reference) | 3.158 / 1.753 / 2.398 · 7.874 | M0-D279: 3.111 / 1.703 / 2.433 · 7.832 · 2.39 | — | — |
| plant `held-wall-unbalanced` on the tree | 17.422 / 16.093 / 13.675 · **19.202**, floor 6,702 | 17.397 / 16.059 / 13.640 · **19.255** · 6,720 | — | — |
- **conv** passes the dab (twin and GPU) and brings M0-D282's composition-contact floor back at the collapse: 2.30 × 10⁶ in the
  Repro's first 300 steps against 4.4 × 10³, and the life's first span 2.10 × 10⁶ against 1.2 × 10⁴. That is what
  M0-D285's HLLC was built to end. M0-D287's hllcomp at k 0.01 failed the dab (d 8–9 5.26 / 6.00): the axis reading flips
  with the dissipation's threshold.
- **vac:s** is non-monotone in s (6.23, 7.32, 6.70, then a pass). It passes only at s 4, where nearly all the ring's gas is
  under s, so it amounts to conv. It is not offered, and was not carried to the GPU.
- **A re-grade, no code change.** Grade the ring's hottest gas cell, 6.5 ≤ d < 9.5 at step 305 (already printed), at ≤ 10 sb
  in place of the +x rim d 7–9 ≤ 4. That bound sits at 1.3× the tree's 7.696 (twin and GPU), 1.27× HLL's 7.87, and half the
  plant's 19.2 / 19.3, which stays red on both sides. The tree's peak, 9.67 at step 200, is under it too. The energy grades
  (floor ≤ 123, created ≤ 123) are unchanged, and they are M0-D274's own signature (6,702 / 6,720 under the plant).
- **The energy grades alone.** Drop the temperature grade, and print the rim and the ring. The plant stays red on both
  energy grades.

## Not measured
- The dab at another resolution (a converged envelope base).
- The iron dab and the other held_core cases under conv on the GPU (conv was not carried past the Repro).
- stages, collapse and ledger under conv.
