# M1-TB — the size, token and rating pass (2026-12-22, linux-pc)

PLAYBOOK §2.1 step 2 over Phases 0 and 1, and §0's rating over every open block of the plan. M1-TG1 reads § Splits and § The rule
that was missing. The path check and the raw figures are in logs/M1-TB.log.

## Summary
- **Paths:** 72 `Deliver:` paths in run order, 56 distinct, checked against the disk: 0 wrong. A path marked new does not exist yet, an
  edited one does.
- **Splits: 3**, all with the lead's yes: M1-R1, M1-T5 and M1-TR1, each into a and b.
- **Order: 1 change.** M1-T3 runs before M1-T2.
- **One bar that could not be met**, re-cut with the lead's yes: M1-TR1's «under 8 h».
- **One defect filed:** M1-D6, four planted bugs that no longer fit the code.
- **E blocks: 2** in the plan, M1-D5 (done) and M1-T4.
- **Ratings:** 30 open blocks, one moved up (M1-T2) and one down (M1-T4).
- **Header:** 172 lines of 600, Pipeline state 9 of 60.

## The size table — every open BUILD block of Phase 1
Files are what the block writes; tools/pb/verify.json, plant patches and one-line edits to a docs page are not counted (M0-TB's
convention). Lines are my estimates, tests included. After the splits every row passes tests (i) to (vi) of §2.1.

| Block | Files | ≈ lines | What it delivers | Note |
|---|---|---|---|---|
| M1-R1a | 1 | report | the disk: measured, friction laws, cost | cut from M1-R1 |
| M1-R1b | 1 | report section | the Giant spun from its birth | cut from M1-R1 |
| M1-R2 | 1 + pictures | report | the looks, with stills | |
| M1-R3 | 1 | report | the frame's time, the levers | § Considered |
| M1-T1 | 2 | 300 | painting across the edge | two failure classes, in and out |
| M1-T3 | 3 | 120 | the age line, both new strings | now before M1-T2 |
| M1-T2 | 1 or 2 | 150 | «Surface» with a second object | |
| M1-T8 | 1 | 140 | the name of a fresh stroke | |
| M1-D1 | 1 | 200 | the mass that leaves the count | tracker.rs alone |
| M1-D2 | 1 to 4 | 200 | the core's swing | the cause picks the side |
| M1-D3 | 2 | 250 | the dark cell, twin then shader | |
| M1-T4 | 2 | 80 | a quarter of the strength | E |
| M1-T5a | 5 | 220 | the page's attributes and their case | cut from M1-T5 |
| M1-T5b | 1 | 200 | web/life.mjs | cut from M1-T5 |
| M1-T6 | 1 | report | three lives in Chrome | the lead's run |
| M1-D6 | 4 patches | 20 | the planted bugs re-cut | filed here |
| M1-TR1a | 2 | 250 | 8 plants on short runs | cut from M1-TR1 |
| M1-TR1b | 5 | 250 | 6 plants on short runs | cut from M1-TR1 |
| M1-TV1 | pictures, 1 report | report | 11 states looked at | |

## Splits
- **M1-R1 → M1-R1a, M1-R1b.** Two subjects: gas turning round a hole that exists, and a star spun from its birth. They share no run and
  no script, and the second needs nothing from the first but its report. The second half had been added by M1-TP. Both write
  reports/spin_disk.md, so no later `Read:` changes.
- **M1-T5 → M1-T5a, M1-T5b.** Two kinds of file: attributes written in Rust with their check, then a Node script that reads them. The
  script needs the attributes, so the cut falls there. The contract's clauses keep their numbers; only the block names moved.
- **M1-TR1 → M1-TR1a, M1-TR1b**, as M1-TP's flag asked: `conservation` and `age` (8 plants), then the other five scopes (6 plants).
- **Order: M1-T3 before M1-T2.** The `strings` test compares the app's text table with the contract both ways. M1-T2 uses
  `star.surface_dark`, and only M1-T3 teaches that test M1's table, so in the old order `strings` was red from M1-T2 to M1-T3.

### The rule that was missing
The plan's author sized each block alone. Both faults above come from a dependence between blocks: a string, a scope or an attribute
that a later block adds. M1-TG1 carries this as a flag, with the time bar below.

### Considered and not split
- **M1-R3:** the causes are read off the same split of the frame as the levers. The slowness after hours of play needs a run of hours,
  which is the lead's; flagged there.
- **M1-T1:** in and out of the world are two failure classes, on one path through one function.
- **M1-D2:** two sides are possible, one is fixed.
- **M1-TR1b:** five test files, but one operation repeated, below the ceilings.

## M1-TR1's time bar
«Under 8 h» for the whole sweep could not be met. Linux-pc, the sweep's own estimate of 2026-12-22:

