"""M1-TV1: writes the capture scripts. python3 scripts.py  (from this folder)."""
import json

def steps(n):
    return {"steps": n}, n // 256 + 12

def life():
    s, at = [], 0
    def add(i, caption, actions=(), frames=3):
        s.append({"id": i, "caption": caption, "actions": list(actions), "frames": frames})
    def go(i, caption, to, extra=()):
        nonlocal at
        a, f = steps(to - at)
        at = to
        add(i, caption, [{"pause": True}, a, *extra], f)
    add("start", "Massive preset dropped, slow-down off, paused", [{"slowdown": False}, {"pause": True}, {"preset": "massive"}])
    go("iron-core-paused", "Massive preset at about step 19,900, paused, the star selected", 19900)
    s[-1]["actions"].append({"select": [400, 400]})
    add("iron-age-1", "The same star running at the slowest rung, a few seconds: the age line", [{"rung": 1}, {"pause": False}], 200)
    add("iron-age-2", "Still running, a little later: the age line", [], 200)
    at += 100
    go("supernova-paused", "About step 22,000: paused", 22000)
    add("supernova-age", "Running at the slowest rung at about step 22,000: the age line", [{"pause": False}], 300)
    at += 40
    for k, to in enumerate([25000, 25700, 26500, 27600, 29200], 1):
        go(f"ns{k}-world", f"Neutron star, point {k} of 5 (about step {to:,}), whole world, paused", to,
           [{"zoom": 1, "at": [400, 400]}, {"hover": [900, 900]}])
        add(f"ns{k}-zoom8", f"Point {k} of 5, zoom 8 on the neutron star, the pointer on its centre cell",
            [{"zoom": 8, "at": [400, 400]}, {"hover": [400, 400]}], 30)
        add(f"ns{k}-zoom8b", f"Point {k} of 5, 12 steps later, zoom 8",
            [{"steps": 12}], 30)
        at += 12
    return s

def sun():
    s = []
    def add(i, caption, actions=(), frames=3):
        s.append({"id": i, "caption": caption, "actions": list(actions), "frames": frames})
    add("sun-main", "Sun-like preset at about step 5,000, paused, the star selected",
        [{"slowdown": False}, {"pause": True}, {"preset": "sun"}, {"steps": 5000}], 40)
    s[-1]["actions"].append({"select": [400, 400]})
    add("sun-beside-paint", "A blob of hydrogen painted beside the star, 60 steps later, the star selected",
        [{"element": "H"}, {"paint": [[540, 400], [548, 400], [556, 400], [540, 408], [548, 408], [556, 408], [544, 394], [552, 394]]},
         {"steps": 60}, {"select": [400, 400]}], 12)
    add("sun-beside-running", "The same, running at ×1", [{"pause": False}], 200)
    add("sun-beside-star2", "A second Sun-like star dropped to the left, 300 steps later, the first star selected",
        [{"pause": True}, {"preset": "sun", "at": [170, 400]}, {"steps": 300}, {"select": [400, 400]}], 20)
    add("sun-beside-other", "The second object selected instead", [{"select": [170, 400]}], 6)
    return s

json.dump(life(), open("life.json", "w"), indent=1)
json.dump(sun(), open("sun.json", "w"), indent=1)
