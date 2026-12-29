#!/usr/bin/env python3
"""launch.py — start, stop, status, smoke, without ever touching someone else's process.

PLAYBOOK annex §A.3. Python 3.9+, standard library only, Windows and POSIX.

    launch.py start [service...] [--asked]  spawn, record {pid, start_time, cmd}, wait for ready
    launch.py stop  [service...]            signal ONLY pids recorded here whose start time still matches
    launch.py stop  [service...] --same-run only the entries `start` recorded under this $PB_RUN
    launch.py status                        one line per service
    launch.py smoke [--deadline <s>]        start -> ready -> stop -> counts line -> verdict
    launch.py list | selftest

Every command ends in one counts line, failures and skips only when non-zero, a count-derived
`=== GO ===` / `=== NO-GO: <reason> ===` and exit 0 / 1; `--json` behind a flag (§A.0). `start` and
`smoke` write a log named by the task, so they refuse to run without `--task <ID>` (or $PB_TASK):
there is no shared default log (§A.0).

THE GUARD, AND THE WHOLE REASON THIS TOOL EXISTS. A pid is not an identity: the number is reused
the moment its process dies. Every entry records the process's START TIME, and `stop` re-reads it
live and signals only on a match. When the start time cannot be read at all, the tool REFUSES to
signal — it fails CLOSED, because the failure it guards against is killing someone else's process.
`start` refuses a port that is already listening rather than adopting the stack behind it, and one
that is bound and not listening (no connect answers there, yet no server could open it) — or, when
the service declares `port_next`, steps over either to the first free port of that many above, the
holder never reused or signalled (a launcher on a busy 8000 takes 8001). And
nothing runs UNRECORDED: a child whose record the pid file refuses (held open, on Windows) is
stopped at once through the Popen that spawned it, before the NO-GO naming the pid file.
`smoke` stops only what it started itself: a service already running from an earlier `start` is a
refusal, and that instance is left running and recorded — a smoke never stops the lead's own stack.
Two runs at once never drop each other's records: every write re-reads the pid file under its lock
(`<pid_file>.lock`, flock on POSIX, msvcrt on Windows; held over LOCK_WAIT_S, a refusal naming it)
and changes only the entries this run set, changed or dropped since it last read them.
The lock stays, empty, beside the pid file: the annex's `.gitignore` teaches its line, `tools/pb/.launch.pid.json.lock`.
A RUN'S OWN STACK. `start` records `$PB_RUN` (the runner sets it, one token per command it starts) as
the entry's `run`; `stop --same-run` stops only an entry whose `run` is the caller's `$PB_RUN` — a
scope's teardown, run after the runner killed a command at its timeout: the service, in its own process
group, outlives the command's tree (on Windows its parent `launch.py start` has exited, so `taskkill /T`
never reaches it). A stack another run or the lead started is left alone, an entry recorded with no
`run` (an older record) included, and `--same-run` with no `$PB_RUN` is refused. `stop` without the
flag stops every entry it names, as before.
`stop` waits its 5 s grace only for a process the polite stop REACHED: `terminate` says whether it
was delivered (on Windows taskkill's exit code, never its words), and a refused one — a windowless
process has no window to close — is killed at once if it is still ours, never waited on.

Three readiness kinds, declared per service by `ready` (inferred from `ready_url` / `port`):
  `url`   `ready_url` answers JSON whose `ready_key` carries one of `ready_values`   (§A.3)
  `port`  a TCP connect on `port` succeeds                                           (§A.3)
  `exit`  the process RUNS TO COMPLETION: it exits 0 within the deadline and its log carries no
          `ready_forbid` line — for a service that opens no port and serves no URL, such as a
          desktop app or a game whose boot smoke is a real headless boot that quits on its own flag.
          Shutdown noise a clean run prints is not a boot failure unless `ready_forbid` lists it.
A `url` or `port` service's `ready_forbid` line, printed before it is ready, is a NO-GO at once — its
own failure to listen, read from its log rather than waited for to the deadline. Only the service's
output is read, never the lines the tool writes above it (its `$ <cmd>` echo).

A PRIVATE X DISPLAY, for a windowed app on a box with no display to spare (`xvfb`, Linux by
default): the tool starts ITS OWN Xvfb on the first display in `displays` whose lock file and socket
are both absent, and it is ready once the socket exists and the lock names that Xvfb's pid. The app
alone gets `DISPLAY=:<n>`, loses WAYLAND_DISPLAY (on a Wayland session DISPLAY alone does not keep a
window off the desktop) and the recipe's `env_drop`, and takes the recipe's `args` after its program
name. The Xvfb is recorded beside the app in the pid file and stopped with it, under the same
start-time guard. An X server this tool did not start is never reused or signalled; no Xvfb, or no
free display, is a refusal naming which, and nothing is started.

Manifest `launch.json` (§A.3, widened):
  services.<name>.cmd          argv list, or {"posix": [...], "nt": [...]}
  services.<name>.cwd/env      cwd relative to the root; env entries ADD to the parent environment
  services.<name>.port/host/ready_url/ready_key/ready_values/ready/ready_forbid/deadline_s
  services.<name>.port_next    N -> a `port` held by a process we did not start (listening, or bound
                               and not listening) is stepped over to the first free port of
                               port+1 .. port+N; absent or 0: refused. `{port}` in any of the service's
                               strings (cmd, env, ready_url) is the port taken, recorded in the pid file
  services.<name>.ask          true -> a windowed or irreversible start is asked EVERY time, so the
                               tool refuses without --asked (PLAYBOOK §13 OPT-C)
  services.<name>.xvfb         true, or {"displays": [99, 109], "screen": "1920x1080x24", "args": [],
                               "env_drop": [], "platforms": ["linux"], "exe": "Xvfb", "x_dir": "/tmp"};
                               a platform off `platforms` runs the service as declared; `exe` is a
                               program on PATH or an argv list; `x_dir` is where every X server keeps
                               its lock and socket (the selftest points it at its own fixture)
  smoke                        the service names `smoke` runs (default: every service without `ask`)
  pid_file / deadline_s / logs_dir / root (default: the folder two above this file)
  logs_dir                     absent: the runner's, `<root>/tools/pb/verify.json`'s `logs_dir`, read by
                               start and smoke; unreadable, or naming none, they refuse naming both
                               files and nothing starts — never a silent `logs/`
In `cmd` and `env`, `${NAME}` and `${NAME:-default}` expand from the environment and `{tmpdir}`
expands to a throwaway directory this run creates and removes — which is how a boot smoke gets a
throwaway user-data folder (XDG_DATA_HOME on Linux, %APPDATA% on Windows) and never reads or writes
a real user's saved state.
"""
import argparse, concurrent.futures, contextlib, io, itertools, json, os, re, shutil, signal, socket, subprocess, sys, tempfile, time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
MANIFEST = Path(__file__).resolve().with_name('launch.json')
RUNNER = 'tools/pb/verify.json'  # under the root: the `logs_dir` a manifest naming none takes
ENVVAR = re.compile(r'\$\{([A-Za-z_][A-Za-z0-9_]*)(?::-([^}]*))?\}')
REPLACE_TRIES, REPLACE_WAIT_S = 6, 0.05  # a held pid file: the wait doubles 0.05 -> 0.8 s, 1.55 s in all (plan.py's)
RUN_ENV = 'PB_RUN'  # the run token the runner hands each command: `start` records it, `stop --same-run` matches it
GRACE_S = 5  # `stop`'s wait on a process the polite stop reached, before the kill
LOCK_WAIT_S = 30  # the records' lock, held by another launch.py for one read and one write: a bounded wait, then a verdict
PROC = Path('/proc/self/stat').is_file()  # Linux; a box without it (macOS, BSD) reads ps
XVFB = {'displays': [99, 109], 'screen': '1920x1080x24', 'args': [], 'env_drop': [], 'platforms': ['linux'],
        'exe': 'Xvfb', 'x_dir': '/tmp'}


class Unreadable(Exception):
    """The manifest cannot be read as a JSON object of services: a verdict, never a traceback."""


# ------------------------------------------------------------------ identity
def _win_start_time(pid):
    """The process creation FILETIME, via ctypes — no subprocess, ~0 ms (a PowerShell CIM query costs 1.7 s)."""
    try:
        import ctypes, ctypes.wintypes as wt

        class FILETIME(ctypes.Structure):
            _fields_ = [('lo', wt.DWORD), ('hi', wt.DWORD)]

        k32 = ctypes.WinDLL('kernel32', use_last_error=True)
        k32.OpenProcess.restype, k32.OpenProcess.argtypes = wt.HANDLE, [wt.DWORD, wt.BOOL, wt.DWORD]
        k32.GetProcessTimes.argtypes = [wt.HANDLE] + [ctypes.POINTER(FILETIME)] * 4
        k32.GetExitCodeProcess.argtypes = [wt.HANDLE, ctypes.POINTER(wt.DWORD)]
        handle = k32.OpenProcess(0x1000, False, pid)  # PROCESS_QUERY_LIMITED_INFORMATION
        if not handle:
            return None
        try:
            # A process someone still holds a handle to survives its own death as an object, and
            # OpenProcess keeps succeeding on it [measured on a Windows box: the selftest's own Popen
            # handle made a killed child read as alive]. STILL_ACTIVE is what separates the two, so
            # it is asked first.
            code = wt.DWORD()
            if not k32.GetExitCodeProcess(handle, ctypes.byref(code)) or code.value != 259:
                return None
            times = [FILETIME() for _ in range(4)]
            if not k32.GetProcessTimes(handle, *[ctypes.byref(t) for t in times]):
                return None
            return str((times[0].hi << 32) | times[0].lo)
        finally:
            k32.CloseHandle(handle)
    except Exception:  # no ctypes, no access, a hardened box: unreadable means we do not signal
        return None


def start_time(pid):
    """A value that changes when a pid is reused; None when it cannot be read -> refuse to signal."""
    if not isinstance(pid, int) or pid <= 0:
        return None
    if os.name != 'posix':
        return _win_start_time(pid)
    try:  # /proc/<pid>/stat, read past the comm field's own parentheses: state is 3, starttime 22
        raw = Path('/proc/%d/stat' % pid).read_text(encoding='utf-8', errors='replace')
        fields = raw[raw.rindex(')') + 2:].split()
        # An exited-but-not-waited zombie is gone — unless other threads of it still run (num_threads, 20):
        # its files and its port close with its LAST thread, not its main one [measured on a Linux box: a
        # stopped game's port still answered ~30 ms after « stopped », and the next service on it was refused].
        return None if fields[0] == 'Z' and int(fields[17]) < 2 else fields[19]
    except (OSError, ValueError, IndexError):
        if PROC:  # a box with /proc answers from it alone: one format, never compared against ps's
            return None
    try:
        out = subprocess.run(['ps', '-o', 'lstart=', '-p', str(pid)], capture_output=True, text=True)
        return out.stdout.strip() or None
    except OSError:
        return None


def alive(pid):
    return start_time(pid) is not None


def is_ours(entry):
    """The one predicate every signal goes through: recorded start time still matches the live one."""
    if not entry:
        return False
    live = start_time(entry.get('pid'))
    return live is not None and live == entry.get('start_time')


def pause(n):
    """The n-th wait of a poll: 10 ms doubling to 200 ms, so a fast child is seen at once and a slow
    one costs no busy loop."""
    time.sleep(min(0.2, 0.01 * 2 ** n))


def settle(entry, seconds):
    """True once `entry` is no longer ours (stopped, or its pid reused), polled for at most `seconds`."""
    began, n = time.monotonic(), 0
    while is_ours(entry):
        if time.monotonic() - began >= seconds:
            return False
        pause(n)
        n += 1
    return True


# ------------------------------------------------------------------ manifest
def pick_os(value):
    """{"posix": ..., "nt": ...} is read per-OS; anything else is returned as it stands."""
    if isinstance(value, dict) and value and set(value) <= {'posix', 'nt'}:
        return value.get(os.name)
    return value


def expand(text, tmpdir):
    text = str(text).replace('{tmpdir}', tmpdir or '')
    return ENVVAR.sub(lambda m: os.environ.get(m.group(1)) or (m.group(2) or ''), text)


def argv_for(svc, tmpdir):
    cmd = pick_os(svc.get('cmd'))
    return [expand(part, tmpdir) for part in cmd] if cmd else None


def env_for(svc, tmpdir):
    extra = pick_os(svc.get('env')) or {}
    env = dict(os.environ)
    env.update({k: expand(v, tmpdir) for k, v in extra.items()})
    return env


def ready_kind(svc):
    return svc.get('ready') or ('url' if svc.get('ready_url') else 'port' if svc.get('port') else 'exit')


def xvfb_recipe(svc):
    """The service's private-display recipe with its defaults filled in, or None: none declared, or
    this platform is off its list (the service then runs as declared — `cmd` per OS)."""
    raw = svc.get('xvfb')
    if not raw:
        return None
    recipe = dict(XVFB, **(raw if isinstance(raw, dict) else {}))
    return recipe if sys.platform in recipe['platforms'] else None


