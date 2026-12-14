#!/usr/bin/env python3
"""reconnect.py - the editor panel's agent held in tmux, found again after a lost connection.

  reconnect.py <binary> <args...>         the wrapper: the editor's process-wrapper setting names this file, which
                                          it calls with its bundled binary and the panel's arguments
  reconnect.py status [--json]            the held agents: session, tmux name, pid, the agent's name, its state
                                          (pending / in turn / idle), its caller, the age of its last event
  reconnect.py stop <id> [--json]         that agent ended (session id, hold key or tmux name), its record kept
  reconnect.py reap [--idle <s>] [--json] each agent with no caller, idle past <s> ($PB_RECONNECT_IDLE_S, 4 h) and
                                          not mid-turn, ended - an agent at a pending question is kept
  reconnect.py selftest [--json]          a fake binary that speaks stream-json, in a temp folder, its own socket
                                          (on Windows: a named skip, `NOT RUN (waived on nt: …)`, exit 1 - never GO)

A call that is no chat session (no `--input-format stream-json`) runs the binary unchanged. A chat session starts
it in tmux on this tool's own socket (`<state>/tmux.sock`, never the default server), its input a FIFO the pane
holds read-write, its output an append-only file, the caller's pipes relayed: the agent's parent is the tmux server,
so a caller that dies takes nothing with it. `--resume=<id>` runs under a per-session lock - held by this tool: the
caller joins it, relayed from the output's end, each question still unanswered re-sent first, the older caller let
go (one caller per agent) · live in another process (the agent's registry, `<config>/sessions/<pid>.json`, its pid
alive and its start token equal): refused in one line naming it · held by none: started; a second caller while the
lock is held is refused. The editor's own one-agent guard is off under a wrapper: this check is the only one. Each
chat start runs the reaper first; with no tmux (or no flock) the agent runs unheld, the refusal still checked.
An agent whose last caller is gone before any prompt reached it (the first `user` line relayed, or a turn in its
output), with no question pending, is ended by its pane at once, as the binary ends unwrapped when its pipes close:
under every session lock a joiner would take, checked again there, its registry entry and its folder removed.
State: `$PB_RECONNECT_HOME` or ~/.cache/pb-reconnect, one 0700 folder per agent, deleted only with such an agent.
Standard library only; a subcommand prints one counts line, then `=== GO ===` or `=== NO-GO: <reason> ===` (exit
0 / 1); the wrapper speaks on stderr only, its stdout is the agent's.
"""
import concurrent.futures, contextlib, errno, json, os, re, shutil, signal, subprocess, sys, tempfile, threading, time, uuid
from pathlib import Path

try:
    import fcntl
except ImportError:                                   # no flock here: the agent runs unheld
    fcntl = None

def registry_dir(env):
    return Path(env.get("PB_RECONNECT_REGISTRY") or Path(env.get("CLAUDE_CONFIG_DIR") or Path.home() / ".claude") / "sessions")

STATE = Path(os.environ.get("PB_RECONNECT_HOME") or Path.home() / ".cache" / "pb-reconnect")
REGISTRY = registry_dir(os.environ)
IDLE_S = float(os.environ.get("PB_RECONNECT_IDLE_S") or 4 * 3600)
SELF, TICK = os.path.abspath(__file__), 0.05
COMMANDS = ("status", "stop", "reap", "selftest")
USAGE = "usage: reconnect.py <binary> <args...> | status | stop <id> | reap [--idle <s>] | selftest [--json]"


class Refused(Exception): pass                        # what a chat call cannot do, in one line


# ---------------------------------------------------------------- files and processes
def read(path):
    try:
        return Path(path).read_text(encoding="utf-8").strip()
    except OSError:
        return ""

def write(path, text, mode=0o600):
    tmp = f"{path}.{os.getpid()}.tmp"
    with os.fdopen(os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, mode), "w", encoding="utf-8") as f:
        f.write(text)
    os.replace(tmp, path)

def mtime(path):
    try:                                              # a folder its pane removes may go between two reads
        return Path(path).stat().st_mtime
    except OSError:
        return 0.0

def stat(pid):
    """(state, parent pid, start token) from /proc, None where it cannot be read."""
    try:
        f = Path(f"/proc/{int(pid)}/stat").read_text().rsplit(")", 1)[1].split()
        return f[0], int(f[1]), f[19]
    except (OSError, IndexError, ValueError, TypeError):
        return None

def live(pid, tok=None):
    """The pid runs, is no zombie and, given a start token, is the process that wrote it."""
    try:
        os.kill(int(pid), 0)
    except (OSError, ValueError, TypeError) as e:
        return isinstance(e, PermissionError)
    st = stat(pid)
    return st is None or (st[0] != "Z" and (not tok or st[2] == str(tok)))

def tmux(*args, sock=None):
    return subprocess.run(["tmux", "-f", os.devnull, "-S", str(sock or STATE / "tmux.sock"), *args],
                          capture_output=True, text=True, stdin=subprocess.DEVNULL)


