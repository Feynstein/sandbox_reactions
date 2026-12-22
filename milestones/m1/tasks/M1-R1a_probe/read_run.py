"""read_run.py <run dir> <R_disk>: one line a dump: the gas within R_disk of the hole."""
import sys, os, re, numpy as np
from common import *
d, Rd = sys.argv[1] + "/dumps", float(sys.argv[2])
files = sorted((int(m.group(1)), f) for f in os.listdir(d) if (m := re.fullmatch(r"s_(\d+)\.bin", f)))
first = None
print("step     t      sink_m  grid_in  L_z_in     r10   r50   r90  vphi/vc  v_r    eps_int  Smax    dt")
for step, f in files:
    head, P = read(os.path.join(d, f))
    dx, dy, r, s = geom(head)
    S = P[0].astype(float)
    gas = (r < Rd) & (S > 1e-6)
    M = S[gas].sum()
    if M <= 0:
        print(f"{step:<8} {head['sim_time']:<6.2f} {s['m']:<7.1f} 0"); continue
    u, v = P[1] / np.maximum(S, 1e-30), P[2] / np.maximum(S, 1e-30)
    e = P[3] / np.maximum(S, 1e-30) - 0.5 * (u * u + v * v)
    Lz = (dx * P[2] - dy * P[1])[gas].sum()
    idx = np.argsort(r[gas]); cm = np.cumsum(S[gas][idx]); rg = r[gas][idx]
    q = lambda a: rg[min(np.searchsorted(cm, a * cm[-1]), len(rg) - 1)]
    order = np.argsort(r, axis=None); menc = np.zeros(r.size); menc[order] = np.cumsum(S.ravel()[order])
    vc = v_circ(r, s["m"], menc.reshape(r.shape))
    vphi = (dx * v - dy * u) / np.maximum(r, 0.5); vr = (dx * u + dy * v) / np.maximum(r, 0.5)
    w = lambda a: (a[gas] * S[gas]).sum() / M
    print(f"{step:<8} {head['sim_time']:<6.2f} {s['m']:<7.1f} {M:<8.3f} {Lz:<10.5g} {q(.1):<5.1f} {q(.5):<5.1f} {q(.9):<5.1f} {w(vphi/np.maximum(vc,1e-9)):<8.3f} {w(vr):<6.2f} {w(e):<8.2f} {S[gas].max():<7.3g} {head['resume']['dt']:.2e}")
