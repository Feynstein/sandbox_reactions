#!/usr/bin/env bash
# r25.sh — R25's two step limits (m1_rules.md § R25) on both cards: the binary kept before Phase 2 (build/r25/base)
# against the tree's, on the Giant with its black hole (+10 %) and on the Sun-like mid-life (+2 %).
#   bash r25.sh                                          4 lines `r25 | card | world | base ms | new ms | ±% | verdict`
#   bash r25.sh --card <5090|4000>                       one card's 2 lines, to take a NOT QUIET card again
#   bash r25.sh --judge <giant|sun> <base ms> <new ms>   the verdict alone, OK or OVER
# NOT QUIET: the base's runs, the first set aside, differ by more than 1 % — take the reading again, it says nothing.
# The Quadro heats through the Giant's runs, each slower than the last: it first runs that dump unread, `warm` lines,
# until two runs in a row agree within 0.3 % (at most 12) — the lead, 2026-12-27: «Warm the card first (Recommended)».
# Exit 0 once every line was read, whatever its verdict; non-zero when one could not be.
set -u
R="$(cd "$(dirname "${BASH_SOURCE[0]}")/../../../.." && pwd)"

judge() { # <giant|sun> <base ms> <new ms>
  awk -v w="$1" -v b="$2" -v n="$3" 'BEGIN { limit = w == "giant" ? 10 : 2; print ((n - b) * 100 > limit * b ? "OVER" : "OK") }'
}

if [ "${1:-}" = --judge ]; then
  num='^[0-9]+([.][0-9]+)?$'
  [[ $# = 4 && $2 =~ ^(giant|sun)$ && $3 =~ $num && $4 =~ $num && $3 =~ [1-9] ]] \
    || { echo "usage: r25.sh --judge <giant|sun> <base ms> <new ms>" >&2; exit 2; }
  judge "$2" "$3" "$4"; exit 0
fi
cards=("RTX 5090" "Quadro RTX 4000")
case "$# ${1:-} ${2:-}" in
  "0  ") ;;
  "2 --card 5090") cards=("RTX 5090") ;;
  "2 --card 4000") cards=("Quadro RTX 4000") ;;
  *) echo "usage: r25.sh [--card <5090|4000> | --judge <giant|sun> <base ms> <new ms>]" >&2; exit 2 ;;
esac

cd "$R" || exit 1
base=build/r25/base new=build/target/release/sandbox-reactions
[ -x "$base" ] || { echo "r25: no kept binary at $base" >&2; exit 1; }
. tests/cargo.sh
sr_cargo_run r25 build --release --locked -p sr-app >&2 || exit 1
tmp="build/r25/run.$$"
mkdir -p "$tmp" || exit 1
trap 'kill $(jobs -p) 2>/dev/null; rm -rf "$tmp"' EXIT

one() { # <binary> <giant|sun> <card>: one run of R25's How; prints "<step_ms_mean> <timing source>"
  local dump=build/m0-t124/life/dumps/s_68417.bin
  [ "$2" = giant ] && dump=build/d276/giant2/dumps/s_8700.bin
  rm -rf "$out"
  "$1" headless --scene "preset:$2" --load-dump "$dump" --steps 200 --timing --adapter "$3" --out "$out" >"$out.log" 2>&1 \
    || { tail -n 5 "$out.log" >&2; return 1; }
  python3 -I -c '
import json, sys
s = json.load(open(sys.argv[1]))
name = s["adapter"]["name"]
if sys.argv[2].lower() not in name.lower():
    sys.exit("r25: asked for %s, ran on %s" % (sys.argv[2], name))
print(s["timing"]["step_ms_mean"], s["timing"]["source"])
' "$out/summary.json" "$3"
}

median() { printf '%s\n' "$@" | sort -g | sed -n 2p; }

read_card() { # <card>: its two lines, each run's value above them
  local card=$1 world i side bin got ms source bm nm verdict b n
  local out="$tmp/${card// /_}" # one() reads it: a folder of its own for each card
  if [[ $card == Quadro* ]]; then
    local prev=0 settled=no
    for i in {1..12}; do
      got="$(one "$base" giant "$card")" || { echo "r25: warm-up run $i on $card failed" >&2; return 1; }
      read -r ms source <<<"$got"
      echo "warm | $card | giant | base | $i | $ms ms | $source"
      awk -v a="$prev" -v b="$ms" 'BEGIN { d = b > a ? b - a : a - b; exit !(a > 0 && d * 1000 <= 3 * a) }' \
        && { settled=yes; break; }
      prev=$ms
    done
    [ $settled = yes ] || echo "warm | $card | not settled after 12 runs: read as it is"
  fi
  for world in giant sun; do
    b=() n=()
    for i in 1 2 3; do
      for side in base new; do
        bin=$base; [ $side = new ] && bin=$new
        got="$(one "$bin" $world "$card")" || { echo "r25: run $i of $side, $world on $card, failed" >&2; return 1; }
        read -r ms source <<<"$got"
        echo "run | $card | $world | $side | $i | $ms ms | $source"
        if [ $side = base ]; then b+=("$ms"); else n+=("$ms"); fi
      done
    done
    bm="$(median "${b[@]}")" nm="$(median "${n[@]}")"
    verdict="$(judge $world "$bm" "$nm")"
    awk -v x="${b[1]}" -v y="${b[2]}" 'BEGIN { lo = x < y ? x : y; hi = x < y ? y : x; exit !((hi - lo) * 100 > lo) }' \
      && verdict="NOT QUIET"
    awk -v c="$card" -v w="$world" -v b="$bm" -v n="$nm" -v v="$verdict" \
      'BEGIN { printf "r25 | %s | %s | base %.3f | new %.3f | %+.2f%% | %s\n", c, w, b, n, (n - b) * 100 / b, v }'
  done
}

echo "r25: base $(cat "$base.txt"), new $(git --no-optional-locks rev-parse HEAD) and the tree's edits"
# The two cards are read at the same time; each card's own runs stay one at a time, the two builds in turn.
pids=()
for card in "${cards[@]}"; do
  read_card "$card" >"$tmp/${card// /_}.txt" & pids+=($!)
done
rc=0
for pid in "${pids[@]}"; do wait "$pid" || rc=1; done
for card in "${cards[@]}"; do cat "$tmp/${card// /_}.txt"; done
exit $rc
