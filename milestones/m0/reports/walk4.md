# M0-TW — walk 4: M0-D271 … M0-D273 re-walked, a star's life (the journal, append-only — E10)

By M0-TW, 2026-12-16, on linux-pc (laserax-ai). **Who walked:** the agent, on the lead's word (2026-12-16): «do task TW, do the
same thing as last time, have agents look at the stuff for me» — walk 3's route (the agent walks every life to its end in
private displays and triages; the forks and the gate are the lead's) with walk 2's second readers: blind readers, one per game,
each re-read by an adversarial checker (ultracode on: two workflows inside this task — the `workflow:` line of the handoff);
the completeness critic over the whole walk stopped unfinished when the session dropped (11:33, nothing returned), and the
scribe ran that pass itself against the carried flags and the readers' 62 items. **Route:** the binary current (`cargo build --release --locked -p sr-app`, 2026-12-16 09:43, 0 s,
nothing rebuilt: the 09:38 binary is newer than M0-D272's and M0-D273's sources; logs/M0-TW.walk4.build.log), then
`build/target/release/sandbox-reactions --status-port <port> --adapter "RTX 5090"` in four private Xvfb displays (:97 the UI items,
:98 the Sun-like, :99 the Giant, :96 the Massive; 1920 × 1080, R4), each started and stopped by this task; the window 1760 × 940
at 0,0, the world at x 440–1239, y 44–843 (one cell a pixel at z = 1), the legend's strip y 846–896; input by xdotool after
`windowfocus`, pictures by PIL's X grab (8-bit) → images/tw4/ (git-ignored), the top bar, the banner, the legend, the right panel
and the status line OCR'd by tesseract beside each picture with the status port's step, sim time and fps → logs/M0-TW.walk4.log.
**What this route cannot show:** motion and its smoothness, input feel; the fps is NVIDIA presenting into a software X server,
and the three lives ran side by side on the one RTX 5090 (each slower than alone); xdotool's synthetic wheel (TW4-W7). Slow-down
ticked in every life. The second readers' checks and findings, with their checkers' verdicts, are in
logs/M0-TW.walk4.readers.json; an entry below names a reader's id where the reader found it first.

## Journal (numbered as met; D = defect, F = friction, O = observation, A = a wrong assertion, the scribe's or a reader's)
- TW4-W1 · O · M0-D272 holds in the window. Paused, a 1-s iron Brush dab (size 8) → «Mass: under 0.001 Suns · 100% of its
  cloud» on one row, x 1471–1731 of the panel's 1760 (x02, x02_right_crop; walk 3: «0.00000000000000000161 Suns», the share
  wrapped); a quick hydrogen stroke (x03) and a slow one (x04) the same; even a 10-s dab at Σ 12.0 (x05, x07). §1.10.1's ladder
  below M_ign carries the M_ign–M_Ch slope (14.5 in log-log), so any painted cloud is far under 0.001 Suns — as ruled (D5,
  «monotonic, not additive»), not a finding.
- TW4-W2 · O · With several clouds the readout shows «Right-click a star to select it.» under it (x03, x04) — §4.12's
  `star.select_hint`, as ruled. The driver right-clicked (700,600) after the quick stroke and (700,700) after the slow one; the
  panel follows the slow stroke from then on (§1.9.6, «the object last right-clicked»). The driver's log did not record the
  right-clicks (see TW4-W9).
