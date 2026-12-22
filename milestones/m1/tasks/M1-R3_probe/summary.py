import sys, glob, os, statistics as st
COLS = "frame plan encode submit wait observers copies steps_gpu summary draw step_ms box".split()
def load(path):
    rows = []
    for l in open(path):
        p = l.split()
        if p and p[0] == "PROBE":
            v = [float(x) for x in p[3:14]]
            rows.append(dict(zip(COLS, v + [int(p[14])]), n=int(p[2]), i=int(p[1]), sim=float(p[15]), **dict(zip("sum_compute decode tracker stages finish".split(), map(float, p[16:21])))))
    return rows[30:]
def pct(v, q):
    v = sorted(v); import math
    return v[max(0, math.ceil(q * len(v)) - 1)]
m = lambda rows, k: st.fmean(r[k] for r in rows)
print("run | frames | steps/f | p50 | p95 | mean | cpu: encode submit obs | gpu: copies steps summary draw | wait-gpu | step_ms | box | sum_compute decode tracker stages finish")
for path in sorted(glob.glob(sys.argv[1] + "/*.probe")):
    rows = load(path)
    if not rows: print(os.path.basename(path), "NO ROWS"); continue
    groups = [("all", rows)]
    none, some = [r for r in rows if r["n"] == 0], [r for r in rows if r["n"] > 0]
    if none and some: groups += [("stepless", none), ("stepped", some)]
    for tag, g in groups:
        gpu = m(g, "copies") + m(g, "steps_gpu") + m(g, "summary") + m(g, "draw")
        steps = [r["step_ms"] for r in g if r["step_ms"] > 0]
        print(f'{os.path.basename(path)[:-6]} {tag} | {len(g)} | {m(g,"n"):.2f} | {pct([r["frame"] for r in g],.5):.2f} | {pct([r["frame"] for r in g],.95):.2f} | {m(g,"frame"):.2f} | '
              f'{m(g,"encode"):.2f} {m(g,"submit"):.2f} {m(g,"observers"):.2f} | {m(g,"copies"):.2f} {m(g,"steps_gpu"):.2f} {m(g,"summary"):.2f} {m(g,"draw"):.2f} | '
              f'{m(g,"wait")-gpu:.2f} | {st.fmean(steps) if steps else 0:.3f} | {int(g[-1]["box"])} | {m(g,"sum_compute"):.2f} {m(g,"decode"):.2f} {m(g,"tracker"):.2f} {m(g,"stages"):.2f} {m(g,"finish"):.2f}')
