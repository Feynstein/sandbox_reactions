# M0-TW — walk 5: M0-D274 … M0-D290 re-walked, three lives on the HLLC tree (the journal, append-only — E10)

By M0-TW, 2026-12-21, on linux-pc (laserax-ai). **Who walked:** the agent (Opus 5.5, high), on the lead's word (2026-12-21):
«do task TW, but do it like the same time we did it, have an opus agent at high walk it» — walk 4's route: the agent drives every
life to its end in private displays, journals, and measures each finding once against the code; the forks and the gate are the
lead's, asked later by the scribe. Alone: no second readers, no sub-agents, no workflow. **Route:** the binary current
(`cargo build --release --locked -p sr-app`, 12:02, exit 0, 1 s — sr-app relinked; logs/M0-TW.walk5.build.log), then
`build/target/release/sandbox-reactions --status-port <port> --adapter "RTX 5090"` in four private Xvfb displays (:97 the UI items,
:98 the Sun-like, :99 the Giant, :96 the Massive; 1920 × 1080 × 24, -nolisten tcp), each started and stopped by this task, every
game's log carrying `SR-ADAPTER name=NVIDIA GeForce RTX 5090 backend=Vulkan driver=NVIDIA`; window 1760 × 940 at 0,0, the world
x 440–1239, y 44–843 (a cell a pixel at z = 1), the legend's strip y 846–896; input by xdotool after `windowfocus` (every press,
release, wheel notch and key logged with its point), pictures by PIL's X grab → images/tw5/ (git-ignored), the top bar, banner,
legend, right panel and status line OCR'd beside each with the status port's step, sim time and fps → logs/M0-TW.walk5.log and
logs/M0-TW.walk5.{sun,giant,massive}.drive.log. The lives: the preset dropped at the world's centre (840,444), slow-down ticked
(the default), Max (key 0) after the drop and 8 s after each banner, each banner shot at +0/+2/+5 s, a read every 12 s with the
pointer on the drop point (the inspector reads that cell); from the late stages a rolling burst (≈ 6 Hz, the last 10 s kept in
memory) saved at any banner with every frame for 3 s after it. **What this route cannot show:** motion and its smoothness, input
feel; fps through Xvfb with four games on one RTX 5090 (each slower than alone); the real mouse's wheel (one xdotool notch steps
z by 2, TW4-W7) and a human's press-and-flick timing (TW5-W2) — NOT PROVEN, not chased. The stages suite has not run on the HLLC
tree (owed to the lead): these three lives are one run each (R22).

## Journal (numbered as met; D = defect, F = friction, O = observation, A = a wrong assertion, mine)
- TW5-W1 · O · M0-D277 holds in the window: a fast stroke is one continuous band. Paused, Brush size 8, hydrogen, one xdotool
  chain a stroke across 720 px (press (480,y) → release (1200,y), logged): 388 px/s (A, y 140), 2,271 (B, 240), 8,596 (C, 340),
  1,830 (E, 540) and 3,671 px/s (F, 600) — walk 4's ≈ 365 / 1,806 / 3,302 and past them — each one run of painted pixels on its
  centre row, no bead or gap (x02_strokes_glow, x03_strokes_element, x07_strokes2_element, crops x04_strokes_crop,
  x07_strokes2_crop; walk 4's x11 broke into 22 and 12 discs). The faster the stroke, the thinner its gas (the still press's
  paint spread over the swept capsule, M0-D277 as built): Σ 0.0319–0.0372 on A, 0.0041–0.0089 on B, 0.00123 on C by the inspector.
- TW5-W2 · F · A flick loses its head and its tail. The band starts where the first frame after the press saw the pointer and
  ends where the last frame before the release saw it: 720-px strokes with no pause at either end paint x 492–1188 at 1,830 px/s
  (E), 502–1178 at 3,671 (F), 552–1088 at 8,596 (C: 72 px lost at the head, 112 at the tail), and nothing at all for a 4-ms flick
  (D, y 440); the same strokes with a 50-ms pause after the press and before the release paint the full 472–1208 (G 1,836 px/s,
  H 3,750, I an instant 720-px jump; x07_strokes2_crop). At 60 fps a 3,300-px/s flick released in motion drops ≈ 55 px (my
  arithmetic). A human's press usually rests a moment, a release in motion is common — the tail is the likelier loss; this route
  cannot say how a real hand flicks. **Measured against the code:** desktop.rs:617–620 paints at this frame's
  `interact_pointer_pos()` only while `held` (button down at the frame's end) or `tapped` (a click: egui refuses one that
  dragged); left.rs:511–513 `stroke_from` sweeps from the press's last landed cell, or from this frame's own cell on the
  press's first frame — egui's press origin is not used; left.rs:491–494 `frame(now, false)` ends the press on the release
  frame, so the pointer's travel between the last held frame and the release is not swept. The capsule of M0-D277 joins frames;
  nothing joins the press point to the first frame or the last frame to the release point.
