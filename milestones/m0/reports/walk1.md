# M0-TW — walk 1: a star's life (the journal, append-only — E10)

By M0-TW, 2026-12-11, on linux-pc (laserax-ai). **Who walked:** the agent, on the lead's word — «do the walk for me, look at
the pictures and stuff and make sure its right» — not the lead's hands; the lead's approval closes the gate (Pass). **Route:**
`build/target/release/sandbox-reactions --status-port 47821 --adapter "RTX 5090"` (tree of 2026-12-10, binary 10:11, newer than
every source) in a private Xvfb display (:97, 1920 × 1080, R4) started and stopped by this task, the window 1760 × 940 at 0,0;
input by xdotool (pointer, buttons, wheel, keys), pictures by ImageMagick `import` → images/tw/, the status port read beside each.
Not start.sh on the lead's Wayland desktop: the launcher's own boot is the `launcher` case's, not re-walked here. **What this
route cannot show:** motion and its smoothness, input feel; the fps read is NVIDIA presenting into a software X server (a copy
per frame), not the lead's window. Long lives: the lead, «All three to the end (Recommended)», then «we can cut short the 80
minute run to 30 minutes and assume itll end properly».

## Journal (numbered as met; D = defect, F = friction, O = observation, A = the scribe's own assertion falsified)
- TW-W1 · F · The world's edge cannot be seen: inside and outside the 800 × 800 world are both #05070D (bg.space is both the
  background and vacuum, §4.11 — conformant), so where matter «leaves for good» is invisible until the inspector flips from
  «Empty space» to «Hover over a cell to inspect it.» (world at x 440–1239, y 44–843 of the window; w00_boot).
- TW-W2 · A · «Esc does not disarm the preset» (w06) — FALSIFIED: the private display runs no window manager, so the window had no
  keyboard focus (XGetInputFocus → PointerRoot); after `xdotool windowfocus` Esc disarms, the hint goes and the brush ring is back
  (w08). Every key in this walk is sent after the focus is set.
- TW-W3 · D · The legend's cursor triangle is drawn over the title: hovering the fresh Sun-like cloud (1,900 K) puts the white ▼ on
  the «s» of «Temperature — colour and brightness» (w09_drop_paused, zoomed). M0-D135 moved the mark *labels* clear of the title;
  the triangles share the title's row and nothing keeps them off it — any mark under ≈ 2,000 K on the Glow bar.
- TW-W4 · D · The same triangles cover the marks' labels too: at S = 3,000 K with the cursor on 3,790 K, the white ▼ sits on the «F»
  of «Full brightness at 3,000 K» (w13_view_glow, zoomed) — the overlap test M0-D135 built places labels against labels and the
  title, never against the other mark's triangle. One D with TW-W3 at triage.
- TW-W5 · O · A Sun-like cloud's thin haze spreads to the world's edges within ≈ 4,000 steps and draws a straight-sided polygon
  (flat at the four edges, straight chords at the corners) round the star in Heat, Element and Density (w13_view_*): the
  «squarish halo» M0-D121 named and demo.md item 3 flagged — what the eye reads at the main sequence is a big purple or grey
  polygon filling the world, the star a 30-px dot in it. Mass 1.00 → 0.947 Suns by then: the haze leaves at the edges.
- TW-W6 · F · Painting while paused shows nothing and keeps almost nothing: Brush held 1 s (≈ 130 frames) paused → the cell
  unchanged; one Step → one frame's worth (Iron Σ 0.160, against Σ 1.33 for a 0.6 s hold running, w29a/b); Heat held 1 s paused
  → unchanged, one Step → ×1.57 once (1,420 → 2,230 K, w28a–c); Cool the same back (1,430 K, w28d). A preset drop while paused
  shows at once (it runs one step, 33,531 → 33,532, w09). §1.12 says «each frame the button is held»; edits apply in P0, so a
  paused frame applies none — a player who pauses to paint a shape sees an empty world.
- TW-W7 · O · The paused Step walk of demo.md item 4, mid-life: 50 Steps → exactly 50 steps (47,411 → 47,461), the readout
  follows each (age 465 → 467 million years, core 1.50 → 1.51 million K), the rate line hidden while paused (w30a/b): item 4 was
  the capture's one-frame artefact, not the window's.
