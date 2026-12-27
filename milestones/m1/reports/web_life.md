# M1-T6 — Three lives in Chrome, measured

2026-12-23 · linux-pc · model=claude-sonnet-5-6 level=high.

**No life can be watched to its ending in the browser today.** The page slows down the longer it runs, while its memory
grows: the Sun-like reached step 14,551 of about 170,836 in 11 h 53 min. Filed as M1-D10.

(M1-V1, 2026-12-27: true of 2026-12-23 only. Since M1-D10 all three lives end in the browser: § The lives to their endings.)

## How it was run
- Chrome 159.0.8154.58, headless, `web/life.mjs` at Max with the slow-down off, the `web/dist` built 2026-12-22 20:39,
  through `tasks/M1-T6_probe/three_lives.sh`.
- **Chrome drew on the Quadro RTX 4000** (`vendor=nvidia architecture=turing`, its memory up by about 600 MiB), the box's
  display card, so the Quadro reading the block asks for is this one.
- Three runs: 3 minutes of each preset; 1 minute of the Sun-like on the RTX 5090; the lead's run of the Sun-like,
  2026-12-22 21:25 to 2026-12-23 09:18 (cap 12 h).
- Memory: Chrome's whole process tree (PSS, 12 processes) and each card's used memory, every 10 s.
- Other projects' tests loaded the box at the start of the long run (load average up to 35). The load was not logged
  overnight; at 09:17 it was 2 and the page still ran at 0.08 steps a second.

## The lives
| Life | Ending · wall time | Web frames/s early · mid · ending | Web steps/s, first 3 min | Chrome memory (PSS), start → end of run | Quadro used, start → end of run |
|---|---|---|---|---|---|
| Sun-like | none: the page slowed to 0.08 steps/s; step 14,551 of about 170,836 after 11 h 53 min | 61 · not reached · not reached (6 at 11 h 53 min) | about 16 | 721 → 3,473 MiB in 11 h 53 min | 840 → 922 MiB |
| Massive | none: run for 3 minutes only; its ending is at about step 27,448, more than the Sun-like reached in 12 h | 61 · not reached · not reached | about 12 (14 over the 3 min) | 892 → 1,005 MiB in 3 min | 832 → 848 MiB |
| Giant | none: run for 3 minutes only; its ending is at about step 25,416, more than the Sun-like reached in 12 h | 61 · not reached · not reached | about 11 (13 over the 3 min) | 898 → 995 MiB in 3 min | 840 → 852 MiB |

That the Massive and the Giant would slow the same way is an inference: neither was run past 3 minutes. The step counts of
the three endings are the desktop's (M0, 2026-12-10).

## The slowdown (M1-D10)
The Sun-like, the long run:

| Time into the run | Steps/s over the stretch before | Chrome memory, resident (PSS) |
|---|---|---|
| 2 min | 15 | 2.0 GB (0.8) |
| 10 min | 3.5 | 2.4 GB (1.2) |
| 1 h | 0.51 | 3.3 GB (1.7) |
| 4 h | 0.16 | 4.3 GB (2.4) |
| 8 h | 0.12 | 5.4 GB (3.1) |
| 11 h 53 min | 0.08 | 6.0 GB (3.4) |

- At 09:18 Chrome's GPU process held 4.7 GB of it and used 98 % of one processor core. The Quadro's memory stayed level.
- The page's frames fell from 61 a second to 6.
- The first hour's figures are mixed with the other projects' load.
- Not measured: the cause; whether a visible browser, another card or another preset does the same; whether the tab ends
  by crashing.

## The desktop on the same card (Quadro RTX 4000)
`bench --rung max --slowdown off --frames 300`: the game's frame loop without a window or panels. Mid and ending start from
saved desktop states. Steps/s is steps a frame × frames/s, both medians.

| Point | Preset | State at step | Frames/s | Frame, median (p95) | Steps a frame | Steps/s |
|---|---|---|---|---|---|---|
| early | Sun-like | 0 | 21 | 46.6 ms (58) | 3 | about 64 |
| mid | Sun-like | 68,417 | 20 | 51.2 ms (56) | 7 | about 137 |
| ending | Sun-like | 170,836 | 10 | 99.6 ms (112) | 1 | about 10 |
| early | Massive | 0 | 23 | 44.0 ms (57) | 2 | about 45 |
| mid | Massive | 13,700 | 11 | 88.1 ms (91) | 1 | about 11 |
| ending | Massive | 27,448 | 6.6 | 152 ms (207) | 1 | about 7 |
| early | Giant | 0 | 24 | 42.2 ms (56) | 2 | about 47 |
| mid | Giant | 9,200 | 9 | 110 ms (114) | 1 | about 9 |
| ending | Giant | 25,416 | 6.7 | 149 ms (153) | 1 | about 7 |

