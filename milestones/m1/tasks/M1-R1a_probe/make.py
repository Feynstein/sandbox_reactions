"""M1-R1a probe inputs. spin <in> <out> <R> <f>: a real state, gas within R of the hole turning at f x circular speed,
radial speed removed. ring <in(header+sink)> <out> <world> <r0> <r1> <sigma> <c>: an empty square world with the same
hole and one annulus of hydrogen at the circular speed, sound speed c."""
import sys, numpy as np
from common import *
kind, src, dst = sys.argv[1], sys.argv[2], sys.argv[3]
head, P = read(src)
if kind == "spin":
    R, f = float(sys.argv[4]), float(sys.argv[5])
    dx, dy, r, s = geom(head)
    S = P[0].astype(float)
    order = np.argsort(r, axis=None)
    menc = np.zeros(r.size); menc[order] = np.cumsum(S.ravel()[order])
    vc = v_circ(r, s["m"], menc.reshape(r.shape))
    m = (r < R) & (S > 1e-6)
    rr = np.maximum(r, 0.5)
    u, v = P[1] / np.maximum(S, 1e-30), P[2] / np.maximum(S, 1e-30)
    nu_, nv_ = -dy / rr * f * vc, dx / rr * f * vc
    ke_old = 0.5 * S * (u * u + v * v); ke_new = 0.5 * S * (nu_ ** 2 + nv_ ** 2)
    P[1][m] = (S * nu_)[m]; P[2][m] = (S * nv_)[m]; P[3][m] = (P[3] - ke_old + ke_new)[m]
    write(dst, head, P)
    print(f"spin R={R} f={f}: {m.sum()} cells, mass {S[m].sum():.1f}, hole {s['m']:.0f}, v_c(10)={v_circ(np.array(10.), s['m'], 0):.1f}")
else:
    W = int(sys.argv[4]); r0, r1, sig, c = map(float, sys.argv[5:9])
    s = head["sinks"][0]; s.update(x=W / 2, y=W / 2, vx=0.0, vy=0.0)
    head["width"] = head["height"] = W; head["step"] = 0; head["sim_time"] = 0.0
    head["resume"] = {"dt": 2e-3, "dt_next": 2e-3, "latch_since": 1.0, "box": [0, 0, W, W, 2 * W, 2 * W, 0, 0],
                      "box_args": [W // 8, W // 8, 1, W * W // 256, 1, 1], "flux": True, "rate": True}
    head["resume"]["box_args"] = [W // 8, W // 8, 1, (W * W) // 256, 1, 1]
    Q = np.zeros((17, W, W), dtype=float)
    dx, dy, r, _ = geom(head)
    m = (r >= r0) & (r < r1)
    S = np.where(m, sig, 1e-8)
    order = np.argsort(r, axis=None)
    menc = np.zeros(r.size); menc[order] = np.cumsum(np.where(m, sig, 0).ravel()[order])
    vc = v_circ(r, s["m"], menc.reshape(r.shape))
    rr = np.maximum(r, 0.5)
    u = np.where(m, -dy / rr * vc, 0); v = np.where(m, dx / rr * vc, 0)
    eth = np.where(m, c * c / 2, 0.05 * 2.0)
    ecold = np.where(m, 21.3 * S, 0.0)
    Q[0] = S; Q[1] = S * u; Q[2] = S * v; Q[3] = S * (eth + ecold + 0.5 * (u * u + v * v)); Q[4] = 1.0
    write(dst, head, Q)
    print(f"ring {r0}-{r1} sigma {sig} c {c}: mass {sig * m.sum():.2f} world {W} hole {s['m']:.0f} v_c(r0)={v_circ(np.array(r0), s['m'], 0):.1f}")
