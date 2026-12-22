# M0-TW — walk 6: M0-D291 … M0-D296 re-walked, three lives on the capped-share tree (the journal, append-only — E10)

By M0-TW, 2026-12-21, on linux-pc (laserax-ai). **Who walked:** the agent itself (Opus 5.6, xhigh), on the lead's word
(2026-12-21): «To task TW. You will do the walk for me and come up with the results. Like the other walks before you.» — walks 2–5's
route: every life driven to its end in private displays, the journal, each finding measured once against the code; the forks and the
gate asked of the lead afterwards. Alone: no sub-agents, no workflow. **Scope:** the lead's gate at walk 5 («The Massive alone (≈ 27
min) plus the UI items would do.») and, beside it, the Giant and the Sun-like again: M0-D296 changed the face work beside a held core
after walk 5, so no ending had been seen in the window on this tree. **Route:** the binary rebuilt first (`cargo build --release
--locked -p sr-app`, 17:58, exit 0; the one on disk, 16:54, predated M0-D294; logs/M0-TW.walk6.build.log), then
`build/target/release/sandbox-reactions --status-port <port> --adapter "RTX 5090"` in four private Xvfb displays (:97 the UI items,
:98 the Sun-like, :99 the Giant, :96 the Massive; 1920 × 1080 × 24, -nolisten tcp), each started and stopped by this task, every
game's log carrying `SR-ADAPTER name=NVIDIA GeForce RTX 5090 backend=Vulkan driver=NVIDIA`; window 1760 × 940 at 0,0, the world
x 440–1239, y 44–843 (a cell a pixel at z = 1); input by xdotool, every press, release, wheel notch and key logged with its point;
pictures by PIL's X grab → images/tw6/ (git-ignored), panels OCR'd beside each with the status port's step, sim time and fps →
logs/M0-TW.walk6.log. The lives: the preset dropped at the world's centre (840,444), slow-down ticked (the default), Max after the
drop and 8 s after each banner, each banner shot at +0/+2/+5 s, a read every 12 s with the pointer on the drop point; a rolling burst
(≈ 6 Hz) from the late stages, saved at any banner; and, new, the remnant probed as it lives: paused, z = 8, a 9 × 9 grid of cells
read by the inspector, zoomed back, played on (the Massive at five ages of its neutron star). **What this route cannot show:** motion
and its smoothness, input feel; fps with several games on one RTX 5090; the real mouse's wheel (TW4-W7) — NOT PROVEN, not chased.

## Journal (numbered as met; D = defect, F = friction, O = observation, A = a wrong assertion, mine)
- TW6-W1 · O · M0-D293 holds in the window (TW5-W2 answered): a flick paints from its press point to its release point. Paused,
  Brush size 8, hydrogen, press (480,y) → release (1200,y), no pause at either end: 1,830 px/s (E), 3,705 (F), 9,006 (C) and a 2-ms
  flick (D) each one run x 472–1208 on its centre row, 17 rows high, as the reference with 50-ms pauses (G); a diagonal flick (J,
  (480,440) → (780,740)) whole too (x03_flicks_element; walk 5: 492–1188, 502–1178, 552–1088, nothing). An instant Eraser flick cuts
  a clean 17-px gap (x 552–568) through all five bands; an instant Heat flick warms the bands it crosses 725 → 727 K
  (x04_erase_heat_edge_element). The faster the stroke the thinner its gas, as M0-D277 built: Σ 0.0028–0.0188 on E, F, G,
  9.5 × 10⁻⁴ on C, 3.0 × 10⁻⁴ on D.
- TW6-W2 · F · A press begun outside the world paints nothing, however slowly it is dragged in: (1300,560) → (900,560) at 2,069 px/s
  (L) and (1300,620) → (900,620) at 244 px/s (O) leave no gas. A press begun inside, dragged out and back in, does paint on its
  return, from the edge on (Q: row 680 x 1192–1239, row 740 x 992–1239; x06_out_and_back_element). The contract reads otherwise:
  §0.5 [M0-D293] «a press begun outside the world, or come back into it, starts at its own cell». **Measured against the code:**
  ui/left.rs:516 `held = down && (response.is_pointer_button_down_on() || pressed.is_some())` — egui gives the press to the widget it
  went down on, so a press on the black margin is never the world's; HEAD's desktop.rs:617 asked the same, so it is older than
  M0-D293 (the behaviour did not change, the sentence came with it).