- TW4-W3 · O · M0-D273 in the sandbox: a 10-s iron dab (Σ 12.0) and a 10-s hydrogen dab (Σ 12.0), each cooled 2 s to 10.0 K, then
  114 steps at ×1 (1.23 t.u.): both centres held — Σ 12.0, speed 0.00, 10.0–10.1 K (x09); 6 cells out the iron reads Σ 10.0
  (the painted 12.0 × M0-D270's fade at d = 6) at rest and 43.9 K, the hydrogen Σ 5.07 flowing at Mach 0.085. Dense cold iron is
  now held as dense cold hydrogen always was (§2.7 [M0-D273]); a held blob hangs where it is (§2.3.4 [M0-D149]). The four views
  agree with their legends and the cursor read (x10_view_F1–F4; reader g1-c3).
- TW4-W4 · A · The scribe first read the white ring round the dense iron dab (x10_view_F3) as a remnant's ring: it is the brush
  outline round the pointer, which sat on the dab's centre (x08 → x09 crops). Caught before entry.
- TW4-W5 · F · A fast stroke paints beads, not a line. The Brush lays one disc per frame at the pointer's cell (§1.12 «each frame
  the button is held»; desktop.rs:620, one `frame_edit` at `interact_pointer_pos`, nothing joining a frame's cell to the last).
  Paused at 120 fps, size 8, hydrogen, the pointer moved by one xdotool chain (x11_swipes_crop): 365 px/s a continuous band; 1,806
  px/s 22 discs on a 10-px grid in 16 runs with 3–15 px gaps; 3,302 px/s 12 isolated discs, gaps 4–44 px (reader g1-c4, measured).
  At the 60-fps target a radius-8 stroke breaks above ≈ 1,000 px/s (17 cells a frame, my arithmetic) — an ordinary flick across
  the 800-px world. Walk 3's strokes were slow (12 px every 0.2 s). The driver logged no press or release point for the swipes (reader g1-f9),
  so a stroke's first and last discs are read from the picture alone.
- TW4-W6 · A · The scribe's: the lives' probes took 3 wheel clicks, and the scribe wrote them down — and told the readers — as
  z = 4 («the wheel steps z by one», §1.11). They are z = 7: the Sun-like's reader measured 7-px cells (sun-f10), and the scribe
  re-measured (TW4-W7). The `*_end_fix_*` probes (7 clicks) are z = 8, clamped. The Giant's reader found the grid not 2 cells apart (giant-f8).
- TW4-W7 · O · One xdotool wheel notch steps the zoom by two: a 17-cell dab draws 17 → 53 → 87 → 121 → 138 px after 1, 2, 3, 4
  clicks (z 1, 3, 5, 7, 8 clamped; y02_zoom_click1–8, 11:21). §1.11 [M0-R12]: «the mouse wheel steps z by one»; zoom.rs `Wheel::steps`
  makes one step per notch reported in lines (`ceil(|delta|)`), so the notch reaches the app as two lines or two events — the
  synthetic button-4 under Xvfb (XInput2 likely reports it twice). Whether the lead's mouse on the Wayland desktop steps 1 → 2:
  NOT PROVEN by this route — a 5-second desk check (Awaiting lead (1)). Walk 1's zoom input path (TW-W12) did not count steps.
- TW4-W8 · F · Dense cold paint grows a blazing rim. A 10-s hydrogen dab (Σ 12) cooled to 10 K, then 305 steps at ×1 (3.1 t.u.),
  read by the inspector along +x (y01_rim_d*, 10:41): the body 10.0–15.3 K (d = 0–4), d = 6 10.0 K at Σ 4.73, then d = 7 51,600 K
  (Σ 2.04), d = 8 68,100 K (Σ 1.22), d = 9 37,500 K, d = 10 18,900 K, d = 12 5,630 K, d = 20 3,070 K (Σ 0.009); the Star panel
  «Surface: 4,750 K · Core: 17.3 K». In Glow a dark disc in a white ring (y01_rim_crop); the iron dab the same (reader g1-f2, by
  colour, x09/x10). M0-D269/D270's edge heating (P4's cold-pressure work at an edge, M0-D269) in a regime M0-D270's fade (Σ 0.37 at
  725 K, TW3-W8) did not cover. The same look as walk 3's black white dwarf (TW3-W15). Cause not measured.
