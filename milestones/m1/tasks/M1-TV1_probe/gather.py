"""M1-TV1: copies the kept captures into images/tv1/ and writes captions.json (review_page.py's shape). From the repo root."""
import json, shutil

SRC, DST = "build/m1-tv1", "milestones/m1/images/tv1"
# (file in images/tv1, source, what the capture is)
C = []
def c(name, src, caption):
    C.append((name, src, caption))

c("star-alone", "sun/sun-main", "A Sun-like star on the main sequence, paused, selected (about step 5,000)")
c("star-beside-blob", "sun/sun-beside-paint", "The same star with a small blob of hydrogen painted to its right, 60 steps later")
c("star-beside-blob-running", "sun/sun-beside-running", "The same, running at x1")
c("star-beside-star", "sun/sun-beside-star2", "A second Sun-like star dropped to the left, 300 steps later; the first star selected")
c("star-beside-other", "sun/sun-beside-other", "The same moment, the second object right-clicked instead")
c("iron-core-paused", "life/iron-core-paused", "Massive star at its iron core (about step 19,900), paused")
c("iron-age-1", "life/iron-age-1", "The same, running at x0.1: the age line")
c("iron-age-2", "life/iron-age-2", "Still running a few seconds later: the age line")
c("supernova-age", "life/supernova-age", "The same star in its supernova (about step 22,000), running at x0.1: the age line")
for n, when in (("t0", "just painted (0.7 units of game time)"), ("t5", "5 units after"), ("t12", "12 units after"), ("t20", "20 units after")):
    c(f"stroke-a-{n}", f"stroke/stroke-{n}", f"Painted stroke, run A, {when}")
for n, when in (("t5", "5"), ("t12", "12"), ("t20", "20"), ("t60", "60")):
    c(f"stroke-b-{n}", f"stroke-5/stroke-{n}", f"The same stroke painted the same way, run B, {when} units of game time after")
c("edge-left", "edges/edge-1-left", "Paused, Element view. Real mouse strokes at the left edge: begun on the black margin and dragged in (top), dragged out past the edge (middle), one fast flick out (bottom)")
c("edge-right", "edges/edge-2-right", "Added: the same three strokes at the right edge")
c("edge-top", "edges/edge-3-top", "Added at the top: a stroke out into the top bar (left), one begun ON the bar and dragged in (between the two, meant to paint nothing), a flick out (right)")
c("edge-bottom", "edges/edge-4-bottom", "Added at the bottom: out into the legend (left), begun on the margin under the legend and dragged in (middle), a flick out (right)")
c("edge-across", "edges/edge-5-across", "Added: one straight flick from the left margin to the right margin; two strokes begun on a side panel (meant to paint nothing)")
c("heat-before", "heat/heat-0-before", "Two fresh blobs of hydrogen, paused; the pointer on the left one (Cell panel reads it)")
c("heat-one-second", "heat/heat-1-second", "Heat held 1.0 s on the left blob; pointer on it")
c("heat-tap", "heat/heat-2-tap", "One tap (0.3 s) of Heat on the right blob; pointer on it")
c("heat-both-heatview", "heat/heat-3-heatview", "Both blobs in the Heat view")
c("heat-three-seconds", "heat/heat-4-three-seconds", "The left blob after 3 s of Heat in all, Glow view")
STEPS = {1: "25,000", 2: "25,700", 3: "26,500", 4: "27,600", 5: "29,200"}
for k, s in STEPS.items():
    c(f"ns{k}-world", f"life/ns{k}-world", f"Massive star's remnant, point {k} of 5 (about step {s}), whole world, paused")
    c(f"ns{k}-zoom8", f"life/ns{k}-zoom8", f"Point {k} of 5 at zoom 8; the pointer on its centre cell")
    c(f"ns{k}-zoom8-later", f"life/ns{k}-zoom8b", f"Point {k} of 5 at zoom 8, 12 steps later")

# the retake: thirty steps a drawn frame, so the trackers see ten results where star-beside-star's two were too few
c("retake-alone-300", "one/s300", "Retake, control: the Sun-like star alone, 300 steps after step 5,000, 30 steps a drawn frame")
c("retake-beside-300", "two/s300", "Retake: the same 300 steps with a second Sun-like dropped to the left at the start")
c("retake-other", "two/other", "Retake: the second star right-clicked at that moment")
import os
for k, s in enumerate(["28,000", "29,300", "30,600", "31,900", "33,200"], 1):
    for tag, what in (("world", "whole world, paused"), ("zoom8", "zoom 8, the pointer on the centre cell"), ("zoom8b", "zoom 8, 12 steps later")):
        if os.path.exists(f"{SRC}/late/late{k}-{tag}.png"):
            name = f"late{k}-{tag}".replace("zoom8b", "zoom8-later")
            c(name, f"late/late{k}-{tag}", f"Second run of the same massive star, later point {k} of 5 (about step {s}), {what}")
entries = []
for name, src, caption in C:
    shutil.copyfile(f"{SRC}/{src}.png", f"{DST}/{name}.png")
    entries.append({"id": name, "file": f"{name}.png", "route": "desktop", "path": "", "state": name,
                    "viewport": "1760x940", "overflow": False, "caption": caption, "flag": False})
# flagged: every capture the stand-in reviewer remarked on; its note is which pass spoke
remarked = {}
for n in (1, 2):
    for line in open(f"milestones/m1/tasks/M1-TV1_probe/reviewer_pass{n}.txt", encoding="utf-8"):
        if " | " in line:
            remarked.setdefault(line.split(" | ")[0], []).append(line.rstrip("\n").split(" | ", 1)[1])
unknown = set(remarked) - {e["id"] for e in entries}
assert not unknown, f"remarks on captures that do not exist: {sorted(unknown)}"
for e in entries:
    if e["id"] in remarked:
        e["flag"], e["note"] = True, "Remarked on by the Opus agent (high) that reviewed in the lead's place, at the lead's word."
json.dump(remarked, open("build/m1-tv1/remarks.json", "w", encoding="utf-8"), indent=1, ensure_ascii=False)
json.dump(entries, open(f"{DST}/captions.json", "w", encoding="utf-8"), indent=1, ensure_ascii=False)
print(len(entries), "captures")