def own_group():
    """Popen keywords: POSIX, a session of its own (PGID == PID, so `stop`'s group signal is exact);
    Windows, a new process group."""
    if os.name == 'posix':
        return {'start_new_session': True}
    return {'creationflags': subprocess.CREATE_NEW_PROCESS_GROUP}


# ------------------------------------------------------------------ pid file
class WriteRefused(Exception):
    """A pid-file write that did not land: the file as it was, its temp gone. `Context.save()` keeps
    it for the verdict, which names the pid file — never a traceback."""


def insist(op, *args):
    """`op(*args)`, retried while it raises PermissionError — on Windows, another process holding the
    file without share-delete: an editor, an antivirus scan of the last write (a POSIX rename over an
    open file is never refused). REPLACE_TRIES tries, the wait doubling from REPLACE_WAIT_S — bounded,
    so a file that stays held gets a verdict, not a hang. The last refusal is raised. plan.py's retry."""
    for n in range(REPLACE_TRIES):
        try:
            return op(*args)
        except PermissionError:
            if n == REPLACE_TRIES - 1:
                raise
            time.sleep(REPLACE_WAIT_S * 2 ** n)


def dropped(tmp):
    """Remove a temp that never landed; False only when even `insist` cannot."""
    try:
        insist(os.unlink, tmp)
    except FileNotFoundError:
        pass
    except OSError:
        return False
    return True


