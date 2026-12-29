"""M1-TV2: copies the kept captures into images/tv2/, composes the still-beside-spun pairs, writes captions.json
(review_page.py's shape). From the repo root: python3 milestones/m1/tasks/M1-TV2_probe/gather.py"""
import json, pathlib, shutil
from PIL import Image, ImageDraw, ImageFont

SRC, DST = pathlib.Path("build/m1-tv2"), pathlib.Path("milestones/m1/images/tv2")
DST.mkdir(parents=True, exist_ok=True)
FONT = ImageFont.load_default(size=28)
entries = []


def add(name, caption, size):
    entries.append({"id": name, "file": f"{name}.png", "route": "desktop", "path": "", "state": name,
                    "viewport": size, "overflow": False, "caption": caption, "flag": False})


def keep(name, src, caption):
    shutil.copyfile(SRC / f"{src}.png", DST / f"{name}.png")
    w, h = Image.open(DST / f"{name}.png").size
    add(name, caption, f"{w}x{h}")


def half(src, label):
    """One side of a pair: the world square over the Star panel's lines, under its label."""
    shot = Image.open(SRC / f"{src}.png").convert("RGB")
    out = Image.new("RGB", (801, 40 + 801 + 260), (16, 19, 28))
    ImageDraw.Draw(out).text((8, 4), label, fill=(255, 255, 255), font=FONT)
    out.paste(shot.crop((440, 44, 1241, 845)), (0, 40))
    out.paste(shot.crop((1462, 46, 1760, 306)), (0, 841))
    return out


def pair(name, step, caption):
    a, b = half(f"still/still-s{step}", f"STILL Giant, step {step:,}"), half(f"spun/spun-s{step}", f"SPUN Giant, step {step:,}")
    out = Image.new("RGB", (a.width + 8 + b.width, a.height), (255, 255, 255))
    out.paste(a, (0, 0))
    out.paste(b, (a.width + 8, 0))
    out.save(DST / f"{name}.png")
    add(name, caption, f"{out.width}x{out.height}")


keep("box-off", "panel/box-off", "Game just started: «Make it spin» off. 1760 x 940, the default window")
keep("box-on", "panel/box-on", "«Make it spin» ticked, empty world")
keep("box-on-after-drop", "panel/box-on-after-drop", "A Sun-like star just dropped with the box ticked: the box stays ticked")
keep("panel-density-before", "viewsbefore/density", "BEFORE Phase 2 (the old binary), default window, Density view: the panel's last buttons")
keep("panel-density", "views/density", "NOW, default window, Density view: the same panel with the box added")
keep("panel-heat", "views/heat", "NOW, default window, Heat view: the same clipping (captured after the review)")
keep("small-1024x768-before", "before-1024x768/small", "BEFORE Phase 2, window resized to 1024 x 768")
keep("small-1024x768", "small-1024x768/small", "NOW, window resized to 1024 x 768, box ticked, a spun Sun-like")
keep("small-1024x640", "small-1024x640/small", "NOW, window resized to 1024 x 640")
keep("small-800x600", "small-800x600/small", "NOW, window resized to 800 x 600 (the game sets no minimum size)")
keep("warning-cloud", "spun/spun-s300", "Spun Giant at step 300, the cloud falling in: the warning under «Fate»")
keep("warning-main-sequence", "spun/spun-s3000", "Spun Giant at step 3,000, main sequence")
keep("warning-collapse", "spun/spun-s9600", "Spun Giant at step 9,600, core collapse")
pair("pair-300", 300, "Still and spun Giant at the same step, two runs: the cloud")
pair("pair-3000", 3000, "Still and spun Giant at the same step: main sequence")
pair("pair-9600", 9600, "Still and spun Giant at the same step: around the collapse")
pair("pair-12000", 12000, "Still and spun Giant at the same step: the black hole")
keep("hole-12000-z1", "spun/spun-s12000", "Spun Giant's black hole, step 12,000, zoom 1, Glow")
keep("hole-12000-z8", "spun/spun-s12000-z8", "The same, zoom 8")
keep("hole-12000-z8-later", "spun/spun-s12000-z8b", "The same, zoom 8, 12 steps later")
keep("hole-12000-z8-still", "still/still-s12000-z8", "For comparison: the STILL Giant's hole, step 12,000, zoom 8")
keep("hole-12000-z8-density", "spun/spun-s12000-z8d", "Spun Giant's hole, step 12,012, zoom 8, Density view (fitted)")
keep("hole-21000-z1", "spun/spun-s21000", "Spun Giant's black hole, step 21,000, zoom 1, Glow")
keep("hole-21000-z8", "spun/spun-s21000-z8", "The same, zoom 8")
keep("hole-21000-z8-later", "spun/spun-s21000-z8b", "The same, zoom 8, 12 steps later")
keep("hole-21000-z8-density", "spun/spun-s21000-z8d", "The same hole, step 21,012, zoom 8, Density view (fitted)")
for f in sorted((SRC / "ending").glob("spun-s*.png"), key=lambda p: int(p.stem.split("-s")[1])):
    step = int(f.stem.split("-s")[1])
    # late-22000 was shot after 60 frames of 256 steps, before its 22,000 had run: the caption says so, the id stays.
    said = "about step 15,360 (shot early, before the run reached 22,000)" if step == 22000 else f"step {step:,}"
    keep(f"late-{step}", f"ending/{f.stem}", f"Spun Giant at {said}, a later run of the same drop")
(DST / "captions.json").write_text(json.dumps(entries, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
print(len(entries), "captures in", DST)
