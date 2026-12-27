#!/usr/bin/env bash
# sun_life.sh - M1-V1: the Sun-like's life in the browser, alone, through M1-T6_probe/three_lives.sh, at the lowest priority.
#   bash milestones/m1/tasks/M1-V1_probe/sun_life.sh [minutes at most, 1200 = 20 h]
# Starts it in tmux m1v1-lives, the box's load once a minute in tmux m1v1-lives-load, and comes back at once. A life cannot be
# resumed: a cut one starts again from step 0, its log kept as M1-T6.sun.life.cut-<date>.log. Refuses when a life is running, when
# the Sun-like already read its ending, and when web/dist is not the build M1-V1 graded.
set -u
cd "$(dirname "$0")/../../../.." || exit 2
minutes=${1:-1200}
logs=milestones/m1/logs
sun=$logs/M1-T6.sun
wasm=04f1ce70da3d488baed1ec61340ed32cac00addd8a6c9f45a7eccfa6774e2272
nogo() { echo "=== NO-GO: $1 ==="; exit 1; }

pgrep -f "node web/life.mjs --preset" >/dev/null && nogo "a life is running already: tail -3 $logs/M1-T6.*.life.log"
grep -q "^=== GO" "$sun.life.log" 2>/dev/null && nogo "the Sun-like already read its ending: tail -3 $sun.life.log"
echo "$wasm  web/dist/sandbox-reactions_bg.wasm" | sha256sum --check --status || nogo "web/dist is not the build of 2026-12-26 13:07"
for s in m1v1-lives m1v1-lives-load; do tmux has-session -t "=$s" 2>/dev/null && nogo "tmux $s is still open"; done

if [ -f "$sun.life.log" ] && ! cmp -s "$sun.life.log" "$sun.life.before-V1.log"; then
  stamp=$(date -r "$sun.life.log" +%Y%m%d-%H%M%S)
  for k in life mem; do [ -f "$sun.$k.log" ] && cp -n "$sun.$k.log" "$sun.$k.cut-$stamp.log"; done
fi
t0=$(date +%s)
tmux new-session -d -s m1v1-lives "nice -n 19 ionice -c3 bash milestones/m1/tasks/M1-T6_probe/three_lives.sh $minutes sun 2>&1 | tee $logs/M1-V1.sun_life.log"
tmux new-session -d -s m1v1-lives-load "while tmux has-session -t =m1v1-lives 2>/dev/null; do echo \"\$(date -Is) load=\$(cut -d' ' -f1-3 /proc/loadavg) | \$(tail -n1 $sun.life.log)\" >> $logs/M1-V1.lives.load.log; sleep 60; done"
for _ in $(seq 45); do sleep 1; [ "$(stat -c %Y "$sun.life.log" 2>/dev/null || echo 0)" -ge "$t0" ] && grep -q "^life " "$sun.life.log" && break; done
grep "^SR-CHROME-ADAPTER\|^life " "$sun.life.log" | tail -2
pgrep -f "node web/life.mjs --preset sun" >/dev/null || nogo "it did not stay up: $logs/M1-V1.sun_life.log"
echo "=== GO ==="
