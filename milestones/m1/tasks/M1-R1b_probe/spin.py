"""M1-R1b probe: spin the Giant's birth cloud. usage: spin.py <in.bin> <out.bin> <beta>
M0-R14's spin.py with the energy's cross term: rigid rotation about the centre of mass, Omega^2 = beta pi^2 Sigma_c / (2a)
(beta = share of full rotational support at the Maclaurin disk's edge, G = 1); a from M = 2 pi Sigma_c a^2 / 3."""
import json, math, struct, sys
import numpy as np
src, dst, beta = sys.argv[1], sys.argv[2], float(sys.argv[3])
raw = open(src, "rb").read()
assert raw[:8] == b"SRDUMP01", "not a dump"
n = struct.unpack("<I", raw[8:12])[0]
head = json.loads(raw[12:12 + n])
w, h = head["width"], head["height"]
P = np.frombuffer(raw[12 + n:], dtype="<f4").copy().reshape(-1, h, w)
S = P[0].astype(float)
y, x = np.mgrid[0:h, 0:w] + 0.5
m = S.sum(); xc, yc = (S * x).sum() / m, (S * y).sum() / m
sc = S.max(); a = math.sqrt(3 * m / (2 * math.pi * sc))
om = math.sqrt(beta * math.pi ** 2 * sc / (2 * a))
dx, dy = x - xc, y - yc
r = np.hypot(dx, dy)
inside = (r <= a + 1) & (S > 0)
ux, uy = -om * dy, om * dx
px, py = P[1].astype(float), P[2].astype(float)
dE = np.where(inside, (px * ux + py * uy) + 0.5 * S * (ux * ux + uy * uy), 0)
P[1][inside] = (px + S * ux)[inside]
P[2][inside] = (py + S * uy)[inside]
P[3][inside] = (P[3] + dE)[inside]
open(dst, "wb").write(raw[:12 + n] + P.astype("<f4").tobytes())
L = (dx * P[2] - dy * P[1]).sum()
print(f"spin beta {beta}: step {head['step']} mass {m:.1f} Sigma_c {sc:.3f} a {a:.2f} centre ({xc:.2f},{yc:.2f}) "
      f"Omega {om:.5f} edge speed {om * a:.3f} cells {inside.sum()} L_z {L:.4g}")