# ---------------------------------------------------------------- the holds
def holds(state=None):
    state = state or STATE
    return sorted(d for d in state.iterdir() if (d / "meta.json").is_file()) if state.is_dir() else []

def meta(h): return json.loads(read(h / "meta.json") or "{}")

def agent(h):
    parts = read(h / "pid").split()
    return (int(parts[0]), parts[1] if len(parts) > 1 else None) if parts else (None, None)

def alive(h):
    pid, tok = agent(h)
    return bool(pid) and live(pid, tok)

def owner(h, me): return read(h / "caller") == me

def events(h, upto=None):
    """(raw line, message) for each whole JSON line of the agent's output, up to byte `upto`."""
    try:
        data = (h / "out").read_bytes()[:upto]
    except OSError:
        return
    for raw in data.splitlines(keepends=True):
        if raw.endswith(b"\n") and raw.lstrip().startswith(b"{"):
            with contextlib.suppress(ValueError):
                m = json.loads(raw)
                if isinstance(m, dict):
                    yield raw, m

def ids(h):
    """The session ids a hold answers to: the agent's own (its first event naming one), the resumed one."""
    sid = read(h / "sid")
    if not sid:
        sid = next((m["session_id"] for _, m in events(h) if isinstance(m.get("session_id"), str)), "")
        if sid:
            with contextlib.suppress(OSError):        # the hold removed by its pane meanwhile
                write(h / "sid", sid)
    return [x for x in dict.fromkeys((sid, read(h / "session"))) if x]

def pending(h, upto=None):
    """The agent's questions no caller answered (nor the agent cancelled), as the raw lines it wrote."""
    asked, done = {}, set(read(h / "answered").split())
    for raw, m in events(h, upto):
        if m.get("type") == "control_request":
            asked[m.get("request_id")] = raw
        elif m.get("type") == "control_cancel_request":
            done.add(m.get("request_id"))
    return [raw for rid, raw in asked.items() if rid not in done]

def busy(h):
    """Mid-turn: a question pending, or a turn begun and no result after it."""
    turn = False
    for _, m in events(h):
        turn = m.get("type") != "result" and (turn or m.get("type") in ("assistant", "user", "stream_event"))
    return turn or bool(pending(h))

def registry(folder=None):
    out, folder = [], folder or REGISTRY
    for f in folder.glob("*.json") if folder.is_dir() else []:
        with contextlib.suppress(OSError, ValueError):
            e = json.loads(f.read_text(encoding="utf-8"))
            if isinstance(e, dict) and isinstance(e.get("pid"), int):
                out.append(e)
    return out

def live_hold(rid):
    """This tool's live agent for that session: by the ids it answers to, or by the registry's pid."""
    pids = {e["pid"] for e in registry() if e.get("sessionId") == rid}
    return next((h for h in holds() if alive(h) and (rid in ids(h) or agent(h)[0] in pids)), None)

def elsewhere(rid):
    """The registry's entry of a live process holding that session that no hold of this tool owns."""
    mine = {agent(h)[0] for h in holds() if alive(h)}
    for e in registry():
        if e.get("sessionId") == rid and e.get("pid") not in mine and live(e["pid"], e.get("procStart")):
            return e
    return None

@contextlib.contextmanager
def session_lock(rid):
    (STATE / "locks").mkdir(mode=0o700, exist_ok=True)
    fd = os.open(STATE / "locks" / (re.sub(r"[^\w.-]", "_", rid)[:80] + ".lock"), os.O_RDWR | os.O_CREAT, 0o600)
    try:
        try:
            fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except OSError:
            raise Refused(f"session {rid} is being joined or started by pid "
                          f"{os.pread(fd, 32, 0).decode(errors='replace').strip() or '?'}") from None
        os.ftruncate(fd, 0)
        os.pwrite(fd, str(os.getpid()).encode(), 0)
        yield
    finally:
        os.close(fd)

def stop_hold(h):
    pid, tok = agent(h)
    with contextlib.suppress(OSError):
        for sig in (signal.SIGTERM, signal.SIGKILL):          # the agent's own end first, 5 s to take it
            if pid and live(pid, tok):
                os.kill(pid, sig)
                end = time.time() + 5
                while live(pid, tok) and time.time() < end:
                    time.sleep(TICK)
    tmux("kill-session", "-t", "=" + meta(h).get("tmux", "?"))

def reap(idle):
    gone = []
    for h in holds():
        c = read(h / "caller")
        if alive(h) and not (c.isdigit() and live(c)) and time.time() - mtime(h / "out") > idle and not busy(h):
            stop_hold(h)
            gone.append(h)
    return gone

def is_prompt(line):
    """A chat's first user message is the mark - the editor's control requests are not."""
    if b'"user"' not in line:
        return False
    with contextlib.suppress(ValueError):
        return json.loads(line).get("type") == "user"
    return False

