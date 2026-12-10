# M0-TD — the demo: a star's life from the launcher (the walk's script for M0-TW)

By M0-TD, 2026-12-10 (model=claude-sonnet-5-5 level=high). Start: `bash start.sh` on linux-pc (the lead's window, R4). Click a preset
button in the left panel, then click in the world to drop it (Step once if paused). Keys: Space · `.` step · 1–9 rungs, 0 Max · F1–F4 views · hover inspects · wheel zooms. Keep **Slow down for big events** ticked.
Pictures, `images/td/`: `sun/ massive/ giant/` the window on llvmpipe (`scripts/td-*.json`); `*_world/` the world on the RTX 5090
(`headless --frames-every`, steps in the names).

| Preset (ending the panel names) | Rung | Watch, in order (measured steps, RTX 5090, tree of 2026-12-10) |
|---|---|---|
| **Giant** — 40 Suns, black hole | Max | readout «Protostar: contracting» (step 33) → ignition step 748 (banner «hydrogen ignition», clock to ×1) → main sequence 780 → he_core 1,164 → o_burn 6,964 → si_burn 7,400 → **core collapse 8,480** (clock to ×0.1) → supernova 8,496 (banner takes over) → black hole 8,564; ejecta leave the world; ending event step 25,416 (t 117.3): `black_hole`, 10,049 sb held. Captured: `giant_world/`. |
| **Massive** — 15 Suns, supernova then neutron star | Max | protostar (33) → ignition 680 (banner, ×1) → main sequence 700 → he_core 10,900 → o_burn 14,680 → si_burn 16,164 → iron_core 17,516 → **core collapse 21,432** (×0.1) → supernova 21,448 (banner takes over) → ejecta shell crosses the world → neutron star 25,448; ending event step 27,448 (t 211.6): `neutron_star`, 3,958 sb. Captured: `massive_world/`. |
| **Sun-like** — 1 Sun, white dwarf | Max | collapsing (65) → ignition 676 → main sequence 708 (long: to step 135,772) → he_core → o_burn 147,884 → si_burn 151,580 ⇄ he_shell (three swaps to 154,368) → iron_core 156,224 → **white dwarf 169,448**; ending event step 170,836 (t 1,804.6): `white_dwarf`, 2,549 sb. The extra burn stages are the known road (readouts.md § Stages over a life). Captured: `sun_world/`. |

**Views** (captured in the collapse): F2 Heat (Fit to view), F3 Element, F4 Density. **Slow-down's moments** (time_control.md): ignition → ×1,
core collapse → ×0.1, supernova → banner only; none is reached by a capture — watch the banner, the rung and the clock at each, once
ticked, once cleared (ignition then shows its 5 s notice).

**What a capture cannot show — for the walk.** Motion and its smoothness (the clock's drop at each event, the ejecta's expansion,
frame times at Max, M0-TJ2); the readout while running past core collapse, the ring on the remnant,
the banners at the endings; the readout's stage and ending line past the protostar; the Clear dialog; a held brush, drag, wheel.
Window captures are lavapipe (≈ 0.03–0.4 × speed): none got past the protostar.

**Seen in the captures, to look at live (flags, no D: no expected value is broken).**
1. The Glow view's ejecta halo shows flat, sharp-edged terraces (the Giant 7,000–9,500, Massive 14,700; at row 400 of step 8,600 three plateaus of
   15–19 px, 6–7 levels apart in the outer 56 cells): shells or banding? Say what the eye reads.
2. Glow turns every star above a few thousand K into a flat white disc; the structure is in Heat and Density.
3. Round clouds grow squarish haloes (Massive 1,000–2,300, Sun-like 135,500) — M0-D121, known. The Sun-like's last frames (170,500) show
   a faint four-lobed, grid-aligned shadow around the dwarf: look at it live.
4. In a **paused** capture, `steps n` in one go leaves the readout at «Gas cloud», age 0.00 ms (the stage tracker wants 3 reports; one
   frame gives one) while the core reads 16 million K. Running at Max, the readout follows. Check: pause mid-life, Step 50 times.
5. Capture artefact: the brush ring at the Xvfb pointer, in every window shot.
