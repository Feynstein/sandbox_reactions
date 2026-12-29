"""M1-TV2: writes tasks/M1-TV2.md (a verdict for every capture) and appends provenance, the other remarks, the rankings
and the triage to reports/review2.md. Once, from the repo root, after post.py."""
import json, pathlib

HERE = pathlib.Path("milestones/m1/tasks/M1-TV2_probe")
caps = json.loads(pathlib.Path("milestones/m1/images/tv2/captions.json").read_text(encoding="utf-8"))

GONE = "pass — the box's place, words and state as §1.9 writes them"
V = {
 "box-off": "pass — §1.9, off at start · faint empty tick box: lead",
 "box-on": GONE,
 "box-on-after-drop": "pass — the box stays ticked after a drop (§1.9), the warning under «Fate» (§1.10)",
 "panel-density-before": "pass — the control: before Phase 2 the two buttons are whole",
 "panel-density": "M1-D35",
 "panel-heat": "M1-D35 · captured after the review, not sent to the reviewer",
 "small-1024x768-before": "pass — the control: before Phase 2 the four view buttons show",
 "small-1024x768": "M1-D35",
 "small-1024x640": "M1-D35 · top bar cut: lead",
 "small-800x600": "M1-D35 · top bar cut, no minimum size: lead",
 "warning-cloud": "pass — §1.10 while the cloud falls in",
 "warning-main-sequence": "pass — §1.10 in the main sequence",
 "warning-collapse": "pass — §1.10, the ending not yet declared",
 "pair-300": "pass — the same shape at the same step, as a still shows it; the turning NOT PROVEN (a still)",
 "pair-3000": "pass — the numbers differ, the picture does not; flagged to M1-TG2 (nothing shows the turning)",
 "pair-9600": "pass — the spun star is at core collapse where the still one has its hole",
 "pair-12000": "flagged to M1-TG2: nothing in the picture says «turning»",
 "hole-12000-z1": "warning under «Black hole»: lead (§1.10 as written)",
 "hole-12000-z8": "no disk yet (Phase 3) · plus-shaped hole and lopsided streaks: flagged to M1-TG2",
 "hole-12000-z8-later": "NOT PROVEN (motion): 65 pixels differ by 3 grey levels at most from 12 steps before",
 "hole-12000-z8-still": "pass — the control: the plus-shaped hole is there without spin",
 "hole-12000-z8-density": "flagged to M1-TG2: a clump, not a ring",
 "hole-21000-z1": "flagged to M1-TG2: nothing to see at zoom 1 · warning under «Black hole»: lead",
 "hole-21000-z8": "flagged to M1-TG2: the gas by the hole is among the darkest on screen",
 "hole-21000-z8-later": "NOT PROVEN (motion): 64 pixels differ by 4 grey levels at most from 12 steps before",
 "hole-21000-z8-density": "flagged to M1-TG2: spikes in the upper half only, cause not measured",
 "late-22000": "capture error: shot at about step 15,360, before the run reached 22,000; its caption says so",
 "late-24000": "warning under «Black hole»: lead",
 "late-26000": "warning under «Black hole»: lead",
 "late-28000": "pass — §1.10: «Ending: black hole», the warning gone",
}
assert set(V) == {c["id"] for c in caps}, set(V) ^ {c["id"] for c in caps}

passes = [(HERE / f"reviewer_pass{n}.txt").read_text(encoding="utf-8") for n in (1, 2)]
flagged = {c["id"] for c in caps if c["flag"]}
others, seen = [], {}
for text in passes:
    for line in text.split("Top issues:")[0].split("What changes in my ranking:")[0].splitlines():
        if " | " in line:
            key, said = line.split(" | ", 1)
            seen[key] = seen.get(key, 0) + 1
            if key not in flagged:
                others.append(f"| `{key}` | {said} |")
total = sum(seen.values())

report = f"""
## Who wrote the remarks
Not the lead: an Opus agent at high effort, in the lead's place at the lead's word (2026-12-28, «Do task TV2 but have an
opus agent at high effort level look at the screenshots and take his comments instead of mine»). {total} remarks on {len(seen)}
captures, verbatim; « ‖ » parts two remarks on one capture. It was given the contract's §1.9 and §1.10, the phase's
change and the captures, not this session's findings. Its two passes are kept whole in tasks/M1-TV2_probe/reviewer_pass{{1,2}}.txt.

## Its remarks on the captures that are not on the lead's page (verbatim)
| capture | remark |
|---|---|
""" + "\n".join(others) + f"""

## The reviewer's rankings, first pass (verbatim)
{passes[0].split("Top issues:")[1].strip()}

## What its second pass changed (verbatim)
{passes[1].split("What changes in my ranking:")[1].strip()}

## Triage (M1-TV2, one pass)
| # | Point | Disposition |
|---|---|---|
| 1 | «Spinning: the ending may differ» stays under «Black hole» until «Ending:» appears, between steps 26,000 and 28,000 here | lead: the tree does what §1.10 writes, so it is a change of the contract, not a defect |
| 2 | The spin box pushes the left panel's last buttons off, at 1760 x 940 in Heat and Density, at 1024 x 768 in every view | M1-D35 — measured against the build of before Phase 2 |
| 3 | Hidden controls in smaller windows | M1-D35 (the panel scrolls) · lead: no minimum window size, the top bar never wraps (§4.3) |
| 4 | Gas round the spun hole lopsided, spikes in the upper half only | flagged to M1-TG2: cause not measured, so no D |
| 5 | Nothing in the picture says the star turns | flagged to M1-TG2 |
| 6 | No glowing disk | pass: Phase 3's work |
| 7 | The hole is a plus sign | flagged to M1-TG2: the same without spin |
| 8 | The empty tick box is nearly invisible | lead: the theme's box, the bar's «Slow down for big events» the same |
| 9 | The box's place, words and state; the warning while the star lives | pass |
| — | late-22000 shot before its steps had run | caption corrected; the reviewer's words on it stand under the same id |
"""
with open("milestones/m1/reports/review2.md", "a", encoding="utf-8") as f:
    f.write(report)

rows = "\n".join(f"| `{c['id']}` | {c['caption']} | {V[c['id']]} |" for c in caps)
task = f"""# M1-TV2 · UI/UX pass — detail (linux-pc, RTX 5090, private Xvfb, 2026-12-28)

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

## Every capture and its verdict ({len(caps)})
| Capture | What it is | Verdict |
|---|---|---|
{rows}
"""
pathlib.Path("milestones/m1/tasks/M1-TV2.md").write_text(task, encoding="utf-8")
print(total, "remarks on", len(seen), "captures ·", len(caps), "verdicts")
