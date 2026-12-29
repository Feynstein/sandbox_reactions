# M1-TG1 · Task generation, Phase 2: spin — detail (linux-pc, 2026-12-27)

## The end date
R25's limit on build time: this block's `started` stamp, 2026-12-27 07:51, plus 10 calendar days = **2027-01-06**, in m1_rules.md § R25.

## The lead's three answers (question tool, 2026-12-27; verbatim in m1_contrat.md §0.2, Q18 to Q20)
| Question | Answer | What it became |
|---|---|---|
| How a player gives a star its spin | «One tick box (Recommended)» | §1.9, M1-T13 to M1-T15b |
| What «Fate» says for a spinning star | «Add a warning line (Recommended)» | §1.10, M1-T16 |
| When the neutron star's two flaws are fixed | «After the picture (Recommended)» | M1-D33 filed, M1-D3 moved to Phase 3 under it |

The third question gave the price M1-D2 asked me to give before filing: the presets' lives checked again, a new calibration (hours) if an ending moved, about 13 % on a step of
the neutron star.

## The size table (§2.1 on my own blocks)
Files are those changed, new ones included; verify.json, plant patches and one-line edits are not counted. Every path was looked up: 86 of a block's `Read:`, `Files:` and
`Deliver:`, the absent ones all created by a block. Lines are estimates.

| Block | Files | ≈ lines | Failure classes | Note |
|---|---|---|---|---|
| M1-T11 | 6 | 350 | the sum per block · the terms of the ledger | also keeps the base binary, R25's words for the first BUILD block |
| M1-T12 | 6 | 300 | the law on the twin · its booking on the GPU | cut from M1-T11: a hole's part needs a new booked term |
| M1-T13 | 4 | 300 | the cloud · the key and the flag | one line more in two test files |
| M1-T14 | 4 | 250 | the drop | needs M1-T13's cloud |
| M1-T15a | 3 | 150 | the box | cut from M1-T15, seven files and two classes |
| M1-T15b | 6 | 120 | the capture action · the page's parameter | cut from M1-T15 |
| M1-T16 | 3 | 180 | the mark | string and line in one block, so `strings` stays green |
| M1-TV2 | report | — | — | pictures |
| M1-D33 | 4 | 200 | the conduction, twin then shader | Phase 3 |

`E` blocks: none. No block uses a string, a scope or a plant that a later one adds: each string enters §4.1's table and strings.rs in the same block, because the `strings` check
compares the two both ways. Rated by type; M1-D33 is `(usual)` by rule (3)'s «numeric semantics» (the stiff heat solver, in f64 and in f32). M1-TB2 rates the rest.

## The days
| | Tasks | At 4.0 a day (M0 since 5 November) | At 11 a day (M1's Phase 1) |
|---|---|---|---|
| Phase 2: 7 builds, 3 gates, 15 fixes | 25 | 6.3 days, 2 January | 2.3 days |
| **To the picture**: 3 builds, 4 gates, 7 fixes more | 39 | **9.8 days of 10** | 3.5 days |
| Phases 2 and 3 whole: M1-D33, M1-D3, friction, the Stir tool, the motion view | about 61 | 15 days | 5.5 days |

- Basis: fixes at M0's ratio, 2.15 for each build. M1's pace so far: 55 tasks from 2026-12-22 10:41 to 2026-12-27 07:04; its slowest day closed 3, and at 3 a day the
  picture takes 13 days.
- The question to the lead said about 31 tasks and 8 days. The real cut is longer: M1-T15 became two blocks, and Phase 3's own gates are now counted.
- What comes after the picture runs past the ten days at M0's pace. It does not count against R25's date, which is about the picture alone.
- If days run short, three blocks can go behind the picture, since it does not need them: M1-T12, M1-T15b's page parameter and M1-T16. That is the lead's call.

## The numbers
A script over the cells of each preset's cloud, M0 §2.10's profile and today's physics.json:

| | a, cells | Σc | Ω at 1 % | Edge speed, cells/t.u. | Count of turning |
|---|---|---|---|---|---|
| Giant | 95.16 | 1.000 | 0.02277 | 2.167 (M1-R1b measured 2.17) | 1.564 × 10⁶ |
| Massive | 67.86 | 1.000 | 0.02697 | 1.830 | 4.790 × 10⁵ |
| Sun-like | 38.70 | 1.000 | 0.03571 | 1.382 | 6.710 × 10⁴ |

The cells' own sum gives (2/5) M a² Ω within 0.05 % for all three. Not run on the game: M1-T13 does that.

**Which way it turns.** Rows run down the screen (m0_contrat.md §2.12.4), so a positive count is clockwise. The first lines of tasks/M1-R1b_probe/disk.py say counter-clockwise: the
words are wrong, its numbers are not, and M1-R1b's start turns the same way as §1.9's.

## Found while writing M1-D33
Both heat solvers already add a conduction beside light's flux (crates/sr-physics/src/reference/heat.rs:263, crates/sr-engine/shaders/heat.wgsl:172), the same everywhere and
switched off (`k_cond` 0). M1-D2's experiment cut the opacity instead. The block points at the term that exists: the push of light reads the opacity too (hydro.wgsl:347), and
conduction must not weaken it.