- TW-W8 · O · The Sun-like's core reads 1.18 million K at ignition and 1.4–1.5 million K on the main sequence (w10, w20–w22),
  surface 2,600–4,630 K; §1.10.2 anchors T_H ↔ 1.571 × 10⁷ K «the Sun's centre» — a burning Sun-like shows a core ten times
  cooler than the Sun's. To measure at triage: the sandbox core T against T_H in physics.json.
- TW-W9 · O · Speed and rate readings, main sequence, status port over 10 s: ×0.1 → 0.080 t.u./s at 49 fps, readout «Speed ×0.1»
  (no «running», §1.8.3: owed += rung / f_target, so below 60 fps every rung is slow by fps/60, silently); ×1 → 0.299 t.u./s
  (readout «running ×0.38»); Max → 0.497 t.u./s («running ×0.55»), 3 steps a frame, 17–24 fps. Rate line: ×0.1 755–858
  thousand years, ×1 (running ×0.44) 1.49 million, Max (×0.75) 2.55 million (w20–w22) — Max/×1 in proportion, ×0.1 ≈ 2.5 × its
  share. Every numbered rung from ×1 up runs slower than Max (1 step a frame at f_target 60 against N_max at 30, §1.8.3, §1.8.6).
- TW-W10 · D · The Glow legend bar drops a click shorter than a frame: `xdotool click` (press and release back to back) at x = 707
  and x = 800 left S at 3,000 K and 10,100 K (w35b, w40a); a press held 150 ms at x = 600 set 631 K, the bar's own reading
  (w40b), and a press-drag-release set 10,100 K (w39a). The world, the panel buttons and the presets take the same click. A
  touchpad's tap-to-click sends press and release together — the bar likely reads «button down this frame» where egui's
  `clicked()` would catch it (M0-T132; source not opened, triage).
- TW-W11 · F · The legend's S triangle also lands on the title at a low setting: S = 500 K puts the orange ▼ on the «b» of
  «brightness» (w31_glow_500, zoomed) — TW-W3's cause, the setting's mark.
