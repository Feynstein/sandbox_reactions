#!/usr/bin/env bash
# bash milestones/m1/tasks/M1-TV1_probe/cap.sh <name>: one capture script on the RTX 5090 in a private Xvfb.
cd "$(dirname "${BASH_SOURCE[0]}")/../../../.." || exit 1
name="$1"; out="build/m1-tv1/$name"; mkdir -p "$out"
timeout 1500 xvfb-run -a -s "-screen 0 1920x1080x24" env -u WAYLAND_DISPLAY -u XDG_SESSION_TYPE \
  build/target/release/sandbox-reactions --adapter "RTX 5090" --capture "milestones/m1/tasks/M1-TV1_probe/$name.json" --out "$out"
echo "rc=$?"