- TW5-W3 · O · The Eraser and Heat along a fast path (8 moves over 380 px, ≈ 9,000 px/s, x 700 and x 950, y 100 → 480): the
  Eraser cut bands B and C through, a clean 16-px gap (x 692–708), and only notched band A's lower half — its head lost as in
  TW5-W2 (x04_erase_heat_element). Heat on the same path warmed the bands it crossed 725 → 727 K (B) and 731 K (C), band A untouched
  (head); invisible in every view (x05_erase_heat_heatview) — a 39-ms sweep spreads one frame's share by cell count, as M0-D277
  declared. As built.
- TW5-W4 · O · M0-D272 holds: with the strokes on screen the panel reads «Gas cloud · Mass: under 0.001 Suns · 99.3% of its
  cloud» on one row (x04).
- TW5-W5 · O · M0-D274/D279/D280/D288 — the dense hydrogen dab's rim is under the lead's bound. Walk 4's y01 repainted in a fresh
  game: paused, a 10-s hydrogen dab at (1000,550) (Σ 12.0, 725 K), Cool 2 s (10.1 K; d 6/7/8 Σ 10.0/6.00/2.00 at 10.0 K), then
  played at ×1 from step 6 to 308 (302 steps; walk 4: 305), paused. Along +x (y01_rim_d*): d 0–5 10.1 / 11.0 / 15.2 / 17.9 K at
  Σ 12.0, held; d 6 2,030 K (Σ 4.82), d 7 594 K (Σ 3.50), d 8 675 K (Σ 2.25), d 9 2,700 K (Σ 1.12), d 10 3,760 K (Σ 0.520), d 11
  3,630 K, d 12 3,460 K, d 14 2,840 K, d 16 2,700 K, d 20 2,470 K (Σ 0.009). Through §1.10.2's map (log-linear, T_floor 0.05 ↔ 10 K
  to t_eff_sun_sb 11.936 ↔ 5,772 K, my arithmetic): d 7/8/9 1.68 / 1.88 / 6.21 sb (M0-D279's twin 3.1 / 1.7 / 2.4; M0-D288's d 9
  6.6). The ring's hottest gas cell — the Heat view's colours over r 5.5–14 ranked, the top 16 read by the inspector — is the four
  axis cells at r = 10, 3,760–3,770 K = 8.27 sb ≤ 10 sb (10 sb ↔ 4,700 K): **met** (walk 4: 51,600–68,100 K, 17–19 sb). The
  Star panel «Surface: 3,300 K · Core: 10.1 K».
- TW5-W6 · F · The dab still looks as walk 4 reported it: in Glow a dark disc in a bright ring (y01_rim_crop, beside the Heat
  view). The ring at 3,500–3,770 K sits past Glow's full brightness, 3,000 K by default (§1.11: b = 1 − exp(−(T_K / 3000 K)⁴), b
  ≈ 0.92 at 3,770 K, my arithmetic; glow.wgsl:52 `glow_bright`), while the held body at 10–18 K draws as haze. M0-D288's bound,
  ring ≤ 10 sb ↔ 4,700 K, lies above Glow's 3,000 K ↔ 6.8 sb, so the bound can be met and the ring still drawn at full brightness:
  TW4-W8's number is fixed, its look is not. Measured against the code: no defect — the bound (the lead's pick) and the Glow
  scale (§1.11) as specified.