- TW-W12 · O · Walked as written: arm → outline under the cursor, no brush ring, hint under the legend (w01, w02); no-room click →
  «Not enough room here for this star.» red in the hint's slot for ≈ 3 s, still armed (w03–w05, M0-D136 holds); Esc disarms
  (w08); a drop while paused shows the cloud at once, «Mass: 1.00 Suns» — the brush added nothing under the click (w09); +
  clears the banner and goes up one rung (w11); Max «Speed max (running ×0.57)» (w12); F1–F4 views and their legends (w13);
  wheel zoom round the cursor, middle-drag pan, Home (w14–w17, M0-T129's input path); Brush, Eraser, Heat, Cool, element pick,
  right-click (w18–w27); Glow typed value and Reset, Heat «Fit to view» → 989 K–1.53 million K (w31–w34); edge toggle both
  ways (w36, w38); Delete → «Clear the world? Everything in it will be lost.» · Clear · Cancel, Cancel keeps the star (w37, w38).
- TW-W13 · D? · Iron painted beside a main-sequence Sun-like turns it into «Supergiant: iron core»: two iron dabs (w19, w29b) and a
  hydrogen stroke (w18) drawn at 08:41–08:45; at 08:47 (step ≈ 49,400, ≈ 16,000 steps after the drop) the readout reads
  «Supergiant: iron core · Mass: 1.68–1.88 Suns (moving frame to frame) · Fate: white dwarf · Age: 6.38 billion years ·
  1 s ≈ 416 seconds · Core 9.8–12.8 million K» (logs/M0-TW.drive.log 08:47:38–08:48:18, w41*); the Element view shows the iron
  streaming in and a red dot at the core (w41_sun_ironcore_element). At 08:45 it read main sequence, 0.995 Suns, 467 million
  years (w30b). Three things to measure at triage: «Supergiant» at 1.7 Suns (§4.6: «Supergiant» rows when M ≥ M_up); a stage
  label from a painted pollutant with a white-dwarf fate beside it; the age 467 million → 6.38 billion years in ≈ 2 min wall
  against §1.10.4's «never jumps» (G-AGE). The walk's Sun-like life is spoilt by the scribe's own paint — re-walked clean (below).
- TW-W14 · F · A Clear confirmed while paused empties the readout at once («No star yet. Paint gas or drop a star.») but the world
  keeps drawing the star, its haze and the inspector's reading (Hydrogen 99.9 %, 2,680 K) until the next step; one Step clears it
  (w43b, w44). Same cause as TW-W6: edits land in P0, a paused frame runs none.
- TW-W15 · O · M0-D122's window repro walked: a Sun-like on its main sequence at Max (86.7 million years, «running ×0.65»), Delete
  → Clear: no banner over the emptied world for 20 s, «Slow down for big events» ticked (w47_d122_t01–t20) — holds.
- TW-W16 · F · An empty world at Max runs 8–10 fps: «Speed max (running ×350)», «84 steps per frame», ≈ 110 ms a frame against
  Max's f_target 30 (status port, five reads over 10 s; w48). N_max = (1000/30 − R)/c_step with c_step GPU-timestamped: cheap
  steps' per-step wall overhead is not in it, so the plan overshoots the frame ≈ 3 × — the window answers input at ≈ 9 Hz. With a
  main-sequence star Max reads 12–24 fps, also under 30 (W9). Reported, never graded (§1.8.6) — the lead reads it.
- TW-W17 · A · «Sun-like #2 fired no ignition banner» — WITHDRAWN: the scribe's detector grepped `#3A2A0B` in ImageMagick's
  16-bit `txt:` output (`#3A3A2A2A0B0B`), so it could never match; the banner was not looked for. Re-walked with an 8-bit read.
- TW-W18 · D · The Giant's readout never shows its ending, and its «Fate:» contradicts its stage: the black hole holds from t ≈ 74.3
  (step ≈ 8,600) to the walk's last read at t = 121.2 (step 22,877) — 47 t.u., §1.9.5 swaps the prediction for the ending after
  10 t.u. — yet the line stays «Fate: …» and, as the ejecta leave and the object's mass falls 33.6 → 16.3 Suns, reads «Fate: black
  hole» → «supernova, then a neutron star or black hole (close call)» (from 27.4 Suns, t 86.1) → «supernova, then a neutron star»
  (from 20.7 Suns, t 97.1) under «Black hole» (logs/M0-TW.log.drive 09:03–09:12; giant/g20_readout). M0-TD's headless run met
  `ending` at t 117.3: the event exists, the window's readout does not show it.
- TW-W19 · O · The Giant's road on the RTX 5090, slow-down ticked, Max between events: ignition at step 801 (banner «Slowed down:
  hydrogen ignition — press + to speed up again», ×1, running ×0.21) → «Supergiant: burning helium» by 1,650 → oxygen by 7,377 →
  silicon by 7,818 → banner «Slowed down: supernova — press + to speed up again» at 8,551, ×0.1, «Remnant: ringed in the world»
  → «Black hole» by 8,627 (giant/giant_ev1*, ev2*, p0*). The core-collapse banner was not caught: the supernova follows 16 steps
  later and takes the slot within the scribe's 0.5 s poll — at ×0.1 those 16 steps fit in about one frame, so a player meets it
  as a flash at most. The life to t 121 took 20 min of wall clock (drop 08:52:43; Max ran ×0.14–0.30 before the supernova,
  ×0.022–0.10 after, 6–22 fps).
- TW-W20 · F · The Giant's readout numbers do not read as astronomy: Core 4.20 billion K at «burning helium» (step 1,650), then
  989,000 K (2,765), 17.7 million K (3,980); Core 49.5 billion K at «burning oxygen», 252 billion K and 1,290 billion K at
  «burning silicon» (§1.10.2 extends the O–Si segment above T_Si); Surface 880,000 K on the protostar, 1.80 million K at
  helium; on the black hole «Surface 3,230 K · Core 29,000 K» and an age of 4.71 billion years (§1.10.4: remnants add 10⁸ years a
  t.u.) for a 40-Sun star's black hole (drive log; giant/g20_readout).
- TW-W21 · O · M0-D138 walked: the remnant's accent ring shows in Glow, Heat, Element and Density at z = 1 and z = 8
  (giant/g11_z1_*, g12_z8_*); at z = 8 the black hole is a 5-cell plus and the Glow shows an X of grid-aligned streaks round it
  (giant/g12_z8_glow) — demo.md item 3's four-lobed family.
- TW-W22 · O · Demo item 1 read: the Giant's ejecta halo (giant_p013, column x = 840) runs flat plateaus (17 px, 73 px) between
  ramps 5–7 px wide, a smooth gradient inside — shells (shock fronts a few cells wide), not colour banding (no 1-px steps).
