# M0-TZ — M1's plan written, M0 closed

Box: linux-pc (laserax-ai), 2026-12-21. Ran on: `model=claude-opus-5-6 level=xhigh plugin=installed` (`rung_record.py now` at the
launch). Logs: logs/M0-TZ*.log. The plan: milestones/m1/m1_implementation_plan.md. The lead's direction, verbatim:
milestones/m1/reports/direction.md.

## The readiness question, answered first
The lead asked whether the game can go online. Measured before any plan work: `python3 tools/pb/verify.py web --task M0-TZ` GO 6/0/0 on
linux-pc (Chrome 159), the page ready in 8.2 s and 9.2 s. Told to the lead: yes as an update of the early version already online,
with two things never measured — a whole star's life in a browser, and its frame rate there. On the lead's word («commit and push
for me, ill tell tykun games agents that we can update the game») the work since 2026-12-17 was pushed as a35ba1cd, and the line
`Web build ready` written in milestones.md (5460dec9). M0-TZ changes no code, so that build still stands for M0's last code.

## The inheritance ledger
| Kind | In M0 | Carried | Replaced | Asleep | Retired |
|---|---|---|---|---|---|
| Rules | 23 | 15 | 5 | 1 | 2 |
| Grants (R2, R3, R4, counted in the rules) | 3 | 3 | 0 | 0 | 0 |
| REJECTED list | 10 | 10 | 0 | 0 | 0 |
| Hazards | 11 | 5 | 0 | 6 | 0 |
| Flags on this block | 31 | 24 | 0 | 0 | 7 |

**Rules.** Carried, by citation, in m1_rules.md: R1, R2, R3, R4, R6, R7, R8, R11, R12, R13, R17, R20, R21, R22, R23.
| M0's rule | What replaces it, or why it goes |
|---|---|
| R5 boxes | M1's R24 |
| R9 the routine | now PLAYBOOK §4 Rule 4; its budget and the owed ⏱ runs in M1's R26 |
| R10 the claim run | now PLAYBOOK §4 Rule 4 |
| R14 every V | now PLAYBOOK §14.3 and §2.3 |
| R19 the Superseded file | now PLAYBOOK §14.1; M1 starts with a short Superseded section |
| R15 the box pattern | asleep: only the Windows half was its own; it wakes with R24 |
| R16 the commit line · R18 GPU runs on the server | retired: already N/A in M0 (PLAYBOOK v12.3; R21) |

New in M1: R24 (the lead's «Pause it until Steam»), R25 (the lead's «if it degrades performance or takes too long to build», with
limits this block proposed), R26 (flags 15 and 31).

**Hazards.** The five linux-pc and agent entries of 2026-10-08 are carried: the disk re-measured (82 % then, 96 % now), Rust re-read (on the agent's
PATH today), `.gitkeep` made for M1, the Quadro display and Wayland not re-measured (this shell has no display). The six
win-laptop entries sleep with R24, their text in milestones/m0/m0_rules.md. Four are new, all of 2026-12-21: the physics.json
hash, the web canvas that reads back blank, the web's one forced step a frame, and the disk's size by folder.

**Repo facts.** Re-measured today, none copied: versions, cards and drivers, the server's checkout and free space, the scope count
(102), the tool copies (13 of 13), the live site's build. Not carried: the win-laptop facts (R24).

**Flags.**
| Flag | Where it went |
|---|---|
| 1 hosting and ads [M0-R1] · 2 the site's picker [M0-R2b] · 10 this game on the shared site [M3-TB1] | retired: superseded by flag 12 (M0-TJ5) |
| 4, 5, 6, 7 local fixes of the toolkit [M0-TH-adopt-a, M0-D20, D23, D32] | retired: v13's annex carries them; `verify.py copies` 13 of 13 today |
| 3 size one notch smaller [M0-TB] | M1-TG1 |
| 8 the lensing look [M0-T52a] | M1-R1's Ask, M1-R2 |
| 9 the friction heat [M0-T52a] | M1-R1 |
| 11 routed by M0-TJ2: (1) the pace of a life | M1-TP's question 4 |
| 11: (2) more speed | M1-R3 |
| 12 the site is `../tykun_games`'s [M0-TJ5] | M1's R20, M1-V1, M1-TG3 |
| 13 the first phase only, one TG a phase [M0-TE-V13] | applied: M1-TG1, TG2, TG3 |
| 14 the Quadro's 13 ms a frame [M0-V16] · 17 slow empty world, ×0.1 [walk 1] | M1-R3 (17's readouts: M1-T2, M1-T3) |
| 15 the 600 s budget [M0-V16] · 31 the ⏱ scopes that skip [M0-TW] | M1's R26, M1-V1 |
| 16 the contract's stale text [M0-V17] | M1-TC (its Windows half: R24) |
| 18 the 'after' durations [M0-TH-adopt-c] | M1-V1; its git leftovers: the worklist in milestones.md |
| 19, 24, 25, 27 the readouts that flicker [walks 2 to 5] | M1-T2, M1-T3, M1-D1, M1-D2 |
| 20, 21, 22 physics seen, not chased [walk 2, M0-D266] | direction.md § 4, for M3 |
| 23 Heat and Cool too strong [walk 3] | M1-T4 |
| 26, 28 as specified, a player stumbles [walks 4, 5] | M1-TC (the «Failed star» words), M1-T4 (Heat along a stroke); the rest direction.md § 4 |
| 29 the dark cell [walk 6] | M1-D3 |
| 30 the world's edge [walk 6] | M1-T1 |

**Owed runs.** M0's «Awaiting lead» list, item by item: (0) the forced loop never run, and (6) `touch age --force` after M0-D270 →
M1-V1's sweep and forced loop · (1) the desk run and the mouse wheel → M1's register · (2) the Windows runs → N/A — superseded by
«Pause it until Steam» · (11) two leftovers to delete → M1's register. Arms owed: 14 (12 by the harness's count, plus
stage-hold-one and stage-hold-long) → M1-V1.

**Walks never played by hand.** All six of M0's walks were driven by an agent on the lead's word; the lead read their records and approved the user
gate on 2026-12-21. What only a hand can judge — motion, the feel of the tools, a real wheel — is NOT PROVEN. M1-TW asks once more.

## Declared, cheap to reverse
- **M1-TE1 before M1-TP.** The harness logs where `verify.json` says; until it moves, every M1 log lands in M0's folder.
- **No TI in M1.** The lead's four answers of 2026-12-21 stand for the interview; M1-TP confirms the goal.
- **The task that shortens the sweep is DEFERRED**, not dropped: it is the lead's hours against a day of building (M1-TP, question 3).
- **Gate rung: keep Opus 5.6, xhigh** — basis: CHECK on xhigh 3 blocks, 3/3 first try; PLAN on xhigh 2/2 (`rung_record.py
  report`, 2026-12-21). Thin, so M1-TB reads it again.
- **Ratings by type alone**: BUILD on Sonnet 5.6 high, gates on Opus 5.6 xhigh, the three D blocks on Opus 5.6 high while their cause is not
  measured. M1-TB rates by the rubric.
- **R25's four limits are my numbers** (a step at most 10 % slower with spin and friction, 2 % where nothing spins, 1 ms a frame of
  drawing on the Quadro, 10 days). They are proposals. Nothing is built on them before M1-TP asks.

## Seen, not acted on
- The disk of linux-pc is 96 % full (44 GB free); `build/` holds 168 GB. Deleting is the lead's word.
- `.gitattributes` has no line for `*.cmd`, and ten files of `.pb-backup/` are tracked although the folder is ignored. Both are git
  work, the lead's: the worklist in milestones.md.