- TW5-W7 · O · M0-D280 holds: the held iron dab has no blazing rim. A fresh game, the same recipe in iron (10 s, Σ 12.0, cooled
  to 10.0 K, steps 6 → 308): +x d 0/2/4/5 10.3 / 27.5 / 119 / 237 K at Σ 12, d 6 645 K (Σ 10.3), d 7 1,480 K (Σ 5.91), d 8 1,350 K
  (Σ 1.56), empty space from d 9, all held (speed 0); the ring's hottest the eight (±7,±3)/(±3,±7) cells at 2,010 K, Σ 2.10 =
  4.8 sb (M0-D280's ring figure 2.98 sb; walk 4's iron dab blazed white). In Glow a dull disc with a faint warm edge
  (y03_iron_crops: painted, after; the second dab after).
- TW5-W8 · O · That first iron dab (y03) came out top–bottom asymmetric: after 302 steps the row 7 cells above the centre read
  Σ 1.56 at (0,−7) and Σ 0.042–0.044 at (±3,−7), against Σ 5.91 at (0,+7) and 2.10 at (±3,+7) below; x stayed symmetric (the
  pointer scan of the column, y 538–562, rules out a pointer-to-cell slip: the paint itself was symmetric, Σ 6.00 at (0,±7)
  and 3.54 at (3,±7), on a second dab). A second iron dab (y04, (700,300), painted at step 308, the same recipe) came out
  symmetric to the digit after 300 steps; the first one kept its asymmetry to 600. Not reproduced, cause not measured.
- TW5-W9 · O · M0-D290 met on the Giant: the supernova's light ring is seen in Glow. The burst (≈ 6.7 Hz, frames
  giant_b02_pre*/post*, steps 8,202–8,416) shows no ring and no banner at −0.15 s (step 8,367), then banner and ring together
  in the frame the banner was detected (8,369, ring r ≈ 19), r ≈ 56 at +0.15 s, 88 at +0.30, 109 at +0.45, 128 at +0.60, ≈ 160 at
  +0.90 with its brightness falling (annulus mean 162 → 129 at +1.05), gone at +1.20 — a white ring well past the Giant's disc
  (giant_sn_ring_strip: −0.15, +0.15, +0.45, +0.90, +1.20 s); at ×0.1 the steps ran 2–3 a frame through it, the ring kept wall
  time. Walk 4's +0/+2/+5 s: giant_ev02a/b/c. TW4-W14's supernova is now seen.
- TW5-W10 · O · M0-D290 met on the Massive: in the frame the supernova banner is detected (19,784) the centre flares (annulus
  r 20 mean 49 → 82), r ≈ 43 at +0.15 s, 71, 106, 130, 142, 150 at +0.90, ≈ 160 at +1.05, gone at +1.20 (massive_b02_post_*;
  the dot of a star before it, peak 69 at r 12). Walk 4's frames: massive_ev02a/b/c.
- TW5-W11 · O · The Massive's life on the HLLC tree (game 4): ignition banner 714 → «Supergiant: burning helium» 11,094 →
  oxygen 15,350 → silicon 17,045 → «Supergiant: iron core» 18,603 → «Slowed down: supernova» 19,784 (sim 177.6) → «Neutron star»
  24,045 (sim ≈ 198) → «Ending: neutron star» 26,479; to 28,364 in 25.8 min of driver wall (+ 1 min before it; ≈ 18 steps a second,
  «Speed max (running ×0.046)» near the end). Walk 4: 690 / 17,628 / 20,741 / 24,901 / 27,065 in 23.6 min; M0-D284 measured
  HLLC's iron_core 19,784 and collapse 20,640 (the stages' own events, not the window's banners). The iron core reads 975 steps
  later than walk 4's and lasts 1,181 steps to the supernova (walk 4: 3,113); the supernova, the neutron star and the ending come
  560–960 steps earlier — shifts in step numbers alone, an O by the list's rule (R22: one run each). No stage or age step back, no lost «Ending», no NaN, no panic, no SR-ERROR.