- TW-W23 · O · M0-D139 walked: the Massive with «Slow down for big events» cleared shows «Hydrogen ignition — the cloud has become
  a star» in the banner's place from step ≈ 725 for ≈ 5 s (13 frames at 0.42 s; massive/notice/n013–n025) — holds.
- TW-W24 · O · The Massive's road, slow-down cleared, Max throughout (logs/M0-TW.log.drive 09:14–09:27): main sequence → «Supergiant:
  burning helium» by 11,598 → oxygen 16,090 → «iron core» 17,510 → «Supernova» 21,289 («Remnant: ringed in the world») →
  «Neutron star» 25,662 (t 214.8) → «Ending: neutron star» by 27,008 (t 221.4); no banner at the collapse or the supernova, the
  clock at Max throughout («running ×0.10» through the supernova) — the cleared route as §1.8.5 gives it. Zoom 1 and 8 in Glow and
  Density show the ringed remnant (massive/m20, m21). 15 min of wall clock from the drop.
- TW-W25 · D · Same as TW-W18's second half on the Massive: the «Fate:» line follows the object's falling mass under remnant-side
  stages — «white dwarf or supernova, then a neutron star (close call)» at «iron core» 8.18 Suns, «Fate: white dwarf» under
  «Supernova» from 5.52 Suns and under «Neutron star» (4.02 Suns) until the ending replaced it at t ≈ 221 (drive log 09:20–09:24).
- TW-W26 · F · The neutron star's «Surface» flips between 10.0 K and 7–53 million K from one 15-s read to the next (09:24–09:27);
  through the 2.5-min «Supernova» stage the age stands at 12.6 million years under «1 s ≈ 0.00 milliseconds».