def left_early(h):
    """Its last caller gone, no prompt ever relayed nor a turn in its output, no question pending."""
    c = read(h / "caller")
    return (c.isdigit() and not live(c) and not (h / "prompted").exists() and not pending(h)
            and not any(m.get("type") in ("user", "assistant", "result", "stream_event") for _, m in events(h)))

def lock_keys(h, pid):
    """Every session id a joiner may lock to reach this agent: the ids it answers to, its registry entry's."""
    return sorted(set(ids(h)) | {e["sessionId"] for e in registry() if e.get("pid") == pid and isinstance(e.get("sessionId"), str)})

def end_early(h, p):
    """The pane's end of an agent left before any prompt, decided again under the locks a joiner takes."""
    keys = lock_keys(h, p.pid)
    with contextlib.ExitStack() as locks:
        try:
            for rid in keys:
                locks.enter_context(session_lock(rid))
        except Refused:
            return False                   # a caller is joining: the `caller` it writes under that lock decides
        if lock_keys(h, p.pid) != keys or not left_early(h):
            return False
        p.terminate()                      # the agent's own end first, 5 s to take it
        try:
            p.wait(5)
        except subprocess.TimeoutExpired:
            p.kill()
            p.wait()
        entry = REGISTRY / f"{p.pid}.json"
        with contextlib.suppress(OSError, ValueError, AttributeError):
            if json.loads(entry.read_text(encoding="utf-8")).get("pid") == p.pid:
                entry.unlink()
        shutil.rmtree(h, ignore_errors=True)
        return True


# ---------------------------------------------------------------- the wrapper
def resume_id(args):
    m = re.search(r"(?:^|\0)(?:--resume=|--resume\0|-r\0)([^\0-][^\0]*)", "\0".join(args))
    return m and m.group(1)

def chat_session(args): return "--input-format=stream-json" in args or ("--input-format", "stream-json") in zip(args, args[1:])

def unheld(binary, args):
    return os.execv(binary, [binary, *args]) if os.name == "posix" else subprocess.call([binary, *args])

def writer(path):
    end = time.time() + 10
    while True:
        try:
            fd = os.open(path, os.O_WRONLY | os.O_NONBLOCK)
            os.set_blocking(fd, True)
            return fd
        except OSError as e:
            if e.errno != errno.ENXIO or time.time() > end:
                raise Refused(f"the agent's input never opened: {e}") from None
            time.sleep(TICK)

def start(binary, args, rid):
    key = uuid.uuid4().hex[:12]
    h, name = STATE / key, re.sub(r"[^\w-]", "_", Path.cwd().name)[:24] + "-" + key[:6]
    h.mkdir(mode=0o700)
    os.mkfifo(h / "in", 0o600)
    write(h / "meta.json", json.dumps({"key": key, "tmux": name, "cwd": os.getcwd(), "binary": binary,
                                       "args": args, "resume": rid, "started": time.time()}))
    write(h / "env.json", json.dumps(dict(os.environ)))          # read and removed by the pane at once
    write(h / "caller", str(os.getpid()))         # before the pane: it never watches an agent with no caller named
    if rid:
        write(h / "session", rid)
    r = tmux("new-session", "-d", "-s", name, "-c", os.getcwd(), sys.executable, SELF, "_run", str(h))
    if r.returncode:
        (h / "env.json").unlink()
        raise Refused(f"tmux could not start the agent: {r.stderr.strip()}")
    fifo, end = writer(h / "in"), time.time() + 10
    while not agent(h)[0]:
        if (h / "rc").exists() or time.time() > end:
            raise Refused(f"the agent did not start: {h / 'err'}")
        time.sleep(TICK)
    return h, fifo

def run_agent(h):
    """The pane: the binary with the caller's environment, its input held, its output appended - and, until a
    prompt reaches it, watched: its last caller gone first, it is ended as it would end unwrapped."""
    global STATE, REGISTRY
    m, env = json.loads(read(h / "meta.json")), json.loads(read(h / "env.json"))
    (h / "env.json").unlink()
    STATE, REGISTRY = h.parent, registry_dir(env)  # the caller's, not the tmux server's environment
    fd = os.open(h / "in", os.O_RDWR)      # held read-write: no caller's end is ever the agent's EOF
    with open(h / "out", "ab") as out, open(h / "err", "ab") as err:
        p = subprocess.Popen([m["binary"], *m["args"]], stdin=fd, stdout=out, stderr=err, cwd=m["cwd"], env=env)
    write(h / "pid", f"{p.pid} {(stat(p.pid) or ('', '', ''))[2]}")
    while p.poll() is None and not (h / "prompted").exists():
        if left_early(h) and end_early(h, p):
            return 0
        time.sleep(0.5)
    write(h / "rc", str(p.wait()))
    return 0

