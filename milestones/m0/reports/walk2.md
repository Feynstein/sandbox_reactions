# M0-TW — walk 2: the fixed items re-walked, a star's life (the journal, append-only — E10)

By M0-TW, 2026-12-13, on linux-pc (laserax-ai). **Who walked:** the agent, on the lead's word — «Do task TW. But I want you to do
it yourself. You can spawn sonnet sub agents to analyse different parts of the walk. But you do it yourself. You don't come back
until it's done and you found the issues.» — not the lead's hands; the lead's approval closes the gate (Pass). **Route:** the
binary rebuilt first (`cargo build --release --locked -p sr-app`, 2026-12-13 20:49: M0-D257/D260's sources were newer than the
19:51 binary), then `build/target/release/sandbox-reactions --status-port <port> --adapter "RTX 5090"` in four private Xvfb
displays (:97 the UI items and the iron test, :98 the Sun-like, :99 the Giant, :96 the Massive; 1920 × 1080, R4), each started
and stopped by this task; the window 1760 × 940 at 0,0, the world at x 440–1239, y 44–843; input by xdotool after
`windowfocus`, pictures by ImageMagick `import` (8-bit) → images/tw2/ (git-ignored), the top bar and the readout OCR'd by
tesseract beside each picture with the status port's step, sim time and fps → logs/M0-TW.walk2.log. **What this route cannot
show:** motion and its smoothness, input feel; the fps is NVIDIA presenting into a software X server, and the three lives ran
side by side on the one RTX 5090 with the UI game (each slower than alone — walk 1's lone-game fps stand as the record).
Slow-down ticked in every life (walk 1 cleared it for the Massive; walk 2 wants the collapse banner on a real collapse).

## Journal (numbered as met; D = defect, F = friction, O = observation, A = the scribe's own assertion falsified)
- TW2-W1 · O · M0-D251 holds: a 1-px #232A3A line frames the world at z = 1 — x 439 and x 1240, y 844 below, on top the bar's own
  line at y 43 (x00_boot, pixel reads); at z = 8 the left edge's line at x 439 once the pan reaches the corner (x17_z8_middle_drag);
  zoomed round the cursor 10.5 cells in from the corner, no edge in view, no line (x18_corner_wheel*) — as D251 gives it. The
  scribe's first z = 8 read (x14, x16) looked for the line with the corner out of view — the zoom keeps the cell under the cursor.
- TW2-W2 · O · M0-D255 holds in the window: paused at step 848, Brush (iron, size 8) held 1 s → the inspector reads «Iron 100 % ·
  725 K · 7.62» at once, step and sim time 379.237 unchanged (x01, x02); Clear confirmed → the world empty at once (pixel #05070D,
  x06); a Sun-like dropped → the cloud drawn at once, step 848 (x08); a one-frame brush tap → «Helium 100 % · 0.0200» (x19).
- TW2-W3 · D · After a paused drop the Star panel reads «No star yet. Paint gas or drop a star.» beside the 1-Sun cloud it just
  drew (x08, x20, step 848), until one Step → «Gas cloud · Mass: 1.00 Suns · Fate: white dwarf» (x21, step 849). Walk 1's paused
  drop read «Mass: 1.00 Suns» at once (w09: the drop ran one step); M0-D255 retired that step and declared «the star readout catches
  up at the next step» (§0.5 [M0-D255]) — while paused the panel now tells the player to do what they just did.
- TW2-W4 · F · Heat's strength follows the frame rate: paused at ≈ 390 fps, Heat held 0.1 s → 10.0 → 96.4 K, 0.1 s more → 1,040 K,
  0.25 s more → «over 3.3 billion K»; Cool held 1 s from there → 10.0 K, the floor (logs/M0-TW.walk2.log 20:53–20:55). §1.12:
  `heat_factor` 1.05 «per frame held» — ×33 a second at 60 fps, ×10¹⁰ at Xvfb's 390; the Brush likewise adds `paint_sigma` per
  frame (D255's 1-s paused hold: Σ 7.48 at 374 frames). M0-D255 noted it, unfiled. A player's tap is a different tool on a 60 Hz
  and a 240 Hz screen.
- TW2-W5 · O · M0-D250 (2) holds: one-frame `xdotool click`s on the Glow bar set S where they land — x 800 → 112,000 K, 707 →
  10,100 K, 520 → 79.4 K, 1,100 → 266 million K (x09; walk 1's x 707 and 800 left S unchanged).
- TW2-W6 · O · M0-D250 (1) holds: no triangle over a glyph — S at 500, 1,500, 2,000 and 3,000 K with the cursor at 1,900 K and at
  725 K (x01z, x08z, x10–x13 *_legend); at S = 2,000 K and 1,900 K the two triangles overlap each other (x12) — two marks at one
  value, no text under them.
- TW2-W7 · F · The legend's text row reshuffles as the pointer moves: hovering any cell moves the title 226 px right, from x 440 to
  past S's triangle (x00 → x01, x08); a label can sit 200 px or more from its triangle with the title between them — S = 3,000 K:
  «Full brightness at 3,000 K» starts at x 872, its ▼ at 660 (x08z); S = 500 K: the cursor's ▼ at 1,900 K, «Cursor: 1,900 K»
  after the title (x10). M0-D250's deviation («the title yields … the strip's 44 px has no room for a row of its own»). The lead
  at M0-V12, of the top bar: «I dont like when an interaction in a bar moves the whole bar».
- TW2-W8 · F · The status line reads «1 steps per frame» at ×1 (x00, giant_p008) — `status.line` «{steps} steps per frame» as
  frozen (§4 strings), no singular.
- TW2-W9 · O · A fresh Sun-like cloud, uniform 1,900 K, reads «Surface: 2,250 K · Core: 1,900 K» after its first step (x21): the
  surface hotter than the core on a cloud with no source.
- TW2-W10 · D · The legend's cursor label is not capped: over the Giant's silicon core «Cursor: 81.3 billion K» on the bar while
  the inspector reads «Temperature: over 3.3 billion K» for the same cell and the readout «Core: over 3.3 billion K» (giant_p026,
  step 7,510). §4.2 gives `legend.cursor` «with the inspector's temperature»; M0-D257 capped `reading` (the readout, the
  inspector) and left format.rs `legend_cursor_temperature` on the uncapped `temperature` — its own doc says «as the inspector
  reads it» (source read once, triage).
- TW2-W11 · F · The rate line reads «1 s ≈ 26,000 seconds» and «1 s ≈ 3.66 days» on the Giant's late stages (giant_p025, p026):
  §4.12's unit ladder has no minutes or hours, so 7.2 hours a second shows as 26,000 seconds.
- TW2-W12 · O · M0-D256 holds in the window: a fresh Sun-like (game 1, slow-down ticked, Max) on its main sequence at 409 million
  years, step 11,274, ≈ 12 million years per 250 steps; paused, Brush iron (size 8) held 0.5 s on its centre → the centre cell
  «Hydrogen 60.4 % · Helium 24.0 % · Iron 14.1 %» at once (iron_paint1), back to Max for 6 min: 433 million years 250 steps later
  (the one fast read, ×2), then 9–14 million years per 250–300 steps to 865 million at step 21,736 (iron_p*, logs 21:08–21:14) —
  no leap; walk 1's iron leapt 467 million → 6.38 billion years in 2 min (TW-W13). It stays «Main sequence: burning hydrogen»
  (walk 1: «Supergiant: iron core»). The paint is heavy: the star reads 0.958 → 1.72 Suns after it, the core 2.02 → 22.1 million
  K the next read, then 11.5–18.0 million K — the iron's weight, through the physics.
- TW2-W13 · O · The star's «Surface» reads 10.0 K (the floor) for two steps after a paused edit elsewhere in the world — 13,800 K
  before (step 21,736), «10.0 K» at 21,737 and 21,738 after a hydrogen stroke painted 300 px away, then 8,520 K and on (x23,
  logs 21:15); walk 1's TW-W26 met the neutron star's surface flicking 10.0 K ↔ millions. Not chased (the M0-TZ flag of TW-W26).
- TW2-W14 · O · A painted stroke's edge heats as it flows into vacuum: hydrogen painted at 725 K (paused), seven steps later the
  cells at the brush discs' cusps read 1,380–1,410 K at density 0.070–0.074 and Mach 0.55, the stroke's body 738 K (x24, x24z);
  after one step at the world's corner a few cusp cells already glow near-white at S = 2,000 K (x21_after_one_step_cornerz).
  Gas expanding into vacuum cools in nature; cause not measured (the scribe's reading: the vacuum interface's low-density cells).
- TW2-W15 · O · M0-D257's anchor holds: the clean Sun-like (game 2) reads «Core: 15.1 million K» with its centre cell at
  «Hydrogen 35.1 %» (5.17 billion years, step 80,730) and 16.9 million K at 33.2 % (5.44 billion) — the Sun's 15.7 million K at
  X_H,c 0.35 within the cell under the drop point (sun_p054–p055). The rest of the road: 1.45 million K at ignition (step 2,343),
  2.00 million K at 355 million years, 6.78 million K at X_H,c 0.50, 46.8 million K at 0.154, 146 million K as hydrogen runs out
  (9.21 billion years) — the core warms a hundred-fold over the main sequence.
- TW2-W16 · O · M0-D257's cap holds on the big stars: «Core: over 3.3 billion K» on the Giant at «Supergiant: burning helium»
  (first at step 1,496), oxygen and silicon (giant_p025–p030) and on the Massive from «burning oxygen» to «Supernova» (massive_p047
  …, ev02a); the inspector's cell the same (giant_p026). Under the cap the Giant's helium core swings 580 → 13.5 → 2.09 → 1.24 →
  13.1 million K between reads (steps 1,799–3,206), below the Sun-like's hydrogen-burning core of the same minutes.
- TW2-W17 · O · The Giant's age crawls through its helium burning: 1.53 million years from step 2,064 to 3,206 (≈ 7 t.u., «1 s ≈
  25–573 years»), then on to 5.75 million at oxygen (7,250) — the burned-fuel clock (M0-D256) following a centre whose helium sits
  at 5.81 % under 64.5 % hydrogen (giant_p008's cell) — no leap, no step back.
- TW2-W18 · O · M0-D253 holds on the Massive (game 4, slow-down ticked): ignition banner at step 722, Max between banners →
  «burning helium» 10,951 → oxygen 14,929 → silicon 16,367 → «Supergiant: iron core» 17,576 → banner «Slowed down: supernova —
  press + to speed up again» at 21,533 → «Neutron star» 25,587 (sim 216.5) → «Ending: neutron star» at 27,781 (sim 227.1, 10.6
  t.u. later; massive_p101). Under «Supernova» and «Neutron star» the line reads «Fate: supernova, then a neutron star»
  throughout (massive_ev02a … p100), the mass falling 6.69 → 2.57 Suns; walk 1 read «Fate: white dwarf» there (TW-W25). Before
  the collapse, under «Supergiant: iron core», it still predicts from the falling mass: «white dwarf or supernova, then a …
  (close call)» from 9.12 Suns (massive_p058–p067) — outside D253's rule (from the supernova on), the scribe's note.
- TW2-W19 · D · On the Massive the latch's slow-down never comes at its iron core and comes twice after its supernova, both times
  as «Slowed down: iron is breaking up in the core — press + to speed up again»: no slow-down through 4,000 steps of
  «Supergiant: iron core» (17,576–21,456, «Speed max» at all 14 reads, massive_p053–p067), then ×0.1 with that banner under
  «Supernova» at 23,992 (sim 208.8, 12 t.u. after the supernova; massive_ev03a–c) and under «Neutron star» at 26,820 (sim
  222.5; massive_ev04a–c). §1.8.5 arms the latch on any cell's N_Fe rate > 0 or a sink formed (P3) and re-arms after 1.0 t.u.
  quiet; M0-D252 gave every cut the iron banner. After the supernova there is no core left to break up — a player at Max over a
  neutron star is slowed with a banner that names an event of the star's past. Which of the two causes set it: not measured.
- TW2-W20 · F · Through the Massive's 20-t.u. supernova (sim 196.4–216.5, 4,000 steps, 6 min of wall clock) the age stands at
  «12.5 million years» under «1 s ≈ 0.00 milliseconds» (massive_p073–p090), then leaps to 117 million at the neutron star's
  second read (remnants add 10⁸ years a t.u., §1.10.4) — walk 1's TW-W26 second half, flagged to M0-TZ, as it was. The neutron
  star's surface again 10.0 K ↔ 72.0 million K between reads (p092–p101).
- TW2-W21 · O · No core-collapse banner met on either big star: the Giant goes «burning silicon» (8,467, Max) → «Supernova»
  banner (8,554), the Massive «iron core» (21,456, Max) → «Supernova» banner (21,533) — whatever collapse came between fell
  within one poll (≈ 1–7 s); M0-D252's `banner.core_collapse` is not seen in the window, not falsified either (the scribe's
  poll, not a frame-exact watch).
