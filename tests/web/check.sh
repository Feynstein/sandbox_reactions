#!/usr/bin/env bash
# The `web` scope's case runner (G-WEB, m0_contrat.md §3.5, §6.2.1, §6.2.4; M0-T7): bash tests/web/check.sh build
#   build  `trunk build --release` of web/index.html into web/dist: dist holds index.html, the .wasm and the
#          wasm-bindgen glue; index.html keeps the canvas, the web.* texts verbatim and the inline WebGPU check, which
#          stands ahead of every use of the wasm; trunk's own auto-loader is gone (a page that fetched the wasm before
#          the check would half-boot in a browser without WebGPU).
#   ready      the page in the box's installed Chrome (web/smoke.mjs, §6.2.3): `launch.py start web`, then `/` reaches srState
#              "ready" within 30 s; srAdapter and Chrome's own adapter go in the log (M0-T15)
#   no-webgpu  `/?no-webgpu=1` shows srState "no-webgpu" and the three web.no_webgpu_* texts exactly (M0-T15)
#   preset     `/?preset=sun&steps=200` reaches "ready" and the dropped star is drawn: the canvas's own image (toDataURL) at the
#              world's centre (srWorld) off bg.space, its corners bg.space (M0-T94, M0-D144)
#   ready-held `ready` with a foreign listener on launch.json's `web` port: launch.py starts the server on the next free port of
#              the service's `port_next` (47841-47859, v13), prints it, and the page reaches "ready" there (M0-D107, M0-D236); the listener binds as
#              launch.py's server does and a bind it cannot make is the case's own NO-GO, never launch.py's (M0-D128)
#   calibration `/?calibration=stale` (§3.5's test hook) reaches srState "error" with `error.calibration` exactly, never
#              `error.no_adapter`, and the engine's `SR-ERROR calibration` line in srErrorDetail (§4.8, M0-D207)
#   life-start `/?preset=sun&rung=0&slowdown=off` reaches srStage "main_sequence" within 120 s with srStep rising, and
#              `/?slowdown=on` is an error naming the parameter (m1_contrat.md §3.1, §3.2; G-LIFE)
# Every case that serves stops its server itself once the smoke ends, and the port it printed must bind again within 30 s: a
# server that outlives launch.py's stop is a NO-GO naming its pid, and the case stops it (M0-D128).
# The scope's cases run in parallel, yet they share one dist, one port (launch.json's `web`, 47840 or the next free one of its range) and one pid file. Two locks, each
# held only for what needs it (M0-TR1b), always taken in this order and released on every exit path:
#   the tree's build lock (build/web-build.lock.d) - the dist from its build to the end of the smoke that serves it: `trunk
#     build` (its `rm -rf dist` included), `npm ci`, the launch and the smoke; no case rebuilds dist under another's smoke
#   the port lock (outside any tree) - taken after the build and `npm ci`, held for `launch.py start web`, the
#     smoke and the stop, so one red-arm copy's trunk run overlaps another copy's Chrome run
# The shared target's lock (tests/cargo.sh) still covers a whole trunk run, wasm-opt included. `ready`, `no-webgpu`, `preset`, `calibration` and `life-start` serve the
# dist of a build that is fresh against every input (build/web-built.stamp), else they build it first - a smoke never runs
# against a stale dist. In a red-arm copy (no .git) build/ is the arm's own: the first case to build records its verdict
# (build/web-build.result) and its siblings reuse it while no input is newer - the arm runs trunk once, pass or fail; `build`
# checks the reused dist again. In the real tree `build` always rebuilds.
# Ends in `=== GO ===` or `=== NO-GO: <reason> ===`.
set -u
case_="${1:-}"
source "$(dirname "${BASH_SOURCE[0]}")/../cargo.sh"
root="$_sr_root"
die() { echo "web $case_: $1"; echo "=== NO-GO: $1 ==="; exit 1; }

case "$case_" in build | ready | no-webgpu | preset | ready-held | calibration | life-start) ;; *) die "unknown case '$case_' (build|ready|no-webgpu|preset|ready-held|calibration|life-start)" ;; esac
case "$(uname -s)" in
  MINGW* | MSYS* | CYGWIN*) PY="py -3.12" ;;
  *) PY="python3" ;;