def note_answer(h, line):
    if b"control_response" in line:
        with contextlib.suppress(ValueError, KeyError, TypeError, OSError):
            rid = json.loads(line)["response"]["request_id"]
            with open(h / "answered", "a", encoding="utf-8") as f:
                f.write(f"{rid}\n")

def relay(h, offset, resend, fifo=None):
    """The caller's pipes to the held agent until the caller goes, a newer caller takes it, or it ends."""
    me = str(os.getpid())                  # named in `caller` by the start or, under the lock, by the join
    fifo, out = fifo or writer(h / "in"), sys.stdout.buffer

    def pump():
        marked = False
        for line in sys.stdin.buffer:
            if not owner(h, me):
                break
            note_answer(h, line)
            if not marked and is_prompt(line):   # marked before the agent can read it: a caller killed after
                marked = write(h / "prompted", me) or True   # this write leaves an agent with a turn to hold
            while line:
                line = line[os.write(fifo, line):]
        os._exit(0)                        # the caller is gone or let go: the agent stays
    threading.Thread(target=pump, daemon=True).start()
    with contextlib.suppress(BrokenPipeError), open(h / "out", "rb") as f:
        out.write(b"".join(resend))
        out.flush()
        f.seek(offset)
        while True:
            data = f.read(65536)
            if not owner(h, me):           # after the read: what was read predates a newer caller's input
                break
            if not data and not alive(h):
                out.write(f.read())
                out.flush()
                return int(read(h / "rc") or 0)
            out.write(data)
            out.flush()
            time.sleep(0 if data else TICK)
    return 0

def chat(binary, args):
    rid = resume_id(args)
    other = elsewhere(rid) if rid and not (shutil.which("tmux") and fcntl) else None
    if other or not (shutil.which("tmux") and fcntl):
        if other:
            raise Refused(f"session {rid} is live in pid {other['pid']}, not held by this tool")
        print("reconnect: tmux missing - the agent runs unheld", file=sys.stderr)
        return unheld(binary, args)
    STATE.mkdir(mode=0o700, parents=True, exist_ok=True)
    reap(IDLE_S)
    with session_lock(rid) if rid else contextlib.nullcontext():
        hold, fifo = live_hold(rid) if rid else None, None
        time.sleep(float(os.environ.get("PB_RECONNECT_RACE_S") or 0))   # the selftest's race window, in the lock
        if hold:
            offset = (hold / "out").stat().st_size
            resend = pending(hold, offset)
            write(hold / "caller", str(os.getpid()))   # under the lock: a pane ending its agent re-reads it there
        else:
            other = elsewhere(rid) if rid else None
            if other:
                raise Refused(f"session {rid} is live in pid {other['pid']} ({other.get('entrypoint', '?')}, "
                              f"{other.get('name', '?')}), not held by this tool: close it there first")
            (hold, fifo), offset, resend = start(binary, args, rid), 0, []
    return relay(hold, offset, resend, fifo)


# ---------------------------------------------------------------- the subcommands
def verdict(lines, counts, reason=None, as_json=False, data=None):
    word = "GO" if reason is None else f"NO-GO: {reason}"
    print(json.dumps({"lines": lines, "counts": counts, "data": data, "verdict": word}) if as_json else
          "\n".join(lines + [" · ".join(f"{k}: {v}" for k, v in counts.items()), f"=== {word} ==="]))
    return 0 if reason is None else 1

NT_SKIP = "nt: no tmux, flock or /proc; owed on a Windows box"   # Windows has none of the three (M0-D75)

def skipped(why, as_json):
    """A named skip, never GO and never a failure: the runner's waiver line, exit 1 (the lead, 2026-12-05: « on
    windows it skips the tmux check »). A POSIX box with no tmux is a box to fix: NOT RUN (tmux missing), NO-GO."""
    word = f"NOT RUN (waived on {why} - the lead, 2026-12-05)"
    print(json.dumps({"lines": [f"SKIPPED ({why})"], "counts": {"checks": 0, "skipped": 1}, "verdict": word})
          if as_json else f"SKIPPED ({why})\nchecks: 0 · skipped: 1\n=== {word} ===")
    return 1

def row(h, reg):
    pid, c, p = agent(h)[0], read(h / "caller"), pending(h)
    return {"session": (ids(h) or ["?"])[0], "tmux": meta(h).get("tmux"), "pid": pid,
            "name": reg.get(pid, {}).get("name", ""), "state": f"{len(p)} pending" if p else
            "in turn" if busy(h) else "idle", "caller": int(c) if c.isdigit() and live(c) else None,
            "last_s": int(time.time() - mtime(h / "out"))}

