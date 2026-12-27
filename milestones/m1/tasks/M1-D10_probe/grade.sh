#!/usr/bin/env bash
# M1-D10 Verify 1's two bounds, read from a three_lives.sh run: bash grade.sh <mem.log> <life.log>
#   memory: the last rss_mib at most 100 above the one at t~60 · rate: steps/s over the last 120 s at least 0.9 of the 120 s before them (the
#   lead's change of 2026-12-23; the first bound, 0.8 of those from 60 s to 180 s, is printed and not graded: a step's own cost rises with the star)
#   and the memory's slope over the second half (MiB a minute), so a fall that only moved past the run shows
set -eu
awk '/^mem t=[0-9]/ && /rss_mib/ { split($2,a,"="); for(i=1;i<=NF;i++) if($i ~ /^rss_mib=/){split($i,b,"="); t[++n]=a[2]; r[n]=b[2]} }
END { for(i=1;i<=n;i++) if(!k && t[i]>=60) k=i; h=0; for(i=1;i<=n;i++) if(t[i]>=t[n]/2){c++; sx+=t[i]; sy+=r[i]; sxx+=t[i]^2; sxy+=t[i]*r[i]}
 rise=r[n]-r[k]; printf "memory: %d MiB at %d s, %d MiB at %d s, rise %d (limit 100), slope over the second half %.1f MiB/min\n", r[k],t[k],r[n],t[n],rise,60*(c*sxy-sx*sy)/(c*sxx-sx^2); exit rise>100 }' "$1" || bad=1
awk '/^life / { split($3,w,"="); t[++n]=$2; s[n]=w[2] }
function at(x, i){ for(i=1;i<=n;i++) if(t[i]>=x-0.6) return i; return n }
END { a=at(60); b=at(180); c=at(t[n]-120); d=at(t[n]-240); r1=(s[b]-s[a])/(t[b]-t[a]); r2=(s[n]-s[c])/(t[n]-t[c]);
 printf "rate: %.2f steps/s from 60 s to 180 s, %.2f over the last 120 s, ratio %.2f (first bound 0.80, not graded); the 120 s before the last %.2f, ratio %.2f (limit 0.90); last step %d at %d s\n", r1,r2,r2/r1,(s[c]-s[d])/(t[c]-t[d]),r2*(t[c]-t[d])/(s[c]-s[d]),s[n],t[n]; exit (s[c]-s[d])/(t[c]-t[d])*0.9>r2 }' "$2" || bad=1
[ -z "${bad:-}" ] && echo "=== GO ===" || { echo "=== NO-GO: a bound missed ==="; exit 1; }
