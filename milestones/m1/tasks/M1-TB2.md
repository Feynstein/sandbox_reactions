# M1-TB2 · Size and rating re-run over Phase 2's blocks and M1-D33 — detail (linux-pc, 2026-12-27)

A plan pass: files read, nothing built, no graphics card or browser run. Line counts are estimates. Raw path check: ../logs/M1-TB2.log.

## The lead's two answers (question tool, 2026-12-27)
| Question | Answer | What it became |
|---|---|---|
| «Three of the next spin tasks are each too big for one session by the playbook's size tests. Cut each of them in two?» | «Cut all three (Recommended)» | M1-T11a and M1-T11b, M1-T12a and M1-T12b, M1-T15b and M1-T15c |
| «What should wait until after the black hole's picture, to protect the 6 January date?» | «Swallowed count + web (Recommended)» | M1-T12a, M1-T12b and M1-T15c stand in Phase 3, after M1-D3. The «Fate» warning, M1-T16, stays in Phase 2 |

## The cuts, and the test of §2.1 that fails
| Block | Test that fails | What M1-TG1's block had missed |
|---|---|---|
| M1-T11 | (i) a script and engine code · (ii) three failure classes: the script's verdict, the sum per block, the ledger's terms · (iii) keep the binary, then change the engine | three files that build the summary's `Block` by hand: crates/sr-app/src/ui/right.rs:800, crates/sr-app/src/ui/banner.rs:575, tests/gpu/observe.rs:693 |
| M1-T12 | size: 7 files and one line · (ii) the twin's law, the GPU booking, the old snapshot's length · (iv) the GPU half is graded against the twin | tests/gpu/ledger.rs:640-711, which asserts 44 terms and the lengths accepted |
| M1-T15b | size: 7 files and a doc · (i), (iii) a capture script, then a web page | tests/web/check.sh, which refuses a case it does not list; `capture` counts runs, not steps, so it stays at 3 cases; nothing checked that `spin=on` ticks the box |

Considered and not cut: M1-T13, M1-T14, M1-T15a, M1-T16, M1-D33, M1-TV2, M1-V3. None fails a test.

## Sizes and ratings
Not counted: verify.json, plant patches, one-line edits, docs lines.

| Block | Files | ≈ lines | Rating | Reason (§0's rubric) |
|---|---|---|---|---|
| M1-T11a | 1 | 70 | Sonnet 5.6, high | (3), no listed reason |
| M1-T11b | 5 + 3 lines | 330 | Opus 5.6, high | (3) «a schema»: the ledger's records and snapshot |
| M1-T13 | 4 + 2 lines | 300 | Opus 5.6, high (was Sonnet 5.6, high) | (3) «a schema»: a key of the scene file |
| M1-T14 | 4 | 250 | Sonnet 5.6, high | (3), no listed reason |
| M1-T15a | 3 | 150 | Sonnet 5.6, high | (3), no listed reason |
| M1-T15b | 4 + doc | 70 | Sonnet 5.6, high | (3), no listed reason |
| M1-T16 | 3 + doc | 180 | Sonnet 5.6, high | (3), no listed reason |
| M1-TV2 | report | — | Sonnet 5.6, high | (3), no listed reason |
| M1-D33 | 4 to 5 | 200 | Opus 5.6, high | (3) a frozen passage (M0 §2.4.1), numeric semantics |
| M1-D3 | — | — | Opus 5.6, xhigh (was Opus 5.6, high) | (1) two tries on Opus 5.6, high, both short |
| M1-T12a | 2 | 120 | Sonnet 5.6, medium | an E job |
| M1-T12b | 6 + 1 line | 230 | Opus 5.6, high | (3) «a persisted format»: the snapshot's booked list |
| M1-T15c | 4 + doc | 90 | Sonnet 5.6, high | (3), no listed reason |

M1-V3, M1-TG2, M1-TG3, M1-V2, M1-TW and M1-TZ stay on the gate rung, by rule (2).

Gate rung: keep Opus 5.6, xhigh — basis: gate blocks 6 (5 PLAN, 1 CHECK) · escalated 0 · $7.09 per gate block. «D a gate should have caught»: not
measured, since 29 D blocks name no cause.

The record (`rung_record.py report`, GO): BUILD on Sonnet 5.6, high, 18 of 18 right first time, $2.08 a block; BUILD on Opus 5.6, high, 17 of 18, $3.59; E on
Sonnet 5.6, medium, 4 of 4, $0.81. It moves no class.

## Paths and order
- **Paths:** 154 references in the ten blocks as M1-TG1 left them, 180 in the thirteen as they stand. The 33 and 35 not found are new files, a run's outputs or a
  shortened path. No path was wrong: the faults were files not named.
- **Case counts** named by the blocks agree with verify.json as each block will find it. No plant, string or scope is used before the block that adds it.
- **Order fault:** M1-T11's turning cloud needed the scene key that M1-T13 adds. M1-T11b's cases write their start state themselves, with `Dump::write` and `--load-dump`.
- **M1-T12b** counts its storage buffers: `sink_update` binds 6 and `sink_kick_merge` 2, of 8 allowed. One more fits in both.

## The days
| To the picture | Tasks | At 4.0 a day | At 11 a day |
|---|---|---|---|
| M1-TG1's plan | 39 | 9.8 | 3.5 |
| The three cuts alone | 42 | 10.5 | 3.8 |
| **As it stands**: the cuts, and three blocks behind the picture | 36 | **9.0**, 5 January | 3.3 |

Basis: M1-TG1's 2.15 fixes a build, counted on the work and not on the number of cuts. Phase 2 is 7 builds, 3 gates and 12 fixes; Phase 3 to the picture, 14 tasks.
R25 read at the start: 10 days left to 2027-01-06. Its cost limits were not measured here.

## What Phase 2 goes without
- Until M1-T12b, `swallowed` reads 0: the invariant jumps when a hole forms, feeds or merges (m1_contrat.md §2.1).
- Until M1-T15c, the web page has the tick box and no `spin=on` in its address.

## Seen and not acted on
- M1-TC1 and M1-T10 are DONE and not yet stubs: two lint warnings, the next compaction's work.
- The plan's Hazards name some scopes that list their patches one by one, and not `heat_gauss`, `heat_implicit`, `heat_stiff`, `twin`, `cpu_gpu` and `held_core`:
  flagged to M1-D33, the only block that adds a plant there.
