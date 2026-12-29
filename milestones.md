# Sandbox Reactions — milestones

The tracker: navigation, the lead's worklist and short dated deltas (PLAYBOOK §1). Project law
lives in the current plan — `milestones/m1/m1_implementation_plan.md` today.

## Milestones
| Milestone | Goal | Size | Status | Plan |
|---|---|---|---|---|
| M0 | The sandbox engine and a star's life — time control, desktop first, a web build kept alive | L | DONE 2026-12-21 — built, walked six times, **the lead approved its user gate** (milestones/m0/reports/walk6.md). Its last debts, the plant arms and the forced loop, were cleared by M1-V1 (2026-12-26) | milestones/m0/m0_implementation_plan.md |
| M1 | Spin and a black hole to look at, tried first and stopped if it costs too much; steadier readouts; the browser measured; more speed | L | IN PROGRESS — planned 2026-12-21 (M0-TZ), red-teamed 2026-12-22 (M1-TP); spin and the black hole: go, 2026-12-22 (M1-TJ1); Phase 1 built and validated (M1-V1, 2026-12-27); Phase 1 closed (M1-T10, 2026-12-27) and its web build live; Phase 2, spin, planned (M1-TG1, 2026-12-27) and its tasks sized (M1-TB2, 2026-12-27), its speed check ready (M1-T11a, 2026-12-27), a star can now be given a spin in the engine, at load and dropped into a running game (M1-T13, M1-T14, 2026-12-27), and the app has its «Make it spin» box (M1-T15a, 2026-12-27), which a capture script can tick (M1-T15b, 2026-12-28), a star dropped with a spin says its ending may differ (M1-T16, 2026-12-28), the boot smoke is GO again on linux-pc (M1-D34, 2026-12-28), Phase 2 validated (M1-V3, 2026-12-28), committed and pushed (0f4a8b71, 2026-12-28), Phase 3, the glowing disk and the bent light, planned and sized (M1-TG2, M1-TB3, 2026-12-28), the paths of light past the hole computed, nothing on screen yet (M1-T18, 2026-12-28), the black hole's picture due on screen by 2027-01-06; the next task is in its plan's Pipeline state | milestones/m1/m1_implementation_plan.md |
| M2 | Everyday matter and chemistry — sand, water, fire, acid, metals — with saving, sound and the player's choice of a life's pace | not sized | later; sooner if M1 stops the black hole (M1's R25) | none yet |
| M3 | Spinning remnants, jets, pairs of stars, and M0's star physics seen and not chased | not sized | later | none yet |
| M4 | Electricity, radioactive decay, fission, X-rays | not sized | later | none yet |
| M5 | The story mode | not sized | later | none yet |
| M6 | Steam, the world's size picked at the start by graphics card, and the Windows laptop back in use | not sized | later | none yet |

The order of M2 to M6 is the lead's pick of 2026-12-21; which idea waits where: milestones/m1/reports/direction.md § 3, its last two
placed on 2026-12-22 (milestones/m1/reports/plan_redteam.md § Ruling).

## Lead worklist
1. Done 2026-10-08 — the instruction files (AGENTS.md, CLAUDE.md, GEMINI.md) and the switch's
   check hook (`.claude/settings.json`) in place, the bootstrap committed and pushed.
2. Done on linux-pc 2026-10-08 — `python3 tools/pb/rung_record.py now` reads `plugin=installed`
   (M0-TB's session). **On win-laptop**, the switch is installed once there too, when it first joins.
3. **Before a Steam release** — Steamworks partner enrolment and the per-app fee (M0-R1's report
   states the current terms).
4. Closed 2026-10-27 — N/A — superseded by the lead's direction of 2026-10-27 (M0-TJ5's Ask): the box
   exists (`games-box`, the $5 Lightsail bundle in Canada (Central), up since 2026-10-16), and the CDN,
   the AdSense application and the consent rules are the site's — `../tykun_games`'s, with every live
   deploy (R20 in the M0 plan). Was: **Before the web release** — an AWS account for a small Lightsail
   box with a Lightsail CDN in front, and the AdSense H5 Games Ads application; the consent rules for
   ads to rule (milestones/m0/reports/web_hosting.md; the milestone placed by M0-TZ).
5. Done 2026-10-08 — the first session on win-laptop (M0-TE-win, then M0-TJ3: what runs where).
6. Done 2026-12-21 — the commit gate: M0's work since 2026-12-17 pushed as a35ba1cd, on the lead's word (« commit and
   push for me »). The plant arms it left owed were cleared by M1-V1's sweep: GO, 0 arms owed.
7. **Owed to you, when convenient** — one notch of a real mouse wheel zooms one step (M1-R3 proved it for a simulated one only), and your
   picks among the UI choices of milestones/m1/reports/review1.md § Triage, rows 5 and 9 to 13 (M1-TV1). From the spin pass (M1-TV2, milestones/m1/reports/review2.md § Triage, rows 1, 3 and 8): should «Spinning: the ending may differ» go once the first line reads «Black hole»? A minimum window size, and the top bar in a narrow window? An empty tick box you can see? The rest of this item is done: the
   `--measure-ui 600` run (M1-R3) and the two runs of M1-TR1a and M1-TR1b. The Windows checks stay dropped until Steam (your « Pause it
   until Steam », 2026-12-21). The disk is 62 % full, 342 GB free (2026-12-26, after the reboot).
8. **Two small git leftovers**, yours or on your word: `.gitattributes` lacks a `*.cmd text eol=crlf` line, and ten files of
   `.pb-backup/` are tracked although the folder is ignored (`git rm --cached`).

## Deltas
- 2026-10-08 · Bootstrap under PLAYBOOK v12.2: this tracker, the M0 plan (size L), m0_rules.md,
  the bootstrap record (milestones/m0/reports/bootstrap.md) and .gitignore. AGENTS.md, CLAUDE.md,
  GEMINI.md and the switch's hook are left to the lead — auto mode refused them to the agent.
- 2026-10-08 · The bootstrap agent staged those four files in a scratch folder at the lead's
  request, checked against §C and §B.3; the lead moved them in and pushed the bootstrap as
  9a07813 and 7acd1fc. Next: M0-TI.
- 2026-10-08 · M0-TI: the lead interviewed, 18 answers (milestones/m0/reports/sandbox_interview.md).
  M0-TP: the plan red-teamed (milestones/m0/reports/plan_redteam.md); the lead approved the
  revised M0 goal (size L kept), no copyleft code (R7), the modules as assumed (R6), the research
  rewritten for "Real laws, squeezed scale", M0-R2 split into M0-R2a/R2b, the walk-through over
  all three endings, and the probed facts (Rust 1.99 and Godot 4.7 already on linux-pc). Next:
  the Phase 0 commit gate, then M0-R1.
- 2026-10-08 · M0-R1: the lead picked Rust with our own thin engine (wgpu, winit, egui) —
  milestones/m0/reports/engine_stack.md. M0-D1 filed: the research Verify lines can pass a report
  with no real sections. The lead's web-release direction (Lightsail, CDN, AdSense H5 Games Ads)
  recorded in milestones/m0/reports/web_hosting.md and routed to M0-TZ. Next: M0-D1, then M0-R2a.
- 2026-10-08 · M0-D1: the four research Verify 1 checks (M0-R1, R2a, R2b, R3) now count a section
  only as a real `## ` heading line, and M0-R1's reads the lead's answer from under the Ruling
  heading — applied with the lead's approval; engine_stack.md still passes
  (milestones/m0/tasks/M0-D1.md). Next: M0-R2a.
- 2026-10-08 · M0-R2a, M0-R2b, M0-R3: the star, simulation and time-warp research
  (milestones/m0/reports/star_physics.md, sim_models.md, time_warp.md); Phase 1 pushed as a5065fb.
- 2026-10-08 · M0-TC: the lead ruled gravity (the 3D pull in a thin sheet), the top speed's
  fallback (30 frames a second at the top rung), stand-in laws as a backup, a "needs WebGPU" page,
  and approved the dependency table — milestones/m0/reports/contract_rulings.md. The M0 contract is
  written: milestones/m0/m0_contrat.md. Next: M0-TH.
- 2026-10-08 · M0-TG: the M0 build pipeline is written into the plan — 16 lots (Phases 3–18), a final
  validation and the demo (Phase 19), 118 build blocks, 17 validations, 3 UI/UX passes, 2 deferred
  decisions for the lead (the stand-ins, the top speed); the lead approved moving cargo's build output to
  build/target/ (contract §3.6, §6.5). Next: M0-TB, then the Phase 2 commit gate.
- 2026-10-08 · M0-TB: the size, token and rating pass, every change approved by the lead — 4 splits
  (M0-T33 and M0-T44 at their natural seams; lot 14's tuning now runs before your one recalibration
  at M0-V14, and its four whole-life checks moved to lot 15), 14 GPU-heavy builds rated up to
  Opus 5.5 high, the shared build rules hoisted into Rules R10–R14, Phases 0–1 archived to stubs
  (milestones/m0/reports/size_pass.md). Next: the Phase 2 commit gate, then M0-T1.
- 2026-10-08 · At the lead's request: Phase 2's finished tasks archived to stubs, and Phase 2b filed before
  lot 1 — M0-TE-win (the Windows laptop probed, what is missing installed, the toolkit and the toolchain
  proven there) and M0-TJ3 (the lead rules which checks run on the laptop and which stay on linux-pc).
  Next: the Phase 2 commit gate on linux-pc, then M0-TE-win on win-laptop.
- **2026-10-11 · PLAYBOOK v12.3 propagated** — PLAYBOOK.md v12.3 written (byte-identical to canonical); AGENTS.md written from §C, CLAUDE.md and GEMINI.md set to `@AGENTS.md`; in milestones/m0/m0_implementation_plan.md: M0-TE-V12.3, M0-TH-adopt-a inserted after M0-T22. Committed and pushed by tools/propagate.py after the lead's go (11:06).
- 2026-10-27 · M0-TJ5: the lead's direction — the site `https://tykungames.com` (its pages, picker, look and ads), the
  box `games-box` and every live deploy are `../tykun_games`'s (rule R20 in the M0 plan; the lead: «Confirm, as listed
  (Recommended)»). This project's web work ends at its static web build: when the lead calls one ready, the block that
  closes on that word writes `Web build ready: <folder> · <commit, or tree id> · <date> · <what changed>` here, and
  `../tykun_games` deploys it. Worklist item 4 closed; the web build, Steam and reports/web_hosting.md kept. Next: M0-TC9.
