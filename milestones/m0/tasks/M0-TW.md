# M0-TW — walk 1 (2026-12-11, linux-pc)

## Route
- The lead's word: «do the walk for me, look at the pictures and stuff and make sure its right» — the agent walked; the lead's
  approval closes the gate. Risk said once at the start: an agent's walk in a private display cannot show motion, smoothness or
  input feel, and the approval stays the lead's.
- Box: linux-pc (laserax-ai), `rung_record.py now` → model=claude-opus-5-5 level=xhigh plugin=installed (the heading's rung).
- Binary: `build/target/release/sandbox-reactions` of 2026-12-10 10:11 (newer than every source file; no rebuild).
- Display: `Xvfb :97 -screen 0 1920x1080x24 -nolisten tcp`, started and stopped by this task (R4). NVIDIA's Vulkan presents into
  it: `SR-ADAPTER name=NVIDIA GeForce RTX 5090 backend=Vulkan driver=NVIDIA`. The window 1760 × 940 at 0,0; the world at
  x 440–1239, y 44–843 (scale 1).
- Input: xdotool (pointer, buttons 1–3, wheel 4, keys after `xdotool windowfocus` — no window manager, TW-W2). Pictures:
  ImageMagick `import -window root`. The status port 47821 (`--status-port`), read beside each shot.
- Driver: a scratch script (session scratchpad, not kept) polled the status port every 0.5 s, read the banner's pixel (840, 56)
  as #3A2A0B at 8-bit depth (the first, 16-bit read was the scribe's bug, TW-W17), shot each banner at +0, +2, +5 s, pressed 0
  (Max) after 8 s, shot every 10–30 s and OCR'd the top bar and the readout with tesseract → logs/M0-TW.log.drive.

## Sessions (wall clock, America/Toronto)
| Game | Life | Wall | Images |
|---|---|---|---|
| 1 | UI walk, Sun-like #1 (08:38–08:50; spoilt by the scribe's iron, TW-W13), Sun-like #2 for M0-D122 | 07:55–08:52 | images/tw/w00–w48, images/tw/sun/sun_p* |
| 2 | Giant to t 121.2 (black hole from t ≈ 74.3) | 08:52–09:12 | images/tw/giant/ |
| 3 | Massive, slow-down cleared, to «Ending: neutron star» | 09:13–09:27 | images/tw/massive/ (notice/ = M0-D139) |
| 4 | Sun-like #3, clean, to «Ending: white dwarf» (176,128) and on to 213,281 | 09:28–09:53 | images/tw/sun/sun3_*, s20–s23 |

images/ is git-ignored (52 MB here); logs: logs/M0-TW.log (every shot with its status line), logs/M0-TW.log.drive and
logs/M0-TW.drive.log (the driver), logs/M0-TW.game5090*.log (each game's stdout: the SR-ADAPTER line, no SR-ERROR, no panic).

## The lead's answers (verbatim picks)
1. Long lives: «All three to the end (Recommended)», then «we can cut short the 80 minute run to 30 minutes and assume itll end
   properly» — the Sun-like reached its ending anyway (17 min in game 4); 12 + 25.5 min of Sun-like walked, 7.5 over the cap
   (game 4 ran on at Max while the second fork dialog was open).
2. Forks, block 1: «Apply at once (Recommended)» · «Remnant names it (Recommended)» · «Re-anchor and cap (Recommended)» · «Count
   burned fuel (Recommended)».
3. Forks, block 2: «Re-anchor at 0.35 + cap (Recommended)» · «Name it truly (Recommended)» · «1-px border (Recommended)» · the
   gate «Withhold, fix all in M0 (Recommended)».

## What this walk did not prove
- Motion, smoothness and input feel (NOT PROVEN — static capture); the fps figures are NVIDIA presenting into a software X
  server, not the lead's Wayland window.
- start.sh's own boot on the lead's desktop (the `launcher` case's; not re-walked).
- The core-collapse banner's on-screen life on the Giant (≈ one frame; TW-W19).
- `--measure-ui 600` (render_reserve_ms) stays the lead's desk run (M0-V17's flag) — not run.
- The web build: «the web build's star by eye until M0-D144 lands» — M0-D144 DONE 2026-11-02, N/A, superseded by M0-D144.
- The brush's lost tap (M0-D250 item 2's second half): source only.

## Carried flags answered
- M0-V12: glow in the window (w10, w13), speed readout at ×1, a capped rung and Max (w11, w12, w23), status-line fps (TW-W28);
  M0-D122's repro (TW-W15).
- M0-T90: presets in the window (TW-W12).
- M0-V13: ignition notice with the slow-down cleared (TW-W23); the remnant's ring at z = 1 and 8 in every view (TW-W21, massive
  m20/m21); legend title and cursor label apart — labels yes, triangles no (TW-W3); hint and no-room in one slot (TW-W12); the
  zoom's input path (TW-W12).
- M0-V17: drop, paint, inspect (TW-W12); the window's frame times — the status line's record (TW-W28).
- M0-TD (twice, the same flag): demo items 1–5 (TW-W22, W28, W5/W21, W7, W28) and the slow-down's moments (TW-W19, W23, W24, W31).

