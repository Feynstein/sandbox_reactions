"""Writes the capture scripts of M1-TV2: python3 -I scripts.py (from any folder)."""
import json, pathlib

HERE = pathlib.Path(__file__).resolve().parent
OFF = [900, 900]                      # a cell off the world: the pointer is away
MID = [400, 400]                      # where `preset` drops with no "at"


def step(sid, caption, actions=None, frames=40):
    return {"id": sid, "caption": caption, "actions": actions or [], "frames": frames}


def giant(spin):
    tag = "spun" if spin else "still"
    name = "Spun Giant" if spin else "Still Giant"
    out = [step(f"{tag}-s0", f"{name} just dropped, paused, no step yet",
                [{"slowdown": False}, {"pause": True}, {"spin": spin}, {"preset": "giant"},
                 {"select": MID}, {"hover": OFF}], 60)]
    at = 0
    for target in (300, 3000, 9600, 12000, 21000) if spin else (300, 3000, 9600, 12000):
        out.append(step(f"{tag}-jump{target}", "settling (not kept)", [{"steps": target - at - 30}], 10))
        out.append(step(f"{tag}-s{target}", f"{name}, step {target}, zoom 1, paused",
                        [{"steps": 30}, {"select": MID}, {"hover": OFF}], 90))
        if target >= 12000:
            out.append(step(f"{tag}-s{target}-z8", f"{name}, step {target}, zoom 8 on the world's centre",
                            [{"zoom": 8, "at": MID}]))
            out.append(step(f"{tag}-s{target}-z8b", f"{name}, 12 steps after step {target}, zoom 8",
                            [{"steps": 12}]))
            out.append(step(f"{tag}-s{target}-z8d", f"{name}, step {target}+12, zoom 8, Density view",
                            [{"view": "density"}, {"fit": True}]))
            out.append(step(f"{tag}-back{target}", "zoom 1 again (not kept)",
                            [{"view": "glow"}, {"zoom": 1, "at": MID}], 5))
        at = target + (12 if target >= 12000 else 0)
    return out


def panel():
    return [
        step("box-off", "Game just started: «Make it spin» off, empty world",
             [{"slowdown": False}, {"pause": True}, {"hover": OFF}], 60),
        step("box-on", "«Make it spin» ticked, empty world", [{"spin": True}]),
        step("box-on-after-drop", "Box ticked, a Sun-like star just dropped with it, selected",
             [{"preset": "sun"}, {"steps": 30}, {"select": MID}], 90),
    ]


def small(spin=True):
    tick = [{"spin": True}] if spin else []        # the binary of before Phase 2 refuses the action
    return [
        step("warm", "not kept: the window is resized during this step",
             [{"slowdown": False}, {"pause": True}, *tick, {"preset": "sun"}, {"hover": OFF}], 1500),
        step("small", "Small window: a Sun-like dropped and selected" + (", box ticked" if spin else ", before Phase 2"),
             [{"steps": 30}, {"select": MID}], 120),
    ]


def views(spin=True):
    out = [step("warm", "not kept", [{"slowdown": False}, {"pause": True}, {"hover": OFF}], 60)]
    for view in ("density", "heat"):
        out.append(step(view, f"The {view} view's controls, default window" + ("" if spin else ", before Phase 2"),
                        [{"view": view}], 30))
    return out


def ending():
    out = [step("warm", "not kept", [{"slowdown": False}, {"pause": True}, {"spin": True}, {"preset": "giant"},
                                     {"select": MID}, {"hover": OFF}], 30)]
    at = 0
    for target in (22000, 24000, 26000, 28000):
        out.append(step(f"spun-s{target}", f"Spun Giant, step {target}, zoom 1, paused",
                        # 256 steps a frame: 120 frames cover the first jump (the kept late-22000 was shot with 60, early)
                        [{"steps": target - at}, {"select": MID}, {"hover": OFF}], 120))
        at = target
    return out


for name, script in (("views", views()), ("viewsbefore", views(False)), ("ending", ending()), ("spun", giant(True)), ("still", giant(False)), ("panel", panel()), ("small", small()), ("before", small(False))):
    (HERE / f"{name}.json").write_text(json.dumps(script, indent=1, ensure_ascii=False) + "\n")
