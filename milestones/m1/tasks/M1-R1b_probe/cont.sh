#!/bin/bash
# cont.sh <beta> — go on from the last dump of the cut run (--continue restores the observers); cut at 9 min 40 s.
SC=/tmp/claude-1000/s/332335697205/scratchpad; cd $SC/scratch_R1b
last=$(eval ls "$SC/runs/b$1{,_c*}/dumps/s_*.bin" 2>/dev/null | sed "s#.*/s_##;s#\.bin##" | sort -n | tail -1)
src=$(eval ls "$SC/runs/b$1{,_c*}/dumps/s_$last.bin" 2>/dev/null | head -1)
n=$(ls -d $SC/runs/b$1_c* 2>/dev/null | wc -l)
out=$SC/runs/b$1_c$n
t0=$(date +%s)
timeout 580 $SC/target/release/sandbox-reactions headless --scene preset:giant --load-dump $src --continue --max-steps 60000 \
  --until ending --dump-every 1000 --adapter "NVIDIA GeForce RTX 5090" --out $out > $out.txt 2>&1
echo "beta $1 from s_$last exit $? wall $(( $(date +%s) - t0 )) s · $(tail -1 $out.txt)"
