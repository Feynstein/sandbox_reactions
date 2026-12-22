#!/usr/bin/env bash
# The boot scope's runner (G-BOOT, m0_contrat.md §5.4): bash tests/smoke.sh <service> — `sr_build_app` (tests/cargo.sh)
# leaves the release binary in THIS tree's own build/target (in a red-arm scratch copy it builds through the shared
# redarm-target and copies the binary in: the arm launches its own copy, §6.5, M0-TR1a), then `launch.py smoke <service>`. For `headless-boot` it
# also runs the same command once into a throwaway folder, checks summary.json against §2.12.2 and prints the file it
# checked, verbatim, into its own output (the folder goes at exit, launch.py removes its own --out), so the scope's log
# keeps the text a V reads. `window` is the desktop scope's case (G-DESK, M0-T5): the box's route —
# `game-xvfb` (the private Xvfb, lavapipe) on linux-pc, `game-offscreen` on win-laptop (R15; contract §6.6) — whose
# /status must read "ready". `race` is its third (M0-D51): the port lock's hand-over, raced on purpose. `port-taken` its fourth
# (M0-D99): 47811 held, the game serves /status on the next free port and prints it. Ends in `=== GO ===` or
# `=== NO-GO: <reason> ===`. `world` is its fifth (M0-T84): the frame loop in the window — tests/capture/world.json on the same
# route, the world drawn in the window's centre (§1.11).
source "$(dirname "${BASH_SOURCE[0]}")/cargo.sh"
service="${1:-}"
[ -n "$service" ] || { echo "=== NO-GO: usage: bash tests/smoke.sh <service> ==="; exit 1; }
case "$(uname -s)" in
  MINGW* | MSYS* | CYGWIN*) PY="py -3.12"; exe=".exe"; window="game-offscreen" ;;
  *) PY="python3"; exe=""; window="game-xvfb" ;;
esac
[ "$service" = "window" ] && service="$window"
launcher=0; [ "$service" = "launcher" ] && { launcher=1; service="$window"; }
race=0; [ "$service" = "race" ] && { race=1; service="$window"; }
taken=0; [ "$service" = "port-taken" ] && { taken=1; service="$window"; }
world=0; [ "$service" = "world" ] && { world=1; service="$window"; }
cd "$_sr_root" || exit 1
start=$SECONDS
sr_build_app "$exe" || { echo "=== NO-GO: cargo build --release -p sr-app failed ==="; exit 1; }
built=$((SECONDS - start))

if [ $world -eq 1 ]; then
  # `world` (M0-T84, G-DESK): the frame loop in the window. tests/capture/world.json on the box's window route — a new world
  # (empty: every pixel of the world's area is bg.space #05070D, which also proves the cell image is not drawn twice
  # sRGB-encoded), then the Sun-like preset dropped and 200 steps through the real loop. Pass: exit 0; `empty`'s window centre
  # and its world's corners are bg.space exactly; `running`'s centre is not; its status line's steps per frame > 0. The fps
  # at ×1 is printed. No port, no lock: the capture serves no /status.
  case "$(uname -s)" in
    MINGW* | MSYS* | CYGWIN*) route=(--offscreen-window); runner=() ;;
    *) route=(--adapter llvmpipe)
       runner=(xvfb-run -a -s "-screen 0 1920x1080x24" env -u WAYLAND_DISPLAY -u XDG_SESSION_TYPE) ;;
  esac
  dir="$(mktemp -d)"; trap 'rm -rf "$dir"' EXIT
  out="$("${runner[@]}" "build/target/release/sandbox-reactions$exe" "${route[@]}" --capture tests/capture/world.json --out "$dir" 2>&1)"; rc=$?
  echo "$out" | grep -v '^$' | tail -n 8
  [ $rc -eq 0 ] || { echo "=== NO-GO: the capture run exited $rc, expected 0 ==="; exit 1; }
  echo "$out" | grep -q '^SR-CAPTURE DONE 3 ' || { echo "=== NO-GO: no 'SR-CAPTURE DONE 3' line ==="; exit 1; }
  printf '%s\n' "$out" > "$dir/stdout.txt"
  # The default world (§2.8): the one constant the app starts on, read, never written here (M0-D209).
  world="$(sed -n 's/^pub const DEFAULT_WORLD: \[u32; 2\] = \[\([0-9]*\), \([0-9]*\)\];.*/\1 \2/p' crates/sr-physics/src/calibration.rs)"
  [ -n "$world" ] || { echo "=== NO-GO: no DEFAULT_WORLD in crates/sr-physics/src/calibration.rs ==="; exit 1; }
  $PY -I - "$dir" $world <<'PY' || { echo "=== NO-GO: the world is not in the window ==="; exit 1; }