# M0-TW — walk 2 (2026-12-13, linux-pc)

## Route
- The lead's word: «Do task TW. But I want you to do it yourself. You can spawn sonnet sub agents to analyse different parts of
  the walk. But you do it yourself. You don't come back until it's done and you found the issues.» — the agent walked and
  triaged; the forks and the gate were the lead's (AskUserQuestion, two blocks of four).
- Box: linux-pc (laserax-ai); `rung_record.py now` at the start → model=claude-opus-5-5 level=xhigh plugin=installed (the
  heading's rung).
- Binary: rebuilt first — `cargo build --release --locked -p sr-app` (2026-12-13 20:49:53, exit 0, 4 s; logs/M0-TW.walk2.build.log):
  M0-D257/D260's sources were newer than the 19:51 binary.
- Displays: four private Xvfb (:97, :98, :99, :96; 1920 × 1080 × 24, -nolisten tcp), one game each on status ports 47821–47824,
  `--adapter "RTX 5090"` (`SR-ADAPTER name=NVIDIA GeForce RTX 5090 backend=Vulkan`); all started and stopped by this task
  (21:57:26, PIDs in logs/M0-TW.walk2.log). The window, the input (xdotool after `windowfocus`) and the pictures as walk 1's.
- Drivers (scratchpad, not kept): `w2.py` (shot, OCR, input), `life.py` (drop a preset, Max between banners, each banner shot at
  +0/+2/+5 s and Max pressed after 8 s, a read every 15 s, stop at a wall limit, a step or a time past «Ending»), `iron.py` (M0-D256's
  paint). A fix to the scribe's own driver: `xdotool mousemove --sync` to the pointer's own place hangs — plain `mousemove`.
- Second readers (the lead's offer, Sonnet 5.5): the UI pictures; the Giant's and the Massive's logs; the Sun-like's and the iron
  test's logs — each blind to the scribe's conclusions, their adds re-read on the picture before they entered the journal
  (TW2-W26, W27, W30).

## Sessions (wall clock, America/Toronto)
| Game | Life | Wall | Images |
|---|---|---|---|
| 1 (:97) | UI items: D255 paused edits, D251 border at z = 1 and 8, D250 bar clicks and triangles; then a fresh Sun-like for D256's iron | 20:50–21:15 | images/tw2/x00–x24, iron_* |
| 2 (:98) | Sun-like, clean, to «Ending: white dwarf» (179,165) and on to step 216,014 (D254) | 21:00–21:57 | images/tw2/sun_* |
| 3 (:99) | Giant to «Ending: black hole» (25,227, t 131.0) | 21:01–21:34 | images/tw2/giant_* |
| 4 (:96) | Massive, slow-down ticked, to «Ending: neutron star» (27,781, t 227.1) | 21:01–21:30 | images/tw2/massive_* |

images/tw2/ is git-ignored (147 MB here); logs: logs/M0-TW.walk2.log (654 lines: every shot with its status and OCR, the
driver's events, the starts and stops), logs/M0-TW.walk2.{sun,giant,massive,iron}.drive.log, logs/M0-TW.walk2.game{1..4}.log
(each game's stdout: the SR-ADAPTER line, no SR-ERROR, no panic), logs/M0-TW.walk2.xvfb{96..99}.log.

## The lead's answers (verbatim picks, 2026-12-13)
1. Forks, block 1: «Show it at once (Recommended)» (W3 → M0-D261) · «Per second held (Recommended)» (W4 → M0-D262) · «Fixed places
   (Recommended)» (W7 → M0-D263) · «All four in one D (Recommended)» (W8, W10, W11, W27 → M0-D264).
2. Forks, block 2: «Once per star (Recommended)» (W19, W28 → M0-D265) · «Measure the cause first (Recommended)» (W23 → M0-D266) ·
   «Name the hole (Recommended)» (W25 → M0-D267) · the gate «Withhold, fix, walk again (Recommended)» — NO-GO.

## What this walk did not prove
- Motion, smoothness and input feel (NOT PROVEN — static capture); the fps figures are NVIDIA presenting into a software X
  server, four games sharing one RTX 5090 — each life slower than alone (the «running ×» figures of TW2-W30).
- start.sh's own boot on the lead's desktop; `--measure-ui 600` (the lead's desk run, M0-V17's flag); Windows.
- `banner.core_collapse` on screen (TW2-W21): the poll's 1–7 s gap cannot see a one-frame banner — not falsified.
- The latch's cause per cut (N_Fe or a sink, TW2-W19): the games print no event line; read from the source alone (triage).

## Deviations
- Long lives past R4's 10 minutes (the Sun-like 57 min, the Giant 32, the Massive 28) ran in private displays on the lead's word
  «You don't come back until it's done», as walk 1's on the lead's «All three to the end»; DEBUG lane, never acceptance.

## Carried flags answered
- M0-D250 … M0-D257's «walk 2» clauses: TW2-W1 (D251), W2 (D255 painting), W5–W6 (D250), W12 (D256), W15–W16 (D257), W18 and
  W24 (D253), W28 (D252: the iron banner on a Sun-like, no collapse banner there), W31 (D254); D255's readout — TW2-W3, regressed.