- TW4-W9 · A · A second reader's (g1-f1, «the Star panel does not follow the heaviest object», confirmed by its checker as
  PLAUSIBLE): refuted by the driver's input — the panel followed the slow stroke the driver right-clicked (TW4-W2, §1.9.6). The
  record the readers had lacked the right-clicks: the scribe's gap, not the reader's.
- TW4-W10 · F · As specified, a player stumbles (readers g1-f6, g1-f8): a painted stroke reads «Failed star: too light to ignite ·
  Fate: failed star (too light to ignite) · Age: 120 million years» about one second into play (§1.10.4's remnant clock, 10⁸ years
  a t.u.; §1.9.5); in the default Glow, paint at 725 K draws dark grey (26,32,48 on 5,7,13) and the same paint at 10 K looks
  identical (x07 → x08) — Glow brightens only above ≈ 1,300 K.
- TW4-W11 · O · The Massive's life (game 4, slow-down ticked): ignition banner 690 → «Supergiant: burning helium» → oxygen →
  silicon → «Supergiant: iron core» 17,628 → «Slowed down: supernova» 20,741 (sim 184.8) → «Neutron star» 24,901 (sim 205.1) →
  «Ending: neutron star» 27,065; to 29,111, 23.6 min of wall clock. Walk 3: 20,672 / 24,790 (204.2) / 26,897 — R22. The core still
  collapses on M0-D273's hold: the iron core over m_ch_sb stays free (M0-D273's Verify 4 asks the same of `stages`, the lead's).
  Readout scan clean: no stage or age step back, no «Ending» lost, no share over 100 % (reader massive-c1, c3).
- TW4-W12 · O · M0-D265 holds on the Massive, as far as the window can show. No iron banner at all (602 polls, two banners:
  ignition and supernova; reader massive-c2). The drop point's cell is «Iron 59.4 %» at the supernova banner (20,741) and «Neutron
  matter 18.5 %» two seconds later (20,772): the first N_Fe — the latch's first cut — comes under the supernova's ×0.1, and the
  code gives it no banner either way (sr_physics::time `on_event`: only ever slower, and a supernova takes an iron banner over;
  ui/banner.rs `Feed::cut` books the star's cut). Then, at Max, neutron matter grows 48.8 → 61.0 % (22,131 → 23,480), where walk 2
  cut twice (TW2-W19): no second iron banner over 8,300 steps — the remnant kept its id. Whether a later cut fired silently or none
  fired, the window cannot tell.
- TW4-W13 · F · The neutron star's core starts at the floor and draws dark (reader massive-f2): «Core: 10.0 K» at ev02b (20,772:
  the centre 10.0 K, Σ 359, X_n 18.5 %), the centre 10.1–10.3 K at 23,480–23,606 (X_n 61 %, held, speed 0), 242 K at the first
  «Neutron star» read, 1,240 K at 26,xxx, 5,410 K at the end — the three densest cells the coldest (5,410 / 10,400 / 24,900 K at Σ
  772 / 635 / 414) beside cells of 16 million to over 3.3 billion K (massive_end_fix grid); the centre pixel stays haze-coloured
  for ≈ 3,400 steps (p078 → p104). The neutron-star twin of walk 3's TW3-W15: the core reaches the floor before X_n ≥ 0.5 holds it,
  then warms by P5 alone. Cause not measured.
- TW4-W14 · F · The supernova does not show in Glow (readers massive-f3, giant-f5): the world outside the core does not brighten at
  +0, +2, +5 s or after — masked world maximum 0.140 (p060) → 0.137 (ev02a, b) → 0.136 (ev02c) → 0.121 (p066) on the Massive; the
  Giant's disc unchanged from p033 to ev02c; walk 3's pictures the same numbers. §1.11: «hot matter glows and a supernova flashes
  (B12)». A flash shorter than the 20 steps between the last poll and the banner is not ruled out. The player sees the banner and
  the remnant's ring, and the star shrinking to a dot before it (reader massive-f8).
