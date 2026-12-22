#!/bin/bash
# rings.sh <name> <r0> <r1> <sigma> <c> <until t> [SR_VISC] — one ring run in the 256 world round the young hole.
P=/tmp/claude-1000/s/927219320334/scratchpad/probe; SC=/tmp/claude-1000/s/927219320334/scratchpad
R=/home/ybelanger/private/sandbox_reactions
cd $SC/runs
python3 $P/make.py ring $R/build/d276/giant2/dumps/s_8700.bin ring_$1.bin 256 $2 $3 $4 $5
[ -n "$7" ] && export SR_VISC="$7" SR_SINK="128,128,6881"
(cd $SC/scratch_M1-R1a && $SC/target/release/sandbox-reactions headless --scene $P/scene256.json --load-dump $SC/runs/ring_$1.bin --until sim_time:$6 --max-steps 400000 --dump-every ${DUMP:-500} --adapter "${CARD:-RTX 5090}" --out $SC/runs/r_$1 2>&1 | grep -E "DONE|ERROR|WARN" | head -3)