esac
# Node >= 20 (playwright-core's floor), picked here, never the caller's PATH alone (M0-D19): a non-interactive shell on
# linux-pc reads /usr/bin/node 18, while nvm's Node 20 is on the PATH only once ~/.bashrc has run. PATH's node when it is
# >= 20, else the newest install matching nvm's default alias; its bin goes first on the PATH, for trunk's hook and npm too.
node_major() { "$1" -e 'process.stdout.write(process.versions.node.split(".")[0])' 2>/dev/null; }
pick_node() {
  local found nvm alias cand
  found="$(command -v node 2>/dev/null)"
  [ -n "$found" ] && [ "$(node_major "$found")" -ge 20 ] 2>/dev/null && return 0
  nvm="${NVM_DIR:-$HOME/.nvm}"
  alias="$(cat "$nvm/alias/default" 2>/dev/null)"
  if [ -n "$alias" ]; then
    cand="$(ls -d "$nvm/versions/node/v${alias#v}"* 2>/dev/null | sort -V | tail -1)"
    if [ -n "$cand" ] && [ "$(node_major "$cand/bin/node")" -ge 20 ] 2>/dev/null; then
      export PATH="$cand/bin:$PATH"; return 0
    fi
  fi
  die "no Node >= 20: PATH's node is ${found:-absent}${found:+ $("$found" --version 2>/dev/null)}, nvm's default alias '${alias:-none}' in $nvm gives none (playwright-core needs 20)"
}
pick_node

task="${PB_TASK:-web}"
lock="${TMPDIR:-/tmp}/sr-web.lock"
build_lock="$root/build/web-build.lock.d"
result="$root/build/web-build.result"
own_build=0 own_port=0 started=0 holding=""
# sr_lock <dir>: a mkdir lock (Git Bash has no flock), broken when its holder's pid is gone, or when it has no pid a minute on
sr_lock() {
  until mkdir "$1" 2>/dev/null; do
    local holder; holder="$(cat "$1/pid" 2>/dev/null)"
    if [ -n "$holder" ]; then
      kill -0 "$holder" 2>/dev/null || rm -rf "$1"
    elif [ -n "$(find "$1" -maxdepth 0 -mmin +1 2>/dev/null)" ]; then
      rm -rf "$1"
    fi
    sleep 1
  done
  echo $$ >"$1/pid"
}
_sr_exit() {
  # web alone: launch.py's records are the box's, not the task's - a bare stop takes another scope's game too (M0-D28)
  [ "$started" = 1 ] && $PY tools/pb/launch.py stop web --task "$task" >/dev/null 2>&1
  [ -n "$holding" ] && rm -f "$holding" "$holding.up" "$holding.err"   # the foreign listener of `ready-held` ends when its file is gone
  [ "$own_port" = 1 ] && rm -rf "$lock.d" 2>/dev/null
  [ "$own_build" = 1 ] && rm -rf "$build_lock" 2>/dev/null
}
trap _sr_exit EXIT
trap 'exit 143' TERM INT HUP
take_port_lock() {
  if command -v flock >/dev/null 2>&1; then
    exec 8>"$lock" && flock 8   # released with the process
  else
    sr_lock "$lock.d"; own_port=1
  fi
}
# port_free <port>: the port binds again within 30 s, as http.server binds it (SO_REUSEADDR on POSIX, none on Windows) - a
# bind, never a connect (tests/smoke.sh's _sr_port_closed, M0-D51)
port_free() {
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
# sr_kill <pid>: a server launch.py no longer stops - Git Bash's kill takes no Windows pid
sr_kill() {
  case "$(uname -s)" in
    MINGW* | MSYS* | CYGWIN*) taskkill //F //PID "$1" >/dev/null 2>&1 ;;
    *) kill "$1" 2>/dev/null ;;
  esac
}

# a build's failure, recorded for the arm's sibling cases (build/web-build.result) before the NO-GO
bdie() { echo "$1" >"$result"; die "$1"; }

build_web() {
command -v trunk >/dev/null 2>&1 || bdie "trunk not found on PATH"
command -v node >/dev/null 2>&1 || bdie "node not found on PATH (the post-build hook strip-autoload.mjs needs it)"
trunk --version | grep -q '^trunk 0\.21\.14' || bdie "trunk is not 0.21.14 (contract §1.2): $(trunk --version)"
cd "$root/web" || bdie "no web/ folder"
rm -rf dist
# trunk runs the cargo binary itself: in a red-arm copy it builds under the shared target's lock and touch (tests/cargo.sh)
sr_in_shared_target trunk build --release --locked >"$root/build/web-trunk.log" 2>&1 || bdie "trunk build --release failed (build/web-trunk.log)"
check_dist
touch "$root/build/web-built.stamp"
echo GO >"$result"
}

