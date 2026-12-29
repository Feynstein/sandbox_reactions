"""M1-V3 probe: is the gas round the hole lopsided? usage: python3 -I lopsided.py <run dir> [every Nth dump, default 1]
One line a dump that holds a hole. Within R cells of the hole: the gas, the share of it above the hole (y runs down, so
«up» is y < the hole's), and the offset of the gas's centre of mass from the hole over the gas's mean radius (0: round;
1: all on one side), with its direction. Then the hole's own drift from the world's centre."""
import json, os, re, struct, sys
import numpy as np
run, every = sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 1
run = run + "/dumps" if os.path.isdir(run + "/dumps") else run
files = {int(m.group(1)): m.group(0) for m in (re.fullmatch(r"s_(\d+)\.bin", f) for f in os.listdir(run)) if m}
print("step    t       hole_sb  | R16: gas  up    offset dir | R64: gas  up    offset dir | R200: gas up   offset dir | hole from centre")
for step in sorted(files)[::every]:
    raw = open(f"{run}/{files[step]}", "rb").read()
    n = struct.unpack("<I", raw[8:12])[0]
    head = json.loads(raw[12:12 + n])
    if not head.get("sinks"):
        continue
    w, h = head["width"], head["height"]
    s = max(head["sinks"], key=lambda s: s["m"])
    S = np.frombuffer(raw, dtype="<f4", count=w * h, offset=12 + n).reshape(h, w).astype(float)
    y, x = np.mgrid[0:h, 0:w] + 0.5
    dx, dy = x - s["x"], y - s["y"]
    r = np.hypot(dx, dy)
    out = f"{step:<7} {head['sim_time']:<7.2f} {s['m']:<8.0f} "
    for R in (16, 64, 200):
        m = np.where((r < R) & (S > 1e-6), S, 0.0)
        M = m.sum()
        if M <= 0:
            out += "| none                       "
            continue
        cx, cy, mean = (m * dx).sum() / M, (m * dy).sum() / M, (m * r).sum() / M
        turn = np.degrees(np.arctan2(-cy, cx)) % 360  # 0 right, 90 up on the screen
        out += f"| {M:<8.1f} {m[dy < 0].sum() / M:.3f} {np.hypot(cx, cy) / mean:.3f} {turn:3.0f}° "
    print(out + f"| {s['x'] - w / 2:+.2f} {s['y'] - h / 2:+.2f}")
