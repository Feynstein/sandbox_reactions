#!/bin/bash
# timing.sh <card> — R25's How: 200 steps, --timing, 3 runs of each build taken in turn, step_ms_mean.
SC=/tmp/claude-1000/s/927219320334/scratchpad; R=/home/ybelanger/private/sandbox_reactions; card="$1"
idx=$([[ $card == *5090* ]] && echo 0 || echo 1)
for i in 1 2 3; do for st in giant sun; do
  if [ $st = giant ]; then dump=$R/build/d276/giant2/dumps/s_8700.bin; preset=preset:giant; sink=399.56,399.56,6881; else dump=$R/build/m0-t124/life/dumps/s_68417.bin; preset=preset:sun; sink=0,0,0; fi
  for v in base alpha const; do
    bin=$SC/target/release/sandbox-reactions; unset SR_VISC SR_SINK
    [ $v = base ] && bin=$R/build/target/release/sandbox-reactions
    [ $v = alpha ] && export SR_VISC=alpha:0.1 SR_SINK=$sink
    [ $v = const ] && export SR_VISC=const:5 SR_SINK=$sink
    load=$(nvidia-smi --query-gpu=utilization.gpu --format=csv,noheader,nounits -i $idx)
    out=$SC/runs/tm_${idx}_${st}_${v}_$i; rm -rf $out
    (cd $SC/scratch_M1-R1a && $bin headless --scene $preset --load-dump $dump --steps 200 --timing --adapter "$card" --out $out >/dev/null 2>&1)
    python3 -c "
import json;s=json.load(open('$out/summary.json'))['timing']
p=s['per_pass_ms']
print('$card | $st | $v | run $i | load ${load}%% | step %.3f ms | P4 %.3f | P5 %.3f | %s' % (s['step_ms_mean'], p.get('P4 hydro',0), p.get('P5 heat',0), s['source']))"
  done
done; done