@contextlib.contextmanager
def records_lock(path):
    """The pid file's lock for one read-modify-write: `<pid_file>.lock`, flock on POSIX, msvcrt on
    Windows — the OS drops it with a process that dies holding it, so no stale lock is ever left. Two
    runs each writing back the whole file they had read dropped each other's entries, and on the one
    shared temp tore it [measured in a project: 6 of 6 rounds bad, 20 of 20 clean after]. Held over
    LOCK_WAIT_S: WriteRefused naming the lock, the pid file unchanged."""
    path = Path(path)
    lock, began, n = path.with_name(path.name + '.lock'), time.monotonic(), 0
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(lock, 'a+b') as f:
        if os.name == 'posix':
            import fcntl
            take = lambda: fcntl.flock(f.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
            drop = lambda: fcntl.flock(f.fileno(), fcntl.LOCK_UN)
        else:
            import msvcrt
            take = lambda: (f.seek(0), msvcrt.locking(f.fileno(), msvcrt.LK_NBLCK, 1))
            drop = lambda: (f.seek(0), msvcrt.locking(f.fileno(), msvcrt.LK_UNLCK, 1))
        while True:
            try:
                take()
                break
            except OSError:
                if time.monotonic() - began >= LOCK_WAIT_S:
                    raise WriteRefused('pid file %s not written - its lock %s held over %d s by another '
                                       'process; it is unchanged, no temp left' % (path, lock, LOCK_WAIT_S)) from None
                pause(n)
                n += 1
        try:
            yield
        finally:
            drop()


def read_pids(path):
    try:
        return json.loads(Path(path).read_text(encoding='utf-8'))
    except (OSError, ValueError):
        return {}


def write_pids(path, data):
    """`data` to the pid file whole or not at all: `<pid_file>.tmp`, then one os.replace through
    `insist`. On any failure the temp is removed before the error leaves, and an OSError leaves as
    WriteRefused naming the pid file — a bare replace onto a held pid file was a traceback, no
    verdict, a leaked `.tmp` and the child just spawned left running unrecorded."""
    path = Path(path)
    tmp, replacing, began = path.with_name(path.name + '.tmp'), False, time.monotonic()
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        tmp.write_text(json.dumps(data, indent=2, sort_keys=True) + '\n', encoding='utf-8')
        replacing, began = True, time.monotonic()
        insist(os.replace, tmp, path)
    except BaseException as e:
        left = not dropped(tmp)
        if not isinstance(e, OSError):
            raise
        why = '%s: %s' % ('WinError %s' % e.winerror if getattr(e, 'winerror', None) else 'errno %s' % e.errno,
                          e.strerror or e)
        if replacing and isinstance(e, PermissionError):
            what = 'held open by another process: the replace was refused %d times over %.2f s (%s)' % (
                REPLACE_TRIES, time.monotonic() - began, why)
        else:
            what = '%s failed (%s)' % ('the replace' if replacing else 'writing its temp', why)
        raise WriteRefused('pid file %s not written - %s; it is unchanged, %s' % (
            path, what, 'its temp LEFT: %s' % tmp if left else 'no temp left')) from None


# ------------------------------------------------------------------ probes
def port_busy(port, host='127.0.0.1'):
    with socket.socket() as sock:
        sock.settimeout(0.5)
        return sock.connect_ex((host, int(port))) == 0


def port_unbindable(port, host='127.0.0.1'):
    """Why `port` cannot be bound here, else None. `port_busy` reads a port free when nothing ANSWERS a
    connect, and a socket that is bound and not listening (the source port of any outgoing connection)
    answers nothing: the service then starts, cannot listen, and the ready wait runs its whole deadline
    [measured in a project: 60 s, one loop of three red]. Bound the way a server binds — SO_REUSEADDR on
    POSIX only, where it is what a server sets; on Windows it would let a second socket in — and closed
    at once, never listened on."""
    with socket.socket() as sock:
        if os.name == 'posix':
            sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        try:
            sock.bind((host, int(port)))
        except OSError as exc:
            return exc.strerror or str(exc)
    return None


def take_port(svc):
    """(port, note) — the declared `port`, the note None; else, when it is held by a process we did not
    start, the first free one of the `port_next` ports above it, the note naming the step — or (None,
    the refusal). A held port is only ever stepped over: never reused, never signalled."""
    first, host = int(svc['port']), svc.get('host', '127.0.0.1')
    span = int(svc.get('port_next') or 0)
    last, why_first = min(first + span, 65535), None
    for port in range(first, last + 1):
        if port_busy(port, host):
            why = 'held by a process we did not start'
        else:
            bound = port_unbindable(port, host)
            if not bound:
                return port, (None if port == first else
                              'port %d %s - not reusing it, took %d' % (first, why_first, port))
            why = 'cannot be bound (%s) - held by a socket that is not listening' % bound
        why_first = why_first or why
    if span:
        return None, ('ports %d-%d all held by processes we did not start (listening, or bound and not '
                      'listening) - not reusing them, nothing started' % (first, last))
    return None, 'port %d %s - not reusing it, nothing started' % (first, why_first)


def with_port(svc, port):
    """The service with `{port}` in its strings (cmd, env, ready_url) read as the port taken: the one
    number the service binds and readiness is read on."""
    return json.loads(json.dumps(svc).replace('{port}', str(port)))


def url_ready(svc):
    import urllib.request
    try:
        with urllib.request.urlopen(svc['ready_url'], timeout=2) as response:
            body = json.loads(response.read().decode('utf-8', 'replace'))
    except Exception:
        return False
    key = svc.get('ready_key')
    if not key:
        return True
    if not isinstance(body, dict):  # a list or a bare value carries no key: not ready, never a crash
        return False
    return str(body.get(key)) in [str(v) for v in (svc.get('ready_values') or [])]


def forbidden(svc, log_path, since=0):
    """A line the service must not have printed: the `exit` kind's second half, and a `url` or `port`
    service's failure to listen before it is ready. Read from byte `since`, where the service's own
    output starts — the lines the tool wrote above it (its `$ <cmd>` echo) are never its output."""
    patterns = svc.get('ready_forbid') or []
    if not patterns:
        return None
    try:
        with open(log_path, 'rb') as handle:
            handle.seek(since)
            text = handle.read().decode('utf-8', 'replace')
    except OSError:
        return None
    for line in text.splitlines():
        for pattern in patterns:
            if re.search(pattern, line):
                return line.strip()[:160]
    return None


def terminate(pid, hard=False):
    """Signal the pid's whole group (POSIX) or tree (Windows), or a child outlives it — but NEVER a
    group the pid does not lead. `killpg(getpgid(pid))` signals whatever group the pid sits in, and a
    pid in its caller's group (a `stop` run bare from a script, `bash -c`, ssh) takes the caller with
    it: the selftest once SIGTERMed itself that way on Linux. So a leader's group, else the pid alone —
    the shell's `kill -- -PID || kill PID`, the leadership asked outright because killpg(pid) also
    reaches a group the pid has left. Every pid start_one records leads a session of its own.
    -> True when the signal was delivered: on Windows taskkill's exit code 0, never its words (they
    answer in the box's language) — a windowless process refuses the soft one (255; a gone pid 128)."""
    try:
        if os.name == 'posix':
            sig = signal.SIGKILL if hard else signal.SIGTERM
            if os.getpgid(pid) == pid:
                os.killpg(pid, sig)
            else:
                os.kill(pid, sig)
        else:
            return subprocess.run(['taskkill', '/PID', str(pid), '/T'] + (['/F'] if hard else []),
                                  capture_output=True).returncode == 0
    except (OSError, ProcessLookupError):
        return False
    return True


def end(entry):
    """Stop one identified process: its group, wait, then kill -> (still running, needed the kill).
    The 5 s grace is for a process the polite stop reached; one it never reached is killed at once,
    and only while it is still ours — a pid gone in between is neither waited on nor signalled."""
    hard = not settle(entry, GRACE_S if terminate(entry['pid']) else 0)
    if hard:
        terminate(entry['pid'], hard=True)
        settle(entry, 3)
    return is_ours(entry), hard


# ------------------------------------------------------------------ a private X display
def lock_pid(x_dir, n):
    """The pid an X server wrote into display n's lock file, or None."""
    with contextlib.suppress(OSError, ValueError):
        return int(Path(x_dir, '.X%d-lock' % n).read_text(encoding='ascii').strip())
    return None


def start_xvfb(name, recipe):
    """((display, Popen), None) for an Xvfb THIS call started, or (None, the refusal). A display with a
    lock file or a socket belongs to an X server we did not start, or to its leftovers: it is skipped,
    never reused, never signalled. Ready once the socket exists and the lock names our Xvfb's pid."""
    exe = recipe['exe']
    if isinstance(exe, list):
        argv = [str(part) for part in exe]
    else:
        found = shutil.which(str(exe))
        if not found:
            return None, '%s: no %s on PATH - the private display needs one (not started)' % (name, exe)
        argv = [found]
    x_dir, (lo, hi) = Path(recipe['x_dir']), recipe['displays']
    for n in range(int(lo), int(hi) + 1):
        sock = x_dir / '.X11-unix' / ('X%d' % n)
        if (x_dir / ('.X%d-lock' % n)).exists() or sock.exists():
            continue
        try:
            proc = subprocess.Popen(argv + [':%d' % n, '-screen', '0', str(recipe['screen']), '-nolisten', 'tcp'],
                                    stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
                                    stderr=subprocess.DEVNULL, **own_group())
        except OSError as exc:
            return None, '%s: could not start the X server (%s) (not started)' % (name, exc)
        began, k = time.monotonic(), 0
        while time.monotonic() - began < 5:
            if proc.poll() is not None:
                break  # another server took the display between our look and its start: the next one
            if sock.exists() and lock_pid(x_dir, n) == proc.pid:
                return (n, proc), None
            pause(k)
            k += 1
        terminate(proc.pid, hard=True)
        proc.wait()
    return None, '%s: no free X display in :%s-:%s (each has a lock or a socket) (not started)' % (name, lo, hi)


# ------------------------------------------------------------------ context
class Context:
    def __init__(self, args):
        try:
            self.manifest = json.loads(Path(args.manifest).read_text(encoding='utf-8-sig'))
        except (OSError, ValueError) as exc:
            raise Unreadable('manifest %s unreadable - %s' % (args.manifest, exc)) from None
        if not isinstance(self.manifest, dict) or not isinstance(self.manifest.get('services', {}), dict):
            raise Unreadable('manifest %s holds no object of services' % args.manifest)
        self.root = Path(self.manifest.get('root', ROOT))
        self.services = self.manifest.get('services', {})
        self.pid_file = self.root / self.manifest.get('pid_file', 'tools/pb/.launch.pid.json')
        self.where, given = args.manifest, self.manifest.get('logs_dir')
        # None until runner_logs(): a manifest naming no `logs_dir` takes the runner's, never `logs/`
        self.logs = Path(args.logs_dir) if args.logs_dir else self.root / given if given else None
        self.task = args.task or os.environ.get('PB_TASK')
        self.deadline = args.deadline or self.manifest.get('deadline_s', 90)
        self.pids = read_pids(self.pid_file)
        self.seen = json.loads(json.dumps(self.pids))  # the records as last read: `save` writes only what differs
        self.refused = []  # every pid-file write that did not land

    def runner_logs(self):
        """No --logs-dir and no manifest `logs_dir`: the runner's, read here — by start and smoke, before
        any service is touched. Unreadable, or naming none: Unreadable naming both files, never `logs/`."""
        if self.logs is not None:
            return
        runner = self.root / RUNNER
        try:
            found = json.loads(runner.read_text(encoding='utf-8-sig')).get('logs_dir')
        except (OSError, ValueError, AttributeError) as exc:
            raise Unreadable("no logs_dir in manifest %s, and the runner's %s is unreadable - %s"
                             % (self.where, runner, exc)) from None
        if not isinstance(found, str) or not found:
            raise Unreadable("no logs_dir in manifest %s, nor in the runner's %s" % (self.where, runner))
        self.logs = self.root / found

    def log_path(self, name):
        return self.logs / ('%s.launch.%s.log' % (self.task, name))

    def save(self):
        """True when the pid file took this run's changes to `self.pids` — the entries it set, changed
        or dropped since its last read — merged, under the records' lock, into the file as it is NOW:
        another run's entries are kept as that run left them. A refusal is kept, never raised: each
        caller decides what it means for its own process, and the verdict names the file."""
        try:
            with records_lock(self.pid_file):
                fresh = read_pids(self.pid_file)
                for name in set(self.pids) | set(self.seen):
                    if self.pids.get(name) != self.seen.get(name):
                        if name in self.pids:
                            fresh[name] = self.pids[name]
                        else:
                            fresh.pop(name, None)
                write_pids(self.pid_file, fresh)
            self.pids, self.seen = fresh, json.loads(json.dumps(fresh))
            return True
        except WriteRefused as e:
            self.refused.append(str(e))
            return False

    def reason(self, otherwise=None):
        """A verb's NO-GO reason: the first refused pid-file write, which names the file."""
        return self.refused[0] if self.refused else otherwise

    def names(self, wanted, for_smoke=False):
        if wanted:
            return [n for n in wanted if n in self.services], [n for n in wanted if n not in self.services]
        if for_smoke:
            declared = self.manifest.get('smoke')
            if declared:  # a name the manifest does not declare is a failure, never silently skipped
                return [n for n in declared if n in self.services], [n for n in declared if n not in self.services]
            return [n for n, s in self.services.items() if not s.get('ask')], []
        return list(self.services), []


NO_TASK = ('no --task: start and smoke write a log named by the task, so there is no shared one '
           '(`--task <ID>`, or $PB_TASK)')


# ------------------------------------------------------------------ the verbs
def start_one(ctx, name, asked, deadline=None):
    """Returns (ok, message). Nothing is spawned until every refusal arm has passed."""
    svc = ctx.services[name]
    if is_ours(ctx.pids.get(name)):
        return False, '%s: already running as pid %s - not restarting' % (name, ctx.pids[name]['pid'])
    if svc.get('ask') and not asked:
        return False, ('%s: windowed or irreversible, so the lead is asked EVERY time '
                       '(PLAYBOOK 13, OPT-C) - re-run with --asked once the go is given' % name)
    if not argv_for(svc, None):
        return False, '%s: no cmd for os %s' % (name, os.name)
    port, moved = svc.get('port'), None
    if port:
        port, moved = take_port(svc)
        if not port:
            return False, '%s: %s' % (name, moved)
        svc = with_port(svc, port)

    recipe = xvfb_recipe(svc)
    tmpdir = tempfile.mkdtemp(prefix='pb-launch-%s-' % name) if '{tmpdir}' in json.dumps(svc) else None
    argv, env, log_path = argv_for(svc, tmpdir), env_for(svc, tmpdir), ctx.log_path(name)
    deadline = deadline or svc.get('deadline_s') or ctx.deadline
    popen = dict(cwd=str((ctx.root / svc.get('cwd', '.')).resolve()), env=env,
                 stdin=subprocess.DEVNULL, stderr=subprocess.STDOUT, **own_group())
    display = xproc = None
    ctx.logs.mkdir(parents=True, exist_ok=True)
    with open(log_path, 'w', encoding='utf-8') as log:  # opened BEFORE anything is spawned (§4 Rule 4)
        log.write('# %s | launch %s | %s\n' % (ctx.task, name, time.strftime('%Y-%m-%dT%H:%M:%S%z')))
        if moved:
            log.write('# %s\n' % moved)
        if recipe:
            got, why = start_xvfb(name, recipe)
            if not got:
                log.write('# %s\n' % why)
                _clean_tmp({'tmpdir': tmpdir})
                return False, why
            display, xproc = got
            for key in ['WAYLAND_DISPLAY'] + [str(k) for k in recipe['env_drop']]:
                env.pop(key, None)
            env['DISPLAY'] = ':%d' % display
            argv[1:1] = [expand(a, tmpdir) for a in recipe['args']]
            log.write('# private X display :%d, its X server pid %d\n' % (display, xproc.pid))
        log.write('$ %s\n' % ' '.join(argv))
        log.flush()
        since = log.tell()  # the service's own output starts here: `forbidden` never reads the lines above
        try:
            proc = subprocess.Popen(argv, stdout=log, **popen)
        except OSError as exc:
            if xproc:
                terminate(xproc.pid, hard=True)
                xproc.wait()
            _clean_tmp({'tmpdir': tmpdir})
            return False, '%s: could not spawn (%s)' % (name, exc)
    entry = {'pid': proc.pid, 'start_time': start_time(proc.pid), 'cmd': argv, 'service': name,
             'log': str(log_path), 'tmpdir': tmpdir, 'started': time.strftime('%Y-%m-%dT%H:%M:%S%z')}
    if xproc:
        entry['xvfb'] = {'pid': xproc.pid, 'start_time': start_time(xproc.pid), 'display': display}
    if port:
        entry['port'] = port
    if os.environ.get(RUN_ENV):
        entry['run'] = os.environ[RUN_ENV]
    ctx.pids[name] = entry
    recorded = False
    try:
        recorded = ctx.save()
    finally:  # refused, or interrupted mid-retry: no `stop` could ever find it, so it dies here
        if not recorded:
            _unspawn(ctx, name, proc, entry, xproc)
    if not recorded:
        return False, '%s: pid %s spawned but its record was refused - stopped, nothing left running' % (
            name, proc.pid)
    # Read the start time BEFORE asking whether it finished, and the two answers cannot contradict:
    # a service of the `exit` kind can be done before we look, and "no start time" then means
    # FINISHED, not unidentifiable. Only a process that is still running and cannot be identified is
    # the dangerous one - it could never be stopped safely, so it is not left behind. The X server
    # has no such excuse: it was ready a moment ago, so an unreadable start time is unidentifiable.
    if (entry['start_time'] is None and proc.poll() is None) or (xproc and entry['xvfb']['start_time'] is None):
        _unspawn(ctx, name, proc, entry, xproc)
        ctx.save()
        return False, '%s: start time unreadable, so it could never be stopped safely - killed' % name

    kind, began, n = ready_kind(svc), time.monotonic(), 0
    while time.monotonic() - began < deadline:
        if kind == 'exit':
            if proc.poll() is not None:
                entry['exit'] = proc.returncode
                if not ctx.save():
                    return False, '%s: exited %d, but the pid file refused its record (log %s)' % (
                        name, proc.returncode, log_path)
                if proc.returncode != 0:
                    return False, '%s: exited %d (log %s)' % (name, proc.returncode, log_path)
                bad = forbidden(svc, log_path, since)
                if bad:
                    return False, '%s: forbidden line %r in its output (log %s)' % (name, bad, log_path)
                return True, '%s: ready - exit 0, %.1fs (log %s)' % (name, time.monotonic() - began, log_path)
        elif proc.poll() is not None:
            return False, '%s: died before ready, exit %s (log %s)' % (name, proc.returncode, log_path)
        else:
            early = forbidden(svc, log_path, since)  # its own failure to listen: a NO-GO now, not at the deadline
            if early:
                return False, '%s: forbidden line %r in its output before ready (log %s)' % (name, early, log_path)
            if url_ready(svc) if kind == 'url' else port_busy(port, svc.get('host', '127.0.0.1')):
                return True, '%s: ready on %s, %.1fs%s (log %s)' % (
                    name, svc.get('ready_url') or 'port %s' % port, time.monotonic() - began,
                    ' - ' + moved if moved else '', log_path)
        pause(n)
        n += 1
    return False, '%s: not ready within %ss (log %s)' % (name, deadline, log_path)


def stop_one(ctx, name):
    """Returns (ok, message). The ONLY place a RECORDED pid is signalled (`_unspawn` signals a Popen);
    the app first, then its private X server, each only when its start time still matches."""
    entry = ctx.pids.get(name)
    if not entry:
        return True, '%s: nothing recorded' % name
    ok, parts = True, []
    for label, rec in [('pid', entry)] + ([('its X server :%s, pid' % entry['xvfb'].get('display'),
                                            entry['xvfb'])] if entry.get('xvfb') else []):
        pid = rec.get('pid')
        if not is_ours(rec):
            parts.append('%s %s not signalled - %s' % (label, pid, 'gone' if start_time(pid) is None else
                                                       'a DIFFERENT process now (start time moved)'))
            continue
        still, hard = end(rec)
        ok = ok and not still
        parts.append('%s %s %s' % (label, pid, 'is STILL RUNNING after SIGKILL' if still else
                                   'stopped' + (' (needed SIGKILL)' if hard else '')))
    ctx.pids.pop(name, None)
    _clean_tmp(entry)
    if not ctx.save():
        return False, '%s: %s; the pid file refused to drop its entry' % (name, '; '.join(parts))
    return ok, '%s: %s' % (name, '; '.join(parts))


def _unspawn(ctx, name, proc, entry, xproc=None):
    """Kill the children this process spawned and still holds, and forget them. An unwaited Popen's
    pid cannot have been reused, so this is the one signal that needs no start-time match — the way to
    stop a child that could never be identified, or never be found (its record refused)."""
    for child in (proc, xproc):
        if child is not None:
            terminate(child.pid, hard=True)
            child.wait()
    ctx.pids.pop(name, None)
    _clean_tmp(entry)


def _clean_tmp(entry):
    """Only ever the throwaway directory this tool created for that service (§A.0: never a file)."""
    tmpdir = entry.get('tmpdir')
    if tmpdir and os.path.basename(tmpdir).startswith('pb-launch-'):
        shutil.rmtree(tmpdir, ignore_errors=True)


def finish(args, counts, failures=(), skips=(), lines=(), reason=None, extra=None):
    failures = list(failures)
    if failures and not reason:
        reason = '%d failure(s)' % len(failures)
    if args.json:
        print(json.dumps(dict(extra or {}, counts=counts, failures=failures, skips=list(skips),
                              verdict='NO-GO' if reason else 'GO', reason=reason)))
    else:
        for line in lines:
            print(line)
        print(', '.join('%s: %s' % kv for kv in counts.items()))
        for item in failures:
            print('FAIL ' + item)
        for item in skips:
            print('SKIP ' + item)
        print('=== NO-GO: %s ===' % reason if reason else '=== GO ===')
    return 1 if reason else 0


def cmd_start(args):
    ctx = Context(args)
    if not ctx.task:
        return finish(args, {'services': 0, 'ready': 0}, reason=NO_TASK)
    ctx.runner_logs()
    names, unknown = ctx.names(args.services)
    lines, failures = [], ['unknown service %r' % n for n in unknown]
    for name in names:
        ok, message = start_one(ctx, name, args.asked)
        lines.append(message)
        if not ok:
            failures.append(message)
    total = len(names) + len(unknown)
    ports = {n: ctx.pids[n]['port'] for n in names if is_ours(ctx.pids.get(n)) and ctx.pids[n].get('port')}
    return finish(args, {'services': total, 'ready': total - len(failures)}, failures, (), lines,
                  ctx.reason(None if total else 'no service selected'), {'ports': ports})


def cmd_stop(args):
    ctx = Context(args)
    run = os.environ.get(RUN_ENV)
    if args.same_run and not run:
        return finish(args, {'services': 0, 'stopped': 0},
                      reason='--same-run with no $%s: whose stack is unknown, so nothing is stopped' % RUN_ENV)
    names, unknown = ctx.names(args.services)
    lines, failures = [], ['unknown service %r' % n for n in unknown]
    for name in names:
        entry = ctx.pids.get(name)
        if args.same_run and entry and entry.get('run') != run:
            lines.append('%s: pid %s not started under this run - left alone' % (name, entry.get('pid')))
            continue
        ok, message = stop_one(ctx, name)
        lines.append(message)
        if not ok:
            failures.append(message)
    total = len(names) + len(unknown)
    return finish(args, {'services': total, 'stopped': total - len(failures)}, failures, (), lines,
                  ctx.reason(None if total else 'no service selected'))


def cmd_status(args):
    ctx = Context(args)
    lines, running = [], 0
    for name in ctx.services:
        entry = ctx.pids.get(name)
        if is_ours(entry):
            running += 1
            xv = entry.get('xvfb')
            lines.append('%s running pid %s since %s%s%s' % (
                name, entry['pid'], entry.get('started'), ' on port %s' % entry['port'] if entry.get('port') else '',
                ' on private X display :%s' % xv.get('display') if is_ours(xv) else ''))
        elif entry:
            lines.append('%s STALE entry pid %s - that pid is not ours any more' % (name, entry.get('pid')))
        else:
            lines.append('%s stopped' % name)
    return finish(args, {'services': len(ctx.services), 'running': running}, (), (), lines,
                  None if ctx.services else 'no service declared')


def cmd_list(args):
    ctx = Context(args)
    lines = []
    for name, svc in ctx.services.items():
        argv = argv_for(svc, '<tmpdir>')
        lines.append('%s | ready=%s%s%s | %s' % (name, ready_kind(svc), ' | ask' if svc.get('ask') else '',
                                                 ' | private X display' if xvfb_recipe(svc) else '',
                                                 ' '.join(argv) if argv else 'NOT RUN on os %s' % os.name))
    return finish(args, {'services': len(ctx.services)}, (), (), lines,
                  None if ctx.services else 'no service declared')


def cmd_smoke(args):
    """start -> ready -> stop -> counts -> verdict, and no child is left behind (§A.3). Only what this
    smoke started is stopped: a refusal spawned nothing, and an instance an earlier `start` began is
    left running and recorded."""
    ctx = Context(args)
    if not ctx.task:
        return finish(args, {'services': 0, 'ready': 0, 'failures': 1}, reason=NO_TASK)
    ctx.runner_logs()
    names, unknown = ctx.names(args.services, for_smoke=True)
    lines, failures, ready, ports = [], ['unknown service %r' % n for n in unknown], 0, {}
    for name in names:
        before = ctx.pids.get(name)
        ok, message = start_one(ctx, name, args.asked, args.deadline)
        lines.append(message)
        if ok:
            ready += 1
        else:
            failures.append(message)
        entry = ctx.pids.get(name)
        if entry is not None and entry is not before:  # this smoke's own spawn, and nothing else
            if entry.get('port'):
                ports[name] = entry['port']
            # stop_one fails for any process of the entry still ours after the kill: a survivor is its NO-GO
            stopped, stop_message = stop_one(ctx, name)
            lines.append(stop_message)
            if not stopped:
                failures.append(stop_message)
        if ctx.log_path(name).is_file():
            lines.append('%s: log %s' % (name, ctx.log_path(name)))
    return finish(args, {'services': len(names), 'ready': ready, 'failures': len(failures)},
                  failures, (), lines, ctx.reason(None if names else 'no smoke service declared'), {'ports': ports})


# ------------------------------------------------------------------ selftest
# The selftest's stand-in for Xvfb: `-c` code whose argv is <x_dir> :<n> -screen 0 <geometry>
# -nolisten tcp. Like an X server it refuses a display whose lock is held, writes the lock (its pid)
# and the socket, and removes both when it is signalled; it also writes `argv.<n>` (its pid and its
# arguments) so the selftest can check what it was given and that it is gone afterwards.
FAKE_X = '''import os, pathlib, signal, sys, time
x_dir, n = pathlib.Path(sys.argv[1]), int(sys.argv[2].lstrip(":"))
lock, sock = x_dir / (".X%d-lock" % n), x_dir / ".X11-unix" / ("X%d" % n)
if lock.exists():
    sys.exit(1)
sock.parent.mkdir(parents=True, exist_ok=True)
(x_dir / ("argv.%d" % n)).write_text("%d %s" % (os.getpid(), " ".join(sys.argv[2:])))
lock.write_text("%10d\\n" % os.getpid())
sock.write_text("")
def bye(*_):
    for path in (lock, sock):
        try:
            path.unlink()
        except OSError:
            pass
    os._exit(0)
signal.signal(signal.SIGTERM, bye)
time.sleep(60)
bye()
'''

# The throwaway web service: §A.3's `http.server` (its own `test()` entry, which `-m http.server` runs),
# serving its cwd on the port it is handed, after writing its own pid to the file it is handed — so a
# teardown is proven by the pid THIS run started, never by a port another run may hold. Like every
# stray here it ends by itself after 60 s, so a broken tool under a red arm leaves nothing for long.
SERVE = ('import http.server as h, os, pathlib, sys, threading; pathlib.Path(sys.argv[2]).write_text(str(os.getpid())); '
         'threading.Timer(60, os._exit, (0,)).start(); '
         'h.test(HandlerClass=h.SimpleHTTPRequestHandler, port=int(sys.argv[1]), bind="127.0.0.1")')

# Runs at once (L-66): one run of the tool at <argv 1>, loaded first and then held at a barrier — a file
# in the folder <argv 2>, waited for until <argv 4> are there — so the runs' reads and writes of the
# pid file overlap, never one finished before the next began; then main(<argv 5...>). Exit 3: no barrier.
CROWD = '''import importlib.util, pathlib, sys, time
sys.dont_write_bytecode = True
spec = importlib.util.spec_from_file_location("pb_launch_crowd", sys.argv[1])
tool = importlib.util.module_from_spec(spec)
spec.loader.exec_module(tool)
gate, began = pathlib.Path(sys.argv[2]), time.monotonic()
(gate / sys.argv[3]).write_text("")
while len(list(gate.iterdir())) < int(sys.argv[4]):
    if time.monotonic() - began > 20:
        sys.exit(3)
    time.sleep(0.001)
sys.exit(tool.main(sys.argv[5:]))
'''

# The stop's grace (L-69, L-70): end() of the tool at <argv 1> on a fresh sleeper of its own, its polite
# stop answered four ways — the real one, delivered (the sleeper then ends on its own, as a window
# closing would), refused with the pid still ours, refused with the pid gone in between. The grace is
# scaled to 2 s here; the cases count the calls and read the seconds against it, and `signalled`, the seconds
# spent inside the real signals (a taskkill run on Windows). Prints one JSON object.
STOPS = '''import importlib.util, json, os, subprocess, sys, time
sys.dont_write_bytecode = True
spec = importlib.util.spec_from_file_location("pb_launch_stops", sys.argv[1])
tool = importlib.util.module_from_spec(spec)
spec.loader.exec_module(tool)
tool.GRACE_S, real = 2, tool.terminate
def ends(how, lasts=60):
    proc = subprocess.Popen([sys.executable, "-c", "import time; time.sleep(%s)" % lasts], stdin=subprocess.DEVNULL,
                            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=os.name == "posix")
    entry, calls, spent = {"pid": proc.pid, "start_time": tool.start_time(proc.pid)}, [], []
    def answer(pid, hard=False):
        calls.append(hard)
        if hard or how == "real":
            at = time.monotonic()
            try:
                return real(pid, hard)
            finally:
                spent.append(time.monotonic() - at)
        if how == "gone":
            proc.kill()
            proc.wait()
        return how == "delivered"
    tool.terminate, began = answer, time.monotonic()
    try:
        still, hard = tool.end(entry)
    finally:
        tool.terminate, took = real, time.monotonic() - began
        if proc.poll() is None:
            proc.kill()
        proc.wait()
    return {"still": still, "hard": hard, "took": took, "calls": calls, "signalled": sum(spent)}
print(json.dumps({how: ends(how, 0.5 if how == "delivered" else 60) for how in ("real", "delivered", "refused", "gone")}))
'''
# A server whose main thread ends at once on SIGTERM while its last thread keeps the port 0.7 s more: the
# teardown of a many-threaded program (a GPU driver's), its beat made long and certain. argv: <port> <the
# number of Linux's exit(2), which ends the calling thread alone>.
LINGER_EXIT = {'x86_64': 60, 'aarch64': 93}.get(os.uname().machine) if sys.platform.startswith('linux') else None
LINGER = '''import ctypes, os, signal, socket, sys, threading, time
s = socket.socket()
s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
s.bind(("127.0.0.1", int(sys.argv[1])))
s.listen(50)
ending = threading.Event()
def last():
    ending.wait()
    time.sleep(0.7)
    os._exit(0)
threading.Thread(target=last).start()
def stop(*_):
    ending.set()
    ctypes.CDLL(None).syscall(ctypes.c_long(int(sys.argv[2])), ctypes.c_long(0))
signal.signal(signal.SIGTERM, stop)
while True:
    time.sleep(60)
'''


def selftest(args):
    """Red-armed (§A.0). Every refusal arm is planted, and every plant is proven STILL ALIVE after."""
    checks, failures, skips = [], [], []
    strays, kin, held = [], [], {}  # kin: plants' own children, no Popen here holds them; held: reserved ports

    def check(name, ok, why=None):
        """`why` (a callable, read only on a failure) says which term failed, so a red under load is measured."""
        checks.append(name)
        if not ok:
            failures.append(name + (' - ' + why() if why else ''))

    # Read a result the way a BROKEN tool might have left it. A selftest that indexes its way into
    # a missing key dies with a traceback and no verdict line - which is exactly what happened on
    # two plants before these existed, and what §4 Rule 4 forbids a runner to do. A missing answer
    # must become a NAMED failed check, never an exception.
    counts = lambda out: (out.get('counts') or {})
    failed = lambda out: ' '.join(out.get('failures') or [])
    recorded = lambda name: (read_pids(tmp / pid_file).get(name) or {})

    def spawn(code, *argv, cwd=None):
        # POSIX: a session of its own, PGID == PID, as every pid start_one records. A plant sharing
        # this run's group once made CONTROL's `stop` SIGTERM the selftest itself.
        proc = subprocess.Popen([sys.executable, '-c', code] + [str(a) for a in argv], stdout=subprocess.DEVNULL,
                                stderr=subprocess.DEVNULL, stdin=subprocess.DEVNULL, cwd=cwd,
                                start_new_session=os.name == 'posix')
        strays.append(proc)
        return proc

    def lives(proc):
        """`proc` is still running 0.3 s on — a group member only DYING must not read alive."""
        try:
            proc.wait(timeout=0.3)
        except subprocess.TimeoutExpired:
            return True
        return False

    def waited(read, seconds=5):
        """`read()`'s first answer that is not None, polled for at most `seconds`; else None."""
        began, n = time.monotonic(), 0
        while time.monotonic() - began < seconds:
            with contextlib.suppress(OSError, ValueError):
                got = read()
                if got is not None:
                    return got
            pause(n)
            n += 1
        return None

    def ended(pid):
        """`pid` reads gone within 2 s: a process the tool just stopped can still be exiting, or waiting
        to be reaped, for a beat after the tool returns; a leak (every stray here lives 60 s) does not end."""
        return pid is not None and waited(lambda: True if start_time(pid) is None else None, 2) is True

    # A port NUMBER is not an identity. reserve() KEEPS the bound socket, so no concurrent caller -
    # here or in another selftest - is handed the same number. Two runs handed one port saw each other's
    # child: a false NO-GO under a parallel loop, never alone. On Linux the reservation is SO_REUSEADDR
    # and never listens, so the service's own server (http.server sets SO_REUSEADDR too) binds and
    # listens beside it while the number stays taken for the whole run; elsewhere, where SO_REUSEADDR
    # means something else, release() closes it at the instant the port goes to a child.
    share = sys.platform.startswith('linux')

    def reserve():
        sock = socket.socket()
        if share:
            sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        sock.bind(('127.0.0.1', 0))
        held[sock.getsockname()[1]] = sock
        return sock.getsockname()[1]

    def release(port):
        sock = None if share else held.pop(port, None)
        if sock is not None:
            sock.close()
        return port

    def served(port, root=None):
        return {'cmd': [sys.executable, '-c', SERVE, str(port), str((root or tmp) / ('web.%s.pid' % port))],
                'port': port, 'deadline_s': 20}

    def server_pid(port, root=None):
        return waited(lambda: int(((root or tmp) / ('web.%s.pid' % port)).read_text(encoding='utf-8')), 2)

    sleep = 'import time; time.sleep(%d)'
    say = lambda out, code=0: [sys.executable, '-c',
                               'import sys; print(%r); sys.exit(%d)' % (out, code)]
    # NOT TemporaryDirectory: a plant that breaks the guard leaves a child alive, that child holds
    # its own log open, and on Windows the context manager's teardown then raises PermissionError —
    # so the tool died with a traceback and NO verdict line, which is the one thing §4 Rule 4 does
    # not allow a runner to do [measured on a Windows box, by a planted-bug campaign, on the
    # port-probe and never-signal plants]. The fixture is torn down by hand instead, after every
    # process is accounted for, and a leftover is a NAMED check failure.
    tmp, pid_file = Path(tempfile.mkdtemp(prefix='launch_selftest_')), 'pids.json'
    pool = None  # the probes' threads (below): every one is done before the sweep in `finally`
    try:
        echoed = {'cmd': [sys.executable, '-c', 'import os, sys; print(os.environ["PB_TEST_DIR"]);'
                                                ' sys.exit(0)'],
                  'ready': 'exit', 'ready_forbid': ['SCRIPT ERROR'],
                  'env': {'PB_TEST_DIR': '{tmpdir}'}, 'deadline_s': 20}
        windowed = {'cmd': say('never'), 'ready': 'exit', 'ask': True}

        def cli(manifest, *argv, env=None, task='ST', tool=__file__):
            """The real CLI, in its own process: the pid file and the guard are the subject. `tool` is
            this file, or a planted copy of it (the source plants below)."""
            try:
                done = subprocess.run([sys.executable, str(tool), '--manifest', str(manifest)]
                                      + (['--task', task] if task else []) + list(argv),
                                      capture_output=True, text=True, timeout=60, env=env)
            except subprocess.TimeoutExpired:
                return None, ''
            return done.returncode, done.stdout + done.stderr[-300:]

        def manifest(services, root=tmp, **extra):
            path = root / 'launch.json'
            path.write_text(json.dumps(dict({'services': services, 'pid_file': pid_file,
                                             'logs_dir': 'logs', 'root': str(root)}, **extra)))
            return path

        def run(services, *argv, env=None, task='ST', tool=__file__, root=tmp, **extra):
            code, text = cli(manifest(services, root, **extra), *argv, '--json', env=env, task=task, tool=tool)
            try:
                return code, json.loads(text.splitlines()[0])
            except (ValueError, IndexError):
                return code, {'counts': {}, 'failures': [text[-300:]], 'reason': 'no json'}

        # --- eight features, each a probe run twice: on this file, where its every check must pass, and
        # on a copy carrying a SOURCE PLANT (below), where one at least must fail — a plant that stays
        # green is a check that cannot fail. Every port is bound by the process that holds it, so its
        # number never passes through a hand-off window. Each run has a fixture folder of its own (its
        # manifest, pid file, logs and runner's manifest), so the seventeen runs go side by side: the planted
        # waits (`bound_port_waited`, `forbid_read_late`, `stop_grace_always`) are each one wait, not their sum.
        seq = itertools.count(1)  # one `next` is atomic across the threads

        def holder(listen, pair=False):
            """A process this tool did not start, holding a port (and the one above it with `pair`), bound
            and listening or bound alone -> (its Popen, the first port, its start time)."""
            said = tmp / ('held.%d' % next(seq))
            proc = spawn('import socket, sys, time\n'
                         'while True:\n'
                         '    a, b = socket.socket(), socket.socket(); a.bind(("127.0.0.1", 0)); p = a.getsockname()[1]\n'
                         '    if not %r:\n'
                         '        break\n'
                         '    try:\n'
                         '        b.bind(("127.0.0.1", p + 1)); break\n'
                         '    except (OSError, OverflowError):\n'
                         '        a.close(); b.close()\n'
                         'if %r:\n'
                         '    a.listen(5)\n'
                         '    if %r:\n'
                         '        b.listen(5)\n'
                         'open(sys.argv[1], "w").write(str(p)); time.sleep(60)' % (pair, listen, pair), said)
            return proc, waited(lambda: int(said.read_text(encoding='utf-8'))), start_time(proc.pid)

        def still(proc, born):
            """The holder alive after the call, and the SAME process: its start time unmoved."""
            return proc.poll() is None and born is not None and start_time(proc.pid) == born

        def scrub(root):
            """After a probe: what it left recorded is stopped and dropped (a planted tool spawns what the
            real one refuses) — only ever an entry of the probe's own pid file."""
            for entry in read_pids(root / pid_file).values():
                if is_ours(entry):
                    terminate(entry['pid'], hard=True)
                    settle(entry, 3)
                _clean_tmp(entry)

        def probe_logs(tool, root):
            """L-63: no `logs_dir` in the manifest takes the runner's; no runner's, a refusal naming it."""
            runner = root / RUNNER
            runner.parent.mkdir(parents=True, exist_ok=True)
            runner.write_text(json.dumps({'logs_dir': 'mlogs'}), encoding='utf-8')
            plain = root / 'plain.json'
            plain.write_text(json.dumps({'services': lone, 'pid_file': pid_file, 'root': str(root)}))
            code, text = cli(plain, 'smoke', task='RUN1', tool=tool)
            first = (code == 0 and (root / 'mlogs' / 'RUN1.launch.lone.log').is_file()
                     and not (root / 'logs' / 'RUN1.launch.lone.log').exists())
            runner.unlink()
            code, text = cli(plain, 'smoke', task='RUN2', tool=tool)
            return [("no logs_dir in the manifest: the runner's verify.json names the log folder, never logs/", first),
                    ("PLANT no logs_dir and no runner's verify.json: smoke REFUSED naming it, no log, nothing recorded",
                     code == 1 and str(runner) in text and 'Traceback' not in text
                     and not list(root.rglob('RUN2.*')) and 'lone' not in read_pids(root / pid_file))]

        def probe_lock(tool, root):
            """QW-1: the lock left beside the pid file is the file the annex's `.gitignore` line names, and
            with that line git reads it ignored — never a file a task touched, never one `git add -A` carries."""
            line = 'tools/pb/.launch.pid.json.lock'  # the line §A.3 and the TH template teach
            (root / 'launch.json').write_text(json.dumps({'services': {'boot': echoed}, 'logs_dir': 'logs',
                                                          'root': str(root)}))  # no pid_file: the tool's default
            code, text = cli(root / 'launch.json', 'smoke', tool=tool)
            result = [('QW-1 a smoke with the default pid file leaves its lock at `%s`, the line the annex ignores' % line,
                       code == 0 and (root / line).is_file())]
            if shutil.which('git'):
                def ignored(rules):
                    (root / '.gitignore').write_text(rules, encoding='utf-8')
                    return subprocess.run(['git', 'check-ignore', '-q', line], cwd=str(root),
                                          capture_output=True).returncode == 0
                subprocess.run(['git', 'init', '-q'], cwd=str(root), capture_output=True)
                result += [('QW-1 with that line in the .gitignore, git reads the lock ignored', ignored(line + '\n')),
                           ('PLANT QW-1 a .gitignore without the line: git reads the lock NOT ignored',
                            not ignored('# no lock line\n'))]
            return result

        # a server that cannot open its port and keeps running, as one that retries: a tool that spawns it
        # on a bound port waits for it to the deadline
        retries = ('import socket, sys, time\ns = socket.socket()\ntry:\n    s.bind(("127.0.0.1", int(sys.argv[1])))'
                   '\n    s.listen(5)\nexcept OSError:\n    pass\ntime.sleep(60)')

        def probe_bound(tool, root):
            """L-64: a port bound and not listening — no connect answers there — is refused before a spawn."""
            bound, bport, born = holder(listen=False)
            # « At once » is « before the deadline a spawned service would be waited to » — the planted
            # `bound_port_waited` waits it whole. On Windows a connect to a port nobody listens on is not
            # reset at once: `port_busy` runs its 0.5 s timeout out, and the CLI alone takes 0.74-0.82 s,
            # past 1 s under this selftest's parallel probes [measured on a Windows box] — so the deadline
            # there is 5 s. POSIX unchanged.
            deadline = 1 if os.name == 'posix' else 5
            began = time.monotonic()
            code, out = run({'web': {'cmd': [sys.executable, '-c', retries, str(bport or 1)],
                                     'port': bport or 1, 'deadline_s': deadline}}, 'start', tool=tool, root=root)
            result = [('PLANT bound, not listening: start REFUSES at once, naming the port, nothing started or recorded',
                       bport is not None and code == 1 and 'cannot be bound' in failed(out)
                       and 'port %d ' % bport in failed(out) and time.monotonic() - began < deadline
                       and read_pids(root / pid_file) == {}),
                      ('PLANT bound, not listening: the holder is STILL ALIVE, the same process', still(bound, born))]
            bound.kill()
            bound.wait()
            return result

        def probe_forbid(tool, root):
            """L-64: a port service's `ready_forbid` line before ready is a NO-GO at once; the tool's own
            `$ <cmd>` echo above the service's output is never read as it."""
            line = 'ERROR: pb-ready: cannot listen\n'.encode('utf-8').hex()  # in hex: its cmd never carries it
            code, out = run({'web': {'cmd': [sys.executable, '-c', 'import sys, time; sys.stdout.buffer.write('
                                             'bytes.fromhex(%r)); sys.stdout.flush(); time.sleep(60)' % line],
                                     'port': release(reserve()), 'ready_forbid': ['cannot listen'],
                                     'deadline_s': 2}}, 'smoke', tool=tool, root=root)
            early = code == 1 and 'before ready' in failed(out) and read_pids(root / pid_file) == {}
            code, out = run({'web': dict(served(release(reserve())), ready_forbid=['import http'])}, 'smoke',
                            tool=tool, root=root)
            return [('PLANT a port service that prints its failure to listen: NO-GO from its log, not at the deadline',
                     early),
                    ("CONTROL a ready_forbid pattern in the service's own command line: its echo is not its output, GO",
                     code == 0 and counts(out) == {'services': 1, 'ready': 1, 'failures': 0})]

        def probe_next(tool, root):
            """L-65, L-67: a held port is stepped over to the next free one of `port_next`, never reused or
            signalled — over start, status, stop and smoke, the holder the same process after each."""
            foreign, fport, born = holder(listen=True, pair=True)
            res = []
            code, out = run({'web': dict(served(fport or 1, root), port_next=1)}, 'start', tool=tool, root=root)
            res.append(('PLANT foreign ports, every one within port_next held: start REFUSES naming them, '
                        'nothing recorded, the holder STILL ALIVE',
                        fport is not None and code == 1 and 'all held' in failed(out)
                        and read_pids(root / pid_file) == {} and still(foreign, born)))
            nextdoor = {'web': dict(served('{port}', root), port=fport or 1, port_next=10)}
            code, out = run(nextdoor, 'start', tool=tool, root=root)
            web = read_pids(root / pid_file).get('web') or {}
            took = web.get('port')
            log = root / 'logs' / 'ST.launch.web.log'
            res.append(('PLANT foreign ports, port_next 10: start TAKES the next free port above them, the holder '
                        'STILL ALIVE', fport is not None and code == 0 and isinstance(took, int)
                        and fport + 2 <= took <= fport + 10 and is_ours(web) and still(foreign, born)))
            res.append(('PLANT foreign ports: one number - the port the service bound, the recorded one, '
                        "start --json's ports and the log's note",
                        isinstance(took, int) and server_pid(took, root) == web.get('pid') and port_busy(took)
                        and (out.get('ports') or {}).get('web') == took and log.is_file()
                        and 'took %d' % took in log.read_text(encoding='utf-8')))
            code, text = cli(manifest(nextdoor, root), 'status', tool=tool)
            res.append(('PLANT foreign ports: status names the port taken, the holder STILL ALIVE',
                        code == 0 and 'on port %s\n' % took in text and still(foreign, born)))
            code, out = run(nextdoor, 'stop', tool=tool, root=root)
            res.append(('PLANT foreign ports: stop ends what it took, the holder STILL ALIVE, nothing recorded',
                        code == 0 and ended(web.get('pid')) and still(foreign, born)
                        and read_pids(root / pid_file) == {}))
            code, out = run(nextdoor, 'smoke', tool=tool, root=root)
            took = (out.get('ports') or {}).get('web')
            res.append(('PLANT foreign ports: smoke takes the next port too, names it, leaves nothing behind, '
                        'the holder STILL ALIVE',
                        code == 0 and counts(out) == {'services': 1, 'ready': 1, 'failures': 0}
                        and isinstance(took, int) and fport + 2 <= took <= fport + 10 and not port_busy(took)
                        and read_pids(root / pid_file) == {} and still(foreign, born)))
            foreign.kill()
            foreign.wait()
            return res

        def probe_crowd(tool, root):
            """L-66: eight runs at once on one pid file, each held at a barrier until all eight are loaded,
            so no run reads and writes before another began — each keeps the others' records, and each
            stop signals the one pid its own start recorded."""
            crowd = ['p%d' % i for i in range(8)]
            ports = {n: release(reserve()) for n in crowd}
            path = manifest({n: served(ports[n], root) for n in crowd}, root)

            def at_once(verb):
                """-> ({run: exit code, None past 60 s}, {run: what it printed}, the seconds until all ended)."""
                gate = root / ('gate.%s' % verb)
                gate.mkdir()
                procs, began = [], time.monotonic()
                for n in crowd:  # its output kept, so a red check names what the run itself said
                    with open(root / ('crowd.%s.%s.out' % (verb, n)), 'wb') as sink:
                        procs.append(subprocess.Popen([sys.executable, '-c', CROWD, str(tool), str(gate), n,
                                                       str(len(crowd)), '--manifest', str(path), '--task', 'ST',
                                                       verb, n], stdin=subprocess.DEVNULL, stdout=sink,
                                                      stderr=subprocess.STDOUT))
                strays.extend(procs)
                codes = {}
                for n, proc in zip(crowd, procs):
                    try:
                        codes[n] = proc.wait(timeout=60)
                    except subprocess.TimeoutExpired:
                        codes[n] = None
                said = {}
                for n in crowd:
                    with contextlib.suppress(OSError):
                        said[n] = (root / ('crowd.%s.%s.out' % (verb, n))).read_text(encoding='utf-8', errors='replace')
                return codes, said, time.monotonic() - began

            def why(codes, said, took, more):
                """A red check's own measure: each condition that failed, for which run — never one folded
                boolean. Empty when every condition held, so a green label is unchanged."""
                bad = {n: c for n, c in codes.items() if c != 0}
                parts = (['exit codes %s (3: no barrier in 20 s, None: past 60 s)' % bad] if bad else []) + more
                for n in sorted(bad):
                    lines = [s.strip() for s in said.get(n, '').splitlines() if s.strip()]
                    told = [s for s in lines if s.startswith(('FAIL ', '=== NO-GO'))] or lines[-1:]
                    parts.append('%s said %r' % (n, ' | '.join(told)[:240]))
                return (' - RED: %s; all ended in %.1f s' % ('; '.join(parts), took)) if parts else ''

            codes, said, took = at_once('start')
            pids = read_pids(root / pid_file)
            servers = {n: server_pid(ports[n], root) for n in crowd}
            alive_at = [{'pid': p, 'start_time': start_time(p)} for p in servers.values() if p]
            missing, extra = sorted(set(crowd) - set(pids)), sorted(set(pids) - set(crowd))
            unlike = ['%s recorded pid %s (ours: %s), its server wrote %s' % (
                n, pids[n].get('pid'), is_ours(pids[n]), servers[n]) for n in crowd
                if n in pids and not (is_ours(pids[n]) and pids[n].get('pid') == servers[n])]
            more = ((['records missing %s' % missing] if missing else []) + (['records extra %s' % extra] if extra else [])
                    + (['%d not its server\'s: %s' % (len(unlike), ', '.join(unlike))] if unlike else []))
            res = [('8 starts at once on one pid file, held at a barrier: each GO, every record kept, each the pid '
                    'its own server wrote' + why(codes, said, took, more),
                    list(codes.values()) == [0] * len(crowd) and not missing and not extra and not unlike)]
            codes, said, took = at_once('stop')
            left, gone = read_pids(root / pid_file), lambda rec: start_time(rec['pid']) is None
            # one 2 s wait for them all (ended()'s), never 2 s each: a planted run leaves all eight alive
            lived = [] if waited(lambda: True if all(gone(r) for r in alive_at) else None, 2) else \
                [rec['pid'] for rec in alive_at if not gone(rec)]
            more = ((['records left %s' % sorted(left)] if left else [])
                    + (['%d server(s) alive at the start' % len(alive_at)] if len(alive_at) != len(crowd) else [])
                    + (['servers still alive %s' % lived] if lived else []))
            res.append(('8 stops at once on one pid file: each GO, no record left, every server ended'
                        + why(codes, said, took, more),
                        list(codes.values()) == [0] * len(crowd) and not left
                        and len(alive_at) == len(crowd) and not lived))
            for rec in alive_at:  # a planted run's unrecorded servers: started by this probe, still the same process
                if is_ours(rec):
                    terminate(rec['pid'], hard=True)
            return res

        def probe_same_run(tool, root):
            """A run's own stack: `start` records `$PB_RUN` as the entry's `run`; `stop --same-run` stops only
            the caller's run's entries, leaves another run's and an older record (no `run`) alone, and is
            refused with no `$PB_RUN`; `stop` without the flag stops every entry, as before."""
            bare = {k: v for k, v in os.environ.items() if k != RUN_ENV}
            under = lambda token: dict(bare, **{RUN_ENV: token})
            trio = ('mine', 'theirs', 'older')
            path = manifest({n: served(release(reserve()), root) for n in trio}, root)
            codes = [cli(path, 'start', n, env=env, tool=tool)[0]
                     for n, env in zip(trio, (under('run-1'), under('run-2'), bare))]
            recs = read_pids(root / pid_file)
            rec = lambda n: recs.get(n) or {}
            result = [("start records $PB_RUN as the entry's run; with none, no run - an older record's shape",
                       codes == [0, 0, 0] and rec('mine').get('run') == 'run-1' and rec('theirs').get('run') == 'run-2'
                       and 'run' not in rec('older') and all(is_ours(rec(n)) for n in trio))]
            code, text = cli(path, 'stop', *trio, '--same-run', env=bare, tool=tool)
            result.append(('PLANT stop --same-run with no $PB_RUN: REFUSED naming it, nothing stopped or dropped',
                           code == 1 and '--same-run with no $PB_RUN' in text and 'Traceback' not in text
                           and all(is_ours(rec(n)) for n in trio) and sorted(read_pids(root / pid_file)) == sorted(trio)))
            code, text = cli(path, 'stop', *trio, '--same-run', env=under('run-1'), tool=tool)
            left = read_pids(root / pid_file)
            result.append(("stop --same-run stops only its own run's entry; another run's and an older record are "
                           "left alone, said, alive and recorded",
                           code == 0 and ended(rec('mine').get('pid')) and 'mine' not in left
                           and all(is_ours(rec(n)) and n in left
                                   and '%s: pid %s not started under this run - left alone' % (n, rec(n).get('pid')) in text
                                   for n in ('theirs', 'older'))))
            code, text = cli(path, 'stop', 'theirs', 'older', env=under('run-1'), tool=tool)
            result.append(('CONTROL stop without --same-run stops every entry named, as before, an older record included',
                           code == 0 and ended(rec('theirs').get('pid')) and ended(rec('older').get('pid'))
                           and read_pids(root / pid_file) == {}))
            return result

        def probe_stop(tool, root):
            """L-69, L-70: the stop's grace is for a process the polite stop reached; one it never reached
            is killed at once while still ours, never waited on — and a pid gone in between is neither."""
            done = subprocess.run([sys.executable, '-c', STOPS, str(tool)], capture_output=True, text=True,
                                  timeout=60, cwd=str(root))
            try:
                got = json.loads(done.stdout.splitlines()[-1])
            except (ValueError, IndexError):
                got = {}
            case = lambda how: got.get(how) or {'still': True, 'hard': None, 'took': 99, 'calls': None}
            real, sent, refused, gone = case('real'), case('delivered'), case('refused'), case('gone')
            # On Windows a real signal is a taskkill run — 0.36-1 s each, a tree walk, slower under this
            # selftest's own parallel probes [measured on a Windows box: `real` 1.09-2.32 s end to end for
            # two runs] — so what grades the grace there is the time end() spent OUTSIDE its signals: ~0 when
            # it is skipped, the whole grace (STOPS' GRACE_S, 2 s) when it is waited. POSIX signals cost
            # nothing, and its bounds stay end to end.
            idle = lambda c: c['took'] - (c.get('signalled') or 0) if os.name == 'nt' else c['took']
            if os.name == 'nt':
                first = ('a windowless sleeper: its soft taskkill refused, end() skips the grace - killed at once',
                         not real['still'] and real['hard'] and idle(real) < 1.5 and real['calls'] == [False, True])
            else:
                first = ('a sleeper: SIGTERM honoured, end() returns at once, no kill',
                         not real['still'] and not real['hard'] and real['took'] < 1.5 and real['calls'] == [False])
            return [first,
                    ('CONTROL a soft stop delivered (a windowed process closing on its WM_CLOSE): end() waits on it, '
                     'no kill', not sent['still'] and not sent['hard'] and 0.3 < sent['took'] < 2
                     and sent['calls'] == [False]),
                    ('PLANT a soft stop refused, the pid still ours: killed at once, never the grace',
                     not refused['still'] and refused['hard'] and idle(refused) < 1.5
                     and refused['calls'] == [False, True]),
                    ('PLANT a soft stop refused and the pid gone in between: end() never kills it, never waits',
                     not gone['still'] and not gone['hard'] and gone['took'] < 1.5 and gone['calls'] == [False])]

        def probe_linger(tool, root):
            """A stopped service is gone with its LAST thread: « stopped » is said once its port is free, so
            the next service on that port is never refused for the one just stopped."""
            port = reserve()
            lingers = {'web': {'cmd': [sys.executable, '-c', LINGER, str(port), str(LINGER_EXIT)],
                               'port': port, 'deadline_s': 20}}
            code, out = run(lingers, 'start', tool=tool, root=root)
            web = read_pids(root / pid_file).get('web')
            up = code == 0 and is_ours(web)
            code, out = run(lingers, 'stop', tool=tool, root=root)
            free = not port_busy(port)  # read first: the beat is short
            result = [('PLANT the main thread gone, the last one still holding the port: stop waits for it, no kill',
                       up and code == 0 and free and ended(web['pid']) and read_pids(root / pid_file) == {})]
            code, out = run({'web': served(port, root)}, 'smoke', tool=tool, root=root)
            return result + [('CONTROL the next service on that port, straight behind: GO',
                              code == 0 and counts(out) == {'services': 1, 'ready': 1, 'failures': 0})]

        # The SOURCE PLANTS: one line of the tool above its selftest, changed in a copy the probe then runs.
        # The copy must still run (`list` GO), and its anchor must sit there exactly once, else the plant is
        # stale — a red check either way, never a plant that silently arms nothing.
        plants = (  # name · the text the plant changes · what it becomes · the probe that must go red
            ('silent_logs_fallback', "args.manifest, self.manifest.get('logs_dir')",
             "args.manifest, self.manifest.get('logs_dir', 'logs')", probe_logs),
            ('bound_port_waited', 'bound = port_unbindable(port, host)', 'bound = None', probe_bound),
            ('forbid_read_late', 'early = forbidden(svc, log_path, since)', 'early = None', probe_forbid),
            ('forbid_reads_echo', 'handle.seek(since)', 'handle.seek(0)', probe_forbid),
            ('launch_next_port_off', "span = int(svc.get('port_next') or 0)", 'span = 0', probe_next),
            ('merge_as_last_read', 'fresh = read_pids(self.pid_file)', 'fresh = json.loads(json.dumps(self.seen))',
             probe_crowd),
            ('stop_grace_always', "GRACE_S if terminate(entry['pid']) else 0", "(terminate(entry['pid']), GRACE_S)[1]",
             probe_stop),
            ('lock_name_moved', "path.with_name(path.name + '.lock')", "path.with_name(path.name + '.lck')", probe_lock),
            ('same_run_ignored', "if args.same_run and entry and entry.get('run') != run:", 'if False:', probe_same_run),
        )
        if LINGER_EXIT:
            plants += (('last_thread_unread', "fields[0] == 'Z' and int(fields[17]) < 2", "fields[0] == 'Z'", probe_linger),)
        else:
            skips.append('a service whose last thread outlives its main one: Linux on x86_64 or aarch64 only - NOT RUN')
        source = Path(__file__).read_text(encoding='utf-8')
        cut = re.search(r'^# -+ selftest$', source, re.M)
        head = source[:cut.start()] if cut else ''

        def probed(probe, name=None, old=None, new=None):
            """One run in a fixture folder of its own -> (did the tool run, [(label, ok)]); a plant whose
            anchor is not in the tool exactly once runs nothing: (False, None)."""
            root, tool = tmp / ('fx.%s' % (name or probe.__name__)), __file__
            root.mkdir()
            if name:
                if head.count(old) != 1:
                    return False, None
                tool = root / ('launch_%s.py' % name)
                tool.write_text(head.replace(old, new) + source[cut.start():], encoding='utf-8')
                if cli(manifest({'boot': echoed}, root), 'list', tool=tool)[0] != 0:
                    return False, None
            try:
                return True, probe(tool, root)
            finally:
                scrub(root)

        lone = {'lone': dict(echoed, cmd=say('lone ran'))}
        probes = (probe_crowd, probe_stop, probe_same_run, probe_logs, probe_bound, probe_forbid, probe_next,
                  probe_lock) + ((probe_linger,) if LINGER_EXIT else ())  # the longest first
        pool = concurrent.futures.ThreadPoolExecutor(len(probes) + len(plants))  # shut down in the `finally`
        clean = [pool.submit(probed, p) for p in probes]
        armed = [(name, pool.submit(probed, probe, name, old, new)) for name, old, new, probe in plants]

        # --- the clean fixture: §A.3's own http.server service, start -> ready -> stop
        port = release(reserve())
        code, out = run({'web': served(port)}, 'smoke')
        check('clean port service: smoke GO, ready 1/1',
              code == 0 and counts(out) == {'services': 1, 'ready': 1, 'failures': 0})
        pid = server_pid(port)
        check('smoke leaves no child behind (by the pid it started) and no pid entry',
              ended(pid) and read_pids(tmp / pid_file) == {})
        code, plain = cli(tmp / 'launch.json', 'smoke')
        check('smoke prints the log path, and that log exists (A.3)',
              'ST.launch.web.log' in plain and (tmp / 'logs' / 'ST.launch.web.log').is_file()
              and plain.rstrip().endswith('=== GO ==='))
        port = release(reserve())
        code, out = run({'web': served(port)}, 'start')
        check('start -> GO, and the pid file records pid + start_time + cmd',
              code == 0 and set(recorded('web')) >= {'pid', 'start_time', 'cmd'})
        web_pid = recorded('web').get('pid')
        code, out = run({'web': served(port)}, 'status')
        check('status names it running', code == 0 and counts(out).get('running') == 1)
        code, out = run({'web': served(port)}, 'start')
        check('a second start refuses rather than spawning a twin',
              code == 1 and 'already running' in failed(out))
        # --- PLANT (a smoke stops only what it started): the instance an earlier `start` began
        code, out = run({'web': served(port)}, 'smoke')
        check('PLANT a smoke over an instance an earlier start began: NO-GO, that instance STILL RUNNING and recorded',
              code == 1 and 'already running' in failed(out) and is_ours(recorded('web'))
              and recorded('web').get('pid') == web_pid)
        code, out = run({'web': served(port)}, 'stop')
        check('stop -> GO and the process is gone', code == 0 and ended(web_pid))
        code, out = run({'web': served(port)}, 'status')
        check('status after stop says stopped', code == 0 and counts(out).get('running') == 0)

        # --- PLANT 1 (§A.3): a port held by a process this tool did not start. The plant binds an
        # ephemeral port ITSELF and reports it, so its number never passes through a hand-off window
        said = tmp / 'foreign.port'
        foreign = spawn('import socket, sys, time\n'
                        's = socket.socket(); s.bind(("127.0.0.1", 0)); s.listen(5)\n'
                        'open(sys.argv[1], "w").write(str(s.getsockname()[1])); time.sleep(60)', said)
        fport = waited(lambda: int(said.read_text(encoding='utf-8')))
        code, out = run({'web': served(fport or 1)}, 'start')
        check('PLANT foreign port: start REFUSES for that reason',
              fport is not None and code == 1 and 'not reusing' in failed(out))
        check('PLANT foreign port: the foreign process is STILL ALIVE',
              foreign.poll() is None and alive(foreign.pid))
        check('PLANT foreign port: nothing was recorded for it', read_pids(tmp / pid_file) == {})
        foreign.kill()
        foreign.wait()

        # --- PLANT 2 (the guard): a live pid recorded with a DIFFERENT start time
        ghost = spawn(sleep % 60)
        write_pids(tmp / pid_file, {'web': {'pid': ghost.pid, 'start_time': 'a-different-boot',
                                            'cmd': ['ghost'], 'service': 'web'}})
        code, out = run({'web': served(1)}, 'stop')
        check('PLANT pid reuse: stop does NOT signal it, and says why',
              code == 0 and ghost.poll() is None and alive(ghost.pid))
        check('PLANT pid reuse: the stale entry is dropped', read_pids(tmp / pid_file) == {})
        # the control, so the guard is not merely "never stop anything"
        write_pids(tmp / pid_file, {'web': {'pid': ghost.pid, 'start_time': start_time(ghost.pid),
                                            'cmd': ['ghost'], 'service': 'web'}})
        code, out = run({'web': served(1)}, 'stop')
        ghost.poll()  # reap if it died; never wait on it - under a plant that stops nothing, a
        check('CONTROL matching start time: stop DOES kill it',  # blocking wait would stall the run
              code == 0 and ended(ghost.pid))

        # --- PLANT 3: a family — a leader in a session of its own and its child, in the leader's group
        # without leading one. Recording the child is a pid in its CALLER's group, the leader standing
        # in for the script, `bash -c` or ssh shell that ran `stop` bare; the group is not this run's,
        # so a tool that signals it reaches the family, never the selftest, which prints its verdict
        def family():
            """(the leader's Popen, its child's identity) — the child's pid comes back through a file."""
            said = tmp / ('kid.%d' % len(strays))
            leader = spawn('import subprocess, sys, time\n'
                           'kid = subprocess.Popen([sys.executable, "-c", %r])\n'
                           'with open(%r, "w") as f: f.write(str(kid.pid))\n'
                           'time.sleep(60)' % (sleep % 60, str(said)))
            pid = waited(lambda: int(said.read_text(encoding='utf-8')), 10)
            if pid is None:
                return leader, {}
            kin.append({'pid': pid, 'start_time': start_time(pid)})
            return leader, kin[-1]

        leader, kid = family()
        write_pids(tmp / pid_file, {'web': dict(kid, cmd=['kid'], service='web')})
        code, out = run({'web': served(1)}, 'stop')
        check('PLANT a recorded pid that does not lead its group: stop kills it ALONE, its group lives on',
              code == 0 and kid.get('start_time') is not None and settle(kid, 5) and lives(leader))
        leader.kill()
        leader.wait()
        # the control, so the fix is not merely "never signal a group": a started service's children die too
        leader, kid = family()
        write_pids(tmp / pid_file, {'web': {'pid': leader.pid, 'start_time': start_time(leader.pid),
                                            'cmd': ['leader'], 'service': 'web'}})
        code, out = run({'web': served(1)}, 'stop')
        leader.poll()  # reap, never wait: as CONTROL above
        check('CONTROL a recorded group leader: stop kills its WHOLE group, its child too',
              code == 0 and ended(leader.pid) and kid.get('start_time') is not None and settle(kid, 5))

        # --- the `url` kind, clean and each way its answer can fail. The answers come from one server
        # this selftest starts first, so every poll is answered and a plant's short deadline is spent
        # reading the wrong answer, never waiting for a server to come up; the service is a sleeper
        www = tmp / 'www'
        www.mkdir()
        for page, body in (('ok.json', {'status': 'ready'}), ('wrong.json', {'status': 'starting'}),
                           ('list.json', ['ready'])):
            (www / page).write_text(json.dumps(body), encoding='utf-8')
        wport = release(reserve())
        began = time.monotonic()
        wwwd = spawn(SERVE, wport, tmp / 'www.pid', cwd=str(www))
        up = waited(lambda: port_busy(wport) or None)
        up_s = time.monotonic() - began

        def url_service(page, **over):
            return dict({'cmd': [sys.executable, '-c', sleep % 60], 'deadline_s': 20, 'ready_key': 'status',
                         'ready_url': 'http://127.0.0.1:%d/%s' % (wport, page), 'ready_values': ['ready']}, **over)

        def answered(page):
            """What the ready URL says now, read once: the server's answer, or why there is none."""
            import urllib.request
            try:
                with urllib.request.urlopen('http://127.0.0.1:%d/%s' % (wport, page), timeout=2) as response:
                    return '%s %r' % (response.status, response.read(80))
            except Exception as exc:
                return '%s: %s' % (type(exc).__name__, str(exc)[:80])

        began = time.monotonic()
        code, out = run({'web': url_service('ok.json')}, 'smoke')
        smoke_s = time.monotonic() - began
        check('url kind: the ready key carries an accepted value -> smoke GO',
              up and code == 0 and counts(out) == {'services': 1, 'ready': 1, 'failures': 0},
              lambda: 'up=%s after %.1fs (server pid %s %s, port %d); smoke exit %s after %.1fs, counts %s, '
                      'failures [%s]; ok.json now answers %s' % (
                          up, up_s, wwwd.pid, 'alive' if wwwd.poll() is None else 'exited %s' % wwwd.returncode,
                          wport, code, smoke_s, counts(out), failed(out)[:300], answered('ok.json')))
        for page, why in (('wrong.json', 'another value'), ('list.json', 'a body that is no object')):
            code, out = run({'web': url_service(page, deadline_s=0.15)}, 'smoke')
            check('PLANT url kind, %s: not ready, NO-GO for that reason, nothing left recorded' % why,
                  up and code == 1 and 'not ready within' in failed(out) and read_pids(tmp / pid_file) == {})

        # --- the `exit` kind, clean and each way it can fail
        code, out = run({'boot': echoed}, 'smoke')
        check('exit-kind service: exit 0 with no forbidden line -> ready',
              code == 0 and counts(out) == {'services': 1, 'ready': 1, 'failures': 0})
        boot_log = tmp / 'logs' / 'ST.launch.boot.log'
        log = boot_log.read_text(encoding='utf-8') if boot_log.is_file() else ''
        made = [l.strip() for l in log.splitlines() if 'pb-launch-boot-' in l]
        check('{tmpdir} reached the child env and was removed afterwards',
              bool(made) and not Path(made[-1]).exists())
        plants = {
            'a forbidden line in the output':
                ({'boot': dict(echoed, cmd=say('SCRIPT ERROR: bad'))}, 'forbidden line'),
            'a non-zero exit':
                ({'boot': dict(echoed, cmd=say('fine', 3))}, 'exited 3'),
            'a boot that never quits':  # it writes its pid, so its end is proven by identity, not a message
                ({'boot': dict(echoed, deadline_s=0.15, cmd=[
                    sys.executable, '-c', 'import os, sys, time; open(sys.argv[1], "w").write(str(os.getpid())); '
                    'time.sleep(60)', str(tmp / 'boot.pid')])}, 'not ready within'),
        }
        for name, (services, why) in plants.items():
            code, out = run(services, 'smoke')
            joined = failed(out)
            check('PLANT %s: NO-GO for its own reason' % name,
                  code == 1 and why in joined and counts(out).get('ready') == 0)
            pid = waited(lambda: int((tmp / 'boot.pid').read_text(encoding='utf-8')), 2) \
                if name == 'a boot that never quits' else None
            check('PLANT %s: no child left behind, its entry dropped' % name,
                  'STILL RUNNING' not in joined and read_pids(tmp / pid_file) == {}
                  and (name != 'a boot that never quits' or ended(pid)))

        # --- a forbidden line carrying `≤`, on a cp1252 stdout: the encoding is the process entry's, so
        # only a real child on a forced-cp1252 pipe can see it, never `run()`'s `--json`. The boot
        # writes its line as UTF-8 bytes, hex in its argv, so the log's `$ <cmd>` echo cannot match first
        line = 'SCRIPT ERROR: header 612 ≤ 600\n'.encode('utf-8').hex()
        boot = dict(echoed, cmd=[sys.executable, '-c',
                                 'import sys; sys.stdout.buffer.write(bytes.fromhex(%r))' % line])
        (tmp / 'launch.json').write_text(json.dumps({'services': {'boot': boot}, 'pid_file': pid_file,
                                                     'logs_dir': 'logs', 'root': str(tmp)}))
        child = subprocess.run([sys.executable, __file__, '--manifest', str(tmp / 'launch.json'),
                                '--task', 'ST', 'smoke'], capture_output=True, timeout=60,
                               env=dict(os.environ, PYTHONIOENCODING='cp1252'))
        check('a forbidden line carrying U+2264 on a cp1252 stdout: exit 1, the verdict, the line in UTF-8',
              child.returncode == 1 and child.stdout.rstrip().endswith(b'=== NO-GO: 1 failure(s) ===')
              and '612 ≤ 600'.encode('utf-8') in child.stdout)

        # --- the task names the log (§A.0): no --task and no $PB_TASK -> refused before anything runs
        bare = {k: v for k, v in os.environ.items() if k != 'PB_TASK'}
        for verb in ('smoke', 'start'):
            code, out = run(lone, verb, env=bare, task=None)
            check('PLANT no --task and no $PB_TASK: %s REFUSED naming --task, no log, nothing recorded' % verb,
                  code == 1 and '--task' in (out.get('reason') or '') and read_pids(tmp / pid_file) == {}
                  and not list((tmp / 'logs').glob('*.launch.lone.log')))
        code, out = run(lone, 'smoke', env=dict(bare, PB_TASK='ENV1'), task=None)
        check('$PB_TASK names the log when --task is absent',
              code == 0 and (tmp / 'logs' / 'ENV1.launch.lone.log').is_file())

        # --- the eight features' probes and their source plants, submitted at the top, read here
        for job in clean:
            for label, ok in job.result()[1]:
                check(label, ok)
        if not shutil.which('git'):
            skips.append('QW-1 the lock read ignored by git: no git on this box - NOT RUN (git)')
        if os.name != 'nt':
            skips.append('a windowless sleeper whose soft taskkill is refused: Windows only - NOT RUN, owed on a '
                         'Windows box')
            skips.append('the Windows arms of the stop grace (the time outside the signals) and of the bind probe '
                         '(the 5 s deadline): Windows only - NOT RUN, owed on a Windows box')
        for name, job in armed:
            runs, results = job.result()
            check('SOURCE PLANT %s: its anchor once, the copy runs, and its checks go red' % name,
                  runs and results is not None and not all(ok for _, ok in results))

        # --- the manifest: unreadable -> a verdict, never a traceback; saved with a byte-order mark -> read
        code, text = cli(tmp / 'nope.json', 'status', '--json')
        try:
            verdict = json.loads(text.splitlines()[0])
        except (ValueError, IndexError):
            verdict = {}
        check('an unreadable manifest -> NO-GO naming it, the JSON verdict, no traceback',
              code == 1 and 'nope.json' in (verdict.get('reason') or '') and 'Traceback' not in text)
        (tmp / 'bom.json').write_bytes(b'\xef\xbb\xbf' + json.dumps({'services': lone, 'root': str(tmp)}).encode())
        code, text = cli(tmp / 'bom.json', 'list')
        check('a manifest saved with a byte-order mark is read', code == 0 and text.rstrip().endswith('=== GO ==='))

        # --- the replace Windows refuses while another process holds the pid file, made to fail
        # in-process: a held handle never refuses a POSIX rename, so only an injection bites on both boxes.
        # The spawned child is named by the record the tool TRIED to write, so a stray is seen, not guessed.
        # The retry's wait is scaled down here only: the checks count the tries, never the seconds.
        def smoke_refused(fails, services):
            """`smoke` in this process, os.replace refusing its first `fails` calls -> (rc, out, tried)."""
            tried, real, wait, buf = [], os.replace, REPLACE_WAIT_S, io.StringIO()

            def refuse(src, dst):
                tried.append(read_pids(src))
                if len(tried) <= fails:
                    raise PermissionError(13, 'injected: held open without share-delete')
                return real(src, dst)
            (tmp / 'launch.json').write_text(json.dumps({'services': services, 'pid_file': pid_file,
                                                         'logs_dir': 'logs', 'root': str(tmp)}))
            os.replace = refuse
            globals()['REPLACE_WAIT_S'] = wait / 50
            try:
                with contextlib.redirect_stdout(buf):
                    rc = main(['--manifest', str(tmp / 'launch.json'), '--task', 'ST', 'smoke', '--json'])
            except Exception as exc:  # the bare replace: a traceback, no verdict
                rc, buf = None, io.StringIO('%s: %s' % (type(exc).__name__, exc))
            finally:
                os.replace = real
                globals()['REPLACE_WAIT_S'] = wait
            try:
                return rc, json.loads(buf.getvalue()), tried
            except ValueError:
                return rc, {'counts': {}, 'failures': [buf.getvalue()[-300:]], 'reason': 'no json'}, tried

        sleeper = {'cmd': [sys.executable, '-c', sleep % 60], 'ready': 'exit', 'deadline_s': 20}
        began = time.monotonic()
        code, out, tried = smoke_refused(REPLACE_TRIES, {'boot': sleeper})
        spawned = [e['boot'] for e in tried if e.get('boot')]
        check('PLANT pid file held on every try: NO-GO naming it, bounded, no .tmp, its spawned child NOT running',
              code == 1 and str(tmp / pid_file) in (out.get('reason') or '') and len(tried) == REPLACE_TRIES
              and time.monotonic() - began < 10 and bool(spawned) and spawned[0].get('start_time') is not None
              and not any(is_ours(e) for e in spawned) and not (tmp / (pid_file + '.tmp')).exists()
              and read_pids(tmp / pid_file) == {})
        for entry in spawned:  # a broken tool's stray is that check's failure, never left on the box
            if is_ours(entry):
                terminate(entry['pid'], hard=True)
        code, out, tried = smoke_refused(1, {'boot': echoed})
        check('PLANT pid file held for one try: retried, the smoke GO, no .tmp, nothing left recorded',
              code == 0 and counts(out) == {'services': 1, 'ready': 1, 'failures': 0} and len(tried) >= 2
              and tried[0] == tried[1] and not (tmp / (pid_file + '.tmp')).exists()
              and read_pids(tmp / pid_file) == {})

        # --- a private X display, on a stand-in X server (FAKE_X) in a fixture folder: no Xvfb needed
        if os.name == 'posix':
            xdir = tmp / 'x'

            def recipe(**over):
                return dict({'exe': [sys.executable, '-c', FAKE_X, str(xdir)], 'x_dir': str(xdir),
                             'displays': [99, 101], 'platforms': [sys.platform],
                             'args': ['-X', 'pb_private_display']}, **over)

            shows = {'cmd': [sys.executable, '-c', 'import os, sys; print("DISPLAY=%s WAYLAND=%s XOPT=%s" % ('
                             'os.environ.get("DISPLAY"), os.environ.get("WAYLAND_DISPLAY"), '
                             '"pb_private_display" in sys._xoptions))'], 'ready': 'exit', 'deadline_s': 20}
            xenv = dict(os.environ, DISPLAY=':pb-parent', WAYLAND_DISPLAY='pb-wayland')
            app_log = lambda: (tmp / 'logs' / 'ST.launch.app.log').read_text(encoding='utf-8')

            def xserver(n):
                """(pid, arguments) the stand-in X server on :n wrote, or (None, '')."""
                got = waited(lambda: (xdir / ('argv.%d' % n)).read_text(encoding='utf-8') or None, 2)
                return (int(got.split()[0]), got.split(' ', 1)[1]) if got else (None, '')

            code, out = run({'app': dict(shows, xvfb=recipe())}, 'smoke', env=xenv)
            check('private display: smoke GO, the app alone on its own :99, WAYLAND_DISPLAY dropped, args in',
                  code == 0 and counts(out).get('ready') == 1
                  and 'DISPLAY=:99 WAYLAND=None XOPT=True' in app_log())
            xpid, xargs = xserver(99)
            check('private display: its X server ran -nolisten tcp and is gone after the smoke, nothing recorded',
                  xargs.endswith('-nolisten tcp') and ended(xpid)
                  and read_pids(tmp / pid_file) == {})
            other = spawn(FAKE_X, xdir, ':99', '-screen', '0', '8x8x8', '-nolisten', 'tcp')
            waited(lambda: lock_pid(xdir, 99))
            code, out = run({'app': dict(shows, xvfb=recipe())}, 'smoke', env=xenv)
            check('PLANT a foreign X server on :99: the smoke takes :100, the foreign one STILL ALIVE',
                  code == 0 and 'DISPLAY=:100 ' in app_log() and other.poll() is None and alive(other.pid))
            code, out = run({'app': dict(shows, xvfb=recipe(displays=[99, 99]))}, 'smoke', env=xenv)
            check('PLANT every display held: NO-GO naming it, the app never ran, the foreign X server STILL ALIVE',
                  code == 1 and 'no free X display' in failed(out) and 'DISPLAY=' not in app_log()
                  and other.poll() is None and alive(other.pid) and read_pids(tmp / pid_file) == {})
            code, out = run({'app': dict(shows, xvfb=recipe(exe='pb-no-such-x-server'))}, 'smoke', env=xenv)
            check('PLANT no X server program: NO-GO naming it, the app never ran',
                  code == 1 and 'no pb-no-such-x-server on PATH' in failed(out) and 'DISPLAY=' not in app_log())
            code, out = run({'app': dict(shows, xvfb=recipe(platforms=['pb-no-such-platform']))}, 'smoke', env=xenv)
            check('a platform off the recipe runs the service as declared: no X server, the parent DISPLAY',
                  code == 0 and 'DISPLAY=:pb-parent WAYLAND=pb-wayland XOPT=False' in app_log())
            port = release(reserve())
            code, out = run({'web': dict(served(port), xvfb=recipe())}, 'start', env=xenv)
            web, xrec = recorded('web'), recorded('web').get('xvfb') or {}
            check('start records the X server beside the app: pid, start time, display :100 (:99 foreign)',
                  code == 0 and xrec.get('display') == 100 and is_ours(xrec) and is_ours(web))
            code, out = run({'web': dict(served(port), xvfb=recipe())}, 'stop', env=xenv)
            check('stop ends the app and then its X server, each by its recorded start time',
                  code == 0 and bool(xrec) and settle(web, 5) and settle(xrec, 5)
                  and other.poll() is None and read_pids(tmp / pid_file) == {})
            write_pids(tmp / pid_file, {'app': {'pid': 0, 'start_time': None, 'cmd': ['gone'], 'service': 'app',
                                                'xvfb': {'pid': other.pid, 'start_time': 'a-different-boot',
                                                         'display': 99}}})
            code, out = run({'app': dict(shows, xvfb=recipe())}, 'stop', env=xenv)
            check('PLANT a recorded X server pid with a DIFFERENT start time: stop does NOT signal it',
                  code == 0 and lives(other) and read_pids(tmp / pid_file) == {})
        else:
            skips.append('private X display: an X server is POSIX only - NOT RUN on os %s' % os.name)

        # --- the ask gate, the default smoke set, and the empty arms
        code, out = run({'game': windowed}, 'start')
        check('PLANT windowed start without --asked: REFUSED, naming the ask',
              code == 1 and 'asked EVERY time' in failed(out))
        code, out = run({'game': windowed}, 'start', '--asked')
        check('the same start with --asked runs', code == 0)
        code, out = run({'game': windowed, 'boot': echoed}, 'smoke')
        check("smoke's default set skips an `ask` service",
              code == 0 and counts(out).get('services') == 1)
        code, out = run({'game': windowed}, 'smoke')
        check('a manifest whose only service is `ask` -> smoke NO-GO, never green',
              code == 1 and 'no smoke service declared' in (out.get('reason') or ''))
        code, out = run({}, 'smoke')
        check('no service at all -> NO-GO', code == 1)
        code, out = run({'web': served(1)}, 'smoke', 'nosuch')
        check('an unknown service name -> NO-GO', code == 1)
        code, out = run({'boot': echoed}, 'smoke', smoke=['boot', 'nosuch'])
        check("PLANT the manifest's smoke list names an undeclared service -> NO-GO naming it, never skipped",
              code == 1 and "unknown service 'nosuch'" in failed(out))
        code, out = run({'web': served(1), 'boot': echoed}, 'list')
        check('list prints one line per service', code == 0 and counts(out).get('services') == 2)
        code, out = run({'web': served(1)}, 'wat')
        check('an unknown verb -> NO-GO', code == 1)
        left = [e['pid'] for e in read_pids(tmp / pid_file).values() if is_ours(e)]
        check('the fixture ends with nothing of its own still running', not left)
    except Exception as exc:  # the last line of defence: a verdict is printed no matter what
        check('the selftest itself ran to the end without raising (%s: %s)'
              % (type(exc).__name__, exc), False)
    finally:
        # Only ever what this selftest itself started: its own strays, and anything the tool
        # recorded and failed to stop. A leftover is already a named failure above; killing it
        # here is what keeps the verdict printable and the box clean.
        if pool is not None:
            pool.shutdown(wait=True)
        for entry in read_pids(tmp / pid_file).values():
            for rec in (entry, entry.get('xvfb') or {}):
                if is_ours(rec):
                    terminate(rec['pid'], hard=True)
            _clean_tmp(entry)
        for entry in kin:
            if is_ours(entry):
                terminate(entry['pid'], hard=True)
        for proc in strays:
            if proc.poll() is None:
                proc.kill()
                proc.wait()
        for sock in held.values():
            sock.close()
        if os.name != 'posix':
            time.sleep(0.3)  # Windows releases the children's log handles a beat after they die
        shutil.rmtree(tmp, ignore_errors=True)
    return finish(args, {'checks': len(checks), 'failures': len(failures)}, failures, skips)


# ------------------------------------------------------------------ CLI
VERBS = {'start': cmd_start, 'stop': cmd_stop, 'status': cmd_status, 'smoke': cmd_smoke,
         'list': cmd_list, 'selftest': selftest}


def build_parser():
    parser = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    parser.add_argument('target', nargs='?', help=' | '.join(VERBS))
    parser.add_argument('services', nargs='*', help='service names (default: every declared service)')
    parser.add_argument('--asked', action='store_true',
                        help='the lead has given the go for this windowed or irreversible start')
    parser.add_argument('--deadline', type=float, help='seconds to wait for ready (overrides the manifest)')
    parser.add_argument('--task', help='names the log files; required by start and smoke (else $PB_TASK)')
    parser.add_argument('--same-run', action='store_true',
                        help='stop: only an entry `start` recorded under this $PB_RUN (a scope\'s teardown)')
    parser.add_argument('--manifest', default=str(MANIFEST))
    parser.add_argument('--logs-dir')
    parser.add_argument('--json', action='store_true')
    return parser


def main(argv=None):
    args = build_parser().parse_args(argv)
    if args.target not in VERBS:
        return finish(args, {'services': 0}, reason='name a verb: %s' % ' | '.join(VERBS))
    try:
        return VERBS[args.target](args)
    except Unreadable as exc:
        return finish(args, {'services': 0}, reason=str(exc))


if __name__ == '__main__':
    for stream in (sys.stdout, sys.stderr):  # a piped Windows stdout is cp1252; a boot line can carry `≤`
        stream.reconfigure(encoding='utf-8', errors='backslashreplace')
    sys.exit(main())
