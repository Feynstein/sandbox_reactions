"""M1-D22: many painted strokes in one launch (pointer.py's gesture, then «Clear world»), for the first readings of each.
python3 milestones/m1/tasks/M1-D22_probe/strokes.py <run> <strokes> <units of game time each> [x y of «Clear»] [rests, s] — from the root of a tree whose
build traces the tracker (tasks/M1-D22.md § The trace); its lines go to build/m1-d22/<run>/game.log.
CARD: the adapter (RTX 5090) · SPEED_X: the speed button's x, ×100 at 370."""
import json, os, subprocess, sys, time, urllib.request

RUN, N, UNITS = int(sys.argv[1]), int(sys.argv[2]), float(sys.argv[3])
NUM, PORT, OUT = 400 + RUN, 48400 + RUN, f"build/m1-d22/{RUN}"
os.makedirs(OUT, exist_ok=True)
ENV = {k: v for k, v in os.environ.items() if k not in ("WAYLAND_DISPLAY", "XDG_SESSION_TYPE")} | {"DISPLAY": f":{NUM}"}
OX, OY = 440, 44
HOLD = [float(h) for h in sys.argv[6].split(",")] if len(sys.argv) > 6 else [0.08]   # the pointer at rest before the sweep


def xdo(*a):
    subprocess.run(["xdotool", *map(str, a)], env=ENV, check=True, capture_output=True)


def status():
    return json.load(urllib.request.urlopen(f"http://127.0.0.1:{PORT}/status", timeout=2))


def move(x, y):
    xdo("mousemove", x, y)
    time.sleep(0.08)


def click(x, y):
    move(x, y)
    xdo("mousedown", 1); time.sleep(0.12); xdo("mouseup", 1); time.sleep(0.25)


xvfb = subprocess.Popen(["Xvfb", f":{NUM}", "-screen", "0", "1920x1080x24"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
game = None
try:
    time.sleep(1)
    game = subprocess.Popen(["build/target/release/sandbox-reactions", "--adapter", os.environ.get("CARD", "RTX 5090"), "--status-port", str(PORT)],
                            env=ENV, stdout=open(f"{OUT}/game.log", "w"), stderr=subprocess.STDOUT)
    for _ in range(300):
        for line in open(f"{OUT}/game.log", errors="replace"):      # a taken port moves (M0-D99): the game prints where
            if line.startswith("SR-STATUS-PORT"):
                PORT = int(line.split()[1])
        try:
            if status()["status"] == "ready":
                break
        except OSError:
            pass
        time.sleep(0.2)
    time.sleep(2)
    for k in range(N):
        path = [(OX + 370, OY + 300)] + [(OX + (430 if i % 2 == 0 else 370), OY + 300 + i * 2) for i in range(14)]
        move(*path[0])
        xdo("mousedown", 1); time.sleep(HOLD[k % len(HOLD)])
        for p in path[1:]:
            move(*p)
        xdo("mouseup", 1)
        t0 = float(status()["sim_time"])
        if "SPEED_X" in os.environ:       # the speed button to press once painted (its x on the top bar)
            click(int(os.environ["SPEED_X"]), 22)
        print("STROKE", RUN, k, "rest", HOLD[k % len(HOLD)], "t0", t0, flush=True)
        while float(status()["sim_time"]) - t0 < UNITS:
            time.sleep(0.05)
        click(1230, 22)
        if k == 0:
            subprocess.run(["import", "-window", "root", f"{OUT}/dialog.png"], env=ENV, check=True)
        if len(sys.argv) > 4:
            click(int(sys.argv[4]), int(sys.argv[5]))
finally:
    if game:
        game.terminate(); game.wait(timeout=10)
    xvfb.terminate(); xvfb.wait(timeout=10)