- TW6-W3 · F · A flick released past the world's edge stops short of it: (900,500) → (1300,500) at 2,094 px/s (K) paints to x 1225,
  14 px short of the edge at 1239; the same way at 121 px/s (P) reaches the edge. As declared at M0-D293 («a flick released outside
  the world stops at its last frame inside it»): the release point maps to no cell (left.rs:517), so the last frame's travel to the
  edge is dropped.
- TW6-W4 · O · M0-D294 holds in the window (TW5-W19 answered): a 5-s dab at (850,300) reads along row 300 Σ 1.00 / 3.01 / 5.01 / 6.01
  … 6.01 / 5.01 / 3.01 / 1.00 at x 842 … 858, empty at 841 and 859; one at (1000,550) reads the same down column 1000, y 542 … 558,
  empty at 541 and 559 — x 857 and 858, y 542 and 543 are cells of their own, both dabs symmetric to the digit. Regression on the
  changed map: size-1 taps at (857,300), (938,543), (1239,843) and (440,44) each land on the cell under the pointer (Σ 0.0200, its
  four neighbours 0.0100, the diagonals empty); at z = 8 a tap at (700,600) fills x 700–707 and its arms 692–699 and 708–715, the
  inspector changing cell on the drawn pixel; a 2-ms flick at z = 8 is whole; Home resets; the Sun-like armed at (460,60) refuses with
  «Not enough room here for this star.», its outline follows the pointer, Esc disarms (r01–r06).
- TW6-W5 · O · The dabs as walk 5, on M0-D296's share (TW5-W5, W7): the Σ 12 hydrogen dab cooled to 10.0 K, 303 steps at ×1: held
  10.0 / 11.0 / 15.2 / 18.0 K at d 0/2/4/5, then 2,030 / 601 / 703 / 2,730 / **3,720** / 3,540 / 3,240 K at d 6 … 12 (walk 5: 3,760 at
  d 10; the bound 10 sb ↔ 4,700 K). The iron dab: 10.4 / 27.5 / 119 / 237 / 640 / **1,380** / 726 K at d 0/2/4/5/6/7/8, empty space from
  d 9: no blazing rim. The glow of the hydrogen ring as TW5-W6 (as specified, the lead).
- TW6-W6 · A · Mine: the first run of the tap probe read every cell empty («») — my crop missed the Cell section, which sits higher
  while no star is on screen; re-read with a taller crop (the `note:` line in logs/M0-TW.walk6.log).