- TW4-W15 · O · The neutron star at z = 1 a speck inside its orange ring, at z = 8 a ragged blob ≈ 6 cells wide (massive_final,
  massive_end_fix_z8_view) — as walk 3.
- TW4-W16 · O · The Giant's life (game 3): ignition 772 → «Supergiant: burning helium» 1,424 → oxygen → silicon → «Slowed down:
  supernova» 8,526 → «Black hole» 8,599 (sim 69.4) → «Ending: black hole» 25,352 (sim 124.3); walk 3 8,635 (69.5) / 25,329 (124.2).
  The core still collapses into a sink on M0-D273's hold. Two banners: the sink's latch cut under the supernova's ×0.1 (as TW4-W12).
  Scan clean; mass 40.0 · 100 % → 15.6 Suns · 52.3 % (reader giant-c1, c3).
- TW4-W17 · O · M0-D267 holds in the window: at z = 8 (giant_end_fix, 1 cell apart) the inspector reads «Black hole · 13.8 Suns» at
  0, 1 and 2 cells from the centre and gas at 3; the panel «Black hole · Mass: 15.6 Suns · 52.3% of its cloud · Ending: black hole
  · Remnant: ringed in the world · Age: 6.32 billion years», no Surface, no Core (reader giant-c2). Of the 13 hole cells only the 5
  vacuum ones draw black; the other 8 draw as the gas they hold (reader giant-f4, as M0-D267 rules).
- TW4-W18 · F · Over those 8 gas cells the legend reads «Cursor: 12,400–22,100 K» while the inspector reads «Black hole · 13.8 Suns»
  (reader giant-f1, OCR of the legend; probe_1 the same at 13.2 million K beside «Black hole · 8.94 Suns»). §4.2's `legend.cursor`
  is «the inspector's temperature … none over vacuum»; M0-D267 changed the inspector, not the legend — two readings of one cell.
- TW4-W19 · O · M0-D271's finding and M0-D273's hold hold in the window on the Sun-like (game 2, clean, slow-down ticked, Max
  between banners): «Core» never reads 10.0 K (walk 3: 40 reads from 167,745). The centre is held from ≈ 163,778 (Σ 218, speed
  0, «Iron 96.4 % · Oxygen 1.70 % · Silicon 1.16 %» from 166,014 on) and «Core» falls smoothly 2.76 billion (165,428) → 106 million
  → 987,000 K at the first white-dwarf read → 85,800 K at 216,001. The remnant draws as a bright blue-white point, the hottest thing
  on screen, at its first read and at the end (sun_probe_1_z4_crop, sun_wd_z8_walk4_vs_walk3: walk 3's black blob beside it). End
  grid (z = 8, 1 cell apart): 39 held cells at 2,330–85,700 K, none at the floor; 3 thin moving rim cells (Σ 0.5–1.8, Mach
  0.4–1.8) at 10.0 K — M0-D273's own «1–2 thin-rim cells still touch the floor» (readers sun-c1, c4, f6).
- TW4-W20 · O · No iron banner on the Sun-like at all (walk 3: one at 169,911): the held core never crosses N_Fe's gate, so the
  latch never cuts (M0-D273: «a core over M_ch stays free» — this one is under it). M0-D265's Sun-like case («one banner, then
  silence») now reads «none» (reader sun-c3).
- TW4-W21 · O · M0-D254 holds: «White dwarf: cooling» from 177,985 and «Ending: white dwarf» from 179,666 (walk 3: 171,564 /
  173,476; walk 2: 177,843 / 179,165), kept at all 126 reads to 216,033, no stage back, no «failed star». After ≈ 23,700 steps of
  «Supergiant: iron core» (154,228 → 177,639). The remnant keeps its mass: 0.0819 → 0.0857 Suns · 84.2 → 84.4 % (walk 3: 0.0799 →
  0.0390, thinning as it left) — the held body does not move (reader sun-c2, c5).
