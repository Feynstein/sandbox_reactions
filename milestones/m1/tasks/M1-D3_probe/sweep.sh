#!/bin/bash
# M1-D3: sweep.sh <steps> "<opts>" ... — every option set on each start, side by side (one thread each)
cd /home/ybelanger/private/sandbox_reactions; n=$1; shift; mkdir -p build/m1-d3/lean; rm -f build/m1-d3/lean/*
for d in ${STARTS:-m1-d2/on/dumps/s_25500 m1-d2/on/dumps/s_26150 m1-d2/on/dumps/s_26450 m1-d2/late/dumps/s_26700 m1-d1/after/dumps/s_22100}; do for o in "$@"; do
  build/m1-d3/target/release/m1-d3-probe lean=1 dump=build/$d.bin crop=335,336,128 steps=$n $o > "build/m1-d3/lean/$(basename $d)_${o// /_}.txt" 2>&1 & done; done; wait
{ echo "[$(date -Iseconds)] sweep $n steps: $*"; grep -h -E "LEAN|NOISE|^  \(|panic" build/m1-d3/lean/*.txt; } | tee -a milestones/m1/logs/M1-D3.log