- TW6-W7 · O · The Giant through its supernova (game 3): ignition banner 895, «burning silicon», then «Slowed down: core collapse» at
  8,429 and «Slowed down: supernova» two steps later, 8,431 (sim 119.8; walk 5 met the supernova's banner alone, 8,369 — the collapse
  banner is one of §1.8.5's own), «Black hole» first read 8,634. The light ring shows (M0-D290): none at −0.15 s, r 27 with the
  banner, 66 / 84 / 108 / 131 / ≈ 160 at +0.15 / 0.30 / 0.45 / 0.60 / 0.90 s, gone at +1.20 (giant_b03_*). «Core» 69.5 million K under
  «Supernova», never the floor. Probe 3,000 steps into the hole (11,640, z = 8): five hole cells a black «+» in the marker, none of
  the 76 gas cells round it at 10.0 K, no Surface and no Core in the panel (M0-D267).
- TW6-W8 · O · The Massive's life (game 4): ignition 895 → «Supergiant: burning helium» 11,281 → oxygen 15,575 → silicon 17,542 →
  «Supergiant: iron core» 18,817 → «Slowed down: supernova» 19,996 (sim 263.97) → «Neutron star» 24,275 → «Ending: neutron star» 26,703
  (each the first read; walk 5: 714 / 11,094 / 15,350 / 17,045 / 18,603 / 19,784 / 24,045 / 26,479 — shifts of about 200 steps, one
  run each, R22). The ring: r 36 with the banner, 70 / 100 / 121 / 139 / 149 to +0.75 s, faint at +0.90, gone at +1.20
  (massive_b02_post_*). «Core» falls through the collapse to 788,000 K (20,220) and **5,560 K** (20,467, Σ 637), then back to 502,000 K
  (20,700), 13.4 million, 131 million, 1.44 billion — never the 10-K floor (M0-D281; walk 5's lowest 37,700 K); the core stays drawn
  bright throughout, white at its lowest (massive_p062).
- TW6-W9 · A · Mine: the Massive has no burst frames from before its supernova banner — the driver's «supernova seen» test read the
  panel's «Fate: supernova, then a neutron star» at the ignition and switched the rolling burst off; the frames after the banner
  are complete.
- TW6-W10 · O · M0-D295 (with M0-D291) holds: **no iron slow-down on the neutron star** (TW5-W13 answered). Two banners in the Massive's
  whole life — ignition 895, supernova 19,996 — and none after, with the supernova's banner cleared by Max 8 s in, as walk 5, through
  «Neutron star» (24,275), «Ending: neutron star» (26,703) and on to 34,015: 9,740 steps past the neutron star's first read, sim
  284.1 → 323.7 (walk 5's false banner came 576 steps after; M0-D291's replay cut last 1,015 steps after its neutron star's first
  read). The window shows no banner; whether a cut came and was booked without slowing, it cannot tell (the replay in
  tasks/M0-D295.md shows that half).
- TW6-W11 · F · The neutron star still shows a dark cell at times, though no held cell is at the floor (TW5-W14, M0-D292/D296).
  Five probes, paused, z = 8, 81 cells each (massive_probe{300,1200,2500,4500,7000}; the centre is one row above the pointer's cell,
  offsets here from the pointer): every held cell warm, the coldest **986 K** (+300: (0,−2), Σ 567), 1.22 million (+1,200, the same
  cell), 37 million (+2,500), **1,010 K** (+4,500: (+1,0), Σ 396), 5,200 K (+7,000, the same cell) — **the list's «no held cell at
  10.0 K» met**, five of five. But the two at ≈ 1,000 K draw as a dark notch in the blue-white speck at z = 1 and a dark cell at z = 8, as
  walk 5's did, and at +2,500 a dense *free* cell beside the centre, (+1,−1) Σ 550, X_n 48.9 %, moving at Mach 0.30, reads **10.0 K** and
  draws black (15,400 K at +300, 4,450 K at +1,200, held at 10 million K by +4,500). So 3 probes of 5 show one dark cell, a different
  one each time; +1,200 and +7,000 show none (cells at 4,450–6,200 K draw pale orange or white). The other cells at 10.0 K are thin free infall
  (Σ 0.002–39, Mach 1.4–86; 3 / 0 / 0 / 4 / 1 a probe), M0-D296's «scattered thin infalling cells». **Measured against the code**
  (source only, no dump taken): sr-physics reference/hydro.rs `face_work`, [M0-D296] — a near face's cost is charged to each
  cell at most its heat plus its own claim, but «what neither can pay, past both, by Σ», so a cell can still be driven to the
  floor when both sides are short; whether that branch or another pass floored (+1,−1) is not measured. M0-D296's replay read «none
  beside the core» — another life (R22).
- TW6-W12 · O · The Massive's late readout, walks 3–5's families (M0-TZ carries them, not chased): «Age: 12.6 million years» standing
  from the iron core to the neutron star with «1 s ≈ 0.00 milliseconds»; «Surface: 10.0 K» on 28 of 153 reads; «Mass» 4.15 → 2.76 Suns in
  one read (26,235 → 26,384) with the select hint for 9 reads; the close-call fate on two iron-core reads (from 19,634); «Core»
  swinging 34.6 million ↔ over 3.3 billion K to 26,500, then cooling smoothly, 542 → 103 million K (27,115 → 34,015). The speck's shape at the end is ragged, not round (massive_final).
- TW6-W13 · O · The Giant's end: «Ending: black hole» 25,666 (walk 5: 25,677), to 27,701; the hole 8.42 → 13.9 Suns, the panel 15.9 Suns ·
  52.8 %, no Surface and no Core throughout. Both lives scanned: no stage or age step back, no «Ending» lost, no «Core» at 10.0 K, no
  NaN, no panic, no SR-ERROR.
- TW6-W14 · O · The Sun-like's life (game 2, clean): one banner, the ignition (790), then «Red giant: burning helium» 145,806 → oxygen
  152,782 → silicon 154,990 → «Supergiant: iron core» 159,031 → «White dwarf: cooling» 170,691 → «Ending: white dwarf» 171,926 (walk 5: 844 /
  145,970 / 152,814 / 155,246 / 159,007 / 167,868 / 169,431; one run each, R22), stopped at 200,012 after 48.5 min. «White dwarf: cooling» on all 82 reads from
  170,691, the ending never lost, «Core» 2.17 million → 308,000 K (171,513 → 199,967), never 10.0 K (M0-D273/D271/D254 hold on M0-D296's
  tree). Probes at 173,703 and 185,698 (z = 8, 81 cells): every held cell 4,340 K or warmer, one thin moving rim cell at 10.0 K in each
  (Σ 1.3 × 10⁻⁴; Σ 1.20 at Mach 1.4 — M0-D273's); drawn as a round blue-white disc with a pale rim, no dark cell (sun_probe3000_z8,
  sun_probe15000_z8, sun_final). No iron banner (TW5-W22). No stage or age step back, no NaN, no panic, no SR-ERROR.

## Triage (E10 — collected first, measured once against the code, 2026-12-21)
The forks and the gate put to the lead in one block of four (question tool, 2026-12-21; verbatim picks below and in tasks/M0-TW.md §
walk 6). TW6-W2 read further before asking: `ui_tools`' case `a_still_press_is_unchanged_and_the_world_edge_still_ends_one`
(left.rs:966–976) names «a press that began outside the world» in its comment but asserts only the press that leaves and comes back —
so nothing red says the contract's sentence is not what the window does. R22: the three lives' step shifts against walk 5 (W7, W8,
W14) are one run each — not chased; the stages suite on M0-D296's tree stays the lead's (Awaiting lead (15)).

| Entry | Disposition |
|---|---|
| TW6-W1, W4, W5, W7, W8, W10, W13, W14 | O — M0-D293, D294, D295 (with D291) hold in the window; D274/D279/D280/D288, D290, D281, D278/D267, D273/D271/D254 hold again on M0-D296's tree; nothing filed |
| TW6-W11 | F, cause not measured (source only) — M0-D296's list item met, a dark cell still seen in 3 probes of 5; the lead: «Send to M1 (Recommended)» → a flag to M0-TZ |
| TW6-W2 | F — left.rs:516, the contract's §0.5 [M0-D293] sentence reads otherwise; the lead: «M1 makes it paint (Recommended)» → a flag to M0-TZ |
| TW6-W3 | F as declared at M0-D293 (left.rs:517) — the lead: «Send to M1 (Recommended)» → the same flag |
| TW6-W12 | O — walks 3–5's readout families with walk 6's numbers → the same flag as W11 |
| TW6-W6, W9 | A — journalled |

**The gate.** The lead, 2026-12-21: «Approve (Recommended)», shown as «M0-TW closes DONE. The small leftovers below go where you
choose, and the plan moves to M0-T116 (docs), then M0-TZ (M1's plan). Picking any 'Fix in M0' below means withholding instead.» — no
fix in M0 was picked: **GO, M0's user gate approved.** The question named what is still owed beside it: the lead's stages run on this
physics (~42 min), not run.

**After the gate.** The suite ran the same evening, forced (32 min, linux-pc, RTX 5090): Massive and Giant GO, the Sun-like red — it
never shows «Giant: burning a helium shell» (he_shell), which §5.2's row requires; W14's life did not show it either, unremarked
there. The lead: «Make it optional (Recommended)» → M0-D297, before M0-T116; the approval: «It stands (Recommended)».
