#!/usr/bin/env bash
# run2nd.sh "<card>" <name> <rung> <what> [ENV=V ...] — one probe run, 300 frames
S=/tmp/claude-1000/s/363407565979/scratchpad; R=/home/ybelanger/private/sandbox_reactions; O=$S/r3/p2; mkdir -p $O
card=$1; name=$2; rung=$3; what=$4; shift 4
case $what in
  empty) args=(--scene $S/r3/empty.json) ;;
  sun)   args=(--scene preset:sun --load-dump $R/build/m0-t124/life/dumps/s_68417.bin) ;;
  giant) args=(--scene preset:giant --load-dump $R/build/d276/giant2/dumps/s_8700.bin) ;;
  sunfar) args=(--scene preset:sun --load-dump /tmp/claude-1000/s/363407565979/scratchpad/r3/pp-RTX-sunfar/dumps/s_68617.bin) ;;
esac
cd $S/scratch_M1-R3 || exit 1
sleep 3; load="$(nvidia-smi --query-gpu=name,utilization.gpu,memory.used --format=csv,noheader | grep "$card")"
env "$@" timeout 300 $S/target_r3/release/sandbox-reactions bench "${args[@]}" --rung $rung --frames ${FRAMES:-300} --slowdown off --adapter "$card" --out $O/$name > $O/$name.out 2> $O/$name.probe
echo "$name rc=$? load=[$load] apps=$(nvidia-smi --query-compute-apps=name --format=csv,noheader | wc -l)"