- TW4-W22 · O · The Sun-like's age at ignition: 129 million years at the ignition banner (719) with «1 s ≈ 119 million years», then
  3.82 and 1.04 million at +2 and +5 s; walk 3 10.7 million at its ignition (773). Its ignition came earlier and hotter (Core 2.39
  million K at +2 s). No read between the drop (66) and 719, so a jump inside a step is not shown (reader sun-f1, checker:
  unclear). One run's outcome (R22); G-AGE is graded by the `age` scope, owed to the lead (Awaiting lead (6)).
- TW4-W23 · O · Late in the Sun-like's life its faint haze settles into a pattern lined up with the grid — a square, then an X/+,
  then a four-petal cross along the axes reaching the world's edges (p215 → p290 → final; #080A0F on #05070D, visible only
  brightened; reader sun-f8). Walk 3 drew a warm spiral here instead. New look, very faint; cause not measured.
- TW4-W24 · O · Walks 1–3's flicker and clock families, met again with walk 4's numbers — not chased (M0-TZ carries them):
  «Surface: 10.0 K» for single reads, 18 on the Massive (its 8-read run, p096–p103, exactly the reads where a second object shows
  the select hint — walk 3's p096–p101 the same) and 4 on the Sun-like, one on the white dwarf (p299); the Giant's «Core» swinging
  1.24 million ↔ over 3.3 billion K read to read under «burning helium»; the clocks — the Massive's age standing at 12.5 million
  years for 7,450 steps, «1 s ≈ 0.00 milliseconds» through its supernova and through the Sun-like's 59 iron-core reads (the age
  at 9.56 billion years for 13 min 37 s at Max), thousands of years a second under «burning silicon»; the Massive's close call
  under «iron core» (TW2-W18); «Core collapse» never read (TW2-W21); «Supergiant» on a 0.07–0.39-Sun star and silicon → «Giant:
  burning a helium shell» → «Supergiant: iron core» (M0-D227's ladder); «Mass: 0.0857 Suns · 84.4% of its cloud» (M0-D268, as
  ruled); ×0.1 running ×0.056 with four games on the card (§1.8.3, performance).
