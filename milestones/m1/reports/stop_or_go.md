# M1-TJ1 — Stop or go on spin and the black hole

2026-12-22 · linux-pc · RTX 5090 and Quadro RTX 4000 · model=claude-opus-5-6 level=xhigh. Raw lines: logs/M1-TJ1.log.
Readers: the lead (the decision), then M1-TG1 and M1-TG2. The limits are R25's (m1_rules.md), ruled by the lead on 2026-12-22.

**In short.** The game's speed does not stand in the way: a step and the drawing are far inside their limits. **The time to build is
the real risk**: at M0's pace since 5 November the whole plan needs about 9 of the 10 days, so by this block's own rule it is told
as over. The lead: go, the picture first (about 5 days). One limit, the +2 % where nothing spins, cannot be read on the RTX 5090 today, because another program is using the card.

## Numbers against R25

| Limit | Stop when | Research's number | Read strictly |
|---|---|---|---|
| A step, spin and friction on (Giant with its hole) | more than +10 % (1.8 ms on the RTX 5090, 13 ms on the Quadro) | friction's own pass: +0.22 ms and +1.50 ms, **+1.2 % and +1.1 %** | **Under**, with wide room. Not in it: the count of turning motion, never built |
| A step where nothing spins (Sun-like) | more than +2 % (0.05 ms and 0.13 ms) | friction's own pass: +0.016 ms and +0.065 ms, +0.6 % and +1.0 % | **Under on the Quadro**: whole step 6.457 → 6.516 ms, +0.9 %. **RTX 5090: told as over**, +19 % by R25's own method. The cause is not the friction (below) |
| Drawing the look (C, the window) | more than +1 ms a frame on the Quadro | 0.02 to 0.03 ms, 0.07 ms at 4 samples a pixel | **Under.** Not in it: handing the gas's heat and turning to the window. All of today's drawing takes 0.6 ms there, so even doubling it stays under |
| Build time | not on screen in 10 days | about 10 builds | **Told as over**: about 37 tasks with their fixes, 9 days at the recent pace (below) |