- TW-W27 · O · The same Sun-like preset at Max runs ×0.87–2.1 at 26–28 fps in a fresh game (Sun-like #3, 09:28–) against ×0.44–0.57
  at 12–17 fps in game 1 (W9), which had run 45 min on an empty world and carried the scribe's paint — not chased, both read.
- TW-W28 · O · Readout of the endings' carried items: «the window's own frame times» — the status line's fps is the record: empty
  world 358 fps at ×1, 8–10 at Max (W16); Sun-like main sequence 21 at ×1 (running ×0.23–0.44), 12–28 at Max; Giant 6–22, Massive
  9–37 at Max — RTX 5090 under Xvfb. Demo item 2: Glow draws every star over ≈ 3,000 K as a flat white disc (w10, w13), its
  structure in Heat and Density (w13) — as built (S = 3,000 K). Demo item 5: the ring at the pointer is the brush outline, live
  it follows the pointer and gives way to the cloud's outline when a preset is armed (w01) — no artefact.

- TW-W29 · O · The clean Sun-like (#3, fresh game, no paint, slow-down ticked, Max between events) walked to its ending in 17 min:
  ignition banner and ×1 (sun/sun3_ev1*), main sequence at Max «running ×5.4–7.2», 20–28 fps (09:29–09:34) → «Red giant: burning
  helium» by 141,829 → «Supergiant: iron core» by 154,863 → «White dwarf: cooling · Ending: white dwarf» by 176,128 (09:44:50;
  sun/sun3_p034) — the third ending seen in the window, not assumed. Age 13.9 billion years there (G-AGE's 1.21 × 10¹⁰ × 1.5).
- TW-W30 · A · TW-W8's «a burning Sun-like shows a core ten times cooler than the Sun's» — HOLDS ONLY EARLY: the clean Sun-like's
  core reads 2.15 million K at 1.03 billion years and 21.3 million K at 6.79 billion years (drive log 09:31, 09:33); it warms ten-fold
  over the main sequence. The anchor question stands (T_H ↔ the Sun's centre at X_H,c = 0.35, §1.10.2) — told to the lead.
- TW-W31 · F · «Slowed down: core collapse — press + to speed up again» fires three times on the 1-Sun star at «Supergiant: iron core»
  (steps 169,521, 169,924, 170,255; sun/sun3_ev2a–ev4a), each after the scribe's 0 → Max, and the star then becomes a white dwarf —
  no collapse. §1.8.5: the latch is set by any cell's N_Fe rate > 0 and re-arms after 1.0 t.u.; the banner names a collapse that
  never comes.
- TW-W32 · D · Under «Supergiant: iron core» at 0.132 Suns the Sun-like reads «Fate: Failed star (too light to ignite) or white
  dwarf (close call)» (09:38:42–09:43:07): a star that has burned to iron is predicted «too light to ignite». TW-W18's family.
- TW-W33 · D · After its ending the Sun-like's readout steps back: «White dwarf: cooling · Ending: white dwarf» at 176,128 (09:44:50)
  → at 213,281 (the game left at Max 09:46–09:53 while the lead answered the forks; paused) «Supergiant: iron core · Mass: 0.0124
  Suns · Fate: failed star (too light to ignite) · Age: 53.6 billion years · Surface 1,800 K · Core 17.9 K» (sun/s20_readout); the
  remnant has split into two cold clumps on an S-shaped spiral, one object (no «Right-click» hint; both right-clicks read the same,
  sun/s20, s21_z8_*, s22, s23). A stage stepping back is a defect by R22's own text. Cause not measured. The white dwarf's «Core»
  read 10.0 K (the floor) from 173,758 on.
- TW-W34 · O · The Sun-like's walk ran 12 min (#1, 08:38–08:50) + 25.5 min (#3, 09:28–09:53) — 7.5 min over the lead's 30-min cap:
  the game ran on at Max after the driver stopped (09:46), while the fork dialog was open; that overrun is where TW-W33 was met.

## Triage (E10 — collected first, measured once against the code, 2026-12-11)
Measured once against the code (source reads named in each D's `Suspected cause`) and the contract; forks put to the lead in two
blocks of four (2026-12-11, verbatim picks in each D's `Blocks:`). R22 applied once: the Giant's `ending` met at t 117.3 headless
(M0-TD) and not by t 121.2 in the window — not chased; the fate line beside it is filed.

| Entry | Disposition |
|---|---|
| TW-W1 | the lead: «1-px border (Recommended)» → M0-D251 |
| TW-W2, W17 | A — the scribe's own route (no focus; a 16-bit colour read); falsified, nothing filed |
| TW-W3, W4, W10, W11 | D — legend.rs/desktop.rs measured (triangles in the title's row; the bar reads `primary_down()` only) → M0-D250 |
| TW-W5, W21, W22 | O — M0-D121's known halo; M0-D138 holds; demo item 1 reads as shells — nothing filed |
| TW-W6, W14 | the lead: «Apply at once (Recommended)» → M0-D255 (`MAX_EDITS` = 8 measured: Heat's ×1.57 = 8 frames) |
| TW-W7, W12, W15, W23, W28 | O — walked as written (demo item 4, presets, M0-D122, M0-D139, items 2 and 5) |
| TW-W8, W20, W30 | the lead: «Re-anchor and cap», then «Re-anchor at 0.35 + cap» → M0-D257 (W30 the scribe's correction, told before the second pick) |
| TW-W9, W16, W27 | O — §1.8.3/§1.8.6 as built (f_target, GPU-timed c_step); performance is reported, never graded (M0-TJ2) — flagged to M0-TZ |
| TW-W13 | the lead: «Count burned fuel (Recommended)» → M0-D256 («Supergiant: iron core» is iron_core's only label, §4.1 — not filed) |
| TW-W18, W25, W32 | the lead: «Remnant names it (Recommended)» → M0-D253 (W32's «never failed star after ignition» the scribe's reading, marked) |
| TW-W19, W24, W29 | O — the three roads; every ending reached in the window |
| TW-W26 | F — the neutron star's surface flicker and the supernova's frozen age: not filed (the lead's fate/kelvin picks do not cover it) — in the handoff, flagged to M0-TZ |
| TW-W31 | the lead: «Name it truly (Recommended)» → M0-D252 |
| TW-W33 | D, cause not measured → M0-D254 (`(usual)`) |
| TW-W34 | O — the Sun-like's 7.5 min over the lead's cap, said in the handoff |

**The gate.** The lead, 2026-12-11: «Withhold, fix all in M0 (Recommended)» — approval withheld: **NO-GO**. M0-D250 … M0-D257
are filed in Close-out above M0-TW, which was moved below them (E8); walk 2 (reports/walk2.md, TW2-W1…) re-walks the fixed
items after M0-D257.
