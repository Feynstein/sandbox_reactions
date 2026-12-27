"""M1-TV1: writes tasks/M1-TV1.md (a verdict for every capture) and appends provenance, rankings and triage to review1.md."""
import json, re

caps = json.load(open("milestones/m1/images/tv1/captions.json", encoding="utf-8"))
remarked = json.load(open("build/m1-tv1/remarks.json", encoding="utf-8"))

# id -> verdict; a D is filed, «lead» is a choice left to the lead (reports/review1.md § Triage), flag goes to a named block
V = {
 "star-alone": "pass — main sequence, a real surface temperature",
 "star-beside-blob": "pass — a real temperature beside a second object (§1.3)",
 "star-beside-blob-running": "pass — the rate line reads while running",
 "star-beside-star": "capture artefact (256 steps a drawn frame: two tracker results), retaken as retake-*; selection mark: lead",
 "star-beside-other": "artefact as above, retaken; «Age: 0.00 milliseconds» on fresh paint: lead",
 "iron-core-paused": "M1-D23 (fate) · mass against «% of its cloud», small supergiant: lead",
 "iron-age-1": "pass — the rate is not zero, so §1.4's sentence is not due",
 "iron-age-2": "pass — as iron-age-1",
 "supernova-age": "pass — §1.4's sentence, one line · «ringed in the world» wording: lead",
 "stroke-a-t0": "M1-D22", "stroke-a-t5": "M1-D22", "stroke-a-t12": "M1-D22", "stroke-a-t20": "M1-D22 · cross-shaped spread: lead",
 "stroke-b-t5": "pass on name and age · paint nearly invisible in Glow: lead", "stroke-b-t12": "pass on the name (the count had not ended) · surface above core: known (M0 TW3-W5)",
 "stroke-b-t20": "M1-D22", "stroke-b-t60": "M1-D22",
 "edge-left": "pass — §1.1, a real pointer: in, out, flick", "edge-right": "pass — §1.1",
 "edge-top": "pass — §1.1; the stroke begun on the bar painted nothing", "edge-bottom": "pass — §1.1",
 "edge-across": "pass — §1.1; side-panel presses painted nothing",
 "heat-before": "pass — 725 K fresh paint", "heat-one-second": "pass — 1,730 K (§1.2 says 1,720) · selection mark: lead",
 "heat-tap": "pass — 937 K (§1.2 says 949)", "heat-both-heatview": "pass — the full range is wide by design; «Fit to view» exists",
 "heat-three-seconds": "pass — 59,300 K (§1.2 says 55,700) · selection mark: lead",
 "retake-alone-300": "pass — the control: 4,760 K",
 "retake-beside-300": "M1-D24 (3,970 K) · ignition banner names no star: lead",
 "retake-other": "banner «has become a star» over «Collapsing cloud»: lead · selection mark: lead",
}

def verdict(i):
    if i in V:
        return V[i]
    m = re.match(r"(ns|late)(\d)-(world|zoom8|zoom8-later)$", i)
    run, k, kind = m.group(1), int(m.group(2)), m.group(3)
    named = "Neutron star" if (run == "late" or k >= 4) else "«Supernova» still, the neutron core already ringed"
    out = [named]
    if i in ("ns5-world", "late1-world"):
        out.append("«Surface: no light» while it shines: flagged to M1-D24")
    if kind != "world":
        out.append("dark cells: M1-D3 (flagged) · ring over the star at zoom 8: lead")
    if i.startswith("late") and kind == "world":
        out.append("«Core» swing: flagged to M1-TG1")
    if kind == "world" and len(out) == 1:
        out.append("pass — the ring finds the star")
    return " · ".join(out)

