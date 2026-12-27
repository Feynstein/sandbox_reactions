"""M1-D31: split the shown o_burn and si_burn of a life by what its centre really burns. split.py <life.csv> [stage ...]
The time between two ticks goes to the earlier tick's reading, as squeeze.rs `durations`, up to the first core_collapse.
  banked  the age clock's stage (ObjectStage::burning)    raw  the frame's row, before the 3-frame hold
  lead    the group with the largest power at c, or none  k    the burn clock at c, over 1 or not"""
import csv, sys
from collections import defaultdict
rows = list(csv.DictReader(open(sys.argv[1])))
G = ["H", "He", "C", "Ne", "O", "Si"]
def lead(r):
    q = {g: float(r["q_" + g]) for g in G}
    g = max(q, key=q.get)
    return g if q[g] > 0 else "none"
KEYS = {"banked": lambda r: r["banked"], "raw": lambda r: r["raw"], "lead": lead, "k": lambda r: "k>1" if float(r["k"]) > 1 else "k=1"}
pairs = []
for a, b in zip(rows, rows[1:]):
    if a["shown"] == "core_collapse":
        break
    pairs.append((a, float(b["t"]) - float(a["t"])))
total = defaultdict(float)
for a, dt in pairs:
    total[a["shown"]] += dt
print("shown:", {k: round(v, 4) for k, v in total.items()})
for by in ("banked", "raw"):
    d = defaultdict(float)
    for a, dt in pairs:
        d[a[by]] += dt
    print(f"whole life by {by}:", {k: round(v, 4) for k, v in d.items()})
for stage in sys.argv[2:] or ["o_burn", "si_burn"]:
    for name, f in KEYS.items():
        d = defaultdict(float)
        for a, dt in pairs:
            if a["shown"] == stage:
                d[f(a)] += dt
        gap = total[stage] - sum(d.values())
        print(f"{stage} {total[stage]:.4f} by {name}:", {k: round(v, 4) for k, v in sorted(d.items(), key=lambda e: -e[1])}, f"gap {gap:.1e}")
    runs = []
    for a, dt in pairs:
        if a["shown"] != stage:
            continue
        if runs and runs[-1][0] == a["raw"]:
            runs[-1][3] += dt; runs[-1][2] = a["step"]
        else:
            runs.append([a["raw"], a["step"], a["step"], dt])
    print(f"{stage}: {len(runs)} runs of the raw stage:", " · ".join(f"{r} {a}-{b} {d:.2f}" for r, a, b, d in runs[:60]))