def cmd_status(as_json):
    reg = {e["pid"]: e for e in registry()}
    rows = [row(h, reg) for h in holds() if alive(h)]
    lines = [f"{r['session']} · tmux {r['tmux']} · pid {r['pid']} · {r['name'] or '-'} · {r['state']} · "
             f"caller {r['caller'] or 'none'} · last event {r['last_s']} s ago" for r in rows]
    return verdict(lines, {"held": len(rows), "with a caller": sum(bool(r["caller"]) for r in rows),
                           "pending": sum(r["state"].endswith("pending") for r in rows)}, None, as_json, rows)

def main(argv):
    if argv[:1] == ["_run"] and len(argv) == 2:
        return run_agent(Path(argv[1]))
    if argv and argv[0] not in COMMANDS and not argv[0].startswith("-"):
        if not chat_session(argv[1:]):
            return unheld(argv[0], argv[1:])
        try:
            rc = chat(argv[0], argv[1:])
        except Refused as e:
            rc = print(f"reconnect: refused - {e}", file=sys.stderr) or 1
        with contextlib.suppress(OSError):
            sys.stdout.flush(), sys.stderr.flush()
        os._exit(rc & 0xFF)                # never a shutdown that waits on the pump's stdin (a daemon thread)
    as_json, cmd, rest = "--json" in argv, argv[:1], [a for a in argv[1:] if a != "--json"]
    if cmd == ["selftest"] and not rest:
        return skipped(NT_SKIP, as_json) if os.name == "nt" else selftest(as_json)
    if cmd == ["status"] and not rest:
        return cmd_status(as_json)
    if cmd == ["stop"] and len(rest) == 1:
        hs = [h for h in holds() if alive(h) and rest[0] in (*ids(h), h.name, meta(h).get("tmux"))]
        for h in hs:
            stop_hold(h)
        return verdict([], {"stopped": len(hs)}, None if hs else f"no held agent answers to {rest[0]}", as_json)
    if cmd == ["reap"] and (not rest or rest[0] == "--idle" and len(rest) == 2 and
                            rest[1].replace(".", "", 1).isdigit()):
        gone = reap(float(rest[1]) if rest else IDLE_S)
        return verdict([f"reaped {h.name}" for h in gone], {"reaped": len(gone), "held": len(holds())}, None, as_json)
    return verdict([USAGE], {"called": 0}, "wrong call", as_json)


# ---------------------------------------------------------------- selftest
SELFTEST_MARK = "# ---------------------------------------------------------------- selftest\n"
FAKE = r'''import atexit, json, os, signal, sys, time, uuid
args = sys.argv[1:]
if "--input-format" not in args:
    sys.exit(print("fake 1.0"))
sid = next((a.split("=", 1)[1] for a in args if a.startswith("--resume=")), None) or uuid.uuid4().hex
reg = os.path.join(os.environ["PB_RECONNECT_REGISTRY"], f"{os.getpid()}.json")
tok = open(f"/proc/{os.getpid()}/stat").read().rsplit(")", 1)[1].split()[19]
json.dump({"pid": os.getpid(), "sessionId": sid, "procStart": tok, "entrypoint": "fake"}, open(reg, "w"))
atexit.register(lambda: os.path.exists(reg) and os.remove(reg))
signal.signal(signal.SIGTERM, lambda *a: sys.exit(0))
say = lambda m: (sys.stdout.write(json.dumps(m) + "\n"), sys.stdout.flush())
say({"type": "system", "subtype": "init", "session_id": sid})
n = 0
for line in sys.stdin:
    m = json.loads(line)
    if m.get("type") == "control_request":
        say({"type": "control_response", "response": {"subtype": "success", "request_id": m["request_id"]}})
    elif m.get("type") == "user":
        text = m["message"]["content"]
        if text.startswith("SLOW"):            # a turn that writes nothing for 2 s: only the relay saw the prompt
            time.sleep(2)
        say({"type": "assistant", "session_id": sid, "message": {"content": text}})
        if text.startswith("ASK"):
            n += 1
            say({"type": "control_request", "request_id": f"perm-{n}", "request": {"subtype": "can_use_tool"}})
            for line in sys.stdin:
                a = json.loads(line)
                if a.get("type") == "control_response" and a["response"]["request_id"] == f"perm-{n}":
                    break
            text += " ALLOWED"
        say({"type": "result", "subtype": "success", "session_id": sid, "result": text})
'''
CHAT = ("--output-format", "stream-json", "--verbose", "--input-format", "stream-json", "--permission-prompt-tool=stdio")
INIT = {"type": "control_request", "request_id": "init-1", "request": {"subtype": "initialize"}}
PLANTS = [   # (name, the guard's text in the tool, the bug, its own check) - the first: two processes, one conversation
    ("two_processes", "hold, fifo = live_hold(rid) if rid else None, None", "hold, fifo = None, None", "no second"),
    ("registry_ignored", 'if e.get("sessionId") == rid and e.get("pid") not in mine', "if False", "another process"),
    ("no_lock", "fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)", "None", "lock race"),
    ("no_takeover", 'return read(h / "caller") == me', "return True", "newer caller"),
    ("no_resend", "resend = pending(hold, offset)", "resend = []", "re-sent"),
    ("input_not_held", 'os.open(h / "in", os.O_RDWR)', 'os.open(h / "in", os.O_RDONLY)', "caller is killed"),
    ("reaper_mid_turn", " and not busy(h):", ":", "reaper"),
    ("unprompted_kept", "if left_early(h) and end_early(h, p):", "if False:", "before any prompt"),
    ("leave_unlocked", "locks.enter_context(session_lock(rid))", "None", "while a newer one joins"),
    ("prompt_unmarked", 'marked = write(h / "prompted", me) or True', "marked = True", "mid-turn"),
    ("nt_not_skipped", 'skipped(NT_SKIP, as_json) if os.name == "nt" else ', "", "named skip on nt"),
]