| Part | Time |
|---|---|
| The 95 other scopes | 3 h 50 min |
| The healthy run in five of the seven long scopes, one after the other | 11 h 34 min |
| `endings`, healthy and planted | 1 h 05 min |
| The other 13 plants of the seven | 25 h 19 min |
| All | 41 h 50 min |

Shorter planted runs leave the first two rows as they are, so at least 15 h 24 min would have stayed. The lead's pick, «Healthy runs first, together
(Recommended)»: the healthy runs are made side by side, ~2 h 11 min at M1-TR1a and ~3 h 37 min at M1-TR1b, and the sweep reads those
passes. That leaves about 4 h for 14 planted runs, 18 min each. In all, about 14 h.

- The runner already has what the two blocks need: a plant's own `cmd`, or its `case` where the scope has cases. No plant uses `cmd` yet.
- Not proven: that a short run turns each plant red. The blocks may leave a plant long, and then name it with its time.

## Checks that did not reach their work
- **M1-TV1 and M1-V1** did not name M1-T8, filed after them. Both now do; M1-TV1 asks for 11 pictures instead of 9.
- **M1-T2 and M1-T8** counted cases against a number an earlier block moves. They now count from the block's own start.
- **M1-R1b** has a second check, for the line the stop-or-go decision needs.
- **`Verify:` lines that cannot fail:** none.
- **Type tags:** all agree with the ids, by the lint.

## The planted bugs that no longer fit
`verify.py list` names four: `conservation`'s no-grav-work, `state`'s state-renorm-skip, `capture`'s capture-paint-ignored and
capture-zoom-ignored. The sweep refuses such a plant, so M1-V1 would have ended NO-GO. M1-D6 re-cuts them, after the last block that
edits desktop.rs. Three M0 tasks had seen the `capture` pair and left it (M0-D277, M0-D290, M0-D293). Two lines in the plan's Hazards
now say how to see it in a second, and where a new plant must be listed.

## The token half
- **Header:** 172 of 600 lines. Nothing to hoist: the one repeated line the lint names is the plan's own lint call in three PLAN blocks.
- **Considered and REJECTED:** M0-TB's ten items, carried by m1_rules.md. None re-opened, none added.

## The rating
- **The ladder** was re-read today on platform.claude.com's models, pricing and effort pages. Every model of the `Models:` line is there
  at the price it gives. No line changed.
- **Rule (1), escalation:** none. **Rule (4), the record:** too short to move a class: 3 BUILD blocks of M1 on a cheaper rung, all right the
  first time.
- **Rule (2):** the 9 open gates stay on Opus 5.6, xhigh: M1-TB, TJ1, V1, TG1, TG2, TG3, V2, TW, TZ.
- **Rules (3) and (5):**

| Block | Rating | Reason |
|---|---|---|
| M1-T4 | Sonnet 5.6, medium — was high | E: two files, two named functions, one constant, no new string, scope `ui_tools` |
| M1-T2 | Opus 5.6, high — was Sonnet 5.6, high | «a D whose cause is not measured»: a defect filed as a T, whose first `Deliver:` item is to find the cause; M1-D1 to D3 have this rating for the same reason |
| M1-D1, M1-D2, M1-D3 | Opus 5.6, high — kept | cause not measured |
| M1-D6 | Sonnet 5.6, high | cause measured; four files, so not an E |
| M1-R1a, R1b, R2, R3, T1, T3, T8, T5a, T5b, T6, TR1a, TR1b, TV1, TD, T7 | Sonnet 5.6, high — kept, or given to a new half | no reason from the list |

Observations, not re-ratings (§0, no step up on a guess):
- **M1-R1a** prices friction laws from a throwaway copy. The laws are published, so none is «an algorithm with no reference».
- **M1-R3** looks for unknown causes but fixes nothing, and «what was ruled out» is a valid end.
- **M1-T8** is close to an E. It was left out because its spec names the file but not the shape of the change.

Gate rung: keep Opus 5.6, xhigh — basis: gate blocks 2 · escalated 0 · D a gate should have caught 0 · $4.38 per gate block. A thin
record: M1-TP and M1-TC alone, both right the first time. M1-D6 is M0's defect, so it is not counted against them.

## The lead's answers — the question tool, one call, 2026-12-22

| # | Question (shortened) | Answer |
|---|---|---|
| 1 | Cut the three tasks that are too big for one session? | «Cut all three (Recommended)» |
| 2 | How to bring the long check under 8 h, when the healthy runs alone take about 11 h 30 min? | «Healthy runs first, together (Recommended)» |
| 3 | Which repairs to apply? | «Fix four dead planted bugs, Age line before «Surface», Check the «Gas cloud» name, Warn about new planted bugs» |

## Not acted on
- **The path check compares names with the disk.** It does not prove that a block needs no other file; M1-D1 to M1-D3 name theirs from a
  source reading.
- **`anchor` reads NO-GO** today: 60 stale paths and 2 never checked. Runs clear those, as M1-D5 noted; nothing is unclassified.
