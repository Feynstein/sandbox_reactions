#!/usr/bin/env bash
# three_lives.sh - M1-T6: plays the presets in the box's headless Chrome, one after the other, with web/life.mjs, and samples
# the memory beside each life. Starts the `web` service and stops it on the way out.
#   bash milestones/m1/tasks/M1-T6_probe/three_lives.sh [minutes per life, 360] [preset..., sun massive giant]
# Writes milestones/m1/logs/M1-T6.<preset>.life.log and M1-T6.<preset>.mem.log (both rewritten by each run). A mem line is
# Chrome's whole process tree (RSS, and PSS where the kernel lets it be read) and each card's used memory; the line at
# t=0, before Chrome starts, is the cards' own base. GO only when every life read an ending.
set -u
cd "$(dirname "$0")/../../../.." || exit 2
minutes=${1:-360}
[ $# -gt 0 ] && shift
presets=("$@")
[ ${#presets[@]} -eq 0 ] && presets=(sun massive giant)

sample() { # $1 = node's pid, $2 = seconds since the life began
  local tree="" add="$1" rss=0 pss=0 n=0 unread=0 p v
  while [ -n "$add" ]; do
    add=$(ps -o pid= --ppid "$(echo $add | tr ' ' ,)" | tr -d ' ' | tr '\n' ' ')
    tree="$tree $add"
  done
  for p in $tree; do
    v=$(ps -o rss= -p "$p" | tr -d ' ')
    [ -n "$v" ] || continue
    rss=$((rss + v)); n=$((n + 1))
    v=$(awk '/^Pss:/ {print $2}' "/proc/$p/smaps_rollup" 2>/dev/null)
    if [ -n "$v" ]; then pss=$((pss + v)); else unread=$((unread + 1)); fi
  done
  echo "mem t=$2 procs=$n rss_mib=$((rss / 1024)) pss_mib=$((pss / 1024)) pss_unread=$unread $(cards)"
}
cards() {
  nvidia-smi --query-gpu=name,memory.used --format=csv,noheader,nounits |
    awk -F', ' '{gsub(/NVIDIA |GeForce /, "", $1); gsub(/ /, "_", $1); printf "%s_mib=%s ", $1, $2}'
}

start=$(python3 tools/pb/launch.py start web --task M1-T6) || { echo "$start"; echo "=== NO-GO: the web service did not start ==="; exit 1; }
echo "$start"
port=$(echo "$start" | grep -oE '(port[= :]+|127\.0\.0\.1:)478[0-9]{2}' | grep -oE '478[0-9]{2}' | head -1)
port=${port:-47840}
life=""
trap '[ -n "$life" ] && kill "$life" 2>/dev/null; python3 tools/pb/launch.py stop web --task M1-T6' EXIT

failed=0
for preset in "${presets[@]}"; do
  mem=milestones/m1/logs/M1-T6.$preset.mem.log
  echo "mem t=0 before-chrome $(cards)" > "$mem"
  node web/life.mjs --preset "$preset" --minutes "$minutes" --base "http://127.0.0.1:$port" \
    --log "milestones/m1/logs/M1-T6.$preset.life.log" &
  life=$!
  t0=$SECONDS
  while kill -0 "$life" 2>/dev/null; do
    sleep 10
    kill -0 "$life" 2>/dev/null && sample "$life" $((SECONDS - t0)) >> "$mem"
  done
  wait "$life" || failed=$((failed + 1))
  life=""
done
echo "lives=${#presets[@]} without_ending=$failed"
if [ "$failed" -eq 0 ]; then echo "=== GO ==="; else echo "=== NO-GO: $failed of ${#presets[@]} lives read no ending ==="; exit 1; fi