rows = "\n".join(f"| `{c['id']}` | {c['caption']} | {verdict(c['id'])} |" for c in caps)
task = f"""# M1-TV1 · UI/UX pass — detail (linux-pc, RTX 5090, private Xvfb, 2026-12-24 and 25)

The lead, at launch: «have an opus agent at high look at the images and have him give you his comments instead of me».
So the review page's remarks are an Opus agent's (effort high), not the lead's: reports/review1.md. That sub-agent is the one
departure from «a task session uses none», on those words.

## How the captures were made
- `M1-TV1_probe/cap.sh <name>`: the capture harness (`--capture`), scripts `life`, `sun`, `late`, `one`, `two`.
- `M1-TV1_probe/pointer.py <stroke|edges|heat> [run]`: the real window driven by xdotool, so a real pointer: the edge strokes,
  the painted stroke and Heat. This closes M1-T1's carried flag for a simulated X pointer; a real mouse and the browser stay unproven.
- `gather.py` copies the kept shots to images/tv1/ and writes captions.json · `post.py` puts the remarks into the report.
- Full-size originals and the other stroke runs: build/m1-tv1/ (git-ignored).

## Limits
- `steps` runs 256 steps a drawn frame, so a stage name lags there: it spoiled the first two-star capture (retaken at 30).
- With no window manager a key never reaches the window: pointer.py clicks the buttons.
- NOT PROVEN (static capture): motion, timing, frame rate, input feel; the moment of the blast was not captured.
- The painted stroke varies from run to run (10 runs, M1-D22), so one still of it proves nothing.

## Every capture and its verdict ({len(caps)})
| Capture | What it is | Verdict |
|---|---|---|
{rows}
"""
open("milestones/m1/tasks/M1-TV1.md", "w", encoding="utf-8").write(task)

def part(n, head):
    text = open(f"milestones/m1/tasks/M1-TV1_probe/reviewer_pass{n}.txt", encoding="utf-8").read()
    return text[text.index(head):].rstrip()

tail = f"""
## Who wrote the remarks
Not the lead: an Opus agent at high effort, in the lead's place at the lead's word (2026-12-24, «have an opus agent at high
look at the images and have him give you his comments instead of me»). Its words are verbatim; « ‖ » parts two remarks on
one capture. Its two passes are kept whole in tasks/M1-TV1_probe/reviewer_pass1.txt and reviewer_pass2.txt.

## The reviewer's rankings, first pass (verbatim)
{part(1, "Top issues:")}

## What its second pass changed (verbatim)
{part(2, "What changes in my earlier remarks:")}

## Triage (M1-TV1, one pass)
| # | Point | Disposition |
|---|---|---|
| 1 | Painted stroke: protostar, age, never a failed star | M1-D22 — measured over 10 runs |
| 2 | A second star cools the first's «Surface» | M1-D24 — measured against a one-star control, 4,760 → 3,970 K |
| 3 | Iron core may «end as a white dwarf» | M1-D23 — M0 §1.9.5's rule, so the block asks the lead first |
| 4 | «300 steps later» doubted | closed: a capture artefact, the retake shows 132 → 143 million years |
| 5 | No mark on the selected object | lead: a new design |
| 6 | «Surface: no light» on a shining neutron star | flagged to M1-D24; §1.3 allows the words, the lead approved them |
| 7 | Two dark cells at once | flagged to M1-D3 (deferred) |
| 8 | «Core» climbs with age | flagged to M1-TG1: the known saw-tooth (M1-D2), still swinging at step 33,200 in the window |
| 9 | Suns against «% of its cloud» | lead: two scales on purpose |
| 10 | Fresh paint nearly invisible in Glow | lead: Glow draws temperature |
| 11 | Cross-shaped spread of painted gas | lead: a numerics question, not filed — seen, cause not measured |
| 12 | Ignition banner: names no star, and over «Collapsing cloud» | lead: M0's banner, how long it lasts not measured |
| 13 | «0.00 milliseconds» · «ringed in the world» · ring over the star at zoom 8 | lead: a new string or a changed M0 rule |
| 14 | Steps per frame shown while paused | pass: the figure is the last second's mean (desktop.rs `steps_per_frame`), the shot came within it |
| 15 | Surface above core in a thin cloud | pass: known since M0 (walk3 TW3-W5) |
| 16 | Edge painting, Heat strength, the «Age stands still» sentence | pass |
"""
with open("milestones/m1/reports/review1.md", "a", encoding="utf-8") as f:
    f.write(tail)
print(len(caps), "verdicts")
