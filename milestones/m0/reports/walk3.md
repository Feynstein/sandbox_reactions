# M0-TW — walk 3: M0-D261 … M0-D270 re-walked, a star's life (the journal, append-only — E10)

By M0-TW, 2026-12-15, on linux-pc (laserax-ai). **Who walked:** the agent, on the lead's word (2026-12-15, flagged by M0-D270) —
«tell TW that I want the same thing as last time, the walk is done by an agent completely» — walk 2's route: the agent walks
every life to its end in private displays and comes back when it is done and the issues are found; the lead's approval closes
the gate (Pass). **Route:** the binary rebuilt first (`cargo build --release --locked -p sr-app`, 2026-12-15 18:37:55, 4 s:
M0-D270's edit.wgsl was newer than the 09:54 binary), then `build/target/release/sandbox-reactions --status-port <port> --adapter
"RTX 5090"` in four private Xvfb displays (:97 the UI items, :98 the Sun-like, :99 the Giant, :96 the Massive; 1920 × 1080, R4),
each started and stopped by this task; the window 1760 × 940 at 0,0, the world at x 440–1239, y 44–843 (one cell a pixel at
z = 1), the legend's strip under it (M0-D263: y 846–896); input by xdotool after `windowfocus`, pictures by ImageMagick `import`
(8-bit) → images/tw3/ (git-ignored), the top bar, the legend and the right panel OCR'd by tesseract beside each picture with the
status port's step, sim time and fps → logs/M0-TW.walk3.log. **What this route cannot show:** motion and its smoothness, input
feel; the fps is NVIDIA presenting into a software X server, and the three lives ran side by side on the one RTX 5090 (each
slower than alone). Slow-down ticked in every life. No second readers this time (the solo default; the lead's word named the walk).

## Journal (numbered as met; D = defect, F = friction, O = observation, A = the scribe's own assertion falsified)
- TW3-W1 · O · M0-D262 holds in the window. Paused and alone on the GPU (334–392 fps): Brush (iron, size 8) held 1 s → the
  inspector «Iron 100 % · 725 K · Density 1.22» (walk 2: 7.62 at 374 fps); Heat on that cell 0.1 s → 1,070 K, 0.1 s more →
  1,590 K, 0.25 s more → 3,960 K (walk 2 from 10.0 K: 96.4 → 1,040 K → «over 3.3 billion K»; x02–x05). With the three lives on
  the same RTX 5090 (156–190 fps) the same taps on a fresh 725-K dab: 1,070 → 1,570 → 3,930 K (x09–x11) — the strength follows
  the time held, not the frames drawn; a one-frame tap lays Σ 0.0200, one share (x08).
- TW3-W2 · F · One second of Heat is a jump of five decades on the readout's kelvins: Heat held 1 s more on the 3,960-K iron
  cell → «over 3.3 billion K» (x06), Cool held 1 s → 3,270 K (x07); on a paused main-sequence Sun-like a 0.3-s Heat tap on the
  centre takes «Core» 1.44 million → 87.1 million K (x33 → x34). §1.12's factor, 1.05 per 1/60 s held (M0-D262), is ×18.7 a
  second in sandbox units; §1.10.2's translation is steep above 10⁴ K, so a held second carries a 4,000-K cell past T_Si.
- TW3-W3 · F · A small cloud's mass reads in twenty decimals: a 1-s iron dab «Mass: 0.00000000000000000161 Suns · 100% of its
  cloud» (x02), a quick hydrogen stroke «0.000000000000000000132 Suns» (x25), a slow one «0.0000000235 Suns» (x27) — §4.12's «Mass:
  3 significant digits» has no floor and no scientific notation (the inspector's numbers go to 1.23e-5 below 0.001; the
  kelvins cap at «over 3.3 billion K»). M0-D261's paused refresh now shows it the moment the paint lands; the line wraps
  «· 100% of its cloud» onto a second row (x02_right_crop).
- TW3-W4 · O · M0-D261 holds in the window. Paused at step 1,091: Clear confirmed → «No star yet. Paint gas or drop a star.» at
  once (x13, from a painted «Gas cloud»); a Sun-like dropped → «Gas cloud · Mass: 1.00 Suns · 100% of its cloud · Fate: white
  dwarf · Age: 0.00 milliseconds» at once, step and sim time unchanged (x14, x15); one Step → step 1,092 (x16). On a burning star
  (Sun-like, main sequence, paused at step 3,411, 67.3 million years): Heat 0.3 s on the centre → «Core: 87.1 million K» at once,
  Eraser 0.3 s on its halo → «Mass: 0.922 → 0.916 Suns» at once, step and age unchanged; one Step → 3,412, 68.8 million years
  (x33–x36) — stages, ages and sim time not moved by the paused edit, as M0-D261 gives it.
- TW3-W5 · O · A fresh paused cloud reads «Surface: 10.0 K» until its first step, then 2,540 K over its uniform 1,900-K body
  («Core: 1,900 K», x14 → x16) — M0-D261's own «measured, not filed: a new cloud's Surface reads 10.0 K until a step (it has no
  power yet)», and TW2-W9's surface-above-core (2,250 K then, on §1.10.2's scale; on M0-D268's T_eff scale now).
- TW3-W6 · O · M0-D263 holds in the window: the title at x 440, «Full brightness at …» after it and «Cursor: …» in its slot at
  the strip's right end keep their places with the pointer on and off the world (x13–x15) and with S clicked to 79.4 K,
  972 million K and 10,100 K (x18–x20); the triangles move alone in their own row under the text, never over a glyph, the two
  apart even at S = 2,020 K beside the cursor's 725 K (x29). Heat, Element and Density views the same, Density's slot
  narrower (x21–x23, as M0-D263 declared). M0-D250 (2) still holds: each one-frame bar click set S where it landed.
- TW3-W7 · O · M0-D264 holds in the window: the status line reads «1 step per frame» at ×1 (x00_boot); the inspector wraps
  after a «·» or before «(Mach …)», never inside a reading (x14: «Hydrogen 73.5% · Helium 24.9% ·» / «Carbon 0.920%»; x17:
  «… cells per time unit» / «(Mach 1.49e-7)»); on the Giant's silicon core the legend reads «Cursor: over 3.3 billion K»
  beside the inspector's and the readout's same cap (giant_p031; walk 2: «Cursor: 81.3 billion K») and the rate line «1 s ≈
  10.5 hours» (giant_p031; walk 2: «1 s ≈ 26,000 seconds»).
- TW3-W8 · O · M0-D270 holds in the window. A radius-8 hydrogen stroke painted paused at walk 2's density (Σ 0.367 at its
  centre, 0.2 s a 12-px move; x27), seven steps later: the hottest cells 767–769 K against the 725 K painted, the rim rows
  589–743 K and the outermost 400–505 K at Σ 1e-5 moving at Mach 2.1–2.3 (inspector reads, logs 18:44:20–18:44:30; walk 2:
  1,380–1,410 K at the discs' cusps) — the spreading edge cools. At S = 2,020 K no rim glows, paused or after 7 steps
  (x29_30_stroke_S2000_z); a single dab's edge fades inside the brush outline, softer than it (x29_dab_outline_z, x29_30_dab).
  Radius 4: rim 435–656 K, centre 759 K; radius 2: rim 739–794 K — «still warms a little», as M0-D269 and D270 declared
  (x31–x32, logs 18:46). A quick 0.8-s swipe now lays Σ 0.061 (x25): 1.2 Σ a second held, as M0-D262 rules at 60 fps.
- TW3-W9 · O · M0-D265 holds on the Sun-like (game 2, slow-down ticked, Max between banners): one «Slowed down: iron is
  breaking up in the core — press + to speed up again» at step 169,911 (sim 1,819.6; sun_ev02a–c), pressed back to Max 8 s
  later, then silence — «Speed max» at every read through the iron core's last 1,650 steps, «White dwarf: cooling» from
  171,564 and «Ending: white dwarf» from 173,476 (sun_p168 … p196). Walk 2: nine such cuts, 173,817 → 177,033 (TW2-W28). The
  one banner still comes with «Core: 10.0 K» over a centre cell «Iron 66.6 % · 10.0 K · density 314» (sun_ev02a; sun_p162–p167
  the same from step 167,745) — TW2-W28's first half, M0-D266's «T_c at the floor through the iron core», as flagged.
- TW3-W10 · O · The Massive met no iron cut at all: its banners are the ignition (step 691) and the supernova (20,672), and the
  rung reads «Speed max» at all 52 reads from 20,804 to the life's end at 28,777, through «Supernova» and «Neutron star»
  (massive_p063 … final; walk 2: ×0.1 iron cuts at 23,992 and 26,820, TW2-W19). M0-D265's «a second iron banner after the
  supernova means the remnant got a new object id» cannot be met where no first comes: NOT PROVEN on the Massive, not
  falsified — which cut fired silently, if any, the window does not show (R22: one run's outcome).
- TW3-W11 · O · M0-D267 holds in the window. The Giant's hole from «Black hole» (step 8,635) to the end: the inspector over
  the drop point reads «Black hole · 8.80 Suns» rising to «13.8 Suns» as it accretes, the Star panel «Black hole · Mass: 33.6
  → 15.7 Suns · 88.6 → 52.4% of its cloud · Fate: black hole · Remnant: ringed in the world · Age …» and no Surface, no Core
  line (giant_p036 … p153). At z = 8 (giant_hole_z8): «Black hole · 13.8 Suns» at 0, 1 and 2 cells from the centre, gas at 3
  cells («Hydrogen 69.1 % · 20,300 K · density 0.0106 · Mach 10.5», infalling); the panel's «Mass» (gas + sink) above the
  inspector's (the sink's) while the ring lasts, as M0-D267 declared. The hole draws as a dark disc inside its orange ring.
- TW3-W12 · O · M0-D268 holds in the window. «Mass: {mass} · {share}% of its cloud» on every star: the Sun-like 0.972 Suns ·
  99.8 % at ignition → 0.709 · 97.7 % at the main sequence's end → 0.0799 · 84.0 % as a white dwarf (walk 2: «0.0340 Suns»,
  no share; M0-D266 measured 81.3 % kept); the Giant 40.0 · 100 % → 33.6 · 88.6 % at the hole → 15.7 · 52.4 % at its end; the
  Massive 15.0 · 100 % → 2.63 · 42.1 %. «Surface» on T_eff's own scale: the Sun-like's main sequence 4,650–4,900 K early, 5,160 K
  at 2.90 billion years, 6,480 K at 7.46, 8,100 K at its end (walk 2: 4,410 → 33,900 K); «Red giant» 8,180–9,360 K (walk 2:
  39,100–79,600 K); the supergiant stages 9,370 → 31,900 K at the last iron-core read; the white dwarf 11,400 → 2,300 K
  cooling. Paused, a new id's share starts at 100 % (x02, x14).
- TW3-W13 · O · The Giant's life in the window (game 3, slow-down ticked): ignition banner 785 → «Supergiant: burning helium»
  1,421 → oxygen 7,034 → silicon 7,583 → «Slowed down: supernova» 8,530 → «Black hole» 8,635 (sim 69.5) → «Ending: black hole»
  25,329 (sim 124.2 — 54.7 t.u. of hold; walk 2: 25,227 at t 131.0, M0-TD headless 117.3 — R22). «Fate: black hole» from the
  drop to the end. Two banners only; 29 min of wall clock from the drop.
- TW3-W14 · O · The Massive's life in the window (game 4, slow-down ticked): ignition banner 691 → «Supergiant: burning
  helium» 11,114 → oxygen 14,860 → silicon 16,191 → «Supergiant: iron core» 17,453 → «Slowed down: supernova» 20,672 →
  «Neutron star» 24,790 (sim 204.2) → «Ending: neutron star» 26,897 (sim 214.3; walk 2: 27,781 at 227.1 — R22). «Fate:
  supernova, then a neutron star» from the supernova on (M0-D253 holds); under «iron core» from 9.10 Suns it reads «white dwarf or
  supernova, then a neutron star (close call)» (massive_p057–p062) — TW2-W18's note, outside D253's rule, as walk 2 met it. The
  neutron star at z = 1 is a speck in its ring, at z = 8 a few-cell blob (massive_end_z1_z8). 22 min of wall clock.
- TW3-W15 · F · The white dwarf is the darkest thing in its own picture: from its first read the remnant draws as a black,
  ragged blob a few cells wide inside a bright warm cloud that spreads into a spiral (sun_wd_series: p173 → p210;
  sun_final_view; z = 8: sun_wd_z8_view). Paused at step 220,206 the blob's cells read «Iron 61.0 % · Oxygen 21.2 % · Silicon
  5.16 %» at 10.0–36.0 K and density 14.5–17.3 — the densest matter on screen and the coldest — the cells round it 845–1,180 K at
  5–9, the spiral's 2,850 K at 0.5 (logs 19:25:40–19:25:45); the readout says «White dwarf: cooling · Core: 10.0 K» at 40 reads
  from step 167,745 (iron core) to 216,036, beside «Surface: 11,400 → 1,610 K». A white dwarf is the hot point that cools; this
  one starts at the floor. Walk 2 drew it the same (images/tw2/sun_p163, p166, final, beside walk 3's in
  walk2_sun_wd_series): **A** — walk 2's TW2-W29 «bright again as the white dwarf» read the cloud round it, not the remnant.
  M0-D266 met «T_c at the floor through the iron core and white dwarf» and did not act on it. Cause not measured.
- TW3-W16 · O · Walk 1's and walk 2's flicker and clock families, met again with walk 3's numbers — not chased (M0-TZ carries
  them): «Surface: 10.0 K» for a read on the Sun-like's main sequence (sun_p037, step 15,688, «Core: 2.44 million K») and 11
  times on the Massive (main sequence, «Supernova», «Neutron star»: 10.0 ↔ 37,900 K read to read); the neutron star's «Core»
  5,090 → 7,300 → 65.5 million → 83.1 million K between reads (massive_p113, final, end_z1, end_z8); «1 s ≈ 0.00 milliseconds»
  with the age standing at 9.46 billion years for 17,000 steps of the Sun-like's iron core (50 reads) and at 12.5 million for
  the Massive's iron core and supernova (28 reads), then the remnant's clock (10⁸ years a t.u.) — 71.0 billion years by step
  220,206; «Neutron matter 7.7–15.9 %» in the Sun-like's centre from its iron banner to its first white-dwarf reads (sun_p169 …
  p174, gone by p175); the rung at Max running ×0.03–×0.39 with three or four games on the GPU, ×0.9 once the Sun-like ran
  alone (performance read, never graded).
- TW3-W17 · O · M0-D254 holds again: the clean Sun-like left at Max past its ending — «White dwarf: cooling · Ending: white
  dwarf» at all 62 reads from step 173,476 to 216,036 (sim 2,381.4; sun_p176 … final), no step back to an earlier stage, no
  «failed star»; then paused at 220,206 the same. The remnant thins as it leaves: 0.0799 → 0.0390 Suns (84.0 → 80.0 % of its
  cloud), the drop point's cell 94.7 → 0.240 in density, the age 9.54 → 62.6 billion years. A script over the three lives'
  logs found no age step back, no stage step back, no «Ending» lost once read, no share above 100 %, no «failed star» after
  ignition.

## Triage (E10 — collected first, measured once against the code, 2026-12-15)
Measured once against the code and the contract (the source reads named in each D's `Caused by:`); forks put to the lead in
one block of four (2026-12-15, verbatim picks in each D's `Blocks:` and the flags). R22 applied once: the Sun-like's white
dwarf met at 171,564 here, 177,843 in walk 2; the Massive's ending at t 214.3 here, 227.1 in walk 2; the Giant's at t 124.2
here, 131.0 in walk 2; the Massive's iron cuts met in walk 2 and not here — not chased.

| Entry | Disposition |
|---|---|
| TW3-W1, W4, W6, W7, W8, W9, W11, W12, W13, W14, W17 | O — M0-D262, D261, D263, D264 (all four texts), D270, D265 (the Sun-like), D267, D268, D253 and D254 hold in the window; nothing filed |
| TW3-W15 | F, cause not measured — the remnant's densest cells at T_floor (§2.7) from the iron core on, read by §1.9.2's core and §1.11's Glow; M0-D266's finding, not acted on; walk 2's pictures the same (A); the lead: «Measure the cause first (Recommended)» → M0-D271 (`(usual)`) |
| TW3-W3 | F — format.rs:104 `mass`, `grouped(suns, 3)`: §4.12's «3 significant digits», no floor, no notation; the lead: ««under 0.001 Suns» (Recommended)» → M0-D272 |
| TW3-W2 | F — §2.7's `heat_factor` 1.05 / `cool_factor` 0.95 per 1/60 s held (§0.5 [M0-D262]) through §1.10.2's kelvins, as ruled; the lead: «Keep, tune in M1 (Recommended)» → a flag to M0-TZ |
| TW3-W10 | O — no iron cut met on the Massive this run (R22): M0-D265's Massive case NOT PROVEN, not falsified → a flag to M0-TW's walk 4 |
| TW3-W5, W16 | O — M0-D261's declared «Surface 10.0 K until a step»; walk 1's and walk 2's flicker and clock families with walk 3's numbers → a flag to M0-TZ (TW-W26, TW2-W13/W20/W30 already there) |

**The gate.** The lead, 2026-12-15: «Withhold, fix, walk again (Recommended)», shown as «NO-GO: the fixes you picked are filed
above M0-TW, and walk 4 re-walks them after.» — approval withheld: **NO-GO**. M0-D271 and M0-D272 are filed above M0-TW (which
stays below them, E8); M0-D271's fix comes as its own D on the lead's pick; walk 4 (reports/walk4.md, TW4-W…) after them.