class Red(Exception): pass
def user(text): return {"type": "user", "message": {"role": "user", "content": text}}

def until(pred, wait=3.0):
    end = time.time() + wait
    while not pred() and time.time() < end:
        time.sleep(TICK)
    return bool(pred())

class Caller:
    """The editor's side: the wrapper with the panel's arguments, its stdout read into `got`."""
    def __init__(self, env, tool, fake, *extra):
        self.p = subprocess.Popen([sys.executable, tool, fake, *CHAT, *extra], stdin=subprocess.PIPE,
                                  stdout=subprocess.PIPE, stderr=subprocess.PIPE, env=env)
        self.got = []
        threading.Thread(target=self.read, daemon=True).start()

    def read(self):
        for line in self.p.stdout:
            with contextlib.suppress(ValueError):
                self.got.append(json.loads(line))

    def send(self, m):
        with contextlib.suppress(OSError):
            self.p.stdin.write(json.dumps(m).encode() + b"\n")
            self.p.stdin.flush()

    def says(self, pred, wait=5.0): return until(lambda: any(pred(m) for m in list(self.got)), wait)
    def sid(self): return next((m["session_id"] for m in list(self.got) if m.get("subtype") == "init"), None)

def ancestors(pid):
    return [st[1], *ancestors(st[1])] if pid and pid > 1 and (st := stat(pid)) else []

