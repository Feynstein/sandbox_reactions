# M1-TB3 · Size and rating re-run over Phase 3's blocks — detail (linux-pc, 2026-12-28)

A plan pass: files read, nothing built, no graphics card or browser run. Line counts are estimates. Raw checks: ../logs/M1-TB3.log.

## The lead's two answers (question tool, 2026-12-28)
| Question | Answer | What it became |
|---|---|---|
| «M1-T19, the block that draws the black hole from the side, is too big for one session […] How should I cut it?» | «Two blocks, before picture (Recommended)» | M1-T19a, the drawing and its cost · M1-T19b, Glow's bleed and `frames/h_<step>.png` |
| «M1-T22b does two unrelated things […] Should I cut it in two?» | «Cut in two (Recommended)» | M1-T22b, the scene file's key · M1-T22c, r25.sh's `--friction` and `--base` |

## The cuts, and the test of §2.1 that fails
| Block | Test that fails | What M1-TG2's block had missed |
|---|---|---|
| M1-T19 | size: about 780 new lines against 600 · (ii) four failure classes: the picture, the bleed, the headless file, the cost | its tests. M1-TG2 wrote 570. The game's first drawing (commit 68240664) took 495 lines of tests for 697 of code, and its glow 309 of tests for 107 of shader |
| M1-T22b | (i) a schema and a script, M1-T11's fault at M1-TB2 again · (iv) the script needs the key as an artifact | two places that build `Scene` by hand: crates/sr-app/src/desktop.rs:1322, crates/sr-engine/src/calibrate.rs:322 |

Considered and not cut:
- **M1-T22a**, about 625 lines, a hair over: one failure class, and its last two cases (the stopped step, the 64 cells) are named as the split if it runs over.
- **M1-T20** (5 files and a line), **M1-T23** and **M1-T25** (6 files and a line): at the bar, one class each. The other blocks fail no test.

## Sizes and ratings
Not counted: verify.json, plant patches, one-line edits, docs lines.

| Block | Files | ≈ lines | Rating | Reason (§0's rubric) |
|---|---|---|---|---|
| M1-T18 | 1 | 300 | Sonnet 5.6, high | (3), no listed reason |
| M1-T19a | 3 | 600 | Sonnet 5.6, high | (3), no listed reason |
| M1-T19b | 4 to 5 | 250 | Sonnet 5.6, high | (3), no listed reason |
| M1-T20 | 5 | 400 | Sonnet 5.6, high | (3), no listed reason |
| M1-TV3 | report | — | Sonnet 5.6, high | (3), no listed reason |
| M1-D33 | 4 to 5 | 200 | Opus 5.6, high | (3) a frozen passage, numeric semantics |
| M1-D3 | — | — | Opus 5.6, xhigh | (1) two tries on Opus 5.6, high, both short |
| M1-T12a | 2 | 120 | Sonnet 5.6, medium | an E job, the phase's only one |
| M1-T12b | 6 + 2 lines | 230 | Opus 5.6, high | (3) «a persisted format» |
| M1-T15c | 4 + doc | 90 | Sonnet 5.6, high | (3), no listed reason |
| M1-T21 | 1 | 400 | Sonnet 5.6, high | (3), no listed reason |
| M1-T22a | 4 | 625 | Opus 5.6, high | (3) «numeric semantics»: f32 against f64, on a step that can be stopped half way |
| M1-T22b | 3 + 2 lines + doc | 240 | Opus 5.6, high | (3) «a schema»: a key of the scene file and of summary.json |
| M1-T22c | 1 | 60 | Sonnet 5.6, high | (3), no listed reason; not `E`, no scope checks it |
| M1-T23 | 6 + 1 line | 200 | Opus 5.6, high | (3) «a persisted format» |
| M1-T24 | 1 | 20 | Sonnet 5.6, high | (3), no listed reason |
| M1-T25 | 6 + 1 line | 300 | Opus 5.6, high | (3) «a persisted format» |
| M1-T26 | 5 | 250 | Sonnet 5.6, high | (3), no listed reason: one more value of a key the edits file has, not a new key |
| M1-T27 | 3 | 120 | Sonnet 5.6, high | (3), no listed reason |
| M1-T28 | 4 + 3 lines | 200 | Sonnet 5.6, high | (3), no listed reason |
| M1-T29 | 5 | 200 | Sonnet 5.6, high | (3), no listed reason |
| M1-TV4 | report | — | Sonnet 5.6, high | (3), no listed reason |

No rating M1-TG2 gave moved. M1-V4, M1-TG3, M1-V2, M1-TW and M1-TZ stay on the gate rung, by rule (2).

Gate rung: keep Opus 5.6, xhigh — basis: gate blocks 9 (7 PLAN, 2 CHECK) · escalated 0 · D a gate should have caught: not measured (31 D name no cause) ·
≈$7.82 per gate block.

The record (`rung_record.py report`, GO): BUILD on Sonnet 5.6, high, 27 of 27 right first time, $1.93 a block; BUILD on Opus 5.6, high, 20 of 21, $3.54; E on Sonnet 5.6,
medium, 4 of 4, $0.81. It moves no class.

How good the estimates are: Phase 2's blocks were put at about 1,330 lines and `crates` gained 1,443, within 10 %.

## Paths and order
- **Paths:** 407 references in the 23 blocks as they stand. Those not found are new files, a run's outputs or a shortened path. One was wrong: M1-T22a read
  nuheat.rs to line 190, the file has 180.
- **Case counts:** every count a block names agrees with verify.json as that block will find it. No plant, string or scope is used before the block that adds it.
- **Plants that would not have been picked up:** M1-T28's `motion-colours-swapped` does not fit `views`'s glob, so it is `views-motion-swapped`, in the contract too. `lens` and `lens_path`,
  `friction` and `friction_law` would have shared a glob: each names its patches one by one.
- **M1-T24's Verify 2** left out three scopes that build a step with holes and P4 (`sink`, `edits`, `timing`), which a strength above 0 reaches. Added.
- **Two of M1-TG2's open questions are settled:** no test that lists the passes changes with M1-T22a or with M1-T25. All of them build a step with no holes and no edits.
- **desktop.rs has no `match` on `View`:** M1-T28 named it by mistake.

## One choice of mine, cheap to undo
The motion view's key is **M**, not F5 (m1_contrat.md §1.14, M1-T29). In the browser F5 reloads the page, eframe lets it through on purpose (0.36.2, src/web/events.rs:242), and M1 has no
saving: the world would be lost. Read in the source, not tried in a browser. The lead sees the key in M1-TV4.

## The days
| To the picture | Tasks | At 4 a day |
|---|---|---|
| M1-TG2's plan | 11 | 2.8 |
| **As it stands**: M1-T19 cut in two | 12, this one among them | **3.0**, 31 December |

8.4 days are left to 2027-01-06 07:51. All of Phase 3 goes from 61 tasks to 63 at M0's rate of fixes, 13 January at 4 a day: M1-T25 still asks the lead if it starts after the 6th.
R25 read at the start: inside its end date; its step limits were last read by M1-V3 (Giant +0.05 and −0.09 %, Sun-like −0.06 and −0.04 %), nothing built since.

## M1-TG2's defect, flagged to M1-TG3
Two splits in one phase, so the generation pass is named (§2.1). It sized M1-T19 without its tests and gave M1-T22b a script beside a schema, the fault M1-TB2 had
already cut in M1-T11.

## Seen and not acted on
- M1-TC2 is DONE and not yet a stub: one lint warning, the next compaction's work.
- The docs lines for Phase 3's new flags and actions are M1-T7's, flagged there by M1-TG2.
