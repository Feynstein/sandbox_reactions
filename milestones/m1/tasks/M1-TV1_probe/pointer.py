"""M1-TV1: real-pointer captures (xdotool) on the RTX 5090 in a private Xvfb.
python3 milestones/m1/tasks/M1-TV1_probe/pointer.py <stroke|edges|heat> — from the repo root."""
import json, os, subprocess, sys, time, urllib.request

SCEN = sys.argv[1]
RUN = int(sys.argv[2]) if len(sys.argv) > 2 else 0      # a repeat: its own display, port and folder
NUM, PORT = {"stroke": (111, 47897), "edges": (112, 47898), "heat": (113, 47899)}[SCEN]
NUM, PORT = NUM + 10 * RUN, PORT + 10 * RUN
OUT = f"build/m1-tv1/{SCEN}" + (f"-{RUN}" if RUN else "")
os.makedirs(OUT, exist_ok=True)
ENV = {k: v for k, v in os.environ.items() if k not in ("WAYLAND_DISPLAY", "XDG_SESSION_TYPE")}
ENV["DISPLAY"] = f":{NUM}"
OX, OY = 440, 44                      # the world's corner on screen; 1 px a cell


def xdo(*a):
    return subprocess.run(["xdotool", *map(str, a)], env=ENV, check=True, capture_output=True, text=True).stdout


def status():
    return json.load(urllib.request.urlopen(f"http://127.0.0.1:{PORT}/status", timeout=2))


def move(x, y):
    xdo("mousemove", x, y)
    time.sleep(0.08)


def drag(path, button=1, pause=0.08):
    move(*path[0])
    xdo("mousedown", button)
    time.sleep(pause)
    for p in path[1:]:
        move(*p)
    xdo("mouseup", button)
    time.sleep(0.15)


# Keys never reach a window with no window manager, so every command is a click on its button.
BUTTON = {"space": (31, 21), "h": (56, 121), "F1": (56, 704), "F2": (161, 704), "F3": (56, 734)}


def key(k):
    move(*BUTTON[k])
    xdo("mousedown", 1)
    time.sleep(0.12)
    xdo("mouseup", 1)
    time.sleep(0.25)


def shot(name, note):
    time.sleep(0.6)
    subprocess.run(["import", "-window", "root", "-crop", "1760x940+0+0", "+repage", f"{OUT}/{name}.png"], env=ENV, check=True)
    s = status()
    print(f"SHOT {name} step={s.get('step')} sim_time={s.get('sim_time')} :: {note}", flush=True)