import re, struct, sys, zlib
d, W, H = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])  # the default world's cells (§2.8, sr_physics::calibration::DEFAULT_WORLD)
BG = (0x05, 0x07, 0x0D)
TOP, BAR = 44, 24                  # the top bar's and the status bar's heights (§4.2)
BELOW = 8 + 44 + 20                 # under the world (§4.2 [M0-R12], M0-T128): the gap, the legend strip and the hint's line
LEFT, RIGHT = 220, 300             # the panels' widths (§4.2): the world is centred between them (M0-T92: the right one)
def read(name):
    raw = open(f"{d}/{name}.png", "rb").read(); pos, idat, ihdr = 8, b"", None
    while pos < len(raw):
        n, kind = struct.unpack(">I4s", raw[pos:pos + 8]); body = raw[pos + 8:pos + 8 + n]
        if kind == b"IHDR": ihdr = struct.unpack(">IIBBBBB", body)
        if kind == b"IDAT": idat += body
        pos += 12 + n
    w, h, depth, ctype = ihdr[:4]
    if (depth, ctype) != (8, 2): sys.exit(f"{name}.png: expected 8-bit RGB, got depth {depth} type {ctype}")
    data, stride, rows, prev, i = zlib.decompress(idat), w * 3, [], bytearray(w * 3), 0
    for _ in range(h):
        f = data[i]; line = bytearray(data[i + 1:i + 1 + stride]); i += 1 + stride
        for x in range(stride):
            a = line[x - 3] if x >= 3 else 0; b = prev[x]; c = prev[x - 3] if x >= 3 else 0
            if f == 1: line[x] = (line[x] + a) & 255
            elif f == 2: line[x] = (line[x] + b) & 255
            elif f == 3: line[x] = (line[x] + (a + b) // 2) & 255
            elif f == 4:
                p = a + b - c; pa, pb, pc = abs(p - a), abs(p - b), abs(p - c)
                line[x] = (line[x] + (a if pa <= pb and pa <= pc else b if pb <= pc else c)) & 255
        rows.append(line); prev = line
    return w, h, lambda x, y: tuple(rows[y][3 * x:3 * x + 3])
w, h, empty = read("empty")
_, _, running = read("running")
left, right = round(LEFT * w / 1760), round(RIGHT * w / 1760)
s = max(1, min((w - left - right) // W, (h - TOP - BAR - BELOW) // H))   # the integer scale (§1.11) over the centre's room
x0, y0 = left + (w - left - right - W * s) // 2, TOP + (h - TOP - BAR - BELOW - H * s) // 2   # the world, legend and hint centred as one block
cx, cy = left + (w - left - right) // 2, TOP + (h - TOP - BAR) // 2
for name, (x, y) in {"centre": (cx, cy), "top-left cell": (x0, y0), "bottom-right cell": (x0 + W * s - 1, y0 + H * s - 1)}.items():
    if empty(x, y) != BG:
        sys.exit(f"empty world, {name} ({x}, {y}): {empty(x, y)}, expected bg.space {BG}")
if running(cx, cy) == BG:
    sys.exit(f"running world: the centre ({cx}, {cy}) is bg.space: the star is not drawn")
text = open(f"{d}/stdout.txt", encoding="utf-8").read()
m = re.search(r"^SR-CAPTURE-STATUS running .* · (\d+) fps · (\d+) steps? per frame · (\d+) × (\d+) cells$", text, re.M)
if not m: sys.exit("no `SR-CAPTURE-STATUS running` line in status.line's shape")
fps, steps, cw, ch = map(int, m.groups())
if steps < 1: sys.exit(f"status.line reads {steps} steps per frame, expected > 0")
if (cw, ch) != (W, H): sys.exit(f"status.line reads {cw} × {ch} cells, expected {W} × {H}")
print(f"world drawn at s = {s} ({w}x{h}); centre {running(cx, cy)}; {steps} steps per frame; {fps} fps at x1 (the box's window route)")
PY
  echo "world $service: built in $built s, the empty world on bg.space, the star drawn, steps per frame > 0"
  echo "=== GO ==="
  exit 0
fi

# The desktop scope's cases run in parallel yet share launch.json's port 47811 and one pid file (M0-T6): take a lock keyed
# on the port, outside any tree, so two cases (or a clean arm and a plant's) boot one at a time. flock, else a mkdir lock
# broken when its holder is gone (Git Bash has no flock).
lock="${TMPDIR:-/tmp}/sr-boot-47811.lock"
_sr_unlock() { rm -rf "${dir:-}"; rm -rf "$lock.d" 2>/dev/null; }
_sr_lock() {
  if command -v flock >/dev/null 2>&1; then
    exec 8>"$lock" && flock 8
  else
    until mkdir "$lock.d" 2>/dev/null; do
      holder="$(cat "$lock.d/pid" 2>/dev/null)"
      [ -n "$holder" ] && ! kill -0 "$holder" 2>/dev/null && rm -rf "$lock.d"
      sleep 1
    done
    echo $$ > "$lock.d/pid"
  fi
}
# A case hands a port's lock on only once the port can be bound again (M0-D51): launch.py's « stopped » comes first — on
# win-laptop the stopped game's socket still took connections 2 ms – 3 s after it, its pid already gone
# (logs/M0-D51.holder.log) — and the next case's start read « port 47811 held by a process we did not start ». A bind,
# as the game binds (SO_REUSEADDR on POSIX, as Rust's std; none on Windows), never a connect: a listener whose backlog is
# full refuses connections yet still holds the port (M0-D51: the game's own bind then failed, os error 10048).
# Bounded: 30 s, then the case says so.
_sr_port_closed() {
  $PY -I - "$1" <<'PY'
import os, socket, sys, time
port, end = int(sys.argv[1]), time.monotonic() + 30
while time.monotonic() < end:
    with socket.socket() as s:
        if os.name != "nt":
            s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        try:
            s.bind(("127.0.0.1", port))
            sys.exit(0)
        except OSError:
            pass
    time.sleep(0.05)
sys.exit(1)
PY
}
_sr_release() { [ "$service" = "headless-boot" ] || _sr_port_closed 47811; _sr_unlock; }

_sr_lock; trap _sr_release EXIT

if [ $race -eq 1 ]; then
  # `race` (M0-D51): the hand-over raced on purpose, under the lock throughout so no other case slips in between. A
  # listener launch.py did not start holds 47811 for 10 s — the stopped game's socket, the measured gap made long and
  # certain; the case waits for the port as every case's hand-over does, then starts the window route straight behind
  # it, which must reach ready.
  up="build/.sr-race-$$.up"; rm -f "$up"
  $PY -I - "$up" 8>&- <<'PY' &
import os, socket, sys, time
s = socket.socket()
if os.name != "nt":
    s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)  # the game's own TIME_WAITs on 47811 (Linux only)
s.bind(("127.0.0.1", 47811)); s.listen()
open(sys.argv[1], "w").close()
time.sleep(10)
PY
  lingerer=$!
  while [ ! -e "$up" ] && kill -0 $lingerer 2>/dev/null; do sleep 0.1; done
  [ -e "$up" ] || { echo "=== NO-GO: the listener on 47811 never came up (the port taken?) ==="; exit 1; }
  rm -f "$up"
  _sr_port_closed 47811; held=$?
  out="$($PY tools/pb/launch.py start "$service" --task "${PB_TASK:-boot}-race" 2>&1)"; rc=$?
  $PY tools/pb/launch.py stop "$service" --task "${PB_TASK:-boot}-race" >/dev/null 2>&1
  echo "$out" | grep -v '^=== '
  wait $lingerer
  [ $held -eq 0 ] || { echo "=== NO-GO: the listener's port 47811 still bound 30 s on ==="; exit 1; }
  [ $rc -eq 0 ] || { echo "=== NO-GO: $service, started straight behind the hand-over, did not reach ready ==="; exit 1; }
  _sr_port_closed 47811 || { echo "=== NO-GO: port 47811 still bound 30 s after $service stopped ==="; exit 1; }
  echo "race $service: built in $built s, started straight behind a hand-over whose port outlived its holder, stopped"
  echo "=== GO ==="
  exit 0
fi

if [ $taken -eq 1 ]; then
  # `port-taken` (M0-D99, contract §0.5 [M0-D99]): a listener launch.py did not start holds 47811 throughout, under the lock;
  # the game, started straight (launch.py refuses a held port before the game runs), must print `SR-STATUS-PORT <n>`, n in
  # 47812–47830, and reach "ready" there within 90 s. The box's window route by hand: a private Xvfb and lavapipe as
  # game-xvfb on linux-pc (Wayland's variables dropped, so no window reaches the lead's desktop, R4), off-screen on win-laptop.
  up="build/.sr-taken-$$.up" log="build/.sr-taken-$$.out"; rm -f "$up" "$log"
  $PY -I - "$up" 8>&- <<'PY' &
import os, socket, sys, time
s = socket.socket()
if os.name != "nt":
    s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)  # as the game binds; a listener still refuses it the port
s.bind(("127.0.0.1", 47811)); s.listen()
open(sys.argv[1], "w").close()
time.sleep(300)
PY
  holder=$!
  while [ ! -e "$up" ] && kill -0 $holder 2>/dev/null; do sleep 0.1; done
  [ -e "$up" ] || { echo "=== NO-GO: the listener on 47811 never came up (the port taken?) ==="; exit 1; }
  rm -f "$up"
  case "$(uname -s)" in
    MINGW* | MSYS* | CYGWIN*)
      build/target/release/sandbox-reactions.exe --status-port 47811 --offscreen-window >"$log" 2>&1 8>&- &
      game=$!; _sr_game_down() { kill $game 2>/dev/null; wait $game 2>/dev/null; } ;;
    *)
      env -u WAYLAND_DISPLAY -u WAYLAND_SOCKET -u XDG_SESSION_TYPE setsid xvfb-run -a -s "-screen 0 1280x1024x24" \
        build/target/release/sandbox-reactions --status-port 47811 --adapter llvmpipe >"$log" 2>&1 8>&- &
      game=$!; _sr_game_down() { kill -TERM -- -$game 2>/dev/null; wait $game 2>/dev/null; } ;;
  esac
  trap '_sr_game_down; kill $holder 2>/dev/null; rm -f "$log"; _sr_release' EXIT
  port="$($PY -I - "$log" 2>&1 <<'PY'
