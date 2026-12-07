#!/bin/bash
# M0-V16 — Verify 1 (the forced complete loop, then the sweep) on laserax-ai-server's RTX 3060 (the lead, 2026-12-07, at M0-V16
# session 3: «we run all this in a tmux session on the rtx 3060 on the server, tell me the ETA when you started this. I want it all
# to run.»). Started by M0-V16's session 3 in tmux `m0v16`, from the repo root of ~/workspace/sandbox_reactions (the tree rsync'd
# from linux-pc at 29fec0e + session 3's record); read back by M0-V16's session 4 (tasks/M0-V16.md § Pick-up).
# Task id M0-V16-srv: M0-V16's own logs are committed (git tracks M0-V16.bench/latch/warp.log) and the server's git sits at 255ec37,
# blind to them — a re-run takes a fresh --task id (m0_rules.md Hazards, M0-T99b-r2's precedent).
#   1. build (sr-app, release, --locked);
#   2–3. the speed probe: the mid-MS dump (fps's), 600 steps headless --timing on the RTX 3060, then the RTX 4090 — the card ratio
#      the ETA is read from (nothing else on the GPUs while it runs);
#   4. Verify 1's first half — every scope, forced, from Phase 18's first task: `verify.py --all --force --phase M0-D211`; fps and
#      top_speed (box laserax-ai, the Quadro) and the five linux-pc scopes read owed here; exit 1 is read, never a stop;
#   5. Verify 1's second half — the red-arm sweep, `verify.py --redarm --moved`.
# Progress: build/m0-v16/steps.txt (one line per finished step), milestones/m0/logs/M0-V16-srv.server.log (all output),
# build/m0-v16/run.done when it ends, whatever ended it. Restart from a step: START=<n> bash milestones/m0/tasks/M0-V16.server_run.sh
# Stop: Ctrl-C in the tmux pane, or `tmux send-keys -t m0v16 C-c` — never kill -9 (M0-TH-adopt-b: TERM/INT stop the GPU groups).
# Restarted on the RTX 4090 (the lead, 2026-12-07 10:1x: «restart it on the 4090, and make sure we dont have so strict policies about
# which gpu can run what, the game needs to work, well optimize later.»): ADAPTER and TASK are parameters — the 3060 attempt
# (task M0-V16-srv, 10:02:54–10:13, stopped by Ctrl-C in step 4) is abandoned; the 4090 run is
#   ADAPTER="RTX 4090" TASK=M0-V16-4090 START=4 bash milestones/m0/tasks/M0-V16.server_run.sh
# (START=4: the build and the probes done in the 3060 attempt; its output folder and log follow TASK.)
cd ~/workspace/sandbox_reactions || exit 1
ADAPTER=${ADAPTER:-RTX 4090}
export SR_TEST_ADAPTER="$ADAPTER"
TASK=${TASK:-M0-V16-4090}
OUT=build/$(echo "$TASK" | tr "A-Z" "a-z")
LOG=milestones/m0/logs/$TASK.server.log
DUMP="$HOME/.cache/sandbox-reactions/dumps/m0-t112_sun_mid_ms_s68417.bin"
START=${START:-1}
mkdir -p "$OUT"
stamp() { echo "=== $1 · $(date '+%Y-%m-%dT%H:%M:%S%z')"; }
step() {
  local n=$1 name=$2; shift 2
  if [ "$n" -lt "$START" ]; then stamp "step $n $name skipped (START=$START)"; return 0; fi
  stamp "step $n $name start"
  local t0=$(date +%s)
  "$@"; local rc=$?
  stamp "step $n $name end exit=$rc ($(( $(date +%s) - t0 )) s)"
  echo "$n $name exit=$rc $(( $(date +%s) - t0 ))s $(date '+%Y-%m-%dT%H:%M:%S%z')" >> "$OUT/steps.txt"
  return $rc
}
probe() {
  build/target/release/sandbox-reactions headless --scene preset:sun --load-dump "$DUMP" --steps 600 --timing \
    --out "$OUT/probe_$2" --adapter "$1"
}
main() {
  stamp "M0-V16 server run start on $(hostname) (START=$START, SR_TEST_ADAPTER=$SR_TEST_ADAPTER, task $TASK)"
  nvidia-smi --query-gpu=index,name,utilization.gpu,memory.used --format=csv,noheader
  sha256sum assets/calibration.json crates/sr-engine/shaders/hydro.wgsl "$DUMP"
  source tests/cargo.sh || { stamp "tests/cargo.sh FAILED"; return 1; }
  step 1 build cargo build --release --locked -p sr-app || return 1
  step 2 probe_3060 probe "RTX 3060" 3060
  step 3 probe_4090 probe "RTX 4090" 4090
  step 4 verify_all python3 tools/pb/verify.py --all --force --phase M0-D211 --task "$TASK"
  step 5 redarm_moved python3 tools/pb/verify.py --redarm --moved --task "$TASK"
  stamp "M0-V16 server run end"
}
main 2>&1 | tee -a "$LOG"
date '+%Y-%m-%dT%H:%M:%S%z' > "$OUT/run.done"