xvfb = subprocess.Popen(["Xvfb", f":{NUM}", "-screen", "0", "1920x1080x24"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
game = None
try:
    time.sleep(1)
    game = subprocess.Popen(["build/target/release/sandbox-reactions", "--adapter", "RTX 5090", "--status-port", str(PORT)],
                            env=ENV, stdout=open(f"{OUT}/game.log", "w"), stderr=subprocess.STDOUT)
    for _ in range(300):              # the status page answers «booting» until the game draws
        try:
            if status()["status"] == "ready":
                break
        except OSError:
            pass
        time.sleep(0.2)
    time.sleep(3)                     # the window opens at 0,0, 1760 x 940; no window manager, so keys follow the pointer
    move(900, 500)
    print("STATUS", json.dumps(status())[:400])

    if SCEN == "stroke":
        # a just-painted stroke: the button held, swept back and forth over 60 cells
        path = [(OX + 370, OY + 300)] + [(OX + (430 if i % 2 == 0 else 370), OY + 300 + i * 2) for i in range(14)]
        drag(path)
        t0 = float(status()["sim_time"])
        print("T0", t0)
        move(OX + 700, OY + 700)
        shot("stroke-t0", "the stroke as just painted")
        for t, name in ((5, "stroke-t5"), (12, "stroke-t12"), (20, "stroke-t20")) + (((40, "stroke-t40"), (60, "stroke-t60")) if RUN >= 5 else ()):
            while float(status()["sim_time"]) - t0 < t:
                time.sleep(0.05)
            key("space")
            move(OX + 700, OY + 700)
            shot(name, f"painted stroke, {float(status()['sim_time']) - t0:.2f} units of game time after the button came up")
            key("space")

    if SCEN == "edges":
        key("space")                  # paused: edits land at once, nothing moves
        key("F3")                     # Element view: hydrogen reads clearly
        L, R, B = OX, OX + 800, OY + 800
        steps = lambda a, b, n=8: [(round(a[0] + (b[0] - a[0]) * i / n), round(a[1] + (b[1] - a[1]) * i / n)) for i in range(n + 1)]
        move(1500, 500)
        shot("edge-0-empty", "empty world, paused, Element view")
        drag(steps((L - 100, OY + 150), (L + 120, OY + 150)))
        drag(steps((L + 120, OY + 230), (L - 100, OY + 230)))
        drag([(L + 120, OY + 310), (L - 150, OY + 310)])       # a flick: one move past the edge
        move(1500, 500)
        shot("edge-1-left", "left edge: in from the margin (y 150), out past it (y 230), a one-move flick out (y 310)")
        drag(steps((R + 100, OY + 150), (R - 120, OY + 150)))
        drag(steps((R - 120, OY + 230), (R + 100, OY + 230)))
        drag([(R - 120, OY + 310), (R + 150, OY + 310)])
        move(1500, 500)
        shot("edge-2-right", "right edge: in from the margin (y 150), out past it (y 230), a one-move flick out (y 310)")
        drag(steps((OX + 250, OY + 110), (OX + 250, 12)))      # out into the top bar
        drag(steps((OX + 400, 30), (OX + 400, OY + 110)))      # begun on the top bar: paints nothing
        drag([(OX + 550, OY + 110), (OX + 550, 12)])
        move(1500, 500)
        shot("edge-3-top", "top edge: out into the bar (x 250), begun on the bar and dragged in (x 400: should paint nothing), a flick out (x 550)")
        drag(steps((OX + 250, B - 110), (OX + 250, B + 66)))   # out into the legend
        drag(steps((OX + 400, 910), (OX + 400, B - 110)))      # in from the margin under the legend
        drag([(OX + 550, B - 110), (OX + 550, 912)])
        move(1500, 500)
        shot("edge-4-bottom", "bottom edge: out into the legend (x 250), in from the margin under the legend (x 400), a flick out (x 550)")
        drag([(L - 100, OY + 450), (R + 100, OY + 450)])       # straight across in one move
        drag(steps((100, OY + 560), (L + 150, OY + 560)))      # begun on the left panel: paints nothing
        drag(steps((1600, OY + 620), (R - 150, OY + 620)))     # begun on the right panel: paints nothing
        move(1500, 500)
        shot("edge-5-across", "straight across in one move (y 450); begun on a side panel (y 560, 620: should paint nothing)")

    if SCEN == "heat":
        key("space")
        a, b = (OX + 300, OY + 400), (OX + 500, OY + 400)
        for p in (a, b):
            for _ in range(3):
                move(*p); xdo("mousedown", 1); time.sleep(0.1); xdo("mouseup", 1); time.sleep(0.15)
        move(*a)
        shot("heat-0-before", "two fresh blobs of hydrogen, paused; pointer on the left one")
        key("h")
        move(*a); xdo("mousedown", 1); time.sleep(1.0); xdo("mouseup", 1)
        shot("heat-1-second", "Heat held 1.0 s on the left blob; pointer on it")
        move(*b); xdo("mousedown", 1); time.sleep(0.3); xdo("mouseup", 1)
        shot("heat-2-tap", "one tap (0.3 s) of Heat on the right blob; pointer on it")
        key("F2")
        move(*b)
        shot("heat-3-heatview", "both blobs in the Heat view (left 1 s, right tap); pointer on the right one")
        key("F1")
        move(*a); xdo("mousedown", 1); time.sleep(2.0); xdo("mouseup", 1)
        shot("heat-4-three-seconds", "the left blob after 2 more seconds of Heat (3 s in all), Glow")
finally:
    if game:
        game.terminate()
        game.wait(timeout=10)
    xvfb.terminate()
    xvfb.wait(timeout=10)