import json, re, sys, time, urllib.request
end, port, last = time.monotonic() + 90, None, ""
while time.monotonic() < end:
    out = open(sys.argv[1], encoding="utf-8", errors="replace").read()
    if "SR-ERROR" in out or "panicked at" in out:
        sys.exit(f"the game failed: {out.strip().splitlines()[-1]}")
    m = re.search(r"^SR-STATUS-PORT (\d+)\s*$", out, re.M)
    port = port or (m and int(m.group(1)))
    if port:
        try:
            last = json.load(urllib.request.urlopen(f"http://127.0.0.1:{port}/status", timeout=2)).get("status", "")
            if last == "ready":
                print(port)
                sys.exit(0)
        except OSError:
            pass
    time.sleep(0.25)
sys.exit(f"no ready within 90 s (SR-STATUS-PORT {port or 'never printed'}, last status {last or 'none'})")
PY
)"; rc=$?
  _sr_game_down; kill $holder 2>/dev/null; wait $holder 2>/dev/null
  grep -v '^=== ' "$log"
  [ $rc -eq 0 ] || { echo "=== NO-GO: port-taken: $port ==="; exit 1; }
  [ "$port" -ge 47812 ] && [ "$port" -le 47830 ] || { echo "=== NO-GO: the game served on $port, outside 47812–47830 ==="; exit 1; }
  _sr_port_closed "$port" || { echo "=== NO-GO: port $port still bound 30 s after the game stopped ==="; exit 1; }
  echo "port-taken $service: built in $built s, 47811 held, ready on $port as printed, stopped"
  echo "=== GO ==="
  exit 0
