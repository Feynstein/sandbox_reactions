"""M1-TV1: serves the review page on a free port, posts the stand-in reviewer's remarks to it, stops it. From the repo root."""
import json, re, subprocess, urllib.request
ARGS = ["--images", "milestones/m1/images/tv1", "--captions", "milestones/m1/images/tv1/captions.json",
        "--report", "milestones/m1/reports/review1.md"]
server = subprocess.Popen(["python3", "-u", "tools/pb/review_page.py", "serve", *ARGS], stdout=subprocess.PIPE, text=True)
try:
    url = None
    for line in server.stdout:
        print(line.rstrip())
        if m := re.search(r"http://127\.0\.0\.1:\d+", line):
            url = m.group(0)
            break
    for i, remarks in json.load(open("build/m1-tv1/remarks.json", encoding="utf-8")).items():
        body = json.dumps({"id": i, "text": " ‖ ".join(remarks)}).encode()
        urllib.request.urlopen(urllib.request.Request(url + "/remark", body, {"Content-Type": "application/json"}), timeout=10).read()
    print("posted")
finally:
    server.terminate()
    server.wait(timeout=10)
