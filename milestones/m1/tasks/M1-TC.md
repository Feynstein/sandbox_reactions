# M1-TC — detail

Box: linux-pc. Product: ../m1_contrat.md. No code and no asset was touched; M0's contract was read, never edited.

## The four answers
All four are the recommended option. Verbatim, with the text that was on screen: m1_contrat.md § 0.2.
Options not picked: Q1 keep the last number for 2 s, or keep «10.0 K» · Q2 «1 s ≈ under 0.01 milliseconds», or no line · Q3 a tenth
or a half of today · Q4 «Failed star» with its age from zero, or leave it.

## Where the figures come from
- §1.2's table: a script over §1.10.2's anchors as assets/calibration.json and assets/physics.json give them (sandbox 0.05, 11.94,
  51.90, 100, 109.8, 118, 122, 135) and × 1.05 or × 0.95 to the power of the shares, 1 + 60 × seconds. It is arithmetic, not a run.
  Checked against measurements: fresh paint held 1 s reads 3.48 million K here, 3.47 to 3.69 in M0-D262's window; walk 3's 3,960 K
  cell goes over the cap in both; its star core reads 87.1 million K after a 0.3-s tap, 94.6 here (its hold was not timed to the frame).
- §4.2's widths, 218 and 101 px of 284: the app's font file at 14 px through Pillow. NOT PROVEN in the window: M1-TV1 sees them.

## Decided without asking (cheap to reverse: m1_contrat.md § 0.5)
- `slowdown=off` in the page's address. Found while writing §3: «Slow down for big events» is on by default and leaves the speed at ×1
  after the first light, so M1-T5's probe would never have reached an ending.
- `srEnding`: M1-T5's Deliver says «GO only when an ending was read», and none of its four attributes says one was.
- The Heat and Cool factor is the app's: headless edits, the engine's `edits` scope and every calibration keep M0's figures.
- §1.5 lives in the panel. In the tracker it would reach `calibrate`, which reads `failed_star` as an ending.

## Not settled here, left to the block
- M1-T2: why a burning star's light reads 0. The contract lets it change how light is shared out, on two conditions (§1.3).

## Checks
[ALREADY RUN — PASS (6) on linux-pc]
```
grep -cE "^## §(0|1|2|3|4|5) " milestones/m1/m1_contrat.md
```
Each of M1-T1 to M1-T5 has its clause: §1.1, §1.3, §1.4, §1.2, §3. M1-T8, filed here, has §1.5.