fi

if [ $launcher -eq 1 ]; then
  # `launcher` is the desktop scope's second case (G-DESK, M0-T6): the double-click launcher, fed its Enter, on the box's
  # window route — starts, reaches ready, stops, and leaves nothing running (R15: start.bat on win-laptop).
  # `.\start.bat`, never bare: with NoDefaultCurrentDirectoryInExePath set (Claude Code's shell sets it), cmd skips the
  # current directory when it looks a bare name up and reads « not recognised » (M0-D15, logs/M0-D15.log).
  case "$(uname -s)" in
    MINGW* | MSYS* | CYGWIN*) run_launcher() { printf '\n' | cmd //c ".\\start.bat ${1:-$service}" 2>&1; } ;;
    *) run_launcher() { printf '\n' | bash start.sh "${1:-$service}" 2>&1; } ;;
  esac
  # launch.py's records are the box's, not the task's: a bare `launch.py stop` stops every service, a parallel scope's
  # included (M0-D28: it took the web scope's server mid-smoke). A decoy web server, started here under the web scope's
  # port lock (its lock file, flock or mkdir as tests/web/check.sh takes it), must outlive the launcher.
  # The decoy is stopped before the verdict, not in the trap alone, and its port must bind again: launch.py's records are one
  # file each start and stop rewrites, and a record a parallel writer drops leaves its server running unseen (M0-D128) — a
  # decoy that outlives its stop is a NO-GO naming its pid, and the case stops it.
  decoy_task="${PB_TASK:-launcher}-decoy" web_lock="${TMPDIR:-/tmp}/sr-web.lock" decoy=0 decoy_port="" decoy_pid=""
  _sr_decoy_down() {
    local rc=0
    if [ "$decoy" = 1 ]; then
      decoy=0
      $PY tools/pb/launch.py stop web --task "$decoy_task" >/dev/null 2>&1
      if [ -n "$decoy_port" ] && ! _sr_port_closed "$decoy_port"; then
        if [ -n "$decoy_pid" ]; then
          case "$(uname -s)" in MINGW* | MSYS* | CYGWIN*) taskkill //F //PID "$decoy_pid" >/dev/null 2>&1 ;; *) kill "$decoy_pid" 2>/dev/null ;; esac
        fi
        echo "=== NO-GO: the decoy web server on $decoy_port (pid ${decoy_pid:-unknown}) still bound 30 s after launch.py stop web - its record lost${decoy_pid:+; stopped by the case} ==="
        rc=1
      fi
    fi
    [ -f "$web_lock.d/pid" ] && [ "$(cat "$web_lock.d/pid" 2>/dev/null)" = "$$" ] && rm -rf "$web_lock.d"
    return $rc
  }
  trap '_sr_decoy_down; _sr_release' EXIT
  if command -v flock >/dev/null 2>&1; then
    exec 9>"$web_lock" && flock 9
  else
    until mkdir "$web_lock.d" 2>/dev/null; do
      holder="$(cat "$web_lock.d/pid" 2>/dev/null)"
      [ -n "$holder" ] && ! kill -0 "$holder" 2>/dev/null && rm -rf "$web_lock.d"
      sleep 1
    done
    echo $$ > "$web_lock.d/pid"
  fi
  decoy=1
  dout="$($PY tools/pb/launch.py start web --task "$decoy_task" 2>&1)" || {
    echo "$dout"
    dlog="$(echo "$dout" | sed -n 's/.*(log \(.*\))$/\1/p' | head -1)"   # in a red-arm copy the decoy's log goes with the arm
    [ -f "$dlog" ] && tail -n 20 "$dlog"
    echo "=== NO-GO: the decoy web server did not start ==="; exit 1
  }
  # the decoy takes launch.json's next free port when a foreign program holds the first (M0-D107): read the one it printed
  decoy_port="$(echo "$dout" | sed -n 's/^web: ready on port \([0-9][0-9]*\).*/\1/p' | head -1)"
  decoy_pid="$($PY tools/pb/launch.py status --task "$decoy_task" 2>&1 | sed -n 's/^web running pid \([0-9][0-9]*\) .*/\1/p' | head -1)"
  out="$(run_launcher)"; rc=$?
  echo "$out"
  left="$($PY tools/pb/launch.py status --task "${PB_TASK:-launcher}" 2>&1)"
  # whatever the verdict, never leave a game or its Xvfb behind (a red-armed plant leaves one by design)
  $PY tools/pb/launch.py stop "$service" --task "${PB_TASK:-launcher}" >/dev/null 2>&1
  [ $rc -eq 0 ] || { echo "=== NO-GO: the launcher exited $rc ==="; exit 1; }
  echo "$out" | grep -q "^$service: ready on " || { echo "=== NO-GO: the launcher never reached ready ==="; exit 1; }
  echo "$out" | grep -q "^$service: pid .* stopped" || { echo "=== NO-GO: the launcher did not stop $service ==="; exit 1; }
  echo "$left" | grep -q "^$service stopped$" || { echo "$left"; echo "=== NO-GO: a process is left running after the launcher ==="; exit 1; }
  _sr_port_closed 47811 || { echo "=== NO-GO: port 47811 still bound 30 s after the launcher stopped $service ==="; exit 1; }
  echo "$left" | grep -q "^web running " || { echo "$left"; echo "=== NO-GO: the launcher stopped a service it did not start (the decoy web server) ==="; exit 1; }
  # A start that fails is not a game running (M0-D129): the same launcher fed a service launch.json does not declare, so
  # launch.py start exits non-zero without spawning anything (a box without a display fails the same way, the launcher
  # reading only the exit status), must say the game did not start, exit non-zero, and never say it is running.
  bad="$(run_launcher no-such-service)"; brc=$?
  echo "$bad"
  [ $brc -ne 0 ] || { echo "=== NO-GO: the launcher exited 0 after a failed start ==="; exit 1; }
  echo "$bad" | grep -q "did NOT start" || { echo "=== NO-GO: the launcher never said the game did not start ==="; exit 1; }
  ! echo "$bad" | grep -q "is running" || { echo "=== NO-GO: the launcher said the game is running after a failed start ==="; exit 1; }
  _sr_decoy_down || exit 1
  echo "launcher $service: built in $built s, started, stopped, nothing left running, the decoy web server untouched, then stopped; a failed start said so"
  echo "=== GO ==="
  exit 0
