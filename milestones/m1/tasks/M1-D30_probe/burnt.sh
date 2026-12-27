#!/usr/bin/env bash
# M1-D30: burnt.sh <scratch copy> <a_h_burn> — the hydrogen burnt by step 3,000 (the straight run's ledger), then stops.
# Edits the copy's sunburn.rs alone (a print and a panic after the first run) and drives it through sweep.py.
[ -e "$1/.git" ] && { echo "a scratch copy only"; exit 1; }
t="$1/crates/sr-engine/tests/gpu/sunburn.rs"
grep -q "SR-SUNBURN BURNT" "$t" || sed -i 's|^        let start_mass = num(&first.*|&\n        let e = \|at: \&str, k: \&str\| num(\&first, \&["ledger", at, "energy", k]);\n        panic!("\\nSR-SUNBURN BURNT by step 3000: nuclear_released {:.0} -> {:.0}, radiated {:.0}, mass {start_mass:.2}, H burnt / mass {:.5}", e("start", "nuclear_released"), e("end", "nuclear_released"), e("end", "radiated"), (e("end", "nuclear_released") - e("start", "nuclear_released")) / 8700.0 / start_mass);|' "$t"
python3 "$(dirname "$0")/sweep.py" "$1" "$2"
