# M1's plan, red-teamed (M1-TP)

Box: linux-pc (laserax-ai), 2026-12-22. Ran on: `model=claude-opus-5-6 level=xhigh plugin=installed` (`rung_record.py now` at the
launch). Raw output: logs/M1-TP.log. Every claim of the plan was treated as wrong until it survived. Readers: the lead (§ Ruling), and
the blocks each finding changed.

**In short.** 19 claims attacked: 7 held, 12 did not or had a hole in them, and all 12 are fixed, filed or flagged to their block. The three that mattered: R25's
clock and its reading points let the black hole work run past its limits (F1 to F4); the slowest scene in the game, the Giant with its
black hole, was in nobody's measurements (F5); and nobody had asked whether a spinning cloud still ends as a black hole (F6).

## Findings

### The stop, read as the lead would read it (the block's Adversarial line)
| # | Claim in the plan | What I found | Verdict | Fix |
|---|---|---|---|---|
| F1 | The 10 days run from M1-TJ1's go | 12 blocks that have nothing to do with the black hole run between that go and Phase 2: about 2 days at M0's 7.2 blocks a day, plus a phase check. The clock would run out on other work, or be argued with | refuted | the lead: the clock starts at M1-TG1, as a written date that never moves (R25) |
| F2 | The limits are read at each phase-closing V | a limit passed in the middle of a phase waited for its V, and the V's own order put a sweep of about 42 h before its loop. A stop could come days late | refuted | every block of Phases 2 and 3 reads R25 before its first edit; the V reads it before its sweep |
| F3 | «+10 %» is one limit | two phases, two readings, no baseline named: +10 % in Phase 2 and +10 % in Phase 3 make +21 % | refuted | one +10 % over both phases, both features on against both off, same build |
| F4 | «The block that reads a limit over marks the blocks left N/A», «else it is taken out» | a V may not write other blocks' status (PLAYBOOK §0), and nobody owned the removal | refuted | R25 grants the marks to any block type and files the removal as one D at the head of Phase 4 |

### Missing work
| # | Claim in the plan | What I found | Verdict | Fix |
|---|---|---|---|---|
| F5 | M1-R3 measures where the time goes | it named an empty world and the Sun-like only. The Giant with its black hole costs **131 ms a step on the Quadro and 18.2 ms on the RTX 5090**, 20 and 7 times the Sun-like (§ Timings): about 7 steps a second on a mid-range card, before any spin | refuted | added to M1-R3's Deliver, the figures flagged there |
| F6 | A disk round the black hole can be reached in play | M0-R14 measured the Massive only: 1 % of rotational support left no neutron star, 20 % no collapse. The Giant was never spun, and M1-R1 only set gas turning round a hole that already exists | not proven | M1-R1 spins the Giant's cloud at the start, three strengths, to the ending (Verify 3) |
| F7 | M1-R2 says what bending light means here | at the sandbox's own scale the hole is 0.0001 cell wide and bends light at 10 cells by 0.00002 rad (G 1, c_sb 12,800, 6,881 sb). Any bending a player can see is drawn at a chosen scale | the block already asks for «which part is physics»; the number was missing | flagged to M1-R2 |
| F8 | rotation_jets.md's numbers can be read as they are | it was measured at c_sb 400; assets/physics.json holds 12,800 today | refuted | flagged to M1-R1 |
| F9 | M1-TR1 is one block | seven scopes, 14 plants, seven test files: past §2.1's two failure classes | refuted | flagged to M1-TB, split at conservation and age |
| F10 | M1-T7's check grades the docs | `verify.py plan_lint strings` never opens docs/agent/: it is green whatever the pages say | refuted (a check that cannot fail) | two new checks: the tracker row, and one table row a page naming the code read |
| F11 | Each phase ends with a commit gate | Phase 0 had none | refuted | written after M1-TB |
| F19 | M0 left nothing red | `verify.py anchor` names one file that no scope covers, tests/plants/edit-share-ignored.patch (M0-D262). M1-V1's forced loop checks every path of the phase, so it would end red on it after hours, as M0-D247 did | refuted | filed: M1-D5, a one-line edit, right after this block |

### Claims that held
| # | Suspicion | What I found |
|---|---|---|
| F12 | The +2 % limit is finer than the timing noise | three runs of one build spread by up to 1.8 %, but the first run is the slow one: the other two agree within 0.2 %, so the median holds |
| F13 | The 42 h of the sweep is a guess gone stale | asked again: 333 arms, 41 h 50 min. 37 h 58 min of it sits in M1-TR1's seven scopes, 21 h 29 min in conservation and age. Still a thin basis |
| F14 | «14 plant arms owed» does not match `report`'s «owed 17» | two different counts: 12 owed by the sweep's own list, plus the two of `stages`; 17 is the harness's running total |
| F15 | The star states the flags name are gone | all six are on disk, with their observers files; two of them were loaded and run today |
| F16 | The case counts in the checks are off | `ui_tools` 26, `objects` 33, `ui_star` 19, `web` 6: every «one more than» is right |
| F17 | The file and line references are stale | 17 code files and 15 M0 reports exist, and the six line ranges opened show what the plan says they show; about 44,000 lines without the tests is right |
| F18 | The 10 days rest on a wrong pace | 543 blocks closed in 75 days, 7.2 a day |