fi

out="$($PY tools/pb/launch.py smoke "$service" --task "${PB_TASK:-boot}" 2>&1)"; rc=$?
echo "$out" | grep -v '^=== '
[ $rc -eq 0 ] || { echo "=== NO-GO: launch.py smoke $service did not end GO ==="; exit 1; }
[ "$service" = "headless-boot" ] || _sr_port_closed 47811 \
  || { echo "=== NO-GO: port 47811 still bound 30 s after launch.py stopped $service ==="; exit 1; }

if [ "$service" = "headless-boot" ]; then
  dir="$(mktemp -d)"
  run="$(build/target/release/sandbox-reactions$exe headless --scene preset:sun --steps 200 --out "$dir" 2>&1)" \
    || { echo "$run"; echo "=== NO-GO: the headless run exited non-zero ==="; exit 1; }
  echo "$run" | head -n 1 | grep -q '^SR-ADAPTER ' || { echo "$run"; echo "=== NO-GO: stdout's first line is not SR-ADAPTER ==="; exit 1; }
  echo "$run" | tail -n 1 | grep -q '^SR-HEADLESS DONE steps=200 ' \
    || { echo "$run"; echo "=== NO-GO: stdout's last line is not SR-HEADLESS DONE steps=200 ==="; exit 1; }
  $PY -I - "$dir/summary.json" <<'PY' || { echo "=== NO-GO: summary.json does not match §2.12.2 ==="; exit 1; }