# the dist's checks: run after every build, and again by `build` on a dist its arm reused
check_dist() {
dist="$root/web/dist"
page="$dist/index.html"
[ -f "$page" ] || bdie "no index.html in $dist"
ls "$dist"/*.wasm >/dev/null 2>&1 || bdie "no .wasm in $dist"
ls "$dist"/*.js >/dev/null 2>&1 || bdie "no wasm-bindgen .js glue in $dist"
[ "$(head -c 4 "$dist"/*.wasm | od -An -c | tr -d ' ')" = '\0asm' ] || bdie "the .wasm is not a wasm module"

grep -q '<canvas id="sr-canvas"' "$page" || bdie "index.html lost <canvas id=\"sr-canvas\">"
grep -q 'navigator\.gpu' "$page" || bdie "index.html has no navigator.gpu check"
grep -q 'requestAdapter({ *powerPreference: *"high-performance" *})' "$page" || bdie "index.html does not await requestAdapter({powerPreference: \"high-performance\"})"
grep -q 'no-webgpu' "$page" || bdie "index.html has no ?no-webgpu=1 hook or srState \"no-webgpu\""
for text in \
  'Sandbox Reactions needs WebGPU' \
  'Your browser does not support WebGPU yet. Sandbox Reactions uses it to run its physics on your graphics card.' \
  'It runs in Google Chrome on Windows, macOS and ChromeOS (and on Linux with recent Intel or NVIDIA graphics), in Safari 26, and in Firefox on Windows and macOS.' \
  'Loading Sandbox Reactions…'; do
  grep -qF "$text" "$page" || bdie "index.html lacks the text '${text:0:40}…' verbatim (§4.1 web.*)"
done
# Nothing may fetch or start the wasm before the check: trunk's auto-loader and preloads are stripped, and the first
# mention of the glue or the wasm comes after the check.
if grep -q 'TrunkApplicationStarted\|rel="modulepreload"\|rel="preload"' "$page"; then bdie "trunk's auto-loader or preload for the wasm is still in index.html"; fi
gpu_line="$(grep -n 'navigator\.gpu' "$page" | head -1 | cut -d: -f1)"
wasm_line="$(grep -n 'sandbox-reactions\(_bg\.wasm\|\.js\)' "$page" | head -1 | cut -d: -f1)"
[ -n "$wasm_line" ] || bdie "index.html never loads the wasm"
[ "$gpu_line" -lt "$wasm_line" ] || bdie "index.html mentions the wasm (line $wasm_line) before the WebGPU check (line $gpu_line)"
echo "web build: $(trunk --version), $(du -h "$dist"/*.wasm | cut -f1) wasm; check on line $gpu_line, wasm on line $wasm_line"
}

# no input newer than $1 (a web/ source, a crate, assets/ - the crates embed its four files by include_str!, the calibration
# among them (M0-D216) - the lockfile, the toolchain pin)
inputs_older_than() {
  [ -f "$1" ] && [ -z "$(find "$root/web/index.html" "$root/web/Trunk.toml" "$root/web/strip-autoload.mjs" "$root/crates" "$root/assets" "$root/Cargo.toml"     "$root/Cargo.lock" "$root/rust-toolchain.toml" "$root/.cargo" -newer "$1" -type f -print -quit 2>/dev/null)" ]
}
# fresh = built, and no input newer than the build
dist_is_fresh() { [ -f "$root/web/dist/index.html" ] && inputs_older_than "$root/build/web-built.stamp"; }

mkdir -p "$root/build"
sr_lock "$build_lock"; own_build=1
reuse=""
if [ ! -e "$root/.git" ] && inputs_older_than "$result"; then   # a red-arm copy: a sibling case's verdict on these inputs
  reuse="$(cat "$result")"
  [ "$reuse" = GO ] && ! dist_is_fresh && reuse=""
fi
case "$reuse" in
  GO) [ "$case_" = build ] && check_dist ;;
  "") if [ "$case_" = build ] || ! dist_is_fresh; then build_web; fi ;;
  *) die "$reuse (this arm's build, reused)" ;;
esac
if [ "$case_" = build ]; then
  echo "=== GO ==="
  exit 0
fi

# ready, no-webgpu, preset, calibration, life-start: serve web/dist through launch.py's `web` service and run web/smoke.mjs against it
command -v node >/dev/null 2>&1 || die "node not found on PATH (web/smoke.mjs)"
cd "$root/web" || die "no web/ folder"
if [ ! -d node_modules/playwright-core ]; then   # a red-arm scratch copy leaves node_modules out by name
  npm ci --ignore-scripts --no-audit --no-fund --prefer-offline >"$root/build/web-npm.log" 2>&1     || die "npm ci failed (build/web-npm.log)"
fi
cd "$root" || exit 1
take_port_lock
first="$($PY -I -c "import json;print(json.load(open('tools/pb/launch.json'))['services']['web']['port'])" | tr -d '\r')"
if [ "$case_" = ready-held ]; then
  # a foreign listener (a program launch.py did not start - VS Code's helper held 47812 all evening, M0-D107) on the first port
  # It binds as launch.py's http.server does - SO_REUSEADDR on POSIX, none on Windows: a sibling case's smoke that served
  # on this port leaves the server side's TIME-WAIT sockets there for a minute, and on linux-pc a bind without it read
  # Errno 98 while no one listened, then launch.py took the port (M0-D128). It says it is up, or why it is not.
  holding="$root/build/web-foreign-$$.hold"; : >"$holding"
  $PY -I -c "
import os, socket, sys, time
s = socket.socket()
if os.name != 'nt':
    s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
try:
    s.bind(('127.0.0.1', $first)); s.listen(5)
except OSError as e:
    open(sys.argv[1] + '.err', 'w').write(str(e)); sys.exit(1)
open(sys.argv[1] + '.up', 'w').close()
end = time.monotonic() + 300
while os.path.exists(sys.argv[1]) and time.monotonic() < end: time.sleep(0.2)" "$holding" &
  for _ in $(seq 1 50); do
    { [ -e "$holding.up" ] || [ -e "$holding.err" ]; } && break
    sleep 0.2
  done
  [ -e "$holding.err" ] && die "the case's own foreign listener could not bind $first ($(cat "$holding.err")) - the case's setup, not launch.py"
  [ -e "$holding.up" ] || die "the case's own foreign listener on $first never came up in 10 s"
fi
started=1
start="$($PY tools/pb/launch.py start web --task "$task" 2>&1)" || {
  echo "$start"
  slog="$(echo "$start" | sed -n 's/.*(log \(.*\))$/\1/p' | head -1)"   # in a red-arm copy the server's log goes with the arm
  [ -f "$slog" ] && tail -n 20 "$slog"
  die "launch.py start web did not end GO"
}
echo "$start" | grep -v '^=== '
port="$(echo "$start" | sed -n 's/^web: ready on port \([0-9][0-9]*\).*/\1/p' | head -1)"
[ -n "$port" ] || die "launch.py start web printed no 'ready on port <n>'"
pid="$($PY tools/pb/launch.py status --task "$task" 2>&1 | sed -n 's/^web running pid \([0-9][0-9]*\) .*/\1/p' | head -1)"
if [ "$case_" = ready-held ]; then
  [ "$port" != "$first" ] || die "the web server took $first, which a foreign listener holds"
  $PY -I -c "import socket,sys;s=socket.socket();s.settimeout(0.5);sys.exit(0 if s.connect_ex(('127.0.0.1',$first))==0 else 1)" \
    || die "the foreign listener on $first is gone (launch.py stopped or replaced it?)"
  echo "web ready-held: $first held, the server on $port"
  smoke=ready
else
  smoke="$case_"
fi
node web/smoke.mjs "$smoke" --base "http://127.0.0.1:$port" --timeout-s 30; rc=$?
# Stopped here, not in the trap alone: launch.py's records are one file each start and stop rewrites, and a record a parallel
# writer drops leaves its server running unseen - ready-held's held 47841 and 47842 for hours on linux-pc (M0-D128)
started=0
$PY tools/pb/launch.py stop web --task "$task" >/dev/null 2>&1
if ! port_free "$port"; then
  [ -n "$pid" ] && sr_kill "$pid"
  die "the web server on $port (pid ${pid:-unknown}) still bound 30 s after launch.py stop web - its record lost${pid:+; stopped by the case}"
fi
exit $rc
