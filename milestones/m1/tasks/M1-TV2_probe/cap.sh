#!/usr/bin/env bash
# bash milestones/m1/tasks/M1-TV2_probe/cap.sh <name> [<width> <height>]: one capture script on the RTX 5090 in a private
# Xvfb. With a size, the window is resized (xdotool, no window manager) as soon as it exists. BIN names another binary.
cd "$(dirname "${BASH_SOURCE[0]}")/../../../.." || exit 1
name="$1"; w="${2:-}"; h="${3:-}"; out="build/m1-tv2/$name${w:+-${w}x$h}"; mkdir -p "$out"
export name w h out
timeout 1500 xvfb-run -a -s "-screen 0 1920x1080x24" env -u WAYLAND_DISPLAY -u XDG_SESSION_TYPE bash -c '
  "${BIN:-build/target/release/sandbox-reactions}" --adapter "RTX 5090" --capture "milestones/m1/tasks/M1-TV2_probe/$name.json" --out "$out" &
  app=$!
  if [ -n "$w" ]; then
    id=$(timeout 60 xdotool search --sync --name "Sandbox Reactions" | head -1)
    xdotool windowsize "$id" "$w" "$h"
  fi
  wait "$app"'
echo "rc=$?"