def suite(tool, root, strict):
    """Every check on the tool at `tool`, in `root`; strict stops at the first red (a plant's run)."""
    home, reg, fake, sock = root / "home", root / "reg", root / "fake_claude", root / "home" / "tmux.sock"
    reg.mkdir(parents=True)
    fake.write_text(f"#!{sys.executable}\n{FAKE}", encoding="utf-8")
    fake.chmod(0o755)
    env = {**os.environ, "PB_RECONNECT_HOME": str(home), "PB_RECONNECT_REGISTRY": str(reg), "PB_RECONNECT_IDLE_S": "3600"}
    results, callers, seen = [], [], set()

    def check(name, ok):
        results.append((name, bool(ok)))
        if strict and not ok:
            raise Red(name)

    def call(*extra, e=env):
        callers.append(Caller(e, tool, str(fake), *extra))
        return callers[-1]

    def run(*argv):
        return subprocess.run([sys.executable, tool, *argv], capture_output=True, text=True, env=env, timeout=30,
                              stdin=subprocess.DEVNULL)

    def agents(sid):
        found = [e for e in registry(reg) if e.get("entrypoint") == "fake" and live(e["pid"])]
        seen.update(e["pid"] for e in found)
        return sorted(e["pid"] for e in found if e.get("sessionId") == sid)

    def sessions(): return len(tmux("ls", sock=sock).stdout.splitlines())

    def held(**want):
        return [h for h in holds(home) if all(read(h / k) == v for k, v in want.items())]

    try:
        nt = ("import os, runpy, sys; m = runpy.run_path(sys.argv[1]); os.name = 'nt'; "
              "sys.exit(m['main'](['selftest']))")          # Windows' os.name on this box, its PATH holding no tmux
        r = subprocess.run([sys.executable, "-c", nt, tool], capture_output=True, text=True, timeout=30,
                           env={**env, "PATH": str(root)}, stdin=subprocess.DEVNULL)
        check("on Windows the selftest is a named skip on nt: the runner's waiver line, exit 1 - never GO, never "
              "NOT RUN (tmux missing)",
              r.returncode == 1 and f"SKIPPED ({NT_SKIP})" in r.stdout and "=== GO ===" not in r.stdout
              and re.search(r"^=== NOT RUN \(waived on nt: [^\n]*\) ===$", r.stdout, re.M) and "tmux missing" not in r.stdout)
        r = run(str(fake), "--version")
        check("a call that is no chat session runs the binary unchanged, nothing held",
              r.returncode == 0 and r.stdout.strip() == "fake 1.0" and not home.exists())
        a = call()
        a.send(INIT)
        a.send(user("ONE"))
        one = a.says(lambda m: m.get("result") == "ONE")
        sid = a.sid()
        pids = agents(sid)
        check("a chat session starts one agent in tmux on the tool's own socket, the caller's pipes relayed",
              one and len(pids) == 1 and sessions() == 1 and a.p.pid not in ancestors(pids[0]))
        pid0 = pids[0] if pids else -1
        a.send(user("ASK one"))
        asked = a.says(lambda m: m.get("request_id") == "perm-1")
        a.p.kill()
        a.p.wait()
        gone = until(lambda: not live(pid0), 0.25)    # the agent's end on its input's EOF shows in 0.05 s (measured)
        check("the agent alive after its caller is killed at a pending permission", asked and not gone and live(pid0))
        b = call(f"--resume={sid}")
        resent = b.says(lambda m: m.get("request_id") == "perm-1")
        check("a rejoin starts no second process: the agent's pid the same before and after",
              agents(sid) == [pid0] and sessions() == 1)
        check("the permission still pending is re-sent to the caller that joins", resent)
        b.send(INIT)
        b.send({"type": "control_response", "response": {"subtype": "success", "request_id": "perm-1"}})
        check("the rejoined caller answers it and the turn ends", b.says(lambda m: m.get("result") == "ASK one ALLOWED"))
        c = call(f"--resume={sid}")
        until(lambda: any(read(h / "caller") == str(c.p.pid) for h in held(sid=sid)))
        c.send(user("TWO"))
        check("a newer caller takes the agent, the older one is let go and sees none of it",
              c.says(lambda m: m.get("result") == "TWO") and until(lambda: b.p.poll() is not None)
              and not any(m.get("result") == "TWO" for m in b.got) and agents(sid) == [pid0])
        (reg / "other.json").write_text(json.dumps({"pid": os.getpid(), "sessionId": "held-elsewhere", "name": "x",
                                                    "procStart": (stat(os.getpid()) or "??")[2]}))
        before, r = len(held()), run(str(fake), *CHAT, "--resume=held-elsewhere")
        check("held by another process: refused in one line naming it, nothing started",
              r.returncode == 1 and len(r.stderr.strip().splitlines()) == 1 and f"pid {os.getpid()}" in r.stderr
              and len(held()) == before)
        (reg / "other.json").unlink()
        race = {**env, "PB_RECONNECT_RACE_S": "1.5"}
        x, y = call("--resume=raced", e=race), call("--resume=raced", e=race)
        until(lambda: any(k.p.poll() is not None for k in (x, y)) and len(held(session="raced")) == 1
              and len(agents("raced")) == 1)           # the loser out at the window's end, the winner's agent up
        lost = [k for k in (x, y) if k.p.poll() is not None]
        check("the lock race: exactly one of two callers loses, refused naming the holder, one agent started",
              len(lost) == 1 and lost[0].p.returncode == 1 and b"being joined or started by pid" in lost[0].p.stderr.read()
              and len(held(session="raced")) == 1 and len(agents("raced")) == 1)
        r = run("status")
        check("status lists each held agent: its session, tmux name and pid",
              r.returncode == 0 and f"{sid} · tmux " in r.stdout and f"pid {pid0}" in r.stdout and "held: 2" in r.stdout)
        d = call()
        d.send(user("ASK two"))
        waiting, dsid = d.says(lambda m: m.get("request_id") == "perm-1"), d.sid()
        for k in callers:
            k.p.kill()
            k.p.wait()
        r = run("reap", "--idle", "0")
        check("the reaper ends each agent idle with no caller and keeps the one at a pending permission",
              waiting and r.returncode == 0 and until(lambda: not live(pid0) and not agents("raced"))
              and len(agents(dsid)) == 1)
        r = run("stop", dsid)
        check("stop <id> ends that agent and its tmux session, the agent's record kept",
              r.returncode == 0 and until(lambda: not agents(dsid) and sessions() == 0)
              and all((h / "out").is_file() for h in held()))
        n0, e = len(held()), call()                 # the editor's helper call: initialize, then gone
        e.send(INIT)
        inited, esid = e.says(lambda m: m.get("type") == "control_response"), e.sid()
        epids = agents(esid)
        e.p.stdin.close()
        check("a caller that initializes and leaves before any prompt: the agent ended within 10 s - its tmux session, "
              "registry entry and folder gone, status silent on it",
              inited and len(epids) == 1 and until(lambda: not live(epids[0]) and len(held()) == n0 and sessions() == 0
                                                   and not any(x.get("sessionId") == esid for x in registry(reg)), 10)
              and esid not in run("status").stdout)
        f0 = call()
        f0.send(INIT)
        f0.says(lambda m: m.get("type") == "control_response")
        fsid = f0.sid()
        fpids = agents(fsid)
        f = call(f"--resume={fsid}", e={**env, "PB_RECONNECT_RACE_S": "1.5"})
        lock = home / "locks" / (re.sub(r"[^\w.-]", "_", fsid or "?")[:80] + ".lock")
        joining = until(lambda: read(lock) == str(f.p.pid))     # the joiner holds the lock, its hold found
        f0.p.kill()
        f0.p.wait()
        f.send(INIT)
        f.send(user("THREE"))
        check("a caller leaving while a newer one joins: the joiner keeps the agent it found under the session lock",
              joining and f.says(lambda m: m.get("result") == "THREE", 8) and len(fpids) == 1 and agents(fsid) == fpids)
        run("stop", fsid)
        g = call()
        g.send(INIT)
        g.send(user("SLOW turn"))
        ginit, gsid = g.says(lambda m: m.get("type") == "control_response"), g.sid()
        gpids = agents(gsid)
        marked = until(lambda: any((h / "prompted").exists() for h in held() if agent(h)[0] in gpids), 0.5)   # the prompt relayed
        g.p.kill()
        g.p.wait()
        ended = until(lambda: bool(gpids) and not live(gpids[0]), 0.8)   # a pane tick (0.5 s) ends it; shown in 0.45 s
        mid = bool(gpids) and not ended
        done = until(lambda: any(m.get("result") == "SLOW turn" for h in held() for _, m in events(h)), 5)
        ended = until(lambda: bool(gpids) and not live(gpids[0]), 0.6)   # one more tick after the turn
        check("a caller killed mid-turn, before the agent wrote a line of it: the agent held through the turn and after",
              ginit and marked and mid and done and not ended and live(gpids[0]) and f"pid {gpids[0]}" in run("status").stdout)
        run("stop", gsid)
    except Red:
        pass
    except Exception as e:                     # a crash is a failed check, named
        results.append((f"the suite ran to its end ({type(e).__name__}: {e})", False))
    finally:
        for k in callers:
            with contextlib.suppress(OSError):
                k.p.kill()
            k.p.wait()
        for h in held():
            seen.add(agent(h)[0])
            with contextlib.suppress(OSError, TypeError):
                os.kill(agent(h)[0], signal.SIGKILL)
        tmux("kill-server", sock=sock)
        if not strict:
            check("nothing left behind: no tmux server, no agent, no caller",
                  until(lambda: sessions() == 0 and not any(live(p) for p in seen if p)))
    return results

