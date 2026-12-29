"""M1-TV2: flags the captures that need the lead's eyes, posts the stand-in reviewer's remarks on
them into reports/review2.md through the page's own server, stops it. From the repo root."""
import json, pathlib, re, subprocess, urllib.request

HERE = pathlib.Path("milestones/m1/tasks/M1-TV2_probe")
IMAGES = pathlib.Path("milestones/m1/images/tv2")
# id -> why it is on the lead's page
LEAD = {
    "hole-12000-z1": "Your call: the warning still shows under «Black hole»; the contract (§1.10) says so today.",
    "late-26000": "The same, some 16,000 steps after the collapse.",
    "box-off": "Your call: the empty tick box is hard to see (the theme's, as the bar's box).",
    "small-800x600": "Your call: no minimum window size, and the top bar never wraps (M1-D35 only makes the left panel scroll).",
    "pair-12000": "Nothing in the picture says «turning»; flagged to Phase 3 (M1-TG2).",
    "hole-12000-z8": "No disk yet, and the hole is a plus sign; flagged to Phase 3 (M1-TG2).",
    "hole-21000-z8-density": "Gas round the hole is lopsided, cause not measured; flagged to Phase 3 (M1-TG2).",
}

remarks = {}
for n in sorted(HERE.glob("reviewer_pass*.txt")):
    for line in n.read_text(encoding="utf-8").split("Top issues:")[0].splitlines():
        if " | " in line:
            key, text = line.split(" | ", 1)
            remarks.setdefault(key, []).append(text)

captions = json.loads((IMAGES / "captions.json").read_text(encoding="utf-8"))
assert set(LEAD) <= {c["id"] for c in captions}, "a capture of LEAD is missing"
for c in captions:
    c["flag"] = c["id"] in LEAD
    if c["flag"]:
        c["note"] = LEAD[c["id"]]
(IMAGES / "captions.json").write_text(json.dumps(captions, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")

ARGS = ["--images", str(IMAGES), "--captions", str(IMAGES / "captions.json"), "--report", "milestones/m1/reports/review2.md"]
server = subprocess.Popen(["python3", "-u", "tools/pb/review_page.py", "serve", *ARGS], stdout=subprocess.PIPE, text=True)
try:
    url = None
    for line in server.stdout:
        print(line.rstrip())
        if m := re.search(r"http://127\.0\.0\.1:\d+", line):
            url = m.group(0)
            break
    for i in LEAD:
        body = json.dumps({"id": i, "text": " ‖ ".join(remarks[i])}).encode()
        urllib.request.urlopen(urllib.request.Request(url + "/remark", body, {"Content-Type": "application/json"}), timeout=10).read()
    print("posted", len(LEAD))
finally:
    server.terminate()
    server.wait(timeout=10)