- TW5-W12 · O · M0-D275/D281 (+D282–D287) on the Massive's core: «Core» never reads the 10-K floor (69 reads from the supernova,
  the lowest 37,700 K at 20,263, the drop point's cell 30,800 K at Σ 639, X_n 50.1 %), walk 4's 10.0 K at 20,772 gone. The core
  does collapse twice: Σ 344 at the banner, 376 / 456 / 524 / 600 / 639 (19,805–20,263, X_n 0.08 → 0.50), a stay at 629–639
  (20,263–21,343), then 701 / 787 (21,505–21,667), back to 664 (21,949–22,181), 798 (22,418), 885 (22,670), 930 at the neutron star — M0-D281's Σ 492, warm bounce, 737 by
  other numbers. But «Core» and the centre cell swing read to read at the same Σ and composition: 33.7 million → 96.8 million →
  over 3.3 billion → 1.04 billion → 136 million K (21,949–22,418, Σ 664–798), on the neutron star 87 million → 179 million → over
  3.3 billion → 133 million → 2.12 billion K (24,163–25,234, Σ 879–930) — the Giant's TW4-W24 swing, here on the remnant. In Glow
  the centre is bright from the supernova on (massive_mid_z8 at 21,959; massive_final).
- TW5-W13 · D · An iron slow-down on the neutron star. «Slowed down: iron is breaking up in the core — press + to speed up again»
  at 24,621 (sim 200.1), 576 steps after «Neutron star», ×0.1 until the driver's Max 8 s later (massive_ev03a/b/c; the panel
  «Neutron star · Mass: 4.61 Suns · 52.3% of its cloud», the centre X_n 65.6 %, over 3.3 billion K). The life's three banners:
  ignition, supernova, this one. Walks 3 and 4 met no iron banner on the Massive; M0-D265's flag reads a second iron banner after
  the supernova as «the remnant got a new object id». The star's first N_Fe cut came with the supernova (neutron matter 1.15 % at
  19,790), when the supernova's banner held the slot (TW4-W12's reading), so this is the life's second cut, and the game slowed
  for it. **Measured against the code:** sr-physics time.rs:431–446 `IronCuts::book` slows the game only when a cut's owners —
  the objects with L_N < 0 over the cut frame, else those holding a sink, else one UNCLAIMED id — hold an id no earlier cut
  booked; ui/banner.rs:123–127 `Feed::cut` → `latch` → `on_event(IronBreakup)`. So the 24,621 cut's owner was an id the
  supernova-time cut did not book: the neutron star under a new Tracker id, or the first cut booked to other objects or
  UNCLAIMED. Which one, the window cannot tell; not measured. Seen by the player: a neutron star «breaking up iron in the core»
  a minute of wall clock after it was named (12:25:33 → 12:26:33), the game cut to ×0.1.
