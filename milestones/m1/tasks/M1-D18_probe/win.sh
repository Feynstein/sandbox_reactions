#!/usr/bin/env bash
# BIN=<binary> OUT=<folder> win.sh <tag> <preset> <dump|-> <first step> <steps> <until|chunk> [extra args]
# One window on the RTX 5090, run from the repo root. <first step> is the `done` of the dump's observers file, not always the number in its name.
# `until`: frames of 16 steps, as the tests; `chunk`: 256. The timers (OUT/<tag>.jsonl, read by split.py) need a binary built with probe.patch.
: "${BIN:?the binary}" "${OUT:?the output folder}"
tag=$1 preset=$2 dump=$3 first=$4 steps=$5 mode=$6; shift 6
a=(headless --scene "preset:$preset" --adapter "RTX 5090" --out "$OUT/$tag")
[ "$dump" != - ] && a+=(--load-dump "$dump" --continue)
if [ "$mode" = until ]; then a+=(--until sim_time:1000000 --max-steps $((first+steps))); export SR_PROBE_HOOK=1; else a+=(--steps $((first+steps))); fi
[ -e "$OUT/$tag" ] && { echo "$OUT/$tag exists: pick another tag"; exit 1; }
t=$(date +%s.%N)
SR_PROBE="$OUT/$tag.jsonl" SR_PROBE_EVERY="${EVERY:-250}" "$BIN" "${a[@]}" "$@" > "$OUT/$tag.txt" 2>&1; rc=$?
echo "$tag rc=$rc $(echo "$(date +%s.%N) - $t" | bc) s | $(tail -n 1 "$OUT/$tag.txt" | cut -c1-160)"
