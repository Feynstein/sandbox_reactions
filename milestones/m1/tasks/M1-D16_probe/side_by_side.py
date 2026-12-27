#!/usr/bin/env python3
"""M1-D16 - what a GPU test process holds on the card, and how much it slows with others beside it.
  memory                      each `tests/gpu.sh` scope's peak card memory, its first CAP seconds, 3 scopes at a time
  slow <test> <n> [<n> ...]   n copies of one test started together: each one's seconds, the card's peak memory and use
Runs the test binary cargo left in the real tree (build it first: M1-D16.log), the way an arm runs its own copy."""
import json, os, re, subprocess, sys, threading, time
from concurrent.futures import ThreadPoolExecutor
BIN, CAP = os.environ["SR_GPU_BIN"], int(os.environ.get("CAP", "25"))
peak, card, stop = {}, {0: 0, 1: 0}, threading.Event()


def sample():
    while not stop.is_set():
        out = subprocess.run(["nvidia-smi", "pmon", "-c", "1", "-s", "m"], capture_output=True, text=True).stdout
        for ln in out.splitlines():
            f = ln.split()
            if len(f) > 3 and f[0].isdigit() and f[1].isdigit() and f[3].isdigit():
                k = int(f[1]); peak[k] = max(peak.get(k, (0, 0)), (int(f[3]), int(f[0])))
        out = subprocess.run(["nvidia-smi", "--query-gpu=index,memory.used,utilization.gpu", "--format=csv,noheader,nounits"],
                             capture_output=True, text=True).stdout
        for ln in out.splitlines():
            i, m, u = (int(x) for x in ln.split(","))
            card[i] = max(card[i], m); use.setdefault(i, []).append(u)
        time.sleep(0.3)


def run(flt, physics, cap):
    env = dict(os.environ)
    if physics:
        env["SR_TEST_ADAPTER"] = "RTX 5090"
    t = time.monotonic()
    p = subprocess.Popen([BIN, flt, "--nocapture", "--test-threads=1"], env=env, cwd=os.getcwd(),
                         stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    try:
        out, _ = p.communicate(timeout=cap)
    except subprocess.TimeoutExpired:
        p.kill(); out, _ = p.communicate(); return p.pid, time.monotonic() - t, "cut", out
    m = re.search(r"test result: (\w+)\. (\d+) passed", out)
    return p.pid, time.monotonic() - t, " ".join(m.groups()) if m else f"exit {p.returncode}", out


use = {}
threading.Thread(target=sample, daemon=True).start()
if sys.argv[1] == "memory":
    todo = []
    for n, s in json.load(open("tools/pb/verify.json"))["scopes"].items():
        for c in [s["cmd"]] if s.get("cmd") else list((s.get("cases") or {}).values()) if isinstance(s.get("cases"), dict) else []:
            m = re.match(r"bash tests/gpu.sh (\S+)(?: (physics)(?: (\S+))?)?$", c)
            if m:
                todo.append((n, f"{m[1]}::{m[3] or ''}", bool(m[2])))
    def one(t):
        pid, secs, res, _ = run(t[1], t[2], CAP)
        time.sleep(0.1)
        mb, g = peak.get(pid, (0, "-"))
        return f"{mb:6d} MiB  card {g}  {secs:6.1f} s  {res:10s} {t[0]}  {t[1]}", mb
    with ThreadPoolExecutor(3) as ex:
        for line, _ in sorted(ex.map(one, todo), key=lambda x: -x[1]):
            print(line)
    print(f"{len(todo)} commands; the card's peak with 3 at a time: {card}")
else:
    for n in map(int, sys.argv[3:]):
        card.update({0: 0, 1: 0}); use.clear()
        with ThreadPoolExecutor(n) as ex:
            rs = list(ex.map(lambda _i: run(sys.argv[2], True, 900), range(n)))
        s = [r[1] for r in rs]
        u = use.get(0) or [0]
        print(f"n={n}  slowest {max(s):6.1f} s  mean {sum(s)/n:6.1f} s  per test {max(s)/n:6.1f} s  a process "
              f"{max(peak.get(r[0], (0, 0))[0] for r in rs)} MiB  card peak {card[0]} MiB  use {sum(u)/len(u):.0f} %  "
              f"{sorted({r[2] for r in rs})}", flush=True)
stop.set()
