# M1-TV2 · UI/UX pass — detail (linux-pc, RTX 5090, private Xvfb, 2026-12-28)

The lead, at launch: «have an opus agent at high effort level look at the screenshots and take his comments instead of
mine». So the review page's remarks are an Opus agent's (effort high): reports/review2.md. That sub-agent is the one
departure from «a task session uses none», on those words.

## How the captures were made
- `M1-TV2_probe/cap.sh <name> [<w> <h>]`: the capture harness (`--capture`), a size set with xdotool; `BIN=build/r25/base`
  runs the build of before Phase 2 (f08cbb0d) for the three controls. Scripts written by `scripts.py`: `panel`, `views`,
  `small`, `spun`, `still`, `ending`.
- `gather.py` copies the kept shots to images/tv2/, composes the still-beside-spun pairs and writes captions.json ·
  `post.py` flags the lead's captures and puts the remarks into the report · `write_up.py` writes this file and the triage.
- The review page: images/tv2/review.html. Full-size originals: build/m1-tv2/ (git-ignored).
- `cap.sh` was edited while `still` and `spun` were running it, so both ended with exit 2 after their last capture; their
  logs read `SR-CAPTURE DONE` with every step.

## The panel
The box and its note move everything under them down 44 px (the «View» heading: y 676 before, 720 now, at 1024 x 768).
The left panel has no scroll area (desktop.rs:462). At 1760 x 940 the Heat and Density views' «Fit to view» and «Reset»
are cut by the status bar; at 1024 x 768 the four view buttons are off. The game sets no minimum window size; the
smallest captured is 800 x 600.

## Limits
- NOT PROVEN (static capture): that the gas turns, timing, frame rate, input feel. Two zoom-8 frames 12 steps apart differ
  by 4 grey levels at most, so a still shows no motion at all.
- The still and spun Giants are two runs, one each, on one card.
- «Gone at the ending» is seen at step 28,000 and not at 26,000; the step the ending is declared was not narrowed.
- The web build was not captured: the box there is the same code, its address key waits in M1-T15c.
- The small window is the desktop's, resized; the web's two-row bar takes a further 24 px there (§4.3), not captured.

## Every capture and its verdict (30)
| Capture | What it is | Verdict |
|---|---|---|
| `box-off` | Game just started: «Make it spin» off. 1760 x 940, the default window | pass — §1.9, off at start · faint empty tick box: lead |
| `box-on` | «Make it spin» ticked, empty world | pass — the box's place, words and state as §1.9 writes them |
| `box-on-after-drop` | A Sun-like star just dropped with the box ticked: the box stays ticked | pass — the box stays ticked after a drop (§1.9), the warning under «Fate» (§1.10) |
| `panel-density-before` | BEFORE Phase 2 (the old binary), default window, Density view: the panel's last buttons | pass — the control: before Phase 2 the two buttons are whole |
| `panel-density` | NOW, default window, Density view: the same panel with the box added | M1-D35 |
| `panel-heat` | NOW, default window, Heat view: the same clipping (captured after the review) | M1-D35 · captured after the review, not sent to the reviewer |
| `small-1024x768-before` | BEFORE Phase 2, window resized to 1024 x 768 | pass — the control: before Phase 2 the four view buttons show |
| `small-1024x768` | NOW, window resized to 1024 x 768, box ticked, a spun Sun-like | M1-D35 |
| `small-1024x640` | NOW, window resized to 1024 x 640 | M1-D35 · top bar cut: lead |
| `small-800x600` | NOW, window resized to 800 x 600 (the game sets no minimum size) | M1-D35 · top bar cut, no minimum size: lead |
| `warning-cloud` | Spun Giant at step 300, the cloud falling in: the warning under «Fate» | pass — §1.10 while the cloud falls in |
| `warning-main-sequence` | Spun Giant at step 3,000, main sequence | pass — §1.10 in the main sequence |
| `warning-collapse` | Spun Giant at step 9,600, core collapse | pass — §1.10, the ending not yet declared |
| `pair-300` | Still and spun Giant at the same step, two runs: the cloud | pass — the same shape at the same step, as a still shows it; the turning NOT PROVEN (a still) |
| `pair-3000` | Still and spun Giant at the same step: main sequence | pass — the numbers differ, the picture does not; flagged to M1-TG2 (nothing shows the turning) |
| `pair-9600` | Still and spun Giant at the same step: around the collapse | pass — the spun star is at core collapse where the still one has its hole |
| `pair-12000` | Still and spun Giant at the same step: the black hole | flagged to M1-TG2: nothing in the picture says «turning» |
| `hole-12000-z1` | Spun Giant's black hole, step 12,000, zoom 1, Glow | warning under «Black hole»: lead (§1.10 as written) |
| `hole-12000-z8` | The same, zoom 8 | no disk yet (Phase 3) · plus-shaped hole and lopsided streaks: flagged to M1-TG2 |
| `hole-12000-z8-later` | The same, zoom 8, 12 steps later | NOT PROVEN (motion): 65 pixels differ by 3 grey levels at most from 12 steps before |
| `hole-12000-z8-still` | For comparison: the STILL Giant's hole, step 12,000, zoom 8 | pass — the control: the plus-shaped hole is there without spin |
| `hole-12000-z8-density` | Spun Giant's hole, step 12,012, zoom 8, Density view (fitted) | flagged to M1-TG2: a clump, not a ring |
| `hole-21000-z1` | Spun Giant's black hole, step 21,000, zoom 1, Glow | flagged to M1-TG2: nothing to see at zoom 1 · warning under «Black hole»: lead |
| `hole-21000-z8` | The same, zoom 8 | flagged to M1-TG2: the gas by the hole is among the darkest on screen |
| `hole-21000-z8-later` | The same, zoom 8, 12 steps later | NOT PROVEN (motion): 64 pixels differ by 4 grey levels at most from 12 steps before |
| `hole-21000-z8-density` | The same hole, step 21,012, zoom 8, Density view (fitted) | flagged to M1-TG2: spikes in the upper half only, cause not measured |
| `late-22000` | Spun Giant at about step 15,360 (shot early, before the run reached 22,000), a later run of the same drop | capture error: shot at about step 15,360, before the run reached 22,000; its caption says so |
| `late-24000` | Spun Giant at step 24,000, a later run of the same drop | warning under «Black hole»: lead |
| `late-26000` | Spun Giant at step 26,000, a later run of the same drop | warning under «Black hole»: lead |
| `late-28000` | Spun Giant at step 28,000, a later run of the same drop | pass — §1.10: «Ending: black hole», the warning gone |
