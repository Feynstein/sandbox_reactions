"""M1-R1b probe: where the turning gas (disk.py's rule) sits: radii holding 10, 50, 90 % of it. usage: width.py <dump>…"""
import sys, json, struct, numpy as np
for f in sys.argv[1:]:
    raw = open(f, "rb").read(); n = struct.unpack("<I", raw[8:12])[0]; head = json.loads(raw[12:12 + n])
    P = np.frombuffer(raw[12 + n:], dtype="<f4").reshape(-1, head["height"], head["width"])
    s = max(head["sinks"], key=lambda s: s["m"])
    y, x = np.mgrid[0:head["height"], 0:head["width"]] + 0.5
    dx, dy = x - s["x"], y - s["y"]; r = np.hypot(dx, dy)
    S = P[0].astype(float); u = P[1] / np.maximum(S, 1e-30) - s["vx"]; v = P[2] / np.maximum(S, 1e-30) - s["vy"]
    order = np.argsort(r, axis=None); menc = np.zeros(r.size); menc[order] = np.cumsum(S.ravel()[order])
    vc = np.sqrt(s["m"] * r ** 2 / (r ** 2 + 4.0) ** 1.5 + menc.reshape(r.shape) / np.maximum(r, 1.0))
    T = (S > 1e-6) & (r < 64) & ((dx * v - dy * u) / np.maximum(r, 0.5) >= 0.5 * vc)
    i = np.argsort(r[T]); c = np.cumsum(S[T][i]); rg = r[T][i]
    q = [float(rg[np.searchsorted(c, a * c[-1])]) for a in (0.1, 0.5, 0.9)] if len(c) else []
    print(f"step {head['step']} t {head['sim_time']:.2f} turning {S[T].sum():.1f} sb · r10 r50 r90 {[round(a,1) for a in q]} · speed there {float((np.hypot(u,v)[T]*S[T]).sum()/max(S[T].sum(),1e-30)):.1f} cells/t.u.")
