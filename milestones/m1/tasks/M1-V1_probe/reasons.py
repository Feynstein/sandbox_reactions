"""M1-V1: the reason each planted bug failed, read from the sweep's logs (logs/M1-V1.*.redarm.log).

A red proves its check only when the check ran and disagreed. This lists the arms whose failing run shows a stop that comes
before any check: the calibration guard, a build error, a patch or a file missing. A line the clean run prints too, paths and
numbers aside, is noise and left out. Run from the repo's root:
  python3 -I milestones/m1/tasks/M1-V1_probe/reasons.py [task id, default M1-V1]
"""
import glob
import re
import sys

TASK = sys.argv[1] if len(sys.argv) > 1 else "M1-V1"
STOPS = {
    "calibration guard": re.compile(r"calibration out of date"),
    "build error": re.compile(r"^error(\[E\d+\])?: (?!test failed)|could not compile"),
    "missing file": re.compile(r"No such file or directory|patch does not apply"),
}
plain = lambda line: re.sub(r"/tmp/\S*|arm\d+|\d+", "#", line)
arms = red = 0
found = []
for path in sorted(glob.glob(f"milestones/m1/logs/{TASK}.*.redarm.log")):
    scope = path.split("/")[-1][len(TASK) + 1:-len(".redarm.log")]
    plant, runs, clean = None, [], set()
    for line in open(path, encoding="utf-8", errors="replace"):
        m = re.match(r"planted ([\w.-]+):", line)
        if m:
            plant = m[1]
            arms += 1
            runs.append([plant, 0, set(), ""])
        if not plant:
            clean.add(plain(line))
            continue
        r = re.match(r"-- .* exit=(-?\d+)", line)
        if r and r[1] != "0":
            runs[-1][1] = 1
        for name, pat in STOPS.items():
            if pat.search(line) and plain(line) not in clean:
                runs[-1][2].add(name)
        t = re.match(r"test result: FAILED\. .*finished in ([\d.]+s)", line)
        if t:
            runs[-1][3] = t[1]
    for plant, bad, why, secs in runs:
        red += bad
        if why:
            found.append(f"{scope} · {plant} · {', '.join(sorted(why))}" + (f" · its tests took {secs}" if secs else ""))
print("\n".join(found))
print(f"plants landed {arms} · failed {red} · to read {len(found)}")