**The whole step, as R25 reads it** (`step_ms_mean`, medians; M1-R1a's report gave the friction pass alone).

| Card · state | law off | law on | change |
|---|---|---|---|
| RTX 5090 · Giant with its hole | 18.17 | 17.64 | −2.9 % |
| Quadro RTX 4000 · Giant with its hole | 131.08 | 127.58 | −2.7 % |
| RTX 5090 · Sun-like | 2.687 | 3.208 | +19 % |
| Quadro RTX 4000 · Sun-like | 6.459 | 6.526 | +1.0 % |

- The Giant's fall is no gain to count on: friction changed the gas, and the heat pass had less to do.
- **The +19 % is not the friction's.** In that scene there is no hole, so its strength is 0. The same build with the friction off read
  3.01 to 3.74 ms in one series and 2.687 ms, the shipped build's figure, in the next. The shipped build itself then rose
  from 2.69 to 7.09 ms in one series, while another program held the card near 90 %.
- **Not proven, all the same:** no run with the law on has read clean on that card (2.83 ms is the lowest of 12). The friction pass
  should not run at all where there is no hole; then only the count of turning motion is left to measure.

**The 10 days.**

| Built before the picture is on screen | The whole plan | Without the extras | Picture first |
|---|---|---|---|
| the count of turning motion (1), spin at the drop (1), the window (3) | yes | yes | yes |
| friction (2) | yes | yes | after the picture |
| a Stir tool (1), a view that shows motion (2) | yes | after the picture | after the picture |
| Builds | 10 | 7 | 5 |
| Tasks, fixes and gates counted | about 37 | about 27 | about 21 |
| At M0's average, 7.2 tasks a day | 5 days | 4 days | 3 days |
| **At its pace since 5 November, 4.0 a day** (190 tasks in 47 days) | **9 days** | **7 days** | **5 days** |
| At M0's slowest ten days, 21 to 25 tasks | 15 to 18 days | 11 to 13 days | 8 to 10 days |

- R25's «10 days is about 70 blocks» used the average, and M0's first ten days carry it (166 of the 543 tasks).
- Fixes: M0 filed 2.15 for each build (299 for 139). Gates: 5, two of them your looks. The build counts are the research's judgement.
- The clock starts at M1-TG1 and never moves, so a wrong guess here costs 10 days at most.

## The look and the disk
- **The look is picked**: «we go with c», the lead, 2026-12-22, in M1-R2's session: today's view, with a tilted window on the hole.
  Picture: [images/r2/C_window.png](../images/r2/C_window.png). **The third panel is the disk a player would get**; the first two were
  set turning by hand.
- **It is small**: 17 to 30 cells across in an 800-cell world, about 1 % of the hole's mass. It lasted at least 137 t.u.
- **It needs a spin at the drop**, 1 % of what would hold the cloud up. 0.3 % leaves nothing turning. Only the Giant was tried.
- **The hole is drawn about 30,000 times larger** than the sandbox's own physics makes it (reports/hole_look.md).
- **The wait on a mid-range card is long**: 19,544 steps from the drop to the ending, about 6 min on the RTX 5090 and up to about
  43 min on the Quadro (steps only, at the Giant's late cost).

## Friction on the disk a player would get
Run here, because the research tried friction only on the large hand-made disk and on lone rings. From the 1 % spin's ending
(build/m1-r1b/s_19544.bin), 4,000 steps, 20 t.u., M1-R1a's scratch build, RTX 5090, one run each.

| | friction off | friction on (α 0.1) |
|---|---|---|
| gas turning round the hole, 81 sb at the start | 88 sb | 61 sb |
| light sent out by the whole world | 3.58e5 | 4.00e5, +12 % |
| the hole's mass, 8,440 sb at the start | 8,603 | 8,630 |

- **Friction eats the small disk and adds little light.** The large hand-made disk gained 54 % (reports/spin_disk.md).
- **The disk already glows without it**: the third panel of the picture has no friction. That glow is the heat of gas falling in, so it is
  physics, not paint.
- My reading: friction is the lead's wish («the light emission from friction in the accretion disk», 2026-10-15) and stays, after the
  picture, its strength picked by the lead on pictures. The law is M1-R1a's F2: the α law, explicit, within 64 cells of a hole. Here it
  ran in the whole world, not within 64 cells.

## The lead's words
2026-12-22, by the question tool, one question; the option texts are the ones that were on screen.

| Question (shortened) | The lead's answer |
|---|---|
| The look (asked in M1-R2's session) | «we go with c» |
| Spin and the black hole: go or stop? | **«Go, picture first (Recommended)»** |

- That option said: "Build only what puts the picture on screen: count the turning motion, spin at the drop, the window. About 5 days at
  the recent pace, 8 to 10 at the slowest. Friction comes next and you pick its strength on pictures; the Stir tool and the view that
  shows motion come last, if days are left."
- Not picked: «Go, the plan as written» · «Stop here».

## What follows
- **The order:** 1. the count of turning motion · 2. spin at the drop · 3. the tilted window, the picture on screen · 4. friction, its
  strength picked by the lead on pictures · 5. the Stir tool and the view that shows motion, if days are left.
- **Now:** Phase 1 goes on at M1-T1. Spin and the black hole start at M1-TG1, and the 10 days with them.
- **M1-TG1 and M1-TG2** carry the order, the look, the friction law and what is still not measured. R25 carries the go and how to read
  its limits on a quiet card.
- **What this go does not change:** R25's four limits and its end date; spin off by default; the presets' endings and calibration.
- **Still not measured:** the +2 % limit on a quiet RTX 5090 · what the count of turning motion costs · handing the gas's heat and
  turning to the window · the window in the browser · friction kept within 64 cells.
