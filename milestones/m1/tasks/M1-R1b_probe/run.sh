#!/bin/bash
# run.sh <beta> — one Giant life from the spun birth, to its ending or 60,000 steps, cut at 10 min.
SC=/tmp/claude-1000/s/332335697205/scratchpad; cd $SC/scratch_R1b
t0=$(date +%s)
timeout 595 $SC/target/release/sandbox-reactions headless --scene preset:giant --load-dump $SC/runs/start_$1.bin --max-steps 60000 \
  --until ending --dump-every 1000 --adapter "NVIDIA GeForce RTX 5090" --out $SC/runs/b$1 > $SC/runs/b$1.txt 2>&1
echo "beta $1 exit $? wall $(( $(date +%s) - t0 )) s · $(tail -1 $SC/runs/b$1.txt)"
