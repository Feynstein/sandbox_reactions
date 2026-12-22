"""M1-R1b probe: the gas round the hole, one line a dump after the sink forms. usage: disk.py <run dir> [<run dir> ...]
(one life: a cut run and its continuation). «turning» = gas within R whose speed round the hole, in the spin's direction
(counter-clockwise on screen, L_z > 0) and relative to the hole, is at least half the circular speed (M1-R1a's v_c,
softened 2 cells, hole + gas inside). «against» the same the other way."""
import sys, os, re, json, struct, numpy as np
files = {}
for d in sys.argv[1:]:
    for f in os.listdir(d + "/dumps"):
        m = re.fullmatch(r"s_(\d+)\.bin", f)
        if m: files[int(m.group(1))] = os.path.join(d, "dumps", f)
print("step    t       sinks  hole_sb  | R16: gas   turn  | R64: gas   turn  against  vphi/vc r50  | R128: gas  turn | R400: gas  turn   | dt")
for step in sorted(files):
    raw = open(files[step], "rb").read()
    n = struct.unpack("<I", raw[8:12])[0]
    head = json.loads(raw[12:12 + n])
    if not head.get("sinks"): continue
    w, h = head["width"], head["height"]
    P = np.frombuffer(raw[12 + n:], dtype="<f4").reshape(-1, h, w)
    sinks = sorted(head["sinks"], key=lambda s: -s["m"]); s = sinks[0]
    y, x = np.mgrid[0:h, 0:w] + 0.5
    dx, dy = x - s["x"], y - s["y"]; r = np.hypot(dx, dy); rr = np.maximum(r, 0.5)
    S = P[0].astype(float)
    u = P[1] / np.maximum(S, 1e-30) - s["vx"]; v = P[2] / np.maximum(S, 1e-30) - s["vy"]
    order = np.argsort(r, axis=None); menc = np.zeros(r.size); menc[order] = np.cumsum(S.ravel()[order])
    vc = np.sqrt(s["m"] * r ** 2 / (r ** 2 + 4.0) ** 1.5 + menc.reshape(r.shape) / np.maximum(r, 1.0))
    q = (dx * v - dy * u) / rr / np.maximum(vc, 1e-9)
    real = S > 1e-6
    def mass(R, sel=True): return float(S[real & (r < R) & sel].sum())
    g64 = real & (r < 64); M = S[g64].sum()
    mean = float((q[g64] * S[g64]).sum() / M) if M > 0 else 0.0
    idx = np.argsort(r[g64]); cm = np.cumsum(S[g64][idx])
    r50 = float(r[g64][idx][np.searchsorted(cm, 0.5 * cm[-1])]) if M > 0 else 0.0
    T, A = q >= 0.5, q <= -0.5
    print(f"{step:<7} {head['sim_time']:<7.2f} {len(sinks):<5} {s['m']:<8.0f} | {mass(16):<9.1f} {mass(16,T):<6.1f}| "
          f"{M:<10.1f} {mass(64,T):<6.1f} {mass(64,A):<7.1f} {mean:<7.3f} {r50:<4.0f} | {mass(128):<9.1f} {mass(128,T):<6.1f}| "
          f"{mass(400):<9.1f} {mass(400,T):<7.1f} | {head['resume']['dt']:.2e}")
