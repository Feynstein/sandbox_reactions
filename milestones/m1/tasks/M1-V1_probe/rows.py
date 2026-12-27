"""Every scope's row in docs/agent/testing.md against tools/pb/verify.json: its case count and the plants it names (M1-V1)."""
import json, re, sys

v = json.load(open("tools/pb/verify.json"))
scopes = v["scopes"] if isinstance(v["scopes"], dict) else {s["name"]: s for s in v["scopes"]}
rows = {}
for i, line in enumerate(open("docs/agent/testing.md", encoding="utf-8"), 1):
    m = re.match(r"\| `([a-z0-9_]+)`", line)
    if m:
        rows[m.group(1)] = (i, line)
off = 0
for name, s in scopes.items():
    if name not in rows:
        off += 1
        print(f"{name}: no row")
        continue
    i, line = rows[name]
    counts = [c.strip() for c in line.strip().strip("|").split(" | ") if re.fullmatch(r"[≥ ]*\d+", c.strip())]
    plants = [p if isinstance(p, str) else p.get("name") or p.get("id") or p.get("patch") for p in s.get("plants", [])]
    unnamed = [p for p in plants if p and p not in line]
    want = s.get("expected")
    if unnamed or (counts and want and str(want) not in " ".join(counts)):
        off += 1
        print(f"{name}: testing.md:{i} says {counts}, the manifest {want}; plants it does not name: {unnamed}")
print(f"rows: {len(scopes)} scopes · {off} off")
sys.exit(1 if off or not scopes else 0)