- TW5-W14 · F · The neutron star still holds a cell at the floor, drawn dark. End probe, paused at 28,364, z = 8 (4 notches,
  massive_end_z8_view; massive_end_core_crops at z = 1 and 8): the centre 1.76 billion K (Σ 919, X_n 64.7 %), (+1,0) 115 million,
  (−1,0) 1.71 million, (0,±1) 30.2 / 77.0 million, (−1,−1) 14.8 million, (1,−1) 1.65 billion, (−1,+1) 61.4 million K, all held
  (speed 0) — and (+1,+1) **10.0 K, Σ 149, X_n 48.6 %, speed 0** (held at the floor), (0,−2) 10.0 K at Σ 60.7 moving at Mach 0.38.
  The held floor cell draws as a dark notch in the blue-white speck at z = 1 and a black cell in the blob at z = 8. TW4-W13's
  three dense floor cells are down to one held and one free, at the rim, not the centre. **Measured against the code:**
  sr-physics reference/floors.rs:16–21 (and floors.wgsl:24–27) holds a dense cell whose ε_th ≤ η_hold·ε_cold, so a cell that
  reaches T_floor beside the core qualifies and is then held as it is — P4 leaves held cells alone and P5 alone reaches them
  (M0-D274's measured (3)); what floored it (P4's pump, M0-D282's family, or another pass under HLLC) is not measured.
- TW5-W15 · O · The Massive's late readout, walks 3–4's families with walk 5's numbers (M0-TZ carries them, not chased): «Age:
  12.7 million years» standing from the iron core through the supernova (18,603 → 23,937) with «1 s ≈ 0.00 milliseconds», then
  the remnant clock from «Neutron star» (20.9 → 66.3 → 507 million years over 1,200 steps); «Surface: 10.0 K» on 17 reads (one at
  2,679, then 21,949 → the end, 11 of them from 26,230 on); a second object from 26,230 (the select hint for 9 reads) with «Mass»
  4.15 → 2.73 Suns (50.3 → 42.7 %) in one read — TW4-W26's split, as walk 4 (3.79 → 2.60).
- TW5-W16 · O · The Giant's life (game 3): ignition banner 818 → «Supergiant: burning helium» 1,304 → oxygen 7,122 → silicon
  7,562 → «Slowed down: supernova» 8,369 (sim 88.9) → «Black hole» 8,713 → «Ending: black hole» 25,677; to 27,139 in 34.3 min of
  driver wall. Walk 4: 772 / 8,526 / 8,599 / 25,352 in 30 min. Two banners, no iron banner (the sink's cut under the supernova, as
  TW4-W16). «Core» read 1,120 K under «Supernova» at 8,513, the last read before the hole (not the floor). Scan clean: no stage
  back, no «Ending» lost, no NaN, no panic; «Surface: 10.0 K» once.
- TW5-W17 · O · M0-D278 and M0-D267 hold over the Giant's hole. End probe, paused at 27,330, z = 8 (4 notches), the hole's 5
  vacuum cells a black «+» in the remnant's ring (giant_end_z8_crop); hovering 0, 1 and 2 cells out on both axes and (1,1): the
  inspector «Black hole · 13.9 Suns», **no «Cursor:» in the legend** (giant_hole_+0_+0, +2_+0); from 3 cells out gas and the mark
  again — «Cursor: 22,200 K» (+3,0), 24,100 (−3,0), 21,700 (0,+3), 22,200 K (0,−3), 5,840–7,410 K at 4 cells, 9,470 K at (2,2)
  (giant_hole_+3_+0). The Star panel throughout: «Black hole · Mass: 15.9 Suns · 52.9% of its cloud · Ending: black hole ·
  Remnant: ringed in the world · Age: 6.14 billion years» — no Surface, no Core. Walk 4: «Cursor: 12,400–22,100 K» inside the
  hole (TW4-W18); its hole 13.8 Suns, the panel 15.6 · 52.3 %.
- TW5-W18 · A · Mine: TW5-W8's asymmetric iron dab is no physics. Repeated in a fresh game at the same spot (1000,550) it came
  out the same (Σ 1.56 at (0,−7), 0.0438 at (±3,−7)); at (700,300) fresh it was symmetric; and a dab at (1000,550) painted and
  **not played** already read Σ 2.00 at (0,−7) — the d = 8 paint — and empty space at (3,−7). The pointer at pixel row 543
  inspects the cell of row 542 (TW5-W19); W8's «the column scan rules out a pointer-to-cell slip» read the duplicate rows 542/543
  as physics. The dab is symmetric; the inspector was one cell off.
- TW5-W19 · F · At z = 1 the pointer reaches 770 of the world's 800 rows and 770 of its 800 columns: 30 pixel rows and 30 pixel
  columns map to the cell before theirs, so those cells can be neither inspected nor painted at, nor a star selected or dropped
  on them, with the pointer on its own pixel. Seen: rows 542 and 543 read the same cell (the y03 column scan), and on row 300 a dab
  centred at x 850 reads Σ 6.00 at x 857 **and** 858 (d 7 twice), its d = 8 ring (Σ 2.00, cell 418) under no pixel, 859 empty.
  **Measured against the code:** ui/left.rs:537–543 `cell_at` takes floor((pos − rect.min) / rect.width() × 800) in f32; for
  an integer pointer on an integer rect the division then the product rounds just under the integer at offsets 53, 59, 105,
  106, 117, 118, 209–212, 234–237, 418, 420, 422, 424, 443, 445, 447, 449, 468, 470, 472, 474, 493, 495, 497, 499 (f32 arithmetic,
  my numpy replay — 30 offsets, both axes; offset 499 = row 543, 418 = column 858, as measured). One cell, one pixel: nothing a
  player sees by eye; the inspector and the Brush read and paint beside the cell under the pointer on 3.75 % of rows and columns,
  and at z ≥ 2 the cells are reachable.
- TW5-W20 · O · The Sun-like's life (game 2, clean, slow-down ticked, Max between banners): ignition banner 844 → «Main
  sequence: burning hydrogen» 987 → «Red giant: burning helium» 145,970 → «Supergiant: burning oxygen» 152,814 → silicon 155,246
  → «Supergiant: iron core» 159,007 → «White dwarf: cooling» 167,868 → «Ending: white dwarf» 169,431; paused at 216,083 after 67
  min of wall clock (≈ 54 steps a second, alone on the card from 12:43). Walk 4: 719 / iron core 154,228 / 177,985 / 179,666 —
  the white dwarf 10,000 steps earlier, after 8,861 steps of iron core (walk 4 ≈ 23,700): a shift alone, an O (R22). The
  ladder's families as walk 4 (TW4-W24: no carbon stage, «Supergiant» on a 0.14-Sun star, «1 s ≈ 0.00 milliseconds» under
  «iron core»); «Surface: 10.0 K» on 4 reads. No panic, no NaN, no stage back.