- TW2-W22 · O · The Sun-like shows «Giant: burning a helium shell» after «Supergiant: burning silicon» with a 99.7 % iron centre
  (step 156,564, sun_p108) — §0.5 [M0-D227] lets he_shell «follow any of them» and names «the Sun-like's he_shell after si_burn
  stays» (the lead at M0-D227: «Whole ladder (Recommended)») — as ruled, nothing filed.
- TW2-W23 · F · The Sun-like's «Red giant» is neither red nor a giant: at «Red giant: burning helium» (step 136,581 on) the window
  draws a 60-px blue-white disc (sun_p077) and the readout climbs «Surface: 39,100 → 79,600 K» while the mass falls 0.685 → 0.346
  Suns; «Supergiant: burning silicon» reads 134,000–161,000 K at 0.13–0.22 Suns (sun_p079–p107). The main sequence already heats
  4,410 → 33,900 K and sheds 0.96 → 0.72 Suns (sun_p0xx). Walk 1's log reads the same (Red giant 38,000–65,700 K, iron core
  277,000 K – 17.8 million K; logs/M0-TW.log.drive 09:33–09:42), never journalled. The labels come from §4.6's table by stage and
  mass; the picture is a star stripping to its core. Cause not measured (the haze leaving at the edges, TW-W5, is the scribe's
  guess).