The desktop figures were taken with the load average between 7 and 26.

## Slow, apart from the slowdown
- Early in a life the browser steps about 4 times slower than the desktop on the same card (16 · 12 · 11 against
  64 · 45 · 47), while drawing 61 frames a second. Max plans 1 step a frame on the web (M1-D9). Flagged to M1-TG3.
- The RTX 5090, one 1-minute trial (Sun-like, `MESA_VK_DEVICE_SELECT=10de:2b85 MESA_VK_DEVICE_SELECT_FORCE_DEFAULT_DEVICE=1`
  before the wrapper; Chrome then reads `architecture=blackwell`): step 406 at 60 s against 1,041 on the Quadro, with the
  5090 shared with about ten other headless Chromes. It says nothing about the card.
- One console 404 a load, `/favicon.ico`: cosmetic, not filed.

## The lives to their endings, after M1-D10 (M1-V1, started 2026-12-26 15:47)
linux-pc, headless Chrome 159.0.8154.58 on the Quadro RTX 4000, the `web/dist` built 2026-12-26 13:07, `three_lives.sh 720 massive giant sun`, at the
lowest CPU priority. model=claude-opus-5-6 level=xhigh. Other projects held the processor for most of the run, so wall times are this
box's on this day, and a frame rate is given only from minutes with a load of 16 or less on 32 threads (logs/M1-V1.lives.load.log).
The Sun-like was played alone after a reboot, 2026-12-26 20:52 to 2026-12-27 02:54, the same build, Chrome 159.0.8154.112, through
tasks/M1-V1_probe/sun_life.sh; 140 of its 362 logged minutes were quiet.

| Life | Ending · wall time | Step at the ending, web · desktop | Frames/s on a quiet box | Chrome memory (PSS), start → end, highest |
|---|---|---|---|---|
| Massive | **neutron star**, after its supernova · 2 h 15 min | 26,432 · 25,986 | main sequence 11 (13 minutes), helium core 12 (5); no quiet minute from silicon on | 739 → 769 MiB, 956 |
| Giant | **black hole**, after its supernova · 2 h 14 min | 25,518 · 25,954 | with its black hole 6.7 (22 minutes); no quiet minute before it | 705 → 720 MiB, 952 |
| Sun-like | **white dwarf** · 6 h 01 min | 175,976 · 171,121 | main sequence 22 (78 minutes), helium core 16 (7), oxygen 18 (2), silicon 17 (5), iron core 8 (38), white dwarf 7 (4) | 860 → 749 MiB, 960 |

- `web/life.mjs`' GO and `srEnding` are now read on a real life, no longer on a synthetic one alone.
- All three endings are now read in a browser, each the desktop's: neutron star, black hole and white dwarf.
- The Sun-like shows the desktop's stages in the desktop's order. First step of each, web · desktop (logs/M1-V1.endings.log): main sequence 713 · 705,
  helium core 145,272 · 144,225, oxygen 152,242 · 151,297, silicon 154,580 · 153,601, iron core 158,668 · 157,761, white dwarf 174,330 · 169,553. The web also
  names a protostar at step 282, before the main sequence. The iron core in so light a star is the game's known course (m1_contrat.md § 0, Q11), not the browser's.
- Compared: the stages, the ending, the steps. Not compared: the mass and the age at the ending, which `web/life.mjs` does not log; nor why the steps differ by 3 %.
- The Sun-like's steps a second in quiet minutes: main sequence 14.2, helium core 10.9, iron core 5.6, white dwarf 4.6; 5.5 on the main sequence in busy ones, 8.1
  over the whole life. A life on a quiet box would take about 4 h: computed from those rates, not run.
- The page no longer slows as it runs: twice over 2 h, then over 6 h, with flat memory (the Sun-like's resident memory 1,804 MiB at 10 min, 1,867 at the end), where
  M1-D10's page was at 0.5 steps a second after 1 h.
- The Massive and the Giant: about 8.7 steps a second on the quietest four minutes (load 3 to 8), 3.3 over the whole life. Under load the page waits on the processor.

## Owed
Nothing: the Sun-like's ending, the last one owed, was read on 2026-12-27.

Logs: `logs/M1-T6.{massive,giant,sun}.{life,mem}.log` (the lives to their endings), `logs/M1-T6.sun.overnight.{life,mem}.log`, `logs/M1-T6.<preset>.3min.{life,mem}.log`,
`logs/M1-T6.sun.5090-1min.{life,mem}.log`, `logs/M1-T6.log`.