- TW5-W21 · O · M0-D273/D271/D254 hold on the Sun-like's white dwarf. «White dwarf: cooling» on all 54 reads from 167,868 to
  216,083 and «Ending: white dwarf» on every read from 169,431 (47); «Core» never 10.0 K — 5.87 million K at the first white-dwarf
  read, 202,000 K at the end (walk 4: 987,000 → 85,800 K); «Mass: 0.143 → 0.153 Suns · 87.5 → 87.9% of its cloud» (walk 4 0.0819
  → 0.0857 · 84 %). Drawn bright: a blue-white speck (181,209,255) with a white-hot pixel, the brightest thing on screen at z = 1
  and z = 8 (sun_wd_mid_crop, sun_wd_end_crops). End probe, paused at 216,083: at z = 1 the centre Iron 100 % 202,000 K Σ 231,
  its neighbours 122,000–202,000 K at Σ 179–282; at z = 8 (4 notches) a 9 × 9 grid one cell apart (sun_end_z8_view, logs): 78 gas
  cells, 41 held (speed 0) at 2,830–202,000 K, none at the floor; two at 10.0 K — (+2,−3) Σ 2.26 moving at 3.2 cells per t.u.
  (M0-D273's thin moving rim cell, walk 4 had 3) and (−4,+3) at Σ 9.5 × 10⁻⁶. Not read: steps 171,846–204,304 (TW5-W23).
- TW5-W22 · O · M0-D265 on the Sun-like: no iron banner at all — one banner in the life, the ignition — as walk 4 (TW4-W20): the
  held core never crosses N_Fe's gate. «One banner, then silence» reads «none» again.
- TW5-W23 · A · Mine: the Sun-like's driver was started with the big stars' «150 s past Ending» stop as well as its stop step
  216,000, so it stopped at 171,846 (12:44) and the game ran on at Max unread; the session then dropped (an API sign-in fault,
  12:54) and the walk resumed at 13:04 with reads every 15 s from 204,304 (logs/M0-TW.walk5.sun.drive2.log). Steps 171,846–204,304
  of the white dwarf have no read; the 54 reads either side agree.
- TW5-W24 · O · Walks 1–4's look, met again, not chased: the Giant's Glow halo in terraces (giant_sn_ring_strip; reports/demo.md's
  terraced halo, M0-TD), the remnant's orange ring at a fixed 14 px over the speck at z = 1 and the blob at z = 8 (M0-D138), the
  brush outline round the pointer on every life shot (the pointer parked on the drop point).

## For the triage (the walker's proposals, 2026-12-21 — the forks and the gate are the lead's, asked by the scribe)
| Entry | Measured cause | Routes proposed (recommended first) |
|---|---|---|
| TW5-W13 · D | time.rs:431–446 `IronCuts::book` slows for a cut whose owners hold an unbooked id; banner.rs:123–127. Which id (a new Tracker id for the neutron star, or the supernova-time cut booked to UNCLAIMED/other objects — e.g. an L_N not < 0 once M0-D281 stops N_Fe's draw at the band) not measured | Measure the cause first · Fix in M0: no iron slow-down for an object past its supernova · Route to M1 (flag to M0-TZ) |
| TW5-W14 · F | floors.rs:16–21 / floors.wgsl:24–27 hold a dense cell at ε_th ≤ η_hold·ε_cold, so a cell floored beside the core is held at the floor (M0-D274's (3)); what floors it under HLLC not measured | Measure the cause first · Route to M1 (flag to M0-TZ) · As specified |
| TW5-W2 · F | desktop.rs:617–620 + left.rs:491–494, 511–513: the press point and the release point are not swept, only frame to frame | Fix in M0 (sweep from egui's press origin on the first frame and to the release point on the last) · Route to M1 (flag to M0-TZ) · As specified |
| TW5-W19 · F | left.rs:537–543 `cell_at`'s f32 floor((p − min)/size × 800) lands under the integer on 30 rows and 30 columns at z = 1 | Fix in M0 (one function: scale before dividing, or nudge by an ulp; a case over the 800 offsets) · Route to M1 (flag to M0-TZ) · As specified |
| TW5-W6 · F | §1.11's Glow scale (glow.wgsl:52) is full at 3,000 K ≈ 6.8 sb, under M0-D288's ≤ 10 sb ↔ 4,700 K | As specified (the lead's bound; the ring is 3,700-K infall now, not created energy) · Tighten the dab's bound to ≤ 6.8 sb, measure first · Route to M1 |
| W1, W3–W5, W7, W9–W12, W15–W17, W20–W22, W24 | — | O: M0-D277, D272, D274/D279/D280/D288, D290, D275/D281, D278/D267, D273/D271/D254, D265 (Sun-like) hold in the window; families to M0-TZ |
| W8, W18, W23 | — | A — journalled |

**Gate (the walker's proposal):** «Withhold, fix, walk again» — every item of walk 4's list is met in the window, but TW5-W13 is a
new defect on one of the three endings' main path (a ×0.1 slow-down with an iron banner on a neutron star); the re-walk after its
fix can be the Massive alone (≈ 27 min).

## Triage (E10 — collected first, measured once against the code, 2026-12-21; the scribe)
The walker's causes re-read by the scribe against the source (time.rs:431–446, banner.rs:110–130, left.rs:485–543,
desktop.rs:605–630) and `cell_at`'s 30 offsets replayed (numpy, the same list); three pictures looked at (massive_ev03a,
giant_sn_ring_strip, massive_end_core_crops), each as journalled. The forks put to the lead in two blocks (four, then two;
verbatim picks in each D's `Blocks:` and in tasks/M0-TW.md § walk 5). R22: the three lives' step shifts against walk 4 (TW5-W11,
W16, W20) are one run each on a new face flux — not chased; the stages suite on the HLLC tree stays the lead's (Awaiting lead (14)).

| Entry | Disposition |
|---|---|
| TW5-W1, W3, W4, W5, W7, W9, W10, W12, W17, W21, W22 | O — M0-D277, D272, D274/D279/D280/D288, D290, D275/D281 (+D282–D287), D278/D267, D273/D271/D254, D265 (the Sun-like) hold in the window; nothing filed |
| TW5-W13 | D, cause not measured — the lead: «Measure the cause first (Recommended)» → M0-D291 (`(usual)`) |
| TW5-W14 | F, cause not measured — the lead: «Measure the cause first (Recommended)» → M0-D292 (`(usual)`) |
| TW5-W2 | F — left.rs:491–494, 511–513 and desktop.rs:617–620 sweep frame to frame only; the lead: «Fix in M0 (Recommended)» → M0-D293 |
| TW5-W19 | F — left.rs:537–543 `cell_at`'s f32 slip at 30 offsets (M0-D133's); the lead: «Fix in M0 (Recommended)» → M0-D294 |
| TW5-W6 | F as specified — the lead: «As specified (Recommended)» → a flag to M0-TZ (with W1's thinning and W3's invisible Heat, as M0-D277 declared) |
| TW5-W11, W15, W16, W20, W24 | O — walks 1–4's families with walk 5's numbers, the lives' stage shifts → a flag to M0-TZ |
| TW5-W8, W18, W23 | A — journalled |

**The gate.** The lead, 2026-12-21: «Withhold, fix, walk again (Recommended)», shown as «NO-GO: M0-TW stays BLOCKED; the four D's
go above it; walk 6 re-walks them. The Massive alone (≈ 27 min) plus the UI items would do.» — approval withheld: **NO-GO**.
M0-D291 … M0-D294 are filed above M0-TW (which stays below them, E8); the fixes of M0-D291 and D292 come as their own D's on the
lead's picks; walk 6 (reports/walk6.md, TW6-W…) after them.