def selftest(as_json):
    why = "tmux missing" if not shutil.which("tmux") else None if fcntl and stat(os.getpid()) else "no /proc or flock"
    if why:
        return verdict([f"NOT RUN ({why})"], {"checks": 0}, f"NOT RUN ({why})", as_json)
    t0 = time.time()
    head, mark, tail = Path(SELF).read_text(encoding="utf-8").partition(SELFTEST_MARK)
    with tempfile.TemporaryDirectory(prefix="rc_") as tmp:
        r = subprocess.run([sys.executable, SELF, "selftest"], env={**os.environ, "PATH": tmp},
                           capture_output=True, text=True, timeout=30)
        cut = {n: head.replace(old, new) for n, old, new, _ in PLANTS if head.count(old) == 1}

        def arm(name):                         # each guard cut in a copy of the tool: its suite must go red
            (Path(tmp) / f"{name}.py").write_text(cut[name] + mark + tail, encoding="utf-8")
            return next((n for n, ok in suite(str(Path(tmp) / f"{name}.py"), Path(tmp) / name, True) if not ok), None)
        with concurrent.futures.ThreadPoolExecutor(len(cut) + 1) as pool:   # own root, socket, registry each - the clean run too
            clean = pool.submit(suite, SELF, Path(tmp) / "clean", False)
            plants = {n: "stale" for n, *_ in PLANTS} | dict(zip(cut, pool.map(arm, cut)))
            real = clean.result()
        real.append(("tmux absent: the selftest reads NOT RUN (tmux missing), never GO",
                     r.returncode == 1 and "NOT RUN (tmux missing)" in r.stdout))
    bad = [n for n, ok in real if not ok]
    own = {n: c is not None and own in c for n, *_, own in PLANTS for c in [plants[n]]}
    lines = [f"FAIL {n}" for n in bad] + [f"PLANT {p} " + ("stayed GREEN: no check saw it" if c is None else "stale: "
             "its guard's text is not in the tool once" if c == "stale" else f"red at another check: {c}")
             for p, c in plants.items() if not own[p]]
    red = sum(own.values())
    reason = f"{len(bad)} check(s) failed" if bad else f"{len(PLANTS) - red} plant(s) not red" if red < len(PLANTS) else None
    return verdict(lines, {"checks": len(real), "failed": len(bad), "plants": len(PLANTS), "red": red,
                           "s": f"{time.time() - t0:.1f}"}, reason, as_json, {"caught_by": plants})


if __name__ == "__main__":
    [st.reconfigure(encoding="utf-8", errors="replace") for st in (sys.stdout, sys.stderr) if hasattr(st, "reconfigure")]
    sys.exit(main(sys.argv[1:]))
