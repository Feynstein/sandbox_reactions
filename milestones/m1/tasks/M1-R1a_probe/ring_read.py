"""ring_read.py <run dir> [every]: a ring's spread. nu_eff = d(var r)/dt / 6 (thin ring, viscous spreading) between rows."""
import sys, os, re, numpy as np
from common import *
d = sys.argv[1] + "/dumps"; every = int(sys.argv[2]) if len(sys.argv) > 2 else 1
files = sorted((int(m.group(1)), f) for f in os.listdir(d) if (m := re.fullmatch(r"s_(\d+)\.bin", f)))[::every]
prev = None; first = None
print("t       mass_grid  d_sink  L_z/L0  r_mean  r_std  r10   r90   nu_eff  eps    Smax")
for step, f in files:
    h, P = read(os.path.join(d, f)); dx, dy, r, s = geom(h)
    S = P[0].astype(float); g = S > 1e-5; M = S[g].sum()
    rm = (S[g] * r[g]).sum() / M; sd = np.sqrt((S[g] * (r[g] - rm) ** 2).sum() / M)
    idx = np.argsort(r[g]); cm = np.cumsum(S[g][idx]); rg = r[g][idx]
    q = lambda a: rg[min(np.searchsorted(cm, a * cm[-1]), len(rg) - 1)]
    Lz = (dx * P[2] - dy * P[1])[g].sum()
    u, v = P[1] / np.maximum(S, 1e-30), P[2] / np.maximum(S, 1e-30)
    e = P[3] / np.maximum(S, 1e-30) - 0.5 * (u * u + v * v)
    first = first or (Lz, s["m"])
    nu = "" if prev is None or h["sim_time"] == prev[0] else f"{(sd ** 2 - prev[1] ** 2) / 6 / (h['sim_time'] - prev[0]):.3f}"
    prev = (h["sim_time"], sd)
    print(f"{h['sim_time']:<7.2f} {M:<10.3f} {s['m'] - first[1]:<7.3f} {Lz / first[0]:<7.4f} {rm:<7.2f} {sd:<6.2f} {q(.1):<5.1f} {q(.9):<5.1f} {nu:<7} {(e[g] * S[g]).sum() / M:<6.2f} {S[g].max():.3g}")