import json, sys
s = json.load(open(sys.argv[1], encoding="utf-8"))
need = {"version": None, "tool": None, "git": None, "adapter": {"name", "backend", "driver"}, "scene": None,
        "world": {"width", "height"}, "steps": None, "sim_time": None, "wall_s": None,
        "ledger": {"start", "end"}, "events": None, "objects": None, "until": {"condition", "met"}}
bad = [k for k in need if k not in s]
bad += [f"{k}.{sub}" for k, subs in need.items() if subs and k in s for sub in subs if sub not in s[k]]
if bad:
    sys.exit("summary.json lacks: " + ", ".join(bad))
if s["steps"] != 200:
    sys.exit(f"summary.json steps = {s['steps']}, expected 200")
print(f"summary.json: {len(need)} keys of §2.12.2, steps = {s['steps']}")
PY
  # The revision a run records marks uncommitted sources (M0-D63): in a throwaway repository, summary.json's `git` is the
  # bare sha when clean — a rewritten assets/calibration.json and a log beside the sources not counted — and `<sha>-dirty`
  # once a source changed or a new one appeared, and `unknown` outside any repository. The binary embeds its assets, so
  # it runs from the repository's own folder.
  exe_abs="$PWD/build/target/release/sandbox-reactions$exe"
  repo="$dir/repo"; mkdir -p "$repo/crates/x" "$repo/assets"
  echo "fn a() {}" > "$repo/crates/x/lib.rs"; echo '{}' > "$repo/assets/calibration.json"
  g() { git -C "$repo" -c user.name=t -c user.email=t@t "$@" >/dev/null; }
  g init -q; g add -A; g commit -q -m base
  sha="$(git -C "$repo" rev-parse --short HEAD)"
  run_git() {
    (cd "$repo" && "$exe_abs" headless --scene preset:sun --steps 1 --out "$dir/g" >/dev/null 2>&1) || return 1
    $PY -I -c 'import json,sys; print(json.load(open(sys.argv[1], encoding="utf-8"))["git"])' "$dir/g/summary.json"
  }
  expect_git() {
    got="$(run_git)"
    [ "$got" = "$2" ] || { echo "=== NO-GO: summary.json git is \"$got\" with $1, expected \"$2\" ==="; exit 1; }
    echo "git revision: $1 -> $got"
  }
  expect_git "a clean tree" "$sha"
  echo '{"measured": 1}' > "$repo/assets/calibration.json"; echo log > "$repo/run.log"
  expect_git "only assets/calibration.json rewritten and a log written" "$sha"
  echo "fn b() {}" > "$repo/crates/x/lib.rs"
  expect_git "a source changed" "$sha-dirty"
  g checkout -q -- crates/x/lib.rs; echo "fn c() {}" > "$repo/crates/x/new.rs"
  expect_git "a new source untracked" "$sha-dirty"
  rm -rf "$repo/.git"
  expect_git "no repository" "unknown"
  echo "--- summary.json (verbatim, as checked) ---"
  cat "$dir/summary.json"; echo
  echo "--- end summary.json ---"
fi
echo "boot $service: built in $built s, booted and checked in $((SECONDS - start - built)) s"
echo "=== GO ==="