### §2.1's flags on sight
- **Gates to builds: 11 to 19** (M1-D4 and M1-D5 added since M0-TZ's 11 to 17). Under 1 to 1. Each TG that adds three blocks or more brings a
  second M1-TB; still under.
- **UI/UX pass and live walk:** one TV in Phase 1, one asked of each TG that adds screens, one TW. Clean.
- **The header:** 159 lines of 600, the register 9 of 60, after this gate. No second law file at the root. The four folders exist.
- **The tracker row** said «next: M1-TE1», two blocks behind. Fixed: it now points at the register.
- **No deferred item** already reconfirmed: none in M1.

### Repo facts, measured again
| Line | Today | Verdict |
|---|---|---|
| linux-pc, cards, driver, tools | the same to the version | held |
| Pushed through 5460dec9 | `origin/main` is at e5280005: M0's close and this plan are committed and pushed | stale, fixed, with the register's commit gate |
| Disk 77 % full, 211 GB free | 57 %, 388 GB free | stale, fixed |
| 102 scopes, 13 of 13 tool copies | the same | held |
| laserax-ai-server at 255ec37, 483 GB free | the same; both cards idle | held |
| Claude Code 2.1.354 | the CLI on the PATH says 2.1.341; the editor brings its own | left as it is |
| The live site's build | not probed: no finding rests on it | not measured |

### Timings
`headless --load-dump <dump> --steps 200 --timing`, three runs, the GPU's own timestamps. The box was loaded by another project (load
150 to 184 on 32 threads), both cards were otherwise idle: read these as today's, not as a quiet box's.

| World | Card | Three runs, ms a step | Median | Most of it |
|---|---|---|---|---|
| Giant with its black hole, step 8,700 | RTX 5090 | 18.49 · 18.19 · 18.18 | 18.19 | heat 11.6, gas flow 5.3 |
| Giant with its black hole, step 8,700 | Quadro RTX 4000 | 131.29 · 131.03 · 131.18 | 131.18 | heat 69.3, gas flow 51.4 |
| Sun-like mid-life, step 68,417 | RTX 5090 | 2.71 · 2.68 · 2.68 | 2.68 | heat 2.1 |
| Sun-like mid-life, step 68,417 | Quadro RTX 4000 | 6.58 · 6.46 · 6.46 | 6.46 | heat 3.8, gas flow 1.7 |

My reading, for M1-R3 to prove: the Giant's active box is the whole 800 × 800 world and the Sun-like's is 144 × 144, so the thin gas
thrown out at the collapse is what costs. An orbit three cells from the hole runs at about 48 cells per unit of time, which allows a
step longer than today's: a disk should not shorten the steps.

### Not chased
- A run of a slow scope without `--force` can answer GO on old bytes (R26). A rule that relies on memory; each V's loop is forced, so
  nothing closes on it.
- docs/agent/readouts.md:235 still names M0's record of runs: flagged to M1-T7.

## The carry
M0-TZ's ledger counted against its sources, item by item:

| Kind | In M0 | Ledger | Found | |
|---|---|---|---|---|
| Rules | R1 to R23 in M0's index | 15 carried, 5 replaced, 1 asleep, 2 retired | 23: the 15 are in m1_rules.md by number, the 8 others in the plan's Superseded section | holds |
| Grants | R2, R3, R4 | 3 carried | 3, each with its exclusions and $0 | holds |
| Rejected ideas | 10 | 10 carried | 10 in m0_rules.md, cited whole by M1's rules | holds |
| Hazards | 5 and 6 | 5 carried, 6 asleep | 11; four new ones dated 2026-12-21 | holds |
| Flags on M0-TZ | 32 | 24 carried, 7 retired: 31 | 32 on the block. The one the ledger does not number is M0-TE-V13.1's, on the plant arms owed at M0's close; it is on M1-V1 all the same, by name | one short in the count, nothing lost |

Nothing was lost. One thing the ledger left open is closed here: the two ideas without a milestone.

## Ruling
The lead, 2026-12-22, by the question tool, two calls. Answers verbatim; the recommended option is marked as it was on screen.

| # | Question (shortened) | The lead's answer |
|---|---|---|
| 1 | Is this still the right goal for M1, size L? | «Yes, as written, size L (Recommended)» |
| 2 | When should the spin and black hole work stop by itself? (shown with today's 131 ms and 18 ms a step) | «The four proposed limits (Recommended)» |
| 3 | Should a task shorten the 42 h check first? | «Yes, shorten it first (Recommended)» |
| 4 | Where do the world's size by graphics card and the pace of a life wait? | «Size in M6, pace in M2 (Recommended)» |
| 5 | When do the 10 days start counting? | «At its first own task (Recommended)» |
| 6 | If the black hole work stops, what comes next? | «Speed and browser, then chemistry (Recommended)» |
| 7 | Which fixes to the plan should I apply? | «Stop limits that cannot slip,Research covers two missing cases,Small repairs,Delete M0's two leftovers» |
| 8 | When do you do the desk run and the mouse wheel? | «Before the speed research (Recommended)» |

**Applied.**
- 2, 5, 6 and the first fix of 7: m1_rules.md § R25, rewritten, and M1-TJ1, M1-TG1, M1-TG2, M1-TG3.
- 3: M1-TR1 from DEFERRED to TODO, before M1-V1's sweep.
- 4: milestones.md, the rows of M2 and M6.
- Filed without a question, a measured defect: M1-D5.
- 7, the rest: M1-R1 and M1-R3 (the missing cases), M1-T7's checks, Phase 0's commit gate. Deleted, after a look at each:
  tests/plants/hll-species-upwinded.patch and `~/.cache/sandbox-reactions/dumps/m0-d283_massive_iron_core_s20860` (two files, 45 MB).
- 8: flagged to M1-R3, which hands the lead the command.

**What these rulings do not change** (my reading): the research and M1-TJ1 stay where they are; the +2 % and +1 ms limits stand as
proposed; the tests M1-TR1 touches keep their clean runs and their bars.