- TW4-W25 · O · The unheld 1-s iron dab (Σ 1.20 painted, under σ_hold) has pulled itself in by 114 steps: a hot centre (≈ 4,300–4,700
  K by the Heat map's colours, Density ≈ 5.8) ringed by cells at the 10-K floor, while the Element view still shows the painted
  19-px disc (x10_view_F1–F3; reader g1-f5, by colour — NOT PROVEN by the inspector). The same edge-to-the-floor look as TW4-W8, in
  free gas. Cause not measured.
- TW4-W26 · O · On the Massive's neutron star, «Mass» falls 3.79 → 2.60 Suns (48.6 → 41.9 %) in one read (25,809 → 25,920) as a second
  object splits off for ≈ 800 steps (the select hint p096–p103), nothing visible separating at z = 1; the panel stays on the ringed
  star, and its eight «Surface: 10.0 K» reads in a row are those reads (TW4-W24). Walk 3 the same (3.84 → 2.63, p096–p101) (reader
  massive-f7).
- TW4-W27 · O · The stage and the drop point's cell disagree: the Giant reads «Supergiant: burning helium» at 1.08 million years with
  the cell «Hydrogen 70.4 % · Oxygen 27.6 %» (reader giant-f7); the Massive reads «Main sequence» with the cell at 236 million K and
  «Carbon 16.2 %», «burning helium» with «Hydrogen 25.2 %» and on to «Oxygen 72.7 %», no carbon or neon stage at any read (§1.9.3
  has none), and hydrogen back in the collapsing core (16.8 % beside 38.9 % neutron matter) (reader massive-f9). Walk 3 the same. The
  stage reads §1.9.2's core, the inspector one cell — not chased.
- TW4-W28 · O · The UI's texts match §4.1 word for word (top bar, left panel, preset notes, Star panel, inspector, legend titles),
  nothing overlaps (the longest inspector line ends at x 1747 inside 1760, one row), the status line reads «1 step per frame» singular
  and «0 steps per frame» paused (M0-D264) — one picture just after a pause still shows the last frame's «164 fps · 1 step per frame»,
  the next 0 (readers g1-c5, c7; g1-f7 refuted by its checker as a finding).

## Triage (E10 — collected first, measured once against the code, 2026-12-16)
Measured once against the code and the contract (the source reads named in each D's `Caused by:`); the forks put to the lead
in two blocks (four, then two; 2026-12-16, verbatim picks in each D's `Blocks:` and below). The readers' 62 items each cited
above, folded into a family (TW4-W24) or journalled as A (TW4-W9); their checkers confirmed 54, refuted 6 (g1-f7, giant-f3, sun-c4, c5, f3,
f7 — on details; c4's and c5's outcomes stand) and left 2 unclear (giant-f1, TW4-W18; sun-f1, TW4-W22); the scribe refuted
g1-f1's premise (TW4-W9). R22 applied once: the Sun-like's white dwarf at
177,985 here, 171,564 in walk 3, 177,843 in walk 2; the Massive's «Neutron star» at 24,901 here, 24,790 in walk 3; the
Giant's ending at t 124.3 here, 124.2 in walk 3 — not chased.

| Entry | Disposition |
|---|---|
| TW4-W1, W3, W11, W12, W16, W17, W19, W20, W21, W28 | O — M0-D272, D273 (sandbox and Sun-like), D265 (both stars, as far as the window shows), D267, D254, D264 hold in the window; nothing filed |
| TW4-W8 (and W25) | F, cause not measured — the lead: «Measure the cause first (Recommended)» → M0-D274 (`(usual)`) |
| TW4-W13 | F, cause not measured — the lead: «Measure the cause first (Recommended)» → M0-D275 (`(usual)`) |
| TW4-W14 | F — §1.11's «a supernova flashes» rests on the bloom alone (glow.wgsl); the lead: «File a D in M0» → M0-D276 (`(usual)`: measure, then the flash on the lead's pick) |
| TW4-W5 | F — desktop.rs:620, one `frame_edit` a frame, §1.12 as written; the lead: «Join the discs in M0 (Recommended)» → M0-D277 |
| TW4-W18 | F — desktop.rs:1352 `cursor_cell` (the raw reading) beside :1308 `cell_panel` (M0-D267's hole); the lead: «No reading inside the hole (Recommended)» → M0-D278 |
| TW4-W7 | O — the synthetic wheel steps z by 2 under Xvfb; the lead's mouse on the desktop NOT PROVEN → Awaiting lead (1), a 5-second desk check |
| TW4-W10, W22, W23, W26, W27 | F as specified, and O not chased → a flag to M0-TZ |
| TW4-W24 | O — walks 1–3's families with walk 4's numbers → a flag to M0-TZ (TW-W26, TW2-W13/W20/W30, TW3-W16 already there) |
| TW4-W2, W15 | O — as ruled (§4.12's hint, §1.9.6; the remnant at z = 1 and 8 as walk 3) |
| TW4-W4, W6, W9 | A — journalled; W6's zoom corrected in this file and in the readers' record |

**The gate.** The lead, 2026-12-16: «Withhold, fix, walk again (Recommended)», shown as «NO-GO: the fixes are filed above
M0-TW, and walk 5 re-walks them after (the same route: agent-walked, second readers).» — approval withheld: **NO-GO**. M0-D274
… M0-D278 are filed above M0-TW (which stays below them, E8); the fixes of M0-D274, D275 and D276 come as their own D's on the
lead's picks; walk 5 (reports/walk5.md, TW5-W…) after them.