- TW2-W24 · O · The Giant's ending is seen in the window for the first time: ignition banner at 793 → «burning helium» 1,496 →
  oxygen 7,250 → silicon 7,510 → «Slowed down: supernova» banner 8,554 → «Black hole» 8,614 (sim 76.5) → «Ending: black hole»
  at step 25,227, sim 131.0 (giant_p116) — 54.5 t.u. of hold (§1.9.5's max(10, 20 τ_dyn) [M0-D78], the hole's ring of ejecta
  in τ_dyn); walk 1 stopped at t 121.2 before it, M0-TD's headless life met it at t 117.3 (R22: one more run's reading, not
  chased). Under «Supernova» and «Black hole» the line read «Fate: black hole» all the way down from 33.7 to 15.9 Suns — M0-D253
  holds (walk 1: «supernova, then a neutron star» from 20.7 Suns, TW-W18). 30 min of wall clock from the drop.
- TW2-W25 · F · Hovering the black hole reads «Cell · Empty space» (giant_p031 … p117): the 15.9-Sun remnant's own cell is vacuum
  (the sink holds the mass), so the inspector, pointed at the object the panel calls «Black hole», says nothing is there; the
  panel beside it gives the hole «Surface: 4,830 K · Core: 25,200 K» (TW-W20's family).
- TW2-W26 · O · A second reader (a Sonnet sub-agent, the lead's offer) read the Giant's and the Massive's logs blind and met the
  scribe's W16, W18–W21, W24 and adds, measured from the log: the Giant's age 40.0 thousand → 1.08 million years between two
  reads 15 s apart at its helium ignition (steps 1,059 → 1,496, «1 s ≈ 0.00 milliseconds» on the second) — a large step, not a
  decrease; the Massive's centre cell frozen (composition, density, speed 0.00) for 40 t.u. after the supernova while its
  temperature saw-tooths 265 K → 122 million K between reads (massive_p072–p081); the black hole's mass halving 33.6 → 15.9 Suns
  as its ring leaves (walk 1's TW-W18 read the same).
- TW2-W27 · F · The inspector breaks a label from its number at the panel's edge: «Hydrogen 73.5 % · Helium 24.8 % · Carbon» /
  «0.920 %», «Speed: 1.32e-5 cells per time unit (Mach» / «1.86e-6)» (sun_000_drop; the white dwarf's «Neutron matter» / «9.74 %»,
  sun_p163) — a wrap at a space inside a reading, and e-notation where every other figure reads in words (TW2-W11's «0.00
  milliseconds» its neighbour). Met first by the second reader (sub-agent 1, the UI review), confirmed on the picture.
- TW2-W28 · F · The Sun-like's iron banner comes nine times in 4.3 t.u.: «Slowed down: iron is breaking up in the core — press +
  to speed up again» at steps 173,817 · 174,720 · 174,969 · 175,360 · 175,967 · 176,178 · 176,459 · 176,730 · 177,033 (sim
  1,858.9 → 1,878.1, gaps 1.2–5.4 t.u., ≈ 15 s of wall clock apart at Max; sun_ev02a … ev10c), each a ×0.1 cut the player
  presses back, then «White dwarf: cooling» at 177,843 — the star never collapses. The first comes with «Core: 10.0 K», the
  centre cell «Iron 69.2 % · 10.0 K · density 328», «Surface: 30.0 million K», 0.0337 Suns (sun_ev02a): the banner names a
  breakup in a core the readout calls the coldest thing on screen. M0-D252 made the Sun-like's cut read iron, not collapse
  (it holds: no «core collapse» banner on the Sun-like); walk 1 met the cut three times as «core collapse» (TW-W31).
- TW2-W29 · O · The clean Sun-like's road (game 2, slow-down ticked, Max between banners; first step of each): «Collapsing cloud»
  110 → ignition banner and «Main sequence: burning hydrogen» 2,343 → «Red giant: burning helium» 136,581 → «Supergiant: burning
  oxygen» 149,592 → silicon 152,324 → «Giant: burning a helium shell» 156,564 (TW2-W22) → «Supergiant: iron core» 157,429 → the
  iron banners (TW2-W28) → «White dwarf: cooling» 177,843 → «Ending: white dwarf» 179,165 (sim 1,893.7, 21:42:35; walk 1:
  176,128, R22). «Fate: white dwarf» from the drop to the ending, never «failed star» after ignition (M0-D253's third clause, the
  scribe's reading, holds on this life). The remnant: 0.0340 Suns, its centre «Iron 65.0 % · Oxygen 16.6 % · Silicon 7.45 %»
  (sun_p166) — at z = 1 a 4-px speck the cursor's ring covers through the iron core (sun_p139 zoomed: from p117, step ≈ 160,900),
  bright again as the white dwarf (sun_p163); the 1-Sun cloud ends at 3.4 % of its mass (TW2-W23's road).
- TW2-W30 · O · The second reader (a Sonnet sub-agent) read the [sun] and [iron] lines blind; its adds, each re-read here on the
  log line or the picture named: «Surface: 10.0 K» beside «Core: 2.00 million K» on a 0.958-Sun main-sequence star (sun_p016, step
  10,427 — the crop confirms; again p032, p148, p157, iron_p030, p042, p047: the floor for a read, then 4,4xx K — TW2-W13's
  family, no edit needed); «Neutron matter 8–12.6 %» in the centre cell from the last iron banners into the first white-dwarf read
  (ev09b … sun_p164), gone by p165; «1 s ≈ 0.00 milliseconds» while the age moves 9.35 → 9.60 billion years (p101–p107), then the
  age stands at 9.60 for 21,000 steps of iron core (TW2-W20's family); the rung at «Max» running ×0.26–×0.40 most of the life and
  ×0.061 at 12 fps under the iron banners (sun_p161) — four games on one GPU (the header's caveat), a ten-fold jump with no press
  between sun_p033 (16,974, ×0.33) and p034 (19,357, «1 s ≈ 12.6 million years»); the stage labels a few thousand steps behind
  the centre cell («Main sequence» over Helium 56.2 % · Hydrogen 5.80 %, p074; «Red giant: burning helium» over Oxygen 52.8 %,
  p093); the collapsing cloud's centre cell at 15.1 million K at step 339 (p001) and 1.45 million K at ignition (2,343).
- TW2-W31 · O · M0-D254 holds: the clean Sun-like left at Max past its ending — «White dwarf: cooling · Ending: white dwarf» at
  all 56 reads from 179,165 to step 216,014 (sim 2,362.2; sun_p166 … p326, sun_final; the driver's wall limit at 21:50, then
  continued to 216,000 by the same route), no step back to «Supergiant: iron core», no «failed star»; walk 1 stepped back by
  213,281 (TW-W33). The remnant at the end is walk 1's picture: an S-shaped spiral of warm gas round the cursor, its centre cell
  «Iron 65.2 %» at density 0.760 moving at Mach 2.58 (sun_final), the mass falling 0.0340 → 0.0204 Suns, the age 10.8 → 57.7
  billion years, the surface 5,450 → 1,510 K and the core 10.0–34.8 K — «cooling», and leaving.

## Triage (E10 — collected first, measured once against the code, 2026-12-13)
Measured once against the code (the source reads named in each D's `Caused by:`) and the contract; forks put to the lead in two
blocks of four (2026-12-13, verbatim picks in each D's `Blocks:`). R22 applied once: the Sun-like's white dwarf met at 177,843
here and 176,128 in walk 1, the Giant's ending at t 131.0 here and 117.3 headless (M0-TD) — not chased.

| Entry | Disposition |
|---|---|
| TW2-W1, W2, W5, W6, W12, W15, W16, W18, W24, W31 | O — M0-D251, D255 (painting), D250 (1)(2), D256, D257 (anchor, cap), D253, D254 hold in the window; nothing filed |
| TW2-W3 | D — the paused edit pass records P0 and P2 alone, no block summary (edit.rs `apply_edits`, desktop.rs 1529–1534; §0.5 [M0-D255] «the star readout catches up at the next step»); the lead: «Show it at once (Recommended)» → M0-D261 |
| TW2-W4 | F — §1.12 per frame held (`heat_factor`, `cool_factor`, `paint_sigma`, edit.rs 187); the lead: «Per second held (Recommended)» → M0-D262 |
| TW2-W7 | F — M0-D250's layout (legend.rs `title_left`, `mark_label_lefts` 204–244); the lead: «Fixed places (Recommended)» → M0-D263 |
| TW2-W8, W10, W11, W27 | D (W10: format.rs:215 `legend_cursor_temperature` on `temperature`, not `reading`) and F (strings.rs:135, `AGE_UNITS` 18–27, the inspector's wrap); the lead: «All four in one D (Recommended)» → M0-D264 |
| TW2-W19, W28 | D/F — measured: P6 sets the latch on any N_Fe rate > 0 (react.wgsl 575–587: X_Fe > 0 and Y_eΣ past Σ_N, no temperature — the Sun-like's cold dense iron and the neutron star's both qualify; the Massive's iron core never passed Σ_N before its collapse), P3 on a sink formed, re-armed after 1.0 t.u. quiet (latch.rs `WINDOW`) — as §0.5 [M0-D92] rules («the game's slow-down still fires on any N_Fe rate»); W19's «D» re-read as F (as ruled); the lead: «Once per star (Recommended)» → M0-D265 |
| TW2-W23, W29 (the remnant's mass) | F, cause not measured; the lead: «Measure the cause first (Recommended)» → M0-D266 (`(usual)`) |
| TW2-W25 | F — §4.6 (a vacuum cell reads `inspect.vacuum`; the hole's mass is the sink's); the lead: «Name the hole (Recommended)» → M0-D267 |
| TW2-W13, W20, W30 (Surface 10.0 K flicker; «1 s ≈ 0.00 milliseconds» and the frozen age; the rung's «running ×0.06–×0.40» at Max with four games on one GPU) | F/O — walk 1's TW-W26 and TW-W9 families, already flagged to M0-TZ; re-flagged with walk 2's numbers |
| TW2-W9, W14, W26, W30 (the stage labels' lag, neutron matter in the white dwarf, the cloud's 15.1-million-K centre at step 339) | O — the physics as built, not chased; flagged to M0-TZ for M1 |
| TW2-W17, W21, W22 | O — the burned-fuel clock as M0-D256 gives it; the collapse banner not met in a poll (not falsified); he_shell after silicon ruled by §0.5 [M0-D227] — nothing filed |

**The gate.** The lead, 2026-12-13: «Withhold, fix, walk again (Recommended)» — approval withheld: **NO-GO**. M0-D261 … M0-D267
are filed in Close-out above M0-TW (which stays below them, E8); walk 3 (reports/walk3.md, TW3-W…) re-walks them after M0-D267.