- 2026-11-05 · M0-T131: nature's share of N_Fe's cost (the collapse's P4 heat ÷ what N_Fe absorbs ≈ 15; it reads 0.08 in M0) is
  routed past M0: the bound [7.5, 30] is reachable (q_ratio −0.0092) but lies in a shallow collapse that breaks the neutron-star lives
  (reports/nfe_cost.md); it needs a mechanism that deepens the collapse without N_Fe's heat (electron-capture pressure loss) — a design
  for a later milestone (the lead: «well do your recommendation»).
- 2026-11-06 · M0-R14: rotation and jets are routed past M0 as one later milestone, «Rotation and jets» (the lead: «Later milestone
  (Recommended)»). Measured on the RTX 4090: spin is a second fate axis, since 1 % rotational support leaves no neutron star by t 30
  and 20 % stops the collapse. Nothing gives a spin today; the held neutron core and the sinks cannot spin; the ledger books no
  angular momentum. The milestone's order: an angular-momentum ledger, spin at the drop and a Stir tool, a Motion view and spin
  readout, then spinning remnants, then transport research, then jets. The jets are a sub-grid launch at fed, spinning sinks, shown
  in a tilted view with jet matter as particles above the sheet (the lead: «Tilted view (Recommended)») —
  milestones/m0/reports/rotation_jets.md.
- **2026-11-30 · PLAYBOOK v13 propagated** — PLAYBOOK.md v13 written (byte-identical to canonical); AGENTS.md written from §C, CLAUDE.md and GEMINI.md set to `@AGENTS.md`; in milestones/m0/m0_implementation_plan.md: M0-TE-V13, M0-TH-adopt-b inserted after M0-T100. Committed and pushed by tools/propagate.py after the lead's go (19:43).
- **2026-12-12 · PLAYBOOK v13.1 propagated** — PLAYBOOK.md v13.1 written (byte-identical to canonical); AGENTS.md written from §C, CLAUDE.md and GEMINI.md set to `@AGENTS.md`; in milestones/m0/m0_implementation_plan.md: M0-TE-V13.1, M0-TH-adopt-c inserted after M0-D256. Committed and pushed by tools/propagate.py after the lead's go (20:02).
- 2026-12-10 · M0-V17, the final validation: **conformant** on linux-pc (RTX 5090), no defect filed; G-CAD is not
  built in M0; win-laptop not re-run since 2026-10-30 (milestones/m0/reports/v17.md). The physics changed after it
  (fixes through M0-D297), so its readings are of the 2026-12-10 tree.
- 2026-12-11 → 2026-12-21 · M0-TW, the walk-through, six times over (milestones/m0/reports/walk1.md … walk6.md): the
  first withheld the gate and its findings were fixed in M0; the sixth saw all three endings in the window and **the
  lead approved** (2026-12-21). Sent to M1 and flagged to M0-TZ: a press begun outside the world paints nothing, a
  flick released past the edge stops short, a dark cell at times on the neutron star, the late readouts' oddities.
- 2026-12-21 · The lead calls the web build ready (« ill tell tykun games agents that we can update the game »), an
  update of the early version live since 2026-11-30 (R20: `../tykun_games` deploys it). The `web` scope GO 6/0 on linux-pc
  (Chrome); no whole star life played in a browser, its frame rate there not measured (logs/M0-TZ.log).
  Web build ready: web/dist · a35ba1cd · 2026-12-21 · the remnant cores stay warm, the supernova's light ring, fast
  strokes paint whole and on the cell under the pointer, softer brush edges, no false slow-down on the neutron star
- 2026-12-21 · M0-TZ: the lead set the direction in four answers — spin and the black hole tried first, « if it degrades performance or
  takes too long to build, we quickly move to everyday chemistry stuff »; steadier readouts, the browser and more speed in M1 too;
  then matter, jets, story, Steam; Windows paused until Steam (milestones/m1/reports/direction.md). M1's plan is written: 28 blocks,
  its first phase whole, one task-writing block for each later phase. M0 is closed (milestones/m0/tasks/M0-TZ.md). No code changed:
  the web build at a35ba1cd is still M0's last. Next: M1-TE1 (Sonnet 5.6, high).
- 2026-12-22 · M1-TP: M1's plan red-teamed (milestones/m1/reports/plan_redteam.md). The lead kept the goal and size L, took the four
  stop limits as proposed with the 10 days counted from Phase 2's first task, woke the task that shortens the 42 h check, and placed
  the last two loose ideas: the world's size by graphics card in M6, the pace of a life in M2. After a stop: speed and browser, then
  chemistry. Measured: the Giant with its black hole costs 131 ms a step on the Quadro RTX 4000, 18.2 ms on the RTX 5090, before
  any spin. Next: M1-TC (Opus 5.6, xhigh).
- 2026-12-22 → 2026-12-26 · M1's Phase 1: the lead said go on spin and the black hole, « Go, picture first (Recommended) »
  (milestones/m1/reports/stop_or_go.md), to be built in Phase 2; the walks' flaws fixed; the plants' sweep cut from 41 h 50 min to about
  4 h 06 min, an estimate (M1-TR1b). M1-V1's loop on linux-pc: 100 of 102 scopes GO, `squeeze` and `age` red (milestones/m1/reports/v1.md).
  `squeeze` fixed by M1-D31 (the lead: « (a) Test reads the burn (Recommended) »), its whole run owed to M1-V1; `age`'s red case fixed by M1-D32
  (the lead: « (a) A jump must be visible (Recommended) »), its whole run owed to M1-V1 too. Added on the lead's ask: M1-T9, a button back to
  the main Tykun Games page. Phase 1's commit gate waits for M1-V1. Next: M1-T9 (Sonnet 5.6, high).
- 2026-12-26 · M1-T9: the web game has «All the games», back to the main Tykun Games page; it asks first over a world with matter, and in a
  narrow window the bar takes two rows (your « Wrap to two rows »). Not committed. Next: M1-V1 (Opus 5.6, xhigh).
- 2026-12-27 · M1-V1: Phase 1 validated on linux-pc, 102 of 102 scopes GO, 0 plant arms owed, `squeeze` and `age` green
  (milestones/m1/reports/v1.md). All three lives now end in the browser as on the desktop, the Sun-like last, a white dwarf after
  6 h 01 min (milestones/m1/reports/web_life.md). One text defect left, M1-D27. Next: M1-D27 (Sonnet 5.6, medium).
- 2026-12-27 · M1-D27: the docs and M1's contract match what Phase 1 built. Not committed. Next: M1-TC1 (Sonnet 5.6, medium).
- 2026-12-27 · M1-TC1: M1's finished blocks moved to milestones/m1/plan_archive.md and plan_archive_2.md. Not committed. Next: M1-T10 (Sonnet 5.6, medium).
- 2026-12-27 · M1-T10: M1's Phase 1 is closed, committed and pushed as f40c6230 on your word («Do the git line for me»), and the web build is ready on your word of 2026-12-26. Next: M1-TG1 (Opus 5.6, xhigh).
- Web build ready: web/dist · f40c6230 · 2026-12-27 · a new «All the games» button goes back to Tykun Games; Heat and Cool are a quarter as strong; painting works from and past the world's edge; «Surface» reads the star itself and no longer drops to 10 K for a moment; «Mass» no longer falls again when the debris of an explosion splits; the age line says the age stands still instead of reading 0.00 milliseconds; the page runs faster and no longer slows the longer it runs
- 2026-12-27 · The lead: «It's online now» — the web build of f40c6230 is live (deployed by ../tykun_games, not checked from here); web/dist may be rebuilt again.
- 2026-12-27 · M1-TG1: Phase 2, spin, is planned: a «Make it spin» box above the three stars, a warning line under «Fate», and a count of turning motion. The black hole's picture must be on screen by 2027-01-06. Not committed. Next: M1-TB2 (Opus 5.6, xhigh).
- 2026-12-27 · M1-TB2: three of Phase 2's tasks were too big and are cut in two; the count of what a black hole swallows and the web page's `spin=on` wait until after the picture, on your word («Swallowed count + web (Recommended)»). About 36 tasks to the picture, 9.0 days at the slow pace. Not committed. Next: M1-T11a (Sonnet 5.6, high).
- 2026-12-27 · M1-T11a: the game as it was before spin is kept aside, and a script compares step times with it on both cards. The Quadro is now warmed first, on your word («Warm the card first (Recommended)»); a reading takes about 5 min. Not committed. Next: M1-T11b (Opus 5.6, high).
- 2026-12-27 · M1-T11b: the game's records now count turning motion: the gas, the holes, what leaves by the edge and what a held core takes. A turning test cloud keeps its count within 0.07 % (limit 0.5 %), and a step takes as long as before on both cards. Nothing changes on screen. Not committed. Next: M1-T13 (Opus 5.6, high).
- 2026-12-27 · M1-T13 and M1-T14: a star's cloud can turn, in a scene file, in a run without a window and dropped into a running game. The app has no control for it yet. Not committed. Next: M1-T15a (Sonnet 5.6, high).
- 2026-12-27 · M1-T15a: a «Make it spin» box sits above the three stars, off at start; not seen on screen yet (M1-TV2 looks). The boot smoke's off-screen service is refused its port, filed as M1-D34. Not committed. Next: M1-D34 (Opus 5.6, high).
- 2026-12-28 · M1-D34: the boot smoke is GO again on linux-pc, all four services ready. A stopped game is now waited for until its port is free, and the off-screen service draws on Linux again. The first fix changes a shared playbook tool: your approval is asked at M1-V3. Not committed. Next: M1-T15b (Sonnet 5.6, high).
- 2026-12-28 · M1-T15b: a capture script can tick the «Make it spin» box. Not committed. Next: M1-T16 (Sonnet 5.6, high).
- 2026-12-28 · M1-T16: under «Fate», a star dropped with a spin now reads «Spinning: the ending may differ»; not seen on screen yet (M1-TV2 looks). Not committed. Next: M1-TV2 (Sonnet 5.6, high).
- 2026-12-28 · M1-V3: Phase 2, spin, validated on linux-pc: 102 of 102 checks GO, 66 planted bugs caught, none missed, and the still stars end as before. A spun Giant ends as a black hole with gas turning round it. One test fails when the card is busy, filed as M1-D36; M1-T17 will show one progress figure for a whole run, on your ask. Not committed. Next: M1-T17 (Sonnet 5.6, high).
- 2026-12-28 · M1-T17 and M1-D36: every progress line shows one figure for the whole run, and the test that failed on a busy card no longer counts frames. Next: M1-TC2.
- 2026-12-28 · M1-TC2: Phase 2's finished blocks archived; Phase 2 committed and pushed (0f4a8b71). Next: M1-TG2.
- 2026-12-28 · M1-TG2 and M1-TB3: Phase 3 planned and sized — the black hole's picture first, then friction, the Stir tool and the motion view. Not committed. Next: M1-T18 (Sonnet 5.6, high).
- 2026-12-28 · M1-T18: the paths of light past the hole are computed and checked on the processor; nothing on screen yet. Not committed. Next: M1-T19a (Sonnet 5.6, high).
