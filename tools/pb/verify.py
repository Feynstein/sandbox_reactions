#!/usr/bin/env python3
"""tools/pb/verify.py - the one runner, the routine's instrument (PLAYBOOK annex §A.2).

  <scope>... --task <ID>                   those scopes
  <scope>... --claim --task <ID>           a regular task's last call, the smoke tier: its own scopes, the plants of a scope it
                                           added or changed, the flags - every other scope its paths reach left to the V
  --all --task <ID>                        the complete loop: every scope, then the smoke
  --all --phase <ID> --task <ID>           the phase-closing V's: the complete loop, each red named with the phase's tasks
                                           whose own files reach it - read from the tasks' starts, from <ID>'s on
  <scope> --case <id> --task <ID>          one case: PARTIAL, never the loop
  <scope>... [--case <id>] --force ...     the same, a scope already GO on this tree run again (else it is not re-run)
  --all --measure / <scope>... --measure   a test-time pass's deliberate re-run: as --force, recorded `kind: measure`,
                                           never counted a redundant loop by `report`
  --changed [--base <commit>] --task <ID>  every scope a changed path touches, read from the coverage anchor
  --redarm <scope> --task <ID>             one scratch copy per arm, the arms side by side: clean GO, each plant NO-GO -
                                           a plant whose proof still stands (what it reaches unmoved) is named, not armed
  --redarm --moved --task <ID>             the phase's re-proof sweep: every armed scope with a plant its proof no longer vouches for
  <any run call above> --eta               what it would run and read, and ~how long on this box from the records -
                                           nothing started; while a run lasts, <logs_dir>/<TASK>.progress holds its line
  list      report [--since YYYY-MM-DD] [--budget <s>]      selftest
  options: -j N | --serial · --json · --manifest <file> · --root <dir> · --no-progress

PLAYBOOK annex §A.0 (conventions) + §A.2 (this tool).  Python 3.9+, standard library only, Windows and
POSIX.  The scopes are the entries of tools/pb/verify.json; docs/agent/testing.md says how to add one and
what each costs.  Every call ends in the §4 Rule 4 shape: its lines, the failures only when there are any,
one counts line, then `=== GO ===` or `=== NO-GO: <reason> ===` derived from the counts (exit 0 / 1) - or
`=== NOT RUN: <why> ===` (exit 1) when nothing is red and a scope could not start here, or every scope is owed elsewhere;
`--json` prints the same result as one object; a wrong call prints the right one.
A run refuses to start without `--task` (or $PB_TASK): no log is shared.  Each scope's log is opened at
<logs_dir>/<TASK>.<scope>.log before its first command starts, and every run appends one line to
<logs_dir>/loop_times.jsonl naming its box and interpreter.  No project file is deleted, no git write is
run, and no process this run did not start is signalled.  The tree is listed by a walk that reads .gitignore
and its id comes from content: git is read only where a call names it (--base) or a repository can answer
(the HEAD prefix, the committed-evidence guard) - always read-only, with --no-optional-locks.
"""
from __future__ import annotations

import argparse
import contextlib
import datetime as _dt
import difflib
import hashlib
import inspect
import io
import json
import ntpath
import os
import platform
import posixpath
import re
import shlex
import shutil
import signal
import socket
import stat
import statistics
import subprocess
import sys
import tempfile
import threading
import time
import traceback
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

TOOL_DIR = Path(__file__).resolve().parent
ROOT = TOOL_DIR.parent.parent                       # the repository: tools/pb/verify.py
MANIFEST = TOOL_DIR / "verify.json"
PROG = "python3 tools/pb/verify.py"
PARSERS = ("gonogo", "pytest", "jest", "regex", "exit")
COMMANDS = ("anchor", "list", "report", "selftest", "start", "touched")
BASELINES_KEPT = 20                                 # the newest starts a box keeps (M0-T62)
CALLS = ("<scope>... --task <ID>", "<scope>... --claim --task <ID>", "--all --task <ID>", "--all --phase <ID> --task <ID>",
         "<scope> --case <id> --task <ID>",
         "--changed [--base <commit>] --task <ID>", "--force <scope>... --task <ID>", "--all --force --task <ID>",
         "--all --measure --task <ID>", "<scope>... [--case <id>] --measure --task <ID>",
         "--redarm <scope> [--with-clean] --task <ID>", "--redarm --moved --task <ID>", "<any run call> --eta", "list",
         "report [--since YYYY-MM-DD] [--budget <s>]", "start [--fresh] --task <ID>",
         "touched [--task <ID>] [--path <glob>]", "anchor", "selftest")
TOUCH_KINDS = ("added", "modified", "deleted")
# The record's `tier` (M1-T55, DEC-1's smoke tier, N-14): what a run was - a regular task's short check (`smoke`: a scope,
# a case, its claim, a red arm it names) or the phase-closing V's complete testing (`complete`: `--all`, the sweep);
# `changed` is v12.3's per-task claim, kept for a plan not yet on v13. A record from before the field: read from its mode.
TIERS = {"scope": "smoke", "case": "smoke", "claim": "smoke", "redarm": "smoke", "all": "complete", "changed": "changed"}
NAME_RE = re.compile(r"^[a-z][a-z0-9_]*$")
ID_RE = re.compile(r"^[\w./@+-]+$")             # a case id lands in a command: no space, no shell character
TASK_RE = re.compile(r"^[\w.-]+$")              # a task id lands in a file name
COUNTS_RE = re.compile(r"(\d+) passed, (\d+) failed, (\d+) skipped")
VERDICT_RE = re.compile(r"^=== (GO|NO-GO(?::[^\n]*?)?) ===[ \t]*$")
WAIVED_RE = re.compile(r"^=== NOT RUN \((waived\b[^\n]*?)\) ===[ \t]*$")   # a case waived by the lead's word (M1-D6)
PYTEST_LINE = re.compile(r"\d+ (?:passed|failed|skipped|errors?)\b.* in [\d.]+s")
JEST_LINE = re.compile(r"^Tests:\s.*\d+ total")
PAIR_RE = re.compile(r"\b(\d+) (passed|failed|skipped|todo|errors?)\b")
# A `count` line read by its own words (M1-T37h; census L-123, L-138): `<n> passed|failed|skipped|todo|error(s)` in any order
# and `passed=<n>`, `failed=<n>`, `skipped=<n>`, `error(s)=<n>` - a number after `=` or `.`, or another word before `=`, is
# none of them (`checks=5` is the pattern's own `n`).
COUNT_WORD_RE = re.compile(r"(?<![\w.=])(\d+) (passed|failed|skipped|todo|errors?)\b")
COUNT_KV_RE = re.compile(r"(?<![\w.])(passed|failed|skipped|errors?)=(\d+)\b")
TEST_RE = re.compile(r"(?:^|/)(?:tests?|spec|__tests__)/|(?:^|/)test_[^/]*$|_test\.[^/]+$|\.(?:test|spec)\.[^/]+$")
# Where `find_block` looks for a plan, in this order, each folder once (census L-155): the root's own `milestones/`, then
# one and two folders below it - a project whose tools sit at `notebooks/tools/pb/` keeps its plans a folder deeper.
PLAN_GLOBS = ("milestones/*/*implementation_plan*.md", "*/milestones/*/*implementation_plan*.md",
              "*/*/milestones/*/*implementation_plan*.md")
PLAN_FILE_RE = re.compile(r"(?:implementation_plan|plan_archive)[^/]*\.md$")
CODE_SUFFIXES = (".py", ".sh", ".mjs", ".js", ".cjs", ".ts", ".tsx", ".jsx", ".ps1", ".bat", ".cmd", ".go", ".rs",
                 ".java", ".c", ".cc", ".cpp", ".h", ".hpp", ".cs", ".rb", ".php", ".swift", ".kt")
TOP_KEYS = {"scopes", "smoke", "jobs_cap", "logs_dir", "tree_extra", "anchor", "skip_classes", "vars", "budget",
            "adapter_vars", "scratch_keep"}
SCOPE_KEYS = {"cmd", "cases", "cases_cmd", "case_cmd", "placeholder", "parse", "regex", "count",
              "expected", "exclusive", "timeout_s", "cwd", "paths", "box", "plants", "free_ports", "good", "rerun",
              "outside", "arms_at_once", "manual", "scratch_include", "seed", "needs"}
NEED_KEYS = {"port", "path", "fix"}                      # a scope's `needs` entry (M1-T37h, N-20): what must hold to start
NOTE_KEYS = ("note", "desc", "why", "hint", "reason")    # and any `_` key: a note - read, never acted on
SPEC_KEYS = ("cmd", "cases", "cases_cmd", "case_cmd", "parse", "regex", "count", "expected", "cwd", "good")
PLANT_KEYS = {"id", "patch", "case", "targets", "cmd", "expected"}
PLANT_ENV = "PB_PLANT"                                   # "1" in a plant arm's scope command only (census L-140)
SRC_ENV = "PB_SRC_ROOT"                                  # the tree under test, every scope and plant command (M1-T37i, L-42)
STOP_SIGNALS = ("SIGINT", "SIGTERM", "SIGHUP")           # one stop path (M1-T37i, L-41, L-45): `on_signal`
THREAD_VARS = ("OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS", "NUMEXPR_NUM_THREADS")  # an arm's share (L-47)
STALE = "stale - {why} - refused, never armed: re-cut it on the code as it reads now"   # N-12's words (plants.py's too)
SCHEDULE_KEYS = ("arms_at_once",)                       # how a campaign is scheduled, never what a check or plant is
NOT_TAKEN = {   # forms a project holds that the annex does not take (DEC-8, M1-TJ1): the scope NOT RUN, named
    "before_parallel": "`before_parallel` is not taken (DEC-8: one project's form) - make the build it orders a scope "
                       "of its own, or keep the project's runner",
    "redarm_jobs": "`redarm_jobs` is spelt `arms_at_once` here (DEC-8)",
    "owner": "`owner` is spelt `manual: \"<lane>\"` here (DEC-8)",
    "all": "`all: false` is spelt `manual: \"<lane>\"` here (DEC-8)"}
PLANT_FORM = ("a plant is {\"id\": \"<plant>\", \"patch\": \"<patch file or command>\"[, \"case\": \"<one case id>\"]"
              "[, \"targets\": [\"<file it writes>\", ...]][, \"cmd\": \"<a narrower command>\"[, \"expected\": <n>]]}")
RECORD_KEYS = {"ts", "task", "mode", "scopes", "seconds", "verdict", "tree"}
TEST_MODULE_RE = re.compile(r"(?:^|/)test_[^/]*\.py$|(?:^|/)[^/]*_test\.[^/]+$|\.(?:test|spec)\.[^/]+$")   # a file of tests
ARM_BLOCK_RE = re.compile(r"^-- (.+?) · exit=(.+) · ([\d.]+) s$")              # run_command's block in a log
ARM_HEAD_RE = re.compile(r"^== \S+ .+ · task \S+ · box \S+ :: ")              # ... and the header it writes first
PY_IMPORT_RE = re.compile(r"^\s*(?:from\s+([\w.]+)\s+import|import\s+([\w., ]+))", re.M)
JS_IMPORT_RE = re.compile(r"""(?:\bfrom\s*|\bimport\s*\(?\s*)['"](\.{1,2}/[^'"]+)['"]""")
PLACEHOLDER_RE = re.compile(r"\{[A-Za-z_]\w*\}")         # in a path only this runner reads, nothing fills it
RULES_FILE_RE = re.compile(r"(?:^|/)\d*m[\w.]*_rules\.md$")   # m<N>_rules.md, where a MOVE block moves Rules entries
PARTS = {"smoke": "the smoke: --all reads NO-GO until it is fixed",
         "jobs_cap": "the default job count: one command at a time unless -j N",
         "logs_dir": "every run and `report`: they open their logs and records there",
         "anchor": "the coverage anchor: never advanced, --changed refused",
         "tree_extra": "the tree id (null) and the coverage anchor (never advanced, --changed refused)",
         "skip_classes": "the coverage anchor: never advanced, --changed refused",
         "vars": "every scope whose command holds a placeholder",
         "budget": "report's budget lines",
         "adapter_vars": "the record of passes: no pass is read, every scope runs",
         "scratch_keep": "every red arm's copy: --redarm refused, the loop's plants NOT RUN"}   # what each key drives - NOT RUN when bad
EXCLUDES = (".git", ".venv", "venv", "node_modules", "models", "data", "var", "output", "__pycache__",
            ".pytest_cache", "dist")    # the scratch copy's, annex §A.7: by name, at any depth - but a folder git tracks a file under
ROOT_EXCLUDES = ("build",)              # left out at the root only: a nested build/ is source (L-5, L-43, L-154)
EMPTIED = ("images",)                   # at the root and beside each plan: the folder copied, its contents not (Q21)
PLAN_GLOB = "*implementation_plan.md"   # plan.py's plan file: an `images/` beside one holds a plan's frames
LINKS = (".venv", "venv", "node_modules")   # linked back at any depth, so the copy still runs (L-146)
SECRETS = (".env", ".secrets")          # never copied, at any depth, nor `.env.<x>` (L-52, L-158; DEC-12: no manifest list)
SECRET_TEMPLATES = (".example", ".sample", ".template")   # `.env.example`: a template, no secret
SCRATCH_PREFIX = "pb-redarm-"                           # a campaign's folder, in the scratch root: tempfile.mkdtemp's
SCRATCH_RE = re.compile(r"^pb-redarm-[a-z0-9_]{8}$")    # ... name, the prefix and its eight [a-z0-9_]: the sweep's own
STALE_S = 24 * 3600                                     # a campaign folder untouched for a day is an orphan (Q8)
SCRATCH_ROOT = None                                     # where campaigns make their copies: None, the system temp dir
ANCHOR_DEFAULT = "tools/pb/verify.anchor.json"
ANCHOR_VERSION = 3
ANCHOR_NOTE = ("written by tools/pb/verify.py - covered path -> the scope that graded it, at the content hash "
               "it graded and the scope's own definition. Advanced only by a scope that went GO; a scope that "
               "went red loses its entries. `cases`: per scope whose cases are files, each case -> the content "
               "hash it last went GO on, the scope's suite hash and its count. `verify.py --changed` reads it.")
PROGRESS = True                                          # live stderr progress on a terminal, display only
PROGRESS_FILE_S = 5                                      # `<logs>/<task>.progress` rewritten at least this often (M1-T68)
ARM_LINES = False                                        # a red arm's own run draws no line: the campaign's line does (M1-T68)
WIN32_LOAD_WINDOW_S = 0.25                               # the GetSystemTimes window, never inside `seconds`
DEFAULT_LOAD_K = 0.15                                    # seconds / (1 + k x load / cpus): the fleet's median, M0-T64d
TR_LOOPS = 3                                             # the TR line reads the median of a box's last 3 counted loops
LOCK = threading.Lock()
LIVE_LOCK = threading.RLock()                            # the live commands and STOP; re-entrant: a handler runs in the thread it interrupts
LIVE = set()                                             # every command this run started and has not yet seen end (Popen)
STOP = threading.Event()                                 # set once, by `on_signal`: no command or arm starts after it
STOPPED_BY = []                                          # [the signal's name] - the first one only
PART = [0]                                               # part-file counter (under LOCK)
HOME = str(Path.home())


def this_box():
    """The box's name: $PB_BOX, else the host name - the name the plan's run tags use (`on <box>`)."""
    return (os.environ.get("PB_BOX") or socket.gethostname() or "?").strip()


PYTHON = platform.python_version()
OS_NAME = "Windows" if os.name == "nt" else platform.system()    # the record's `os`: `platform.system()` runs a WMI query on
#                                                                  Windows, after which a pool thread's CreateProcess died (L-144)


# ---------------------------------------------------------------------------- the box's own programs (other-OS behaviour)
# Each takes the facts it reads as arguments, so the selftest runs the Windows branch on any box; on a box that is not
# Windows every one returns what it always did. A Windows fix is NOT PROVEN until a Windows box runs it (annex §A.2).
def is_store_alias(exe):
    """A Microsoft Store app-execution alias (`...\\Microsoft\\WindowsApps\\python3.exe`), never the package's own binary."""
    return "\\microsoft\\windowsapps\\" in str(exe).replace("/", "\\").lower()


def real_python(exe=None, base=None, nt=None, isfile=os.path.isfile):
    """The interpreter `{python}` is: this one - but when it was started through a Store alias, the package's own
    `python.exe` (`sys.base_exec_prefix`): a loaded Windows box killed a child launched through the alias with 0xC0000005
    inside `CreateProcessW` (L-6, L-72). The alias itself when the package's binary is not there."""
    exe = exe or sys.executable
    if not (os.name == "nt" if nt is None else nt) or not is_store_alias(exe):
        return exe
    own = ntpath.join(base or sys.base_exec_prefix, "python.exe")
    return own if isfile(own) else exe


def long_path(p, nt=None, resolve=os.path.realpath):
    """`p` resolved to its long name on Windows - `%TEMP%` comes back as an 8.3 short name (`USERNA~1`) that a dev server
    resolving real paths would not serve from (L-96, L-126); unchanged elsewhere."""
    return resolve(p) if (os.name == "nt" if nt is None else nt) else p


def git_bash(nt=None, which=shutil.which, env=None, isfile=os.path.isfile):
    """Git for Windows's `bash.exe` - beside `git` on PATH, else under `ProgramFiles`, `ProgramW6432` or `LOCALAPPDATA` - or
    None. Never what PATH finds first: that is WSL's `System32\\bash.exe`, which dies `execvpe(/bin/bash) failed`
    (L-130, L-110). None off Windows."""
    if not (os.name == "nt" if nt is None else nt):
        return None
    env, roots, git = os.environ if env is None else env, [], which("git")
    if git:
        top = ntpath.dirname(ntpath.dirname(git))                     # <root>\cmd\git.exe, <root>\bin\git.exe
        roots += [top] + ([ntpath.dirname(top)] if ntpath.basename(top).lower() in ("mingw64", "mingw32") else [])
    roots += [ntpath.join(env[v], sub) for v, sub in (("ProgramFiles", "Git"), ("ProgramW6432", "Git"),
                                                        ("LOCALAPPDATA", "Programs\\Git")) if env.get(v)]
    return next((c for r in roots for c in (ntpath.join(r, "bin", "bash.exe"), ntpath.join(r, "usr", "bin", "bash.exe"))
                 if isfile(c)), None)


def exe_of(name, nt=None, which=shutil.which, env=None, isfile=os.path.isfile):
    """A bare command's program: PATH's first, except `bash` on Windows - Git Bash, or None when it is absent."""
    if (os.name == "nt" if nt is None else nt) and name.lower() in ("bash", "bash.exe"):
        return git_bash(True, which, env, isfile)
    return which(name)


def tool_path(path, nt=None, which=shutil.which, env=None, isfile=os.path.isfile):
    """`path` with Git's `usr\\bin` and `bin` first on Windows: the Unix tools a script run by bash calls (L-110).
    Unchanged where there is no Git Bash, and on every other OS."""
    bash = git_bash(nt, which, env, isfile)
    if not bash:
        return path
    top = ntpath.dirname(ntpath.dirname(bash))
    top = ntpath.dirname(top) if ntpath.basename(top).lower() == "usr" else top
    return ";".join([ntpath.join(top, "usr", "bin"), ntpath.join(top, "bin")] + ([path] if path else []))


class Refused(Exception):
    """Nothing runs; the verdict is NO-GO with this reason (and these lines, when there are several)."""

    def __init__(self, reason, lines=()):
        Exception.__init__(self, reason)
        self.lines = list(lines)


class CallError(Exception):
    """A wrong call: nothing runs, and the calls are printed."""


def result(counts, failures=(), lines=(), nogo=None, **data):
    return {"counts": counts, "failures": list(failures), "lines": list(lines), "nogo": nogo, "data": data}


def stamp():
    return _dt.datetime.now().astimezone().isoformat(timespec="seconds")


def rel(path, root):
    return os.path.relpath(str(path), str(root)).replace(os.sep, "/")


def shown(text):
    """A printed path never carries the home folder's name (it names a person): `~` stands in its place."""
    text = str(text)
    return text.replace(HOME, "~") if len(HOME) > 1 else text


# ----------------------------------------------------------- the load sample: a number, or WHY there is none
def busy_cpus(idle0, all0, idle1, all1, cpus):
    """Two GetSystemTimes samples as CPUs' worth of busy - a load average's own unit."""
    spent = all1 - all0
    if spent <= 0:
        raise OSError(f"GetSystemTimes did not advance ({all0} -> {all1})")
    return round((1.0 - (idle1 - idle0) / spent) * (cpus or 1), 2)


def win32_load(cpus=None, window_s=WIN32_LOAD_WINDOW_S, sleep=time.sleep):
    """Windows has no load average (`os.getloadavg` does not exist there). GetSystemTimes over a short
    window gives the busy fraction; times the CPU count it is in a load average's own unit, so the two
    kinds of box record numbers that mean the same thing. ctypes only: no spawn, nothing to hang on."""
    import ctypes
    from ctypes import wintypes

    k32 = ctypes.WinDLL("kernel32", use_last_error=True)

    def ticks():
        idle, kern, user = wintypes.FILETIME(), wintypes.FILETIME(), wintypes.FILETIME()
        if not k32.GetSystemTimes(ctypes.byref(idle), ctypes.byref(kern), ctypes.byref(user)):
            raise OSError(ctypes.get_last_error(), "GetSystemTimes failed")
        whole = lambda f: (f.dwHighDateTime << 32) | f.dwLowDateTime  # noqa: E731
        return whole(idle), whole(kern) + whole(user)     # kernel time INCLUDES idle, so this is the total

    idle0, all0 = ticks()
    sleep(window_s)
    idle1, all1 = ticks()
    return busy_cpus(idle0, all0, idle1, all1, cpus or os.cpu_count() or 1)


def sample_load(osmod=os, win32=win32_load):
    """(value, source) - never a bare None: a box that cannot be sampled records the reason, so no row
    is a silent blank and nobody has to guess what a missing load meant."""
    if hasattr(osmod, "getloadavg"):
        try:
            return round(osmod.getloadavg()[0], 2), "getloadavg1"
        except OSError as exc:
            return None, f"none: os.getloadavg() failed: {exc}"
    if win32 is None:
        return None, f"none: no sampler for os.name {osmod.name!r}"
    try:
        return win32(), f"GetSystemTimes/{WIN32_LOAD_WINDOW_S:g}s x ncpu"
    except Exception as exc:                  # a denied counter, a stopped clock, no ctypes: the reason IS the record
        return None, f"none: {type(exc).__name__}: {exc}"


# ------------------------------------- the seconds at an idle box: seconds / (1 + k x load / cpus), load the run's
def budget_box(man, box):
    """The manifest's budget entry for this box, {} when there is none or the budget cannot be read."""
    bud = man.get("budget") if "budget" not in top_errors(man) else None
    return ((bud or {}).get("boxes") or {}).get(box or "") or {}


def norm_k(man, box, cpus=None):
    """(k, source) - k relative to the box's CPUs, so one factor reads every box. The manifest box's fitted `load_k`
    (seconds per load unit, the budget's form) times its CPUs wins; else the fleet's median, DEFAULT_LOAD_K."""
    bb = budget_box(man, box)
    lk, n = bb.get("load_k"), bb.get("cpus") or cpus
    if is_num(lk) and lk >= 0 and is_num(n) and n > 0:
        return round(lk * n, 4), f"manifest {box} load_k {lk:g} x {n:g} cpus"
    return DEFAULT_LOAD_K, f"default {DEFAULT_LOAD_K:g} - the fleet's median, M0-T64d"


def normalise(rec, man):
    """The record's `seconds_norm` (and `loop_seconds_norm` beside a `loop_seconds`) from its end `load` - the
    1-minute average over the run's last minute - and `load_norm` naming the k. No load sample: null, the reason
    named - never the raw seconds copied in."""
    load, box = rec.get("load"), rec.get("box")
    cpus = rec.get("cpus") or budget_box(man, box).get("cpus")
    keys = ["seconds_norm"] + (["loop_seconds_norm"] if "loop_seconds" in rec else [])
    if not is_num(load) or not (is_num(cpus) and cpus > 0):
        src = str(rec.get("load_source") or "no load sample")
        why = "none: no CPU count" if is_num(load) else src if src.startswith("none:") else f"none: {src}"
        rec.update({k: None for k in keys}, load_norm=why)
        return rec
    k, src = norm_k(man, box, cpus)
    d = 1.0 + k * float(load) / float(cpus)
    for key, raw in (("seconds_norm", "seconds"), ("loop_seconds_norm", "loop_seconds")):
        if key in keys:
            rec[key] = round(float(rec[raw]) / d, 3) if is_num(rec.get(raw)) else None
    rec["load_norm"] = (f"k {k:g} ({src}) · load {load:g} / {cpus:g} cpus"
                        + (" · OUT OF RANGE: load > cpus" if load > cpus else ""))
    return rec


# ------------------------------------------------------------------------------------------------ manifest
def regex_error(rx, group):
    try:
        return None if group in re.compile(rx).groupindex else f"has no (?P<{group}>...) group"
    except (re.error, TypeError) as exc:
        return f"does not compile: {exc}"


def str_list(v):
    return isinstance(v, list) and all(isinstance(x, str) and x for x in v)


def is_num(v):
    return isinstance(v, (int, float)) and not isinstance(v, bool)


def is_note(key):
    """A note - read, never acted on: any `_` key, and the note names the fleet's manifests use."""
    return key.startswith("_") or key in NOTE_KEYS


def near(key, known):
    """` (did you mean `x`?)` for a key one slip from a known one - a misspelt key is named, never guessed."""
    hit = difflib.get_close_matches(key, sorted(known), n=1, cutoff=0.8)
    return f" (did you mean `{hit[0]}`?)" if hit else ""


def is_int(v):
    return isinstance(v, int) and not isinstance(v, bool)


def manual_of(s):
    """The lane of a scope run by name only (`manual: "<lane>"`; DEC-8, census L-53, L-83, L-91 - the design that
    names its lane and refuses an empty one), or None. `--all` and `--changed` print it SKIP with its lane and never run it, a path only such scopes
    check reads `owed`, never NO-GO; the loop and the sweep never arm its plants, `--redarm <scope>` does; a call that
    names it - `<scope>`, `--case`, `--claim` - runs it."""
    lane = s.get("manual") if isinstance(s, dict) else None
    return lane.strip() if isinstance(lane, str) and lane.strip() else None


def plant_cmd_error(s, p):
    """Why a plant's own `cmd` / `expected` (DEC-8, census L-139: its arm runs a narrower command than the scope's
    whole run) cannot be read, or None."""
    if "cmd" not in p:
        return "`expected` goes with the plant's own `cmd`"
    if not (isinstance(p["cmd"], str) and p["cmd"].strip()):
        return "`cmd` is the narrower command its arm runs - a non-empty string"
    if "case" in p:
        return "a plant's `cmd` never goes with a `case` - its arm runs one or the other"
    if "cmd" not in s:
        return "a plant's `cmd` belongs to a scope with a `cmd` (one with cases narrows by its plant's `case`)"
    if "{case}" in p["cmd"]:
        return "a plant's `cmd` holds no `{case}`"
    if "expected" in p and not (is_int(p["expected"]) and p["expected"] > 0):
        return "a plant's `expected` is a whole number > 0"
    return None


def plant_commands(s):
    """The narrower commands a scope's plants carry (`cmd`, DEC-8)."""
    return [p["cmd"] for p in (s.get("plants") or []) if isinstance(s, dict) and isinstance(p, dict)
            and isinstance(p.get("cmd"), str)] if isinstance(s, dict) and isinstance(s.get("plants"), list) else []


def commands(s):
    """The command strings a scope holds: `cmd`, `case_cmd`, `cases_cmd`, each `cases` entry."""
    if not isinstance(s, dict):
        return []
    cases = s.get("cases")
    return [c for c in [s.get(k) for k in ("cmd", "case_cmd", "cases_cmd")]
            + (list(cases.values()) if isinstance(cases, dict) else []) if isinstance(c, str)]


def scope_errors(name, s):
    if not isinstance(s, dict):
        return ["is not an object"]
    unknown = sorted(k for k in s if k not in SCOPE_KEYS and not is_note(k) and k not in NOT_TAKEN)
    out = [f"unknown key{'s' * (len(unknown) > 1)} " + ", ".join(f"`{k}`{near(k, SCOPE_KEYS)}" for k in unknown)] * bool(unknown)
    out += [NOT_TAKEN[k] for k in sorted(s) if k in NOT_TAKEN]
    if not NAME_RE.match(name) or name in COMMANDS or name == "smoke":
        out.append("a scope name is lowercase [a-z0-9_] and not list, report, selftest or smoke")
    runs = [k for k in ("cmd", "cases", "cases_cmd") if k in s]
    if "placeholder" in s and (runs or "case_cmd" in s):
        out.append("a placeholder runs nothing - drop `placeholder` when you give the scope its command")
    elif "placeholder" not in s and len(runs) != 1:
        out.append("needs exactly one of `cmd`, `cases`, `cases_cmd` - or a `placeholder`")
    cases = s.get("cases", [])
    if isinstance(cases, dict):
        out += ["`cases` as an object holds each case's command: drop `case_cmd`"] * ("case_cmd" in s)
        out += [f"case `{c}`: its command is not a string" for c, v in cases.items() if not isinstance(v, str)]
    elif not isinstance(cases, list):
        out.append("`cases` is a list of ids, or an object id -> command")
        cases = []
    elif ("cases" in s or "cases_cmd" in s) and "case_cmd" not in s:
        out.append("a list of cases or a `cases_cmd` needs a `case_cmd`")
    if "case_cmd" in s and "{case}" not in str(s["case_cmd"]):
        out.append("`case_cmd` holds `{case}`")
    if "{case}" in str(s.get("cmd", "")):
        out.append("`{case}` belongs in `case_cmd`, not `cmd`")
    out += [f"case id `{c}` has a space or a shell character" for c in cases if not ID_RE.match(str(c))]
    if s.get("parse", "gonogo") not in PARSERS:
        out.append(f"`parse` is one of {', '.join(PARSERS)}")
    if s.get("parse") == "regex" and regex_error(s.get("regex"), "passed"):
        out.append(f"`regex` {regex_error(s.get('regex'), 'passed')}")
    if "count" in s and s.get("parse", "gonogo") != "gonogo":
        out.append("`count` goes with the `gonogo` parse")
    elif "count" in s and regex_error(s["count"], "n"):
        out.append(f"`count` {regex_error(s['count'], 'n')}")
    if not isinstance(s.get("expected", 0), int) or isinstance(s.get("expected"), bool) or s.get("expected", 0) < 0:
        out.append("`expected` is an integer >= 0")
    if not isinstance(s.get("timeout_s", 1), (int, float)) or s.get("timeout_s", 1) <= 0:
        out.append("`timeout_s` is a number > 0")
    if not isinstance(s.get("exclusive", False), bool):
        out.append("`exclusive` is true or false")
    if not isinstance(s.get("rerun", False), bool):
        out.append("`rerun` is true or false")
    if not isinstance(s.get("outside", False), bool):
        out.append("`outside` is true or false")
    if "paths" in s and not str_list(s["paths"]):
        out.append("`paths` is a list of globs")
    if "box" in s and not (isinstance(s["box"], str) and s["box"].strip()):
        out.append("`box` names the one box that can run it")
    if "arms_at_once" in s and not (is_int(s["arms_at_once"]) and s["arms_at_once"] >= 1):
        out.append("`arms_at_once` is an integer >= 1")
    if "manual" in s and not (isinstance(s["manual"], str) and s["manual"].strip()):
        out.append("`manual` names the lane that runs it - a non-empty string")
    if "scratch_include" in s:
        inc = s["scratch_include"]
        bad = [p for p in (inc if str_list(inc) else []) if not p.strip() or p.startswith(("/", "\\")) or p.endswith(("/", "\\"))
               or re.match(r"^[A-Za-z]:", p) or ".." in p.replace("\\", "/").split("/") or any(c in p for c in "*?[")]
        if not str_list(inc) or not inc or bad:
            out.append("`scratch_include` is a list of files git ignores that the copy must hold, each from the root - "
                       "never a folder, a glob or a path out of the tree" + (f": {bad[0]!r}" if bad else ""))
        elif any(secret(x) for p in inc for x in p.replace("\\", "/").split("/")):
            out.append("`scratch_include` names a secret file - a secret is never copied")
    if "seed" in s:
        sd = s["seed"]
        bad = [p for p in (sd if str_list(sd) else []) if rel_error(p)]
        if not str_list(sd) or bad:
            out.append("`seed` is a list of tree files the copy leaves out that a plant needs, each from the root with "
                       "`/` - never a path out of the tree" + (f": {bad[0]!r}" if bad else ""))
        elif any(secret(x) for p in sd for x in p.split("/")):
            out.append("`seed` names a secret file - a secret is never copied")
    if not all(isinstance(p, int) and not isinstance(p, bool) for p in s.get("free_ports", [])):
        out.append("`free_ports` is a list of port numbers")
    if "needs" in s and need_error(s["needs"]):
        out.append(need_error(s["needs"]))
    plants, seen = s.get("plants", []), set()
    if not isinstance(plants, list):
        out.append("`plants` is a list of {id, patch}")
        plants = []
    for p in plants:
        extra = sorted(k for k in p if k not in PLANT_KEYS and not is_note(k)) if isinstance(p, dict) else []
        pid = p.get("id") if isinstance(p, dict) else None
        if extra:
            out.append(f"plant `{pid}`: unknown key{'s' * (len(extra) > 1)} "
                       + ", ".join(f"`{k}`{near(k, PLANT_KEYS)}" for k in extra))
        elif isinstance(p, dict) and "cmd" in p and "patch" not in p:
            out.append(f"plant `{pid}`: a `cmd` with no `patch` - the in-place plant (the scope's command with its bug "
                       f"injected, run in the tree) is not taken (DEC-8): its `patch` plants the bug in its copy, its "
                       f"`cmd` is the narrower command that sees it")
        elif not isinstance(p, dict) or not all(isinstance(p.get(k), str) and p.get(k) for k in ("id", "patch")):
            out.append(f"{PLANT_FORM}: {p!r}")
        elif "case" in p and not (isinstance(p["case"], str) and ID_RE.match(p["case"])):
            out.append(f"plant `{p['id']}`: `case` is one case id of the scope")
        elif ("cmd" in p or "expected" in p) and plant_cmd_error(s, p):
            out.append(f"plant `{p['id']}`: {plant_cmd_error(s, p)}")
        elif "targets" in p and not (str_list(p["targets"]) and p["targets"] and all(
                t.strip() and not t.startswith("/") and ".." not in t.replace("\\", "/").split("/")
                and not re.match(r"^[A-Za-z]:", t) for t in p["targets"])):
            out.append(f"plant `{p['id']}`: `targets` is a list of the files it writes (or reads), each from the root")
        elif not ID_RE.match(p["id"]) or p["id"] in seen:
            out.append(f"plant id `{p['id']}` is not a unique id")
        else:
            seen.add(p["id"])
    return out


def path_error(key, v):
    """Why `v` is no path this runner can use for `key`, or None - a `{name}` in it is a placeholder nothing fills."""
    if not isinstance(v, str) or not v.strip():
        return f"`{key}` is a path"
    ph = PLACEHOLDER_RE.search(v)
    return f"`{key}` holds `{ph.group(0)}`, a placeholder this runner does not fill" if ph else None


def rel_error(p):
    """Why `p` is no path from the root written with `/`, or None: empty, absolute, a drive, a backslash, a `.`,
    `..` or empty segment, a glob."""
    if not isinstance(p, str) or not p or p != p.strip() or "\\" in p or p.startswith("/") or re.match(r"^[A-Za-z]:", p):
        return "no relative path written with `/`"
    if any(x in ("", ".", "..") for x in p.split("/")) or any(c in p for c in "*?["):
        return "no relative path written with `/`"
    return None


def keep_error(p):
    """Why `p` is no `scratch_keep` entry, or None (census L-67): a folder from the root whose last segment is a name
    the copy drops or empties (`EXCLUDES`, `EMPTIED`; `ROOT_EXCLUDES` at the root) and no earlier segment is one -
    an entry that could keep nothing is named, never a silent no-op. Never `.git` (DEC-4: never copied) or a secret."""
    why = path_error("scratch_keep", p) or (f"`scratch_keep` entry `{p}` is {rel_error(p)}" if rel_error(p) else None)
    if why:
        return why
    parts = p.split("/")
    if ".git" in parts or any(secret(x) for x in parts):
        return f"`scratch_keep` entry `{p}` names `.git` or a secret - never copied"
    drops = lambda k, x: x in EXCLUDES or x in EMPTIED or (k == 0 and x in ROOT_EXCLUDES)   # noqa: E731
    if not drops(len(parts) - 1, parts[-1]):
        return f"`scratch_keep` entry `{p}` keeps nothing: `{parts[-1]}` is no folder the copy drops or empties"
    if any(drops(k, x) for k, x in enumerate(parts[:-1])):
        return f"`scratch_keep` entry `{p}` sits inside a folder the copy drops - keep that folder instead"
    return None


def top_errors(man):
    """{key: why} - each known top-level key whose value this runner cannot read: the part it drives (PARTS) is
    NOT RUN, named, and nothing is guessed in its place."""
    errs = {}
    if man.get("smoke") is not None and not (isinstance(man["smoke"], str) and man["smoke"].strip()):
        errs["smoke"] = "`smoke` is a command or null"
    jc = man.get("jobs_cap", 8)
    if not isinstance(jc, int) or isinstance(jc, bool) or jc < 1:
        errs["jobs_cap"] = "`jobs_cap` is an integer >= 1"
    for key, default in (("logs_dir", "logs"), ("anchor", ANCHOR_DEFAULT)):
        why = path_error(key, man.get(key, default))
        if why:
            errs[key] = why
    te = man.get("tree_extra", [])
    if not isinstance(te, list) or not all(isinstance(p, str) and not path_error("x", p) for p in te):
        errs["tree_extra"] = "`tree_extra` is a list of paths"
    sk = man.get("skip_classes", [])
    if not isinstance(sk, list) or not all(isinstance(c, dict) and str_list(c.get("match")) and isinstance(c.get("reason"), str)
                                           and c["reason"] for c in sk):
        errs["skip_classes"] = 'a skip class is {"match": ["<glob>"], "reason": "<why no scope grades it>"}'
    vs = man.get("vars", {})
    if not isinstance(vs, dict) or not all(str_list(v) for v in vs.values()):
        errs["vars"] = "`vars` maps a name to a list of candidate paths"
    bud = man.get("budget", {})
    boxes = bud.get("boxes", {}) if isinstance(bud, dict) else None
    if not isinstance(boxes, dict) or not all(isinstance(b, dict) and all(b.get(k) is None or is_num(b[k]) for k in (
            "base_s", "per_case_s", "load_k", "band_pct", "at_cases", "cpus")) and (is_num(b.get("at_cases")) or not b.get("base_s"))
                                              for b in boxes.values()):          # null: a box not measured yet
        errs["budget"] = '`budget` is {"boxes": {"<box>": {"base_s": <s>, "at_cases": <n>, ...}}}'
    av = man.get("adapter_vars", [])
    if not isinstance(av, list) or not all(isinstance(v, str) and v for v in av):
        errs["adapter_vars"] = "`adapter_vars` is a list of environment variable names"
    ks = man.get("scratch_keep", [])
    why = ("`scratch_keep` is a list of the folders the copy keeps whole" if not isinstance(ks, list)
           else next(filter(None, map(keep_error, ks)), None))
    if why:
        errs["scratch_keep"] = why
    return errs


def blocked(man):
    """{scope: why} - every scope this runner cannot read whole: an unknown key, a value outside its sets, a
    placeholder a bad `vars` cannot fill. Each is NOT RUN, named, and never run without its setting."""
    bad_vars, out = top_errors(man).get("vars"), {}
    for n, s in (man.get("scopes") or {}).items():
        errs = scope_errors(n, s)
        held = sorted({m for c in commands(s) + plant_commands(s) for m in PLACEHOLDER_RE.findall(c)} - {"{python}", "{case}"})
        if bad_vars and held and not errs:
            errs = [f"{', '.join(held)}: {bad_vars}"]
        if errs:
            out[n] = "; ".join(errs)
    return out


def manifest_lines(man):
    """One WARN line per unknown top-level key, one NOT RUN line per part a bad known key drives."""
    return ([f"WARN top-level key `{k}`: unknown to this runner{near(k, TOP_KEYS)} - read as nothing, so a scope "
             f"that needs it runs without it (map it into the scopes, or make it a note)"
             for k in man if k not in TOP_KEYS and not is_note(k)]
            + [f"NOT RUN ({why}) - {PARTS[k]}" for k, why in top_errors(man).items()])


def logs_of(man, root):
    """<root>/<logs_dir> - refused, named, when `logs_dir` is no path this runner can use: every run opens its
    logs and appends its record there, and `report` reads them there."""
    why = top_errors(man).get("logs_dir")
    if why:
        raise Refused(f"NOT RUN ({why}) - every run opens its logs and appends its record there: nothing ran")
    return Path(root) / man.get("logs_dir", "logs")


def load_manifest(path):
    """The manifest, read as far as it can be: only an unreadable file or no `scopes` refuses the run. A note is
    read as a note; a scope this runner cannot read whole is NOT RUN, named (`blocked`), while the rest run; an
    unknown top-level key is a WARN line, a bad known one NOT RUNs the part it drives (`manifest_lines`). A
    misspelt key is never guessed: its scope does not run - so a manifest a project kept at adoption still runs
    every scope this runner understands."""
    try:
        man = json.loads(Path(path).read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        raise Refused(f"manifest {os.path.basename(str(path))}: {type(exc).__name__}: {exc} - nothing ran")
    if not isinstance(man, dict):
        raise Refused("the manifest is not a JSON object - nothing ran")
    if not isinstance(man.get("scopes"), dict) or not man["scopes"]:
        raise Refused("`scopes` is missing, empty or not an object - nothing ran")
    return man


def spec_hash(sc):
    """What a scope checks, as a hash: its entries in the anchor stand only while this stays the same."""
    return hashlib.sha1(json.dumps({k: sc.get(k) for k in SPEC_KEYS}, sort_keys=True).encode()).hexdigest()[:12]


def need_error(needs):
    """Why a scope's `needs` is no list this runner can probe, or None (M1-T37h, N-20): each entry one `port` that must
    answer (its stack up) or one `path` from the root that must exist on this box, and the one line that fixes it."""
    form = ("`needs` is a list of {\"port\": <n>, \"fix\": \"<the one line that starts it>\"} or {\"path\": \"<from the "
            "root>\", \"fix\": \"<the one line that puts it there>\"}")
    if not isinstance(needs, list) or not needs:
        return form
    for nd in needs:
        if (not isinstance(nd, dict) or set(nd) - NEED_KEYS or ("port" in nd) == ("path" in nd)
                or not isinstance(nd.get("fix"), str) or not nd["fix"].strip() or "\n" in nd["fix"]
                or ("port" in nd and not (is_int(nd["port"]) and 0 < nd["port"] < 65536))
                or ("path" in nd and (not isinstance(nd["path"], str) or rel_error(nd["path"])))):
            return f"{form}: {nd!r}"
    return None


def need_unmet(sc, root):
    """(why, the one line that fixes it) of the first `needs` entry that does not hold on this box now - the scope cannot
    start here (N-20) - or None. Probed before any command of the scope starts; nothing is started or stopped."""
    for nd in sc.get("needs") or []:
        if "port" in nd and not port_open(nd["port"]):
            return f"cannot start here: nothing answers on :{nd['port']} - its stack is down", nd["fix"]
        if "path" in nd and not (Path(root) / nd["path"]).exists():
            return f"cannot start here: {nd['path']} is not on this box", nd["fix"]
    return None


def clean_floor(name, logs, box, recs=None):
    """The scope's floor where the manifest types no `expected` (M1-T37h, N-11) -> (cases, "<ts> by <task>") or (0, None):
    the cases its last clean run on this box listed - the newest record of a whole run (no `--case`, no red arm, no case
    vouched by the anchor) whose entry for it is GO, passed plus failed plus waived. A red run never sets it: a run below
    the floor is red, so the floor never follows a bad run down; a typed `expected` always wins (lower it by typing one)."""
    for r in green_recs(logs) if recs is None else recs:
        e = (r.get("scopes") or {}).get(name) if r.get("box") == box else None
        if (isinstance(e, dict) and e.get("verdict") == "GO" and is_int(e.get("passed")) and not e.get("vouched")
                and r.get("mode") not in ("case", "redarm") and r.get("case") is None):
            return (e["passed"] + int(e.get("failed") or 0) + len(e.get("waived") or []),
                    f"{r.get('ts', '?')} by {r.get('task', '?')}")
    return 0, None


def owed_on(sc, box):
    return bool(sc.get("box")) and sc["box"].strip().lower() != box.strip().lower()


# ------------------------------------------------------------------------------------ one command, one scope
def parse(sc, text, rc):
    """((passed, failed, skipped) or None, the NO-GO reasons the output itself carries)."""
    kind, lines = sc.get("parse", "gonogo"), [s.strip() for s in text.splitlines()]
    if kind == "exit":                           # a command that reports an exit code only: one case
        return ((1, 0, 0), []) if rc == 0 else ((0, 1, 0), [f"exit {rc}, want: {sc.get('good', 'exit 0')}"])
    if kind == "gonogo":                         # the LAST verdict line decides, and the exit code must agree
        at = [i for i, s in enumerate(lines) if VERDICT_RE.match(s) or WAIVED_RE.match(s)]
        if not at:
            return None, [f"no `=== GO ===` / `=== NO-GO: ... ===` line (exit {rc})"]
        if WAIVED_RE.match(lines[at[-1]]):       # a waiver with exit 0 (`waiver` takes the one that agrees)
            return None, [f"the verdict says NOT RUN ({WAIVED_RE.match(lines[at[-1]]).group(1)}) but the exit code is {rc}"]
        own = VERDICT_RE.match(lines[at[-1]]).group(1)
        if (own == "GO") != (rc == 0):
            return None, [f"the verdict says {own.split(':')[0]} but the exit code is {rc}"]
        notes = [] if own == "GO" else [f"its own verdict {own}"]
        if sc.get("count"):                      # the case count, read from the output - whole (M1-T37h)
            found = list(re.finditer(sc["count"], text, re.M))
            if not found:
                return None, ["`count` matched nothing"]
            counts, more = count_read(found[-1], text, own)
            return counts, notes + more
        above = next((s for s in reversed(lines[:at[-1]]) if s), "")
        found = COUNTS_RE.search(above)          # `N passed, M failed, K skipped` directly above the verdict -
        if found:                                # a counts line further up is some other run's, quoted
            return tuple(int(g) for g in found.groups()), notes
        return ((1, 0, 0) if own == "GO" else (0, 1, 0)), notes     # else the command is one case
    if kind == "regex":
        found = list(re.finditer(sc["regex"], text, re.M))
        if not found:
            return None, ["`regex` matched nothing"]
        g = found[-1].groupdict()
        return tuple(int(g.get(k) or 0) for k in ("passed", "failed", "skipped")), []
    hits = [s for s in lines if (JEST_LINE if kind == "jest" else PYTEST_LINE).search(s)]
    if not hits:
        return None, [f"no {kind} summary line"]
    n = {"passed": 0, "failed": 0, "skipped": 0}
    for num, word in PAIR_RE.findall(hits[-1]):
        n["failed" if word.startswith("error") else "skipped" if word == "todo" else word] += int(num)
    return (n["passed"], n["failed"], n["skipped"]), []


def count_read(m, text, own):
    """The last match of a scope's `count`, read whole (M1-T37h) -> ((passed, failed, skipped), the NO-GO reasons it adds).
    A pattern naming `(?P<f>...)` failures or `(?P<k>...)` skips (census L-20) is read by its groups: `n` the cases, `n - f`
    passed; a GO over a failure or a skip it names is red. Else the line the match stands on is read by its own words
    (census L-123, L-138; COUNT_WORD_RE, COUNT_KV_RE): `4 failed | 272 passed (276)` is 272 passed, 4 failed, and
    `passed=128 failed=1` is 128 passed, 1 failed - a `passed` the line does not name is `n - failed`; a GO over a failure
    the line names is red. A line with none of those words keeps the pattern's `n`: the cases on GO, (0, n, 0) on NO-GO."""
    n, g = int(m.group("n")), m.groupdict()
    if "f" in g or "k" in g:
        f, k = int(g.get("f") or 0), int(g.get("k") or 0)
        return (max(n - f, 0), f, k), ([f"its verdict says GO but its counts line names {f} failure(s), {k} skip(s)"]
                                       if own == "GO" and (f or k) else [])
    start, end = text.rfind("\n", 0, m.start()) + 1, text.find("\n", m.end())
    line, got = text[start:len(text) if end < 0 else end], {}
    for num, word in COUNT_WORD_RE.findall(line) + [(num, word) for word, num in COUNT_KV_RE.findall(line)]:
        got[word.rstrip("s") if word.startswith("error") else word] = int(num)     # one count per word: the last
    if not got:
        return ((n, 0, 0) if own == "GO" else (0, max(n, 1), 0)), []
    f, k = got.get("failed", 0) + got.get("error", 0), got.get("skipped", 0) + got.get("todo", 0)
    return ((got["passed"] if "passed" in got else max(n - f, 0)), f, k), (
        [f"its verdict says GO but its counts line names {f} failure(s)"] if own == "GO" and f else [])


def waiver(sc, text, rc):
    """Why a `gonogo` command was waived - its LAST verdict line `=== NOT RUN (waived ...) ===`, exit non-zero -
    or None. A waiver is a legitimate end (M1-D6): counted against `expected`, never a pass and never a fail,
    named on the run's lines. Any other NOT RUN line is no verdict; a waiver beside exit 0 is red (`parse`)."""
    if sc.get("parse", "gonogo") != "gonogo" or rc in (0, None):
        return None
    last = next((s for s in reversed([s.strip() for s in text.splitlines()])
                 if VERDICT_RE.match(s) or WAIVED_RE.match(s)), "")
    hit = WAIVED_RE.match(last)
    return hit.group(1) if hit else None


def port_open(port):
    with contextlib.suppress(OSError):
        with socket.create_connection(("127.0.0.1", int(port)), timeout=0.5):
            return True
    return False


def argv_of(cmd, man, root, case=None):
    """shlex (POSIX rules) splits the command - no shell, so nothing expands; {python} is this interpreter,
    a manifest var its first existing candidate (never symlink-resolved: a venv is known by the path it is
    invoked through), {case} the case id."""
    values = {"python": real_python()}
    for key, cands in ({} if "vars" in top_errors(man) else man.get("vars") or {}).items():
        values[key] = next((os.path.abspath(str(Path(root) / c)) for c in cands if (Path(root) / c).is_file()), None)
    toks = []
    for tok in shlex.split(cmd):
        for key, val in values.items():
            if "{" + key + "}" in tok:
                if val is None:
                    raise ValueError(f"{{{key}}}: none of {man['vars'][key]} exists")
                tok = tok.replace("{" + key + "}", val)
        toks.append(tok.replace("{case}", case) if case is not None else tok)
    if not toks:
        raise ValueError("an empty command")
    exe = toks[0] if os.path.dirname(toks[0]) else exe_of(toks[0])
    if not exe:
        raise ValueError(f"{toks[0]!r} is not on PATH" + (" - on Windows `bash` is Git Bash, never WSL's launcher"
                                                          if os.name == "nt" and toks[0].lower() in ("bash", "bash.exe") else ""))
    return [exe] + toks[1:]


def new_group():
    return {"creationflags": subprocess.CREATE_NEW_PROCESS_GROUP} if os.name == "nt" else {"start_new_session": True}


def stop_tree(proc):
    """Only the process group THIS run spawned. SIGINT first, so a runner's own teardown (the stack it
    booted) runs; then SIGKILL. Windows: taskkill /T on the child's own tree."""
    if os.name == "nt":
        subprocess.run(["taskkill", "/PID", str(proc.pid), "/T", "/F"], stdout=subprocess.DEVNULL,
                       stderr=subprocess.DEVNULL)
    else:
        for sig, grace in ((signal.SIGINT, 15), (signal.SIGKILL, 5)):
            with contextlib.suppress(OSError):
                os.killpg(proc.pid, sig)
            with contextlib.suppress(subprocess.TimeoutExpired):
                proc.wait(timeout=grace)
                return
    proc.wait()


class Interrupted(KeyboardInterrupt):
    """The run was stopped by a signal (M1-T37i, census L-41, L-45): raised once in the main thread by `on_signal`, ended
    `=== NO-GO: stopped by <signal> ===` with no record - a stopped run says nothing about the tree."""

    def __init__(self, name):
        super().__init__(name)
        self.name = name


def live_add(proc):
    """Track one command from its start. -> False, and nothing tracked, once the run is stopped: the command is not
    to be left running - the caller stops it itself (a group never outlives the run that started it)."""
    with LIVE_LOCK:
        if STOP.is_set():
            return False
        LIVE.add(proc)
        return True


def live_drop(proc):
    with LIVE_LOCK:
        LIVE.discard(proc)


def stop_live():
    """Stop every command the run still has live - the process GROUPS it started, never another process: SIGINT to
    each at once, SIGKILL to what is still there after the grace (all of them side by side, so the stop takes the grace
    once, never once per command). The foreign sleeper beside the run is in none of them (M1-T37i, census L-41)."""
    with LIVE_LOCK:
        procs = [p for p in LIVE if p.poll() is None]
    if os.name == "nt":
        for p in procs:
            stop_tree(p)
        return
    for sig, grace in ((signal.SIGINT, 15), (signal.SIGKILL, 5)):
        for p in procs:
            with contextlib.suppress(OSError):
                os.killpg(p.pid, sig)
        end = time.monotonic() + grace
        procs = [p for p in procs if wait_until(p, end)]
        if not procs:
            return


def wait_until(proc, end):
    """True while `proc` has not ended by the monotonic time `end`."""
    while proc.poll() is None:
        if time.monotonic() >= end:
            return True
        time.sleep(0.02)
    return False


def stop_note(label=None):
    """Why a command or an arm did not start (or did not end): the signal that stopped the run."""
    name = STOPPED_BY[0] if STOPPED_BY else "a signal"
    return f"stopped by {name}" + (f" - {label} not started" if label else "")


def on_signal(signum, _frame):
    """SIGINT, SIGTERM and SIGHUP take this one path (census L-41, L-45): STOP is set, so no command or arm starts after
    it; every live command's own group is stopped; `Interrupted` is raised in the main thread - once: a second signal
    while the run unwinds raises nothing, the unwinding (a red arm's `finally`: pool shut down, parts joined, copies
    removed) is what the first one asked for."""
    with LIVE_LOCK:
        first = not STOP.is_set()
        if first:
            STOPPED_BY.append(signal.Signals(signum).name)
            STOP.set()
    if first:
        stop_live()
        raise Interrupted(STOPPED_BY[0])


def sigint_default():
    """Called first in `main()` (census L-54, L-114): SIGINT ignored on arrival - a runner started by a script as a bare
    `cmd &`, or under `nohup`, is handed an ignore - becomes Python's own handler again. An ignored signal is inherited
    through exec: left, every command would start with SIGINT ignored, `stop_tree`'s SIGINT would reach none and a
    timed-out command would die at SIGKILL, 15 s late. Main thread only; never raises."""
    if threading.current_thread() is not threading.main_thread():
        return
    with contextlib.suppress(ValueError, OSError):
        if signal.getsignal(signal.SIGINT) == signal.SIG_IGN:
            signal.signal(signal.SIGINT, signal.default_int_handler)


@contextlib.contextmanager
def stop_path():
    """The run's stop path, in force for one `main()` and put back after it: on the main thread the three signals go to
    `on_signal`; STOP and LIVE start clean. Elsewhere (a worker thread, a host that owns the signals) nothing is
    installed - the run is not stoppable by a signal, and nothing else changes."""
    STOP.clear()
    STOPPED_BY.clear()
    LIVE.clear()
    if threading.current_thread() is not threading.main_thread():
        yield
        return
    was = {}
    for name in STOP_SIGNALS:
        sig = getattr(signal, name, None)
        if sig is not None:
            with contextlib.suppress(ValueError, OSError):
                was[sig] = signal.signal(sig, on_signal)
    try:
        yield
    finally:
        for sig, h in was.items():
            with contextlib.suppress(ValueError, OSError):
                signal.signal(sig, h if h is not None else signal.SIG_DFL)


class ScopeRun:
    """One scope's tally in a run; its verdict is derived from the counts, never stated."""

    def __init__(self, name, spec, expected, log):
        self.name, self.spec, self.expected, self.log = name, spec, expected, Path(log)
        self.passed = self.failed = self.skipped = 0
        self.seconds, self.skip, self.owed, self.notrun, self.reasons = 0.0, None, None, None, []
        self.started = self.ended = None
        self.listed, self.booked, self.case_paths, self.suite = None, False, None, None   # cases that are files
        self.case_now, self.case_out, self.vouched, self.vouched_n, self.pick = {}, {}, 0, 0, None
        self.green = None                                    # ("<ts> by <task>", counts) of the pass it stands on (M1-T36)
        self.known = None                                    # ("<ts> by <task>", counts) of the red it stands on (M1-T66)
        self.still = {}                                      # case -> "<ts> by <task>": a known red case, not started
        self.proof = None                                    # the fingerprint that pass (or that red) stands on
        self.fp = False                                      # what its record writes: False, none; None, the bytes moved
        self.unit_out, self.reused = {}, {}                  # case -> (GO, [p, f, k]) it ran; case -> "<ts> by <task>"
        self.waived = []                                     # "<label> (<why>)" per waived case (M1-D6)
        self.crashed = None                                  # "exit 0x..." / "signal N NAME": a native fault ended a unit
        self.cannot = None                                   # (why, fix): a `needs` entry unmet here - NOT RUN (N-20)
        self.floor = None                                    # "<ts> by <task>": `expected` read from that clean run (N-11)

    def ran(self):
        return not (self.skip or self.owed or self.notrun or self.cannot or self.green or self.known)

    def red(self):
        """The NO-GO reasons, [] when GO - a scope that did not run (placeholder, owed, NOT RUN) is never red
        itself, and never GO: the loop reads NO-GO while any scope is NOT RUN (run_scopes)."""
        if not self.ran():
            return []
        out = list(self.reasons)
        if self.passed == 0 and not out:
            out.append("zero passed")
        got = self.passed + self.failed + self.vouched_n + len(self.waived)   # read against the cases it LISTED:
        if got < self.expected:                               # the anchor's own counts for the ones it vouched for,
            out.append(f"{got} case(s) < expected {self.expected}"         # a waived case as listed, never the ran alone
                       + (f" ({self.vouched_n} vouched by the anchor)" if self.vouched_n else "")
                       + (f" ({len(self.waived)} waived)" if self.waived else "")
                       + (f" (the floor read from the last clean run, {self.floor} - no `expected` typed)"
                          if self.floor else ""))
        return out

    def record(self):
        if self.green:
            return {"verdict": "GO", "not_rerun": self.green[0]}
        if self.known:
            return {"verdict": "NO-GO", "still_failing": self.known[0]}
        if self.skip:
            return {"verdict": "SKIP", "reason": self.skip}
        if self.owed:
            return {"verdict": "OWED", "box": self.owed}
        if self.notrun:
            return {"verdict": "NOT RUN", "reason": self.notrun}
        if self.cannot:
            return {"verdict": "NOT RUN", "reason": self.cannot[0], "fix": self.cannot[1]}
        return {"passed": self.passed, "failed": self.failed, "skipped": self.skipped,
                "seconds": round(self.seconds, 3), "verdict": "NO-GO" if self.red() else "GO",
                **({"crashed": self.crashed} if self.crashed else {}),
                **({"vouched": self.vouched} if self.vouched else {}), **({"waived": self.waived} if self.waived else {}),
                **({"reused": dict(sorted(self.reused.items()))} if self.reused else {})}

    def line(self, w, box):
        if self.green:
            return (f"{self.name:<{w}}GO (already GO on these bytes at {self.green[0]}, fingerprint "
                    f"{(self.proof or '?')[:12]} \u2014 not re-run)")
        if self.known:
            return (f"{self.name:<{w}}NO-GO (still failing since {self.known[0]}, fingerprint {(self.proof or '?')[:12]} "
                    f"\u2014 not re-run: a file it stands on changed, or `--force`, runs it)")
        if self.skip:
            return f"{self.name:<{w}}SKIP ({self.skip})"
        if self.notrun:
            return f"{self.name:<{w}}NOT RUN ({self.notrun})"
        if self.cannot:
            return f"{self.name:<{w}}NOT RUN ({self.cannot[0]}) - fix: {self.cannot[1]}"
        if self.owed:
            return f"{self.name:<{w}}owed on {self.owed} (this box: {box}) - not run here, never NO-GO"
        return (f"{self.name:<{w}}{f'{self.passed}/{self.failed}/{self.skipped}':<10}{self.seconds:7.2f} s  "
                f"{'NO-GO' if self.red() else 'GO'}" + (f" · {len(self.waived)} waived" if self.waived else "")
                + (f" ({OUTSIDE_WHY})" if outside(self.spec) else "")
                + (f" ({len(self.reused)} case(s) already GO on these bytes \u2014 not re-run)" if self.reused else "")
                + (f" ({len(self.still)} case(s) still failing on these bytes \u2014 not re-run: "
                   + "; ".join(f"{c} since {s}" for c, s in sorted(self.still.items())) + ")" if self.still else ""))


def run_command(sr, label, cmd, case, root, man, env, task, box):
    """One command. The scope's log gets its header BEFORE the command starts; the output streams into a
    part file beside the log - on disk even if this runner dies - and joins the log as one block when the
    command ends. -> (exit code or None, output, seconds, why it did not run or None, timed out)."""
    spec = sr.spec
    with LOCK:
        PART[0] += 1
        part = Path(f"{sr.log}.{os.getpid()}.{PART[0]}.part")
        with open(sr.log, "a", encoding="utf-8") as fh:
            fh.write(f"== {stamp()} {label} · task {task} · box {box} :: {cmd}\n")
    t0, rc, note, timed_out, out = time.monotonic(), None, None, False, ""
    busy = [p for p in spec.get("free_ports", []) if port_open(p)]
    if STOP.is_set():
        note = f"not started: {stop_note()}"                      # no command starts after a stop (census L-41, L-45)
    elif busy:
        note = f"NOT RUN (:{busy[0]} answers - a stack this run did not start: never reused, never stopped)"
    else:
        try:
            argv = argv_of(cmd, man, root, case)
        except ValueError as exc:
            note = f"not started: {exc}"
        else:
            try:
                with open(part, "wb") as fh:
                    try:
                        proc = subprocess.Popen(argv, cwd=str(Path(root) / spec.get("cwd", ".")), env=env,
                                                stdin=subprocess.DEVNULL, stdout=fh, stderr=subprocess.STDOUT,
                                                **new_group())
                    except OSError as exc:
                        note = f"not started: {exc}"
                    else:
                        try:
                            if not live_add(proc):                 # stopped between the check and the start
                                stop_tree(proc)
                                note = f"not started: {stop_note()}"
                            else:
                                try:
                                    rc = proc.wait(timeout=float(spec.get("timeout_s", 900)))
                                except subprocess.TimeoutExpired:
                                    timed_out = True
                                    stop_tree(proc)
                        finally:                                   # an exception here (the stop signal's) leaves no group behind
                            if proc.poll() is None:
                                stop_tree(proc)
                            live_drop(proc)
                if STOP.is_set() and rc is not None and note is None:
                    note = stop_note()                             # a command this run's stop ended: not a verdict of its own
            except Interrupted:                                    # the stop signal, in the main thread: the block still joins
                with contextlib.suppress(OSError):
                    out = part.read_bytes().decode("utf-8", "replace").replace("\r\n", "\n")
                joined(sr, label, None, stop_note(), False, time.monotonic() - t0, out)
                raise
            finally:                                               # the part file is this run's own: joined below, never left
                with contextlib.suppress(OSError):
                    out = part.read_bytes().decode("utf-8", "replace").replace("\r\n", "\n")
                with contextlib.suppress(OSError):
                    part.unlink()
    secs = time.monotonic() - t0
    joined(sr, label, rc, note, timed_out, secs, out)
    return rc, out, secs, note, timed_out


def joined(sr, label, rc, note, timed_out, secs, out):
    """The command's block in its scope's log: its end line, then what it printed."""
    crash = crash_of(rc)
    with LOCK, open(sr.log, "a", encoding="utf-8") as fh:
        fh.write(f"-- {label} · exit={'timeout' if timed_out else note or rc} · {secs:.2f} s\n"
                 + (f"(died of a native fault: {crash})\n" if crash else "")
                 + out + ("\n" if out and not out.endswith("\n") else "") + "\n")


def crash_of(rc):
    """How a command that died of a native fault ended - `exit 0xC0000005`, `signal 9 SIGKILL` - or None (census L-69,
    L-86): an NTSTATUS exit >= 0xC0000000 on Windows, a signal on POSIX (a negative return code). What such a command
    printed, or did not, says nothing about what it checks: a red arm reads it ERROR, clean or planted, never RED."""
    if not is_int(rc) or (rc >= 0 and not (os.name == "nt" and rc >= 0xC0000000)):
        return None
    if rc >= 0:
        return f"exit 0x{rc:08X}"
    with contextlib.suppress(ValueError):
        return f"signal {-rc} {signal.Signals(-rc).name}"
    return f"signal {-rc}"


def arm_env(env, planted=False):
    """`env` with `PB_PLANT` dropped - a caller's own value reaches no command - and "1" in a plant arm's scope command
    (census L-140): a scope may stop at its first failure under it (`--max-failures=1`), a plant needs one red."""
    env.pop(PLANT_ENV, None)
    if planted:
        env[PLANT_ENV] = "1"
    path = tool_path(env.get("PATH"))                      # Windows: Git's Unix tools first (L-110); anywhere else unchanged
    if path != env.get("PATH"):
        env["PATH"] = path
    return case_env(env)


def case_env(env):
    """Every command's environment (census L-111, M1-T37i): `PB_PYTHON`, this harness's own interpreter - a command that is
    not Python (the canonical `capture_web.mjs` reads it) never spawns whichever `python` the PATH finds first, a
    stdlib-less 3.14 ahead of the 3.12 - and `PYTHONFAULTHANDLER=1`, so a native crash leaves its Python stack in the log."""
    env["PB_PYTHON"] = sys.executable
    env["PYTHONFAULTHANDLER"] = "1"
    return env


def src_root(root):
    """The tree under test, absolute (`PB_SRC_ROOT`, census L-42): a red arm's commands run in a scratch copy that holds no
    `data/` or `models/` (annex §A.7) - what they read there, they read from this."""
    return os.path.abspath(str(root))


def unit_estimates(logs, box, todo):
    """{label: seconds or None} - what each unit still to run took the last time this box ran its scope: that
    record's scope seconds over the cases it ran (`case_go` + `case_red`, less the `reused`), one command when it
    lists none. None where this box has no record of the scope. Display only: read after the scopes are chosen, on
    a terminal only (M1-T56, N-21); `--eta` reads the same (M1-T68, DEC-10's first reading: "first run" where None).
    A case this box last ran alone (`--case`) reads that run's own seconds, never spread over its scope's other cases."""
    last, one = {}, last_runs(logs, box, alone=True)
    for name, e in last_runs(logs, box).items():
        n = len(e.get("case_go") or {}) + len(e.get("case_red") or []) - len(e.get("reused") or {})
        last[name] = entry_num(e, "seconds") / max(1, n)
    return {label: (one.get((sr.name, unit_case(sr.name, label, val))) or {}).get("seconds", last.get(sr.name))
            for sr, label, _cmd, val in todo}


def last_runs(logs, box, alone=False):
    """{scope: its entry in this box's newest record that ran it whole} - a run of the tree, never a red arm's; with
    `alone`, {(scope, case): its entry in the newest `--case` run of that case}."""
    last = {}
    for r in records_in(Path(logs) / "loop_times.jsonl")[1]:
        if r.get("box") != box or r.get("mode") == "redarm" or ("case" in r) != alone:
            continue
        for name, e in r["scopes"].items():
            if isinstance(e, dict) and e.get("verdict") in ("GO", "NO-GO") and entry_num(e, "seconds") is not None:
                last[(name, r["case"]) if alone else name] = e
    return last


def campaign_seconds(logs, box, name, n, workers):
    """(seconds, seconds per arm) of a red-arm campaign of `n` arms, `workers` at a time, read from this box's newest
    campaign of the scope that ran an arm: its seconds over its waves (arms run / arms at once), times the waves to come.
    (None, None) where this box has none - "first run", never a guess (M1-T68, N-19)."""
    for r in green_recs(logs):
        e = (r.get("scopes") or {}).get(name) if r.get("mode") == "redarm" and r.get("box") == box else None
        if not isinstance(e, dict) or not is_num(r.get("seconds")):
            continue
        ran = (sum(v in ("RED", "GREEN", "ERROR") for v in (e.get("plants") or {}).values())
               + (e.get("clean") in ("GO", "NO-GO", "ERROR")))
        if ran:
            wave = r["seconds"] / -(-ran // max(1, int(r.get("arms_at_once") or 1)))
            return wave * -(-n // max(1, workers)), wave
    return None, None


def schedule_order(todo, est):
    """The order the shared units are SUBMITTED in - longest first (census L-32). A pool's end is bounded by
    `max(longest unit, total / workers)`: submitting in manifest order started the longest scope last and left the loop
    well above that bound. `est`: {label: seconds or None} (`unit_estimates`). A unit with no record sorts first, so a
    new scope is never starved; ties keep the manifest's order (the sort is stable). Only the submission moves: the
    lines, the record and the verdict stay in declared order."""
    return sorted(todo, key=lambda u: (est.get(u[1]) is not None, -(est.get(u[1]) or 0.0)))


def clock_text(s):
    s = int(max(0, s) + 0.5)
    return f"{s // 3600}:{s % 3600 // 60:02d}:{s % 60:02d}" if s >= 3600 else f"{s // 60}:{s % 60:02d}"


class Live:
    """The running test on ONE line of a terminal's stderr, overwritten in place (`\\r`, never a newline): the
    units done of the total, the one running (+ how many more), the time spent and an ETA - the units left, each
    at its last recorded seconds on this box (a unit with none: the mean of those done so far), over the workers
    in use. Cleared when the run ends, so only the run's last lines stay on the screen. Display only; a stream
    that is not a terminal (`tee`, a log, a pipe) or `--no-progress` writes nothing at all - no carriage return,
    no heartbeat (DEC-10, M1-T56). `clock` and `stream` are the selftest's seams.
    `path` (M1-T68): the same text in `<logs>/<task>.progress`, whatever the stream - what an agent whose call is piped
    reads to say where a run is - rewritten at each unit's start and end and every `PROGRESS_FILE_S` seconds, removed
    when the run ends; never a log, never the record. `head` leads the text (`redarm <scope>: `); `show` False: no line
    and no file (a red arm's own run inside its campaign)."""

    def __init__(self, total, est, jobs, stream=None, clock=time.monotonic, width=None, path=None, head="", show=True):
        self.stream = stream if stream is not None else sys.stderr
        self.on = bool(show and PROGRESS and total and getattr(self.stream, "isatty", lambda: False)())
        self.path = Path(path) if show and path and total else None
        self.total, self.est, self.jobs, self.clock, self.width = total, est, max(1, jobs), clock, width
        self.t0, self.running, self.done_s, self.shown, self.lock = clock(), {}, {}, 0, threading.Lock()
        self.stop, self.head = threading.Event(), head
        self.ticker = None

    def eta(self):
        """seconds left, or None when no unit has a recorded or a measured time to go on"""
        now, mean = self.clock(), (sum(self.done_s.values()) / len(self.done_s) if self.done_s else None)
        left = [(self.est.get(label) if self.est.get(label) is not None else mean) for label in self.est
                if label not in self.done_s]
        if not left:
            return 0.0
        if any(x is None for x in left):
            return None
        spent = {label: now - t for label, t in self.running.items()}
        work = sum(max(0.0, x - spent.get(label, 0.0)) for label, x in
                   zip([label for label in self.est if label not in self.done_s], left))
        return work / min(self.jobs, len(left))

    def text(self):
        eta = self.eta()
        names = sorted(self.running, key=self.running.get)
        what = (names[0] + (f" +{len(names) - 1}" if len(names) > 1 else "")) if names else "..."
        return (f"{self.head}[{len(self.done_s)}/{self.total}] {what} · {clock_text(self.clock() - self.t0)} · "
                f"ETA {'?' if eta is None else '~' + clock_text(eta)}")

    def draw(self, clear=False):
        if not self.on:
            return
        cols = self.width or shutil.get_terminal_size((80, 24)).columns
        line = "" if clear else self.text()[:max(10, cols - 1)]
        self.stream.write("\r" + line.ljust(self.shown) + ("\r" if clear else ""))
        self.stream.flush()
        self.shown = 0 if clear else len(line)

    def put(self):
        """The progress file: one line, replaced whole (a reader never sees half of it)."""
        if self.path is not None:
            with contextlib.suppress(OSError):
                tmp = self.path.with_name(self.path.name + ".tmp")
                tmp.write_text(self.text() + "\n", encoding="utf-8")
                replace_retry(tmp, self.path)

    def start(self, label):
        if self.on or self.path:
            with self.lock:
                self.running[label] = self.clock()
                self.draw()
                self.put()

    def end(self, label):
        if self.on or self.path:
            with self.lock:
                t = self.running.pop(label, None)
                self.done_s[label] = 0.0 if t is None else self.clock() - t
                self.draw()
                self.put()

    def begin(self):                                   # the line is redrawn each second, the file every 5 s
        if self.on or self.path:
            self.put()

            def tick():
                k = 0
                while not self.stop.wait(1.0):
                    k += 1
                    with self.lock:
                        self.draw()
                        if k % PROGRESS_FILE_S == 0:
                            self.put()
            self.ticker = threading.Thread(target=tick, daemon=True)
            self.ticker.start()
        return self

    def finish(self):
        self.stop.set()
        if self.ticker:
            self.ticker.join(2)
        with self.lock:
            self.draw(clear=True)
            if self.path is not None:
                for p in (self.path, self.path.with_name(self.path.name + ".tmp")):
                    with contextlib.suppress(OSError):
                        p.unlink()


def run_unit(sr, label, cmd, case, root, man, env, task, box):
    rc, out, secs, note, timed_out = run_command(sr, label, cmd, case, root, man, env, task, box)
    why = None if note or timed_out else waiver(sr.spec, out, rc)
    if why:                                               # a waived case: listed, neither a pass nor a fail (M1-D6)
        with LOCK:
            sr.waived.append(f"{label} ({why})")
            sr.seconds += secs
            if case is not None:
                sr.case_out[case] = (False, 0)            # never vouched for: it runs again, as the waiver reads
        return
    counts, notes = (None, [note]) if note else (None, []) if timed_out else parse(sr.spec, out, rc)
    reasons = ([f"timed out after {sr.spec.get('timeout_s', 900)} s"] if timed_out else []) + notes
    if counts is not None and counts[1] and sr.spec.get("parse", "gonogo") != "exit":
        reasons.insert(0, f"{counts[1]} failed")
    crash = crash_of(rc)
    if crash:                                             # the cause first (census L-86): no verdict of its checks
        reasons.insert(0, f"died of a native fault ({crash}) - a crash, not its checks' verdict")
    if rc not in (0, None) and not reasons:
        reasons.append(f"exit {rc}")
    with LOCK:
        sr.crashed = sr.crashed or crash
        p, f, k = counts or (0, 0, 0)
        sr.passed, sr.failed, sr.skipped, sr.seconds = sr.passed + p, sr.failed + f, sr.skipped + k, sr.seconds + secs
        sr.reasons += [r if label == sr.name else f"{label}: {r}" for r in reasons]
        ok = counts is not None and not reasons and p > 0 and not f
        if case is not None:                              # one case's own verdict and count, for the anchor's book
            sr.case_out[case] = (ok, p + f)
        cid = unit_case(sr.name, label, case)
        if cid is not None:                               # each case's own word, for the record of passes (M1-T36)
            sr.unit_out[cid] = (ok, [p, f, k])


def units(sr, case, root, man, env, task, box):
    """[(label, command, value for {case})] of one scope; sets `skip` or a reason when nothing can run."""
    s, name, cases = sr.spec, sr.name, sr.spec.get("cases")
    if case is not None:
        if isinstance(cases, dict) and case in cases:
            return [(f"{name}[{case}]", cases[case], None)]
        if cases is not None and case not in cases:
            sr.reasons.append(f"no case `{case}` - its cases: {', '.join(cases)}")
        elif "case_cmd" in s:
            return [(f"{name}[{case}]", s["case_cmd"], case)]
        else:
            sr.reasons.append("this scope has no cases: no `cases`, no `case_cmd`")
        return []
    if isinstance(cases, dict):
        return [(f"{name}[{c}]", cmd, None) for c, cmd in cases.items()]
    if isinstance(cases, list):
        return [(f"{name}[{c}]", s["case_cmd"], c) for c in cases]
    if "cases_cmd" in s:                                 # cases from files present: the command lists the ids
        rc, out, secs, note, timed_out = run_command(sr, f"{name} (cases_cmd)", s["cases_cmd"], None, root, man,
                                                     env, task, box)
        sr.seconds += secs
        found = [c.strip() for c in out.splitlines() if c.strip()]
        bad = [c for c in found if not ID_RE.match(c)]
        if note or timed_out or rc != 0:
            sr.reasons.append(f"`cases_cmd` {note or ('timed out' if timed_out else f'exit {rc}')}")
        elif bad:
            sr.reasons.append(f"`cases_cmd` printed a bad id {bad[0]!r}")
        elif not found and not sr.expected:
            sr.skip = "no case present"
        else:
            sr.listed = found
        return [] if sr.reasons or sr.skip else [(f"{name}[{c}]", s["case_cmd"], c) for c in found]
    return [(name, s["cmd"], None)]


# ---------------------------------------------------------------------- content, git, the tree a run graded
def normalised(b):
    """CRLF read as LF on TEXT, binary untouched (git's own rule: a NUL in the first 8000 bytes). git hands
    each box different bytes for one commit - a text file is CRLF on a box with autocrlf - so a hash of raw
    bytes records which box read the file, never what was verified. The cost, stated: a text file whose
    line endings alone moved hashes the same; a real content change still moves the hash."""
    return b if b"\0" in b[:8000] else b.replace(b"\r\n", b"\n")


def content_sha1(b):
    return hashlib.sha1(normalised(b)).hexdigest()


def sha1_of(root, relpath):
    """The path's content hash, or None when it cannot be read - and None never equals a recorded hash, so
    an unreadable covered path reads STALE, never checked."""
    with contextlib.suppress(OSError):
        return content_sha1((Path(root) / relpath).read_bytes())[:16]
    return None


def git_out(root, args, timeout=120):
    """Read-only git, or None when git cannot answer - refused upstream, never read as `clean`."""
    try:
        out = subprocess.run(["git", "--no-optional-locks"] + list(args), cwd=str(root), capture_output=True,
                             timeout=timeout)
    except (OSError, subprocess.SubprocessError):
        return None
    return None if out.returncode else out.stdout.decode("utf-8", "replace")


def held_out(root, man, logs):
    """The two paths every run rewrites: the logs folder and the coverage anchor - bookkeeping about the
    tree, never a surface a scope grades."""
    ap = anchor_path(man, root)
    return rel(logs, root).rstrip("/") + "/", rel(ap, root) if ap is not None else None


def is_held(p, held):
    logs, anchor = held
    return p == anchor or p.startswith(logs)


def extra_files(root, man, logs):
    """Every file under the manifest's `tree_extra` (ignored paths the scopes read), any folder named
    `logs` left out - the runner writes there. None when `tree_extra` is no list of paths (NOT RUN)."""
    if "tree_extra" in top_errors(man):
        return None
    out, logs = [], os.path.abspath(str(logs))
    for p in man.get("tree_extra") or ():
        full = Path(root) / p
        if full.is_file():
            out.append(rel(full, root))
        for d, dirs, files in os.walk(str(full)):
            dirs[:] = sorted(x for x in dirs if x != "logs" and os.path.abspath(os.path.join(d, x)) != logs)
            out += [rel(os.path.join(d, fn), root) for fn in sorted(files)]
    return out


# ------------------------------------------- the tree without git: a walk that reads .gitignore as git does
POSIX_CLASSES = {"alnum": "0-9A-Za-z", "alpha": "A-Za-z", "digit": "0-9", "lower": "a-z", "upper": "A-Z",
                 "space": " \\t\\n\\r\\f\\v", "xdigit": "0-9A-Fa-f", "blank": " \\t", "punct": "!-/:-@\\[-`{-~",
                 "word": "0-9A-Za-z_", "print": " -~", "graph": "!-~", "cntrl": "\\x00-\\x1f\\x7f"}


def ignore_class(pat, i):
    """`[...]` at pat[i] -> (regex, index after it), or None when no `]` closes it (then `[` is a literal)."""
    j, neg = i + 1, False
    if j < len(pat) and pat[j] in "!^":
        neg, j = True, j + 1
    body, first = "", True
    while j < len(pat):
        c = pat[j]
        if c == "]" and not first:
            return "[" + ("^" if neg else "") + (body or "") + "]", j + 1
        first = False
        if c == "[" and pat.startswith("[:", j) and ":]" in pat[j:]:
            k = pat.index(":]", j)
            body, j = body + POSIX_CLASSES.get(pat[j + 2:k], ""), k + 2
        elif c == "\\" and j + 1 < len(pat):
            body, j = body + re.escape(pat[j + 1]), j + 2
        else:
            body, j = body + (re.escape(c) if c in "\\^[" else c), j + 1
    return None


def ignore_regex(pat):
    """One .gitignore glob (slashes in, no trailing slash) -> its regex: `*` and `?` stay inside a segment,
    `**` crosses them only as a whole segment (leading `**/`, middle `/**/`, trailing `/**`)."""
    out, i, n = [], 0, len(pat)
    while i < n:
        c = pat[i]
        if c == "*":
            j = i
            while j < n and pat[j] == "*":
                j += 1
            whole = j - i >= 2 and (i == 0 or pat[i - 1] == "/") and (j == n or pat[j] == "/")
            if whole and j == n:
                out.append(".*")
            elif whole:
                out.append("(?:.*/)?")
                j += 1
            else:
                out.append("[^/]*")
            i = j
        elif c == "?":
            out.append("[^/]")
            i += 1
        elif c == "[":
            cls = ignore_class(pat, i)
            out.append(cls[0] if cls else re.escape(c))
            i = cls[1] if cls else i + 1
        elif c == "\\" and i + 1 < n:
            out.append(re.escape(pat[i + 1]))
            i += 2
        else:
            out.append(re.escape(c))
            i += 1
    return re.compile("".join(out) + r"\Z", re.S)


def ignore_rules(text):
    """The rules of one .gitignore (or .git/info/exclude), in file order: (regex, negated, dir_only, anchored).
    Blank lines and `#` comments skipped, trailing spaces dropped unless escaped, a leading `!` negates,
    a trailing `/` is directories only, a `/` first or inside the pattern anchors it to the file's folder."""
    rules = []
    for line in text.lstrip("\ufeff").split("\n"):
        line = line[:-1] if line.endswith("\r") else line     # ONE trailing CR, as git: `*.x\r\r` keeps a CR (L-23)
        while line.endswith(" ") and not line.endswith("\\ "):
            line = line[:-1]
        if not line or line.startswith("#"):
            continue
        neg = line.startswith("!")
        pat = line[1:] if neg else line
        dir_only = pat.endswith("/")
        pat = pat.rstrip("/") if dir_only else pat
        if not pat:
            continue
        anchored = "/" in pat
        rules.append((ignore_regex(pat.lstrip("/")), neg, dir_only, anchored))
    return rules


def read_rules(path):
    """The rules of the file at `path`, [] when there is none; an unreadable one raises (never a guess)."""
    if not os.path.isfile(path):
        return []
    with open(path, "rb") as fh:
        return ignore_rules(fh.read().decode("utf-8", "replace"))


def ignored(sources, rel_path, is_dir):
    """git's verdict on `rel_path`: the nearest source (deepest .gitignore first, `.git/info/exclude` last)
    with a matching rule decides, and in it the LAST matching rule."""
    for prefix, rules in sources:
        sub = rel_path[len(prefix):]
        base = sub.rsplit("/", 1)[-1]
        for rx, neg, dir_only, anchored in reversed(rules):
            if (is_dir or not dir_only) and rx.match(sub if anchored else base):
                return not neg
    return False


def global_rules():
    """The user's global excludes file, read the way git finds it - `core.excludesFile` named in
    `~/.gitconfig` or `$XDG_CONFIG_HOME/git/config`, else `$XDG_CONFIG_HOME/git/ignore` (default
    `~/.config/git/ignore`) - so the walk lists what `git ls-files -co --exclude-standard` lists on this box.
    A file, never a git call; [] when none."""
    cfg = os.environ.get("XDG_CONFIG_HOME") or os.path.join(os.path.expanduser("~"), ".config")
    path = os.path.join(cfg, "git", "ignore")
    for conf in (os.path.join(os.path.expanduser("~"), ".gitconfig"), os.path.join(cfg, "git", "config")):
        with contextlib.suppress(OSError):
            m = re.search(r"(?mi)^[ \t]*excludesfile[ \t]*=[ \t]*(\S.*?)[ \t]*$", Path(conf).read_text("utf-8", "replace"))
            if m:
                path = os.path.expanduser(m.group(1).strip("\""))
    return read_rules(path)


def repo_top(root):
    """`(top, up)` for `root`: the nearest folder at or above it holding a `.git` entry (found without git) and
    the `/`-separated path from `top` down to `root` with a trailing `/` (empty at the top itself); `(root, "")`
    when no folder above holds one, so a tree with no repository is walked as its own top."""
    root = os.path.abspath(os.fspath(root))
    here, parts = root, []
    while not os.path.lexists(os.path.join(here, ".git")):
        parent = os.path.dirname(here)
        if parent == here:
            return root, ""
        parts.insert(0, os.path.basename(here))
        here = parent
    return here, "".join(x + "/" for x in parts)


def entry_is_file(e):
    """A directory entry is a regular file (a link to one too, as `os.path.isfile` reads it) from the entry's own type:
    the listing already holds it (`d_type` on POSIX, the find data on Windows), so no `stat` runs per file - only a
    link or an entry of unknown type asks the system (census L-131: the stat cost 4.5 ms against 2.0 ms for 3,001 files)."""
    try:
        return e.is_file()
    except OSError:
        return False


def walk_tree(root):
    """The relative `/`-separated paths, sorted, of every file under `root` that git would show as tracked or
    untracked-not-ignored: every `.gitignore` in the tree read as git reads it - the folders from the
    repository's top down to `root` too, each rule relative to its own folder, so a `root` below its
    repository's top (a track) lists what git lists there - `.git/info/exclude` of the top where it exists, an
    ignored folder never entered (a `root` an ignored folder holds lists nothing), `.git` and a folder holding
    its own `.git` (a nested repository) never entered. The user's global excludes file is read last, as git
    reads it. No git call. A folder or `.gitignore` that cannot be read raises OSError - a list that silently
    lacks files certifies nothing. (Files git tracks although a `.gitignore` names them are not listed.)"""
    top, up = repo_top(root)
    out = []
    last = [("", r) for r in (read_rules(os.path.join(top, ".git", "info", "exclude")), global_rules()) if r]
    local, folder, prefix = [], top, ""
    for name in up.split("/")[:-1]:                       # the folders above `root`: their rules, and are they ignored
        rules = read_rules(os.path.join(folder, ".gitignore"))
        local = [(prefix, rules)] + local if rules else local
        folder, prefix = os.path.join(folder, name), prefix + name + "/"
        if ignored(local + last, prefix[:-1], True):
            return []

    def visit(folder, prefix, local):
        with os.scandir(folder) as it:
            entries = sorted(it, key=lambda e: e.name)
        rules = read_rules(os.path.join(folder, ".gitignore"))
        local = [(prefix, rules)] + local if rules else local
        sources = local + last
        for e in entries:
            rel_path = prefix + e.name
            if e.is_dir(follow_symlinks=False):
                if e.name == ".git" or os.path.lexists(os.path.join(e.path, ".git")) \
                        or ignored(sources, rel_path, True):
                    continue
                visit(e.path, rel_path + "/", local)
            elif entry_is_file(e) and not ignored(sources, rel_path, False):
                out.append(rel_path[len(up):])

    visit(os.fspath(root), up, local)
    return sorted(out)


def tree_id(root, man, logs, git=git_out):
    """`[<HEAD 12>+]<sha1 12>`: the sha1 runs over every file the walk lists (and every file under
    `tree_extra`), each as its path and the hash of its content - CRLF read as LF, so one commit's two
    checkouts name ONE tree, and a second edit to an already-edited file moves the id. Held out: the logs
    folder and the anchor (every run rewrites them). `<HEAD 12>+` leads only where a repository answers; no
    repository, no prefix, the same hash. None when a listed file cannot be read, or `tree_extra` cannot:
    two unknown trees are not one tree."""
    paths = visible_files(root, man, logs)
    if paths is None:
        return None
    digest = hashlib.sha1()
    for p in paths:
        try:
            body = (Path(root) / p).read_bytes()
        except OSError:
            return None
        digest.update(p.encode("utf-8", "surrogateescape") + b"\0" + content_sha1(body).encode("ascii") + b"\n")
    head = git(root, ["rev-parse", "HEAD"], 30)
    return (head.strip()[:12] + "+" if head and head.strip() else "") + digest.hexdigest()[:12]


def tracked(root, paths):
    """Which of `paths` git already tracks - somebody's committed evidence. Empty outside a work tree."""
    names = [rel(p, root) for p in paths]
    out = git_out(root, ["ls-files", "-z", "--"] + names, 30) if names else ""
    got = set((out or "").split("\0"))
    return [p for p, r in zip(paths, names) if r in got]


def retry_id(task, paths):
    """The retry's task id (census L-76): `<task>-r<N>`, N the first from 2 none of whose logs exists - `paths` are
    this run's logs, each named `<task>.<rest>`; the id a refused run can be called again with. None without a task."""
    if not task:
        return None
    n = 2
    while any(p.with_name(f"{task}-r{n}{p.name[len(task):]}").exists() for p in paths if p.name.startswith(task + ".")):
        n += 1
    return f"{task}-r{n}"


def refuse_log(root, paths, tracked_fn=None, task=None):
    """Why this run must not open these logs, or None: committed evidence is never appended to. With the run's
    `task`, the refusal names the retry that works (`retry_id`); without one, the old text stands."""
    hit = (tracked_fn or tracked)(root, paths)
    if hit:
        retry = retry_id(task, paths)
        how = (f"to retry {task}, pass --task {retry}" if retry else "pass --task <YOUR-TASK-ID>")
        return (f"NOT RUN ({', '.join(p.name for p in hit)}: git already tracks it - another task's evidence "
                f"is never appended to; {how})")
    return None


# ------------------------------------------------ the coverage anchor: WHICH PATHS a green run covered
# A narrower check is only a check if something durable records what was verified and up to what point,
# which the check ADVANCES, and which makes "this path has never been checked" a state the tool prints and
# goes NO-GO on. Every visible path lands in exactly one class - covered (a scope's `paths` match it),
# skipped (a declared class says why no scope grades it), or UNCLASSIFIED, which is NO-GO.
def anchor_path(man, root):
    """The anchor's file - None when `anchor` is no path this runner can use (NOT RUN: never advanced)."""
    return None if "anchor" in top_errors(man) else Path(root) / man.get("anchor", ANCHOR_DEFAULT)


def anchor_off(man):
    """Why the coverage anchor is NOT RUN (its `anchor`, `tree_extra` or `skip_classes` unreadable), or None."""
    parts = top_errors(man)
    return next((parts[k] for k in ("anchor", "tree_extra", "skip_classes") if k in parts), None)


def globs(pats):
    """One matcher for a pattern list, or None. `*` and `?` stay INSIDE a segment and `**` crosses them:
    fnmatch's `*` crosses `/`, which would let one careless pattern swallow a whole root and read as coverage."""
    srcs = []
    for pat in pats or ():
        out, i = "", 0
        while i < len(pat):
            if pat.startswith("**/", i):
                out, i = out + "(?:[^/]+/)*", i + 3
            elif pat.startswith("**", i):
                out, i = out + ".*", i + 2
            elif pat[i] in "*?":
                out, i = out + ("[^/]*" if pat[i] == "*" else "[^/]"), i + 1
            else:
                out, i = out + re.escape(pat[i]), i + 1
        srcs.append(f"(?:{out})\\Z")
    return re.compile("|".join(srcs)) if srcs else None


def visible_files(root, man, logs):
    """The anchor's subject: every file `walk_tree` lists (tracked, and untracked but not ignored - a new file
    is part of the tree the moment it exists) plus every file under `tree_extra`, the held-out two excepted.
    None when the tree or `tree_extra` cannot be read: a gate that cannot name its subject certifies
    nothing. No git."""
    extra = extra_files(root, man, logs)
    try:
        listed = walk_tree(root)
    except OSError:
        return None
    if extra is None:
        return None
    held = held_out(root, man, logs)
    paths = set(listed) | set(extra)
    return sorted(p for p in paths if not is_held(p, held) and (Path(root) / p).is_file())


def coverage(man, paths):
    """(covered {path: [scope...]}, skipped {path: reason}, unclassified [path...]); a placeholder or a NOT RUN
    scope covers nothing."""
    bl = blocked(man)
    scopes = [(n, globs(sc.get("paths"))) for n, sc in (man.get("scopes") or {}).items()
              if n not in bl and "placeholder" not in sc]
    classes = [] if "skip_classes" in top_errors(man) else [(globs(c.get("match")), c.get("reason") or "?")
                                                             for c in man.get("skip_classes") or []]
    covered, skipped, loose = {}, {}, []
    for p in paths:
        hit = [n for n, rx in scopes if rx is not None and rx.match(p)]
        if hit:
            covered[p] = hit
            continue
        why = next((r for rx, r in classes if rx is not None and rx.match(p)), None)
        if why:
            skipped[p] = why
        else:
            loose.append(p)
    return covered, skipped, loose


def anchor_read(path):
    """A missing anchor is an EMPTY one - nothing has been checked. An unreadable one is REFUSED: an anchor
    nobody can read is exactly the check that reads green. One at another version is dropped whole: an
    entry at a hash or a shape this build no longer computes can be neither trusted nor translated."""
    p = Path(path)
    fresh = {"version": ANCHOR_VERSION, "note": ANCHOR_NOTE, "paths": {}, "superseded": None}
    if not p.exists():
        return fresh
    try:
        data = json.loads(p.read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        raise Refused(f"{p.name}: {exc} - an anchor that cannot be read is not an anchor")
    if not isinstance(data, dict) or not isinstance(data.get("paths"), dict):
        raise Refused(f"{p.name}: no `paths` object - an anchor that cannot be read is not an anchor")
    if not isinstance(data.get("cases", {}), dict) or not all(isinstance(v, dict) for v in data.get("cases", {}).values()):
        raise Refused(f"{p.name}: `cases` is no object of scope -> cases - an anchor that cannot be read is not an anchor")
    if data.get("version") != ANCHOR_VERSION:
        return dict(fresh, superseded=data.get("version"))
    return dict(data, superseded=None)


def replace_retry(tmp, dst, attempts=6):
    """os.replace, retried while another process still holds the target open (Windows)."""
    for i in range(attempts):
        try:
            os.replace(str(tmp), str(dst))
            return
        except PermissionError:
            if i == attempts - 1:
                raise
            time.sleep(0.05 * 2 ** i)


def anchor_write(path, data):
    """Atomic, one line per path: a large advance stays a readable diff, and a crash mid-write never leaves
    half a record where a whole one is claimed."""
    p = Path(path)
    rows = ",\n".join(f"    {json.dumps(k)}: {json.dumps(v, sort_keys=True)}"
                      for k, v in sorted((data.get("paths") or {}).items()))
    books = ",\n".join(f"    {json.dumps(s)}: {{\n" + ",\n".join(f"      {json.dumps(c)}: {json.dumps(e, sort_keys=True)}"
                                                       for c, e in sorted(ents.items())) + "\n    }"
                       for s, ents in sorted((data.get("cases") or {}).items()) if ents)
    text = ('{\n  "version": ' + json.dumps(ANCHOR_VERSION) + ',\n  "note": ' + json.dumps(ANCHOR_NOTE)
            + ',\n  "paths": {\n' + rows + ("\n" if rows else "") + "  }"
            + (',\n  "cases": {\n' + books + "\n  }" if books else "") + "\n}\n")
    tmp = p.with_name(p.name + ".tmp")
    tmp.write_text(text, encoding="utf-8", newline="\n")
    replace_retry(tmp, p)


def anchor_status(man, root, anchor, paths, box=None):
    """Every visible path in exactly one class, and WHY. `checked` means every scope that covers it holds an
    entry at the bytes on disk RIGHT NOW and at the scope's current definition: ONE stale covering scope is
    enough to un-check a path. A path whose only unchecked scopes run on another box, or by name only (`manual`,
    DEC-8), is `owed`, never NO-GO.
    `by_scope` says, per scope, what it owes; `gone` its entries for a path that left the tree."""
    box, scopes = box or this_box(), man.get("scopes") or {}
    covered, skipped, loose = coverage(man, paths)
    have, checked, never, stale, owed = anchor.get("paths") or {}, [], [], [], []
    by_scope = {n: {"never": [], "stale": [], "checked": 0, "gone": []} for n in scopes}
    for p, scs in sorted(covered.items()):
        now, ent = sha1_of(root, p), have.get(p) or {}
        missing = [s for s in scs if s not in ent]
        drift = [s for s in scs if s in ent and (ent[s].get("sha1") != now or ent[s].get("spec") != spec_hash(scopes[s]))]
        for s in scs:
            by_scope[s]["never" if s in missing else "stale" if s in drift else "checked"] += (
                [p] if s in missing or s in drift else 1)
        if not missing and not drift:
            checked.append(p)
        elif all(owed_on(scopes[s], box) or manual_of(scopes[s]) for s in missing + drift):
            owed.append(p)
        elif missing:
            never.append((p, missing, drift))
        else:
            was = ent[drift[0]].get("sha1") or "?"
            stale.append((p, drift, (was, now or "unreadable")))
    seen = set(paths)
    for p, ent in have.items():
        for s in ent:
            if s in by_scope and p not in seen:
                by_scope[s]["gone"].append(p)
    return {"covered": covered, "skipped": skipped, "loose": loose, "checked": checked, "never": never,
            "stale": stale, "owed": owed, "tracked": len(paths), "by_scope": by_scope,
            "superseded": anchor.get("superseded")}


def anchor_snapshot(man, root, names, paths):
    """The bytes the scopes about to run will SEE, hashed BEFORE anything is spawned. An edit made mid-run
    then leaves the anchor at the pre-run hash and the path reads stale - never the other way round, which
    would anchor bytes no scope graded."""
    covered, _sk, _lo = coverage(man, paths)
    want = set(names)
    return {p: sha1_of(root, p) for p, scs in covered.items() if want.intersection(scs)}


def anchor_advance(man, root, green, red, snapshot, rec, path, paths=None):
    """ONLY the scopes that went GO gain entries, and ONLY at the bytes they ran against; an entry already at
    those bytes and that definition is left alone, so a no-op re-run writes nothing. A scope that went red
    LOSES its entries - its earlier GO says nothing about the bytes it just failed on, so the next --changed
    chooses it again; a green scope loses its entries for paths it no longer covers among the visible
    `paths` (deleted, or out of its globs). -> entries moved."""
    data, moved, scopes = anchor_read(path), 0, man["scopes"]
    covered, _sk, _lo = coverage(man, sorted(snapshot if paths is None else paths))
    entries = data.setdefault("paths", {})
    for p, scs in covered.items():
        if snapshot.get(p) is None:
            continue
        for s in scs:
            ent = (entries.get(p) or {}).get(s) or {}
            if s not in green or (ent.get("sha1") == snapshot[p] and ent.get("spec") == spec_hash(scopes[s])):
                continue
            entries.setdefault(p, {})[s] = {"sha1": snapshot[p], "spec": spec_hash(scopes[s]), "tree": rec.get("tree"),
                                            "task": rec.get("task"), "ts": rec.get("ts"), "box": rec.get("box")}
            moved += 1
    for p in list(entries):
        for s in list(entries[p]):
            if s in red or (s in green and s not in covered.get(p, [])):
                del entries[p][s]
                moved += 1
        if not entries[p]:
            del entries[p]
    if moved or data.get("superseded") is not None:
        anchor_write(path, data)
    return moved


def anchor_lines(st):
    """(the counts line, one line per bad path, one per skipped CLASS with its reason) - so a run that covered
    nothing can never read like a run that covered everything and found it clean."""
    by_class = {}
    for why in st["skipped"].values():
        by_class[why] = by_class.get(why, 0) + 1
    lines = ([f"RECORD SUPERSEDED  version {st['superseded']} -> {ANCHOR_VERSION}: every entry dropped - every "
              f"covered path reads NEVER CHECKED until its own scope re-runs"] if st["superseded"] is not None else [])
    lines += [f"NEVER CHECKED  {p}  (no entry for {', '.join(miss)}" + (f"; stale for {', '.join(dr)}" if dr else "")
              + ")" for p, miss, dr in st["never"]]
    lines += [f"STALE          {p}  (graded at {was}, on disk {now}, or its scope's definition moved: {', '.join(scs)})"
              for p, scs, (was, now) in st["stale"]]
    lines += [f"UNCLASSIFIED   {p}  (no scope's `paths` match it and no skip class names it - declare one)"
              for p in st["loose"]]
    lines += [f"skipped {n:>5}  {why}" for why, n in sorted(by_class.items(), key=lambda kv: (-kv[1], kv[0]))]
    counts = (f"anchor: {len(st['checked'])} paths checked · {len(st['skipped'])} skipped ({len(by_class)} classes) · "
              f"{len(st['never'])} never checked · {len(st['stale'])} stale · {len(st['loose'])} unclassified · "
              f"{len(st['owed'])} owed · {len(st['covered'])} covered of {st['tracked']} visible")
    return counts, lines


def anchor_nogo(st):
    bad = len(st["never"]) + len(st["stale"]) + len(st["loose"])
    if bad:
        return (f"{len(st['never'])} never checked, {len(st['stale'])} stale, {len(st['loose'])} unclassified - "
                f"every one named above")
    if not st["checked"] and not st["owed"]:
        return "zero paths checked - a gate that covered nothing is not a clean sweep"
    return None


# ----------------------------------------------- --changed: the scopes a changed path touches, and the gate
def resolve_base(root, base, git=git_out):
    """A named commit, never HEAD: HEAD moves with every commit, so a base read from it forgets what the
    last commit carried. -> the commit's sha."""
    if re.match(r"(?i)^(?:head|@)(?:$|[~^@{])", base.strip()) or base.strip() == "@":
        raise Refused(f"--base {base}: the base is a named commit (a sha or a tag), never HEAD - HEAD moves with "
                      f"every commit and forgets what it carried")
    sha = git(root, ["rev-parse", "--verify", "--quiet", base + "^{commit}"], 30)
    if not sha or not sha.strip():
        raise Refused(f"--base {base}: not a commit this checkout knows")
    return sha.strip()


def moved_since(root, sha, git=git_out):
    d, u = git(root, ["diff", "--name-only", "-z", sha, "--"]), git(root, ["ls-files", "-o", "--exclude-standard", "-z"])
    if d is None or u is None:
        raise Refused(f"git could not diff against {sha[:12]} - --changed cannot name what moved")
    return {p for p in (d + "\0" + u).split("\0") if p}


def choose(man, st, moved, box, base=None):
    """(chosen, why {scope: ground}, not_run [(scope, ground)]): every scope with no `paths` (it cannot be
    narrowed), every scope owning a never-checked, stale or vanished path, and - with --base - every scope a
    path moved since the base matches. Placeholders, owed, manual and NOT RUN scopes stay in, to print their own line."""
    chosen, why, not_run, bl = [], {}, [], blocked(man)
    for n, s in man["scopes"].items():
        if n in bl or "placeholder" in s or owed_on(s, box) or manual_of(s):
            chosen.append(n)
            continue
        if not s.get("paths"):
            chosen.append(n)
            why[n] = "declares no `paths`: it cannot be narrowed, so it always runs"
            continue
        bs, rx = st["by_scope"][n], globs(s["paths"])
        grounds = [(k, bs[k]) for k in ("never", "stale", "gone") if bs[k]]
        hit = sorted(p for p in moved if rx.match(p))
        if hit:
            grounds.append((f"moved since {base}", hit))
        if grounds:
            chosen.append(n)
            why[n] = " · ".join(f"{k}: {ps[0]}" + (f" (+{len(ps) - 1})" if len(ps) > 1 else "") for k, ps in grounds)
        else:
            not_run.append((n, f"not impacted: its {bs['checked']} path(s) checked at the anchor"
                            + (f", none moved since {base}" if base else "")))
    return chosen, why, not_run


# ------------------------- a scope whose cases are files: under --changed, only the cases whose file moved
# PLAYBOOK §A.2 (v12.3, M0-T64b). Beside its paths the anchor keeps, per scope whose `cases_cmd` lists files,
# each case's content hash at its last GO, the scope's SUITE hash then - its manifest entry, every file its case
# commands name, every file under `tree_extra` no scope's `paths` and no skip class hold (`shared_extra`, M1-D10;
# the pass key reads the same suite) - and the count the case reported. A case runs again when its
# file is new or moved, or it never went GO; EVERY case runs when the suite moved (a rule that reads across
# files - a denylist, a shared config - is the suite's), a case id is no file, or a covered path the anchor no
# longer vouches for is no case: the case-level skip is never wider than the anchor can prove.
def case_paths(s, ids, visible, held=None, root=None):
    """{case id: its path from the root} when every listed id names a visible file (read from the scope's
    `cwd`) or a file the runner holds out of the tree (the logs folder, the anchor: a log can leak a value, so a
    gate lists it, and its content hash vouches for it like any other), else None: a case that is no file has no
    bytes the anchor could vouch for."""
    vis, out = set(visible or ()), {}
    for c in ids:
        p = posixpath.normpath(posixpath.join(str(s.get("cwd", ".")).replace("\\", "/"), c))
        if p not in vis and not (held and root is not None and is_held(p, held) and (Path(root) / p).is_file()):
            return None
        out[c] = p
    return out


def named_files(man, root, s, dirs=None):
    """The files of the tree the scope's commands name (`cmd`, `cases`, `cases_cmd`, `case_cmd`; M1-T36: a file a
    plain `cmd` reads is in the key a pass stands on too) - a `bash -c "..."` read inside, an
    `--opt=<file>` after its `=`, a manifest var as the candidate it runs - each from the root. A folder is
    named too, but as the place the cases are listed from, never as a file every case reads; `dirs` (a set) gets
    each folder named and the scope's `cwd` but the root (a plant's proof reads them as the scope's tests, M1-T65)."""
    root = Path(root).resolve()
    here = root / str(s.get("cwd", "."))
    if dirs is not None and here.resolve() != root and here.is_dir():
        with contextlib.suppress(ValueError):
            dirs.add(here.resolve().relative_to(root).as_posix())
    values = {k: next((str(root / c) for c in cands if (root / c).is_file()), None)
              for k, cands in ({} if "vars" in top_errors(man) else man.get("vars") or {}).items()}
    out = set()

    def visit(text, depth):
        try:
            toks = shlex.split(text)
        except ValueError:
            return
        for tok in toks:
            if depth < 3 and any(ch.isspace() for ch in tok):
                visit(tok, depth + 1)
            for piece in {tok, tok.split("=", 1)[-1]}:
                for k, v in values.items():
                    piece = piece.replace("{" + k + "}", v) if v else piece
                if not piece or piece.startswith("-") or PLACEHOLDER_RE.search(piece):
                    continue
                with contextlib.suppress(ValueError, OSError):
                    full = Path(os.path.normpath(str(here / piece)))
                    if full.is_file():
                        out.add(full.relative_to(root).as_posix())
                    elif dirs is not None and full.is_dir() and full != root:
                        dirs.add(full.relative_to(root).as_posix())
    for cmd in commands(s):
        if isinstance(cmd, str):
            visit(cmd, 0)
    return out


def shared_extra(man, root, logs):
    """The files under `tree_extra` every scope's key holds (M1-D10; v12's case: a denylist outside every scope's
    `paths` reddens every case): those no scope's `paths` match and no skip class names - `coverage`'s unclassified,
    a scope's path winning over a skip class. One a scope's `paths` match is keyed like a tracked file, in that
    scope's fingerprint alone; one a skip class names is graded by no scope and moves no key. The cost: a scope that
    reads a `tree_extra` file another scope's `paths` hold, without naming it, keeps its pass (census_green GN-2, as
    for a tracked file). None when `tree_extra` cannot be read."""
    extra = extra_files(root, man, logs)
    return None if extra is None else coverage(man, extra)[2]


def suite_hash(man, name, root, logs):
    """What every case of the scope reads beside its own file, as one hash: its manifest entry (notes aside),
    every file its case commands name, every `shared_extra` file. One rule for both readers: the anchor's case
    entries and the key a pass stands on (`green_state`, `case_greens`, the clean proof) read this same suite.
    None when `tree_extra` cannot be read: then no case is vouched for, no pass read."""
    s, extra = man["scopes"][name], shared_extra(man, root, logs)
    if extra is None:
        return None
    parts = [["entry", json.dumps({k: v for k, v in s.items() if not is_note(k) and k not in SCHEDULE_KEYS}, sort_keys=True)]]
    parts += [[p, file_sha256(Path(root) / p) or "absent"] for p in sorted(named_files(man, root, s) | set(extra))]
    return hashlib.sha256(json.dumps(parts).encode("utf-8")).hexdigest()[:16]


def case_vouched(ent, now, suite):
    """The anchor vouches for a case: an entry at the bytes on disk now, under the suite as it is now."""
    return (isinstance(ent, dict) and now is not None and ent.get("sha1") == now and ent.get("suite") == suite
            and isinstance(ent.get("n"), int) and not isinstance(ent.get("n"), bool))


def case_pick(us, cases, now, suite, kept, owes):
    """-> (the units a --changed run runs, its line, the count the vouched cases stand for). `us` the scope's units
    (label, command, case), `cases` {id: path} or None, `now` {id: content hash} taken before any case ran,
    `kept` the anchor's entries for the scope, `owes` the covered paths it no longer vouches for (never checked,
    stale, gone). Never zero cases: every case vouched for, yet the scope chosen, runs them all."""
    n = len(us)

    def whole(why):
        return us, f"cases: {n} of {n} (all: {why})", 0
    if cases is None:
        return whole("a case id is no file of the tree")
    if suite is None:
        return whole("its suite cannot be hashed - `tree_extra` unreadable")
    if any(isinstance(kept.get(c), dict) and kept[c].get("suite") != suite for c in cases):
        return whole("its manifest entry, a file its case commands name or a `tree_extra` file no scope holds moved")
    loose = sorted(set(owes) - set(cases.values()))
    if loose:
        return whole(f"{loose[0]} moved and is no case" + (f" (+{len(loose) - 1})" if len(loose) > 1 else ""))
    run = [u for u in us if not case_vouched(kept.get(u[2]), now.get(u[2]), suite)]
    if not run:
        return whole("the anchor vouches for every case, yet the scope was chosen")
    ran = {u[2] for u in run}
    if len(run) == n:
        return run, f"cases: {n} of {n} (none vouched by the anchor yet)", 0
    return run, f"cases: {len(run)} of {n} (the rest vouched by the anchor)", sum(
        (kept.get(c) or {}).get("n", 0) for c in cases if c not in ran)


def suite_chosen(man, root, logs, book, chosen, why, not_run):
    """A scope left out because no covered path moved is chosen still when its case entries stand on a suite
    that moved since: a denylist outside its `paths` reddens every case, none of whose files moved."""
    keep = []
    for n, g in not_run:
        kept = book.get(n) or {}
        h = suite_hash(man, n, root, logs) if kept and "cases_cmd" in man["scopes"][n] else None
        if kept and "cases_cmd" in man["scopes"][n] and any(e.get("suite") != h for e in kept.values()):
            chosen, why[n] = chosen + [n], "its suite moved since its cases last went GO (its entry, a file its case commands name, or a `tree_extra` file no scope holds)"
        else:
            keep.append((n, g))
    return [n for n in man["scopes"] if n in chosen], why, keep


def cases_advance(path, runs, rec):
    """The case entries of each booked scope: a case that went GO gains its entry at the bytes it ran against,
    under the suite it ran under, with the count it reported; one that went red loses it, and so does a case no
    longer listed. A scope whose ids are no files, or whose suite cannot be hashed, keeps none. -> entries moved."""
    data, moved = anchor_read(path), 0
    book = data.setdefault("cases", {})
    for sr in runs:
        if sr.case_paths is None or sr.suite is None:
            moved += len(book.pop(sr.name, None) or {})
            continue
        ent = book.setdefault(sr.name, {})
        for c in [c for c in ent if c not in sr.case_paths]:
            del ent[c]
            moved += 1
        for c, (ok, cnt) in sorted(sr.case_out.items()):
            new = {"sha1": sr.case_now.get(c), "suite": sr.suite, "n": cnt}
            if ok and new["sha1"] is not None:
                if {k: (ent.get(c) or {}).get(k) for k in new} != new:
                    ent[c] = dict(new, task=rec.get("task"), ts=rec.get("ts"), box=rec.get("box"))
                    moved += 1
            elif ent.pop(c, None) is not None:
                moved += 1
        if not ent:
            book.pop(sr.name, None)
    if moved:
        anchor_write(path, data)
    return moved


# ------------------------------------------------------- --redarm: one scratch copy per plant, each NO-GO
def secret(name):
    """A secret file or folder, by its name, at any depth (L-52, L-158; DEC-12 - no manifest list of names): `.env`,
    `.env.<x>`, `.secrets`. A template beside one (`.env.example`, `.sample`, `.template`) holds no secret."""
    return name in SECRETS or (name.startswith(".env.") and not name.endswith(SECRET_TEMPLATES))


def emptied_here(src, folder, memo):
    """Is `<folder>/images/` (folder relative, "" the root) emptied in the copy: at the root, or beside a plan."""
    if folder not in memo:
        memo[folder] = folder == "" or any(p.is_file() for p in (Path(src) / folder).glob(PLAN_GLOB))
    return memo[folder]


def git_set(src):
    """git's set under `src` (DEC-4), read-only (`git --no-optional-locks ls-files`, nothing written): the tracked files
    and the untracked ones git does not ignore, and the folders a tracked file sits under -> (paths, tracked folders);
    None where no repository holds `src` or git cannot answer: such a tree keeps the walk it has (the whole folder).
    A nested repository's folder and a submodule (no file) are not entered, as `walk_tree`."""
    top, _up = repo_top(src)
    if not os.path.lexists(os.path.join(top, ".git")):
        return None
    listed = git_out(src, ["ls-files", "-co", "--exclude-standard", "-z"])
    tracked = git_out(src, ["ls-files", "-z"])
    if listed is None or tracked is None:
        return None
    dirs = set()
    for p in (x for x in tracked.split("\0") if x):
        parts = p.split("/")[:-1]
        dirs.update("/".join(parts[:k]) for k in range(1, len(parts) + 1))
    return sorted({x for x in listed.split("\0") if x and not x.endswith("/")}), dirs


def left_out(src, parts, tracked_dirs, memo):
    """Why the copy leaves out the file at `parts` (relative), or None: a secret name anywhere on its path, a `*.part`
    (a running command's output, joined and removed when it ends - another arm's, gone mid-copy, fails the copy),
    a folder EXCLUDES names (at any depth) or ROOT_EXCLUDES names (at the root) unless git tracks a file under it
    (L-94; `tracked_dirs` None: no repository, every name left out - the annex's way), a file of an `images/` folder
    at the root or beside a plan (the folder is kept, empty)."""
    if any(secret(x) for x in parts):
        return "secret"
    if parts[-1].endswith(".part"):
        return "part"
    for k, x in enumerate(parts[:-1]):
        folder = "/".join(parts[:k + 1])
        if (x in EXCLUDES or (k == 0 and x in ROOT_EXCLUDES)) and (tracked_dirs is None or folder not in tracked_dirs):
            return "excluded"
        if x in EMPTIED and emptied_here(src, "/".join(parts[:k]), memo):
            return "emptied"
    return None


def kept_files(src, keep):
    """Every file and link under each `scratch_keep` folder of `src` (census L-67): kept whole - what git ignores and
    what `EXCLUDES` names under it too - but a secret, a `*.part`, a `.git` and the linked folders (`.venv`, `venv`,
    `node_modules`: linked back, never copied); a link is kept as the link it is, never entered. A folder the tree
    lacks keeps nothing."""
    out = []
    for k in keep:
        top = Path(src) / k
        if not top.is_dir() or top.is_symlink():
            continue
        for d, dirs, names in os.walk(str(top)):
            rd = os.path.relpath(d, str(src)).replace(os.sep, "/")
            if any(secret(x) for x in rd.split("/")):
                dirs[:] = []
                continue
            out += [f"{rd}/{n}" for n in dirs if os.path.islink(os.path.join(d, n)) and not secret(n)]
            dirs[:] = [n for n in dirs if not os.path.islink(os.path.join(d, n)) and n != ".git" and n not in LINKS
                       and not secret(n)]
            out += [f"{rd}/{n}" for n in names if not secret(n) and not n.endswith(".part")]
    return out


def seed_files(s, root):
    """A scope's `seed` (census L-17): the files of the tree a plant needs that the copy leaves out (a generated
    fixture under `output/`), those present -> copied from the tree, never regenerated; one the tree lacks is
    skipped, so a box with no such file behaves as before."""
    return tuple(p for p in s.get("seed") or () if (Path(root) / p).is_file())


def scratch_list(src, include=(), keep=()):
    """The red-arm copy's files, relative and `/`-separated, sorted -> (files, how they were listed). In a repository,
    git's set (DEC-4, L-59, L-87): tracked and untracked-not-ignored, read-only; elsewhere the whole folder, walked,
    its EXCLUDES' folders never entered. `left_out` drops from either; each file a scope's `scratch_include` (or a
    present `seed`) names is added - a file git ignores that the scope's command reads (checked before any copy:
    `include_error`); each folder of the manifest's `scratch_keep` is added whole (`kept_files`)."""
    src, memo, out = Path(src), {}, set()
    got = git_set(src)
    if got is not None:
        files, tracked_dirs, how = got[0], got[1], "git"
    else:
        files, tracked_dirs, how = [], None, "walk"
        for d, dirs, names in os.walk(str(src)):
            rd = os.path.relpath(d, str(src)).replace(os.sep, "/") if Path(d) != src else ""
            pre = rd + "/" if rd else ""
            enter = []
            for n in dirs:
                if os.path.islink(os.path.join(d, n)):
                    files.append(pre + n)                        # a link to a folder: copied as the link it is
                elif not (n == ".git" or n in EXCLUDES or (not rd and n in ROOT_EXCLUDES)):
                    enter.append(n)
            dirs[:] = enter
            files += [pre + n for n in names]
    for p in files:
        if not left_out(src, p.split("/"), tracked_dirs, memo) and os.path.lexists(str(src / p)):
            out.add(p)
    out.update(p.replace("\\", "/").strip("/") for p in include)
    out.update(kept_files(src, keep))
    return sorted(out), how


def include_error(root, s):
    """Why a scope's `scratch_include` cannot be copied, or None: each entry one file of the tree, never a folder."""
    for p in s.get("scratch_include") or []:
        full = Path(root) / p
        if not full.is_file():
            return (f"`scratch_include` names {p}: " + ("a folder - name its files, a whole tree is never copied"
                                                        if full.is_dir() else "no such file"))
    return None


def scratch_copy(src, dest, include=(), keep=()):
    """Annex §A.7's copy, in the standard library: `scratch_list`'s files (git's set in a repository, `.git` never
    copied), each `images/` folder it empties given back empty, `.venv`, `venv` and `node_modules` linked back at any
    depth where the source has one beside a copied folder. `dest` is created. -> how the files were listed."""
    src, dest = Path(src), Path(dest)
    files, how = scratch_list(src, include, keep)
    dest.mkdir(parents=True, exist_ok=True)
    dirs, memo = {""}, {}
    for p in files:
        to = dest / p
        to.parent.mkdir(parents=True, exist_ok=True)
        try:
            if os.path.islink(str(src / p)):
                os.symlink(os.readlink(str(src / p)), str(to), target_is_directory=(src / p).is_dir())
            else:
                shutil.copy2(str(src / p), str(to))
        except FileNotFoundError:                           # gone since it was listed: the copy holds what is there
            continue
        parts = p.split("/")[:-1]
        dirs.update("/".join(parts[:k]) for k in range(1, len(parts) + 1))
    for d in sorted(dirs):
        for name in EMPTIED:
            if (src / d / name).is_dir() and emptied_here(src, d, memo) and not secret(name):
                (dest / d / name).mkdir(parents=True, exist_ok=True)
        for name in LINKS:
            if (src / d / name).is_dir() and not os.path.lexists(str(dest / d / name)):
                with contextlib.suppress(OSError, NotImplementedError):
                    os.symlink(str(src / d / name), str(dest / d / name), target_is_directory=True)
    return how


COPY_FNS = (secret, emptied_here, git_set, left_out, kept_files, seed_files, scratch_list, scratch_copy)   # `copy_rules`


def remove_tree(path, left):
    """`path` removed whole (census L-60, its POSIX crash fixed): an entry that will
    not go gets the write bit, and its folder's, ADDED to its mode (a folder keeps its read and search bits) and is
    tried once more; what still will not go is appended to `left` as (path, why) - never hidden. Gone already:
    nothing to do. A link is unlinked, never followed."""
    path = str(path)

    def failed(fn, p, exc):
        exc = exc[1] if isinstance(exc, tuple) else exc
        if isinstance(exc, FileNotFoundError):
            return
        try:
            for q in (os.path.dirname(p), p):
                if (q + os.sep).startswith(path + os.sep) and os.path.lexists(q) and not os.path.islink(q):
                    os.chmod(q, os.lstat(q).st_mode | stat.S_IWRITE
                             | (stat.S_IRUSR | stat.S_IXUSR if os.path.isdir(q) else 0))
            fn(p)
        except OSError as again:
            left.append((str(p), f"{type(again).__name__}: {again.strerror or again}"))

    if os.path.islink(path):
        try:
            os.unlink(path)
        except OSError as exc:
            left.append((path, f"{type(exc).__name__}: {exc.strerror or exc}"))
    elif os.path.lexists(path):
        shutil.rmtree(path, **({"onexc": failed} if sys.version_info >= (3, 12) else {"onerror": failed}))


def left_line(left, cap=5):
    """What a removal could not delete, and why - None when every entry went."""
    return None if not left else "left on disk: " + "; ".join(f"{p} ({w})" for p, w in left[:cap]) + (
        f"; ... and {len(left) - cap} more" if len(left) > cap else "")


def scratch_root(nt=None, resolve=os.path.realpath):
    """Where a campaign makes its folder (`SCRATCH_PREFIX` + eight characters): the system temp dir, on Windows resolved
    to its long path (`long_path`, L-96, L-126)."""
    return Path(SCRATCH_ROOT or long_path(tempfile.gettempdir(), nt, resolve))


def real_dir(e):
    """A folder in its own right: never a link, a junction or a file."""
    return (e.is_dir(follow_symlinks=False) and not e.is_symlink()
            and not getattr(e, "is_junction", lambda: False)())


def last_touched(path):
    """The newest mtime of a campaign folder and of its direct entries (each arm's copy): a live campaign touches one
    each time an arm's copy comes or goes."""
    times = [os.lstat(path).st_mtime]
    with contextlib.suppress(OSError), os.scandir(path) as it:
        for e in it:
            with contextlib.suppress(OSError):
                times.append(e.stat(follow_symlinks=False).st_mtime)
    return max(times)


def sweep_scratch(base, left, now=None):
    """The runner's own scratch folders older than a day, removed (the lead at M1-TI2 Q8: « Yes, older than a day »;
    census_verify A-49): each entry directly in `base` that carries the runner's own name (`SCRATCH_RE`), is a real
    folder (`real_dir`) and was last touched (`last_touched`) more than `STALE_S` ago - a campaign killed before its
    own removal. A foreign name, a link, a junction, a file or a younger folder is never touched; what will not go
    lands in `left`. -> [(name, hours old)]."""
    now, out = time.time() if now is None else now, []
    try:
        entries = sorted(os.scandir(str(base)), key=lambda e: e.name)
    except OSError:
        return out
    for e in entries:
        try:
            if not SCRATCH_RE.match(e.name) or not real_dir(e):
                continue
            age = now - last_touched(e.path)
        except OSError:
            continue
        if age > STALE_S:
            remove_tree(e.path, left)
            out.append((e.name, round(age / 3600, 1)))
    return out


def diff_path(tok):
    return tok.split("\t")[0].strip()                   # a timestamp after a tab is not part of the path


def read_hunk(lines, i, want_old, want_new):
    """The hunk body from line i: (old text, new text, the next line's index)."""
    old_l, new_l, tag = [], [], " "
    while i < len(lines) and (len(old_l) < want_old or len(new_l) < want_new or lines[i].startswith("\\")):
        t = lines[i]
        if t.startswith("\\"):                          # "\ No newline at end of file": the line above has none
            for side, tags in ((old_l, " -"), (new_l, " +")):
                if tag in tags and side and side[-1].endswith("\n"):
                    side[-1] = side[-1][:-1]
        elif t in ("\n", "\r\n"):                       # an empty context line some tools write bare
            tag = " "
            old_l.append(t)
            new_l.append(t)
        elif t[:1] in (" ", "-", "+"):
            tag = t[0]
            if tag != "+":
                old_l.append(t[1:])
            if tag != "-":
                new_l.append(t[1:])
        else:
            raise ValueError(f"line {i + 1}: {t.rstrip()!r} is not a hunk line")
        i += 1
    return "".join(old_l), "".join(new_l), i


def apply_unified(root, text):
    """A unified diff (`diff -u`, `git diff`) applied to the files under `root`, strictly (`unified_plan`). -> the
    files it changed; ValueError names the first hunk that does not apply. A file's CRLF endings are kept."""
    done = []
    for target, body in unified_plan(root, text):
        path = Path(root) / target
        if body is None:
            path.unlink()                                        # a deletion, in the scratch copy only
        else:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(body.encode("utf-8"))
        done.append(target)
    return done


def unified_plan(root, text):
    """What a unified diff would write under `root`, nothing written -> [(target, its new text, or None: deleted)]:
    the diff parses, and each hunk's old lines - its anchor - occur exactly once in the file, no fuzz, no guessed
    offset. ValueError names the first hunk that does not. `stale_plant` reads it on the tree when the manifest loads,
    `apply_unified` writes it in a planted copy."""
    files, cur, lines, i = [], None, text.splitlines(keepends=True), 0
    while i < len(lines):
        ln = lines[i]
        if ln.startswith("--- ") and i + 1 < len(lines) and lines[i + 1].startswith("+++ "):
            old, new = diff_path(ln[4:]), diff_path(lines[i + 1][4:])
            if (old.startswith("a/") or old == "/dev/null") and (new.startswith("b/") or new == "/dev/null"):
                old, new = old[2:] if old != "/dev/null" else old, new[2:] if new != "/dev/null" else new  # git's a/ b/
            cur = {"old": old, "new": new, "hunks": []}
            files.append(cur)
            i += 2
            continue
        m = re.match(r"@@ -\d+(?:,(\d+))? \+\d+(?:,(\d+))? @@", ln)
        if m and cur is not None:
            want = [int(g) if g is not None else 1 for g in m.groups()]
            old, new, i = read_hunk(lines, i + 1, want[0], want[1])
            cur["hunks"].append((old, new, ln.strip()))
            continue
        i += 1
    if not files or not any(f["hunks"] for f in files):
        raise ValueError("no hunk in the patch")
    done = {}                                                    # target -> its new text, None: deleted
    for f in files:
        target = f["new"] if f["new"] != "/dev/null" else f["old"]
        parts = target.replace("\\", "/").split("/")
        if target.startswith("/") or ".." in parts or re.match(r"^[A-Za-z]:", target):
            raise ValueError(f"{target}: a path outside the tree")
        try:                                                     # a second section on one file reads the first's text
            body = ("" if f["old"] == "/dev/null" else done[target] if done.get(target) is not None
                    else (Path(root) / target).read_bytes().decode("utf-8"))
        except (OSError, UnicodeDecodeError) as exc:
            raise ValueError(f"{target} cannot be read ({type(exc).__name__})") from None
        crlf = "\r\n" in body
        for old, new, head in f["hunks"]:
            if crlf:
                old, new = old.replace("\r\n", "\n").replace("\n", "\r\n"), new.replace("\r\n", "\n").replace("\n", "\r\n")
            if not old:
                if body:
                    raise ValueError(f"{target} {head}: a hunk with no old lines only creates a file")
                body = new
                continue
            n = body.count(old)
            if n != 1:
                raise ValueError(f"its anchor - the old lines of {target} {head} - occurs {n} times in the file, not once")
            body = body.replace(old, new, 1)
        done.pop(target, None)                                   # dict order: the order the files were last written
        done[target] = None if f["new"] == "/dev/null" else body
    return list(done.items())


def stale_plant(arm, root):
    """Why a plant cannot plant on the tree as it reads now, or None (N-12; agenda A-58, Z-7: 15 D blocks for a plant
    that stopped planting): its `.patch` / `.diff` file reads and parses, and each hunk's anchor - its old lines -
    occurs exactly once in its file (`unified_plan`, nothing written). A function plant has no anchor to read: its
    `targets` bound it (M1-T65), or the files it changed at its arm (M1-D19); one that changes none is an ERROR there."""
    if not str(arm.get("patch") or "").endswith((".patch", ".diff")):
        return None
    try:
        unified_plan(root, (Path(root) / arm["patch"]).read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError) as exc:
        return f"its patch {arm['patch']} cannot be read ({type(exc).__name__})"
    except ValueError as exc:
        return f"{arm['patch']}: {exc}"
    return None


def stale_plants(man, root, names=None):
    """{scope: {plant id: the refusal}} - checked when the manifest loads, before any copy (N-12): every plant of the
    scopes named (all with none) that can still be read; a scope NOT RUN or a placeholder arms nothing."""
    bl, out = blocked(man), {}
    for n in man["scopes"] if names is None else names:
        s = man["scopes"].get(n)
        if n in bl or not isinstance(s, dict) or "placeholder" in s:
            continue
        bad = {a["id"]: STALE.format(why=w) for a in s.get("plants") or [] if (w := stale_plant(a, root))}
        if bad:
            out[n] = bad
    return out


def stale_lines(stale):
    """One line per stale plant: `<scope> · plant <id> · <the refusal>`."""
    return [f"{n} · plant {i} · {w}" for n, b in sorted(stale.items()) for i, w in b.items()]


def plant(arm, root, copy, man, env, log):
    """Plant one bug in the copy: `patch` names a `.patch` / `.diff` file of the tree - a unified diff - or is
    a function: a command run in the copy that changes it. -> None, or why it could not be planted."""
    patch = arm["patch"]
    if patch.endswith((".patch", ".diff")):
        try:
            changed = apply_unified(copy, (Path(root) / patch).read_text(encoding="utf-8"))
        except (OSError, ValueError, UnicodeDecodeError) as exc:
            return f"the patch {patch} does not apply: {exc}"
        with LOCK, open(log, "a", encoding="utf-8") as fh:
            fh.write(f"planted {arm['id']}: {patch} -> {', '.join(changed)}\n")
        return None
    try:
        argv = argv_of(patch, man, copy)
        proc = subprocess.Popen(argv, cwd=str(copy), env=env, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                                stderr=subprocess.PIPE, **new_group())
        try:
            if not live_add(proc):                           # a stopped run starts nothing (census L-41, L-45)
                stop_tree(proc)
                return f"the plant's command did not run: {stop_note()}"
            try:
                out_b, err_b = proc.communicate(timeout=300)
            except subprocess.TimeoutExpired:
                stop_tree(proc)
                raise
        finally:                                             # a stop signal here leaves no group behind either
            if proc.poll() is None:
                stop_tree(proc)
            live_drop(proc)
        p = subprocess.CompletedProcess(argv, proc.returncode, out_b, err_b)
    except (OSError, ValueError, subprocess.SubprocessError) as exc:
        return f"the plant's command does not run: {exc}"
    with LOCK, open(log, "a", encoding="utf-8") as fh:
        fh.write(f"planted {arm['id']}: {patch} -> exit {p.returncode}\n"
                 + p.stdout.decode("utf-8", "replace") + p.stderr.decode("utf-8", "replace"))
    return None if p.returncode == 0 else f"the plant's command exited {p.returncode}"


# ------------------------------------- the red-arm proof: plants already red on the same bytes are not re-run
def file_sha256(path):
    """The file's content hash (CRLF read as LF, as `tree_id` reads it), or None when it cannot be read."""
    with contextlib.suppress(OSError):
        return hashlib.sha256(normalised(Path(path).read_bytes())).hexdigest()
    return None


def patch_targets(text):
    """The files a unified diff patches, as `apply_unified` reads its headers (git's a/ b/ dropped); a path
    outside the tree is left out - the patch never applies, so the plant re-runs as an error anyway."""
    lines, out = text.splitlines(), []
    for i, ln in enumerate(lines[:-1]):
        if not (ln.startswith("--- ") and lines[i + 1].startswith("+++ ")):
            continue
        old, new = diff_path(ln[4:]), diff_path(lines[i + 1][4:])
        if (old.startswith("a/") or old == "/dev/null") and (new.startswith("b/") or new == "/dev/null"):
            old, new = old[2:] if old != "/dev/null" else old, new[2:] if new != "/dev/null" else new
        t = (new if new != "/dev/null" else old).replace("\\", "/")
        if t and not (t.startswith("/") or ".." in t.split("/") or re.match(r"^[A-Za-z]:", t)):
            out.append(t)
    return out


def fingerprint(man, name, root, visible, tool=None):
    """What a scope's plants are a function of, as one sha256 (PLAYBOOK §A.2, the red-arm proof): its manifest
    entry (canonical JSON, notes aside, as `scope_changes` reads it), every visible file its `paths` match,
    each `.patch` / `.diff` plant file and every file it patches (outside `paths` too; one it creates reads
    `absent`), the scripts a function plant or the scope's own command names, and this runner. Left out: the
    toolchain, the interpreter, the drivers, the box's GPU - a proof is read on its own box only. None when it
    cannot be told (the tree unlisted, a member unreadable): a proof nobody can recompute proves nothing."""
    s = man["scopes"].get(name)
    if visible is None or not isinstance(s, dict):
        return None
    root, rx = Path(root), globs(s.get("paths"))
    members = {p: False for p in visible if rx is not None and rx.match(p)}          # path -> may be absent
    cmds = list(commands(s)) + plant_commands(s)
    for a in s.get("plants") or []:
        patch = a.get("patch") if isinstance(a, dict) else None
        if not isinstance(patch, str):
            continue
        if not patch.endswith((".patch", ".diff")):
            cmds.append(patch)
            continue
        members[patch] = False
        with contextlib.suppress(OSError, UnicodeDecodeError):
            members.update({t: True for t in patch_targets((root / patch).read_text(encoding="utf-8"))
                            if t not in members})
    for cmd in cmds:
        with contextlib.suppress(ValueError):
            members.update({t: False for t in shlex.split(cmd) if t.endswith(CODE_SUFFIXES) and not t.startswith("-")
                            and t not in members and (root / t).is_file()})
    parts = [["entry", json.dumps({k: v for k, v in s.items() if not is_note(k) and k not in SCHEDULE_KEYS}, sort_keys=True)]]
    for p in sorted(members):
        h = file_sha256(root / p)
        if h is None and not (members[p] and not (root / p).exists()):
            return None
        parts.append([p, h or "absent"])
    h = file_sha256(Path(tool or __file__))
    return None if h is None else hashlib.sha256(json.dumps(parts + [["runner", h]]).encode("utf-8")).hexdigest()


def fn_plant(arm):
    """A function plant: its `patch` a command run in the copy, not a `.patch` / `.diff` file of the tree."""
    return isinstance(arm, dict) and not str(arm.get("patch") or "").endswith((".patch", ".diff"))


def short_hash(path):
    """A file's content hash cut to 16 hex, "absent" when it cannot be read: what a plant's proof keeps of a file."""
    return (file_sha256(path) or "absent")[:16]


def bare_plant(arm):
    """A function plant that declares no `targets`: its reach is the files its command changed at its arm (M1-D19)."""
    return fn_plant(arm) and not arm.get("targets")


def plant_reach(arm, root, recorded=None):
    """{path: hash} of what one plant is a function of (census_green GM-3, GB-15's build; M1-T65): its manifest entry
    (`entry`, notes aside), its `.patch` / `.diff` file and every file it patches - or a function plant's scripts -
    and every file its `targets` name; for a function plant that declares none, the files its command changed in the
    copy at its arm (`recorded`, M1-D19 - a declared `targets` wins over it). None when that cannot be told: such a
    plant never armed on this box (no `recorded`), a patch file that cannot be read. A glob target (a file the plant
    names as it writes it, new in the copy) is checked at its arm, never hashed."""
    root, patch = Path(root), str(arm.get("patch") or "")
    files = [t for t in arm.get("targets") or [] if not any(ch in t for ch in "*?[")]
    if not fn_plant(arm):
        try:
            files += [patch] + patch_targets((root / patch).read_text(encoding="utf-8"))
        except (OSError, UnicodeDecodeError):
            return None
    elif not arm.get("targets") and recorded is None:
        return None
    else:
        files += [] if arm.get("targets") else [str(p) for p in recorded]
        with contextlib.suppress(ValueError):
            files += [t for t in shlex.split(patch) if t.endswith(CODE_SUFFIXES) and not t.startswith("-")
                      and (root / t).is_file()]
    with contextlib.suppress(ValueError):                    # a plant's own narrower command (DEC-8): its scripts
        files += [t for t in shlex.split(str(arm.get("cmd") or "")) if t.endswith(CODE_SUFFIXES) and not t.startswith("-")
                  and (root / t).is_file()]
    out = {"entry": hashlib.sha256(json.dumps({k: v for k, v in arm.items() if not is_note(k)}, sort_keys=True)
                                   .encode("utf-8")).hexdigest()[:16]}
    out.update({p: short_hash(root / p) for p in sorted(set(files))})
    return out


def scope_tests(man, name, root, visible, logs):
    """{path: hash} of what the scope's check runs and reads beside the code it grades (M1-T65; GB-15's `test_picker`):
    every visible file its commands name, every file under a folder they name or under its `cwd`, and every
    `shared_extra` file (M1-D10: graded by no scope, read by any check). None when the tree or `tree_extra` cannot be
    read: then no plant is vouched for."""
    s, extra = man["scopes"][name], shared_extra(man, root, logs)
    if visible is None or extra is None:
        return None
    dirs = set()
    files = named_files(man, root, s, dirs)
    pick = [p for p in sorted(set(visible) | set(extra)) if p in files or p in extra or any(p.startswith(d + "/") for d in dirs)]
    return {p: short_hash(Path(root) / p) for p in pick}


def check_key(man, name, tool=None):
    """The scope's check as one hash (M1-T65): its manifest entry - its plants, `paths`, `expected` and notes aside (a
    plant's own entry is in its reach; `paths` choose and run nothing; a lowered `expected` is read apart: one raised can
    only fail more) - and the runner that reads its verdict. None when the runner cannot be read."""
    s, h = man["scopes"][name], file_sha256(Path(tool or __file__))
    keep = {k: v for k, v in s.items() if not is_note(k) and k not in ("plants", "paths", "expected") + SCHEDULE_KEYS}
    return None if h is None else hashlib.sha256(json.dumps([keep, h], sort_keys=True).encode("utf-8")).hexdigest()[:16]


def arm_failed(text, name, s, man, root, tests):
    """Where a red arm went red, read from its log `text` (GB-15's M0-TR9) -> {"cases": the cases whose block failed,
    "tests": the files of the scope's tests (`tests`) a failing block runs or names - its command's files, a path its
    output prints, `FAIL <module>.` -, "seconds": each failing case's own}, or None when no block failed (a red by the
    count alone: where it failed is not known, so any test edited re-arms it). A block is `run_command`'s
    `-- <label> · exit=<code> · <s> s`."""
    blocks, cur = [], None
    for ln in text.splitlines():
        m = ARM_BLOCK_RE.match(ln)
        if m:
            cur = [m.group(1), m.group(2).strip(), [], float(m.group(3))]
            blocks.append(cur)
        elif ln.startswith("==== ") or ARM_HEAD_RE.match(ln):
            cur = None
        elif cur is not None:
            cur[2].append(ln)
    cases, files, secs, hit = set(), set(), {}, False
    table = s.get("cases") if isinstance(s.get("cases"), dict) else {}
    for label, rc, body, sec in blocks:
        body = "\n".join(body)
        if rc == "0" and "=== NO-GO" not in body:
            continue
        hit = True
        case = label[len(name) + 1:-1] if label.startswith(name + "[") and label.endswith("]") else None
        cmd = (s.get("cmd") if label == name else table.get(case) if case in table
               else str(s.get("case_cmd") or "").replace("{case}", case) if case is not None else None)
        if case is not None:
            cases.add(case)
            secs[case] = sec
        if cmd:
            files |= named_files(man, root, {"cmd": cmd, "cwd": s.get("cwd", ".")}) & set(tests)
        files |= {p for p in tests if p in body or (p.endswith(".py") and re.search(
            r"(?:^|\s)" + re.escape(Path(p).stem) + r"\.", body, re.M))}
    return {"cases": sorted(cases), "tests": sorted(files), "seconds": secs} if hit else None


def test_closure(files, tests, root):
    """The test files `files` load, themselves included, among the scope's own (`tests`), transitively (GB-15): a
    Python `import` / `from` naming a module whose stem is one of them, a JS `from './x.mjs'` / `import('./x.mjs')`
    beside the importer. A dynamic import or a file read as data is not seen."""
    stems = {}
    for p in tests:
        if p.endswith(".py"):
            stems.setdefault(Path(p).stem, []).append(p)
    seen, todo = set(), [p for p in files if p in tests]
    while todo:
        p = todo.pop()
        if p in seen:
            continue
        seen.add(p)
        try:
            text = (Path(root) / p).read_text(encoding="utf-8", errors="replace")
        except OSError:
            continue
        if p.endswith(".py"):
            for m in PY_IMPORT_RE.finditer(text):
                todo += [q for mod in re.split(r"[,\s]+", m.group(1) or m.group(2) or "") for q in stems.get(mod.split(".")[-1], [])]
        else:
            todo += [q for spec in JS_IMPORT_RE.findall(text)
                     if (q := os.path.normpath(os.path.join(os.path.dirname(p), spec)).replace(os.sep, "/")) in tests]
    return seen


def test_hit(edited, failed, tests, root):
    """(the first file of the scope's tests edited, added or deleted since a red that can turn it green, why) or None
    (GB-15): one it failed in, one those load (`test_closure`), or one that is no file of tests - a runner, a helper,
    a fixture any test may load; every one when where it failed is not recorded. A file of tests edited elsewhere
    leaves its red where it was."""
    if not edited:
        return None
    if not failed or not failed.get("tests"):
        return edited[0], "where it failed is not recorded"
    near = test_closure(failed["tests"], tests, root)
    for p in edited:
        if p in failed["tests"]:
            return p, "it failed there"
        if p in near:
            return p, "a test file it failed in loads it"
        if not TEST_MODULE_RE.search(p):
            return p, "no file of tests: any test may load it"
    return None


def plant_proofs(man, name, root, logs, box, tool=None, visible=None):
    """Each plant's red-arm proof (census_green GM-3, M1-T65; N-16) -> (vouched {plant id: (task, ts)}, why {plant id:
    why it re-arms}, now {reach, tests, check, tree, failed}). A plant's proof is the newest `redarm` record of this
    scope on this box, any task's, that armed it: RED there, with the bytes it reached then (`reach`) today's, under
    today's adapter, for a scope with no `paths` (no file bounds what its check reads - DEC-5) on today's tree id, no
    file of the scope's tests that can turn its red green (`test_hit`) edited, added or deleted since, the same check
    (`check_key`) and no lower `expected`. A record that kept no reach for it - one from before M1-T65, or one whose
    bytes moved under its campaign - is no proof; a function plant that declares no `targets` is read on the files that
    record says its command changed (`recorded`, M1-D19), and has none before its first arm here. A scope marked
    `outside` is read like any (M1-D9 guards its passes and its clean copy). `now["failed"]`: where each plant's newest
    red failed; `now["was"]`: the scope's tests that red stood on (N-13: its killing case runs first while they hold).
    A plant whose newest arm was NOT RUN - its campaign ended before it (N-12) - re-arms."""
    s, ad = man["scopes"][name], adapter_of(man)
    visible = visible_files(root, man, logs) if visible is None else visible
    arms_ = [a for a in s.get("plants") or [] if isinstance(a, dict)]
    now = {"reach": {a["id"]: plant_reach(a, root) for a in arms_}, "tests": scope_tests(man, name, root, visible, logs),
           "check": check_key(man, name, tool), "tree": None if s.get("paths") else tree_id(root, man, logs), "failed": {},
           "was": {}, "recorded": {}}
    bare = {a["id"]: a for a in arms_ if bare_plant(a)}
    tests, vouched, why, pending = now["tests"], {}, {}, {a["id"] for a in arms_}
    if tests is None or now["check"] is None or ad is None or (not s.get("paths") and now["tree"] is None):
        return {}, {i: "(b) the tree, the runner or `adapter_vars` cannot be read - no proof" for i in pending}, now
    for r in green_recs(logs):                                    # newest first
        sc = (r.get("scopes") or {}).get(name) if r.get("mode") == "redarm" and r.get("box") == box else None
        said_ = sc.get("plants") if isinstance(sc, dict) else None
        for pid in sorted(p for p in pending if isinstance(said_, dict) and said_.get(p) not in (None, "VOUCHED")):
            pending.discard(pid)
            now["failed"][pid] = (sc.get("failed_in") or {}).get(pid) if said_[pid] == "RED" and isinstance(
                sc.get("failed_in"), dict) else None
            now["was"][pid] = sc.get("tests") if isinstance(sc.get("tests"), dict) else {}
            got = (sc.get("recorded") or {}).get(pid) if isinstance(sc.get("recorded"), dict) else None
            if pid in bare and isinstance(got, list):         # M1-D19: the files its command changed at that arm
                now["recorded"][pid] = got
                now["reach"][pid] = plant_reach(bare[pid], root, recorded=got)
            w = proof_why(r, sc, pid, s, now, ad, root)
            if w:
                why[pid] = w
            else:
                vouched[pid] = (str(r.get("task", "?")), str(r.get("ts", "?")))
        if not pending:
            break
    why.update({p: "(a) no red proof yet" for p in pending})
    return vouched, why, now


def proof_why(r, sc, pid, s, now, ad, root):
    """Why plant `pid`'s newest arm - record `r`, its scope entry `sc` - vouches for it no more (`plant_proofs`'s rules,
    in order), or None: it stands."""
    said, kept, who = sc["plants"][pid], sc.get("reach"), f"{r.get('task', '?')} {r.get('ts', '?')}"
    tests, failed = now["tests"], now["failed"].get(pid)
    old = sc.get("tests") if isinstance(sc.get("tests"), dict) else {}
    was, today = (kept or {}).get(pid) if isinstance(kept, dict) else None, now["reach"][pid]
    if said != "RED":
        return f"(a) its last arm ({who}) was {said}"
    if today is None:
        return (f"(b) a function plant with no `targets` whose red at {who} recorded no files it changed - no proof"
                if fn_plant(next((a for a in s.get("plants") or [] if isinstance(a, dict) and a.get("id") == pid), {}))
                else "(b) its reach cannot be read (a patch file unreadable) - no proof")
    if not isinstance(was, dict):
        return f"(b) its red at {who} kept no reach (a record from before M1-T65, or bytes that moved) - no proof"
    if was != today:
        return "(b) " + next((f"{'its manifest entry' if p == 'entry' else p} moved since its red"
                              for p in sorted(set(was) | set(today)) if was.get(p) != today.get(p)), "?")
    if (sc.get("adapter") or {}) != ad:
        return "(c) another adapter since its red"
    if now["tree"] is not None and r.get("tree") != now["tree"]:
        return "(b) the tree moved since its red - a scope with no `paths` is keyed on the whole tree (DEC-5)"
    hit = test_hit(sorted(p for p in set(old) | set(tests) if old.get(p) != tests.get(p)), failed, tests, root)
    if hit:
        return f"(c) {hit[0]} {'deleted' if hit[0] not in tests else 'added' if hit[0] not in old else 'edited'} since its red ({hit[1]})"
    if sc.get("check") != now["check"]:
        return "(c) the scope's check changed since its red - its entry or the runner"
    if isinstance(sc.get("expected"), int) and int(s.get("expected") or 0) < sc["expected"]:
        return "(c) the scope's `expected` lowered since its red"
    return None


def proof_words(vouched):
    """`<task> <ts> (<plant>, ...)` per proof, `; ` between them - the line a plant vouched for stands on."""
    by = {}
    for pid, who in sorted(vouched.items()):
        by.setdefault(who, []).append(pid)
    return "; ".join(f"{t} {ts} ({', '.join(ids)})" for (t, ts), ids in sorted(by.items(), key=lambda x: x[0][1]))


def copy_marks(copy):
    """{path: (mtime_ns, size)} of every file in a scratch copy, its linked folders and `__pycache__` aside (GB-15):
    what a function plant wrote is what moved between two of these."""
    out = {}
    for d, dirs, files in os.walk(copy):
        dirs[:] = [x for x in dirs if x != "__pycache__" and not os.path.islink(os.path.join(d, x))]
        for f in files:
            p = os.path.join(d, f)
            with contextlib.suppress(OSError):
                if not os.path.islink(p):
                    st = os.stat(p)
                    out[os.path.relpath(p, copy).replace(os.sep, "/")] = (st.st_mtime_ns, st.st_size)
    return out


def fn_writes(arm, before, after):
    """What a function plant's command changed in its copy, from two `copy_marks` -> (the files, why it is an ERROR or
    None). Declared `targets`: a file they do not name is an ERROR (M1-T65). None declared (M1-D19): the files changed
    are its reach, recorded; none changed is an ERROR - nothing was planted, so no red can be read."""
    moved = sorted(p for p in set(before) | set(after) if before.get(p) != after.get(p))
    if arm.get("targets"):
        rx = globs(arm.get("targets"))
        stray = [p for p in moved if not (rx is not None and rx.match(p))]
        return moved, (f"it wrote {', '.join(stray[:3])}{' ...' if len(stray) > 3 else ''}, which its `targets` do "
                       f"not name - name every file it writes (M1-T65)") if stray else None
    return moved, None if moved else ("its command changed no file in the copy - nothing planted, so no red can be "
                                      "read (a function plant with no `targets` is read on the files it changes, M1-D19)")


def adapter_of(man):
    """{variable: value} of the manifest's `adapter_vars` (census_green GM-1): the run mode - the device or the mode
    a scope's results hang on - read from the environment; a pass records it and a reader compares it. {} with none
    listed; None when `adapter_vars` cannot be read: then no pass is read and none is written."""
    return None if "adapter_vars" in top_errors(man) else {v: os.environ.get(v) for v in man.get("adapter_vars") or []}


def evidence(r, e, fp, suite, tree=None, arms=False):
    """What one record's entry says of a scope on these bytes (M1-T36, census_green GB-5) -> (whole,
    cases) or None: `whole` "GO", "NO-GO" or None (nothing of the whole scope), `cases` {id: [passed, failed,
    skipped] when it went GO, None when red}. The key is the bytes, never the task: the entry's `fingerprint` (a
    whole run, GO or red) or `case_fingerprint` (each case a run ran: `case_go`, `case_red`), under its `suite`. A
    red arm's clean arm counts with `arms` (the red arm's readers) and is read past without it (a scratch copy is
    not the tree); a PROVEN clean ran nothing. `tree` (a scope with no `paths`, which no fingerprint bounds - DEC-5):
    the record's tree id must be it too."""
    if fp is None or suite is None or e.get("suite") != suite or (tree is not None and r.get("tree") != tree):
        return None
    if r.get("mode") == "redarm":
        clean = e.get("clean")
        if e.get("fingerprint") != fp or clean not in ("GO", "NO-GO") or (clean == "GO" and not arms):
            return None
        return clean, {}
    whole = e.get("verdict") if e.get("fingerprint") == fp and e.get("verdict") in ("GO", "NO-GO") else None
    cases = {}
    if e.get("case_fingerprint") == fp:
        cases = {c: n for c, n in (e.get("case_go") or {}).items() if isinstance(n, list) and len(n) == 3}
        cases.update(dict.fromkeys(e.get("case_red") or []))
    return (whole, cases) if whole or cases else None


def green_recs(logs):
    """Every record of loop_times.jsonl that parses, newest first - a red arm's or an older runner's too."""
    out = []
    with contextlib.suppress(OSError, UnicodeDecodeError):
        for ln in (Path(logs) / "loop_times.jsonl").read_text(encoding="utf-8").splitlines():
            with contextlib.suppress(ValueError):
                r = json.loads(ln)
                if isinstance(r, dict):
                    out.append(r)
    return out[::-1]


def green_state(name, logs, box, fp, suite, ad, case=None, tree=None, arms=False, recs=None):
    """The scope's newest word on these bytes on this box and adapter (`ad`, `adapter_of`), whichever task wrote it
    -> (verdict, task, ts, {passed, failed, skipped}) or None. `case` None: the whole scope - a whole run's word, or a
    red of one of its cases (a red voids an older green); a record holding some cases' GO only says nothing of the
    whole and is read past. A case: its own word, or the whole scope's."""
    for r in green_recs(logs) if recs is None else recs:
        e = (r.get("scopes") or {}).get(name) if r.get("box") == box else None
        if ad is None or not isinstance(e, dict) or (e.get("adapter") or {}) != ad:
            continue
        ev = evidence(r, e, fp, suite, tree, arms)
        if ev is None:
            continue
        (whole, cases), who = ev, (str(r.get("task", "?")), str(r.get("ts", "?")))
        if case is not None and case in cases:
            n = cases[case]
            return ("GO", *who, dict(zip(("passed", "failed", "skipped"), n))) if n else ("NO-GO", *who, {})
        if whole is not None:
            return (whole, *who, {k: int(e.get(k) or 0) for k in ("passed", "failed", "skipped")})
        if case is None and None in cases.values():
            return "NO-GO", *who, {}
    return None


def case_greens(name, logs, box, fp, suite, ad, ids, tree=None, recs=None):
    """{id: (task, ts, [passed, failed, skipped])} of the listed cases whose newest word on these bytes is GO, any
    task's: a whole run skips them and stands on them. A case with no word of its own under a whole red runs."""
    left, out = set(ids), {}
    for r in green_recs(logs) if recs is None else recs:
        e = (r.get("scopes") or {}).get(name) if r.get("box") == box else None
        if not left or ad is None or not isinstance(e, dict) or (e.get("adapter") or {}) != ad:
            continue
        ev = evidence(r, e, fp, suite, tree)
        if ev is None:
            continue
        for c in left & set(ev[1]):
            if ev[1][c]:
                out[c] = (str(r.get("task", "?")), str(r.get("ts", "?")), ev[1][c])
        left -= set(ev[1])
        if ev[0] == "NO-GO":
            break
    return out


def known_red(name, logs, box, fp, suite, ad, case=None, tree=None, recs=None):
    """A known red (M1-T66, N-15; the lead: « tests shouldnt run twice, never »): the scope's - or the case asked -
    newest word on these bytes on this box and adapter is a red that a run of the tree wrote, any task's -> (task,
    ts, {passed, failed, skipped}) or None. Read on `green_state`'s key and never as a pass: the caller starts
    nothing and counts it failed. A red arm's record is read past - its clean copy is not the tree. The whole scope:
    a whole run's red only (a red of some cases leaves the rest unknown: `case_reds` reads those). A case: its own
    red only - a whole red does not say which case failed."""
    for r in green_recs(logs) if recs is None else recs:
        e = (r.get("scopes") or {}).get(name) if r.get("box") == box and r.get("mode") != "redarm" else None
        if ad is None or not isinstance(e, dict) or (e.get("adapter") or {}) != ad:
            continue
        ev = evidence(r, e, fp, suite, tree)
        if ev is None:
            continue
        (whole, cases), who = ev, (str(r.get("task", "?")), str(r.get("ts", "?")))
        if case is not None and case in cases:
            return None if cases[case] else (*who, {"passed": 0, "failed": 1, "skipped": 0})
        if whole is not None:
            return (*who, {k: int(e.get(k) or 0) for k in ("passed", "failed", "skipped")}) if (
                case is None and whole == "NO-GO") else None
        if case is None and None in cases.values():
            return None
    return None


def case_reds(name, logs, box, fp, suite, ad, ids, tree=None, recs=None):
    """{id: (task, ts)} of the listed cases whose newest word on these bytes is red, written by a run of the tree
    (M1-T66): a whole run starts none of them, counts each failed and says since when. A case with no word of its
    own under a whole red is unknown and runs."""
    left, out = set(ids), {}
    for r in green_recs(logs) if recs is None else recs:
        e = (r.get("scopes") or {}).get(name) if r.get("box") == box and r.get("mode") != "redarm" else None
        if not left or ad is None or not isinstance(e, dict) or (e.get("adapter") or {}) != ad:
            continue
        ev = evidence(r, e, fp, suite, tree)
        if ev is None:
            continue
        for c in left & set(ev[1]):
            if ev[1][c] is None:
                out[c] = (str(r.get("task", "?")), str(r.get("ts", "?")))
        left -= set(ev[1])
        if ev[0] == "NO-GO":
            break
    return out


def red_counts(c):
    """A known red's counts, read from the run it stands on: never zero failed - a read red is a failure in the
    counts, never left out of them (zero passes stays NO-GO)."""
    return (int(c.get("passed") or 0), max(1, int(c.get("failed") or 0)), int(c.get("skipped") or 0))


def clean_proof(name, logs, box, fp, suite, ad, tree=None, cases=None):
    """The clean arm already proven -> (task, ts, the cases it stands on or None) or None: the scope GO, whole, on
    these bytes on this box and adapter (`green_state`: a run of the real tree or a red arm's clean arm, any task's),
    or - `cases`, when every plant names one - each of those cases GO on its own; the newest of them is named."""
    recs = green_recs(logs)
    st = green_state(name, logs, box, fp, suite, ad, None, tree, True, recs)
    if st and st[0] == "GO":
        return st[1], st[2], None
    hits = [green_state(name, logs, box, fp, suite, ad, c, tree, True, recs) for c in sorted(cases or [])]
    if not hits or any(not h or h[0] != "GO" for h in hits):
        return None
    newest = max(hits, key=lambda h: h[2])
    return newest[1], newest[2], sorted(cases)


def copy_rules(keep=()):
    """The rules a red arm's copy is made by, as one hash (M1-D8): what the copy leaves out, empties and links
    back, the manifest's `scratch_keep` (`keep`), and the copy's own functions' text - an edit to any of them is new
    rules, and every copy record stands aside. (A scope's `scratch_include` and `seed` are its entry's, in `entry_key`.)"""
    try:
        src = "".join(inspect.getsource(f) for f in COPY_FNS)
    except (OSError, TypeError):
        src = "".join(f.__code__.co_code.hex() for f in COPY_FNS)
    return hashlib.sha256(json.dumps([sorted(EXCLUDES), sorted(ROOT_EXCLUDES), sorted(EMPTIED), PLAN_GLOB, sorted(LINKS),
                                      sorted(SECRETS), sorted(SECRET_TEMPLATES), src]
                                     + ([sorted(keep)] if keep else [])).encode("utf-8")).hexdigest()[:16]


def outside(s):
    """A scope that reads outside the tree - other repositories, the network, a device (M1-D9; the lead at M1-V6:
    « Always run it »): `outside: true`. No key of a pass holds what it reads, so no pass is read for it - not its
    whole scope's, not a case's, not for its red arm's clean copy: it runs at every call that names or chooses it, and
    says so. `rerun` stays as RL-11 rules it: kept readable, it exempts nothing."""
    return isinstance(s, dict) and s.get("outside") is True


OUTSIDE_WHY = "`outside`: reads outside the tree, run at every call - no pass read"


def entry_key(s):
    """The check's definition, as one hash (M1-D8): its manifest entry, notes aside - a note's wording is no new check."""
    return hashlib.sha256(json.dumps({k: v for k, v in s.items() if not is_note(k) and k not in SCHEDULE_KEYS},
                                     sort_keys=True).encode("utf-8")).hexdigest()[:16]


def copy_proof(name, logs, box, entry, rules):
    """That a copy of the tree can pass this check (M1-D8; the lead at M1-V6: « One clean copy, once ») -> (task,
    ts) or None. The newest red arm on this box, any task's, whose clean arm ran whole in a copy under this manifest
    entry and these copy rules (its `copy`) speaks: GO stands, NO-GO does not. Not keyed on the bytes: a copy that
    passed once stands until the check's definition or the copy rules change. A clean arm of one case, a record of
    another box, entry or rules says nothing - a scope red in a copy and GO on the tree reads every plant RED by the
    copy alone, so a red arm stands on a pass of the tree only beside this record."""
    for r in green_recs(logs):
        e = (r.get("scopes") or {}).get(name) if r.get("mode") == "redarm" and r.get("box") == box else None
        c = e.get("copy") if isinstance(e, dict) else None
        if (not isinstance(c, dict) or c.get("entry") != entry or c.get("rules") != rules or c.get("case") is not None
                or e.get("clean") not in ("GO", "NO-GO")):
            continue
        return (str(r.get("task", "?")), str(r.get("ts", "?"))) if e["clean"] == "GO" else None
    return None


def green_why(name, logs, box, fp, suite, ad, tree=None):
    """Why no pass stands for the scope on these bytes (census_green GM-2, GB-1's order) - the first that
    holds: red, another adapter, another box, a path, a plant or the runner edited since, never run."""
    if ad is None:
        return "the manifest's `adapter_vars` cannot be read"
    recs = green_recs(logs)
    st = green_state(name, logs, box, fp, suite, ad, None, tree, True, recs)
    if st:
        return "red" if st[0] == "NO-GO" else "GO"
    ours = [(r, e) for r in recs for e in [(r.get("scopes") or {}).get(name)]
            if isinstance(e, dict) and (e.get("fingerprint") or e.get("case_fingerprint"))]
    go = [(r, e) for r, e in ours if (evidence(r, e, fp, suite, tree, True) or ("",))[0] == "GO"]
    if any(r.get("box") == box and (e.get("adapter") or {}) != ad for r, e in go):
        return "another adapter"
    if any(r.get("box") != box for r, _e in go):
        return "another box"
    return "a path, a plant or the runner edited since" if any(r.get("box") == box for r, _e in ours) else "never run"


def unit_case(name, label, value):
    """The case id a unit runs - its `{case}` value, or a `cases` entry's key in `<scope>[<id>]` - or None."""
    return value if value is not None else label[len(name) + 1:-1] if label.startswith(name + "[") else None


def arm_workers(s, jobs, n):
    """How many arms run at once: up to the run's jobs; one at a time for a scope holding `free_ports` (two arms would
    race for one port); else up to the scope's `arms_at_once` when it declares one (DEC-8, census L-27, L-113, L-49:
    read before `exclusive` - the scope stays alone in a loop, its arms each in its own copy - never above the jobs);
    else one at a time for an `exclusive` scope. A `box` names the machine that can run the scope, never a device:
    it serialises nothing (census L-38, L-80)."""
    if s.get("free_ports"):
        return 1
    cap = s.get("arms_at_once") if is_int(s.get("arms_at_once")) else None
    if cap is None and s.get("exclusive"):
        return 1
    return max(1, min(int(jobs), n, cap or n))


def arm_threads(jobs, workers, inner, env=None, cpus=None):
    """{var: value} for `THREAD_VARS` - one arm's share of the CPUs as its commands' BLAS / OpenMP thread pools:
    `cpus // max(jobs, workers x inner)`, at least 1 (census L-47, M0-TR9: a pool sized to the box made the arms
    that run side by side fight for it). A value the caller's environment already holds wins."""
    env = os.environ if env is None else env
    share = str(max(1, (cpus or os.cpu_count() or 1) // max(int(jobs), workers * inner)))
    return {k: env.get(k) or share for k in THREAD_VARS}


def arm_state(err, row):
    """What one plant arm proves -> ("RED" | "GREEN" | "ERROR", why it is an error or None). An arm that could not plant,
    timed out, did not start, was NOT RUN, named no listed case or died of a native fault (census L-69, L-86) is an
    ERROR - never a red, which needs a verdict of the scope's own checks; GO is GREEN."""
    if err:
        return "ERROR", err
    if row.get("crashed") or row["verdict"] not in ("GO", "NO-GO") or any(
            k in x for x in row["reasons"] for k in ("timed out", "not started", "NOT RUN (", "no case `")):
        return "ERROR", "; ".join(row["reasons"]) or row["verdict"]
    return ("GREEN", None) if row["verdict"] == "GO" else ("RED", None)


def arm_stops(i, res):
    """The campaign ends at this arm (N-12): a clean arm that is not GO, or a plant arm that errors or stays GREEN -
    the arms not started never start, each named. A RED goes on."""
    return (res[1] is None or res[1]["verdict"] != "GO" or bool(res[1].get("crashed"))) if i == 0 \
        else arm_state(*res)[0] != "RED"


def ended_words(here, n):
    """The tail of the failure of the arm a campaign ended at: the `n` plants it left unarmed."""
    return f" - the campaign ended here, {n} plant(s) not armed" if here and n else ""


def case_moved(failed, was, tests):
    """The first file of the tests a plant's last red failed in that moved since that red, or None (N-13): the case it
    failed in runs first only while it is the case that killed it - one edited since falls back to the whole scope."""
    return next((p for p in (failed or {}).get("tests") or [] if (was or {}).get(p) != (tests or {}).get(p)), None)


def narrowed(s, arm):
    """The scope as a plant with its own `cmd` runs it in its arm (DEC-8, census L-139): that command in place of the
    scope's whole run, its parse kept, read against the plant's `expected` - none given, no floor but `zero passed`
    (the scope's own count is the whole run's, never the narrower one's)."""
    return dict(s, cmd=arm["cmd"], expected=arm.get("expected", 0))


def plant_case(arm):
    """The one case a plant's arm runs - its `case` - or None: the whole scope."""
    return arm.get("case") if isinstance(arm, dict) else None


def case_listed(sr, case, copy, man, env, task, box):
    """None when `case` is one of the scope's cases - its `cases`, or what its `cases_cmd` lists in the planted
    copy - else why not: an arm on a case the scope does not list reads red on that reason alone, a red that
    proves nothing, so it is an error, never a red and never a skip."""
    cases = sr.spec.get("cases")
    if isinstance(cases, (list, dict)):
        found = [str(c) for c in cases]
    elif "cases_cmd" in sr.spec:
        found = [u[2] for u in units(sr, None, copy, man, env, task, box)]
        if sr.reasons or sr.skip:
            return f"cannot be checked: the scope's `cases_cmd` lists none ({'; '.join(sr.reasons) or sr.skip})"
    elif "case_cmd" in sr.spec:              # no list (census L-85, L-147): a path `{case}` names must be a file of the
        named = case_named(sr.spec, case, copy)              # planted copy; else the arm must grade one (`graded_none`)
        return None if not named or any(p.is_file() for p in named) else (
            f"`{case}` names no file of the planted copy ({', '.join(p.relative_to(Path(copy).resolve()).as_posix() for p in named)})")
    else:
        return "names a case of a scope that has none (no `cases`, no `cases_cmd`, no `case_cmd`)"
    return None if case in found else f"`{case}` is not one of the scope's cases ({', '.join(found[:8]) or 'none'})"


def case_named(s, case, root):
    """The paths under `root` that `case_cmd`'s `{case}` words name with `case` filled in (an `--opt=<file>` after its
    `=`), each a word with a `/` or a `.` (census L-85) - empty when none reads as a path."""
    root, out = Path(root).resolve(), []
    try:
        toks = shlex.split(str(s["case_cmd"]))
    except ValueError:
        return out
    for tok in toks:
        piece = (tok.split("=", 1)[-1] if tok.startswith("-") else tok).replace("{case}", case) if "{case}" in tok else ""
        if piece and not PLACEHOLDER_RE.search(piece) and ("/" in piece or "." in piece):
            full = Path(os.path.normpath(str(root / str(s.get("cwd", ".")) / piece)))
            if full == root or root in full.parents:
                out.append(full)
    return out


def graded_none(s, case, row):
    """A plant's `case` arm on a scope with a `case_cmd` and no list of cases that graded no case (census L-147): no
    list says the id is one of its cases, so an arm that counted nothing proves nothing - an ERROR, never a red."""
    return (case is not None and "case_cmd" in s and not isinstance(s.get("cases"), (list, dict)) and "cases_cmd" not in s
            and not (row.get("passed") or 0) + (row.get("failed") or 0))


def redarm_gate(man, name, root, box):
    """The scope a red arm may arm, or Refused - before any copy, any arm, any record (and before an `--eta`'s read)."""
    if name not in man["scopes"]:
        raise Refused(f"no scope {name!r} - `list` shows them")
    why = top_errors(man).get("scratch_keep")
    if why:
        raise Refused(f"NOT RUN ({why}) - every red arm's copy is made by it: nothing ran")
    bl = blocked(man)
    if name in bl:
        raise Refused(f"`{name}` is NOT RUN ({bl[name]}): nothing to red-arm - map the setting first")
    s = man["scopes"][name]
    if "placeholder" in s:
        raise Refused(f"`{name}` is a placeholder until {s['placeholder']}: nothing to red-arm")
    if owed_on(s, box):
        raise Refused(f"`{name}` runs on {s['box']} only (this box: {box}) - red-arm it there; owed on {s['box']}")
    stale =stale_plants(man, root, [name]).get(name)       # N-12: before any copy, any arm, any record
    if stale:
        raise Refused(f"`{name}`: " + "; ".join(f"plant `{i}` {w}" for i, w in stale.items()),
                      lines=stale_lines({name: stale}))
    return s


def redarm(man, name, root, task, jobs, box=None, logs=None, record=True, tracked_fn=None, tool=None,
           clean="auto", given=None, claim=False, all_plants=False, tier="smoke", show=True):
    """The red-arm campaign of one scope: a fresh scratch copy per arm - the clean copy must go GO (a red
    with no plant proves nothing), each declared plant, planted in its own copy, must go NO-GO; a timeout
    or a command that did not start is an error, never a red. The arms run side by side, up to `jobs`
    (`arm_workers`: a scope that must run alone, one at a time), the jobs shared out between them; their
    lines, logs and record in declared order. A plant's `case` runs that case alone. The clean arm is not run when
    the record of passes has the scope GO, whole, on these bytes on this box and adapter (`clean_proof`: a run of
    the real tree, any task's, or a red arm's clean arm; or, when every plant names a `case`, each of those cases GO
    on its own), or `given` ((task, ts): the claim's own green run, not yet read back) stands for it - never for a
    scope marked `outside` (M1-D9: its clean copy runs at every campaign, as `--with-clean`) - and only
    beside the copy record (`copy_proof`, M1-D8): a clean arm GO in a copy under this manifest entry and these copy
    rules on this box. With none, one clean copy runs whatever the mode, and its record (`copy`) spares every later
    campaign; a clean copy NO-GO ends the campaign NO-GO, its plants not counted. `clean`: "auto" - the record when
    one stands, else the clean arm (the sweep, the claim's plant check); "record" - the CLI's `--redarm <scope>`:
    the plants only, and with a copy record but no pass nothing runs, NO-GO naming why (`green_why`) and the run to
    make first; "fresh" - `--with-clean`: the clean arm and every plant whatever the record says. The tree itself is
    never written but for the campaign's log.
    Each plant on its own proof (census_green GM-3, M1-T65): a plant `plant_proofs` vouches for - RED at its newest
    arm, nothing it reaches, no test that can turn it green, its check and its `expected` moved since - is not armed,
    named on the proof it stands on; only the others are (all of them with `all_plants`, "fresh" or `outside`), and
    with none to arm no copy is made, no clean arm runs and nothing is recorded. A re-armed plant whose last red
    failed in some of the scope's cases runs the cheapest of them first, the whole scope in the same copy only when it
    stays GO (red needs one). A function plant that declares no `targets` is armed: the files its command changed in
    the copy are its reach, recorded (`recorded`, M1-D19), and one that changed none is an ERROR; one that declares
    them and writes a file they do not name is an ERROR. The record keeps, per plant RED on bytes that held still, its `reach`, and
    the scope's `tests`, `check`, `expected` and where each red failed (`failed_in`) - what the next reader compares."""
    box, root = box or this_box(), Path(root)
    logs = Path(logs) if logs else logs_of(man, root)
    s, keep = redarm_gate(man, name, root, box), tuple(man.get("scratch_keep") or ())
    plants = s.get("plants") or []
    if not plants:
        return result(f"redarm: 0 plants · scope {name} · box {box}",
                      nogo=f"`{name}` declares no plant - an unarmed scope (§8: a check ships red-armed)")
    ad, tree = adapter_of(man), None if s.get("paths") else tree_id(root, man, logs)
    visible = visible_files(root, man, logs)
    fp = fingerprint(man, name, root, visible, tool)       # the bytes, before
    suite = suite_hash(man, name, root, logs)
    vouch, why, now = plant_proofs(man, name, root, logs, box, tool, visible)
    all_plants = all_plants or clean == "fresh"
    if all_plants:
        vouch, why = {}, {a["id"]: "every plant (a fresh campaign)" for a in plants}
    armed = [a for a in plants if a["id"] not in vouch]
    need = {plant_case(a) for a in armed}                    # a plant with no `case` needs the whole scope's pass
    if not armed:                                            # every plant on its proof: no copy, no arm, no record
        logs.mkdir(parents=True, exist_ok=True)
        log = logs / f"{task}.{name}.redarm.log"
        refused = refuse_log(root, [log], tracked_fn, task)
        if refused:
            raise Refused(refused)
        lines = [f"{name} · plant {a['id']}" + (f" (case {plant_case(a)})" if plant_case(a) is not None else "")
                 + f" · vouched (red at {vouch[a['id']][0]} {vouch[a['id']][1]})" for a in plants]
        with LOCK, open(log, "a", encoding="utf-8") as fh:
            fh.write(f"==== {stamp()} {name} · every plant stands on its proof - no copy made, no arm run\n"
                     + "\n".join(lines) + "\n")
        return result(f"redarm: {len(plants)} plants · 0 red · {len(plants)} vouched · 0 green · 0 errors · scope {name} · "
                      f"0.00 s · 0 arm(s) at a time · box {box} · log {rel(log, root)}", lines=lines,
                      red=0, green=0, errors=0, clean="NOT NEEDED", workers=0, vouched=vouch, rearmed={})
    ekey, rkey = entry_key(s), copy_rules(keep)
    marked, clean = outside(s), "fresh" if outside(s) else clean    # a marked scope: its clean copy at every campaign
    copied = None if clean == "fresh" else copy_proof(name, logs, box, ekey, rkey)   # no copy passed yet: one runs
    proof = None if not copied else (tuple(given[:2]) + (None,) if given else clean_proof(
        name, logs, box, fp, suite, ad, tree, cases=None if None in need else need))
    if clean == "record" and copied and not proof:
        each = "" if None in need else " (or each case its plants name: " + ", ".join(
            f"python3 tools/pb/verify.py {name} --case {c} --task {task}" for c in sorted(need)) + ")"
        return result(f"redarm: {len(plants)} plants · 0 run · scope {name} · box {box}",
                      lines=[f"{name} · clean: no pass of the whole scope on these bytes on {box}"
                             + ("" if None in need else ", nor of every case its plants name")
                             + f" ({green_why(name, logs, box, fp, suite, ad, tree)}) - no arm run"],
                      nogo=f"no pass of `{name}` on these bytes to stand for the clean copy - make it first: "
                           f"python3 tools/pb/verify.py {name} --task {task}{each} (or --with-clean for a fresh campaign)")
    if include_error(root, s):
        return result(f"redarm: {len(plants)} plants · 0 run · scope {name} · box {box}",
                      lines=[f"{name} · copy: {include_error(root, s)} - no arm run"],
                      nogo=f"`{name}`'s copy cannot be made: {include_error(root, s)}")
    logs.mkdir(parents=True, exist_ok=True)
    log = logs / f"{task}.{name}.redarm.log"
    refused = refuse_log(root, [log], tracked_fn, task)
    if refused:
        raise Refused(refused)
    one = dict(man, scopes={name: s})
    env = arm_env(dict(os.environ, PB_TASK=task))           # planting, listing: no `PB_PLANT`, the caller's neither
    env[SRC_ENV] = src_root(root)                           # a plant's command and every arm's: the SOURCE tree, never the copy
    env.setdefault("PYTHONIOENCODING", "utf-8")
    t0 = time.monotonic()
    todo = [(i, arm) for i, arm in enumerate([None] + plants) if (arm is None and not proof)
            or (arm is not None and arm["id"] not in vouch)]
    texts = {}                                               # a re-armed plant's own log, read before it is joined
    wrote = {}                                               # M1-D19: {plant id: (files its command changed, its reach)}
    workers = arm_workers(s, jobs, len(todo))
    inner = max(1, int(jobs) // workers)                     # the run's jobs shared out between the arms
    share = arm_threads(jobs, workers, inner)                # a test process's BLAS / OpenMP pool: its arm's share (L-47)
    env.update(share)
    share = {**share, SRC_ENV: env[SRC_ENV]}                 # the arm's run_scopes is given the same source tree (L-42)
    part = lambda i: Path(f"{log}.arm{i}.part")              # noqa: E731 - each arm's own log, joined in order
    left = []                                                # what a removal could not delete
    swept = sweep_scratch(scratch_root(), left)              # the runner's own folders older than a day (Q8)
    tmp = Path(tempfile.mkdtemp(prefix=SCRATCH_PREFIX, dir=str(scratch_root())))
    include = tuple(s.get("scratch_include") or ()) + seed_files(s, root)

    def arm_run(i, arm):
        """One arm in its own copy -> (why it is an error, or None; its scope's row, or None), or None: never started,
        the campaign ended at an arm before it (`arm_stops`, N-12) - decided by that arm, so no later arm starts."""
        if halt or STOP.is_set():                            # the campaign ended, or the run was stopped: no arm starts
            return None
        label = "clean" if arm is None else f"plant {arm['id']}"
        with LOCK, open(part(i), "a", encoding="utf-8") as fh:
            fh.write(f"==== {stamp()} {name} · {label} · a fresh scratch copy of the tree\n")
        copy = tmp / f"arm{i}"
        live.start(label)
        try:
            res = arm_in(i, arm, label, copy)
        finally:
            live.end(label)
            remove_tree(copy, left)              # this arm's copy, its result in: the disk holds one per worker (L-60)
        with LOCK:
            if not halt and arm_stops(i, res):
                halt.append(i)
        return res

    def arm_in(i, arm, label, copy):
        scratch_copy(root, copy, include, keep)
        case, first = plant_case(arm), None
        if arm is not None:
            before = copy_marks(copy) if fn_plant(arm) else None
            err = plant(arm, root, copy, one, env, part(i))
            if err:
                return err, None
            if before is not None:
                written, err = fn_writes(arm, before, copy_marks(copy))
                if err:
                    return err, None
                if bare_plant(arm):                           # M1-D19: its reach, read on the tree as it stands now
                    wrote[arm["id"]] = (written, plant_reach(arm, root, recorded=written))
            if case is not None:
                err = case_listed(ScopeRun(name, s, 0, part(i)), case, copy, one, env, task, box)
                if err:
                    return f"its `case` {err}", None
            got = (now["failed"].get(arm["id"]) or {}) if case is None and not all_plants and "cmd" not in arm else {}
            moved = case_moved(got, now["was"].get(arm["id"]), now["tests"]) if got.get("cases") else None
            if moved:                                         # N-13: its killing case is not the one that killed it
                with LOCK, open(part(i), "a", encoding="utf-8") as fh:
                    fh.write(f"==== {stamp()} {name} · {label} · {moved} moved since its red: the whole scope\n")
            elif got.get("cases"):                            # the cheapest case its last red failed in, first (N-13)
                c = min(got["cases"], key=lambda c: (got.get("seconds") or {}).get(c, float("inf")))
                first = None if case_listed(ScopeRun(name, s, 0, part(i)), c, copy, one, env, task, box) else c
        spec = one if arm is None or "cmd" not in arm else dict(one, scopes={name: narrowed(s, arm)})
        run = lambda c: run_scopes(spec, [name], copy, task, inner, case=c, mode="redarm", box=box, logs=logs, env_add=share,  # noqa: E731
                                   log_for=lambda n: part(i), anchor=False, record=False,
                                   tracked_fn=lambda _r, _p: [], planted=arm is not None)["data"]["rows"][0]
        row = run(case or first)
        if first is not None and row["verdict"] == "GO":         # its red's case is green now: the whole scope
            with LOCK, open(part(i), "a", encoding="utf-8") as fh:
                fh.write(f"==== {stamp()} {name} · {label} · GO in {first}: the whole scope, same copy\n")
            row = run(None)
        if arm is not None and graded_none(s, case, row):        # census L-147: counted nothing, proves nothing
            return "its `case` arm graded no case (the scope lists none to check it against)", None
        if arm is not None:
            with contextlib.suppress(OSError):
                texts[i] = part(i).read_text(encoding="utf-8", errors="replace")
        return None, row

    done, halt = {}, []                                      # halt: [the arm the campaign ended at] (N-12)
    wave = campaign_seconds(logs, box, name, len(todo), workers)[1]     # before this campaign's own record
    live = Live(len(todo), {"clean" if a is None else f"plant {a['id']}": wave for _i, a in todo}, workers,
                path=logs / f"{task}.progress", head=f"redarm {name}: ", show=show).begin()   # one line: the campaign's
    try:
        with ThreadPoolExecutor(max_workers=workers) as pool:
            futs = {i: pool.submit(arm_run, i, arm) for i, arm in todo}
            done = {i: r for i, f in futs.items() if (r := f.result()) is not None}
    finally:
        live.finish()
        with LOCK, open(log, "a", encoding="utf-8") as fh:
            if proof:
                fh.write(f"==== {stamp()} {name} · clean: proven by {proof[0]} {proof[1]} (fingerprint {(fp or '?')[:12]})"
                         + (f" - its cases {', '.join(proof[2])}" if proof[2] else "")
                         + f" · a copy passed for {copied[0]} {copied[1]}\n")
            elif marked:
                fh.write(f"==== {stamp()} {name} · clean: {OUTSIDE_WHY} - its clean copy runs at every campaign\n")
            elif clean != "fresh" and not copied:
                fh.write(f"==== {stamp()} {name} · clean: no copy of the tree has passed this check under this manifest "
                         f"entry and these copy rules on {box} - one clean copy runs, and is recorded\n")
            for i, _arm in todo:                              # declared order, whatever order they ended in
                with contextlib.suppress(OSError):
                    fh.write(part(i).read_text(encoding="utf-8", errors="replace"))
                    part(i).unlink()
            remove_tree(tmp, left)                                # this campaign's own folder, whatever is in it
            if swept:
                fh.write(f"==== {stamp()} {name} · swept {len(swept)} scratch folder(s) older than a day in "
                         f"{scratch_root()}: " + ", ".join(f"{n} ({h} h)" for n, h in swept) + "\n")
            if left:
                fh.write(f"==== {stamp()} {name} · {left_line(left, cap=len(left))}\n")
    lines, fails, red, green, errors, arms, where = [], [], 0, 0, 0, {}, {}
    lines += [f"{name} · swept {len(swept)} scratch folder(s) older than a day: "
              + ", ".join(n for n, _h in swept)] * bool(swept) + [f"{name} · {left_line(left)}"] * bool(left)
    if proof:
        clean = "PROVEN"
        lines.append(f"{name} · clean: proven by {proof[0]} {proof[1]} (fingerprint {(fp or '?')[:12]})"
                     + (f" - its cases {', '.join(proof[2])}" if proof[2] else "")
                     + f" · a copy passed for {copied[0]} {copied[1]}")
    else:
        row = done[0][1]
        clean = "ERROR" if row.get("crashed") else row["verdict"]          # census L-69, L-86: proves nothing either way
        lines.append(f"{name} · clean · {clean}" + (f" ({OUTSIDE_WHY})" if marked else ""))
        if clean != "GO":
            fails.append(f"clean: {'; '.join(row['reasons'])} - " + ("an error, not a verdict" if clean == "ERROR" else
                         "red with no plant, so a red plant would prove nothing") + "; the plants are not counted"
                         + (" - the tree passes on these bytes, so the copy alone is red: a scope that reads a folder "
                            "the copy leaves out cannot pass in one (annex §A.7)"
                            if clean != "ERROR" and not marked and clean_proof(name, logs, box, fp, suite, ad, tree) else ""))
    ended = halt[0] if halt else None
    stop, never = (f"plant {plants[ended - 1]['id']}" if ended else None), [i for i, _a in todo if i not in done]
    for i, arm in enumerate(plants, 1):
        if clean not in ("GO", "PROVEN"):
            break
        label = f"plant {arm['id']}" + (f" (case {plant_case(arm)})" if plant_case(arm) is not None else "")
        if arm["id"] in vouch:
            arms[arm["id"]] = "VOUCHED"
            lines.append(f"{name} · {label} · vouched (red at {vouch[arm['id']][0]} {vouch[arm['id']][1]})")
            continue
        because = f" · re-armed: {why.get(arm['id'], '?')}"
        if i not in done:                                    # never started: the campaign ended at `stop` (N-12)
            arms[arm["id"]] = "NOT RUN"
            lines.append(f"{name} · {label} · not armed: the campaign ended at {stop}{because}")
            continue
        state, err = arm_state(*done[i])
        row = done[i][1]
        if err:
            errors += 1
            arms[arm["id"]] = "ERROR"
            lines.append(f"{name} · {label} · ERROR ({err}){because}")
            fails.append(f"{label}: {err} - an error, not a red" + ended_words(i == ended, len(never)))
            continue
        honest = state == "RED"
        arms[arm["id"]] = state
        if honest:
            red += 1
            where[arm["id"]] = arm_failed(texts.get(i, ""), name, s, one, root, now["tests"] or {})
            lines.append(f"{name} · {label} · RED (proven: {'; '.join(row['reasons'])[:120]}){because}"
                         + (f" · reach recorded, not declared: {', '.join(wrote[arm['id']][0][:3])}"
                            f"{' ...' if len(wrote[arm['id']][0]) > 3 else ''}" if arm["id"] in wrote else ""))
        else:
            green += 1
            lines.append(f"{name} · {label} · GREEN (unfailable){because}")
            fails.append(f"{label}: stayed GO - the scope cannot see this bug" + ended_words(i == ended, len(never)))
    secs = round(time.monotonic() - t0, 2)
    unarmed = sum(v == "NOT RUN" for v in arms.values())
    proven = red + len(vouch) if clean in ("GO", "PROVEN") else 0
    if record:
        vis1 = visible_files(root, man, logs)
        if fp is not None and (fingerprint(man, name, root, vis1, tool) != fp
                               or suite_hash(man, name, root, logs) != suite or (tree and tree_id(root, man, logs) != tree)
                               or scope_tests(man, name, root, vis1, logs) != now["tests"]):
            fp = None                          # the bytes moved under the campaign: its arms saw two trees, no proof
        reach = dict(now["reach"], **{i: w[1] for i, w in wrote.items()})   # a recorded reach: this arm's (M1-D19)
        kept = {} if fp is None else {i: reach[i] for i, v in arms.items() if v == "RED" and reach.get(i)
                                      and plant_reach(next(a for a in plants if a["id"] == i), root,
                                                      recorded=wrote[i][0] if i in wrote else None) == reach[i]}
        rec = {"ts": stamp(), "task": task, "mode": "redarm", "seconds": secs, "tree": tree or tree_id(root, man, logs),
               "verdict": "NO-GO" if fails or not proven else "GO", "box": box, "python": PYTHON, "arms_at_once": workers,
               "tier": tier, **({"claim": True} if claim else {}),
               "scopes": {name: {"plants": arms, "verdict": "NO-GO" if fails or not proven else "GO",
                                 "clean": clean, "fingerprint": fp, "suite": suite, **({"adapter": ad} if ad else {}),
                                 "reach": kept, **({"recorded": {i: wrote[i][0] for i in sorted(kept) if i in wrote}}
                                                   if any(i in wrote for i in kept) else {}),
                                 "tests": now["tests"], "check": now["check"], "expected": s.get("expected"),
                                 "failed_in": {i: f for i, f in where.items() if f and i in kept},
                                 **({"clean_cases": proof[2]} if proof and proof[2] else {}),
                                 **({"copy": {"entry": ekey, "rules": rkey, "case": None}}    # the clean arm ran, whole
                                    if not proof else {})}}}
        load, load_source = sample_load()                  # after `secs`: sampling never bills the campaign
        rec.update(load=load, load_source=load_source, cpus=os.cpu_count())
        normalise(rec, man)
        with LOCK, open(logs / "loop_times.jsonl", "a", encoding="utf-8") as fh:
            fh.write(json.dumps(rec, ensure_ascii=False) + "\n")
    counts = (f"redarm: {len(plants)} plants · {red} red · {len(vouch)} vouched · {green} green · {errors} errors · "
              + (f"{unarmed} not armed (ended at {stop}) · " if unarmed else "")
              + f"scope {name} · {secs:.2f} s · {workers} arm(s) at a time · box {box} · log {rel(log, root)}")
    return result(counts, failures=fails, lines=lines,
                  nogo=None if not fails and proven else ("zero plants red" if not fails else None),
                  red=red, green=green, errors=errors, clean=clean, workers=workers, vouched=vouch,
                  rearmed={i: why.get(i) for i in (a["id"] for a in armed)}, swept=swept, left=left,
                  unarmed=unarmed, ended=plants[ended - 1]["id"] if ended else None)


def sweep_plan(man, root, box, logs, tool=None):
    """The sweep's reading of each armed scope, in manifest order, nothing started: [{name, moved (re-armed), here (1:
    swept on this box), vouch, line, fail}] - `moved_sweep` runs the moved ones, `--redarm --moved --eta` estimates them."""
    bl, out, visible = blocked(man), [], None
    for name, s in man["scopes"].items():
        if not (isinstance(s, dict) and s.get("plants")):
            continue
        p = {"name": name, "moved": False, "here": 0, "vouch": {}, "line": None, "fail": None}
        out.append(p)
        if name in bl:
            p.update(line=f"{name} · NOT RUN ({bl[name]})",
                     fail=f"{name}: NOT RUN ({bl[name]}) - the sweep cannot vouch for a scope it cannot run")
        elif "placeholder" in s:
            p["line"] = f"{name} · SKIP (placeholder until {s['placeholder']})"
        elif owed_on(s, box):
            p["line"] = f"{name} · owed on {s['box']} (this box: {box}) - swept there, never NO-GO here"
        elif manual_of(s):
            p["line"] = (f"{name} · manual ({manual_of(s)}): run by name only, never swept - "
                         f"`verify.py --redarm {name}` arms it")
        else:
            if visible is None:
                visible = visible_files(root, man, logs)
                if visible is None:
                    raise Refused("the tree's files cannot be listed (a folder or .gitignore is unreadable) - no "
                                  "fingerprint, so the sweep cannot tell a moved scope: nothing ran")
            vouch, why, _now = plant_proofs(man, name, root, logs, box, tool, visible)
            p.update(here=1, vouch=vouch, moved=not (vouch and not why))
            if not p["moved"]:
                p["line"] = f"{name} · proven by {proof_words(vouch)} - not moved"
    return out


def moved_sweep(man, root, task, jobs, box=None, logs=None, tool=None):
    """--redarm --moved, the heavy tier's re-proof sweep (PLAYBOOK §A.2): every armed scope with a plant its proof no
    longer vouches for on this box (`plant_proofs`: no red yet, a file it reaches moved, a test it failed in, its check
    or its `expected`) is red-armed, one campaign each, re-arming those plants alone and writing its own record; the rest
    are named with the proof each plant stands on. GO only when every campaign is GO; nothing moved is GO, named; no
    armed scope at all is NO-GO."""
    box, root = box or this_box(), Path(root)
    logs = Path(logs) if logs else logs_of(man, root)
    if not any(isinstance(s, dict) and s.get("plants") for s in man["scopes"].values()):
        return result(f"moved: 0 of 0 armed scopes, plants RED 0, GREEN 0, ERROR 0 · box {box}",
                      nogo="no scope declares plants - nothing to sweep (§8: a check ships red-armed)")
    plan = sweep_plan(man, root, box, logs, tool)
    t0, lines, fails, n = time.monotonic(), [], [], {"moved": 0, "here": 0, "red": 0, "green": 0, "errors": 0}
    est = {p["name"]: campaign_eta(man, p["name"], root, jobs, box, logs, "auto")["secs"] or None
           for p in plan if p["moved"]}                       # each campaign at its last seconds on this box
    live = Live(len(est), est, 1, path=logs / f"{task}.progress", head="redarm --moved: ").begin()   # one line, the sweep's
    try:
        for p in plan:
            name = p["name"]
            n["here"] += p["here"]
            if not p["moved"]:
                lines.append(p["line"])
                fails += [p["fail"]] if p["fail"] else []
                continue
            n["moved"] += 1
            live.start(name)
            try:
                r = redarm(man, name, root, task, jobs, box=box, logs=logs, tool=tool, tier="complete", show=False)
            except Refused as exc:
                lines.append(f"{name} · refused ({exc})")
                fails.append(f"redarm {name}: {exc}")
                continue
            finally:
                live.end(name)
            lines += r["lines"] + [r["counts"]]
            for k in ("red", "green", "errors"):
                n[k] += r["data"].get(k, 0)
            fails += [f"redarm {name}: {x}" for x in (r["failures"] or ([r["nogo"]] if r["nogo"] else []))]
    finally:
        live.finish()
    if not n["moved"] and not fails:
        lines.append(f"nothing moved: every armed scope on this box stands on its proof ({n['here']})")
    counts = (f"moved: {n['moved']} of {n['here']} armed scopes, plants RED {n['red']}, GREEN {n['green']}, "
              f"ERROR {n['errors']} · {time.monotonic() - t0:.2f} s · box {box}")
    return result(counts, failures=fails, lines=lines, **n)


# --------------------------------------------------- the loop's flags: an oracle edit, a write off its type
def find_block(root, task):
    """{type, deliver, plan} of the task's block in a plan under milestones/ - the root's, or one or two folders
    below it (`PLAN_GLOBS`, census L-155) - or None. The type is the new
    word in the heading's bold tag, else the one its id carries (PLAYBOOK §0) - plan.py's reading."""
    try:
        if str(TOOL_DIR) not in sys.path:
            sys.path.insert(0, str(TOOL_DIR))
        import plan as pbplan                                    # the sibling annex module
    except Exception:                                             # pragma: no cover - plan.py always ships beside
        return None
    seen = set()
    for path in (p for pat in PLAN_GLOBS for p in sorted(Path(root).glob(pat))):
        if path in seen or any(part.startswith(".") for part in path.relative_to(root).parts):
            continue                                      # each plan once; a hidden folder is no project's plans
        seen.add(path)
        with contextlib.suppress(OSError, UnicodeDecodeError):
            if f"## {task} " not in path.read_text(encoding="utf-8"):
                continue
            p = pbplan.Plan(str(path))
            b = p.block(task)
            if b is None:
                continue
            tag = pbplan.TAG_RE.search(b.heading)
            words = [w for w in re.findall(r"[A-Z]+", tag.group(1)) if w in pbplan.TYPES] if tag else []
            typed = pbplan.id_type(b.id)
            return {"type": words[0] if words else (typed[0][0] if typed and typed[0] else None),
                    "deliver": b.field_text("Deliver") or "", "plan": rel(path, root)}
    return None


def changed_paths(root, rev, git=git_out):
    d, u = git(root, ["diff", "--name-only", "-z", rev, "--"]), git(root, ["ls-files", "-o", "--exclude-standard", "-z"])
    return None if d is None or u is None else sorted({p for p in (d + "\0" + u).split("\0") if p})


def manifest_changes(man, root, manifest, rev, git=git_out):
    """{scope: 'added' | 'changed'} against the manifest at `rev`, a note's wording aside; None when git
    cannot show that manifest."""
    old = git(root, ["show", f"{rev}:{rel(manifest, root)}"], 30)
    try:
        olds = (json.loads(old).get("scopes") or {}) if old is not None else None
    except (ValueError, AttributeError):
        olds = None
    return scope_changes(man, olds)


def scope_changes(man, olds):
    """{scope: 'added' | 'changed'} of the manifest in `man` against the scopes mapping `olds`, a note's
    wording aside; None when `olds` is no mapping."""
    if not isinstance(olds, dict):
        return None
    canon = lambda s: json.dumps({k: v for k, v in s.items() if not is_note(k)} if isinstance(s, dict) else s,  # noqa: E731
                                 sort_keys=True)
    return {n: ("added" if n not in olds else "changed") for n, s in man["scopes"].items()
            if n not in olds or not isinstance(olds[n], dict) or canon(s) != canon(olds[n])}


# ----------------------------------------- the task's own start: the tree as the task found it (PLAYBOOK §A.2)
# `start` records, once per task, every file the walk lists (size, mtime, content hash) and the manifest's text,
# under <logs_dir>/.baseline/ - per box, never committed (a `.gitignore` of `*` inside), held out of the
# anchor's subject as the logs folder is. The loop reads what THIS task changed against it, never HEAD: a
# commit between tasks - or none - no longer decides how much a check runs, and no repository is needed.
def baseline_dir(man, root):
    return logs_of(man, root) / ".baseline"


def read_baseline(path):
    """The baseline record at `path`, or None when it is absent or no record of ours."""
    try:
        rec = json.loads(Path(path).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None
    return rec if isinstance(rec, dict) and isinstance(rec.get("files"), dict) and rec.get("task") else None


def baselines(man, root):
    """Every baseline on this box, newest first: [(epoch, record)]."""
    bdir = baseline_dir(man, root)
    got = [(rec.get("epoch") or 0, rec) for rec in (read_baseline(p) for p in sorted(bdir.glob("*.json")))
           if rec is not None] if bdir.is_dir() else []
    return sorted(got, key=lambda t: -t[0])


def phase_floor(man, root, known=None):
    """The epoch of the start of the newest complete loop that closed a phase on this box (M1-D22): the newest
    `all` record on this box with verdict GO (a `kind: measure` run closes nothing), read by its task's start. None
    when no such loop is on record, or its own start is gone - a phase may still read every start then."""
    _p, recs, _f = read_records(man, root)
    box = this_box()
    for r in reversed(recs):
        if r.get("mode") == "all" and r.get("verdict") == "GO" and r.get("box") == box and r.get("kind") != "measure":
            return next((e for e, b in (known if known is not None else baselines(man, root)) if b["task"] == r["task"]), None)
    return None


def prunable(man, root):
    """[(epoch, record)]: the starts a new start may delete (M1-D22) - beyond the newest BASELINES_KEPT and not newer
    than the newest complete loop's own start. A start is kept while a phase may still read it: with no complete
    loop on record, every start is kept; an older V's phase is closed once a later loop is GO."""
    known = baselines(man, root)
    old = known[BASELINES_KEPT:]
    if not old:
        return []
    floor = phase_floor(man, root, known)
    return [] if floor is None else [(e, r) for e, r in old if e <= floor]


def snapshot(root, man, logs, prev=None):
    """{path: [size, mtime_ns, content hash]} of every file `walk_tree` lists, the logs folder and the anchor
    held out (every run rewrites them); `tree_extra` is the anchor's, not the task's. A file whose size and
    mtime match `prev`'s entry (the newest baseline's) keeps that hash - no re-read. None when the tree cannot
    be listed or a listed file cannot be read: a start that cannot name the tree certifies nothing."""
    try:
        held = held_out(root, man, logs)
        paths = [p for p in walk_tree(root) if not is_held(p, held)]
    except OSError:
        return None
    out = {}
    for p in paths:
        try:
            st = os.stat(Path(root) / p)
            old = (prev or {}).get(p)
            if old and old[0] == st.st_size and old[1] == st.st_mtime_ns:
                out[p] = list(old)
            else:
                out[p] = [st.st_size, st.st_mtime_ns, content_sha1((Path(root) / p).read_bytes())]
        except OSError:
            return None
    return out


def cmd_start(man, a, root, manifest):
    """`start --task <ID>`: write the task's baseline once; a second call for the same id keeps the first (an
    escalated or resumed task keeps its start) unless --fresh. One line: `baseline: <ID>, <n> files, <ts>`."""
    task = task_of(a)
    bdir = baseline_dir(man, root)
    target, kept = bdir / f"{task}.json", None
    first = read_baseline(target)
    if first is not None and not a.fresh:
        kept = first
    else:
        logs = logs_of(man, root)
        known = baselines(man, root)
        files = snapshot(root, man, logs, known[0][1]["files"] if known else None)
        if files is None:
            raise Refused("the tree's files cannot be listed or read (a folder, a .gitignore or a file is unreadable) "
                          "- a start that cannot name the tree certifies nothing")
        try:
            text = Path(manifest).read_text(encoding="utf-8")
        except OSError:
            text = ""
        kept = {"version": 1, "task": task, "ts": stamp(), "epoch": time.time(), "manifest": text, "files": files}
        bdir.mkdir(parents=True, exist_ok=True)
        (bdir / ".gitignore").write_text("*\n", encoding="utf-8")
        tmp = bdir / f"{task}.json.tmp"
        tmp.write_text(json.dumps(kept, ensure_ascii=False), encoding="utf-8")
        os.replace(tmp, target)
        for _epoch, old in prunable(man, root):
            with contextlib.suppress(OSError):
                (bdir / f"{old['task']}.json").unlink()
    line = f"baseline: {task}, {len(kept['files'])} files, {kept['ts']}"
    return result(f"start: {task} · {len(kept['files'])} files · {'kept' if kept is first and not a.fresh else 'written'}"
                  f" · box {this_box()}", lines=[line], baseline=line)


def cmd_anchor(man, root):
    """`anchor`: the coverage gate alone, read-only (census L-142, DEC-12): every covered path never checked or stale
    and every unclassified path, named, NO-GO on any; the skipped classes with their reasons. Nothing runs, no log or
    record opens, and the anchor file is read and never written - the same lines a `--changed` claim prints at its end."""
    off = anchor_off(man)
    if off:
        raise Refused(f"anchor: the coverage anchor is NOT RUN ({off}) - fix it first")
    apath = anchor_path(man, root)
    visible = visible_files(root, man, logs_of(man, root))
    if visible is None:
        raise Refused("the tree's files cannot be listed (a folder or .gitignore is unreadable) - the anchor cannot name its subject")
    st = anchor_status(man, root, anchor_read(apath), visible)
    counts, lines = anchor_lines(st)
    return result(counts, lines=lines, nogo=anchor_nogo(st), anchor=rel(apath, root))


def uncommitted_line(root, man=None, git=git_out):
    """One line counting the tree's uncommitted paths (census, M1-TI2 Q11): `git status` read-only (`git_out` is
    `git --no-optional-locks`), every untracked file counted, the runner's own bookkeeping (its logs folder and its
    anchor) left out as the tree id leaves it out. None where no repository answers - no line, no error."""
    if git(root, ["rev-parse", "--is-inside-work-tree"], 30) is None:
        return None
    spec = ["."]
    if man is not None:
        with contextlib.suppress(Refused):
            logs, ap = held_out(root, man, logs_of(man, root))
            spec += [f":(exclude){x.rstrip('/')}" for x in (logs, ap) if x]
    out = git(root, ["status", "--porcelain", "-z", "--untracked-files=all", "--"] + spec, 120)
    if out is None:
        return "uncommitted: not read (git status failed) - the tree's state is unknown"
    toks, n, new = out.split("\0"), 0, 0
    i = 0
    while i < len(toks):
        tok = toks[i]
        i += 1
        if len(tok) < 4:
            continue
        n += 1
        new += tok.startswith("??")
        if tok[0] in "RC":                      # a rename or a copy carries its source as the next field
            i += 1
    return (f"uncommitted: {n} path(s) not committed ({n - new} changed, {new} untracked)" if n
            else "uncommitted: 0 paths - the tree is committed")


def touched_of(now, old):
    """{added, modified, deleted}: the paths `now` adds to, changes in and drops from `old` (a start's files),
    by content hash - the task's own changes, as its claim record names them."""
    return {"added": sorted(p for p in now if p not in old),
            "modified": sorted(p for p in now if p in old and now[p][2] != old[p][2]),
            "deleted": sorted(p for p in old if p not in now)}


def touched_git(root, rev, git=git_out):
    """{added, modified, deleted} against the named commit (--base), untracked files as added; None when git
    cannot list them."""
    d, u = git(root, ["diff", "--name-status", "--no-renames", "-z", rev, "--"]), git(root, ["ls-files", "-o", "--exclude-standard", "-z"])
    if d is None or u is None:
        return None
    out, parts = {k: set() for k in TOUCH_KINDS}, d.split("\0")
    for st, p in zip(parts[0::2], parts[1::2]):
        if p:
            out[{"A": "added", "D": "deleted"}.get(st[:1], "modified")].add(p)
    out["added"] |= {p for p in u.split("\0") if p}
    return {k: sorted(v) for k, v in out.items()}


def loop_base(man, root, task, manifest, git=git_out, now=None):
    """What the loop reads this task's changes against: -> {changed, touched, mchanges, label, line}. The task's
    own start; else the newest start on this box, named; else none - every scope with plants re-armed once and no
    path flagged. `touched` is {added, modified, deleted} or None, `changed` their union, `mchanges` {scope:
    added|changed} or None, all against the baseline - never HEAD. `line` is the `base:` line for the counts'
    tail; the claim record keeps it, so a list read against another task's start says whose."""
    known = baselines(man, root)
    own = next((r for _e, r in known if r["task"] == task), None)
    base = own or (known[0][1] if known else None)
    if base is None:
        armed = {n: "added" for n, s in man["scopes"].items() if isinstance(s, dict) and s.get("plants")}
        return {"changed": None, "touched": None, "mchanges": armed, "label": "no start",
                "line": "base: none \u2014 every plant"}
    now = snapshot(root, man, logs_of(man, root)) if now is None else now
    touched = None if now is None else touched_of(now, base["files"])
    changed = None if touched is None else sorted(p for k in TOUCH_KINDS for p in touched[k])
    try:
        olds = json.loads(base.get("manifest") or "").get("scopes")
    except (ValueError, AttributeError):
        olds = None
    label = f"{base['task']}'s start"
    line = f"base: {label} {base['ts']}" + ("" if own else f" \u2014 no start for {task}")
    return {"changed": changed, "touched": touched, "mchanges": scope_changes(man, olds), "label": label, "line": line}


def command_paths(man):
    """The scripts the scopes' own commands run - the checks themselves; a file a command only reads (the
    plan a lint grades, the documents a gate scans) is its subject, not its check."""
    out = set()
    for s in man["scopes"].values():
        for cmd in commands(s):
            with contextlib.suppress(ValueError):
                out |= {t for t in shlex.split(cmd) if t.endswith(CODE_SUFFIXES) and not t.startswith("-")}
    return out


def names(text, token):
    """True when `text` names `token` whole - a word or a path, never a piece of a longer one."""
    return bool(token) and re.search(r"(?<![\w./-])" + re.escape(token) + r"(?![\w/-])", text) is not None


def graded_by(man):
    """A matcher: is this path one some runnable scope grades (a `paths` glob of a scope that is no placeholder and
    not NOT RUN)? The paths a check stands on or reads - product, whatever their suffix (census L-71)."""
    bl = blocked(man)
    rx = globs([g for n, s in (man.get("scopes") or {}).items() if n not in bl and "placeholder" not in s
                for g in s.get("paths") or ()])
    return (lambda p: rx is not None and rx.match(p) is not None)


def outside_type(typ, p, graded=None):
    """Why `p` is outside what a block of this type writes, or None. Under a CHECK or a PLAN a path counts as
    product when it is code or a tool by suffix or prefix, or when a scope grades it (`graded`) - a `.json` or an
    extensionless build file too - the milestone's own documents (under `milestones/`, PLAYBOOK §0) excepted."""
    code = (p.endswith(CODE_SUFFIXES) or p.startswith("tools/")
            or bool(graded and graded(p) and "/milestones/" not in "/" + p))
    if typ in ("CHECK", "PLAN") and code:
        return f"a {typ} block writes no product code and no tool (PLAYBOOK §0)"
    if typ == "MOVE" and not (PLAN_FILE_RE.search(p) or RULES_FILE_RE.search(p) or "/logs/" in "/" + p
                              or "/tasks/" in "/" + p):
        return "a MOVE block writes the plan, its archive and m<N>_rules.md only, byte for byte (PLAYBOOK §0)"
    return None


def loop_flags(block, changed, mchanges, man, manifest_rel, task, rev):
    """The loop's flags - lines, never a verdict (PLAYBOOK §0, §A.2): a changed test, case or manifest entry
    the block's `Deliver:` does not name (a block never edits its own check unless Deliver names it), and a
    changed path outside the block's type."""
    if block is None:
        return [f"flags: {task} is no block of a plan under milestones/ - no Deliver and no type to read them against"]
    if changed is None:
        return ["flags: no base to list the changed paths against (no start, or git could not list them) - no flag read"]
    deliver, lines = block["deliver"], []
    named = lambda p: names(deliver, p) or names(deliver, os.path.basename(p))  # noqa: E731
    checks, graded = command_paths(man), graded_by(man)
    for p in changed:
        oracle = p == manifest_rel or TEST_RE.search(p) or any(p == c or p.startswith(c + "/") for c in checks)
        if oracle and not named(p):
            lines.append(f"FLAG oracle: {p} changed since {rev} - a test, case or check {task}'s Deliver: does not name")
        why = outside_type(block["type"], p, graded)
        if why:
            lines.append(f"FLAG type: {p} changed since {rev} - {why}")
    for n, how in sorted((mchanges or {}).items()):
        if not names(deliver, n) and not named(manifest_rel):
            lines.append(f"FLAG oracle: scope `{n}` {how} in {manifest_rel} - {task}'s Deliver: names neither it nor the manifest")
    return lines


def loop_checks(man, root, task, jobs, box, manifest, base_sha=None, git=git_out, block=False, changed=False,
                mchanges=False, label=None, tool=None, proven=None, fresh=None, tier="changed"):
    """What the loop adds to its scopes (PLAYBOOK §8, §A.2): the plants of every scope added or changed
    since the base run, and must each go NO-GO - unless each plant's red-arm proof on this box, any task's, stands
    (`plant_proofs`, M1-T65: then the scope is not armed; else only its moved plants are; `proven` collects {scope:
    "<task> <ts> (<plants>)"} for the claim's record); a function plant with no `targets` arms once, its reach recorded (M1-D19); a campaign that does run is recorded like an explicit `--redarm` (agenda A-45: its proof is read
    by the next claim) and takes its clean copy from a pass on these bytes - the claim's own (`fresh`: {scope: (task,
    ts, fingerprint)}) or the record's; a scope the claim itself ran red (`fresh` {scope: None}) arms nothing: the
    claim is NO-GO already. The flags. The base is the task's own start (`loop_base`, which hands `changed`,
    `mchanges` and `label` in); a `--base` commit reads git; passing neither reads HEAD. -> (lines, failures)."""
    rev, lines, fails = base_sha or "HEAD", [], []
    label = label or rev[:12]
    manifest_rel = rel(manifest, root)
    block = find_block(root, task) if block is False else block
    changed = changed_paths(root, rev, git) if changed is False else changed
    mchanges = manifest_changes(man, root, manifest, rev, git) if mchanges is False else mchanges
    if mchanges is None:
        lines.append(f"plants: {manifest_rel} as of {label} cannot be read - the scopes added or changed are unknown")
    bl, logs, visible = blocked(man), logs_of(man, root), False
    for n, how in sorted((mchanges or {}).items()):
        s = man["scopes"][n]
        if n in bl or "placeholder" in s or owed_on(s, box):          # a NOT RUN scope is named on its own line
            continue
        if not s.get("plants"):
            lines.append(f"FLAG plants: scope `{n}` {how} since {label} and declares no plant - a check it "
                         f"cannot fail is not a check (§8)")
            continue
        if manual_of(s):                                 # run by name only: the loop names the call, arms nothing
            lines.append(f"{n} · manual ({manual_of(s)}): its plants are armed by name, never by the loop - "
                         f"python3 tools/pb/verify.py --redarm {n} --task {task}")
            continue
        visible = visible_files(root, man, logs) if visible is False else visible
        if n in (fresh or {}) and fresh[n] is None:
            lines.append(f"{n} · plants not armed: the claim's own run of it is NO-GO on these bytes")
            continue
        vouch, why, _now = plant_proofs(man, n, root, logs, box, tool, visible)
        if vouch and not why:
            lines.append(f"{n} · red-arm proven by {proof_words(vouch)} - not re-run")
            if proven is not None:
                proven[n] = proof_words(vouch)
            continue
        fp, mine = fingerprint(man, n, root, visible, tool), (fresh or {}).get(n)
        try:
            r = redarm(man, n, root, task, jobs, box=box, tool=tool, claim=True, tier=tier,
                       given=mine[:2] if mine and fp is not None and mine[2] == fp else None)
        except Refused as exc:
            lines.append(f"{n} · refused ({exc})")
            fails.append(f"redarm {n}: {exc}")
            continue
        lines += r["lines"] + [r["counts"]]
        fails += [f"redarm {n}: {x}" for x in (r["failures"] or ([r["nogo"]] if r["nogo"] else []))]
    return lines + loop_flags(block, changed, mchanges, man, manifest_rel, task, label), fails


def loop_bill(elapsed, before_s, hook_s):
    """The claim's two clocks, each second once: `seconds` the scopes alone, as every record has it;
    `loop_seconds` what the loop adds - its base read before the scopes, its plants and flags after them."""
    return {"seconds": elapsed, "loop_seconds": round(before_s + hook_s, 3)}


# ----------------------------------------------------------------------------------------------------- a run
def run_scopes(man, names, root, task, jobs, case=None, mode="scope", box=None, logs=None, log_for=None,
               anchor=True, gate=False, visible=None, not_run=(), why=None, hook=None, record=True,
               tracked_fn=None, extra=None, pick=None, reuse=False, tool=None, planted=False, env_add=None,
               eta=False, show=True):
    """Run these scopes: the plain ones in parallel (jobs), the exclusive ones alone after them, the smoke last
    on --all; one record appended; the anchor advanced by the green scopes; with `gate`, the anchor graded.
    `pick` ({"cases", "by_scope"}, --changed's): a scope whose cases are files runs the cases that moved.
    `reuse` (every call's but under `--force`; M1-T36, the lead: « tests shouldnt run twice, never »): a scope - or the
    `--case` asked - whose newest word on these bytes on this box and adapter is GO (`green_state`: its fingerprint,
    suite and `adapter_vars`, any task's, `rerun` or not; a scope with no `paths` on today's tree id too - DEC-5; the
    smoke on the tree id) is not run, named with whose pass it read, its counts that pass's, the anchor advanced as
    by a run; in a run of the whole scope each case already GO on these bytes (`case_greens`) is not run either. A
    known red is read the same way and never as a pass (M1-T66, N-15): a scope - or the case asked - whose newest word
    on these bytes is a red a run of the tree wrote (`known_red`; each such case of a whole run, `case_reds`) is not
    started, its line `NO-GO (still failing since <ts> by <task>, ...)`, counted failed (`red_counts`), named in the
    record's `still_failing` and in no `scopes` entry, so the red it reads stays the newest word. Neither is read for a
    scope marked `outside` (M1-D9), whose every call runs it, its line saying why. A
    recorded run writes each scope it ran whole (no `--case`, no case vouched by the anchor, none waived) its
    `fingerprint`, and each run its `case_fingerprint` with the cases it ran (`case_go`, `case_red`) - read before
    and after the run, None when the bytes moved under it. The hook gets {scope: (task, ts, fingerprint)} of the
    scopes this run had GO, whole, on unmoved bytes, and {scope: None} of those it ran red.
    `eta` (M1-T68): the same choice, then nothing started - no command (a `cases_cmd` scope's cases are those its last
    run on this box listed), no log, no record, no anchor move - and `eta_result`'s estimate in its place. `show` False:
    no live line, no progress file (a red arm's own run: its campaign draws the line)."""
    box, root = box or this_box(), Path(root)
    logs = Path(logs) if logs else logs_of(man, root)
    log_for = log_for or (lambda n: logs / f"{task}.{n}.log")
    if not eta:
        logs.mkdir(parents=True, exist_ok=True)
    bl, parts = blocked(man), top_errors(man)
    specs = [(n, man["scopes"][n], bl.get(n)) for n in names]         # (name, spec, why it is NOT RUN or None)
    if mode == "all" and (man.get("smoke") or "smoke" in parts):
        specs.append(("smoke", {"cmd": man["smoke"], "exclusive": True}, parts.get("smoke")))
    tree = tree_id(root, man, logs) if record else None
    green, known, fp0, su0, recs, ad = {}, {}, {}, {}, [], adapter_of(man)
    keyed = {n: None if s.get("paths") else tree for n, s, no in specs}      # a scope with no paths: its tree id too
    held = lambda s: mode in ("all", "changed") and manual_of(s)              # noqa: E731 - run by name only (DEC-8)
    if record and ad is not None:
        vis0 = visible_files(root, man, logs) if visible is None else visible
        fp0 = {n: fingerprint(man, n, root, vis0, tool) for n, s, no in specs if not no and n != "smoke"
               and "placeholder" not in s and not owed_on(s, box) and not held(s) and vis0 is not None
               and (s.get("paths") or tree)}
        su0 = {n: suite_hash(man, n, root, logs) for n in fp0}
    if reuse and tree:
        recs = green_recs(logs)
        for n in [n for n in fp0 if not outside(man["scopes"][n])]:         # a marked scope: no pass read (M1-D9)
            st = green_state(n, logs, box, fp0[n], su0[n], ad, case, keyed[n], recs=recs)
            if st and st[0] == "GO":
                green[n] = (f"{st[2]} by {st[1]}", st[3])
            elif kr := known_red(n, logs, box, fp0[n], su0[n], ad, case, keyed[n], recs):
                known[n] = (f"{kr[1]} by {kr[0]}", kr[2])              # a known red: read, never run (M1-T66)
        for r in recs if ad is not None and any(n == "smoke" for n, _s, no in specs if not no) else []:
            e = (r.get("scopes") or {}).get("smoke") if r.get("box") == box and r.get("tree") == tree else None
            if isinstance(e, dict) and e.get("verdict") in ("GO", "NO-GO") and (e.get("adapter") or {}) == ad:
                if e["verdict"] == "GO":                                  # the smoke: keyed on the whole tree
                    green["smoke"] = (f"{r.get('ts', '?')} by {r.get('task', '?')}", e)
                elif r.get("mode") != "redarm" and not e.get("crashed"):  # its known red, on the tree id too
                    known["smoke"] = (f"{r.get('ts', '?')} by {r.get('task', '?')}", e)
                break
    proofed = {n: fp0[n] for n in green if n in fp0}
    refused = None if eta else refuse_log(root, [log_for(n) for n, s, no in specs if not no and "placeholder" not in s
                                          and not owed_on(s, box) and not held(s) and n not in green and n not in known],
                                          tracked_fn, task)
    if refused:                                  # nothing opened, nothing spawned, no record: the run did not happen
        raise Refused(refused)
    load_start, _src = (None, None) if eta else sample_load()
    last = last_runs(logs, box) if eta else {}
    apath = anchor_path(man, root)
    use_anchor = (anchor and case is None and apath is not None and not anchor_off(man)
                  and any(s.get("paths") for n, s, no in specs if not no and (n not in green or n in proofed)))
    if (use_anchor or gate) and visible is None:
        visible = visible_files(root, man, logs)
        if visible is None and gate:
            raise Refused("the tree's files cannot be listed (a folder or .gitignore is unreadable) - the anchor cannot name its subject")
    snap = (anchor_snapshot(man, root, [n for n, _s, no in specs if not no and (n not in green or n in proofed)], visible)
            if use_anchor and visible is not None and not eta else {})
    env = arm_env(dict(os.environ, PB_TASK=task), planted)      # `planted`: a plant arm's run (census L-140)
    env[SRC_ENV] = src_root(root)                               # the tree under test (census L-42)
    env.update(env_add or {})                                   # a red-arm arm's share (L-47) and its SOURCE tree (L-42)
    env.setdefault("PYTHONIOENCODING", "utf-8")
    t0, runs, todo, frecs = time.monotonic(), [], [], None
    for name, s, no in specs:
        got_, floor = 0, None
        if not no and case is None and name != "smoke" and "expected" not in s:    # N-11: none typed - read, never typed
            frecs = (recs or green_recs(logs)) if frecs is None else frecs
            got_, floor = clean_floor(name, logs, box, frecs)
        sr = ScopeRun(name, s, 0 if no else 1 if case is not None or name == "smoke" else got_ if floor
                      else int(s.get("expected", 0)), log_for(name))
        sr.floor = floor
        runs.append(sr)
        if no:
            sr.notrun = no                                            # never run without the setting it holds
        elif name in green:                                           # already GO on these bytes: nothing runs
            sr.green, sr.proof = green[name], proofed.get(name, tree)
            sr.passed, sr.failed, sr.skipped = (int(green[name][1].get(k) or 0) for k in ("passed", "failed", "skipped"))
        elif name in known:                                           # a known red on these bytes: nothing runs
            sr.known, sr.proof = known[name], fp0.get(name, tree)
            sr.passed, sr.failed, sr.skipped = red_counts(known[name][1])
        elif "placeholder" in s:
            sr.skip = f"placeholder until {s['placeholder']}"
        elif owed_on(s, box):
            sr.owed = s["box"]
        elif held(s):
            sr.skip = f"manual: {manual_of(s)} - run by name only: verify.py {name} --task <ID>"
        elif cn := need_unmet(s, root):                               # it cannot start here: NOT RUN, its fix (N-20)
            sr.cannot = cn
        else:
            if eta and case is None and "cases_cmd" in s and not isinstance(s.get("cases"), (dict, list)):
                e = last.get(name) or {}                  # never its `cases_cmd`: the cases its last run here listed
                sr.listed = sorted(set(e.get("case_go") or {}) | set(e.get("case_red") or [])) or None
                us = ([(f"{name}[{c}]", s["case_cmd"], c) for c in sr.listed] if sr.listed
                      else [(f"{name} (its cases, listed when it runs)", None, None)])
            else:
                us = units(sr, case, root, man, env, task, box)
            if use_anchor and visible is not None and s.get("paths") and sr.listed and us:
                sr.booked = True                                               # hashed BEFORE any case runs
                sr.case_paths = case_paths(s, sr.listed, visible, held_out(root, man, logs), root)
                sr.suite = suite_hash(man, name, root, logs)
                sr.case_now = {c: sha1_of(root, f) for c, f in (sr.case_paths or {}).items()}
                if pick is not None:
                    bs = (pick.get("by_scope") or {}).get(name) or {}
                    us, sr.pick, sr.vouched_n = case_pick(us, sr.case_paths, sr.case_now, sr.suite,
                                                          (pick.get("cases") or {}).get(name) or {},
                                                          list(bs.get("never", [])) + list(bs.get("stale", []))
                                                          + list(bs.get("gone", [])))
                    sr.vouched = len(sr.listed) - len(us)
            if reuse and tree and case is None and fp0.get(name) and us and not outside(s):   # each case GO on these bytes
                got = case_greens(name, logs, box, fp0[name], su0[name], ad,
                                  [c for u in us if (c := unit_case(name, u[0], u[2])) is not None], keyed[name], recs)
                us = [u for u in us if unit_case(name, u[0], u[2]) not in got]
                for c, (t_, ts_, n_) in sorted(got.items()):
                    sr.reused[c] = f"{ts_} by {t_}"
                    sr.passed, sr.failed, sr.skipped = sr.passed + n_[0], sr.failed + n_[1], sr.skipped + n_[2]
                    sr.case_out[c], sr.unit_out[c] = (True, n_[0] + n_[1]), (True, list(n_))
                bad = case_reds(name, logs, box, fp0[name], su0[name], ad,                # each case red on these
                                [c for u in us if (c := unit_case(name, u[0], u[2])) is not None], keyed[name], recs)
                us = [u for u in us if unit_case(name, u[0], u[2]) not in bad]           # bytes: read, not run
                for c, (t_, ts_) in sorted(bad.items()):
                    sr.still[c] = f"{ts_} by {t_}"
                    sr.failed += 1
                    sr.reasons.append(f"{c}: still failing since {ts_} by {t_} - not re-run")
                    sr.case_out[c], sr.unit_out[c] = (False, 1), (False, [0, 1, 0])
            todo += [(sr,) + u for u in us]

    est = unit_estimates(logs, box, todo)               # read before the pool starts: the scheduler's read bills no unit
    if eta:                                              # nothing started: the estimate, from this box's records
        return eta_result(man, root, task, jobs, box, logs, mode, runs, todo, est, hook, not_run)
    live = Live(len(todo), est, jobs, path=logs / f"{task}.progress", show=show and (ARM_LINES or mode != "redarm"))
    live.begin()

    def one(u):
        sr, label, cmd, value = u
        if STOP.is_set():                                    # no command starts after a stop (census L-41, L-45)
            return
        with LOCK:
            sr.started = sr.started or time.time()
        live.start(label)
        run_unit(sr, label, cmd, value, root, man, env, task, box)
        live.end(label)
        with LOCK:
            sr.ended = time.time()

    try:
        with ThreadPoolExecutor(max_workers=max(1, jobs)) as pool:
            list(pool.map(one, schedule_order([u for u in todo if not u[0].spec.get("exclusive")], est)))
        for u in [u for u in todo if u[0].spec.get("exclusive")]:        # alone, after the rest, in declared order
            one(u)
    finally:
        live.finish()                                      # the line cleared: the run's last lines stand alone
    elapsed = round(time.monotonic() - t0, 3)          # taken before the end sample: sampling never bills the run
    load, load_source = sample_load()
    ran = [sr for sr in runs if sr.ran()]
    kept = [sr for sr in runs if sr.green]                 # not re-run: counted as the run they were, named in the record
    still = [sr for sr in runs if sr.known]                # a known red: counted failed, named, in no `scopes` entry
    stamped = [sr for sr in ran if sr.name in fp0 and not sr.crashed]   # write a key: whole, per case; a crash, none
    whole = [sr for sr in stamped if case is None and not sr.vouched and not sr.waived]
    if stamped:                                            # the bytes after: a run whose bytes moved vouches for none
        vis1 = visible_files(root, man, logs)
        tree1 = tree_id(root, man, logs) if any(keyed[sr.name] for sr in stamped) else None
        for sr in stamped:
            after = fingerprint(man, sr.name, root, vis1, tool) if vis1 is not None else None
            sr.fp = (fp0[sr.name] if after is not None and after == fp0[sr.name] and (keyed[sr.name] is None
                     or tree1 == keyed[sr.name]) and suite_hash(man, sr.name, root, logs) == su0[sr.name] else None)
    reds = [sr for sr in ran if sr.red()]
    rec = {"ts": stamp(), "task": task, "mode": mode, "seconds": elapsed, "verdict": None, "tree": tree, "box": box,
           "python": PYTHON, "os": OS_NAME, "load_start": load_start, "load": load,
           "load_source": load_source, "cpus": os.cpu_count(), "cases": sum(sr.passed + sr.failed for sr in ran),
           "tier": TIERS.get(mode, "smoke")}
    rec.update({k: v for k, v in (extra or {}).items() if v is not None})
    if case is not None:
        rec["case"] = case
    if kept:
        rec["not_rerun"] = {sr.name: sr.green[0] for sr in kept}
    if still:
        rec["still_failing"] = {sr.name: sr.known[0] for sr in still}
    moved = anchor_advance(man, root, {sr.name for sr in ran if not sr.red() and sr.name != "smoke"} | set(proofed),
                           {sr.name for sr in reds + still if sr.name != "smoke"}, snap, rec, apath, visible) if snap else 0
    booked = [sr for sr in ran if sr.booked]
    moved += cases_advance(apath, booked, rec) if booked else 0
    unrun = [sr for sr in runs if sr.notrun]
    lines = manifest_lines(man) + [f"why {n}: {w}" for n, w in (why or {}).items()]
    lines += [f"{sr.name} {sr.pick}" for sr in runs if sr.pick]
    w = max([len(sr.name) for sr in runs] + [len(n) for n, _g in not_run] + [8]) + 2
    lines += [sr.line(w, box) for sr in runs] + [f"{n:<{w}}NOT RUN ({g})" for n, g in not_run]
    failures = [f"{sr.name}: {'; '.join(sr.red())} · log {rel(sr.log, root)}" for sr in reds]
    failures += [f"{sr.name}: still failing since {sr.known[0]} - not re-run (a file it stands on changed, or `--force`, "
                 f"runs it) · log {rel(sr.log, root)}" for sr in still]
    if mode in ("all", "changed"):              # a scoped run is judged on the scopes it ran; the loop is not complete
        failures += [f"{sr.name}: NOT RUN ({sr.notrun}) - " + ("the complete loop is not complete" if mode == "all"
                                                                else "the gate cannot vouch for a scope it cannot run")
                     for sr in unrun]
    if hook:
        th = time.monotonic()
        hook_lines, hook_fails = hook({**{sr.name: None for sr in ran + still if sr.red() or sr.known},  # red: no campaign
                                       **{sr.name: (task, rec["ts"], sr.fp) for sr in whole if sr.fp and not sr.red()}})
        lines += hook_lines
        failures += hook_fails
        rec.update(loop_bill(elapsed, rec.get("loop_seconds") or 0.0, time.monotonic() - th))
    tail = []
    if snap or gate:
        with contextlib.suppress(Refused, OSError):
            st = anchor_status(man, root, anchor_read(apath), visible or [], box)
            counts_a, alines = anchor_lines(st)
            tail.append(f"anchor: {moved} path×scope entries moved by this run" if snap else "anchor: this run moved nothing")
            tail.append(counts_a)
            if gate:
                tail += alines
                why_not = anchor_nogo(st)
                if why_not:
                    failures.append(f"anchor: {why_not}")
    passed, failed, skipped = (sum(getattr(sr, k) for sr in ran + kept + still) for k in ("passed", "failed", "skipped"))
    waived = [f"waived: {sr.name} · {x}" for sr in ran + kept for x in sr.waived]   # named, never a pass (M1-D6)
    lines += waived
    unable, notrun = [sr for sr in runs if sr.cannot], not_run_end(runs, failures, passed, box)
    if passed == 0 and not failures and not notrun:
        failures.append("zero passed in total" + (" - every scope named is NOT RUN, each named above"
                                                  if unrun and not ran else ""))
    rec["verdict"] = "NO-GO" if failures else "NOT RUN" if notrun else "GO"
    rec["scopes"] = {sr.name: sr.record() for sr in runs if not sr.green and not sr.known}
    for sr in stamped:                                     # the record of passes: what each run stood on (M1-T36)
        ent = rec["scopes"][sr.name]
        if sr in whole:
            ent.update(fingerprint=sr.fp, suite=su0[sr.name])
        if sr.unit_out:
            ent.update(case_fingerprint=sr.fp, suite=su0[sr.name],
                       case_go={c: n for c, (ok, n) in sorted(sr.unit_out.items()) if ok},
                       case_red=sorted(c for c, (ok, _n) in sr.unit_out.items() if not ok))
        if ad:
            ent["adapter"] = ad
    if ad and isinstance(rec["scopes"].get("smoke"), dict):
        rec["scopes"]["smoke"]["adapter"] = ad
    rec["scopes"].update({n: {"verdict": "NOT RUN", "reason": g} for n, g in not_run})
    normalise(rec, man)                                    # after the loop's bill: its seconds normalised too
    if record:
        with LOCK, open(logs / "loop_times.jsonl", "a", encoding="utf-8") as fh:   # append-only: one line
            fh.write(json.dumps(rec, ensure_ascii=False) + "\n")
    lines.append(f"logs: {rel(logs, root)}/{task}.<scope>.log · record: loop_times.jsonl · tree {tree}")
    if mode in ("claim", "changed", "all"):                # every claim and every complete loop says what is uncommitted
        dirty = uncommitted_line(root, man)
        tail += [dirty] if dirty else []
    lines += tail
    partial = f" · PARTIAL, not the loop (--case {case})" if case is not None else ""
    n_go = sum(1 for sr in ran if not sr.red()) + len(kept)
    counts = (f"verify: {passed} passed, {failed} failed, {skipped} skipped{f', {len(waived)} waived' if waived else ''} · "
              f"{n_go}/{len(ran) + len(kept) + len(still)} scopes GO · "
              f"{sum(1 for sr in runs if sr.skip)} skipped · {sum(1 for sr in runs if sr.owed)} owed · "
              f"{f'{len(kept)} not re-run · ' if kept else ''}{f'{len(still)} still failing · ' if still else ''}"
              f"{len(unrun) + len(unable)} NOT RUN · {len(not_run)} not impacted · {elapsed:.2f} s"
              + (f" + loop {rec['loop_seconds']:.2f} s" if is_num(rec.get("loop_seconds")) else "") + f" · mode {mode}{partial} · "
              f"jobs {jobs} · box {box} · "
              f"python {PYTHON} · load {load_start}->{load if load is not None else load_source}")
    rows = [dict(sr.record(), scope=sr.name, reasons=sr.red(), log=str(sr.log), started=sr.started, ended=sr.ended,
                 crashed=sr.crashed) for sr in runs]
    return result(counts, failures=failures, lines=lines, nogo=notrun, notrun=bool(notrun), rows=rows, record=rec)


def not_run_end(runs, failures, passed, box):
    """The run's `=== NOT RUN: <why> ===` ending (exit 1) - never GO, never NO-GO - or None (M1-T37h). Nothing red, and
    a scope could not start here (`needs` unmet, N-20: the claim does not pass for it, each named with its fix), or
    every scope of the run is owed to another box (census L-21: not `zero passed in total` under lines that say
    "never NO-GO"). Any red wins: NO-GO. Zero passes otherwise stays NO-GO (`zero passed in total`)."""
    if failures:
        return None
    unable = [sr for sr in runs if sr.cannot]
    if unable:
        return "; ".join(f"{sr.name} ({sr.cannot[0]}) - fix: {sr.cannot[1]}" for sr in unable)
    if passed == 0 and runs and all(sr.owed for sr in runs):
        return (f"owed on {', '.join(sorted({sr.owed for sr in runs}))} (this box: {box}) - run it there; "
                "not run here, never green")
    return None


# ------------------------------------- --eta (M1-T68, N-19, DEC-10): what a call would run and how long, nothing started
def eta_words(secs, unknown):
    """`~m:ss`, `~m:ss + <n> first run`, or `first run`: a unit this box has no record of is named, never guessed."""
    if unknown and not secs:
        return "first run"
    return f"~{clock_text(secs or 0)}" + (f" + {unknown} first run" if unknown else "")


def pool_seconds(vals, jobs):
    """The shared pool's end at `jobs` workers: max(the longest unit, the work over the workers) - schedule_order's bound."""
    return max(max(vals), sum(vals) / min(max(1, jobs), len(vals))) if vals else 0.0


def eta_line(n_run, n_read, secs, unknown, box, mode, jobs):
    return (f"eta: {n_run} unit(s) to run, {n_read} read and not run, {eta_words(secs, unknown)} on {box} · mode {mode} · "
            f"jobs {jobs} · nothing started")


def eta_result(man, root, task, jobs, box, logs, mode, runs, todo, est, hook, not_run):
    """`run_scopes(eta=True)`'s end: one line per scope - the units it would run, each at its last recorded seconds on
    this box, and those it would read and not run (a pass or a known red on these bytes, a case GO or red on them, a
    case the anchor vouches for) - then the plants the loop would arm after the scopes (`hook.mchanges`), and the counts
    line. A unit read and not run is never in the estimate. GO; NO-GO only where the call itself would refuse a scope."""
    w = max([len(sr.name) for sr in runs] + [len(n) for n, _g in not_run] + [8]) + 2
    lines, fails, n_run, n_read, unknown, shared, alone = [], [], 0, 0, 0, [], 0.0
    for sr in runs:
        mine = [u for u in todo if u[0] is sr]
        if sr.green or sr.known:
            n_read += 1
            lines.append(f"{sr.name:<{w}}read, not run: " + (f"GO on these bytes at {sr.green[0]}" if sr.green
                                                             else f"still failing on these bytes since {sr.known[0]}"))
            continue
        if not sr.ran():
            lines.append(sr.line(w, box))
            continue
        ks = [est.get(u[1]) for u in mine]
        got = [x for x in ks if x is not None]
        unknown += len(ks) - len(got)
        if sr.spec.get("exclusive"):
            alone += sum(got)
        else:
            shared += got
        read = {"GO on these bytes": len(sr.reused), "still failing": len(sr.still), "vouched by the anchor": sr.vouched}
        n_run, n_read = n_run + len(mine), n_read + sum(read.values())
        lines.append(f"{sr.name:<{w}}{len(mine)} unit(s) to run ({eta_words(sum(got), len(ks) - len(got))})"
                     + (" · " + str(sum(read.values())) + " read and not run ("
                        + ", ".join(f"{k} {v}" for k, v in read.items() if v) + ")" if any(read.values()) else "")
                     + (" · its cases as its last run on this box listed them" if "cases_cmd" in sr.spec and sr.listed
                        else " · its cases are listed when it runs: one unit, its last whole run here"
                        if any(u[2] is None and u[1] != sr.name and "[" not in u[1] for u in mine) else "")
                     + (f" · would end NO-GO: {'; '.join(sr.reasons)}" if sr.reasons else ""))
        fails += [f"{sr.name}: {r}" for r in sr.reasons if not mine]
    lines += [f"{n:<{w}}not run ({g})" for n, g in not_run]
    secs = pool_seconds(shared, jobs) + alone
    mch = getattr(hook, "mchanges", None)
    if mch is not None:                                  # the loop's plants, armed after the scopes
        p = eta_plants(man, root, jobs, box, logs, mch(), {sr.name for sr in runs if sr.green or sr.ran()})
        lines += p["lines"]
        n_run, n_read, secs, unknown = n_run + p["run"], n_read + p["read"], secs + p["secs"], unknown + p["unknown"]
    return result(eta_line(n_run, n_read, secs, unknown, box, mode, jobs), failures=fails, lines=lines,
                  eta={"run": n_run, "read": n_read, "seconds": round(secs, 3), "unknown": unknown})


def campaign_eta(man, name, root, jobs, box, logs, clean, given=False, all_plants=False):
    """What `redarm` would arm, read the way it reads it, nothing started: {line, run, read, secs, unknown, wave, nogo}.
    `run`: the arms (the clean copy where nothing stands for it, each plant its proof does not vouch for); `read`: the
    plants vouched; `secs` from this box's last campaign of the scope (`campaign_seconds`)."""
    s, logs = man["scopes"][name], Path(logs)
    plants = [a for a in s.get("plants") or [] if isinstance(a, dict)]
    out = {"run": 0, "read": 0, "secs": 0.0, "unknown": 0, "wave": None, "nogo": None}
    if not plants:
        return dict(out, line=f"{name} · no plant", nogo=f"`{name}` declares no plant - an unarmed scope (§8)")
    vouch, _why, _now = plant_proofs(man, name, root, logs, box)
    if all_plants or clean == "fresh":
        vouch = {}
    armed = [a for a in plants if a["id"] not in vouch]
    out["read"] = len(vouch)
    if not armed:
        return dict(out, line=f"{name} · 0 arm(s) to run · {len(vouch)} plant(s) read and not run (each vouched by its red)")
    clean = "fresh" if outside(s) else clean
    copied = None if clean == "fresh" else copy_proof(name, logs, box, entry_key(s), copy_rules(tuple(man.get("scratch_keep") or ())))
    need = {plant_case(a) for a in armed}
    proof = bool(copied) and (given or bool(clean_proof(
        name, logs, box, fingerprint(man, name, root, visible_files(root, man, logs)), suite_hash(man, name, root, logs),
        adapter_of(man), None if s.get("paths") else tree_id(root, man, logs), cases=None if None in need else need)))
    if clean == "record" and copied and not proof:
        return dict(out, line=f"{name} · 0 arm(s) to run: no pass of the scope on these bytes stands for the clean copy",
                    nogo=f"no pass of `{name}` on these bytes to stand for the clean copy - run it first: "
                         f"{PROG} {name} --task <ID> (or --with-clean)")
    n = len(armed) + (0 if proof else 1)
    workers = arm_workers(s, jobs, n)
    secs, wave = campaign_seconds(logs, box, name, n, workers)
    return dict(out, run=n, secs=secs or 0.0, unknown=0 if secs is not None else n, wave=wave,
                line=f"{name} · {n} arm(s) to run ({'' if proof else 'the clean copy + '}{len(armed)} plant(s), {workers} at "
                     f"a time, {eta_words(secs, 0 if secs is not None else n)})"
                     + (f" · {len(vouch)} plant(s) read and not run (vouched)" if vouch else ""))


def eta_plants(man, root, jobs, box, logs, mchanges, given):
    """The loop's plant check after its scopes (`loop_checks`), estimated: each scope added or changed since the base that
    it would red-arm, its clean copy spared where the run itself passes it (`given`)."""
    bl, out = blocked(man), {"lines": [], "run": 0, "read": 0, "secs": 0.0, "unknown": 0}
    for name in sorted(mchanges or {}):
        s = man["scopes"].get(name)
        if (not isinstance(s, dict) or name in bl or "placeholder" in s or owed_on(s, box) or not s.get("plants")
                or manual_of(s)):
            continue
        c = campaign_eta(man, name, root, jobs, box, logs, "auto", given=name in given)
        out["lines"].append("plants: " + c["line"])
        for k in ("run", "read", "secs", "unknown"):
            out[k] += c[k]
    return out


def redarm_eta(man, a, root, task, jobs, box=None):
    """`--redarm <scope> --eta` and `--redarm --moved --eta`: the campaigns, nothing started, refused as the run refuses."""
    box, logs = box or this_box(), logs_of(man, root)
    if a.moved:
        plan = sweep_plan(man, root, box, logs)
        lines, fails, n = [], [], {"run": 0, "read": 0, "secs": 0.0, "unknown": 0}
        for p in plan:
            if not p["moved"]:
                lines.append(p["line"])
                fails += [p["fail"]] if p["fail"] else []
                n["read"] += len(p["vouch"])
                continue
            c = campaign_eta(man, p["name"], root, jobs, box, logs, "auto")
            lines.append(c["line"])
            for k in n:
                n[k] += c[k]
        return result(eta_line(n["run"], n["read"], n["secs"], n["unknown"], box, "redarm --moved", jobs),
                      failures=fails, lines=lines, eta=dict(n, seconds=round(n["secs"], 3)))
    redarm_gate(man, a.redarm, root, box)
    c = campaign_eta(man, a.redarm, root, jobs, box, logs, "fresh" if a.with_clean else "record")
    return result(eta_line(c["run"], c["read"], c["secs"], c["unknown"], box, "redarm", jobs), lines=[c["line"]],
                  nogo=c["nogo"], eta={"run": c["run"], "read": c["read"], "seconds": round(c["secs"], 3),
                                       "unknown": c["unknown"]})


def task_of(a):
    task = a.task or os.environ.get("PB_TASK")
    if not task:
        raise Refused("no --task: every run names its task, so its logs are its own (`--task <ID>`, or $PB_TASK)")
    if not TASK_RE.match(task):
        raise Refused(f"--task `{task}` is not an id ([A-Za-z0-9_.-]) - it names a file")
    return task


def changed_run(man, root, task, jobs, base=None, box=None, git=git_out, visible=None, hook=None, extra=None, eta=False):
    """--changed: every scope a changed path touches, chosen from the coverage anchor; then the gate - a path
    no scope has checked, or no scope covers, is NO-GO. `extra`: the loop's record fields (`loop_hook`)."""
    box, root, bl = box or this_box(), Path(root), blocked(man)
    off = anchor_off(man)
    if off:
        raise Refused(f"--changed: the coverage anchor is NOT RUN ({off}) - fix it, or run --all")
    if not any(s.get("paths") for n, s in man["scopes"].items() if n not in bl and "placeholder" not in s):
        raise Refused("--changed: no scope declares `paths`, so there is no coverage anchor to read - declare each "
                      "scope's paths and skip classes (docs/agent/testing.md), seed the anchor with one --all, "
                      "or run --all")
    logs = logs_of(man, root)
    visible = visible_files(root, man, logs) if visible is None else visible
    if visible is None:
        raise Refused("the tree's files cannot be listed (a folder or .gitignore is unreadable) - --changed cannot name its subject, so it certifies nothing")
    sha = resolve_base(root, base, git) if base is not None else None
    moved = moved_since(root, sha, git) if sha else set()
    anchor = anchor_read(anchor_path(man, root))
    st = anchor_status(man, root, anchor, visible, box)
    chosen, why, not_run = suite_chosen(man, root, logs, anchor.get("cases") or {}, *choose(man, st, moved, box, base))
    if not [n for n in chosen if n in bl or ("placeholder" not in man["scopes"][n] and not owed_on(man["scopes"][n], box)
                                            and not manual_of(man["scopes"][n]))]:
        if eta:
            return result(eta_line(0, 0, 0.0, 0, box, "changed", jobs), lines=[f"{n}  not run ({g})" for n, g in not_run])
        return result(f"verify: 0 passed, 0 failed, 0 skipped · 0 scopes chosen · {len(not_run)} not impacted · "
                      f"mode changed · box {box}",
                      lines=[f"{n}  NOT RUN ({g})" for n, g in not_run],
                      nogo="nothing changed since every scope's last GO: no scope to run, zero cases - the anchor "
                           "already vouches for this tree (a loop on it is waste)")
    return run_scopes(man, chosen, root, task, jobs, mode="changed", box=box, gate=True, visible=visible,
                      not_run=not_run, why=why, hook=hook, extra={"base": sha} if extra is None else extra,
                      pick={"cases": anchor.get("cases") or {}, "by_scope": st["by_scope"]}, reuse=True, eta=eta)


def loop_hook(man, root, task, jobs, manifest, sha=None, tier="changed"):
    """-> (hook, counts tail, record fields): the loop's hook for --changed and --all. The task's own changes are
    read against its start BEFORE the scopes run (a scope's own writes are not the task's); --base <commit> reads
    git. The fields: `base` (the line's text - whose start, or the commit), `touched` (the task's own files,
    added / modified / deleted), `loop_seconds` so far (this read; `run_scopes` adds the hook's) and `proven`
    (each scope the red-arm proof spared, filled by the hook before the record is written)."""
    t0, proven = time.monotonic(), {}
    if sha:
        hook = lambda fresh=None: loop_checks(man, root, task, jobs, this_box(), manifest, sha,  # noqa: E731
                                              proven=proven, fresh=fresh, tier=tier)
        line, touched = f"base: commit {sha[:12]}", touched_git(root, sha)
        hook.mchanges = lambda: manifest_changes(man, root, manifest, sha)      # what --eta reads (M1-T68)
    else:
        lb = loop_base(man, root, task, manifest)
        hook = lambda fresh=None: loop_checks(man, root, task, jobs, this_box(), manifest,  # noqa: E731
                                              changed=lb["changed"], mchanges=lb["mchanges"], label=lb["label"],
                                              proven=proven, fresh=fresh, tier=tier)
        line, touched = lb["line"], lb["touched"]
        hook.mchanges = lambda: lb["mchanges"]
    fields = {"base": line[len("base: "):], "touched": touched, "loop_seconds": round(time.monotonic() - t0, 3),
              "proven": proven}
    return hook, " \u00b7 " + line, fields


# ------------------------------------------- the two tiers (M1-T55, DEC-1): a task's smoke claim, the V's complete loop
def touched_paths(touched):
    return sorted({p for k in TOUCH_KINDS for p in (touched or {}).get(k) or ()})


def claim_left(man, touched, named):
    """{scope: n}: the scopes a regular task's own paths reach that its claim did not name - a scope whose `paths`
    match one, or one with no `paths` (keyed on the whole tree) - left to the phase-closing V's complete loop (N-14)."""
    ps = touched_paths(touched)
    covered, _sk, _loose = coverage(man, ps)
    bl, out = blocked(man), {}
    for n, s in man["scopes"].items():
        if n in named or n in bl or "placeholder" in s:
            continue
        k = len(ps) if not s.get("paths") else sum(1 for p in ps if n in covered.get(p, ()))
        if k:
            out[n] = k
    return out


def phase_starts(man, root, first, task):
    """The phase a V closes, read from the tasks' own starts (`verify.py start`, which `plan.py show` runs) - never
    from what each task chose to run: every start on this box from `first`'s on, in time order, up to the V's own
    (`task`'s: the phase's end; none yet: the tree now). Each task's files are what moved between its start and the
    next one. -> {"tasks": [(task, ts, touched, manifest at its start, manifest after)], "from", "to"}. Refused when
    `first` has no start on this box or is the V itself."""
    known = sorted(baselines(man, root), key=lambda t_: t_[0])
    i = next((k for k, (_e, r) in enumerate(known) if r["task"] == first), None)
    if i is None:
        oldest = f"{known[0][1]['task']} ({known[0][1]['ts']})" if known else "none"
        raise Refused(f"--phase {first}: no start of {first} on this box (`plan.py show {first}` writes it; the oldest "
                      f"start kept is {oldest} - a start is kept while a phase may still read it, never fewer than the "
                      f"newest {BASELINES_KEPT}) - the tasks before it cannot be read from their starts: name a later "
                      f"first task, and say so in the report")
    if first == task:
        raise Refused(f"--phase names the phase's first task, not the V that closes it ({task})")
    span = [r for _e, r in known[i:]]
    end = next((k for k, r in enumerate(span) if r["task"] == task), None)
    if end is not None:
        tail, tail_man, to = span[end]["files"], span[end].get("manifest") or "", f"{task}'s start {span[end]['ts']}"
        span = span[:end]
    else:
        tail, to = snapshot(root, man, logs_of(man, root), span[-1]["files"]), "the tree now"
        try:
            tail_man = json.dumps({"scopes": man["scopes"]})
        except (TypeError, ValueError):
            tail_man = ""
    if tail is None:
        raise Refused("the tree's files cannot be listed or read - the phase's last task's files cannot be named")
    rows = []
    for k, r in enumerate(span):
        nxt = span[k + 1] if k + 1 < len(span) else None
        rows.append((r["task"], r["ts"], touched_of(nxt["files"] if nxt else tail, r["files"]), r.get("manifest") or "",
                     (nxt.get("manifest") or "") if nxt else tail_man))
    return {"tasks": rows, "from": f"{first}'s start {span[0]['ts'] if span else '?'}", "to": to}


def entry_moved(before, after, name):
    """True when scope `name`'s entry (notes aside) differs between two manifest texts; False when either is unreadable."""
    try:
        a, b = (json.loads(x).get("scopes") or {} for x in (before, after))
    except (ValueError, AttributeError):
        return False
    return isinstance(b.get(name), dict) and (not isinstance(a.get(name), dict) or entry_key(a[name]) != entry_key(b[name]))


def phase_reach(man, root, phase, names):
    """{scope: [(task, [what])]}: each task of the phase whose own files reach the scope - a path its `paths` match, a
    file its commands name, its manifest entry edited, any path for a scope with no `paths` (and for the smoke)."""
    covered, _sk, _loose = coverage(man, sorted({p for row in phase["tasks"] for p in touched_paths(row[2])}))
    out = {}
    for n in names:
        s = man["scopes"].get(n) if isinstance(man["scopes"].get(n), dict) else {}
        cmdf = named_files(man, root, s) if s else set()
        for task, _ts, touched, before, after in phase["tasks"]:
            hit = [p for p in touched_paths(touched) if n in covered.get(p, ()) or p in cmdf or not s.get("paths")]
            hit += [f"`{n}`'s manifest entry"] if s and entry_moved(before, after, n) else []
            if hit:
                out.setdefault(n, []).append((task, hit))
    return out


def phase_hook(man, root, phase, hook, fields):
    """The V's complete loop over the phase (`--all --phase`): the loop's own hook, then one line per red scope naming
    each task of the phase whose files reach it (the D the V files above itself names that task - §5 E4, N-24), and a
    path a task moved that no scope's `paths` match and no skip class names is NO-GO (the claim's gate, moved to the V
    with the claim). The record's `phase`: {from, to, tasks {task: paths}, reaches {scope: [task]}, unchecked}."""
    rows = phase["tasks"]
    moved = [(p, task) for task, _ts, touched, _b, _a in rows for p in touched.get("added", []) + touched.get("modified", [])]
    _c, _s, loose = coverage(man, sorted({p for p, _t in moved}))
    rec = {"from": phase["from"], "to": phase["to"], "tasks": {r[0]: len(touched_paths(r[2])) for r in rows},
           "reaches": {}, "unchecked": sorted(loose)}

    def wrapped(fresh=None):
        lines, fails = hook(fresh)
        n_paths = len({p for r in rows for p in touched_paths(r[2])})
        out = [f"phase: {len(rows)} task(s) from {phase['from']} to {phase['to']} · {n_paths} path(s) moved, read from "
               f"the tasks' starts - " + (", ".join(f"{t} {k}" for t, k in rec["tasks"].items()) or "none")]
        reds = sorted(n for n, v in (fresh or {}).items() if v is None)
        reach = phase_reach(man, root, phase, reds)
        for n in reds:
            rec["reaches"][n] = [t for t, _w in reach.get(n, [])]
            out.append(f"phase red: {n} · " + (" · ".join(f"reaches {t} ({', '.join(w[:3])}{' ...' if len(w) > 3 else ''})"
                                                         for t, w in reach[n]) + " - one D per red above the V, naming the task"
                                              if n in reach else f"reaches no task of the phase - red before {phase['from']}, "
                                              "or on bytes no task of it moved"))
        bad = [f"phase: {p} moved by {', '.join(sorted({t for q, t in moved if q == p}))} - no scope's `paths` match it and "
               f"no skip class names it: a path the phase left unchecked" for p in rec["unchecked"]]
        return lines + out, fails + bad
    wrapped.mchanges = getattr(hook, "mchanges", None)
    return wrapped, dict(fields, phase=rec)


def complete_names(man):
    """The complete loop's scopes: every scope of the manifest, whatever any task ran (a V never inherits a task's choice)."""
    return list(man["scopes"])


def with_stale(res, man, root, names=None):
    """The load check of N-12 on a call's result: every stale plant of the scopes it ran or read (`names`, else its
    rows; all of them for `list`) named on a line and a failure, so the call is NO-GO on it - caught by the edit that
    moved its anchor, not at a red arm a phase later. Each is refused, never armed, until re-cut."""
    names = [r["scope"] for r in res["data"].get("rows") or [] if r.get("scope") in man["scopes"]] if names is None else names
    stale = stale_plants(man, root, names)
    res["lines"] += stale_lines(stale)
    res["failures"] += [f"{x} (checked when the manifest loads)" for x in stale_lines(stale)]
    return res


def cmd_run(man, a, root, manifest):
    return run_call(man, a, root, manifest) if a.redarm or a.eta else with_stale(run_call(man, a, root, manifest), man, root)


def run_call(man, a, root, manifest):
    task = task_of(a)
    cap = 1 if "jobs_cap" in top_errors(man) else int(man.get("jobs_cap", 8))    # a bad cap: one command at a time
    jobs = 1 if a.serial else (a.jobs or min(os.cpu_count() or 1, cap))
    ek = {"eta": True} if a.eta else {}                     # --eta: the same choice, nothing started (M1-T68)
    if a.redarm:
        if a.eta:
            return redarm_eta(man, a, root, task, jobs)
        return (moved_sweep(man, root, task, jobs) if a.moved
                else redarm(man, a.redarm, root, task, jobs, clean="fresh" if a.with_clean else "record"))
    if a.changed:
        sha = resolve_base(root, a.base) if a.base else None
        hook, tail, fields = loop_hook(man, root, task, jobs, manifest, sha)
        res = changed_run(man, root, task, jobs, base=a.base, hook=hook, extra=fields, **ek)
        res["counts"] += tail
        return res
    names = list(man["scopes"])
    force, mk = a.force or a.measure, ({"kind": "measure"} if a.measure else {})   # N-18: a measuring re-run runs all
    if a.all:
        phase = phase_starts(man, root, a.phase, task) if a.phase else None     # refused before anything runs
        hook, tail, fields = loop_hook(man, root, task, jobs, manifest, tier="complete")
        if phase is not None:
            hook, fields = phase_hook(man, root, phase, hook, fields)
            tail += f" \u00b7 phase {len(phase['tasks'])} task(s) from {phase['from']}"
        res = run_scopes(man, complete_names(man), root, task, jobs, mode="all", hook=hook, extra=dict(fields, **mk),
                         reuse=not force, **ek)
        res["counts"] += tail
        return res
    if a.case is not None:
        bl = blocked(man)
        with_case = [n for n in names if n not in bl and (man["scopes"][n].get("case_cmd")
                                                          or isinstance(man["scopes"][n].get("cases"), dict))]
        chosen = a.scopes or (with_case if len(with_case) == 1 else [])
        if len(chosen) != 1:
            raise CallError(f"--case takes exactly one scope (scopes with cases: {', '.join(with_case) or 'none'})")
        if chosen[0] not in man["scopes"]:
            raise Refused(f"no scope {chosen[0]!r} - `list` shows them")
        if not ID_RE.match(a.case):
            raise Refused(f"--case `{a.case}` has a space or a shell character")
        return run_scopes(man, chosen, root, task, jobs, case=a.case, mode="case", reuse=not force, extra=mk, **ek)
    unknown = [n for n in a.scopes if n not in man["scopes"]]
    if unknown:
        raise Refused(f"unknown scope(s): {', '.join(unknown)} - `list` shows them ({', '.join(names)})")
    if a.claim:                                  # the smoke tier's claim (N-14): its own scopes, never --changed's choice
        named = list(dict.fromkeys(a.scopes))
        hook, tail, fields = loop_hook(man, root, task, jobs, manifest, tier="smoke")
        left = claim_left(man, fields["touched"], named)
        lanes = {n: k for n, k in left.items() if manual_of(man["scopes"][n])}     # run by name only: no V runs them
        left = {n: k for n, k in left.items() if n not in lanes}
        res = run_scopes(man, named, root, task, jobs, mode="claim", hook=hook, reuse=True,
                         extra=dict(fields, left_to_v=left or None), **ek)
        res["lines"] += [f"left to the V: {n} ({k} path(s) the task moved reach it - not run by this claim; the phase-closing "
                         f"V's complete loop runs it)" for n, k in sorted(left.items())]
        res["lines"] += [f"manual: {n} ({k} path(s) the task moved reach it - run by name only, lane "
                         f"{manual_of(man['scopes'][n])}: no loop runs it, the V's neither)" for n, k in sorted(lanes.items())]
        res["counts"] += tail
        return res
    return run_scopes(man, list(dict.fromkeys(a.scopes)), root, task, jobs, mode="scope", reuse=not force, extra=mk, **ek)


# --------------------------------------------------------------------------------------------- list · report
def unreached(man, root=None, box=None):
    """{scope: [plant id]} - the function plants with no `targets` whose newest arm on this box recorded no reach
    (M1-D19): each arms once, at its next campaign. With no `root`, no record is read: every such plant."""
    bl, box = blocked(man), box or this_box()
    want = {n: [a["id"] for a in s.get("plants") or [] if isinstance(a, dict) and bare_plant(a)]
            for n, s in man["scopes"].items() if n not in bl and isinstance(s, dict) and "placeholder" not in s}
    want = {n: ids for n, ids in want.items() if ids}
    if root is None or not want:
        return want
    seen = set()
    for r in green_recs(logs_of(man, Path(root))):                   # newest first, as `plant_proofs` reads them
        for n, sc in (r.get("scopes") or {}).items() if r.get("mode") == "redarm" and r.get("box") == box else ():
            if n not in want:                                         # a scope NOT RUN, gone, or with no such plant
                continue
            said = sc.get("plants") if isinstance(sc, dict) else None
            got = sc.get("recorded") if isinstance(sc, dict) and isinstance(sc.get("recorded"), dict) else {}
            for pid in (p for p in want[n] if isinstance(said, dict) and said.get(p) not in (None, "VOUCHED")
                        and (n, p) not in seen):
                seen.add((n, pid))
                if isinstance(got.get(pid), list) and said.get(pid) == "RED":
                    want[n] = [p for p in want[n] if p != pid]
    return {n: ids for n, ids in want.items() if ids}


LIST_EXTRA_EACH = 12        # `list`: up to this many `tree_extra` files, one line each; above, one line per set of keys


def rerun_lines(man):
    """`list`: one line per scope marked `rerun: true` - a mark written for v12.3 that exempts nothing since v13 (RL-11),
    so a scope a project marked because it reads outside the tree now stands on an old pass (M1-D20, X-34)."""
    return [f"rerun       {n} - exempts nothing since v13: a pass on its bytes is read (RL-11); a scope that reads outside "
            "the tree is marked `outside: true`" + (" - marked `outside` too: it runs at every call" if s.get("outside") is True
                                                    else "")
            for n, s in man["scopes"].items() if isinstance(s, dict) and s.get("rerun")]


def extra_keys(man, root, logs):
    """`list`: [(path, holders)] for every file under `tree_extra` - the scopes whose key a pass stands on holds it,
    `"every"` for all the scopes that read a pass (a shared file, M1-D10), an empty set for none. A scope holds it when
    its `paths` match it, its commands name it, or it has no `paths` (keyed on the tree id, DEC-5); a scope marked
    `outside`, a placeholder or a NOT RUN one reads no pass and holds nothing. Reads the keys, changes none (M1-D20,
    X-35). None when `tree_extra` cannot be read."""
    extra = extra_files(root, man, logs)
    if extra is None:
        return None
    bl, shared = blocked(man), set(coverage(man, extra)[2])
    reading = [(n, s) for n, s in man["scopes"].items() if n not in bl and "placeholder" not in s and s.get("outside") is not True]
    held = {n: (globs(s.get("paths")) if s.get("paths") else None, named_files(man, root, s)) for n, s in reading}
    out = []
    for p in extra:
        hs = {n for n, (rx, named) in held.items() if rx is None or rx.match(p) or p in named}
        out.append((p, "every" if p in shared or (reading and len(hs) == len(reading)) else frozenset(hs)))
    return out


def extra_lines(rows, man):
    """`list`: the `tree_extra` lines and the counts' words (every, some, none) - a file each up to `LIST_EXTRA_EACH`,
    above that one line per set of keys with its file count and one example (this repository: hundreds of files)."""
    skip = coverage(man, [p for p, _h in rows])[1]

    def says(h, p=None):
        if h == "every":
            return "in every scope's key: an edit runs every scope again"
        if h:
            return (f"in the key of {', '.join(sorted(h))} alone: another scope that reads it keeps its pass when it changes "
                    "(name it in that scope's command or `paths`)")
        return "in no scope's key" + (" (a skip class names it)" if p in skip else "") + ": an edit of it moves no pass"
    kind = lambda h: "every" if h == "every" else "some" if h else "none"  # noqa: E731
    n = {k: sum(kind(h) == k for _p, h in rows) for k in ("every", "some", "none")}
    if len(rows) <= LIST_EXTRA_EACH:
        lines = [f"tree_extra  {p} - {says(h, p)}" for p, h in rows]
    else:
        groups = {}
        for p, h in rows:
            groups.setdefault(h, []).append(p)
        order = sorted(groups.items(), key=lambda g: (-len(g[1]), g[1][0]))
        lines = [f"tree_extra  {len(ps)} file(s) - {says(h, ps[0])} - e.g. {ps[0]}" for h, ps in order[:LIST_EXTRA_EACH]]
        if len(order) > LIST_EXTRA_EACH:
            lines.append(f"tree_extra  {sum(len(ps) for _h, ps in order[LIST_EXTRA_EACH:])} file(s) more, in "
                         f"{len(order) - LIST_EXTRA_EACH} other set(s) of keys")
    return lines, f"tree_extra {len(rows)} file(s): {n['every']} in every key, {n['some']} in some, {n['none']} in none"


def cmd_list(man, root=None, box=None):
    bl, lines, bare = blocked(man), manifest_lines(man), unreached(man, root, box)
    for name, s in man["scopes"].items():
        if name in bl:
            lines.append(f"{name:<18}NOT RUN ({bl[name]})")
            continue
        form = (f"placeholder until {s['placeholder']}" if "placeholder" in s else "cases from `cases_cmd`"
                if "cases_cmd" in s else f"{len(s['cases'])} case(s)" if "cases" in s else "1 command")
        cased = [f"{p['id']}: case {p['case']}" + ("" if not isinstance(s.get("cases"), (list, dict)) or p["case"]
                                                   in s["cases"] else " - not one of its cases: its arm is an ERROR")
                 for p in s.get("plants") or [] if "case" in p]
        more = [f for f, on in ((f"paths {len(s.get('paths', []))}", s.get("paths")),
                                (f"plants {len(s.get('plants', []))}" + (f" ({'; '.join(cased)})" if cased else ""),
                                 s.get("plants")),
                                (f"{len(bare.get(name, []))} with no reach yet (each arms once)", bare.get(name)),
                                (f"box {s.get('box')}", s.get("box")), ("exclusive", s.get("exclusive")), ("rerun", s.get("rerun")),
                                (f"manual {manual_of(s)}", manual_of(s)),
                                (f"arms_at_once {s.get('arms_at_once')}", s.get("arms_at_once")),
                                ("outside", s.get("outside")),
                                (f"free_ports {s.get('free_ports')}", s.get("free_ports")),
                                (f"needs {len(s.get('needs') or [])}", s.get("needs"))) if on]
        note = next((s[k] for k in ("note", "desc") if isinstance(s.get(k), str) and s[k]), None)
        lines.append(f"{name:<18}{s.get('parse', 'gonogo'):<8}{form:<32}"
                     f"expected {s['expected'] if 'expected' in s else 'from the last clean run'}"
                     + "".join(" · " + f for f in more) + (f"  - {note}" if note else ""))
    marks = rerun_lines(man)                     # M1-D20: two marks whose meaning v13 changed, said at load
    rows = None
    with contextlib.suppress(Refused):
        rows = extra_keys(man, root, logs_of(man, root)) if root is not None and man.get("tree_extra") else []
    xlines, xcount = extra_lines(rows, man) if rows is not None else ([], "tree_extra unreadable")
    lines += marks + xlines
    sk = man.get("skip_classes")
    lines.append(f"smoke: {man.get('smoke') or 'none'} · logs: {man.get('logs_dir', 'logs')} · jobs: min(CPUs, "
                 f"{man.get('jobs_cap', 8)}) · anchor: {man.get('anchor', ANCHOR_DEFAULT)} · "
                 f"{len(sk) if isinstance(sk, list) else 0} skip class(es) · this box: {this_box()}")
    sc = [s for n, s in man["scopes"].items() if n not in bl]
    held = sum("placeholder" in s for s in sc)
    counts = (f"list: {len(man['scopes'])} scopes · {len(sc) - held} runnable · {held} placeholder(s) · {len(bl)} NOT RUN · "
              f"{sum(bool(s.get('paths')) for s in sc)} with paths · {sum(bool(s.get('plants')) for s in sc)} with plants · "
              f"{len(marks)} rerun mark(s) (exempt nothing since v13) · {xcount} · "
              f"{sum(map(len, bare.values()))} function plant(s) with no reach on this box (each arms once)")
    return result(counts, lines=lines, nogo=("zero runnable scopes" + (f" - {len(bl)} NOT RUN, each named above" if bl else ""))
                  if held == len(sc) else None)


def loop_cases(rec, scope=None):
    """The case count a budget is stated against: one scope's, or the whole loop's."""
    cases = lambda s: int(entry_num(s, "passed") or 0) + int(entry_num(s, "failed") or 0)  # noqa: E731
    sc = (rec.get("scopes") or {}).get(scope or "")
    if isinstance(sc, dict) and sc:
        return cases(sc)
    return int(rec.get("cases") or sum(cases(s) for s in (rec.get("scopes") or {}).values()))


def scope_set(rec, man):
    """A loop's scopes against the manifest as it stands, BY NAME -> (missing, other), both empty when the record is a
    loop of every scope plus the smoke when the manifest sets one (census L-44, L-93, L-149). A scope read, not run
    (`not_rerun`, `still_failing`), stood in the loop by name; a NOT RUN one did not - the runner calls that loop not
    complete. Never by count: with a smoke declared, every loop holds one entry more than the manifest's scopes, so
    none was ever graded; and a set of the manifest's size under other names is not its set."""
    stood = {n for n, e in (rec.get("scopes") or {}).items() if not (isinstance(e, dict) and e.get("verdict") == "NOT RUN")}
    stood |= {n for k in ("not_rerun", "still_failing") if isinstance(rec.get(k), dict) for n in rec[k]}
    want = set(man.get("scopes") or {}) | ({"smoke"} if man.get("smoke") else set())
    return sorted(want - stood), sorted(stood - want)


def read_of(rec):
    """(the scopes a run read, not ran - sorted names; the scopes that stood in it): a scope already GO on these bytes
    (`not_rerun`), a known red (`still_failing`), or one that ran with some of its cases read (`reused`) or vouched for
    by the anchor (`vouched`). A loop that read any of them timed part of the tree - one of twelve as much as twelve: its
    seconds are not the tree's, so `report` never counts it in a median, the TR line or as a redundant loop (M1-D21)."""
    sc = rec.get("scopes") if isinstance(rec.get("scopes"), dict) else {}
    read = {n for k in ("not_rerun", "still_failing") if isinstance(rec.get(k), dict) for n in rec[k]}
    read |= {n for n, e in sc.items() if isinstance(e, dict) and (e.get("reused") or e.get("vouched"))}
    stood = read | {n for n, e in sc.items() if not (isinstance(e, dict) and e.get("verdict") in ("NOT RUN", "SKIP", "OWED"))}
    return sorted(read), len(stood)


def claim_run(rs):
    """A task's claim run among its records, file order - the rule `rung_record.py` reads (M1-D21): its first `claim`
    record; with none (a v12.3 plan, a V), its first `changed` or `all`; else its first record of any mode. A red while
    a scope iterates is never the claim."""
    for modes in (("claim",), ("changed", "all")):
        for r in rs:
            if r.get("mode") in modes:
                return r
    return rs[0] if rs else None


def not_graded(rec):
    """Why a complete loop is shown but never graded against the budget, or None (census L-149): its own verdict not
    GO - a loop that did not pass measured no tree the budget states (a refused smoke, a scope that died at a fraction of
    its seconds) - or a scope read, not run - a loop that read passes timed part of the tree only, so graded it would
    read faster than the tree is (`--all --force` is the budget's loop)."""
    if rec.get("verdict") != "GO":
        return f"{rec.get('verdict') or 'NO VERDICT'}: not graded - a loop that did not pass measured no tree the budget states"
    read = read_of(rec)[0]
    if read:
        return (f"READ, NOT RUN ({len(read)}: {', '.join(read[:2])}{' ...' if len(read) > 2 else ''}): not graded - "
                "it timed part of the tree; --all --force is the budget's loop")
    return None


def loop_cpus(r, man, box=None):
    """The CPUs a record's load is read against: its own count, else the manifest box's."""
    n = r.get("cpus") or budget_box(man, box or r.get("box")).get("cpus")
    return n if is_num(n) and n > 0 else None


def norm_factor(r, man, box=None):
    """The factor taking a record's seconds to an idle box's, or None: its own `seconds_norm` when it holds one,
    else derived from its `load` and CPUs with today's k (a record from before the field); a null `seconds_norm`
    (no load sample, named by the runner) or no load is None - never 1, the raw read as idle."""
    s, sn = r.get("seconds"), r.get("seconds_norm")
    if "seconds_norm" in r and sn is None:
        return None
    if is_num(sn) and is_num(s) and s > 0:
        return float(sn) / float(s)
    box = box or r.get("box")
    load, cpus = r.get("load"), loop_cpus(r, man, box)
    if not is_num(load) or cpus is None:
        return None
    return 1.0 / (1.0 + norm_k(man, box, cpus)[0] * float(load) / cpus)


def counted(r, f, man, box=None):
    """A complete loop the normalised median and the TR line count: a load sample, and a load within its CPUs (an
    oversubscribed box measures the queue, not the tree)."""
    cpus, load = loop_cpus(r, man, box), r.get("load")
    return f is not None and not (cpus and is_num(load) and load > cpus)


def budget_lines(man, box, rows):
    """The manifest's per-box budget, applied per loop - a function of the case count, stated at an idle box: each
    loop's seconds normalised by its load are graded against it, never a constant. A loop with no load sample is
    graded raw, as at load 0, and says so. A loop off the manifest's scope set by name (`scope_set`), or one
    `not_graded` names, keeps its row - its seconds shown - and is named there, never graded."""
    bud = man.get("budget") or {}
    bb = (bud.get("boxes") or {}).get(box or "", {}) or {}
    if not bb.get("base_s"):
        return [f"{box or '?':<8} {len(rows)} loops · no budget measured for this box in the manifest - measure it "
                f"with {bud.get('measured_by', 'a TR block')}"]
    per = float(bb.get("per_case_s") or 0.0)
    band, ref, base = float(bb.get("band_pct") or 0) / 100.0, int(bb["at_cases"]), float(bb["base_s"])
    k, src = norm_k(man, box, bb.get("cpus") or (rows[-1].get("cpus") if rows else None))
    scope = bud.get("cases_scope")
    out = [f"{box or '?':<8} {len(rows)} loops · budget E = {base:g} s + {per:g} s/case x (cases - {ref}) at an idle box"
           f" · seconds normalised by (1 + k x load / cpus), k {k:g} ({src}) · band +/-{band * 100:.0f} % · stated for"
           f" load <= cpus" + (f" · {bb['measured']}" if bb.get("measured") else ""),
           f"{'':<8} {'task':<16}{'obs':>8}{'norm':>8}{'E':>8}{'delta':>8}{'load':>7}{'cases':>7}"]
    over, blind, oor = [], [], []
    few = lambda what, ns: f" · {what} {', '.join(ns[:2])}{f' +{len(ns) - 2}' if len(ns) > 2 else ''}" if ns else ""  # noqa: E731
    want = len(man.get("scopes") or {}) + bool(man.get("smoke"))
    for r in rows:
        cases, load, f = loop_cases(r, scope), r.get("load"), norm_factor(r, man, box)
        cpus = loop_cpus(r, man, box)
        obs, mark = float(r.get("seconds", 0)), ""
        norm = obs * f if f is not None else None
        val, exp = (norm if norm is not None else obs), base + per * (cases - ref)
        delta = round((val - exp) / exp * 100, 1) + 0.0         # + 0.0: a -0.0 % is +0.0 %
        missing, other = scope_set(r, man)                      # by name, the smoke counted - never the entry count
        if missing or other:
            mark = (f"  SCOPE SET DIFFERS ({want - len(missing)} of {want} by name{few('missing', missing)}"
                    f"{few('other', other)}): the budget is stated against the manifest as it stands, so this loop is "
                    "not graded")
        elif not_graded(r):
            mark = f"  {not_graded(r)}"
        elif norm is None:
            blind.append(r.get("task"))
            mark = "  NO LOAD SAMPLE: graded raw, as at load 0, so E is a floor"
        elif cpus and load > cpus:
            oor.append(f"{r.get('task')} (load {load} > {cpus} cpus)")
            mark = "  OUT OF RANGE: the box is oversubscribed, so this run does not measure the tree"
        elif abs(val - exp) > band * exp:
            over.append(f"{r.get('task')} {delta:+.0f} %")
            mark = "  OVER BAND"
        out.append(f"{'':<8} {str(r.get('task')):<16}{obs:>8.1f}{(norm if norm is not None else float('nan')):>8.1f}"
                   f"{exp:>8.1f}{delta:>+7.1f}%"
                   f"{(load if is_num(load) else float('nan')):>7.2f}{cases:>7}{mark}")
    out.append(f"{'':<8} over band: {', '.join(over) or 'none'} · out of range: {', '.join(oor) or 'none'}"
               + (f" · NO LOAD SAMPLE: {len(blind)} of {len(rows)} ({', '.join(blind[:3])}"
                  f"{'...' if len(blind) > 3 else ''})" if blind else ""))
    return out


def run_key(r):
    return (r.get("mode"), tuple(sorted(r.get("scopes") or {})))


def is_repeat(prev, r):
    """A loop `report` counts redundant: a second GO run of one mode and scope set on the tree of `prev`. A run recorded
    `kind: measure` (`--measure`, a test-time pass's deliberate re-run, N-18) is never one - the pass re-runs on purpose,
    so its loops are no repeat; a row with no `kind` (before the field) reads as before. A loop that read a pass or a
    known red (`read_of`) re-ran none: never a repeat (M1-D21)."""
    return bool(prev and r.get("kind") != "measure" and prev.get("verdict") == r.get("verdict") == "GO" and r.get("tree")
                and prev.get("tree") == r.get("tree") and not read_of(r)[0])


def run_line(box, r, f, man, budget):
    """One complete loop against the budget line, raw and normalised (N-17: the budget stated in plain seconds and
    printed against each run): `<box>: <task> <ts> · <raw> s raw · <norm> s idle · budget <s> s - under | OVER`, the
    verdict read on the normalised seconds as the TR line reads them; a loop the TR line does not count says why."""
    raw = loop_total(r)
    cpus, load = loop_cpus(r, man, box), r.get("load")
    norm = raw * f if f is not None else None
    read, stood = read_of(r)
    state = (f"not counted: read {len(read)} of {stood} scopes" if read else "not counted: no load sample" if f is None
             else f"not counted: load {load} > {cpus} cpus" if not counted(r, f, man) else "OVER" if norm > budget else "under")
    return (f"{box}: {str(r.get('task')):<14} {r.get('ts')} · {raw:.2f} s raw · "
            + (f"{norm:.2f} s idle" if norm is not None else "idle n/a") + f" · budget {budget:g} s - {state}"
            + (" · kind measure" if r.get("kind") == "measure" else ""))


def own_record(r):
    """The loop_times.jsonl line as this runner's record, or None: foreign - counted apart, never read. Foreign is
    a line that is not JSON, `scopes` not a mapping (an older runner's list), or a field every report reads in
    another shape. An optional field in another shape (an older runner's `load` as an object) reads as absent."""
    if not (isinstance(r, dict) and not RECORD_KEYS - set(r) and isinstance(r["scopes"], dict) and is_num(r["seconds"])
            and all(isinstance(r[k], str) for k in ("ts", "task", "mode"))
            and all(r[k] is None or isinstance(r[k], str) for k in ("verdict", "tree"))):
        return None
    return {k: v for k, v in r.items() if not (k in ("box", "type", "model", "base", "load_norm", "kind")
                                               and not isinstance(v, str)
                                               or k in ("load", "cpus", "cases", "loop_seconds") and not is_num(v)
                                               or k in ("seconds_norm", "loop_seconds_norm") and not (v is None or is_num(v))
                                               or k == "touched" and not isinstance(v, dict))}


def tier_of(r):
    """The record's tier (M1-T55): its `tier` field, else - a record from before the field - read from its mode."""
    v = r.get("tier")
    return v if v in ("smoke", "complete", "changed") else TIERS.get(r.get("mode"), "smoke")


def tier_line(recs):
    """`tiers: smoke <n> run(s) <s> s · complete ...` - each tier's runs and seconds (the scopes' and the loop's, each
    second once), and how many records carry the field; the keep test of DEC-1 reads the tests' share per tier."""
    got = {}
    for r in recs:
        g = got.setdefault(tier_of(r), [0, 0.0])
        g[0], g[1] = g[0] + 1, g[1] + loop_total(r)
    named = sum(1 for r in recs if r.get("tier") in ("smoke", "complete", "changed"))
    return ("tiers: " + " · ".join(f"{k} {got[k][0]} run(s) {got[k][1]:.2f} s" for k in ("smoke", "complete", "changed")
                                   if k in got)
            + f" ({named} of {len(recs)} record(s) name their tier, the rest read from their mode)"), got


def loop_total(r):
    """A complete loop's seconds as the box paid them: the scopes' plus the loop's plants and flags (a record
    from before the loop was billed reads its loop as 0 - `report` names how many)."""
    return float(r.get("seconds", 0)) + (float(r["loop_seconds"]) if is_num(r.get("loop_seconds")) else 0.0)


def read_records(man, root):
    """(path, this runner's records in file order, foreign count) from <logs_dir>/loop_times.jsonl."""
    return records_in(logs_of(man, root) / "loop_times.jsonl")


def records_in(path):
    """(path, this runner's records in file order, foreign count) from this record file."""
    path, recs, foreign = Path(path), [], 0
    with contextlib.suppress(OSError):
        for line in path.read_text(encoding="utf-8", errors="replace").splitlines():
            if not line.strip():
                continue
            try:
                r = own_record(json.loads(line))
            except ValueError:
                r = None
            if r is None:
                foreign += 1
            else:
                recs.append(r)
    return path, recs, foreign


def entry_num(s, key):
    """A scope entry's number, or None when the entry is not in this runner's shape (an older runner's list)."""
    v = s.get(key) if isinstance(s, dict) else None
    return v if is_num(v) else None


def cmd_report(man, root, since=None, budget=None):
    """From loop_times.jsonl: loops per task, redundant loops, first-try passes - each task's claim run as `claim_run`
    reads it, never its first record (M1-D21) - the complete loop's median and slowest scopes per box, raw and at an
    idle box, the budget, and the TR line only when the median of the box's last TR_LOOPS counted loops, at an idle box,
    is over --budget (a loop with no load sample, or a load over its CPUs, is never counted - named); with --budget,
    each complete loop printed against it, raw and normalised (N-17); a run recorded `kind: measure` counted apart,
    never redundant (N-18); a loop that read a pass or a known red (`read_of`) printed `not counted: read <n> of <m>
    scopes`, in no median, never in the TR line, never redundant (M1-D21). A record in another runner's shape is
    `foreign`: counted apart, the rest read - never a traceback, never a number read from a shape it cannot trust."""
    path, recs, foreign = read_records(man, root)
    recs = [r for r in recs if not since or r["ts"][:10] >= since]
    if not recs:
        return result(f"report: 0 runs · {foreign} foreign", lines=manifest_lines(man),
                      nogo=f"no record of this runner's in {rel(path, root)}" + (f" since {since}" if since else "")
                      + (f" - {foreign} foreign line(s): another runner's shape, or not JSON" if foreign else ""))
    by_task = {}
    for r in recs:
        by_task.setdefault(r.get("task"), []).append(r)
    looped = [t for t, rs in by_task.items() if any(r.get("mode") in ("all", "changed", "claim") for r in rs)]
    modes = ("all", "changed", "claim", "scope", "case", "redarm")
    claim = {t: claim_run(rs) for t, rs in by_task.items()}         # M1-D21: the claim run, never the first record
    lines = manifest_lines(man) + [f"{t}: " + " · ".join(f"{sum(r.get('mode') == m for r in rs)} {m}" for m in modes)
                                   + f" · claim {claim[t].get('verdict')} ({claim[t].get('mode')})"
                                   for t, rs in by_task.items() if t in looped]
    lines.append(f"({len(by_task) - len(looped)} further task label(s) ran scoped, case or redarm runs only - each "
                 "read on its first run)")
    first = {t: claim[t].get("verdict") == "GO" for t in by_task}
    groups = {}
    for t, rs in by_task.items():
        if claim[t].get("type") or claim[t].get("model"):
            groups.setdefault(f"{claim[t].get('type') or '?'}·{claim[t].get('model') or '?'}", []).append(first[t])
    if groups:
        lines.append("first-try by type·model: " + " · ".join(f"{g} {sum(v)}/{len(v)}" for g, v in sorted(groups.items())))
    last = {}
    redundant = []
    for r in recs:                               # loops only: a scoped or case run while iterating is no loop
        if r.get("mode") not in ("all", "changed"):
            continue
        k = run_key(r)
        p = last.get(k)
        if is_repeat(p, r):
            redundant.append((p, r))
        last[k] = r
    lines += [f"redundant: {y.get('task')} {y.get('ts')} ({y.get('mode')}) - a second GO run on the tree of "
              f"{x.get('task')} {x.get('ts')}" for x, y in redundant]
    loops = [r for r in recs if r.get("mode") == "all"]
    boxes, medians, trs = {}, [], []
    for r in loops:
        boxes.setdefault(r.get("box") or "?", []).append(r)
    for box, rows in boxes.items():                  # never one median over two boxes: two different budgets
        fs = [norm_factor(r, man) for r in rows]
        read = [r for r in rows if read_of(r)[0]]   # M1-D21: a loop that read a pass or a known red timed part of the tree
        timed = [(r, f) for r, f in zip(rows, fs) if not read_of(r)[0]]
        idle = [(r, f) for r, f in timed if counted(r, f, man)]          # file order: the newest last
        oor = [r for r, f in timed if f is not None and not counted(r, f, man)]
        per_scope, idle_ids = {}, {id(r) for r, _f in idle}
        for r, f in timed:
            for name, s in (r.get("scopes") or {}).items():
                if entry_num(s, "seconds") is not None:              # an entry not in this runner's shape is not read
                    raw = float(s["seconds"])
                    per_scope.setdefault(name, ([], []))[0].append(raw)
                    if id(r) in idle_ids:
                        per_scope[name][1].append(raw * f)
        med = statistics.median(loop_total(r) for r, _f in timed) if timed else None   # the scopes and the loop, once
        nmed = statistics.median(loop_total(r) * f for r, f in idle) if idle else None
        raw_t = f"{med:.2f} s" if med is not None else "n/a"
        medians.append(f"{box} {raw_t}" + (f" ({nmed:.2f} s idle)" if nmed is not None else " (idle n/a)"))
        k, src = norm_k(man, box, loop_cpus(rows[-1], man))
        lines.append(f"{box}: at an idle box, seconds / (1 + k x load / cpus), k {k:g} ({src}): median "
                     + (f"{nmed:.2f} s over {len(idle)} counted complete loop(s), raw {raw_t}" if idle
                        else f"n/a - no complete loop counted, raw {raw_t}")
                     + (f" · read {len(read)} (a pass or a known red read, never counted: --all --force is the "
                        "budget's loop)" if read else "")
                     + (f" · out of range {len(oor)} (load > cpus, never counted: "
                        + ", ".join(f"{r.get('task')} load {r.get('load')}" for r in oor[:3]) + ("..." if len(oor) > 3 else "")
                        + ")" if oor else "")
                     + (f" · NO LOAD SAMPLE {[f for _r, f in timed].count(None)} of {len(rows)} (never counted)"
                        if any(f is None for _r, f in timed) else "")
                     + (f" · against the --budget {budget:g} s: raw "
                        + ("n/a" if med is None else 'OVER' if med > budget else 'under') + ", idle "
                        + ("n/a" if nmed is None else 'OVER' if nmed > budget else 'under') if budget is not None else ""))
        if budget is not None:                       # N-17: each run printed against the budget, raw and normalised
            lines += [run_line(box, r, f, man, budget) for r, f in zip(rows, fs)]
        billed = [float(r["loop_seconds"]) for r, _f in timed if is_num(r.get("loop_seconds"))]
        if billed:
            lines.append(f"{box}: the loop's plants and flags, median {statistics.median(billed):.2f} s over {len(billed)} "
                         f"complete loop(s) - counted in the median and the TR line")
        slow = sorted(((statistics.median(v[0]), k_, v[1]) for k_, v in per_scope.items()), reverse=True)
        if slow:
            lines.append(f"{box}: slowest scopes (median over {len(timed)} complete loops, idle over {len(idle)}): "
                         + " · ".join(f"{k_} {m:.2f} s" + (f" ({statistics.median(n):.2f} s idle)" if n else "")
                                      for m, k_, n in slow[:5]))
        if man.get("budget") and "budget" not in top_errors(man):      # a bad budget: its NOT RUN line above
            lines += budget_lines(man, box, rows)
        if budget is None:
            continue
        last = idle[-TR_LOOPS:]
        if not last:
            lines.append(f"TR: {box} - no complete loop with a load sample within its CPUs "
                         f"({sum(f is None for _r, f in timed)} without a sample, {len(oor)} out of range"
                         + (f", {len(read)} read a pass or a known red" if read else "")
                         + "): the TR line cannot read this box")
            continue
        tmed = statistics.median(loop_total(r) * f for r, f in last)
        if tmed > budget:
            trs.append(box)
            own = statistics.median(loop_total(r) - float(r.get("seconds", 0)) for r, _f in last)
            lines.append(f"TR: the last {len(last)} counted complete loop(s) on {box} take {tmed:.2f} s at an idle box "
                         f"(median; raw {statistics.median(loop_total(r) for r, _f in last):.2f} s, the loop's own "
                         f"{own:.2f} s in it) - over the --budget {budget:g} s: a TR fires (§4 Rule 4)")
    kept = [r for r in recs if isinstance(r.get("not_rerun"), dict) and r["not_rerun"]]
    n_kept = sum(len(r["not_rerun"]) for r in kept)
    if kept:
        lines.append(f"not re-run: {n_kept} scope(s) in {len(kept)} run(s) - already GO on the same bytes, any task's "
                     "pass; not a redundant loop, and no seconds in any median")
    held = [r for r in recs if isinstance(r.get("still_failing"), dict) and r["still_failing"]]
    n_held = sum(len(r["still_failing"]) for r in held)
    if held:
        lines.append(f"still failing: {n_held} scope(s) in {len(held)} run(s) - a known red on the same bytes, read and "
                     "counted failed, never started again (M1-T66)")
    unbilled = [r for r in loops if not is_num(r.get("loop_seconds"))]
    if unbilled:
        since_b = next((r["ts"][:10] for r in loops if is_num(r.get("loop_seconds"))), None)
        lines.append((f"loop seconds unknown before {since_b}" if since_b else "loop seconds unknown: no complete loop "
                      "records them") + f" - {len(unbilled)} complete loop(s) read as 0")
    measured = [r for r in recs if r.get("kind") == "measure"]
    if measured:
        lines.append(f"measure: {len(measured)} run(s), {sum(loop_total(r) for r in measured):.2f} s - a test-time pass's "
                     f"own re-runs (`kind: measure`, N-18), {sum(r.get('mode') == 'all' for r in measured)} complete "
                     "loop(s) among them: in the medians, never a redundant loop")
    n_loop = sum(r.get("mode") in ("all", "changed") for r in recs)
    n_read = sum(1 for r in loops if read_of(r)[0])
    tline, tiers = tier_line(recs)
    lines.append(tline)
    counts = (f"report: {len(recs)} runs · {foreign} foreign · {len(loops)} complete loops · "
              f"{sum(r.get('mode') == 'changed' for r in recs)} changed · {len(by_task)} task label(s) · loops per "
              f"task {n_loop / (sum(1 for t in looped if any(r.get('mode') in ('all', 'changed') for r in by_task[t])) or 1):.2f} · redundant {len(redundant)} · first-try "
              f"{sum(first.values())}/{len(first)}" + (f" · not re-run {n_kept}" if kept else "") + (f" · still failing {n_held}" if held else "")
              + (f" · measure {len(measured)}" if measured else "")
              + (f" · read loops {n_read} (not counted)" if n_read else "")
              + f" · median complete loop {' · '.join(medians) or 'n/a'}"
              + (f" · TR {', '.join(trs) or 'none'} (budget {budget:g} s)" if budget is not None else ""))
    return result(counts, lines=lines, redundant=len(redundant), loops=len(loops), first_try=sum(first.values()),
                  tasks=len(first), tr=trs, foreign=foreign, measure=len(measured), read_loops=n_read, tiers={k: {"runs": v[0], "seconds": round(v[1], 3)}
                                                                    for k, v in tiers.items()})


def cmd_touched(man, root, task=None, pattern=None):
    """From the claim records (`--claim`, `--changed`, `--all`): per task, the files it touched at its last claim; with
    --path, per matching path every task that touched it - newest first. A claim from before the field is
    counted, never read as `touched nothing`."""
    path, recs, foreign = read_records(man, root)
    claims = [r for r in recs if r["mode"] in ("all", "changed", "claim")]
    named = [r for r in claims if isinstance(r.get("touched"), dict)]
    last = {}
    for r in named:                                  # file order is time order: the last claim wins
        last[r["task"]] = r
    if task is not None:
        last = {task: last[task]} if task in last else {}
    m = globs([pattern]) if pattern else None
    rows = {t: [(p, k) for k in TOUCH_KINDS for p in (r["touched"].get(k) or []) if isinstance(p, str)
                and (m is None or m.match(p))] for t, r in last.items()}
    order = sorted(last, key=lambda t: last[t]["ts"], reverse=True)
    lines = []
    if m is None:
        for t in order:
            r = last[t]
            lines.append(f"{t} · claim {r['ts']} ({r['mode']}) · base {r.get('base', 'not recorded')} · {len(rows[t])} file(s)")
            lines += [f"  {k}: " + ", ".join(p for p, kk in rows[t] if kk == k) for k in TOUCH_KINDS
                      if any(kk == k for _p, kk in rows[t])]
    by_path = {}
    for t in order:
        for p, k in rows[t]:
            by_path.setdefault(p, []).append(f"{t} ({k}, {last[t]['ts']})")
    if m is not None:
        lines += [f"{p}: " + " · ".join(v) for p, v in sorted(by_path.items())]
    counts = (f"touched: {sum(1 for t in order if rows[t])} task(s) · {len(by_path)} path(s) · {len(named)} claim "
              f"record(s) naming their files · {len(claims) - len(named)} without (before the field) · {foreign} foreign")
    nogo = (f"no claim record names the files it touched in {rel(path, root)}" if not named
            else f"no claim record of {task} names its files" if not last
            else f"no task's last claim touched a path matching `{pattern}`" if not by_path and m is not None
            else None)
    return result(counts, lines=lines, nogo=nogo, tasks={t: dict(last[t]["touched"], base=last[t].get("base"),
                                                                  ts=last[t]["ts"]) for t in order}, paths=by_path)


# ---------------------------------------------------------------------------------------------- selftest
APPEND_SRC = r'''LOCKED = True            # one writer at a time on the trace: a Windows append is not atomic (L-8, L-22, L-105, L-119)
def append_trace(path, line):
    lock, held, end = path + ".lock", False, time.time() + float(os.environ.get("PB_LOCK_WAIT", "5"))
    while LOCKED and not held:                 # an exclusive-create lock file, taken for at most PB_LOCK_WAIT seconds
        try:
            os.close(os.open(lock, os.O_CREAT | os.O_EXCL | os.O_WRONLY))
            held = True
        except (FileExistsError, PermissionError):
            if time.time() > end:
                break
            time.sleep(0.005)
    try:
        fd = os.open(path, os.O_WRONLY | os.O_APPEND | os.O_CREAT)
        try:
            os.write(fd, line.encode("utf-8"))
        finally:
            os.close(fd)
    finally:
        for _ in range(200 if held else 0):    # a Windows delete can meet a handle still closing
            try:
                os.unlink(lock)
                break
            except FileNotFoundError:
                break
            except OSError:
                time.sleep(0.005)
'''
EMIT = r'''import os, sys, time
''' + APPEND_SRC + r'''
def meet():                    # PB_MEET=<folder>: arrive, then wait for PB_MEET_N (2) - an overlap made by a meeting, never a sleep
    d = os.environ.get("PB_MEET")
    if d:
        os.makedirs(d, exist_ok=True)
        open(os.path.join(d, str(os.getpid())), "w").close()
        end = time.time() + float(os.environ.get("PB_MEET_WAIT", "20"))
        while len(os.listdir(d)) < int(os.environ.get("PB_MEET_N", "2")) and time.time() < end:
            time.sleep(0.01)
t0, kind, args, tag = time.time(), sys.argv[1], sys.argv[2:], None
if kind == "burst":            # n appends to the trace, whole
    for i in range(int(args[1])):
        append_trace(os.environ["PB_TRACE"], "%s%d 1.0 2.0\n" % (args[0], i))
    sys.exit(0)
if kind == "ls":
    import glob
    kind, args = "rows", sorted([os.path.join(d, f).replace(os.sep, "/") for d, _s, fs in os.walk(args[0]) for f in fs]
                                + [g.replace(os.sep, "/") for a in args[1:] for g in glob.glob(a)])
if kind == "deny":
    words, body = open(args[0], encoding="utf-8").read().split(), open(args[1], encoding="utf-8").read()
    kind, tag = ("nogo" if any(w in body for w in words) else "go"), args[1]
if kind == "sleep":
    open("sleep.pid", "w").write(str(os.getpid()))
if kind in ("trace", "sleep"):
    if kind == "trace":
        meet()
    time.sleep(float(args[-1]))
if kind == "seelog":
    lines = open(args[0], encoding="utf-8").read().splitlines() if os.path.isfile(args[0]) else []
    kind = "go" if lines and lines[-1].startswith("== ") and "seelog" in lines[-1] else "nogo"
if kind == "marker":
    open("ran.marker", "w").close()
if kind == "hang":                      # a stopped run's command (M1-T37i): its pid, a sleep, a marker only an unstopped one writes
    open("%s.%d" % (args[0], os.getpid()), "w").write("up")
    time.sleep(float(args[2]))
    open(args[1], "w").write("finished")
    kind = "go"
if kind == "sigint":                    # what this command was handed for SIGINT: ignored (an inherited SIG_IGN) reads red (L-54)
    import signal
    kind = "nogo" if signal.getsignal(signal.SIGINT) == signal.SIG_IGN else "go"
if kind == "pbpy":                      # the harness's interpreter and the fault handler reach every command (L-111)
    kind = "go" if os.path.isfile(os.environ.get("PB_PYTHON", "")) and os.environ.get("PYTHONFAULTHANDLER") == "1" else "nogo"
if kind == "srcroot":                   # args: the source tree, then `copy` (this command runs elsewhere), then a file that must not read BUG (L-42)
    ok = os.environ.get("PB_SRC_ROOT") == args[0]
    if len(args) > 1 and args[1] == "copy":
        ok = ok and os.path.realpath(os.getcwd()) != os.path.realpath(args[0])
    if len(args) > 2:
        ok = ok and "BUG" not in open(args[2], encoding="utf-8").read()
    kind = "go" if ok else "nogo"
if kind == "bugif":                     # a plant's command: BUG in the file only where it is told the source tree (L-42)
    if os.environ.get("PB_SRC_ROOT") == args[0]:
        open(args[1], "w", encoding="utf-8").write("BUG")
    kind = "go"
if kind == "threads":                   # an arm's thread share reaches its commands (census L-47)
    kind = "go" if os.environ.get("OMP_NUM_THREADS") == args[0] and "BUG" not in open(args[1], encoding="utf-8").read() else "nogo"
if kind == "check":
    if len(args) > 1:
        meet()
        time.sleep(float(args[1]))
    kind = "nogo" if "BUG" in open(args[0], encoding="utf-8").read() else "go"
if kind == "exit":
    text, rc = "", int(args[0])
elif kind == "verdict":
    text, rc = ("\n".join(args[1:]) + "\n=== %s ===" % args[0]), (0 if args[0] == "GO" else 1)
elif kind == "count":
    text, rc = "checked: %s repositories\n=== GO ===" % args[0], 0
else:
    text, rc = {"nogo": ("checks=1 failed=1\nFAIL planted\n=== NO-GO: 1 check(s) failed ===", 1),
                "lie": ("checks=1 failed=1\n=== GO ===", 1),
                "mute": ("checks=1 failed=0", 0),
                "raw": (" ".join(args), 0),
                "rows": ("\n".join(args), 0)}.get(kind, ("checks=1 failed=0\n=== GO ===", 0))
print(text)
trace = os.environ.get("PB_TRACE")
if trace:
    append_trace(trace, "%s %.6f %.6f\n" % (tag or (args[0] if kind == "trace" else kind), t0, time.time()))
sys.exit(rc)
'''


def fx_write(path, body):
    """A fixture file written as bytes: a text-mode write turns `\\n` into `\\r\\n` on Windows, so `*.crlf\\r\\n` became
    `*.crlf\\r\\r\\n` and the walk checks read red on a fixture, not on the walk (L-8, L-74, L-99, L-116, L-128)."""
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    Path(path).write_bytes(body.encode("utf-8"))


def holds_trailing_space(folder, listdir=os.listdir):
    """Does this file system hold a name that ends in a space? Probed in `folder`, never assumed: Win32 strips the space,
    so the fixture's `trail ` is a file the box cannot hold (L-8, L-22, L-63, L-74, L-99, L-116, L-134)."""
    probe = Path(folder) / "probe "
    try:
        fx_write(probe, "")
        return "probe " in listdir(str(folder))
    finally:
        with contextlib.suppress(OSError):
            probe.unlink()


def walk_fixture(files, ignored, holds):
    """The walk fixture (its files, the ones its rules ignore) as this box can hold it: a name ending in a space left out
    where `holds` is false."""
    drop = set() if holds else {n for n in files if n != n.rstrip(" ")}
    return {k: v for k, v in files.items() if k not in drop}, set(ignored) - drop


def selftest_sections():
    """[(line, title)] of the selftest's `# -- <title>` markers, read from its own source: the units of its line (M1-T68)."""
    try:
        src, first = inspect.getsourcelines(selftest)
    except (OSError, TypeError):
        return []
    out, seen = [], set()
    for k, ln in enumerate(src):
        m = re.match(r"\s*# -- (.+?)[\s-]*$", ln)
        if m:
            title = m.group(1)[:40]
            while title in seen:
                title += "'"
            seen.add(title)
            out.append((first + k, title))
    return out


def selftest(progress=None):
    """A temp root and a fake command per scope: GO clean; every planted violation must redden on its OWN
    reason. Never touches the real logs, the real anchor or the tree it sits in. One line over its sections on a
    terminal, and in `progress` (`selftest --task <ID>`: `<logs_dir>/<ID>.progress`) - never when the runner runs it,
    whose own file names it (M1-T68)."""
    global PROGRESS, SCRATCH_ROOT
    checks, failed, plants = [], [], [0, 0]           # plants: [planted, red]
    sections, at = selftest_sections(), [-1]
    live = Live(len(sections), {t_: None for _l, t_ in sections}, 1, path=progress, head="selftest: ").begin()
    saved_scratch = SCRATCH_ROOT
    saved = {k: os.environ.get(k) for k in ("PB_TASK", "PB_TRACE", "PB_BOX", "GIT_CEILING_DIRECTORIES") + THREAD_VARS}
    for k in THREAD_VARS:                            # an outer arm's share: the cases below start without it (census L-47)
        os.environ.pop(k, None)
    saved_progress, PROGRESS = PROGRESS, False
    real_sampler = None

    def check(name, ok, detail=""):
        checks.append(name)
        if not ok:
            failed.append(f"{name}: {detail}" if detail else name)
        f = sys._getframe(1)                          # the section: the last marker above the line that called
        while f is not None and f.f_code is not selftest.__code__:
            f = f.f_back
        k = max([i for i, (ln, _t) in enumerate(sections) if f is not None and ln <= f.f_lineno] or [-1])
        if k > at[0]:
            if at[0] >= 0:
                live.end(sections[at[0]][1])
            live.start(sections[k][1])
            at[0] = k

    def gone(pid):                                  # the killed child is no process any more (POSIX)
        if os.name == "nt":
            return True
        try:
            os.kill(pid, 0)
        except ProcessLookupError:
            return True
        except PermissionError:
            return False
        return False

    def plant_(name, ok, detail=""):
        plants[0] += 1
        plants[1] += bool(ok)
        check(f"PLANT {name}", ok, detail)

    def forget(recs):                    # every red arm's plant proof void: its `reach` dropped, as before M1-T65
        with contextlib.suppress(OSError):
            rows = [json.loads(x) for x in Path(recs).read_text(encoding="utf-8").splitlines() if x.strip()]
            for r in rows:
                for e in (r.get("scopes") or {}).values() if r.get("mode") == "redarm" else ():
                    if isinstance(e, dict):
                        e.pop("reach", None)
            Path(recs).write_text("".join(json.dumps(r) + "\n" for r in rows), encoding="utf-8")

    def swap_(fn_name, mutant, call):                    # one mutant of this runner, put back whatever happens
        real = globals()[fn_name]
        globals()[fn_name] = mutant
        try:
            return call()
        finally:
            globals()[fn_name] = real

    @contextlib.contextmanager
    def meeting_held(parties=2):
        """`PB_MEET` set for the commands run inside: each waits at a fresh folder until `parties` have come (5 s at most), so
        two side-by-side commands overlap by a meeting, never by a sleep that a slow process start can outlast (L-22, L-120)."""
        keys = ("PB_MEET", "PB_MEET_N", "PB_MEET_WAIT")
        was = {k: os.environ.get(k) for k in keys}
        os.environ.update(PB_MEET=tempfile.mkdtemp(prefix="meet-", dir=str(tmp)), PB_MEET_N=str(parties), PB_MEET_WAIT="5")
        try:
            yield
        finally:
            for k, v in was.items():
                os.environ.pop(k, None) if v is None else os.environ.__setitem__(k, v)

    try:
        with tempfile.TemporaryDirectory(prefix="pb-verify-") as tmpd:
            tmp = Path(tmpd)
            SCRATCH_ROOT = str(tmp / "scratch")              # every campaign here, and its sweep: never the box's own
            (tmp / "scratch").mkdir()
            real_sampler = sample_load                       # the fixture runs read a stub load: a quiet box's sample, never
            stub_load = (0.0, "stub: the selftest's fixture")            # the box's own - on Windows the real one waits a window
            globals()["sample_load"] = lambda osmod=os, win32=win32_load: (
                stub_load if osmod is os and win32 is win32_load else real_sampler(osmod, win32))   # (L-64, L-77)
            os.environ.pop("PB_TASK", None)
            os.environ["PB_BOX"] = "SELFBOX"
            os.environ["GIT_CEILING_DIRECTORIES"] = str(tmp.parent)   # the fixture root is no git checkout
            trace = tmp / "trace.txt"
            os.environ["PB_TRACE"] = str(trace)
            (tmp / "emit.py").write_text(EMIT, encoding="utf-8")
            (tmp / "extra").mkdir()
            (tmp / "extra" / "doc.md").write_text("v1\n", encoding="utf-8")
            py, logs = "{python} -S {emit}", tmp / "logs"
            base_top = {"logs_dir": "logs", "tree_extra": ["extra"], "vars": {"emit": ["emit.py"]}}
            rx = r"(?P<passed>\d+) passed, (?P<failed>\d+) failed"
            clean = {"a": {"cmd": f"{py} go"},
                     "listed": {"cases": ["x", "y"], "case_cmd": f"{py} go {{case}}", "expected": 2},
                     "object": {"cases": {"p": f"{py} go", "q": f"{py} go"}},
                     "found": {"cases_cmd": f"{py} rows u v w", "case_cmd": f"{py} go {{case}}", "expected": 3},
                     "counted": {"cmd": f"{py} count 3", "count": r"checked: (?P<n>\d+) repositories", "expected": 3},
                     "line": {"cmd": f"{py} verdict GO '3 passed, 0 failed, 1 skipped'", "expected": 3},
                     "quoted": {"cmd": f"{py} verdict GO '9 passed, 0 failed, 0 skipped' 'checks=1 failed=0'"},
                     "rx": {"cmd": f"{py} raw '7 passed, 0 failed'", "parse": "regex", "regex": rx},
                     "pyt": {"cmd": f"{py} raw '== 5 passed, 1 skipped in 0.1s =='", "parse": "pytest"},
                     "jst": {"cmd": f"{py} raw 'Tests: 1 skipped, 7 passed, 8 total'", "parse": "jest"},
                     "ext": {"cmd": f"{py} exit 0", "parse": "exit"},
                     "seen": {"cmd": f"{py} seelog {shlex.quote(str(tmp / 'logs' / 'T9.seen.log'))}"},
                     "t1": {"cmd": f"{py} trace t1 0.2"}, "t2": {"cmd": f"{py} trace t2 0.2"},
                     "here": {"cmd": f"{py} go", "box": "selfbox"},
                     "away": {"cmd": f"{py} go", "box": "OTHERBOX"},
                     "later": {"placeholder": "M9-T9", "expected": 0},
                     "alone": {"cmd": f"{py} trace alone 0.01", "exclusive": True}}

            def run_(scopes, *args, task="T9", **top):
                mpath = tmp / "verify.json"
                mpath.write_text(json.dumps({**base_top, **top, "scopes": scopes}), encoding="utf-8")
                out = io.StringIO()
                with contextlib.redirect_stdout(out):
                    rc = main(["--manifest", str(mpath), "--root", str(tmp), "--no-progress"]
                              + (["--task", task] if task else []) + list(args))
                return rc, out.getvalue()

            def red(change, scope, why):
                """the planted scope beside one clean scope -> NO-GO naming the planted one alone, on its reason"""
                rc, out = run_({"ok": clean["a"], **change}, "--all")
                fails = [ln for ln in out.splitlines() if ln.startswith("  ")]
                return (rc == 1 and bool(fails) and all(ln.strip().startswith(f"{scope}:") for ln in fails)
                        and why in out), out[-400:]

            def spans():
                return [(s.split()[0], float(s.split()[1]), float(s.split()[2]))
                        for s in trace.read_text(encoding="utf-8").splitlines()]

            # -- A · the clean fixture: every form counts right, and the run's shape ---------------------------
            trace.write_text("", encoding="utf-8")
            rc, out = run_(clean, "--all", "-j", "4", smoke=f"{py} trace smoke 0.01")
            got = {ln.split()[0]: ln.split()[1] for ln in out.splitlines() if len(ln.split()) > 1}
            check("clean fixture: --all GO, exit 0", rc == 0 and out.rstrip().endswith("=== GO ==="), out[-600:])
            check("counts per scope: a list 2 · an object 2 · cases_cmd 3 · count 3 · a counts line 3+1 skip · one quoted "
                  "further up 1 · regex 7 · pytest 5+1 skip · jest 7+1 skip · exit 1 · the smoke 1",
                  all(got.get(n) == c for n, c in (("listed", "2/0/0"), ("object", "2/0/0"), ("found", "3/0/0"),
                                                   ("counted", "3/0/0"), ("line", "3/0/1"), ("quoted", "1/0/0"), ("rx", "7/0/0"),
                                                   ("pyt", "5/0/1"), ("jst", "7/0/1"), ("ext", "1/0/0"),
                                                   ("smoke", "1/0/0"))), got)
            check("a placeholder prints SKIP, counts nowhere, opens no log",
                  re.search(r"^later +SKIP \(placeholder until M9-T9\)$", out, re.M) is not None
                  and not (logs / "T9.later.log").exists(), out)
            check("a scope bound to this box runs; one bound to another reads `owed on`, never NO-GO, opens no log",
                  got.get("here") == "1/0/0" and re.search(r"^away +owed on OTHERBOX", out, re.M) is not None
                  and "1 owed" in out and not (logs / "T9.away.log").exists(), out)
            check("each scope's log is open before its command starts (`seen` read its own header last)",
                  got.get("seen") == "1/0/0" and all((logs / f"T9.{n}.log").is_file()
                                                     for n in clean if n not in ("later", "away")), got.get("seen"))
            check("no part file is left beside a log", not list(logs.glob("*.part")), list(logs.glob("*.part")))
            sp = spans()
            last = {s[0]: s for s in sp if s[0] in ("alone", "smoke")}
            check("the exclusive scope ran alone after the rest, the smoke last",
                  len(last) == 2 and last["alone"][1] >= max(s[2] for s in sp if s[0] not in last)
                  and last["smoke"][1] >= last["alone"][2], sp)
            recs = [json.loads(ln) for ln in (logs / "loop_times.jsonl").read_text(encoding="utf-8").splitlines()]
            check("loop_times.jsonl: one line per run, with the box and the interpreter",
                  len(recs) == 1 and RECORD_KEYS | {"box", "python", "load_source", "cases"} <= set(recs[0])
                  and recs[0]["box"] == "SELFBOX" and recs[0]["python"] == PYTHON and recs[0]["mode"] == "all"
                  and recs[0]["verdict"] == "GO" and recs[0]["scopes"]["later"]["verdict"] == "SKIP"
                  and recs[0]["scopes"]["away"]["verdict"] == "OWED", recs)
            check("the record's cases match the scopes'",
                  recs[0]["cases"] == sum(s.get("passed", 0) + s.get("failed", 0) for s in recs[0]["scopes"].values()))
            trace.write_text("", encoding="utf-8")
            rc, out = run_({"a": clean["a"], "t1": {"cmd": f"{py} trace t1 0.1"}, "t2": {"cmd": f"{py} trace t2 0.1"}},
                           "--all", "--serial")
            sp = sorted(spans(), key=lambda s: s[1])
            check("--serial: no two commands overlap",
                  rc == 0 and len(sp) == 3 and all(b[1] >= x[2] for x, b in zip(sp, sp[1:])), sp)

            def stub_read():                        # one fixture run -> its record read the stub sample (census L-64, L-77)
                run_({"a": clean["a"]}, "--all", "--force")
                r = json.loads((logs / "loop_times.jsonl").read_text(encoding="utf-8").splitlines()[-1])
                return r.get("load") == stub_load[0] and r.get("load_source") == stub_load[1]
            check("the fixture runs read the stub sample: the record's load and its source are the stub's", stub_read())
            plant_("`load_stub_off`: the real sampler left in for the fixture run - red, the record holds this box's own reading",
                   not swap_("sample_load", real_sampler, stub_read))

            def pool_overlap(jobs, meet=False):
                """two shared scopes alone in a pool of `jobs`: did the pool's own stamps (a unit's start taken before its
                command is spawned, its end after it exits) overlap? Neither queue position nor a slow process start can
                move it - the two units are the whole queue (census L-151, L-133)."""
                mpath = tmp / "pool.json"
                mpath.write_text(json.dumps({**base_top, "scopes": {"t1": {"cmd": f"{py} trace t1 0.3"},
                                                                     "t2": {"cmd": f"{py} trace t2 0.3"}}}), encoding="utf-8")
                with contextlib.redirect_stdout(io.StringIO()), (meeting_held() if meet else contextlib.nullcontext()):
                    res = cmd_run(load_manifest(mpath), build_parser().parse_args(["--all", "--force", "--task", "T9", "-j", str(jobs)]),
                                  tmp, mpath)
                rows = {r["scope"]: r for r in res["data"]["rows"]}
                a, b = rows["t1"], rows["t2"]
                return is_num(a["started"]) and is_num(b["started"]) and a["started"] < b["ended"] and b["started"] < a["ended"]
            check("two shared scopes ran at the same time: the pool's own stamps, in a pool of two, the commands meeting (L-22)",
                  pool_overlap(2, True))
            plant_("`pool_of_one`: the same two scopes in a pool of one - red, the second starts after the first ends",
                   not pool_overlap(1))

            # -- longest first (census L-32): the order the shared units are submitted in, never the order they are printed in
            with open(logs / "loop_times.jsonl", "a", encoding="utf-8") as fh:        # what this box last measured (injected)
                fh.write(json.dumps({"ts": stamp(), "task": "LF", "mode": "all", "seconds": 9.1, "verdict": "GO", "tree": None,
                                     "box": "SELFBOX", "scopes": {"lf_short": {"verdict": "GO", "seconds": 0.1},
                                                                  "lf_long": {"verdict": "GO", "seconds": 9.0}}}) + "\n")
            lf_scopes = {n: {"cmd": f"{py} trace {n} 0.05"} for n in ("lf_short", "lf_long", "lf_new")}

            def lf_run():
                trace.write_text("", encoding="utf-8")
                rc_, out_ = run_(lf_scopes, "--all", "--force", "-j", "1")
                return rc_, out_, [x[0] for x in sorted(spans(), key=lambda x: x[1])]
            rc_l, out_l, order_l = lf_run()
            check("longest first: a scope no record names first, then the longest, the shortest last; one worker",
                  rc_l == 0 and order_l == ["lf_new", "lf_long", "lf_short"], order_l)
            check("... the lines stay in declared order",
                  0 <= out_l.find("lf_short  ") < out_l.find("lf_long  ") < out_l.find("lf_new  "), out_l[-400:])
            check("schedule_order: ties keep the manifest's order, a unit with no record sorts first",
                  [u[1] for u in schedule_order([(None, "a"), (None, "b"), (None, "c"), (None, "d")],
                                                {"a": 1.0, "b": 1.0, "c": None, "d": 2.0})] == ["c", "d", "a", "b"])
            _rc, _out, order_m = swap_("schedule_order", lambda todo, _est: list(todo), lf_run)
            plant_("`R3_manifest_order`: the units submitted in manifest order again - red, the longest starts second",
                   order_m != ["lf_new", "lf_long", "lf_short"], order_m)

            # -- B · plants: each beside a clean scope, each NO-GO on its own reason -------------------------
            with socket.socket() as held:
                held.bind(("127.0.0.1", 0))
                held.listen(1)
                port = held.getsockname()[1]
                for name, change, scope, why in (
                        ("failed=1", {"a": {"cmd": f"{py} nogo"}}, "a", "1 failed"),
                        ("a scope that ran zero cases", {"rx": {**clean["rx"], "cmd": f"{py} raw '0 passed, 0 failed'"}},
                         "rx", "zero passed"),
                        ("`count` reads 0", {"counted": {**clean["counted"], "expected": 0, "cmd": f"{py} count 0"}},
                         "counted", "zero passed"),
                        ("`count` reads fewer than expected", {"counted": {**clean["counted"], "cmd": f"{py} count 2"}},
                         "counted", "2 case(s) < expected 3"),
                        ("`cases_cmd` loses a case", {"found": {**clean["found"], "cases_cmd": f"{py} rows u v"}},
                         "found", "2 case(s) < expected 3"),
                        ("`cases_cmd` prints an id with a space", {"found": {**clean["found"],
                                                                            "cases_cmd": f"{py} rows u 'v w' x"}},
                         "found", "printed a bad id 'v w'"),
                        ("the last counts line wins", {"line": {"cmd": f"{py} verdict GO '  -> 5 passed, 0 failed, 0 skipped' "
                                                                       f"'0 passed, 1 failed, 0 skipped'"}}, "line", "1 failed"),
                        ("a GO line with exit 1", {"a": {"cmd": f"{py} lie"}}, "a", "says GO but the exit code is 1"),
                        ("no verdict line", {"a": {"cmd": f"{py} mute"}}, "a", "no `=== GO ===`"),
                        ("its own NO-GO", {"a": {"cmd": f"{py} verdict 'NO-GO: foreign stack' 'checks=4 failed=0'"}},
                         "a", "foreign stack"),
                        ("a pytest failure", {"pyt": {**clean["pyt"], "cmd": f"{py} raw '== 1 failed, 4 passed in 0.2s =='"}},
                         "pyt", "1 failed"),
                        ("a jest failure", {"jst": {**clean["jst"], "cmd": f"{py} raw 'Tests: 1 failed, 4 passed, 5 total'"}},
                         "jst", "1 failed"),
                        ("a regex failure", {"rx": {**clean["rx"], "cmd": f"{py} raw '3 passed, 2 failed'"}}, "rx", "2 failed"),
                        ("an exit parser's exit 2", {"ext": {"cmd": f"{py} exit 2", "parse": "exit", "good": "exit 0"}},
                         "ext", "exit 2, want: exit 0"),
                        ("a busy free port", {"a": {"cmd": f"{py} marker", "free_ports": [port]}}, "a", f"NOT RUN (:{port}"),
                        ("a command not on PATH", {"a": {"cmd": "no-such-command-pb-verify --x"}}, "a", "not started")):
                    ok, detail = red(change, scope, why)
                    plant_(name, ok, detail)
                check("a busy port's command never ran, its holder untouched",
                      not (tmp / "ran.marker").exists() and held.fileno() != -1)
            t0 = time.monotonic()
            ok, detail = red({"a": {"cmd": f"{py} sleep 20", "timeout_s": 0.2}}, "a", "timed out after 0.2 s")
            plant_("a command that hangs: killed at its timeout, its log kept",
                   ok and time.monotonic() - t0 < 10 and "exit=timeout" in (logs / "T9.a.log").read_text(encoding="utf-8")
                   and gone(int((tmp / "sleep.pid").read_text())), detail)
            rc, out = run_({"later": clean["later"]}, "--all")
            plant_("nothing but placeholders: zero passed in total", rc == 1 and "zero passed in total" in out, out[-300:])

            # -- B2 · a waived case (M1-D6): `=== NOT RUN (waived ...) ===`, exit 1, is listed, never a pass or a fail ---
            wv = f"{py} verdict 'NOT RUN (waived at RL-9)' 'checks: 5 · failed: 0 · waived: 1'"
            wscope = {"w": {"cases": {"p": f"{py} go", "q": f"{py} go", "r": wv}, "expected": 3}}
            rc, out = run_(wscope, "--all")
            recs = [json.loads(ln) for ln in (logs / "loop_times.jsonl").read_text(encoding="utf-8").splitlines()]
            check("a waived case beside two GO: the scope GO on 3 expected, 2/0/0 and `1 waived` on its line, the case "
                  "named, the counts line `, 1 waived`, the record's `waived`",
                  rc == 0 and re.search(r"^w +2/0/0 .*GO · 1 waived$", out, re.M) is not None
                  and "waived: w · w[r] (waived at RL-9)" in out and "0 skipped, 1 waived · " in out
                  and recs[-1]["scopes"]["w"].get("waived") == ["w[r] (waived at RL-9)"], out[-600:])
            plant_("a mutant that reads no waiver: the same scope NO-GO (the waiver is the runner's reading, not luck)",
                   swap_("waiver", lambda sc, text, rc: None, lambda: run_(wscope, "--all"))[0] == 1)
            for name, change, scope, why in (
                    ("a waiver with exit 0", {"a": {"cmd": f"{py} raw '=== NOT RUN (waived at RL-9) ==='"}},
                     "a", "says NOT RUN (waived at RL-9) but the exit code is 0"),
                    ("a NOT RUN that is no waiver", {"a": {"cmd": f"{py} verdict 'NOT RUN (no torch)'"}},
                     "a", "no `=== GO ===`"),
                    ("a waiver, then a NO-GO line: the last decides",
                     {"a": {"cmd": f"{py} verdict 'NO-GO: late' '=== NOT RUN (waived at RL-9) ==='"}}, "a", "late"),
                    ("a waiver does not stand in for a missing case",
                     {"w": {**wscope["w"], "expected": 4}}, "w", "3 case(s) < expected 4 (1 waived)"),
                    ("every case waived: zero passed", {"a": {"cmd": wv}}, "a", "zero passed")):
                ok, detail = red(change, scope, why)
                plant_(name, ok, detail)

            # -- B3 · verdicts and counts (M1-T37h): a count read whole, NOT RUN with its fix, a floor read and never typed
            def cread(sc, text, rc):                  # the runner's own read of one output, through the real `parse`
                return parse(sc, text, rc)
            vit = {"count": r"(?P<n>\d+) passed"}
            grp = {"count": r"(?P<n>\d+) checks(?: / (?P<f>\d+) failures?)?(?: / (?P<k>\d+) skips?)?"}
            fixtures = (   # (what, scope, output, exit, the counts it reads, a reason it must carry or None)
                ("vitest red, `4 failed | 272 passed (276)` (census L-123)", vit,
                 "Tests  4 failed | 272 passed (276)\n=== NO-GO: 4 failed ===", 1, (272, 4, 0), "its own verdict"),
                ("vitest green with skips, `272 passed | 3 skipped (275)`", vit,
                 "Tests  272 passed | 3 skipped (275)\n=== GO ===", 0, (272, 0, 3), None),
                ("`checks=5 failed=0` under GO: the pattern's own n", {"count": r"checks=(?P<n>\d+)"},
                 "checks=5 failed=0\n=== GO ===", 0, (5, 0, 0), None),
                ("`passed=128 failed=1` under NO-GO (census L-138)", {"count": r"passed=(?P<n>\d+)"},
                 "passed=128 failed=1 skipped=0\n=== NO-GO: 1 failed ===", 1, (128, 1, 0), "its own verdict"),
                ("named groups: skips alone under NO-GO (census L-20)", grp,
                 "2319 checks / 2 skips\n=== NO-GO: 2 skips ===", 1, (2319, 0, 2), "its own verdict"),
                ("named groups: failures and skips", grp,
                 "2319 checks / 6 failures / 2 skips\n=== NO-GO: 6 failures ===", 1, (2313, 6, 2), "its own verdict"),
                ("named groups: a GO over a skip it names is red", grp,
                 "908 checks / 2 skips\n=== GO ===", 0, (908, 0, 2), "its verdict says GO"),
                ("words: a GO over a failure the line names is red", vit,
                 "Tests  1 failed | 9 passed (10)\n=== GO ===", 0, (9, 1, 0), "its verdict says GO"),
                ("a line with no count word keeps n: GO the cases", {"count": r"checked: (?P<n>\d+) repositories"},
                 "checked: 31 repositories\n=== GO ===", 0, (31, 0, 0), None),
                ("... and NO-GO (0, n, 0), as before", {"count": r"checked: (?P<n>\d+) repositories"},
                 "checked: 31 repositories\n=== NO-GO: 3 plans ===", 1, (0, 31, 0), "its own verdict"))

            def fixtures_read():
                bad = []
                for what, sc, text, rc_, want, why in fixtures:
                    got_c, got_r = cread(sc, text, rc_)
                    if got_c != want or (why is None) != (not got_r) or (why and not any(why in r for r in got_r)):
                        bad.append(f"{what}: read {got_c} {got_r}")
                return bad
            check("count fixtures: each line read whole - vitest red 272/4/0, a green with skips 272/0/3, `checks=5` 5/0/0, "
                  "`passed=128 failed=1` 128/1/0, the named groups, a GO over a failure or a skip red", not fixtures_read(),
                  fixtures_read())

            class NoGroups:                           # a match whose `f` / `k` groups the reader is not shown
                def __init__(self, m):
                    self.m = m

                def group(self, k):
                    return self.m.group(k)

                def groupdict(self):
                    return {k: v for k, v in self.m.groupdict().items() if k not in ("f", "k")}

                def start(self):
                    return self.m.start()

                def end(self):
                    return self.m.end()
            real_cr = count_read
            plant_("`unit_skips_unread`: the pattern's `f` / `k` groups not read - red, a skip-bearing line reads 0 passed",
                   bool(swap_("count_read", lambda m, text, own: real_cr(NoGroups(m), text, own), fixtures_read)))
            plant_("`count_words_unread`: the matched line's own words not read - red, vitest's line reads 0 passed, 272 failed",
                   bool(swap_("count_read", lambda m, text, own: real_cr(m, "", own), fixtures_read)))
            rc, out = run_({"vt": {"cmd": f"{py} verdict 'NO-GO: 4 failed' 'Tests  4 failed | 272 passed (276)'", **vit}}, "vt")
            check("through a run: the scope line reads 272/4/0 NO-GO, the counts line 272 passed, 4 failed",
                  rc == 1 and re.search(r"^vt +272/4/0 .*NO-GO", out, re.M) is not None
                  and "verify: 272 passed, 4 failed, 0 skipped" in out, out[-400:])

            # an owed-only run (census L-21): NOT RUN, exit 1, never `zero passed in total`
            def owed_only():
                rc_, out_ = run_({"away": clean["away"], "away2": {"cmd": f"{py} go", "box": "OTHERBOX"}}, "away", "away2")
                last = out_.rstrip().splitlines()[-1]
                rec_ = json.loads((logs / "loop_times.jsonl").read_text(encoding="utf-8").splitlines()[-1])
                return (rc_ == 1 and last == "=== NOT RUN: owed on OTHERBOX (this box: SELFBOX) - run it there; not run here, "
                        "never green ===" and "zero passed" not in out_ and rec_["verdict"] == "NOT RUN"), out_[-400:]
            ok, detail = owed_only()
            check("a run whose every scope is owed to another box: `=== NOT RUN: owed on OTHERBOX ... ===`, exit 1, the "
                  "record's verdict NOT RUN, no `zero passed`", ok, detail)
            real_end = not_run_end
            plant_("`owed_only_off`: the owed-only ending dropped - red, the run reads NO-GO: zero passed in total",
                   not swap_("not_run_end", lambda runs, failures, passed, box: real_end(
                       [sr for sr in runs if not sr.owed] or runs[:0], failures, passed, box), owed_only)[0])
            rc, out = run_({"away": clean["away"], "a": clean["a"]}, "away", "a")
            check("... an owed scope beside a GO one: GO, as before", rc == 0 and out.rstrip().endswith("=== GO ==="), out[-300:])

            # a scope that cannot start here (N-20): `needs` unmet - NOT RUN (<why>) and its fix, never NO-GO, never 0 cases
            with socket.socket() as probe_s:
                probe_s.bind(("127.0.0.1", 0))
                down = probe_s.getsockname()[1]                # bound, never listening: nothing answers there
                fix = "python3 tools/pb/launch.py up"
                web = {"cmd": f"{py} marker", "needs": [{"port": down, "fix": fix}]}

                def stack_down():
                    rc_, out_ = run_({"web": web, "a": clean["a"]}, "web", "a")
                    rec_ = json.loads((logs / "loop_times.jsonl").read_text(encoding="utf-8").splitlines()[-1])
                    why_ = f"cannot start here: nothing answers on :{down} - its stack is down"
                    return (rc_ == 1 and re.search(rf"^web +NOT RUN \({re.escape(why_)}\) - fix: {re.escape(fix)}$", out_, re.M)
                            is not None and out_.rstrip().splitlines()[-1] == f"=== NOT RUN: web ({why_}) - fix: {fix} ==="
                            and "NO-GO" not in out_ and "1 NOT RUN" in out_ and not (tmp / "ran.marker").exists()
                            and rec_["verdict"] == "NOT RUN" and rec_["scopes"]["web"] == {"verdict": "NOT RUN", "reason": why_,
                                                                                         "fix": fix}
                            and "fingerprint" not in json.dumps(rec_["scopes"]["web"])), out_[-500:]
                ok, detail = stack_down()
                check("a scope whose stack is down, beside a GO one: its line `NOT RUN (... its stack is down) - fix: <line>`, "
                      "its command never started, the run `=== NOT RUN: ... ===` exit 1 - the claim does not pass for it",
                      ok, detail)
                plant_("a `NOT RUN` read as a pass: the NOT RUN ending dropped - red, the run reads GO over a scope that "
                       "never started", not swap_("not_run_end", lambda runs, failures, passed, box: None, stack_down)[0])
                rc, out = run_({"web": web, "z": {"cmd": f"{py} raw '0 passed, 0 failed'", "parse": "regex", "regex": rx}},
                               "web", "z")
                check("... beside a scope that passed zero: NO-GO, zero passes stays NO-GO - a red wins over NOT RUN",
                      rc == 1 and out.rstrip().splitlines()[-1].startswith("=== NO-GO: z: zero passed"), out[-300:])
                rc, out = run_({"web": web}, "web")
                check("... alone: NOT RUN, exit 1 - never GO, never `0 passed` read as a pass",
                      rc == 1 and out.rstrip().splitlines()[-1].startswith("=== NOT RUN: web (") and "GO ===" not in out,
                      out[-300:])
                probe_s.listen(1)                              # the stack up: the scope runs
                rc, out = run_({"web": {**web, "cmd": f"{py} go"}}, "web")
                check("... its stack up: it runs, GO", rc == 0 and re.search(r"^web +1/0/0 .*GO", out, re.M) is not None,
                      out[-300:])
            rc, out = run_({"mdl": {"cmd": f"{py} go", "needs": [{"path": "models/w.bin", "fix": "python3 x.py fetch"}]}}, "mdl")
            check("a `path` need: absent - NOT RUN (models/w.bin is not on this box) with its fix",
                  rc == 1 and "NOT RUN (cannot start here: models/w.bin is not on this box) - fix: python3 x.py fetch" in out,
                  out[-300:])
            for bad_need, want in (({"port": 0, "fix": "x"}, "`needs` is a list"), ({"port": 1}, "`needs` is a list"),
                                   ({"port": 1, "path": "a", "fix": "x"}, "`needs` is a list"),
                                   ({"path": "../x", "fix": "x"}, "`needs` is a list"),
                                   ({"port": 1, "fix": "x", "why": "y"}, "`needs` is a list")):
                rc, out = run_({"bn": {"cmd": f"{py} go", "needs": [bad_need]}}, "bn")
                check(f"a bad `needs` entry {bad_need!r}: the scope NOT RUN on the manifest, named", want in out, out[-300:])

            # a floor read from the last clean run where the manifest types no `expected` (N-11)
            fl = {"cases_cmd": f"{py} rows u v w", "case_cmd": f"{py} go {{case}}"}
            rc, out = run_({"fl": fl}, "fl", "--force")
            check("no `expected`, no clean run yet: the scope runs on `zero passed` alone - GO, 3 cases",
                  rc == 0 and re.search(r"^fl +3/0/0 .*GO", out, re.M) is not None, out[-300:])
            fl2 = {**fl, "cases_cmd": f"{py} rows u v"}
            rc, out = run_({"fl": fl2}, "fl", "--force")
            check("a case removed: red below the floor read from that clean run - `2 case(s) < expected 3 (the floor read "
                  "from the last clean run, <ts> by T9 ...)`",
                  rc == 1 and "2 case(s) < expected 3 (the floor read from the last clean run, " in out and " by T9 - no `expected` "
                  "typed)" in out, out[-400:])

            def floor_holds():                         # the next run reads below its floor - never a new and lower one
                rc_, out_ = run_({"fl": fl2}, "fl", "--force")
                return rc_ == 1 and "2 case(s) < expected 3" in out_, out_[-300:]
            ok, detail = floor_holds()
            check("... run again: still red at 3 - the floor never follows a bad run down", ok, detail)
            real_floor = clean_floor

            def floor_any(name, logs_, box, recs=None):   # the newest whole run's count, clean or not
                for r in green_recs(logs_) if recs is None else recs:
                    e = (r.get("scopes") or {}).get(name) if r.get("box") == box else None
                    if isinstance(e, dict) and is_int(e.get("passed")) and r.get("mode") not in ("case", "redarm"):
                        return e["passed"] + int(e.get("failed") or 0), f"{r.get('ts', '?')} by {r.get('task', '?')}"
                return real_floor(name, logs_, box, recs)
            plant_("a floor read from a red run: the floor follows the bad run down - red, the next run reads GO at 2",
                   not swap_("clean_floor", floor_any, floor_holds)[0])
            rc, out = run_({"fl": {**fl2, "expected": 2}}, "fl", "--force")
            check("a typed `expected` wins over the floor: 2 typed, 2 cases - GO", rc == 0, out[-300:])
            rc, out = run_({"fl": fl2}, "fl", "--case", "u", "--force")
            check("a `--case` run reads 1, never the floor", rc == 0, out[-300:])
            rc, out = run_({"fl": fl2, "ty": {"cmd": f"{py} go", "expected": 1}}, "list")
            check("`list`: a scope with no `expected` says where it is read from, a typed one its number",
                  re.search(r"^fl .*expected from the last clean run", out, re.M) is not None
                  and re.search(r"^ty .*expected 1\b", out, re.M) is not None, out[-400:])

            # -- C · a kept manifest, read as far as it can be: a note is a note; a scope this runner cannot read
            #    whole is NOT RUN, named, never run, while the rest run - and the loop is not complete -----------
            tr = lambda n: f"{py} trace {n} 0"  # noqa: E731
            planted = {   # scope -> (its definition, what its NOT RUN line names): each a shape the fleet's manifests hold
                "f_env": ({"cmd": tr("f_env"), "env": {"OLLAMA_HOST": "http://127.0.0.1:1"}}, "unknown key `env`"),
                "f_lane": ({"cmd": tr("f_lane"), "lane": "gpu", "vram_mib": 1024}, "unknown keys `lane`, `vram_mib`"),
                "f_inject": ({"cmd": tr("f_inject"), "inject": ["p"], "inject_cmd": "{python} x.py"}, "`inject_cmd`"),
                "f_requires": ({"cmd": tr("f_requires"), "requires": [{"port_free": 5630}]}, "unknown key `requires`"),
                "f_arms": ({"cmd": tr("f_arms"), "arms": {"--red-leak": "split"}}, "unknown key `arms`"),
                "f_covers": ({"cmd": tr("f_covers"), "covers": ["src/*.py"]}, "unknown key `covers`"),
                "v_parse": ({"cmd": tr("v_parse"), "parse": "unittest"}, "`parse` is one of"),
                "v_exclusive": ({"cmd": tr("v_exclusive"), "exclusive": "gpu"}, "`exclusive` is true or false"),
                "v_rerun": ({"cmd": tr("v_rerun"), "rerun": "yes"}, "`rerun` is true or false"),
                "v_outside": ({"cmd": tr("v_outside"), "outside": "yes"}, "`outside` is true or false"),
                "v_placeholder": ({"placeholder": "M9", "cmd": tr("v_placeholder")}, "a placeholder runs nothing"),
                "v_nocmd": ({"parse": "gonogo"}, "needs exactly one of"),
                "v_regex": ({"cmd": tr("v_regex"), "parse": "regex", "regex": r"(\d+) ok"}, "has no (?P<passed>"),
                "v_casecmd": ({"cmd": tr("v_casecmd"), "case_cmd": f"{py} x"}, "holds `{case}`"),
                "v_plant": ({"cmd": tr("v_plant"), "plants": [{"id": "p"}]}, "a plant is"),
                "v_paths": ({"cmd": tr("v_paths"), "paths": "src/*.py"}, "`paths` is a list"),
                "smoke": ({"cmd": tr("smoke")}, "a scope name is lowercase"),
                "t_placehoder": ({"cmd": tr("t_placehoder"), "placehoder": "M9"}, "`placehoder` (did you mean `placeholder`?)"),
                "t_expcted": ({"cmd": tr("t_expcted"), "expcted": 3}, "`expcted` (did you mean `expected`?)"),
                # the forms DEC-8 takes in (M1-T37a), each misspelt or mis-valued, and the forms it leaves, each by name
                "t_arms": ({"cmd": tr("t_arms"), "arms_at_onc": 2}, "`arms_at_onc` (did you mean `arms_at_once`?)"),
                "t_manual": ({"cmd": tr("t_manual"), "manul": "jira"}, "`manul` (did you mean `manual`?)"),
                "t_pcmd": ({"cmd": tr("t_pcmd"), "plants": [{"id": "p", "patch": "p.patch", "cmnd": f"{py} go"}]},
                           "plant `p`: unknown key `cmnd` (did you mean `cmd`?)"),
                "t_pexp": ({"cmd": tr("t_pexp"), "plants": [{"id": "p", "patch": "p.patch", "cmd": f"{py} go", "expcted": 2}]},
                           "plant `p`: unknown key `expcted` (did you mean `expected`?)"),
                "v_arms": ({"cmd": tr("v_arms"), "arms_at_once": 0}, "`arms_at_once` is an integer >= 1"),
                "v_armsb": ({"cmd": tr("v_armsb"), "arms_at_once": True}, "`arms_at_once` is an integer >= 1"),
                "v_manual": ({"cmd": tr("v_manual"), "manual": " "}, "`manual` names the lane that runs it"),
                "v_pcase": ({"cmd": tr("v_pcase"), "case_cmd": f"{py} go {{case}}",
                             "plants": [{"id": "p", "patch": "p.patch", "case": "x", "cmd": f"{py} go"}]},
                            "never goes with a `case`"),
                "v_pexp": ({"cmd": tr("v_pexp"), "plants": [{"id": "p", "patch": "p.patch", "cmd": f"{py} go", "expected": 0}]},
                           "a plant's `expected` is a whole number > 0"),
                "v_pexpo": ({"cmd": tr("v_pexpo"), "plants": [{"id": "p", "patch": "p.patch", "expected": 2}]},
                            "`expected` goes with the plant's own `cmd`"),
                "v_pempty": ({"cmd": tr("v_pempty"), "plants": [{"id": "p", "patch": "p.patch", "cmd": " "}]},
                             "a non-empty string"),
                "v_pcases": ({"cases": ["x"], "case_cmd": f"{py} go {{case}}",
                              "plants": [{"id": "p", "patch": "p.patch", "cmd": f"{py} go"}]}, "belongs to a scope with a `cmd`"),
                "f_inplace": ({"cmd": tr("f_inplace"), "plants": [{"id": "p", "cmd": f"{py} go --inject p"}]},
                              "the in-place plant"),
                "f_before": ({"cmd": tr("f_before"), "exclusive": True, "before_parallel": True}, "`before_parallel` is not taken"),
                "f_jobs": ({"cmd": tr("f_jobs"), "redarm_jobs": 2}, "`redarm_jobs` is spelt `arms_at_once` here"),
                "f_owner": ({"cmd": tr("f_owner"), "owner": "lead"}, "`owner` is spelt `manual: \"<lane>\"` here"),
                "f_all": ({"cmd": tr("f_all"), "all": False}, "`all: false` is spelt `manual: \"<lane>\"` here"),
                # a scope's `scratch_include` (M1-T37b): files only, never a secret
                "t_incl": ({"cmd": tr("t_incl"), "scratch_includ": ["a.cfg"]}, "`scratch_includ` (did you mean `scratch_include`?)"),
                "v_inclglob": ({"cmd": tr("v_inclglob"), "scratch_include": ["cfg/*.json"]}, "never a folder, a glob"),
                "v_incldir": ({"cmd": tr("v_incldir"), "scratch_include": ["milestones/"]}, "never a folder, a glob"),
                "v_inclout": ({"cmd": tr("v_inclout"), "scratch_include": ["../x.txt"]}, "never a folder, a glob"),
                "v_inclsec": ({"cmd": tr("v_inclsec"), "scratch_include": ["cfg/.env"]}, "names a secret file")}
            noted = {"cmd": tr("noted"), "desc": "what it checks", "why": "w", "hint": "h", "reason": "r", "note": "n",
                     "_expected": 99, "_timeout_s": 0.001, "_inject": ["p"], "_": ["a", "b"]}
            trace.write_text("", encoding="utf-8")
            rc, out = run_({"ok": {"cmd": tr("ok")}, "noted": noted, **{n: d for n, (d, _w) in planted.items()}}, "--all")
            ran_, fails = {s[0] for s in spans()}, [ln.strip() for ln in out.splitlines() if ln.startswith("  ")]
            for n, (_d, why) in planted.items():
                line = next((ln for ln in out.splitlines() if re.match(rf"{n} +NOT RUN \(", ln)), "")
                plant_(f"a kept manifest's `{n}`: NOT RUN, named on its line, never run, --all NO-GO on it",
                       why in line and n not in ran_ and any(f.startswith(f"{n}: NOT RUN (") for f in fails), line or out[-300:])
            plant_("notes (`_` keys, desc, why, hint, reason, note) read, never acted on: `_expected: 99`, `_timeout_s` "
                   "aside, the scope ran GO on its one case", re.search(r"^noted +1/0/0 .*GO$", out, re.M) is not None, out[-600:])
            check("a kept manifest: the scopes it understands ran; each NOT RUN scope counted, no log opened for it",
                  rc == 1 and ran_ == {"ok", "noted"} and len(fails) == len(planted) and f"{len(planted)} NOT RUN" in out
                  and not (logs / "T9.f_env.log").exists(), (ran_, fails[:3]))
            trace.write_text("", encoding="utf-8")
            rc, out = run_({"ok": {"cmd": tr("ok")}}, "--all", _comment="a note", note="a note too",
                           **{"//": "a comment", "lanes": {"gpu": "GPU 0"}, "timeout_scale": 3})
            warns = [ln for ln in out.splitlines() if ln.startswith("WARN ")]
            plant_("unknown top-level keys: one WARN line each, named, the verdict not moved; a top-level note: none",
                   rc == 0 and len(warns) == 3 and all(any(f"`{k}`" in x for x in warns) for k in ("//", "lanes", "timeout_scale"))
                   and "_comment" not in out, warns or out[-300:])
            trace.write_text("", encoding="utf-8")
            rc, out = run_({"ok": {"cmd": tr("ok")}}, "--all", smoke={"posix": tr("smk"), "nt": tr("smk")})
            plant_("a `smoke` object (a known key, a bad value): the smoke NOT RUN, named, never run; the scopes ran; "
                   "--all NO-GO", rc == 1 and re.search(r"^smoke +NOT RUN \(`smoke` is a command or null\)", out, re.M) is not None
                   and {s[0] for s in spans()} == {"ok"} and "smoke: NOT RUN" in out, out[-400:])
            trace.write_text("", encoding="utf-8")
            rc, out = run_({"t1": {"cmd": f"{py} trace t1 0.1"}, "t2": {"cmd": f"{py} trace t2 0.1"}}, "--all", jobs_cap="8")
            sp = sorted(spans(), key=lambda s: s[1])
            plant_("`jobs_cap` \"8\" (a string): NOT RUN, named - one command at a time, never eight at once",
                   rc == 0 and "NOT RUN (`jobs_cap` is an integer >= 1)" in out and " jobs 1 " in out and len(sp) == 2
                   and sp[1][1] >= sp[0][2], sp)
            trace.write_text("", encoding="utf-8")
            rc, out = run_({"ok": {"cmd": tr("ok")}}, "--all", logs_dir="milestones/{tenant}/logs")
            plant_("`logs_dir` holding `{tenant}` (a placeholder nothing fills): the run refused, named - nothing ran, no "
                   "`{tenant}` folder", rc == 1 and "`logs_dir` holds `{tenant}`" in out and not trace.read_text(encoding="utf-8")
                   and not (tmp / "milestones").exists(), out[-300:])
            rc, out = run_({"ok": {"cmd": tr("ok")}}, "list", logs_dir="milestones/{tenant}/logs")
            check("... while `list` reads the scopes, the logs named NOT RUN", rc == 0 and "NOT RUN (`logs_dir` holds" in out, out[-300:])
            for name, text, why in (("a manifest that is not JSON", "{ not json", "JSONDecodeError"),
                                    ("a manifest with no `scopes`", json.dumps(dict(base_top, _note="x")), "`scopes` is missing")):
                (tmp / "verify.json").write_text(text, encoding="utf-8")
                trace.write_text("", encoding="utf-8")
                with contextlib.redirect_stdout(io.StringIO()) as buf:
                    rc = main(["--manifest", str(tmp / "verify.json"), "--root", str(tmp), "--no-progress", "--task", "T9", "--all"])
                plant_(f"{name}: refused whole, nothing run", rc == 1 and why in buf.getvalue()
                       and not trace.read_text(encoding="utf-8"), buf.getvalue()[-300:])
            mixed = {"ok": {"cmd": tr("ok")}, "gpu": {"cmd": tr("gpu"), "case_cmd": f"{py} go {{case}}", "lane": "gpu"}}
            trace.write_text("", encoding="utf-8")
            rc, out = run_(mixed, "ok", "gpu")
            plant_("a scoped run is judged on the scopes it ran: `ok` GO, `gpu` NOT RUN on its line and counted, never run",
                   rc == 0 and re.search(r"^gpu +NOT RUN \(unknown key `lane`\)", out, re.M) is not None
                   and "1 NOT RUN" in out and {s[0] for s in spans()} == {"ok"}, out[-300:])
            rc, out = run_(mixed, "gpu")
            plant_("a scoped run of a NOT RUN scope alone: NO-GO, nothing ran",
                   rc == 1 and "every scope named is NOT RUN" in out, out[-300:])
            rc, out = run_(mixed, "gpu", "--case", "x")
            plant_("--case on a NOT RUN scope: NO-GO, never run", rc == 1 and "every scope named is NOT RUN" in out
                   and {s[0] for s in spans()} == {"ok"}, out[-300:])
            rc, out = run_(mixed, "--redarm", "gpu")
            plant_("--redarm of a NOT RUN scope: refused", rc == 1 and "is NOT RUN (unknown key `lane`)" in out, out[-300:])
            rc, out = run_(mixed, "list")
            check("list: a NOT RUN scope named on its line and counted; GO while one scope runs",
                  rc == 0 and "list: 2 scopes · 1 runnable · 0 placeholder(s) · 1 NOT RUN" in out
                  and re.search(r"^gpu +NOT RUN \(unknown key `lane`\)", out, re.M) is not None, out[-300:])
            rc, out = run_({"gpu": mixed["gpu"]}, "list")
            plant_("list: every scope NOT RUN - zero runnable, NO-GO", rc == 1 and "zero runnable scopes - 1 NOT RUN" in out,
                   out[-300:])
            # -- C-m · a scope run by name only, `manual: "<lane>"` (DEC-8; census L-53, L-83, L-91; M1-T37a) -----------
            lane = {"ok": {"cmd": tr("ok")}, "lane_live": {"cmd": tr("lane_live"), "manual": "jira"}}
            lane_skip = lambda o: re.search(r"^lane_live +SKIP \(manual: jira - run by name only", o, re.M)  # noqa: E731
            trace.write_text("", encoding="utf-8")
            rc, out = run_(lane, "--all")
            check("--all: a `manual` scope SKIP with its lane, never run, no log opened; the loop GO on the rest",
                  rc == 0 and lane_skip(out) is not None and "lane_live" not in {s[0] for s in spans()}
                  and not (logs / "T9.lane_live.log").exists(), out[-400:])
            rc_m, out_m = swap_("manual_of", lambda s: None, lambda: run_(lane, "--all"))
            plant_("`manual` read as nothing: --all runs the scope - red, the SKIP line gone", lane_skip(out_m) is None, out_m[-300:])
            trace.write_text("", encoding="utf-8")
            rc, out = run_(lane, "lane_live")
            check("a `manual` scope named: it runs, GO", rc == 0 and re.search(r"^lane_live +1/0/0 .*GO", out, re.M) is not None,
                  out[-300:])
            rc, out = run_(lane, "list")
            check("list: a `manual` scope shows its lane", rc == 0 and re.search(r"^lane_live .* · manual jira", out, re.M)
                  is not None, out[-300:])

            # -- C' · the call, the task: refused before anything runs ------------------------------------------
            n_rec = len((logs / "loop_times.jsonl").read_text(encoding="utf-8").splitlines())
            trace.write_text("", encoding="utf-8")
            rc, out = run_(clean, "--all", task=None)
            plant_("no --task and no $PB_TASK: refused, no log, no record", rc == 1 and "no --task" in out
                   and not trace.read_text(encoding="utf-8"), out[-300:])
            rc, out = run_(clean, "--all", task="T 9;x")
            plant_("a task id that is no id: refused", rc == 1 and "is not an id" in out, out[-200:])
            check("a refused run appended no record",
                  len((logs / "loop_times.jsonl").read_text(encoding="utf-8").splitlines()) == n_rec)
            for name, args, want in (("--all with a scope", ("--all", "a"), "the calls:"),
                                     ("--base without --changed", ("a", "--base", "abc"), "the calls:"),
                                     ("--redarm beside --all", ("--all", "--redarm", "a"), "the calls:"),
                                     ("no scope at all", (), "the calls:"),
                                     ("an unknown flag", ("--frobnicate",), "the calls:")):
                rc, out = run_(clean, *args)
                plant_(f"a wrong call ({name}) prints the right one", rc == 1 and want in out and "--changed" in out, out[-300:])
            mine = logs / "T9.a.log"
            before = mine.read_bytes()
            try:
                run_scopes({"scopes": {"a": clean["a"]}, **base_top}, ["a"], tmp, "T9", 1, tracked_fn=lambda r, ps: list(ps))
                plant_("a log git already tracks: refused", False, "it ran")
            except Refused as exc:
                plant_("a log git already tracks: refused", "git already tracks it" in str(exc) and mine.read_bytes() == before,
                       str(exc))
            check("outside a work tree nothing reads as tracked", tracked(tmp, [mine]) == [])
            rc, out = run_(clean, "listed", "--case", "x")
            check("--case runs one case of a list, PARTIAL", rc == 0 and re.search(r"^listed +1/0/0", out, re.M) is not None
                  and "PARTIAL" in out, out[-300:])
            rc, out = run_(clean, "object", "--case", "q")
            check("--case runs one case of an object", rc == 0 and re.search(r"^object +1/0/0", out, re.M) is not None, out[-300:])
            for name, s, c in (("an unknown case", "object", "nope"), ("a scope without cases", "a", "x"),
                               ("a shell character", "listed", "x;y")):
                plant_(f"--case refuses {name}", run_(clean, s, "--case", c)[0] == 1)
            plant_("an unknown scope: NO-GO, nothing run", run_(clean, "nope")[0] == 1)

            # -- D · content, the tree a run graded --------------------------------------------------------
            crlf = lambda b: b.replace(b"\r\n", b"\n").replace(b"\n", b"\r\n")  # noqa: E731
            text_lf, edit_lf = b"line one\nline two\n", b"line one\nline TWO\n"
            check("a content hash survives a CRLF checkout", content_sha1(text_lf) == content_sha1(crlf(text_lf)))
            check("a content hash still moves on a real edit", content_sha1(text_lf) != content_sha1(edit_lf)
                  and content_sha1(crlf(text_lf)) != content_sha1(crlf(edit_lf)))
            blob = b"\x89PNG\r\n\x1a\n\x00\x00rows\r\nmore\r\n"
            check("a binary is never translated", content_sha1(blob) == hashlib.sha1(blob).hexdigest())
            troot = tmp / "tree"
            for d in ("tools/pb", "logs", "extra/logs", "extra/notes"):
                (troot / d).mkdir(parents=True)
            for p, b in ((".gitignore", b"extra/\n"), ("tools/pb/plan.py", b"P"), ("tools/pb/verify.anchor.json", b"{}"),
                         ("logs/r.log", b"L"), ("extra/notes/n.md", b"N"), ("extra/logs/x.log", b"X")):
                (troot / p).write_bytes(b)
            tman = {"logs_dir": "logs", "tree_extra": ["extra"], "scopes": {}}
            tgit = lambda r, args, timeout=120: "0123456789abcdef\n"  # noqa: E731
            nogit = lambda r, args, timeout=120: None  # noqa: E731
            tid = lambda man=tman, g=tgit: tree_id(troot, man, troot / "logs", g)  # noqa: E731
            t0_ = tid()
            (troot / "tools/pb/verify.anchor.json").write_bytes(b'{"paths": {"advanced": 1}}')
            (troot / "logs/r.log").write_bytes(b"L and this run's own log")
            (troot / "extra/logs/x.log").write_bytes(b"X moved")
            check("the tree id holds out the anchor and every logs folder", t0_ is not None and tid() == t0_)
            check("the tree id reads the anchor's path from the manifest", tid(dict(tman, anchor="tools/pb/elsewhere.json")) != t0_)
            (troot / "tools/pb/plan.py").write_bytes(b"P edited")
            t1_ = tid()
            check("the tree id sees a byte of an edited file", t1_ != t0_)
            (troot / "extra/notes/n.md").write_bytes(b"N edited")
            check("the tree id sees a byte under tree_extra", tid() != t1_)
            t2_ = tid()
            check("the tree id leads with HEAD where a repository answers", t2_.startswith("0123456789ab+"))
            check("with no repository it is the same hash alone", tid(g=nogit) == t2_.split("+", 1)[1])
            (troot / "tools/pb/plan.py").write_bytes(text_lf)
            t_lf = tid()
            (troot / "tools/pb/plan.py").write_bytes(crlf(text_lf))
            check("one commit's two checkouts name one tree", t_lf is not None and tid() == t_lf)
            if hasattr(os, "geteuid") and os.geteuid() != 0:
                (troot / "tools/pb/plan.py").chmod(0)
                check("the tree id is None when a listed file cannot be read", tid() is None)
                (troot / "tools/pb/plan.py").chmod(0o644)

            def id_moves(idfn):
                before = idfn()
                (troot / "tools/pb/plan.py").write_bytes(os.urandom(8))
                return idfn() != before
            check("the tree id moves with an edit, nothing committed", id_moves(tid))
            real_visible = visible_files
            globals()["visible_files"] = lambda root, man, logs: []            # the id left to HEAD alone
            try:
                plant_("the tree id on HEAD alone: red - an edit does not move it", not id_moves(tid))
            finally:
                globals()["visible_files"] = real_visible

            # -- W · the runner and its selftest on Windows (census L-6, L-72, L-8, L-22, L-96, L-126, L-130, L-110, L-144 and the
            # bundle's rows). Each Windows branch runs here on the facts passed in - never this box's own: what it shows is the
            # branch's logic, NOT PROVEN on Windows until a Windows box runs it (annex §A.2).
            wdir = tmp / "win"
            wdir.mkdir()
            emit_ok = wdir / "emit.py"
            emit_ok.write_text(EMIT, encoding="utf-8")
            emit_nolock = wdir / "emit_nolock.py"
            emit_nolock.write_text(EMIT.replace("LOCKED = True", "LOCKED = False", 1), encoding="utf-8")
            emit_keep = wdir / "emit_keep.py"
            emit_keep.write_text(EMIT.replace("os.unlink(lock)", "pass", 1), encoding="utf-8")

            def emit_start(emit, env_extra, *args):
                return subprocess.Popen([sys.executable, str(emit), *args], env=dict(os.environ, **env_extra),
                                        stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

            def held_write(emit):
                """another writer holds the trace's lock: does this emitter wait for it? -> (waited, wrote after, lock gone)"""
                tr = wdir / "held.txt"
                lk = Path(str(tr) + ".lock")
                tr.write_text("", encoding="utf-8")
                lk.write_text("", encoding="utf-8")
                child = emit_start(emit, {"PB_TRACE": str(tr)}, "trace", "held", "0")
                end = time.time() + 1.5
                while time.time() < end and not tr.read_text(encoding="utf-8"):
                    time.sleep(0.02)
                waited = tr.read_text(encoding="utf-8") == ""
                lk.unlink()
                child.wait(timeout=60)
                return waited, tr.read_text(encoding="utf-8").startswith("held "), not lk.exists()
            check("the trace's writer waits for a lock another holds, writes once it is released, and leaves no lock (L-8, L-22)",
                  held_write(emit_ok) == (True, True, True), held_write(emit_ok))
            plant_("the trace appended with no lock: red - the writer does not wait for the one who holds it",
                   not held_write(emit_nolock)[0])
            stale = wdir / "stale.txt"
            Path(str(stale) + ".lock").write_text("", encoding="utf-8")
            rc_ = emit_start(emit_ok, {"PB_TRACE": str(stale), "PB_LOCK_WAIT": "0.3"}, "trace", "stale", "0").wait(timeout=60)
            check("a lock that is never released holds a writer for its bound only: the line is written, the other's lock left alone",
                  rc_ == 0 and stale.read_text(encoding="utf-8").startswith("stale ") and Path(str(stale) + ".lock").exists())
            burst = wdir / "burst.txt"
            procs = [emit_start(emit_ok, {"PB_TRACE": str(burst)}, "burst", f"w{k}_", "25") for k in range(4)]
            rcs = [p_.wait(timeout=120) for p_ in procs]
            blines = burst.read_text(encoding="utf-8").splitlines()
            check("the trace under 4 writers x 25 appends: 100 lines, every one whole, no lock file left (on this POSIX box an "
                  "O_APPEND write is atomic anyway - the lock's hygiene shown, not a Windows tear: NOT PROVEN there)",
                  rcs == [0] * 4 and len(blines) == 100 and all(re.fullmatch(r"w\d_\d+ 1\.0 2\.0", ln) for ln in blines)
                  and not Path(str(burst) + ".lock").exists(), (rcs, len(blines), blines[:2]))
            kept = wdir / "kept.txt"
            emit_start(emit_keep, {"PB_TRACE": str(kept), "PB_LOCK_WAIT": "0.3"}, "trace", "kept", "0").wait(timeout=60)
            plant_("a lock never removed: red - the file is left beside the trace", not (
                kept.read_text(encoding="utf-8").startswith("kept ") and not Path(str(kept) + ".lock").exists()))

            def meeting(env_extra):
                """two commands, the second started 0.5 s after the first: did they overlap?"""
                tr = wdir / "meet.txt"
                tr.write_text("", encoding="utf-8")
                a_ = emit_start(emit_ok, dict(env_extra, PB_TRACE=str(tr)), "trace", "m1", "0")
                time.sleep(0.5)
                b_ = emit_start(emit_ok, dict(env_extra, PB_TRACE=str(tr)), "trace", "m2", "0")
                a_.wait(timeout=60)
                b_.wait(timeout=60)
                sp_ = [(x.split()[0], float(x.split()[1]), float(x.split()[2])) for x in tr.read_text(encoding="utf-8").splitlines()]
                return len(sp_) == 2 and sp_[0][1] < sp_[1][2] and sp_[1][1] < sp_[0][2]
            check("PB_MEET: two commands started 0.5 s apart overlap - the first waits at the meeting for the second, on no sleep "
                  "(L-22)", meeting({"PB_MEET": str(wdir / "meet1")}))
            plant_("no meeting held (PB_MEET unset): the first ends before the second starts - red", not meeting({}))
            t_lone = time.time()
            rc_ = emit_start(emit_ok, {"PB_TRACE": str(wdir / "lone.txt"), "PB_MEET": str(wdir / "meet2"), "PB_MEET_WAIT": "0.3"},
                             "trace", "lone", "0").wait(timeout=60)
            check("a meeting waits for its bound only: a lone command ends", rc_ == 0 and time.time() - t_lone < 30)

            strip = lambda names: [n.rstrip(" ") for n in names]                      # noqa: E731 - Win32 drops a trailing space
            check("holds_trailing_space: probed in the folder - a file system that strips the space reads false, one that keeps "
                  "it true, and the probe file is left behind nowhere (L-8, L-74)",
                  holds_trailing_space(wdir, listdir=lambda d: strip(os.listdir(d))) is False
                  and holds_trailing_space(wdir) is (os.name != "nt") and not [n for n in os.listdir(wdir) if n.startswith("probe")])
            fx_ = {"a.txt": "", "trail ": ""}
            check("the walk fixture keeps `trail ` where the box holds it and drops it, and its rule's ignored entry, where it cannot",
                  walk_fixture(fx_, {"trail "}, True) == (fx_, {"trail "}) and walk_fixture(fx_, {"trail "}, False) == ({"a.txt": ""}, set()))
            plant_("a probe that always says yes: red - a box that strips the space keeps `trail ` in the fixture",
                   "trail " in swap_("holds_trailing_space", lambda *a, **k: True, lambda: walk_fixture(
                       fx_, {"trail "}, holds_trailing_space(wdir, listdir=lambda d: strip(os.listdir(d)))))[0])
            fxp = wdir / "fx" / ".gitignore"
            fx_write(fxp, "*.crlf\r\n")
            check("a fixture is written as bytes: `*.crlf\\r\\n` is eight bytes, no matter the box's newline (L-8, L-74, L-99)",
                  fxp.read_bytes() == b"*.crlf\r\n", fxp.read_bytes())

            def fx_text_mode(path, body):                   # what a text-mode write does on Windows: \n -> \r\n
                Path(path).parent.mkdir(parents=True, exist_ok=True)
                with open(path, "w", encoding="utf-8", newline="\r\n") as fh:
                    fh.write(body)
            fxq = wdir / "fx" / "q.gitignore"
            swap_("fx_write", fx_text_mode, lambda: fx_write(fxq, "*.crlf\r\n"))
            plant_("a fixture written in text mode (Windows's `\\n` to `\\r\\n`): `*.crlf\\r\\n` reads `\\r\\r\\n` - red",
                   fxq.read_bytes() != b"*.crlf\r\n", fxq.read_bytes())

            alias = "C:\\Users\\u\\AppData\\Local\\Microsoft\\WindowsApps\\python3.exe"
            pkg = "C:\\Program Files\\WindowsApps\\PythonSoftwareFoundation.Python.3.12_3.12.9_x64__qbz5n2kfra8p0"
            own = pkg + "\\python.exe"
            check("real_python: a Store alias on Windows is never the child's interpreter - the package's own python.exe (L-6, L-72)",
                  real_python(alias, pkg, True, lambda f: f == own) == own)
            check("... the alias kept where the package's binary is not there; a path that is no alias, a box that is not Windows "
                  "and no argument at all untouched",
                  real_python(alias, pkg, True, lambda f: False) == alias and real_python(own, pkg, True, lambda f: True) == own
                  and real_python(alias, pkg, False, lambda f: True) == alias and real_python(None, None, False) == sys.executable)
            check("`{python}` is real_python's answer",
                  swap_("real_python", lambda *a, **k: "/q/py/python", lambda: argv_of("{python} -V", {}, tmp))[0] == "/q/py/python")
            plant_("`{python}` is sys.executable whatever started it: red - the alias reaches the child",
                   swap_("real_python", lambda exe=None, *a, **k: exe or sys.executable,
                         lambda: real_python(alias, pkg, True, lambda f: f == own)) != own)

            short_t, long_t = "C:\\Users\\USERNA~1\\AppData\\Local\\Temp", "C:\\Users\\username\\AppData\\Local\\Temp"
            to_long = lambda p: p.replace("USERNA~1", "username")                        # noqa: E731
            check("long_path: on Windows an 8.3 `%TEMP%` is resolved to its long name; elsewhere the path is untouched (L-96, L-126)",
                  long_path(short_t, True, to_long) == long_t and long_path(short_t, False, to_long) == short_t)
            saved_root, SCRATCH_ROOT = SCRATCH_ROOT, None
            try:
                sr_win = str(scratch_root(True, lambda p: p + "-long"))
                sr_posix = scratch_root(False, lambda p: p + "-long")
                sr_mut = str(swap_("long_path", lambda p, nt=None, resolve=None: p, lambda: scratch_root(True, lambda p: p + "-long")))
            finally:
                SCRATCH_ROOT = saved_root
            check("the red-arm scratch folder is the system temp dir resolved to its long path on Windows, as it is elsewhere",
                  sr_win.endswith("-long") and sr_posix == Path(tempfile.gettempdir()), (sr_win, sr_posix))
            plant_("the scratch folder left on its short name: red - a dev server resolving real paths cannot serve from it",
                   not sr_mut.endswith("-long"), sr_mut)

            gdir, wsl = "C:\\Program Files\\Git", "C:\\Windows\\System32\\bash.exe"
            gbash = gdir + "\\bin\\bash.exe"
            gwhich = lambda n: {"git": gdir + "\\cmd\\git.exe", "bash": wsl}.get(n)   # noqa: E731 - PATH finds WSL's bash first
            only = lambda *fs: (lambda f: f in fs)                                    # noqa: E731
            check("exe_of: on Windows `bash` is Git Bash - beside `git` on PATH, `bin` or `usr\\bin`, else under ProgramFiles (L-130, L-110)",
                  exe_of("bash", True, gwhich, {}, only(gbash)) == gbash
                  and exe_of("bash.exe", True, gwhich, {}, only(gdir + "\\usr\\bin\\bash.exe")) == gdir + "\\usr\\bin\\bash.exe"
                  and exe_of("bash", True, lambda n: None, {"ProgramFiles": "C:\\Program Files"}, only(gbash)) == gbash)
            check("... none when Git Bash is absent - never WSL's launcher; any other command is PATH's, and on another OS bash too",
                  exe_of("bash", True, gwhich, {}, only()) is None and exe_of("git", True, gwhich, {}, only()) == gwhich("git")
                  and exe_of("bash", False, gwhich, {}, only(gbash)) == wsl)
            plant_("`bash` is PATH's first on Windows: red - WSL's launcher, which dies `execvpe(/bin/bash) failed`",
                   swap_("exe_of", lambda name, nt=None, which=shutil.which, env=None, isfile=None: which(name),
                         lambda: exe_of("bash", True, gwhich, {}, only(gbash))) != gbash)
            check("tool_path: Git's `usr\\bin` and `bin` first on Windows for what the runner spawns; unchanged with no Git Bash and elsewhere",
                  tool_path("C:\\x", True, gwhich, {}, only(gbash)) == gdir + "\\usr\\bin;" + gdir + "\\bin;C:\\x"
                  and tool_path("C:\\x", True, gwhich, {}, only()) == "C:\\x" and tool_path("/usr/bin", False, gwhich, {}, only(gbash)) == "/usr/bin")
            check("argv_of resolves a bare command through exe_of, and arm_env sets the PATH tool_path gives",
                  swap_("exe_of", lambda name, *a, **k: "Q:\\bash.exe", lambda: argv_of("bash -c x", {}, tmp))[0] == "Q:\\bash.exe"
                  and swap_("tool_path", lambda p, *a, **k: "TP", lambda: arm_env({"PATH": "a"}))["PATH"] == "TP")

            check("the record's `os` is OS_NAME - `Windows` on nt without asking `platform`, else platform.system() (L-144)",
                  OS_NAME == ("Windows" if os.name == "nt" else platform.system()))
            real_os_name, globals()["OS_NAME"] = OS_NAME, "WINBOX"
            try:
                run_({"a": clean["a"]}, "--all", "--force")
            finally:
                globals()["OS_NAME"] = real_os_name
            check("... and a run's record carries it",
                  json.loads((logs / "loop_times.jsonl").read_text(encoding="utf-8").splitlines()[-1]).get("os") == "WINBOX")

            # -- D2 · the tree without git: the walk against git's own list, then every mode with no repository --
            have_git = shutil.which("git") is not None
            wenv = {k: os.environ.get(k) for k in ("HOME", "XDG_CONFIG_HOME", "GIT_CONFIG_NOSYSTEM")}
            whome = tmp / "whome"
            (whome / "git").mkdir(parents=True)
            (whome / "git" / "ignore").write_text("*.glob\n", encoding="utf-8")
            os.environ.update(HOME=str(whome), XDG_CONFIG_HOME=str(whome), GIT_CONFIG_NOSYSTEM="1")
            wroot = tmp / "walk"
            wfiles = {
                ".gitignore": "# a comment\n*.log\n!keep.log\n/build\ndocs/*.tmp\ncache/\n**/tmpdir\nout/**/gen\nsec[0-9]?.dat\n"
                              "\\#hash\n\\!bang\ntrail\\ \nlogs2/**\n!logs2/keep.txt\nvar/\n!var/inside.txt\nclass[[:digit:]].x\n"
                              "*.o\n!keep.glob\ndata/**/\n",
                "a.txt": "", "a.log": "", "keep.log": "", "build/x.txt": "", "sub/build/y.txt": "", "docs/a.tmp": "",
                "docs/sub/a.tmp": "", "cache/c.txt": "", "sub/cache/c.txt": "", "a/tmpdir/z": "", "tmpdir": "",
                "out/gen/f": "", "out/x/y/gen/f": "", "out/genx": "", "sec1a.dat": "", "sec12.dat": "", "secab.dat": "",
                "#hash": "", "!bang": "", "trail ": "", "logs2/a.txt": "", "logs2/keep.txt": "", "var/other.txt": "",
                "var/inside.txt": "", "class5.x": "", "classa.x": "", "x.o": "", "x.glob": "", "keep.glob": "",
                "data/d/e/f.txt": "", "é.txt": "", "with space.txt": "", "from-exclude.txt": "",
                "sub/.gitignore": "!*.log\n/only-here\n*.bak\n", "sub/a.log": "", "sub/only-here": "",
                "sub/deep/only-here": "", "sub/z.bak": "", "sub/deep/.gitignore": "!x.bak\n/*.cfg\n",
                "sub/deep/x.bak": "", "sub/deep/y.bak": "", "sub/deep/a.cfg": "", "sub/deep/in/a.cfg": "",
                "sub2/.gitignore": "*.crlf\r\n", "sub2/a.crlf": "", "sub2/b.txt": "",
                "sub3/.gitignore": "*.cr2\r\r\n", "sub3/a.cr2": "",
                "nested/n.txt": "", "nested/.git/HEAD": "ref: refs/heads/main\n",
            }
            ignored_by_rule = {
                "a.log", "build/x.txt", "docs/a.tmp", "cache/c.txt", "sub/cache/c.txt", "a/tmpdir/z", "tmpdir", "out/gen/f",
                "out/x/y/gen/f", "sec1a.dat", "sec12.dat", "#hash", "!bang", "trail ", "logs2/a.txt", "var/other.txt",
                "var/inside.txt", "class5.x", "x.o", "x.glob", "data/d/e/f.txt", "sub/only-here", "sub/z.bak",
                "sub/deep/y.bak", "sub/deep/a.cfg", "sub2/a.crlf"}
            in_nested_repo = {"nested/n.txt", "nested/.git/HEAD"}
            wroot.mkdir(parents=True, exist_ok=True)
            wfiles, ignored_by_rule = walk_fixture(wfiles, ignored_by_rule, holds_trailing_space(wroot))
            for rp, body in wfiles.items():
                fx_write(wroot / rp, body)             # bytes: `*.crlf\r\n` stays two bytes on Windows (L-8)
            with contextlib.suppress(OSError, NotImplementedError):
                (wroot / "link.txt").symlink_to("a.txt")
                (wroot / "dlink").symlink_to("sub", target_is_directory=True)
            for d in ("objects", "refs"):                      # enough of a repository for git to see one
                (wroot / "nested" / ".git" / d).mkdir()
            hand_off = {"from-exclude.txt"}                    # git's, from .git/info/exclude - only a repository holds one
            want = sorted((set(wfiles) | ({"link.txt"} if (wroot / "link.txt").is_symlink() else set()))
                          - ignored_by_rule - in_nested_repo)

            def gitlist(r):
                out = git_out(r, ["ls-files", "-co", "--exclude-standard", "-z"])
                return None if out is None else sorted(x for x in out.split("\0") if x and os.path.isfile(os.path.join(r, x)))
            check("the walk lists what the .gitignore files leave (comments, !, / anchor, trailing /, * ? [..] **, "
                  "escapes, nested files, a nested repository, CRLF, the global excludes)",
                  walk_tree(wroot) == want, sorted(set(walk_tree(wroot)) ^ set(want)))
            if have_git:
                subprocess.run(["git", "init", "-q"], cwd=str(wroot), check=True, capture_output=True)
                (wroot / ".git" / "info").mkdir(exist_ok=True)
                (wroot / ".git" / "info" / "exclude").write_text("from-exclude.txt\n", encoding="utf-8")
                check("the walk equals `git ls-files -co --exclude-standard` on the same fixture",
                      walk_tree(wroot) == gitlist(wroot) == [x for x in want if x not in hand_off],
                      sorted(set(walk_tree(wroot)) ^ set(gitlist(wroot) or [])))
            real_ir = ignore_rules
            plant_("the walk drops every trailing CR of a .gitignore line: red - `*.cr2\\r\\r` ignores sub3/a.cr2, git does not (L-23)",
                   "sub3/a.cr2" not in swap_("ignore_rules", lambda text: real_ir(re.sub(r"\r+\n", "\n", text)),
                                              lambda: walk_tree(wroot)))
            real_rules = read_rules
            globals()["read_rules"] = lambda path: []                           # a walk blind to every ignore file
            try:
                plant_("the walk blind to .gitignore: red - it lists the ignored files",
                       walk_tree(wroot) != [x for x in want if x not in hand_off])
            finally:
                globals()["read_rules"] = real_rules
            # a root below its repository's top (a track): the parents' ignore files read, each rule relative to its folder
            ntop = tmp / "ntop"
            nfiles = {
                ".gitignore": "*.log\n__pycache__/\nout/\n!keep.log\n/build\n",
                "build/top.txt": "", "trk/build/x.txt": "", "trk/mid/.gitignore": "*.tmp\n/zed\n",
                "trk/mid/root/a.txt": "", "trk/mid/root/a.log": "", "trk/mid/root/keep.log": "",
                "trk/mid/root/__pycache__/a.pyc": "", "trk/mid/root/build/b.txt": "", "trk/mid/root/b.tmp": "",
                "trk/mid/root/zed": "", "trk/mid/root/sub/zed": "", "trk/mid/root/.gitignore": "*.cfg\n",
                "trk/mid/root/c.cfg": "", "trk/mid/root/out2/d.txt": "",
                "trk/out/inner/e.txt": "", "trk/out/inner/e.log": "",
            }
            for rp, body in nfiles.items():
                fx_write(ntop / rp, body)
            if have_git:
                subprocess.run(["git", "init", "-q"], cwd=str(ntop), check=True, capture_output=True)
            else:
                (ntop / ".git").mkdir()
            nroot, nout = ntop / "trk" / "mid" / "root", ntop / "trk" / "out" / "inner"
            nwant = [".gitignore", "a.txt", "build/b.txt", "keep.log", "out2/d.txt", "sub/zed", "zed"]
            check("a root below its repository's top lists what the parents' .gitignore files leave "
                  "(*.log, __pycache__/, a re-include, /build anchored at the top, /zed anchored at a middle folder), "
                  "and a root an ignored folder holds lists nothing",
                  walk_tree(nroot) == nwant and walk_tree(nout) == [], (walk_tree(nroot), walk_tree(nout)))
            if have_git:
                check("the nested-root walk equals `git ls-files -co --exclude-standard` run in the root",
                      walk_tree(nroot) == gitlist(nroot) and walk_tree(nout) == gitlist(nout) == [],
                      (walk_tree(nroot), gitlist(nroot), walk_tree(nout), gitlist(nout)))
            real_top = repo_top
            globals()["repo_top"] = lambda r: (os.path.abspath(os.fspath(r)), "")      # the parents' ignore files unread
            try:
                plant_("the parents' ignore files unread: red - the nested root lists what git ignores",
                       walk_tree(nroot) != nwant and walk_tree(nout) != [])
            finally:
                globals()["repo_top"] = real_top
            big = tmp / "big"
            for i in range(60):
                (big / f"d{i}" / "ign").mkdir(parents=True)
                for j in range(50):
                    (big / f"d{i}" / f"f{j}.txt").write_text(str(j), encoding="utf-8")
            (big / ".gitignore").write_text("ign/\n*.tmp\n", encoding="utf-8")
            walk_bar_x = 10                 # the CPU bar: the walk against a bare directory listing of the same tree (clean ~3x, a 10x slower ~30x)

            def cpu_best(fn, n=5):          # the least CPU time of n runs: a loaded box moves the clock, not the work done
                best, got = None, None
                for _ in range(n):
                    c0 = time.process_time()
                    got = fn()
                    c1 = time.process_time() - c0
                    best = c1 if best is None else min(best, c1)
                return best, got

            def walk_bar():
                """(the walk's CPU time within `walk_bar_x` x a bare `os.walk` of the same tree's, the figures) - both in
                this process's CPU time, never a fixed second and never a wall clock (census L-9, L-24, L-75, L-100, L-107)"""
                tw, nfiles = cpu_best(lambda: len(walk_tree(big)))
                tr, _n = cpu_best(lambda: sum(len(fs) for _d, _s, fs in os.walk(str(big))))
                tick = time.get_clock_info("process_time").resolution
                return nfiles == 3001 and tw <= walk_bar_x * max(tr, tick), (nfiles, round(tw, 4), round(tr, 4))
            ok_bar, fig = walk_bar()
            check(f"the walk of 3001 files costs CPU time within {walk_bar_x}x a bare directory listing's, both in CPU seconds", ok_bar, fig)
            real_walk = walk_tree

            def ten_times_slower(r):
                return [real_walk(r) for _ in range(10)][-1]
            slow_ok, slow_fig = swap_("walk_tree", ten_times_slower, walk_bar)
            plant_("a walk 10x slower: red - its CPU time passes the bar", not slow_ok, slow_fig)

            def stats_on_files(fn):         # the `stat` calls that name one of the fixture's files while `fn` runs
                seen, real_stat = [], os.stat

                def counting(path, *a, **k):
                    seen.append(str(path))
                    return real_stat(path, *a, **k)
                os.stat = counting
                try:
                    fn()
                finally:
                    os.stat = real_stat
                return sum(1 for x in seen if x.endswith(".txt"))
            check("the walk reads each directory entry's own type: not one `stat` of the 3000 files (census L-131)",
                  stats_on_files(lambda: walk_tree(big)) == 0)
            plant_("a `stat` per file (`os.path.isfile` on the path): red - the walk stats the 3000 files",
                   swap_("entry_is_file", lambda e: os.path.isfile(e.path), lambda: stats_on_files(lambda: walk_tree(big))) >= 3000)
            for k, v in wenv.items():
                if v is None:
                    os.environ.pop(k, None)
                else:
                    os.environ[k] = v

            # every mode in a folder with no repository
            nrep = tmp / "norepo"
            nrep.mkdir()
            (nrep / "emit.py").write_text(EMIT, encoding="utf-8")
            for rp, body in (("data.txt", "ok\n"), ("plant.py", "open('data.txt', 'w').write('BUG')\n"), ("doc.md", "d\n"),
                             (".gitignore", "ign.txt\nlogs/\nanchor.json\n"), ("ign.txt", "ignored\n")):
                (nrep / rp).write_text(body, encoding="utf-8")
            nman = {"logs_dir": "logs", "anchor": "anchor.json", "vars": {"emit": ["emit.py"]},
                    "skip_classes": [{"match": ["*.md", "emit.py", "plant.py", ".gitignore"], "reason": "fixture"}],
                    "scopes": {"chk": {"cmd": f"{py} check data.txt", "paths": ["data.txt"],
                                       "plants": [{"id": "fn", "patch": "{python} -S plant.py", "targets": ["data.txt"]}]}}}
            check("git cannot answer in the folder", git_out(nrep, ["rev-parse", "HEAD"], 30) is None)
            nvis = visible_files(nrep, nman, nrep / "logs")
            check("the anchor's subject in a folder with no repository: the files the .gitignore leaves",
                  nvis == [".gitignore", "data.txt", "doc.md", "emit.py", "plant.py"], nvis)
            n1 = changed_run(nman, nrep, "T9", 1, box="SELFBOX")
            check("--changed with no repository: runs, GO, the anchor seeded",
                  not n1["failures"] and not n1["nogo"] and (nrep / "anchor.json").exists(), n1["failures"] or n1["nogo"])
            (nrep / "data.txt").write_text("ok edited\n", encoding="utf-8")
            n2 = changed_run(nman, nrep, "T9", 1, box="SELFBOX")
            check("--changed with no repository: the edited file chooses its scope",
                  {r["scope"] for r in n2["data"]["rows"]} == {"chk"} and not n2["failures"], n2["failures"] or n2["lines"])
            n3 = run_scopes(nman, ["chk"], nrep, "T9", 1, mode="all",
                            hook=lambda fresh=None: loop_checks(nman, nrep, "T9", 1, "SELFBOX", nrep / "verify.json"))
            check("--all with no repository: GO", not n3["failures"] and not n3["nogo"], n3["failures"] or n3["nogo"])
            n4 = redarm(nman, "chk", nrep, "T9", 1, box="SELFBOX")
            check("--redarm with no repository: the plant goes red, GO", not n4["failures"] and not n4["nogo"]
                  and n4["data"]["red"] == 1, n4["failures"] or n4["nogo"])
            recs = [json.loads(x) for x in (nrep / "logs" / "loop_times.jsonl").read_text(encoding="utf-8").splitlines() if x.strip()]
            check("the records' tree id is the content hash alone, no HEAD in front",
                  bool(recs) and all(re.fullmatch(r"[0-9a-f]{12}", r.get("tree") or "") for r in recs), [r.get("tree") for r in recs])
            check("refuse_log refuses nothing where no repository answers", refuse_log(nrep, [nrep / "logs" / "T9.chk.log"]) is None)

            # -- D3 · the task's own start: three tasks in a row, no commit, no repository ----------------
            sq = tmp / "seq"
            sq.mkdir()
            (sq / "emit.py").write_text(EMIT, encoding="utf-8")
            (sq / "plant.py").write_text("import sys\nopen(sys.argv[1], 'w').write('BUG')\n", encoding="utf-8")
            (sq / ".gitignore").write_text("*.tmp\n", encoding="utf-8")       # the logs folder is held out by the tool
            sq_man = {"logs_dir": "logs", "anchor": "anchor.json", "vars": {"emit": ["emit.py"]},
                      "skip_classes": [{"match": ["emit.py", "plant.py", ".gitignore", "verify.json"], "reason": "fixture"}],
                      "scopes": {}}
            sq_mf = sq / "verify.json"

            def sq_add(name):                       # a task adds a scope with a plant, and the file it grades
                (sq / f"{name}.py").write_text("ok\n", encoding="utf-8")
                sq_man["scopes"][name] = {"cmd": f"{py} check {name}.py", "paths": [f"{name}.py"],
                                          "plants": [{"id": "p", "patch": f"{{python}} -S plant.py {name}.py",
                                                      "targets": [f"{name}.py"]}]}
                sq_mf.write_text(json.dumps(sq_man), encoding="utf-8")

            def sq_start(task, fresh=False, root=sq, mf=sq_mf):
                return cmd_start(load_manifest(mf), argparse.Namespace(task=task, fresh=fresh), root, mf)

            def sq_claim(task, root=sq, mf=sq_mf):
                m = load_manifest(mf)
                lb = loop_base(m, root, task, mf)               # looked up at the call: the plants below swap it
                lines_, fails_ = loop_checks(m, root, task, 1, "SELFBOX", mf, block={"type": "CHECK", "deliver": "", "plan": "p"},
                                             changed=lb["changed"], mchanges=lb["mchanges"], label=lb["label"])
                armed = sorted({x.group(1) for x in (re.match(r"(\w+) · (?:plant |red-arm proven by )", ln)  # armed or
                                                     for ln in lines_) if x})                       # read (M1-T36)
                flagged = sorted({x.group(1) for x in (re.match(r"FLAG (?:oracle|type): (\S+\.py) changed", ln) for ln in lines_) if x})
                return lb, armed, flagged, fails_
            sq_add("s0")
            r_a = sq_start("TA")
            check("start: one line, the task, the file count, a timestamp",
                  re.fullmatch(r"baseline: TA, \d+ files, 20\d\d-\d\d-\d\dT\S+", r_a["lines"][0]) is not None, r_a["lines"])
            bdir = sq / "logs" / ".baseline"
            check("start: a .gitignore of `*` inside the baselines folder, the logs folder held out of the files",
                  (bdir / ".gitignore").read_text(encoding="utf-8") == "*\n"
                  and not any(k.startswith("logs/") or k == "anchor.json" for k in read_baseline(bdir / "TA.json")["files"]))
            check("start: the manifest's text is kept", json.loads(read_baseline(bdir / "TA.json")["manifest"])["scopes"].keys() == {"s0"})
            sq_add("sa")                                        # task A's work, uncommitted - there is no commit
            lb_a, armed_a, flagged_a, f_a = sq_claim("TA")
            check("a claim after the task's own start: its added scope's plant re-armed, red; the scope it found is not",
                  armed_a == ["sa"] and not f_a and lb_a["line"].startswith("base: TA's start 20"), (armed_a, f_a, lb_a["line"]))
            check("a claim after the task's own start flags the paths it changed", flagged_a == ["sa.py"], flagged_a)
            sq_start("TB")
            sq_add("sb")
            sq_start("TC")
            lb_b, armed_b, flagged_b, _f = sq_claim("TB")
            check("task B's claim reads its own start, though task A left its work uncommitted and TC started after",
                  armed_b == ["sb"] and flagged_b == ["sb.py"], (armed_b, flagged_b))
            sq_add("sc")
            real_loop_base = loop_base
            lb_c, armed_c, flagged_c, _f = sq_claim("TC")
            check("the third task of a row: its claim re-arms its own scope only and flags its own paths only",
                   armed_c == ["sc"] and flagged_c == ["sc.py"], (armed_c, flagged_c))
            globals()["loop_base"] = lambda m, root, task, mf: {                      # the loop back on HEAD: no commit,
                "changed": sorted(walk_tree(root)), "mchanges": {n: "added" for n in m["scopes"]},    # so all of it differs
                "label": "HEAD", "line": "base: HEAD"}
            try:
                _l, armed_h, flagged_h, _f = sq_claim("TC")
                plant_("the loop back on HEAD: red - every uncommitted task's scope re-armed and path flagged",
                       not (armed_h == ["sc"] and flagged_h == ["sc.py"]), (armed_h, flagged_h))
            finally:
                globals()["loop_base"] = real_loop_base
            # the claim's record (M0-T63): whose start, the task's own files, the loop's seconds apart
            real_checks, real_bill, real_touched = loop_checks, loop_bill, touched_of

            def sq_loop(task, slow=0.0):                 # one real --all claim; the loop slowed by `slow` s
                globals()["loop_checks"] = lambda *x, **k: (time.sleep(slow), real_checks(*x, **k))[1]
                try:
                    cmd_run(load_manifest(sq_mf), build_parser().parse_args(["--all", "--task", task, "-j", "2"]), sq, sq_mf)
                finally:
                    globals()["loop_checks"] = real_checks
                return json.loads((sq / "logs" / "loop_times.jsonl").read_text(encoding="utf-8").splitlines()[-1])
            rc_0 = sq_loop("TC")                         # the loop unslowed: what this box bills the scopes alone, now
            slow_s = max(1.0, 5 * rc_0["seconds"])       # the slow-down graded against its own scale, never a fixed second (L-101)
            rc_c = sq_loop("TC", slow=slow_s)
            check("the claim record names the task's own files against its own start, and whose start",
                  rc_c.get("touched") == {"added": ["sc.py"], "modified": ["verify.json"], "deleted": []}
                  and rc_c.get("base", "").startswith("TC's start 20") and "no start" not in rc_c.get("base", ""),
                  (rc_c.get("touched"), rc_c.get("base")))
            check("the claim bills the loop apart: `seconds` the scopes alone, `loop_seconds` the plants and flags",
                  is_num(rc_c.get("loop_seconds")) and rc_c["loop_seconds"] >= slow_s and rc_c["seconds"] < slow_s,
                  (rc_c.get("seconds"), rc_c.get("loop_seconds"), slow_s))
            globals()["loop_bill"] = lambda e, before, h: {"seconds": e + before + h, "loop_seconds": round(before + h, 3)}
            try:
                rc_x = sq_loop("TC", slow=slow_s)
            finally:
                globals()["loop_bill"] = real_bill
            plant_("`loop_seconds` folded into `seconds`: red - the scopes' clock bills the loop too",
                   not (rc_x["seconds"] < slow_s <= rc_x["loop_seconds"]), (rc_x["seconds"], rc_x["loop_seconds"], slow_s))
            # the seconds at an idle box (M0-T64d): from the end load, k the default without a fitted load_k
            idle_of = lambda rc, k: tuple(round(float(rc[x]) / (1 + k * rc["load"] / rc["cpus"]), 3)  # noqa: E731
                                          for x in ("seconds", "loop_seconds"))
            check("the claim record: `seconds_norm` and `loop_seconds_norm` from its load, `load_norm` naming the default k",
                  (rc_c.get("seconds_norm"), rc_c.get("loop_seconds_norm")) == idle_of(rc_c, DEFAULT_LOAD_K)
                  and "default 0.15" in rc_c.get("load_norm", "") if is_num(rc_c.get("load"))
                  else rc_c.get("seconds_norm") is None, (rc_c.get("seconds_norm"), rc_c.get("load_norm")))
            real_sample = sample_load

            def blind_loop(task):                    # a box that cannot sample its load
                globals()["sample_load"] = lambda *a, **k: (None, "none: a denied counter")
                try:
                    return sq_loop(task)
                finally:
                    globals()["sample_load"] = real_sample
            nulled = lambda rc: ("seconds_norm" in rc and "loop_seconds_norm" in rc and rc["seconds_norm"] is None  # noqa: E731
                                 and rc["loop_seconds_norm"] is None and rc.get("load_norm") == "none: a denied counter")
            rc_n = blind_loop("TC")
            check("no load sample: `seconds_norm` null, `load_norm` the reason - never the raw copied in", nulled(rc_n),
                  {k: rc_n.get(k) for k in ("seconds", "seconds_norm", "loop_seconds_norm", "load_norm")})
            rc_p = swap_("normalise", lambda rec, man: rec.update(seconds_norm=rec["seconds"],
                                                                  loop_seconds_norm=rec.get("loop_seconds"),
                                                                  load_norm="none: a denied counter") or rec,
                         lambda: blind_loop("TC"))
            plant_("the raw seconds copied into a null `seconds_norm`: red", not nulled(rc_p), rc_p.get("seconds_norm"))
            nk = {"scopes": {}, "budget": {"boxes": {"B32": {"load_k": 0.007, "cpus": 32}}}}
            rn = normalise({"box": "B32", "seconds": 10.0, "load": 16.0, "cpus": 32}, nk)
            check("normalise: the manifest box's fitted load_k wins, in the relative form (0.007 x 32 = k 0.224)",
                  rn["seconds_norm"] == round(10 / 1.112, 3) and "manifest B32 load_k 0.007 x 32 cpus" in rn["load_norm"]
                  and "seconds_norm" in normalise({"box": "B8", "seconds": 1.0, "load": 0.0, "cpus": 8}, nk)
                  and normalise({"box": "B8", "seconds": 1.0, "load": 0.0, "cpus": 8}, nk)["load_norm"].startswith("k 0.15 "),
                  rn)
            check("normalise: a load over the CPUs is computed and named out of range",
                  "OUT OF RANGE" in normalise({"box": "B8", "seconds": 1.0, "load": 9.0, "cpus": 8}, nk)["load_norm"])
            globals()["touched_of"] = lambda now, old: {k: [] for k in TOUCH_KINDS}
            try:
                rc_e = sq_loop("TC")
            finally:
                globals()["touched_of"] = real_touched
            plant_("`touched` empty for a task that wrote files: red", rc_e.get("touched") != rc_c.get("touched"),
                   rc_e.get("touched"))
            _h, tail_d, fields_d = loop_hook(load_manifest(sq_mf), sq, "TD", 1, sq_mf)
            check("a task with no start of its own: the record's base names whose start its list was read against",
                  fields_d["base"].startswith("TC's start 20") and fields_d["base"].endswith("— no start for TD")
                  and tail_d.endswith(fields_d["base"]), fields_d["base"])
            first_bytes = (bdir / "TA.json").read_bytes()
            (sq / "late.py").write_text("late\n", encoding="utf-8")
            r_a2 = sq_start("TA")
            check("a resumed task keeps its first start: the same line, the same bytes, the late file not in it",
                  r_a2["lines"] == r_a["lines"] and (bdir / "TA.json").read_bytes() == first_bytes
                  and "late.py" not in read_baseline(bdir / "TA.json")["files"], r_a2["lines"])
            real_read = read_baseline
            globals()["read_baseline"] = lambda path: None                             # a start that never sees the first
            try:
                sq_start("TA")
            finally:
                globals()["read_baseline"] = real_read
            plant_("a second start overwriting the first: red - the resumed task lost its start",
                   (bdir / "TA.json").read_bytes() != first_bytes)
            (bdir / "TA.json").write_bytes(first_bytes)
            lb_d, armed_d, flagged_d, _f = sq_claim("TD")
            check("a task with no start of its own reads the newest start on the box, named",
                  lb_d["line"].startswith("base: TC's start 20") and lb_d["line"].endswith("— no start for TD")
                  and armed_d == ["sc"] and flagged_d == ["late.py", "sc.py"],
                  (lb_d["line"], armed_d, flagged_d))
            r_f = sq_start("TA", fresh=True)
            check("--fresh writes the start again, the late file now in it",
                  "late.py" in read_baseline(bdir / "TA.json")["files"] and r_f["lines"][0].startswith("baseline: TA, "))
            nb = tmp / "nobase"
            nb.mkdir()
            for f in ("emit.py", "plant.py"):
                (nb / f).write_text((sq / f).read_text(encoding="utf-8"), encoding="utf-8")
            nb_man = dict(sq_man, scopes={n: sc for n, sc in sq_man["scopes"].items() if n in ("sa", "sb")})
            nb_man["scopes"]["bare"] = {"cmd": f"{py} check sa.py", "paths": ["sa.py"]}
            for n in ("sa", "sb"):
                (nb / f"{n}.py").write_text("ok\n", encoding="utf-8")
            (nb / "verify.json").write_text(json.dumps(nb_man), encoding="utf-8")
            lb_n, armed_n, _fl, f_n = sq_claim("TZ", root=nb, mf=nb / "verify.json")
            check("a task with no start and no start on the box: every scope with plants re-armed once, the line says so",
                   armed_n == ["sa", "sb"] and lb_n["line"] == "base: none — every plant" and not f_n, (armed_n, lb_n["line"]))
            globals()["loop_base"] = lambda m, root, task, mf: dict(real_loop_base(m, root, task, mf), mchanges={})
            try:
                _l, armed_x, _fl, _f = sq_claim("TZ", root=nb, mf=nb / "verify.json")
                plant_("the no-start fallback running no plant: red - nothing re-armed", armed_x != ["sa", "sb"])
            finally:
                globals()["loop_base"] = real_loop_base
            # the shortcut: a file whose size and mtime match the newest start keeps its hash, unread
            (sq / "same.py").write_text("one\n", encoding="utf-8")
            sq_start("TE")
            st_ = os.stat(sq / "same.py")
            (sq / "same.py").write_text("two\n", encoding="utf-8")
            os.utime(sq / "same.py", ns=(st_.st_atime_ns, st_.st_mtime_ns))
            sq_start("TF")
            check("start: a file whose size and mtime match the newest start keeps that hash, no re-read; a changed one is read",
                  read_baseline(bdir / "TF.json")["files"]["same.py"][2] == read_baseline(bdir / "TE.json")["files"]["same.py"][2]
                  and read_baseline(bdir / "TF.json")["files"]["sc.py"][1] == read_baseline(bdir / "TE.json")["files"]["sc.py"][1])
            for i in range(BASELINES_KEPT + 2):
                sq_start(f"TX{i}")
            kept_ = sorted(x.name for x in bdir.glob("*.json"))
            check(f"start: with no complete loop on record, every start is kept - {BASELINES_KEPT + 2} more starts, the oldest still there "
                  f"(M1-D22: a start is kept while a phase may still read it)",
                  len(kept_) >= BASELINES_KEPT + 2 and "TA.json" in kept_ and f"TX{BASELINES_KEPT + 1}.json" in kept_, kept_)
            # -- M1-D22: 25 starts and no complete loop between them are all kept; the V names the first and reads 25 tasks
            ph = tmp / "phase_keep"
            ph.mkdir()
            (ph / "emit.py").write_text(EMIT, encoding="utf-8")
            (ph / "plant.py").write_text("import sys\nopen(sys.argv[1], 'w').write('BUG')\n", encoding="utf-8")
            (ph / "sa.py").write_text("ok\n", encoding="utf-8")
            ph_man = {"logs_dir": "logs", "anchor": "anchor.json", "vars": {"emit": ["emit.py"]},
                      "skip_classes": [{"match": ["emit.py", "plant.py", "verify.json"], "reason": "fixture"}],
                      "scopes": {"sa": {"cmd": f"{py} check sa.py", "paths": ["sa.py"],
                                        "plants": [{"id": "p", "patch": "{python} -S plant.py sa.py", "targets": ["sa.py"]}]}}}
            ph_mf = ph / "verify.json"
            ph_mf.write_text(json.dumps(ph_man), encoding="utf-8")
            ph_b = ph / "logs" / ".baseline"

            def ph_cli(*args):
                out = io.StringIO()
                with contextlib.redirect_stdout(out):
                    rc = main(["--manifest", str(ph_mf), "--root", str(ph), "--no-progress"] + list(args))
                return rc, out.getvalue()

            def ph_loop(task):              # a complete loop that closed a phase, as the runner records it: mode all, GO
                (ph / "logs").mkdir(exist_ok=True)
                with (ph / "logs" / "loop_times.jsonl").open("a", encoding="utf-8") as fh:
                    fh.write(json.dumps({"ts": stamp(), "task": task, "mode": "all", "seconds": 1.0, "verdict": "GO",
                                         "tree": None, "box": this_box(), "tier": "complete", "scopes": {}}) + "\n")
            ph_names = lambda: sorted(x.stem for x in ph_b.glob("*.json"))  # noqa: E731
            for i in range(1, 26):
                ph_cli("start", "--task", f"P{i}")
                if i == 2:
                    (ph / "stray1.txt").write_text("a file no scope covers\n", encoding="utf-8")   # added by P2
            ph_cli("start", "--task", "PV")
            rc_p, out_p = ph_cli("--all", "--phase", "P1", "--task", "PV")
            rec_p = json.loads((ph / "logs" / "loop_times.jsonl").read_text(encoding="utf-8").splitlines()[-1])
            check("M1-D22: 25 starts with no complete loop between them are all kept; `--all --phase <the first>` reads 25 tasks",
                  len(ph_names()) == 26 and "P1" in ph_names() and len(rec_p["phase"]["tasks"]) == 25, (ph_names(), out_p[-300:]))
            check("M1-D22: a file the first task added that no scope covers is named `a path the phase left unchecked`, NO-GO",
                  rc_p == 1 and rec_p["phase"]["unchecked"] == ["stray1.txt"]
                  and "stray1.txt moved by P2" in out_p and "a path the phase left unchecked" in out_p, out_p[-500:])
            ph_keep = tmp / "phase_keep_b"
            shutil.copytree(ph_b, ph_keep)
            real_prunable = prunable
            swap_("prunable", lambda m_, r_: baselines(m_, r_)[BASELINES_KEPT:], lambda: ph_cli("start", "--task", "PX"))
            plant_("the old prune (the newest 20, whatever a phase reads): red - the phase's first start gone",
                   "P1" not in ph_names(), ph_names())
            shutil.rmtree(ph_b)
            shutil.copytree(ph_keep, ph_b)
            check("M1-D22: the plant's folder put back, the real prune restored", prunable is real_prunable and "P1" in ph_names())
            ph_loop("PV")                                   # PV's loop is GO: the phase it closed is over
            ph_cli("start", "--task", "Q1")
            check(f"M1-D22: after a complete loop, the starts older than its own are pruned down to {BASELINES_KEPT}, the newest kept",
                  len(ph_names()) == BASELINES_KEPT and "P1" not in ph_names() and "PV" in ph_names() and "Q1" in ph_names(),
                  ph_names())
            rc_g, out_g = ph_cli("--all", "--phase", "P1", "--task", "PV")
            check("M1-D22: `--phase` for a start that is gone names the oldest start kept, and the way out",
                  rc_g == 1 and "no start of P1" in out_g and "oldest start kept is P8 " in out_g
                  and "name a later first task" in out_g, out_g[-400:])
            for i in range(2, 26):
                ph_cli("start", "--task", f"Q{i}")
            check("M1-D22: a start newer than the complete loop's own is never pruned, past the newest 20 - 25 starts after it "
                  "are all kept, it and the older ones gone", ph_names() == sorted(f"Q{i}" for i in range(1, 26)), ph_names())
            ph_loop("Q25")
            ph_cli("start", "--task", "Q26")
            check("M1-D22: the next complete loop moves the floor - the folder is back to the newest 20",
                  len(ph_names()) == BASELINES_KEPT and "Q26" in ph_names() and "Q1" not in ph_names(), ph_names())
            def sq_cli(*args):
                out = io.StringIO()
                with contextlib.redirect_stdout(out):
                    rc = main(["--manifest", str(sq_mf), "--root", str(sq), "--no-progress"] + list(args))
                return rc, out.getvalue()
            rc, out = sq_cli("start", "--task", "TG")
            check("the CLI: `start --task` prints the baseline line, the counts, GO",
                  rc == 0 and re.search(r"^baseline: TG, \d+ files, 20", out, re.M) and "=== GO ===" in out, out[-300:])
            rc, out = sq_cli("start")
            check("the CLI: `start` without --task is refused", rc == 1 and "no --task" in out, out[-200:])
            rc, out = sq_cli("sa", "--fresh", "--task", "TG")
            check("the CLI: --fresh goes with `start` only", rc == 1 and "--fresh goes with `start`" in out, out[-200:])

            # -- E · the coverage anchor -----------------------------------------------------------------
            aroot = tmp / "anchor"
            (aroot / "src").mkdir(parents=True)
            for p, b in (("src/a.py", b"A"), ("src/b.py", b"B"), ("doc.md", b"D")):
                (aroot / p).write_bytes(b)
            aman = {"scopes": {"s1": {"cmd": py, "paths": ["src/*.py"]}, "s2": {"cmd": py, "paths": ["src/a.py"]}},
                    "skip_classes": [{"match": ["*.md"], "reason": "prose"}], "logs_dir": "logs", "anchor": "anchor.json"}
            apath, alist = aroot / "anchor.json", ["src/a.py", "src/b.py", "doc.md"]
            arec = {"tree": "t1", "task": "selftest", "ts": stamp(), "box": "SELFBOX"}
            gate = lambda paths=alist, man=aman: anchor_status(man, aroot, anchor_read(apath), paths, "SELFBOX")  # noqa: E731
            hashes = lambda *ps: {p: sha1_of(aroot, p) for p in ps}  # noqa: E731
            check("a glob stays inside a segment, `**` crosses",
                  bool(globs(["src/*.py"]).match("src/a.py")) and not globs(["src/*.py"]).match("src/x/a.py")
                  and bool(globs(["src/**/*.py"]).match("src/x/a.py")) and bool(globs(["m/*/l/**"]).match("m/i/l/x/y.log")))
            check("coverage puts every path in exactly one class",
                  coverage(aman, alist + ["loose.bin"]) == ({"src/a.py": ["s1", "s2"], "src/b.py": ["s1"]},
                                                            {"doc.md": "prose"}, ["loose.bin"]))
            g0 = gate()
            c0, l0 = anchor_lines(g0)
            check("the gate names every never-checked path, and prints its arithmetic",
                  sum(x.startswith("NEVER CHECKED") for x in l0) == 2 and "0 paths checked" in c0 and "1 skipped" in c0
                  and any(x.startswith("skipped") and "prose" in x for x in l0), (c0, l0))
            moved = anchor_advance(aman, aroot, {"s1", "s2"}, set(), hashes("src/a.py", "src/b.py"), arec, apath, alist)
            g1 = gate()
            check("the anchor advances on green", moved == 3 and anchor_nogo(g1) is None and len(g1["checked"]) == 2
                  and json.loads(apath.read_text(encoding="utf-8"))["paths"]["src/a.py"]["s2"]["tree"] == "t1", (moved, g1))
            again = apath.read_bytes()
            check("a no-op advance writes nothing",
                  anchor_advance(aman, aroot, {"s1", "s2"}, set(), hashes("src/a.py", "src/b.py"), arec, apath, alist) == 0
                  and apath.read_bytes() == again)
            (aroot / "src/a.py").write_bytes(b"A edited by nobody's scope")
            check("a red scope never advances and loses its entries",
                  anchor_advance(aman, aroot, set(), {"s2"}, hashes("src/a.py"), arec, apath, alist) == 1
                  and "s2" not in json.loads(apath.read_text(encoding="utf-8"))["paths"]["src/a.py"]
                  and json.loads(apath.read_text(encoding="utf-8"))["paths"]["src/a.py"]["s1"]["sha1"] != hashes("src/a.py")["src/a.py"])
            anchor_advance(aman, aroot, {"s1"}, set(), hashes("src/a.py"), arec, apath, alist)
            g3 = gate()
            check("one unchecked scope un-checks the path", len(g3["never"]) == 1 and g3["never"][0][0] == "src/a.py"
                  and g3["never"][0][1] == ["s2"] and len(g3["checked"]) == 1, g3["never"])
            anchor_advance(aman, aroot, {"s1", "s2"}, set(), hashes("src/a.py", "src/b.py"), arec, apath, alist)
            sman = json.loads(json.dumps(aman))
            sman["scopes"]["s2"]["cmd"] = py + " other"
            g_spec = gate(man=sman)
            g_loose = gate(alist + ["loose.bin"])
            g_zero = anchor_status({"scopes": {"s1": {"cmd": py, "paths": ["nothing/*"]}}, "anchor": "anchor.json",
                                    "skip_classes": [{"match": ["**"], "reason": "all of it"}]}, aroot,
                                   {"paths": {}}, alist, "SELFBOX")
            (aroot / "src/b.py").write_bytes(b"B edited")
            g_stale = gate()
            oman = json.loads(json.dumps(aman))
            oman["scopes"]["s1"]["box"] = "OTHERBOX"
            g_owed = gate(man=oman)
            for name, st, want, drives in (("a scope's definition moved: its paths read stale", g_spec, "stale", "stale"),
                                           ("an unclassified path", g_loose, "unclassified", "loose"),
                                           ("a path whose bytes moved", g_stale, "stale", "stale"),
                                           ("zero paths checked is no pass", g_zero, "zero paths checked", None)):
                others = [k for k in ("never", "stale", "loose") if k != drives and st[k]]
                nogo = anchor_nogo(st) or ""
                plant_(name, want in nogo and not others and (drives is None or bool(st[drives])), (nogo, others))
            check("a path only another box's scope owes reads owed, never NO-GO",
                  g_owed["owed"] == ["src/b.py"] and anchor_nogo(g_owed) is None, (g_owed["owed"], anchor_nogo(g_owed)))
            apath.write_text("{ not json", encoding="utf-8")
            try:
                gate()
                plant_("an unreadable anchor: refused", False, "read as empty")
            except Refused as exc:
                plant_("an unreadable anchor: refused", "not an anchor" in str(exc), str(exc))
            apath.write_text(json.dumps({"version": 2, "note": "", "paths": {"src/a.py": {"s1": {"sha1": "x"}}}}), encoding="utf-8")
            sup = anchor_read(apath)
            plant_("an anchor at another version is dropped whole", sup["paths"] == {} and sup["superseded"] == 2
                   and "never checked" in (anchor_nogo(gate()) or ""))
            apath.unlink()
            check("a missing anchor reads empty and names everything", anchor_read(apath)["paths"] == {} and bool(anchor_nogo(gate())))

            # -- F · --changed: chosen from the anchor, then the gate ------------------------------------
            croot = tmp / "changed"
            (croot / "src").mkdir(parents=True)
            (croot / "emit.py").write_text(EMIT, encoding="utf-8")
            for p, b in (("src/a.py", "A"), ("src/b.py", "B"), ("doc.md", "D"), ("t.py", "T")):
                (croot / p).write_text(b, encoding="utf-8")
            cman = {"logs_dir": "logs", "anchor": "anchor.json", "vars": {"emit": ["emit.py"]},
                    "skip_classes": [{"match": ["*.md", "emit.py"], "reason": "prose and the fixture"}],
                    "scopes": {"sa": {"cmd": f"{py} go", "paths": ["src/a.py"]},
                               "sb": {"cmd": f"{py} go", "paths": ["src/b.py"]},
                               "free": {"cmd": f"{py} go"},
                               "tst": {"cmd": f"{py} go", "paths": ["t.py"]}}}
            cvis = ["src/a.py", "src/b.py", "doc.md", "t.py", "emit.py"]
            cgit = lambda moved="": (lambda r, args, timeout=120: "f" * 40 + "\n" if args[0] == "rev-parse"  # noqa: E731
                                     else moved if args[0] == "diff" else "")
            ch = lambda man=cman, base=None, git=None, vis=cvis: changed_run(man, croot, "T9", 2, base=base, box="SELFBOX",  # noqa: E731
                                                                             git=git or cgit(), visible=vis)
            r1 = ch()
            check("--changed on an empty anchor runs every never-checked scope and seeds the anchor, GO",
                  not r1["failures"] and not r1["nogo"] and {r["scope"] for r in r1["data"]["rows"]} == {"sa", "sb", "free", "tst"}
                  and (croot / "anchor.json").exists(), r1["failures"] or r1["nogo"])
            (croot / "src/a.py").write_text("A edited", encoding="utf-8")
            r2 = ch()
            ran2 = {r["scope"] for r in r2["data"]["rows"]}
            check("--changed then runs the scope a changed path touches, and the scope with no paths; the rest NOT RUN "
                  "with their ground", ran2 == {"sa", "free"} and not r2["failures"]
                  and any(ln.startswith("sb") and "NOT RUN (not impacted: its 1 path(s) checked" in ln for ln in r2["lines"])
                  and any(ln.startswith("why sa:") and "stale: src/a.py" in ln for ln in r2["lines"]), r2["lines"])
            r3 = ch(base="v1.0", git=cgit("src/b.py\0"))
            check("--base: a path moved since the named commit chooses its scope too",
                  {r["scope"] for r in r3["data"]["rows"]} == {"sb", "free"}
                  and any("moved since v1.0: src/b.py" in ln for ln in r3["lines"]), r3["lines"])
            tg = touched_git(croot, "v1.0", git=lambda r, args, timeout=120: "M\0src/a.py\0D\0gone.py\0A\0new.py\0"
                             if args[0] == "diff" else "u.py\0")
            check("--base: the record's touched read from git, untracked files as added",
                  tg == {"added": ["new.py", "u.py"], "modified": ["src/a.py"], "deleted": ["gone.py"]}, tg)
            for name, base in (("HEAD", "HEAD"), ("HEAD~1", "HEAD~1"), ("@", "@")):
                try:
                    ch(base=base)
                    plant_(f"--base {name}: refused", False, "accepted")
                except Refused as exc:
                    plant_(f"--base {name}: refused", "never HEAD" in str(exc), str(exc))
            (croot / "new.bin").write_text("x", encoding="utf-8")
            r4 = ch(vis=cvis + ["new.bin"])
            plant_("--changed: a path no scope covers and no class names is NO-GO, named",
                   any("unclassified" in f for f in r4["failures"]) and any(ln.startswith("UNCLASSIFIED   new.bin") for ln in r4["lines"]),
                   r4["failures"])
            rman = json.loads(json.dumps(cman))
            rman["scopes"]["tst"]["cmd"] = f"{py} check t.py"
            (croot / "t.py").write_text("BUG", encoding="utf-8")
            r5 = ch(man=rman)
            ent = json.loads((croot / "anchor.json").read_text(encoding="utf-8"))["paths"].get("t.py", {})
            plant_("--changed: a chosen scope that goes red is NO-GO and loses its entries",
                   any(f.startswith("tst:") for f in r5["failures"]) and "tst" not in ent
                   and any("never checked" in f for f in r5["failures"]), r5["failures"])
            (croot / "t.py").write_text("T", encoding="utf-8")
            r6 = ch(man=rman)
            check("the next --changed chooses it again and goes GO",
                  "tst" in {r["scope"] for r in r6["data"]["rows"]} and not r6["failures"], r6["failures"])
            gman = json.loads(json.dumps(rman))
            gman["scopes"]["gpu"] = {"cmd": f"{py} go", "paths": ["src/a.py"], "lane": "gpu"}
            rg = ch(man=gman)
            plant_("--changed: a NOT RUN scope is named, and the gate reads NO-GO on it - it cannot vouch for a scope it "
                   "cannot run", any(f.startswith("gpu: NOT RUN (unknown key `lane`)") for f in rg["failures"]), rg["failures"])
            nman = json.loads(json.dumps(rman))
            del nman["scopes"]["free"]
            r7 = ch(man=nman)
            plant_("--changed with nothing changed: NO-GO, zero cases - the anchor already vouches",
                   bool(r7["nogo"]) and "nothing changed" in r7["nogo"], r7["nogo"])
            try:
                ch(man={**cman, "scopes": {"x": {"cmd": py}}})
                plant_("--changed with no scope declaring paths: refused", False, "ran")
            except Refused as exc:
                plant_("--changed with no scope declaring paths: refused", "no scope declares `paths`" in str(exc), str(exc))
            (croot / "src/m.txt").write_text("M", encoding="utf-8")         # a path only a `manual` scope checks (DEC-8)
            mman = json.loads(json.dumps(rman))
            mman["scopes"]["live"] = {"cmd": f"{py} go", "paths": ["src/m.txt"], "manual": "jira"}
            mvis = cvis + ["src/m.txt"]
            row_of = lambda r: next((x for x in r["data"]["rows"] if x["scope"] == "live"), {})  # noqa: E731
            rm_ = ch(man=mman, vis=mvis)
            check("--changed: a `manual` scope is never chosen to run - SKIP with its lane; the path only it checks reads "
                  "owed, never NO-GO", not rm_["failures"] and row_of(rm_).get("verdict") == "SKIP"
                  and any(" · 1 owed · " in ln for ln in rm_["lines"]), (rm_["failures"], row_of(rm_), rm_["lines"][-3:]))
            rmm = swap_("manual_of", lambda s: None, lambda: ch(man=mman, vis=mvis))
            plant_("`manual` read as nothing by --changed: the scope runs and its path reads checked - red",
                   row_of(rmm).get("verdict") != "SKIP", row_of(rmm))

            # -- F2 · a scope whose cases are files: under --changed, only the cases whose file moved (M0-T64b) --
            kroot = tmp / "casefiles"
            (kroot / "d").mkdir(parents=True)
            (kroot / "x").mkdir()
            (kroot / "emit.py").write_text(EMIT, encoding="utf-8")
            (kroot / "deny.txt").write_text("BAD\n", encoding="utf-8")
            (kroot / "x/conf.txt").write_text("1\n", encoding="utf-8")
            for f in ("a", "b", "c"):
                (kroot / f"d/{f}.txt").write_text(f"{f}\n", encoding="utf-8")
            kman = {"logs_dir": "logs", "anchor": "anchor.json", "vars": {"emit": ["emit.py"]}, "tree_extra": ["x"],
                    "skip_classes": [{"match": ["emit.py", "deny.txt", "x/**"], "reason": "the fixture"}],
                    "scopes": {"docs": {"cases_cmd": f"{py} ls d", "case_cmd": f"{py} deny deny.txt {{case}}",
                                        "expected": 3, "paths": ["d/**"]}}}

            def kch(m=None, task="K"):
                trace.write_text("", encoding="utf-8")
                r = changed_run(m or kman, kroot, task, 2, box="SELFBOX")
                return r, sorted(s[0] for s in spans() if s[0].startswith("d/"))

            def kline(r):
                return next((ln for ln in r["lines"] if ln.startswith("docs cases: ")), "")

            def kmut(fn_name, mutant, call):              # a mutant's run, the anchor and the records put back as found
                saved, krec = (kroot / "anchor.json").read_bytes(), kroot / "logs" / "loop_times.jsonl"
                saved_r = krec.read_bytes() if krec.exists() else b""
                try:
                    return swap_(fn_name, mutant, call)
                finally:
                    (kroot / "anchor.json").write_bytes(saved)
                    krec.write_bytes(saved_r)              # a mutant's pass is no pass a real run reads (M1-T36)

            def kbook():
                return json.loads((kroot / "anchor.json").read_text(encoding="utf-8")).get("cases", {}).get("docs", {})
            r, ran = kch()
            check("cases that are files: the first --changed runs them all and books each in the anchor, GO",
                  not r["failures"] and not r["nogo"] and ran == ["d/a.txt", "d/b.txt", "d/c.txt"]
                  and sorted(kbook()) == ["d/a.txt", "d/b.txt", "d/c.txt"] and all(e["n"] == 1 for e in kbook().values())
                  and kline(r) == "docs cases: 3 of 3 (none vouched by the anchor yet)", (r["failures"], ran, kline(r)))
            (kroot / "d/b.txt").write_text("b2\n", encoding="utf-8")
            r, ran = kch()
            check("... then only the case whose file moved, `cases: 1 of 3 (the rest vouched by the anchor)`, GO - "
                  "`expected` 3 read against the 3 listed, never the 1 run",
                  not r["failures"] and ran == ["d/b.txt"] and kline(r) == "docs cases: 1 of 3 (the rest vouched by the anchor)"
                  and r["data"]["record"]["scopes"]["docs"].get("vouched") == 2, (r["failures"], ran, kline(r)))
            (kroot / "d/n.txt").write_text("n\n", encoding="utf-8")
            r, ran = kch()
            check("... a new case file runs alone", not r["failures"] and ran == ["d/n.txt"], (r["failures"], ran))
            (kroot / "d/c.txt").write_text("BAD c\n", encoding="utf-8")
            r, ran = kch()
            check("... a moved case that goes red: NO-GO, and it loses its entry", ran == ["d/c.txt"]
                  and any(f.startswith("docs:") for f in r["failures"]) and "d/c.txt" not in kbook(), (r["failures"], ran))
            (kroot / "d/c.txt").write_text("c\n", encoding="utf-8")
            r, ran = kch()
            check("... the scope red, its path entries gone: the red case alone runs again - the others' case "
                  "entries still vouch - GO", not r["failures"] and ran == ["d/c.txt"]
                  and kline(r) == "docs cases: 1 of 4 (the rest vouched by the anchor)", (r["failures"], ran, kline(r)))
            (kroot / "deny.txt").write_text("BAD\nb2\n", encoding="utf-8")             # the list every case reads
            rm, mran = kmut("suite_chosen", lambda _m, _r, _l, _b, *cwn: cwn, lambda: kch(task="KM"))
            r, ran = kch()
            plant_("a list every case reads moved and no case file did, the scope left out: red - the real run chooses "
                   "it, runs every case and reddens the one the new entry names",
                   mran == [] and "nothing changed" in (rm["nogo"] or "") and len(ran) == 4
                   and any(f.startswith("docs:") for f in r["failures"]), (rm["nogo"], ran))
            check("the list every case reads moved, no case file did: the scope chosen, every case run, the old file "
                  "the new entry names red", len(ran) == 4 and any(f.startswith("docs:") for f in r["failures"])
                  and "file its case commands name" in kline(r) + " ".join(r["lines"]), (r["failures"], ran, kline(r)))
            (kroot / "deny.txt").write_text("BAD\n", encoding="utf-8")
            r, ran = kch()
            kre = r["data"]["record"]["scopes"]["docs"].get("reused") or {}
            check("... put back to bytes cases already went GO on: the anchor picks every case, the passes on these bytes "
                  "stand for theirs (M1-T36), the rest run, GO", not r["failures"] and kre and len(ran) + len(kre) == 4,
                  (r["failures"], ran, kre))
            (kroot / "x/conf.txt").write_text("2\n", encoding="utf-8")
            r, ran = kch()
            check("a `tree_extra` file a skip class names moved: no case runs - the case entries stand (M1-D10)",
                  ran == [] and "nothing changed" in (r["nogo"] or ""), (r["nogo"], ran, kline(r)))
            rm, mran = kmut("shared_extra", lambda man, root, logs: extra_files(root, man, logs), lambda: kch(task="KM2"))
            plant_("a suite that hashes the skip-class file: every case runs again - red", len(mran) == 4, mran)
            kmanu = dict(kman, tree_extra=["x", "u"])                        # `u/`: no `paths`, no skip class
            (kroot / "u").mkdir()
            (kroot / "u/list.txt").write_text("1\n", encoding="utf-8")
            kch(kmanu)
            (kroot / "u/list.txt").write_text("2\n", encoding="utf-8")
            r, ran = kch(kmanu)
            check("a `tree_extra` file no `paths` and no skip class hold moved: every case (its gate reads it "
                  "unclassified)", len(ran) == 4 and "all: its manifest entry" in kline(r), (r["failures"], ran, kline(r)))
            (kroot / "u/list.txt").write_text("3\n", encoding="utf-8")
            rm, mran = kmut("shared_extra", lambda man, root, logs: [], lambda: kch(kmanu, task="KM3"))
            plant_("a suite that drops the unmatched file: its cases stand - red", len(mran) < 4, mran)
            (kroot / "u/list.txt").unlink()
            (kroot / "u").rmdir()
            kman2 = json.loads(json.dumps(kman))
            kman2["scopes"]["docs"]["timeout_s"] = 30
            r, ran = kch(kman2)
            check("the scope's manifest entry moved: every case", not r["failures"] and len(ran) == 4
                  and "all: its manifest entry" in kline(r), (r["failures"], ran, kline(r)))
            r, ran = kch(kman2)
            plant_("nothing moved: NO-GO, zero cases - the anchor vouches for the scope and its cases",
                   bool(r["nogo"]) and ran == [], (r["nogo"], ran))
            n_ok = lambda r: not r["failures"] and not r["nogo"]                            # noqa: E731
            (kroot / "d/a.txt").write_text("a2\n", encoding="utf-8")
            rm, mran = kmut("case_pick", lambda us, *a: ([], "cases: 0 of 4 (MUTANT)", 0), lambda: kch(kman2, "KM"))
            plant_("a pick that runs no case: red - zero cases is NO-GO, never a vouched GO",
                   not n_ok(rm) and mran == [] and any("zero passed" in f for f in rm["failures"]), rm["failures"])
            r, ran = kch(kman2)
            check("... the real pick runs the one moved case", n_ok(r) and ran == ["d/a.txt"], (r["failures"], ran))
            (kroot / "d/a.txt").write_text("a3\n", encoding="utf-8")
            (kroot / "d/z.txt").write_text("BAD z\n", encoding="utf-8")                 # never GO, and red
            real_v = case_vouched
            rm, mran = kmut("case_vouched", lambda e, now, s: e is None or real_v(e, now, s), lambda: kch(kman2, "KM"))
            r, ran = kch(kman2)
            plant_("a pick that skips a never-GO case: red - the case the anchor never saw go GO runs, and reddens",
                   n_ok(rm) and mran == ["d/a.txt"] and not n_ok(r) and ran == ["d/a.txt", "d/z.txt"], (mran, ran))
            (kroot / "d/z.txt").unlink()
            r, ran = kch(kman2)
            check("... the red case's file deleted: the scope chosen, every case, GO", n_ok(r) and len(ran) == 4, (r["failures"], ran))
            (kroot / "d/n.txt").unlink()
            r, ran = kch(kman2)
            check("a case file deleted from a GO tree: a covered path gone, no case - every case",
                  n_ok(r) and ran == ["d/a.txt", "d/b.txt", "d/c.txt"] and "d/n.txt moved and is no case" in kline(r),
                  (r["failures"], ran, kline(r)))
            kman3 = json.loads(json.dumps(kman2))
            kman3["scopes"]["docs"]["case_cmd"] = f"{py} deny d/c.txt {{case}}"      # the entry: now `c` is denied

            def entry_moved():                            # seeded on the mutant's suite, one case file moved, the entry too
                kch(kman2, "KM")
                (kroot / "d/b.txt").write_text("b3\n", encoding="utf-8")
                return kch(kman3, "KM")
            sm, smran = kmut("suite_hash", lambda *_a: "MUTANT", entry_moved)
            r, ran = kch(kman3)
            plant_("a pick that skips every case on an entry change: red - the changed entry runs all, and its new "
                   "rule reddens a case whose file did not move", smran == ["d/b.txt"] and n_ok(sm)
                   and len(ran) == 3 and any(f.startswith("docs:") for f in r["failures"]), (smran, ran, r["failures"]))
            ids = [("l", "go", "x")]
            check("case_pick: a case id that is no file - every case, named",
                  case_pick(ids, None, {}, "S", {}, [])[1] == "cases: 1 of 1 (all: a case id is no file of the tree)"
                  and case_paths({}, ["d/a.txt", "nope"], ["d/a.txt"]) is None
                  and case_paths({"cwd": "d"}, ["a.txt"], ["d/a.txt"]) == {"a.txt": "d/a.txt"})
            two = [("l", "go", "p"), ("l", "go", "q")]
            kept = {"p": {"sha1": "h", "suite": "S", "n": 1}, "q": {"sha1": "h", "suite": "S", "n": 1},
                    "gone": {"sha1": "h", "suite": "S", "n": 9}}
            check("case_pick: a moved covered path that is no case - every case; every case vouched yet chosen - "
                  "every case; the vouched count sums the listed only",
                  "all: t.cfg moved and is no case" in case_pick(two, {"p": "p", "q": "q"}, {"p": "h", "q": "h"}, "S", kept, ["t.cfg"])[1]
                  and "all: the anchor vouches for every case" in case_pick(two, {"p": "p", "q": "q"}, {"p": "h", "q": "h"}, "S", kept, [])[1]
                  and case_pick(two, {"p": "p", "q": "q"}, {"p": "h", "q": "h2"}, "S", kept, ["q"])[1:] == (
                      "cases: 1 of 2 (the rest vouched by the anchor)", 1))
            check("named_files: inside `bash -c`, after `=`, a var's candidate - files only, never a folder or {case}",
                  named_files({"vars": {"emit": ["emit.py"]}}, kroot, {
                      "cases_cmd": "bash -c \"python3 {emit} ls d --deny=deny.txt\"", "case_cmd": "x {case} x/conf.txt"})
                  == {"emit.py", "deny.txt", "x/conf.txt"})
            bad = kroot / "bad_anchor.json"
            bad.write_text(json.dumps({"version": ANCHOR_VERSION, "paths": {}, "cases": {"docs": []}}), encoding="utf-8")
            try:
                anchor_read(bad)
                plant_("an anchor whose `cases` is no object: refused", False, "read")
            except Refused as exc:
                plant_("an anchor whose `cases` is no object: refused", "`cases`" in str(exc), str(exc))

            # -- F2b · a case that is a file the runner holds out of the tree: booked by its hash like any (M0-D42) --
            hroot = tmp / "heldcases"
            (hroot / "d").mkdir(parents=True)
            (hroot / "logs").mkdir()
            (hroot / "emit.py").write_text(EMIT, encoding="utf-8")
            (hroot / "deny.txt").write_text("BAD\n", encoding="utf-8")
            for f_, v_ in (("d/a.txt", "a"), ("d/b.txt", "b"), ("logs/g.log", "g")):
                (hroot / f_).write_text(v_ + "\n", encoding="utf-8")
            hman = {"logs_dir": "logs", "anchor": "anchor.json", "vars": {"emit": ["emit.py"]},
                    "skip_classes": [{"match": ["emit.py", "deny.txt"], "reason": "the fixture"}],
                    "scopes": {"docs": {"cases_cmd": f"{py} ls d logs/g*.log",
                                        "case_cmd": f"{py} deny deny.txt {{case}}", "expected": 3, "paths": ["d/**"]}}}

            def hch(m=None, task="H"):
                trace.write_text("", encoding="utf-8")
                r = changed_run(m or hman, hroot, task, 2, box="SELFBOX")
                return r, sorted(s[0] for s in spans() if s[0].endswith((".txt", ".log")))

            def hline(r):
                return next((ln for ln in r["lines"] if ln.startswith("docs cases: ")), "")
            r, ran = hch()
            check("a case in the logs folder: the first --changed runs all three and books the log's hash like the rest, GO",
                  not r["failures"] and not r["nogo"] and ran == ["d/a.txt", "d/b.txt", "logs/g.log"]
                  and hline(r) == "docs cases: 3 of 3 (none vouched by the anchor yet)", (r["failures"], ran, hline(r)))
            (hroot / "d/a.txt").write_text("a2\n", encoding="utf-8")
            r, ran = hch()
            check("... a doc moved: only that case, `cases: 1 of 3 (the rest vouched by the anchor)` - the log is vouched, "
                  "not re-run", not r["failures"] and ran == ["d/a.txt"]
                  and hline(r) == "docs cases: 1 of 3 (the rest vouched by the anchor)", (r["failures"], ran, hline(r)))
            (hroot / "logs/g.log").write_text("g2\n", encoding="utf-8")
            (hroot / "d/b.txt").write_text("b2\n", encoding="utf-8")
            r, ran = hch()
            check("... the log moved with a doc: both run, the other vouched", not r["failures"]
                  and ran == ["d/b.txt", "logs/g.log"] and hline(r) == "docs cases: 2 of 3 (the rest vouched by the anchor)",
                  (r["failures"], ran, hline(r)))
            (hroot / "d/a.txt").write_text("a3\n", encoding="utf-8")
            real_cp = case_paths
            hm, hmran = swap_("case_paths", lambda s, ids, vis, held=None, root=None: real_cp(s, ids, vis),
                              lambda: hch(task="HM"))
            plant_("a held-out id read as no file: red - the pick runs every case again (`all: a case id is no file of the tree`)",
                   hmran == ["d/a.txt", "d/b.txt", "logs/g.log"] and "all: a case id is no file" in hline(hm), (hmran, hline(hm)))

            # -- F3 · nothing green runs twice: one record of passes, keyed on the bytes, any task's (M1-T36) --------
            zroot = tmp / "greens"
            for d_ in ("d", "e", "r", "w", "p", "plants"):
                (zroot / d_).mkdir(parents=True)
            (zroot / "emit.py").write_text(EMIT, encoding="utf-8")
            (zroot / "deny.txt").write_text("BAD\n", encoding="utf-8")
            for f_, v_ in (("d/a.txt", "a"), ("d/b.txt", "b"), ("e/x.txt", "x"), ("r/k.txt", "k"), ("w/p.txt", "p"),
                           ("w/q.txt", "q"), ("p/y.txt", "y")):
                (zroot / f_).write_text(v_ + "\n", encoding="utf-8")
            (zroot / "plants/y.patch").write_text("--- a/p/y.txt\n+++ b/p/y.txt\n@@ -1 +1 @@\n-y\n+BAD\n", encoding="utf-8")
            zman = {"logs_dir": "logs", "anchor": "anchor.json", "vars": {"emit": ["emit.py"]},
                    "skip_classes": [{"match": ["emit.py", "deny.txt", "plants/**"], "reason": "the fixture"}],
                    "scopes": {"zg": {"cmd": f"{py} deny deny.txt e/x.txt", "paths": ["e/**"]},
                               "zr": {"cmd": f"{py} trace zr 0.0", "rerun": True, "paths": ["r/**"]},
                               "zt": {"cmd": f"{py} trace zt 0.0"},
                               "zf": {"cases_cmd": f"{py} ls d", "case_cmd": f"{py} deny deny.txt {{case}}",
                                      "expected": 2, "paths": ["d/**"]},
                               "zw": {"cases": {"p": f"{py} deny deny.txt w/p.txt", "q": f"{py} deny deny.txt w/q.txt"},
                                      "expected": 2, "paths": ["w/**"]},
                               "zp": {"cmd": f"{py} deny deny.txt p/y.txt", "paths": ["p/**"],
                                      "plants": [{"id": "y-bad", "patch": "plants/y.patch"}]}}}
            zmf, zlogs = tmp / "greens.json", zroot / "logs"

            def zrun(*args, task="Z", box="SELFBOX", man=None):
                trace.write_text("", encoding="utf-8")
                zmf.write_text(json.dumps(man or zman), encoding="utf-8")
                os.environ["PB_BOX"] = box
                out = io.StringIO()
                try:
                    with contextlib.redirect_stdout(out):
                        rc = main(["--manifest", str(zmf), "--root", str(zroot), "--no-progress", "--task", task] + list(args))
                finally:
                    os.environ["PB_BOX"] = "SELFBOX"
                return rc, out.getvalue(), [s[0] for s in spans() if s[0] != "rows"]

            def zlast():
                return records_in(zlogs / "loop_times.jsonl")[1][-1]

            def zadd(name, entry, task="ZX", mode="scope"):            # a record as a run on these bytes writes it
                with open(zlogs / "loop_times.jsonl", "a", encoding="utf-8") as fh:
                    fh.write(json.dumps({"ts": stamp(), "task": task, "mode": mode, "seconds": 0.0, "verdict": None,
                                         "tree": None, "box": "SELFBOX", "scopes": {name: entry}}) + "\n")

            def zkey(name):
                return fingerprint(zman, name, zroot, visible_files(zroot, zman, zlogs)), suite_hash(zman, name, zroot, zlogs)
            rc, out, ran = zrun("zg")
            first_ts = zlast()["ts"]
            check("the first run of a scope runs it, GO, its record keyed on its bytes (fingerprint, suite)",
                  rc == 0 and ran == ["e/x.txt"] and (zlast()["scopes"]["zg"].get("fingerprint"),
                                                      zlast()["scopes"]["zg"].get("suite")) == zkey("zg"), (rc, ran, out[-300:]))
            rc, out, ran = zrun("zg")
            rec = zlast()
            check("... again on the same bytes: nothing runs, `<scope>  GO (already GO on these bytes at <ts> by <task>, "
                  "fingerprint <12> — not re-run)` - whose pass it read - its counts that pass's",
                  rc == 0 and ran == [] and "1 not re-run" in out and "verify: 1 passed" in out
                  and re.search(r"^zg +GO \(already GO on these bytes at " + re.escape(first_ts)
                                + r" by Z, fingerprint \w{12} — not re-run\)$", out, re.M), (rc, ran, out[-500:]))
            check("... its record names the pass it stands on (`not_rerun`) and holds the scope in no `scopes`",
                  rec["not_rerun"] == {"zg": f"{first_ts} by Z"} and rec["scopes"] == {} and rec["verdict"] == "GO", rec)
            rc, out, ran = zrun("zg", task="Z2")
            check("another task on the same bytes: not run - the key is the bytes, never the task",
                  ran == [] and f"at {first_ts} by Z," in out, (ran, out[-300:]))
            rc, out, ran = zrun("zg", box="OTHERBOX")
            check("another box: it runs (a pass is read on its own box only)", ran == ["e/x.txt"], ran)
            rc, out, ran = zrun("zt")
            rc2, out2, ran2 = zrun("zt", task="Z3")
            (zroot / "r/k.txt").write_text("k2\n", encoding="utf-8")       # a file no scope of the call reads
            rc3, out3, ran3 = zrun("zt", task="Z3")
            check("a scope with no `paths` is keyed on the whole tree (DEC-5): the same tree reads its pass, any tracked "
                  "file edited runs it", ran == ["zt"] and ran2 == [] and "already GO on these bytes" in out2
                  and ran3 == ["zt"] and zlast()["tree"] == tree_id(zroot, zman, zlogs), (ran, ran2, ran3))
            rc, out, ran = zrun("zr")
            rc2, out2, ran2 = zrun("zr", task="Z3")
            check("`rerun: true`: a pass on its bytes stands for it like any scope (RL-11's first fork)",
                  ran == ["zr"] and ran2 == [] and "already GO on these bytes" in out2, (ran, ran2))
            rc, out, ran = zrun("zg", "--force")
            check("`--force` runs it again, and its record holds it", rc == 0 and ran == ["e/x.txt"]
                  and "zg" in zlast()["scopes"] and "not_rerun" not in zlast(), (ran, zlast()))
            (zroot / "e/x.txt").write_text("y\n", encoding="utf-8")
            rc, out, ran = zrun("zg")
            check("one byte of a path moved: it runs", ran == ["e/x.txt"], ran)
            (zroot / "deny.txt").write_text("BAD\nNOPE\n", encoding="utf-8")
            rc, out, ran = zrun("zg")
            check("a file its command reads outside its `paths` moved (the suite): it runs", ran == ["e/x.txt"], ran)
            (zroot / "e/x.txt").write_text("BAD\n", encoding="utf-8")
            rc, out, ran = zrun("zg")
            red_ts = zlast()["ts"]
            rc2, out2, ran2 = zrun("zg", task="Z4")
            rec2 = zlast()
            check("a known red (M1-T66, census_green GN-1): red on these bytes, the same call again, any task, starts 0 "
                  "commands - NO-GO, `still failing since <ts> by <task>` naming the run it reads",
                  rc == 1 and ran == ["e/x.txt"] and rc2 == 1 and ran2 == [] and "already GO" not in out2
                  and re.search(r"^zg +NO-GO \(still failing since " + re.escape(red_ts) + r" by Z, fingerprint \w{12} "
                                r"— not re-run", out2, re.M) and f"zg: still failing since {red_ts} by Z" in out2,
                  (rc, rc2, ran, ran2, out2[-500:]))
            check("... counted failed, never left out of the counts (`0 passed, 1 failed`, `1 still failing`); the record "
                  "names it in `still_failing` and holds it in no `scopes`, so the red it read stays the newest word",
                  "verify: 0 passed, 1 failed" in out2 and "1 still failing" in out2 and "0/1 scopes GO" in out2
                  and rec2.get("still_failing") == {"zg": f"{red_ts} by Z"} and rec2["scopes"] == {}
                  and rec2["verdict"] == "NO-GO", (out2[-400:], rec2))
            rc3, out3, ran3 = zrun("zg", task="Z4b")
            check("... a third call still reads the first red (`since` does not move while nothing runs)",
                  ran3 == [] and f"still failing since {red_ts} by Z," in out3, (ran3, out3[-300:]))
            real_gs = green_state
            _r, mout, mran = swap_("green_state", lambda *a_, **k_: (lambda st: ("GO",) + tuple(st[1:]) if st and st[0] == "NO-GO"
                                                                      else st)(real_gs(*a_, **k_)), lambda: zrun("zg", task="ZK1"))
            plant_("a reader that reads a known red as a pass: `already GO` - red (zero passes keeps its exit NO-GO)",
                   mran == [] and "already GO" in mout and "zero passed in total" in mout, (_r, mran, mout[-300:]))
            _r, mout, mran = swap_("red_counts", lambda c: (int(c.get("passed") or 0), 0, 0), lambda: zrun("zg", task="ZK2"))
            plant_("a known red left out of the counts (0 failed): the counts check reads red",
                   "verify: 0 passed, 0 failed" in mout, mout[-300:])
            rc, out, ran = zrun("zg", "--force", task="Z5")
            check("... `--force` runs a known red again (RL-11), red, and its record holds it",
                  rc == 1 and ran == ["e/x.txt"] and "zg" in zlast()["scopes"] and "still_failing" not in zlast(), (ran, zlast()))
            (zroot / "e/x.txt").write_text("fixed\n", encoding="utf-8")
            rc, out, ran = zrun("zg", task="Z6")
            check("... the fix: a file it stands on changed - it runs, GO (a red never hides a fix)",
                  rc == 0 and ran == ["e/x.txt"] and "still failing" not in out, (rc, ran, out[-300:]))

            def past_edit(name, logs, box, fp, suite, ad, case=None, tree=None, recs=None):   # the scope's newest red,
                for r in green_recs(logs):                                                   # any bytes
                    e = (r.get("scopes") or {}).get(name)
                    if r.get("mode") != "redarm" and isinstance(e, dict) and e.get("verdict") == "NO-GO":
                        return str(r.get("task", "?")), str(r.get("ts", "?")), {"failed": 1}
                return None
            (zroot / "e/x.txt").write_text("fixed again\n", encoding="utf-8")
            _r, mout, mran = swap_("known_red", past_edit, lambda: zrun("zg", task="ZK3"))
            plant_("a reader that reads the red past a file edit: the fix starts nothing, `still failing` - red",
                   mran == [] and "still failing since" in mout, (mran, mout[-300:]))
            (zroot / "e/x.txt").write_text("y\n", encoding="utf-8")
            rc, out, ran = zrun("zg")
            check("... bytes back to ones already GO: their pass stands (a red on other bytes says nothing of these)",
                  rc == 0 and ran == [] and "already GO on these bytes" in out, (ran, out[-300:]))
            fz, sz = zkey("zg")
            zadd("zg", {"verdict": "NO-GO", "passed": 0, "failed": 1, "skipped": 0, "fingerprint": fz, "suite": sz})
            rc, out, ran = zrun("zg")
            check("... a red on these bytes, newer than their pass, voids it: no pass read - it is a known red, read as "
                  "`still failing`, 0 commands, NO-GO", rc == 1 and ran == [] and "still failing since" in out
                  and "already GO" not in out, (rc, ran, out[-300:]))
            tool2 = tmp / "runner_copy.py"
            tool2.write_text(Path(__file__).read_text(encoding="utf-8"), encoding="utf-8")
            vz = visible_files(zroot, zman, zlogs)
            fa_ = fingerprint(zman, "zg", zroot, vz, tool2)
            tool2.write_text(tool2.read_text(encoding="utf-8") + "\n", encoding="utf-8")
            check("the runner is in the key: one byte of it moved, the fingerprint moves (no pass read across runners)",
                  fa_ and fa_ != fingerprint(zman, "zg", zroot, vz, tool2))
            # -- the cases: a `--case` pass is one case's; a whole run skips the cases already GO
            rc, out, ran = zrun("zf", "--case", "d/a.txt", task="ZC")
            fa = zlast()["scopes"]["zf"]
            rc2, out2, ran2 = zrun("zf", "--case", "d/a.txt", task="ZD")
            rc3, out3, ran3 = zrun("zf", "--case", "d/b.txt", task="ZC")
            check("`--case` writes its case's key (`case_fingerprint`, `case_go`), no whole `fingerprint`; the same case "
                  "again, any task, is not run; another case runs",
                  ran == ["d/a.txt"] and fa.get("case_fingerprint") == zkey("zf")[0] and "d/a.txt" in fa.get("case_go", {})
                  and "fingerprint" not in fa and ran2 == [] and "already GO on these bytes" in out2 and ran3 == ["d/b.txt"],
                  (ran, fa, ran2, ran3))
            rc, out, ran = zrun("zf", task="ZE")
            zfe = zlast()["scopes"].get("zf") or {}
            check("... the whole scope after both its cases went GO: no case runs, GO, its counts theirs, and it writes the "
                  "whole scope's key with the passes it stands on (`reused`)",
                  rc == 0 and ran == [] and re.search(r"^zf +2/0/0 .*GO \(2 case\(s\) already GO on these bytes", out, re.M)
                  and zfe.get("fingerprint") == zkey("zf")[0] and set(zfe.get("reused") or {}) == {"d/a.txt", "d/b.txt"},
                  (ran, out[-400:], zfe))
            (zroot / "d/a.txt").write_text("a2\n", encoding="utf-8")
            zrun("zf", "--case", "d/a.txt", task="ZF")
            rc, out, ran = zrun("zf", task="ZF")
            check("a case went GO, then the whole scope: only the other case runs; the record holds every case's word",
                  rc == 0 and ran == ["d/b.txt"] and "(1 case(s) already GO on these bytes" in out
                  and set(zlast()["scopes"]["zf"].get("case_go") or {}) == {"d/a.txt", "d/b.txt"}, (ran, out[-400:]))
            rc, out, ran = zrun("zw", "--case", "p", task="ZW")
            rc2, out2, ran2 = zrun("zw", task="ZW")
            check("... a `cases` table's entries too: `p` went GO by `--case`, the whole runs `q` alone",
                  ran == ["w/p.txt"] and ran2 == ["w/q.txt"] and rc2 == 0, (ran, ran2, out2[-300:]))
            ff, sf = zkey("zf")
            zred = {"verdict": "NO-GO", "passed": 0, "failed": 1, "skipped": 0, "case_fingerprint": ff, "suite": sf,
                    "case_go": {}, "case_red": ["d/a.txt"]}
            zadd("zf", zred)
            _r, mout, mran = swap_("case_reds", lambda *a_, **k_: {}, lambda: zrun("zf", task="ZG0"))
            plant_("a whole run that reads no case's red: the red case starts again - red", mran == ["d/a.txt"], mran)
            zadd("zf", zred)                                        # the mutant's run voided it: the red again
            rc, out, ran = zrun("zf", task="ZG")
            rc2, out2, ran2 = zrun("zf", "--case", "d/b.txt", task="ZG")
            check("a red of one case voids that case's pass and the whole's: the whole starts nothing - that case read "
                  "`still failing`, counted failed, the other case's pass read; NO-GO",
                  rc == 1 and ran == [] and ran2 == [] and "verify: 1 passed, 1 failed" in out and re.search(
                      r"^zf +.*NO-GO.*\(1 case\(s\) still failing on these bytes — not re-run: d/a\.txt since \S+ by ZX\)",
                      out, re.M), (ran, ran2, out[-400:]))
            rc3, out3, ran3 = zrun("zf", "--case", "d/a.txt", task="ZG2")
            check("... `--case` of that case: its own red on these bytes, read - 0 commands, `still failing since`",
                  rc3 == 1 and ran3 == [] and re.search(r"^zf +NO-GO \(still failing since \S+ by ZG,", out3, re.M),
                  (ran3, out3[-300:]))
            rc, out, ran = zrun("zf", "--case", "d/a.txt", "--force", task="ZH")
            check("`--force` with `--case` runs it", ran == ["d/a.txt"], ran)
            # -- the loop: --all and --changed read the passes, --all --force runs everything
            rc, out, ran = zrun("--all", "-j", "1", task="ZL")
            rc2, out2, ran2 = zrun("--all", "-j", "1", task="ZL2")
            check("`--all` reads the passes; the same call again on the same bytes starts nothing",
                  "e/x.txt" not in ran and ran2 == [] and "not re-run" in out2, (ran, ran2, out2[-400:]))
            rc, out, ran = zrun("--all", "--force", "-j", "1", task="ZL3")
            check("`--all --force`: every scope runs - the budget's loop", sorted(ran) == sorted(
                ["e/x.txt", "zr", "zt", "d/a.txt", "d/b.txt", "w/p.txt", "w/q.txt", "p/y.txt"]) and "already GO" not in out,
                (ran, out[-300:]))
            rc, out, ran = zrun("--all", "--measure", "-j", "1", task="ZL4")
            check("`--all --measure`: every scope runs, as --force; the record says `kind: measure`", sorted(ran) == sorted(
                ["e/x.txt", "zr", "zt", "d/a.txt", "d/b.txt", "w/p.txt", "w/q.txt", "p/y.txt"]) and "already GO" not in out
                and zlast().get("kind") == "measure" and zlast().get("tier") == "complete", (ran, out[-300:]))
            rc, out, ran = zrun("zg", "--measure", task="ZL5")
            check("`<scope> --measure` runs it though GO on these bytes, `kind: measure`",
                  ran == ["e/x.txt"] and zlast().get("kind") == "measure" and zlast().get("mode") == "scope", (ran, out[-300:]))
            rc, out, ran = zrun("--changed", "--measure", task="Z")
            check("`--measure` with `--changed` is no call: nothing run, the calls printed",
                  rc == 1 and ran == [] and "--all --measure" in out and "the calls:" in out, out[-300:])
            rc, out, ran = zrun("--changed", "--force", task="Z")
            check("`--force` with `--changed` is no call: nothing run, the calls printed",
                  rc == 1 and ran == [] and "--all --force" in out and "the calls:" in out, out[-300:])
            (zroot / "e/x.txt").write_text("x\n", encoding="utf-8")
            zrun("zg", task="ZM")
            (zroot / "anchor.json").unlink(missing_ok=True)                  # the anchor forgot: --changed chooses it
            rc, out, ran = zrun("--changed", task="ZM2")
            check("`--changed`: a scope GO on these bytes (any task's) is not re-run - named, GO",
                  "e/x.txt" not in ran and re.search(r"^zg +GO \(already GO on these bytes at \S+ by ZM, ", out, re.M),
                  (ran, out[-400:]))
            # -- a scope that reads outside the tree, `outside: true`: no pass is read for it (M1-D9) ------------------
            (zroot / "o").mkdir()
            for f_, v_ in (("o/a.txt", "a"), ("o/b.txt", "b"), ("o/y.txt", "y")):
                (zroot / f_).write_text(v_ + "\n", encoding="utf-8")
            (zroot / "plants/oy.patch").write_text("--- a/o/y.txt\n+++ b/o/y.txt\n@@ -1 +1 @@\n-y\n+BAD\n", encoding="utf-8")
            oman = dict(zman, scopes={**zman["scopes"],
                                      "zo": {"cmd": f"{py} trace zo 0.0", "outside": True, "paths": ["o/**"]},
                                      "zoc": {"cases": {"a": f"{py} deny deny.txt o/a.txt", "b": f"{py} deny deny.txt o/b.txt"},
                                              "expected": 2, "outside": True, "paths": ["o/**"]},
                                      "zop": {"cmd": f"{py} deny deny.txt o/y.txt", "outside": True, "paths": ["o/**"],
                                              "plants": [{"id": "oy-bad", "patch": "plants/oy.patch"}]}})
            blind = lambda call: swap_("outside", lambda _s: False, call)   # noqa: E731 - a reader that reads the mark's pass
            zrun("zo", "zg", man=oman, task="ZO1")
            rc, out, ran = zrun("zo", "zg", man=oman, task="ZO2")
            check("`outside: true`: GO on unchanged bytes, the second call starts it again, its line saying why; the "
                  "unmarked scope beside it is read", rc == 0 and ran == ["zo"] and re.search(
                      r"^zo +1/0/0 .*GO \(`outside`: reads outside the tree, run at every call - no pass read\)$", out, re.M)
                  and re.search(r"^zg +GO \(already GO on these bytes", out, re.M), (ran, out[-500:]))
            _r, _o, mran = blind(lambda: zrun("zo", "zg", man=oman, task="ZO3"))
            plant_("a reader of the whole scope's pass that reads a marked scope's: the second call starts nothing - red",
                   mran == [], mran)
            zrun("zoc", "--case", "a", man=oman, task="ZO4")
            rc, out, ran = zrun("zoc", "--case", "a", man=oman, task="ZO5")
            check("... `--case` of a marked scope: the case GO on these bytes runs again", rc == 0 and ran == ["o/a.txt"], ran)
            _r, _o, mran = blind(lambda: zrun("zoc", "--case", "a", man=oman, task="ZO6"))
            plant_("a `--case` reader that reads a marked scope's case pass: nothing runs - red", mran == [], mran)
            rc, out, ran = zrun("zoc", man=oman, task="ZO7")
            check("... the whole marked scope after a `--case` pass: every case runs, none read (`case_greens`)",
                  rc == 0 and sorted(ran) == ["o/a.txt", "o/b.txt"] and "already GO" not in out, (ran, out[-300:]))
            (zroot / "o/b.txt").write_text("b2\n", encoding="utf-8")        # the whole's pass void: the case reader alone
            zrun("zoc", "--case", "a", man=oman, task="ZO8")
            _r, _o, mran = blind(lambda: zrun("zoc", man=oman, task="ZO9"))
            plant_("a case reader that reads a marked scope's case pass: the whole runs `b` alone - red", mran == ["o/b.txt"], mran)
            zrun("zop", man=oman, task="ZO10")
            zrun("--redarm", "zop", man=oman, task="ZO11")
            forget(zlogs / "loop_times.jsonl")
            rc, out, ran = zrun("--redarm", "zop", man=oman, task="ZO12")
            check("... its red arm: a pass of the tree and a copy record stand, and the clean copy runs again, its line "
                  "saying why; the plant RED", rc == 0 and ran.count("o/y.txt") == 2 and re.search(
                      r"^zop · clean · GO \(`outside`", out, re.M) and "clean: proven" not in out, (ran, out[-500:]))
            forget(zlogs / "loop_times.jsonl")
            _r, mout, mran = blind(lambda: zrun("--redarm", "zop", man=oman, task="ZO13"))
            plant_("a clean proof that reads a marked scope's pass: the plants only, `clean: proven` - red",
                   mran.count("o/y.txt") == 1 and "clean: proven" in mout, (mran, mout[-300:]))
            zrun("--all", "-j", "1", man=oman, task="ZO14")
            rc, out, ran = zrun("--all", "-j", "1", man=oman, task="ZO15")
            check("... `--all` twice on the same bytes: the second starts the marked scopes alone",
                  sorted(ran) == ["o/a.txt", "o/b.txt", "o/y.txt", "zo"], (ran, out[-400:]))
            _r, _o, mran = blind(lambda: zrun("--all", "-j", "1", man=oman, task="ZO16"))
            plant_("an `--all` that reads a marked scope's pass: nothing starts - red", mran == [], mran)
            (zroot / "anchor.json").unlink(missing_ok=True)
            rc, out, ran = zrun("--changed", man=oman, task="ZO17")
            check("... `--changed`: a marked scope it chooses runs, GO on these bytes; an unmarked one is read",
                  "zo" in ran and "e/x.txt" not in ran and re.search(r"^zg +GO \(already GO", out, re.M), (ran, out[-400:]))
            (zroot / "anchor.json").unlink(missing_ok=True)
            _r, _o, mran = blind(lambda: zrun("--changed", man=oman, task="ZO18"))
            plant_("a `--changed` that reads a marked scope's pass: it is not started - red", "zo" not in mran, mran)
            rc, out, _ran = zrun("list", man=oman)
            check("`list` shows the mark", re.search(r"^zo +.* · outside", out, re.M) and not re.search(
                r"^zg +.*outside", out, re.M), out[-600:])
            (zroot / "o/x.txt").write_text("BAD\n", encoding="utf-8")          # a marked scope red by design (drift)
            xoman = dict(oman, scopes={**oman["scopes"], "zox": {"cmd": f"{py} deny deny.txt o/x.txt", "outside": True,
                                                                 "paths": ["o/**"]}})
            zrun("zox", man=xoman, task="ZO19")
            rc, out, ran = zrun("zox", man=xoman, task="ZO20")
            check("... a marked scope's red is never a known red (M1-T66; M1-D9): red, the same call again starts it, "
                  "NO-GO, no `still failing`, its line saying why", rc == 1 and ran == ["o/x.txt"]
                  and "still failing" not in out and re.search(r"^zox +0/1/0 .*NO-GO \(`outside`", out, re.M), (ran, out[-400:]))
            _r, mout, mran = blind(lambda: zrun("zox", man=xoman, task="ZO21"))
            plant_("a known-red reader that reads a marked scope's red: nothing starts, `still failing` - red",
                   mran == [] and "still failing since" in mout, (mran, mout[-300:]))
            for f_ in ("o/a.txt", "o/b.txt", "o/y.txt", "o/x.txt", "plants/oy.patch"):
                (zroot / f_).unlink()
            (zroot / "o").rmdir()
            # -- `tree_extra` in the key (M1-D10): only the files no scope's `paths` and no skip class hold
            xman = json.loads(json.dumps(zman))
            xman["tree_extra"] = ["x"]
            xman["skip_classes"][0]["match"].append("x/s/**")
            xman["scopes"]["zg"]["paths"] = ["e/**", "x/g/**"]
            for f_, v_ in (("x/s/n.md", "n"), ("x/g/k.txt", "k"), ("x/u.txt", "u")):
                (zroot / f_).parent.mkdir(parents=True, exist_ok=True)
                (zroot / f_).write_text(v_ + "\n", encoding="utf-8")

            def xmut(mutant, f_, v_, task):          # under the mutant: its own pass booked, `f_` edited, the call
                xrec = zlogs / "loop_times.jsonl"     # read - the records put back as found
                saved_x = xrec.read_bytes()

                def two():
                    zrun("zg", "zp", man=xman, task=task)
                    (zroot / f_).write_text(v_ + "\n", encoding="utf-8")
                    return zrun("zg", "zp", man=xman, task=task)
                try:
                    return swap_("shared_extra", mutant, two)
                finally:
                    xrec.write_bytes(saved_x)
            zrun("zg", "zp", man=xman, task="ZX1")
            (zroot / "x/s/n.md").write_text("n2\n", encoding="utf-8")
            rc, out, ran = zrun("zg", "zp", man=xman, task="ZX2")
            check("a `tree_extra` file a skip class names moved: every pass stands - it is graded by no scope",
                  rc == 0 and ran == [] and "2 not re-run" in out, (rc, ran, out[-300:]))
            _r, _o, mran = xmut(lambda man, root, logs: extra_files(root, man, logs), "x/s/n.md", "n3", "ZX3")
            plant_("a suite that hashes the skip-class file: the passes fall - red", sorted(mran) == ["e/x.txt", "p/y.txt"], mran)
            (zroot / "x/g/k.txt").write_text("k2\n", encoding="utf-8")
            rc, out, ran = zrun("zg", "zp", man=xman, task="ZX4")
            check("a `tree_extra` file one scope's `paths` match moved: that scope's pass falls, the other's stands",
                  rc == 0 and ran == ["e/x.txt"] and re.search(r"^zp +GO \(already GO", out, re.M), (rc, ran, out[-300:]))
            (zroot / "x/u.txt").write_text("u2\n", encoding="utf-8")
            rc, out, ran = zrun("zg", "zp", man=xman, task="ZX5")
            check("a `tree_extra` file no `paths` and no skip class hold moved (a denylist every scope reads): every "
                  "pass falls", rc == 0 and sorted(ran) == ["e/x.txt", "p/y.txt"], (rc, ran, out[-300:]))
            _r, _o, mran = xmut(lambda man, root, logs: [], "x/u.txt", "u3", "ZX6")
            plant_("a suite that drops the unmatched file: the passes stand - red", mran == [], mran)
            for f_ in ("x/s/n.md", "x/g/k.txt", "x/u.txt"):
                (zroot / f_).unlink()
            for d_ in ("x/s", "x/g", "x"):
                (zroot / d_).rmdir()
            # -- the run mode in the key: `adapter_vars` (census_green GM-1)
            aman = dict(zman, adapter_vars=["PB_SELF_ADAPTER"])
            os.environ["PB_SELF_ADAPTER"] = "a"
            try:
                rc, out, ran = zrun("zg", "--force", task="ZA", man=aman)
                ent_a = zlast()["scopes"]["zg"]
                rc2, out2, ran2 = zrun("zg", task="ZA", man=aman)
                os.environ["PB_SELF_ADAPTER"] = "b"
                rc3, out3, ran3 = zrun("zg", task="ZA", man=aman)
                check("`adapter_vars`: a pass records the run mode; the same mode reads it, another mode runs the scope",
                      ent_a.get("adapter") == {"PB_SELF_ADAPTER": "a"} and ran2 == [] and ran3 == ["e/x.txt"], (ent_a, ran2, ran3))
                os.environ["PB_SELF_ADAPTER"] = "c"
                rcm = swap_("adapter_of", lambda man: {}, lambda: zrun("zg", task="ZA", man=aman))
                plant_("a key that drops the run mode reads another mode's pass (GM-1)", rcm[2] == [], rcm[2])
                rc, out, ran = zrun("zg", task="ZA", man=dict(zman, adapter_vars="PB_SELF_ADAPTER"))
                check("a bad `adapter_vars`: no pass read, the scope runs", ran == ["e/x.txt"], ran)
            finally:
                os.environ.pop("PB_SELF_ADAPTER", None)
            # -- the red arm runs the plants only: its clean copy is the scope's own pass (M1-T36, from M1-D1)
            first = "make it first: python3 tools/pb/verify.py zp --task ZR"
            (zroot / "p/z.txt").write_text("z0\n", encoding="utf-8")
            zforget = lambda: forget(zlogs / "loop_times.jsonl")          # noqa: E731 - a plant to arm: no proof stands
            zforget()
            rc, out, ran = zrun("--redarm", "zp", task="ZR")
            check("--redarm <scope> with no pass on these bytes: no arm runs, NO-GO naming why and the run to make first",
                  rc == 1 and ran == [] and first in out and "(a path, a plant or the runner edited since) - no arm run" in out,
                  (rc, ran, out[-400:]))
            zrun("zp", task="ZR")
            zg_ = zlast()
            zforget()
            rc, out, ran = zrun("--redarm", "zp", task="ZR")
            check("--redarm <scope>: one arm, the plant, RED; its clean line names the pass it stands on",
                  rc == 0 and ran == ["p/y.txt"] and f"zp · clean: proven by ZR {zg_['ts']} " in out and "y-bad · RED" in out,
                  (rc, ran, out[-400:]))
            (zroot / "p/z.txt").write_text("z1\n", encoding="utf-8")
            zforget()
            rc, out, ran = zrun("--redarm", "zp", task="ZR")
            check("... a path edited since that pass: no arm, NO-GO `(a path, a plant or the runner edited since)`",
                  rc == 1 and ran == [] and "(a path, a plant or the runner edited since)" in out, out[-300:])
            rc, out, ran = zrun("--redarm", "zp", "--with-clean", task="ZR")
            zforget()
            rc2, out2, ran2 = zrun("--redarm", "zp", task="ZR")
            check("--with-clean: a fresh clean arm beside the plant, recorded; the next plants-only call stands on it",
                  rc == 0 and ran == ["p/y.txt", "p/y.txt"] and "zp · clean · GO" in out and ran2 == ["p/y.txt"]
                  and "clean: proven by ZR" in out2, (ran, ran2, out2[-300:]))
            rc, out, ran = zrun("zp", "--with-clean", task="ZR")
            check("--with-clean without --redarm <scope> is no call", rc == 1 and ran == [] and "the calls:" in out, out[-300:])
            zrun("zp", "--force", box="OTHERBOX", task="ZR")
            (zroot / "p/z.txt").write_text("z2\n", encoding="utf-8")
            zrun("zp", box="OTHERBOX", task="ZR")
            zforget()
            rc, out, ran = zrun("--redarm", "zp", task="ZR")
            check("... another box's pass on these bytes: NO-GO `(another box)` (GM-2)", rc == 1 and "(another box)" in out,
                  out[-300:])
            aman2 = dict(zman, adapter_vars=["PB_SELF_ADAPTER"])
            try:
                os.environ["PB_SELF_ADAPTER"] = "a"
                zrun("zp", task="ZR", man=aman2)
                os.environ["PB_SELF_ADAPTER"] = "b"
                zforget()
                rc, out, ran = zrun("--redarm", "zp", task="ZR", man=aman2)
            finally:
                os.environ.pop("PB_SELF_ADAPTER", None)
            check("... another adapter's pass on these bytes: NO-GO `(another adapter)` (GM-2, M1-V6 F-6)",
                  rc == 1 and ran == [] and "(another adapter) - no arm run" in out, out[-300:])
            check("... a scope no record names: `never run` (M1-V6 F-6)",
                  green_why("zq", zlogs, "SELFBOX", *zkey("zp"), {}) == "never run", green_why("zq", zlogs, "SELFBOX", *zkey("zp"), {}))
            zadd("zp", {"verdict": "NO-GO", "passed": 0, "failed": 1, "skipped": 0, "fingerprint": zkey("zp")[0],
                        "suite": zkey("zp")[1]})
            zforget()
            rc, out, ran = zrun("--redarm", "zp", task="ZR")
            check("... a red on these bytes: NO-GO `(red)`", rc == 1 and "(red) - no arm run" in out, out[-300:])
            rcm = swap_("green_why", lambda *a, **k: "never run", lambda: zrun("--redarm", "zp", task="ZR"))
            plant_("a NO-GO that names no reason (always `never run`): the red is not named (GM-2)",
                   "(red)" not in rcm[1], rcm[1][-200:])
            zrun("zp", task="ZR")
            claim = lambda: run_scopes(zman, ["zp"], zroot, "ZQ", 1, mode="all", hook=lambda fresh=None: loop_checks(  # noqa: E731
                zman, zroot, "ZQ", 1, "SELFBOX", zmf, block=None, changed=[], mchanges={"zp": "changed"}, fresh=fresh))
            (zroot / "p/z.txt").write_text("z3\n", encoding="utf-8")
            trace.write_text("", encoding="utf-8")
            zforget()
            rl = claim()
            cl = [json.loads(x) for x in (zlogs / "loop_times.jsonl").read_text(encoding="utf-8").splitlines()][-2]
            check("the claim's plant check: its clean copy is the pass the same claim just made - the scope and one plant "
                  "arm, no clean; the campaign recorded (`claim`) for the next claim to read (A-45)",
                  not rl["failures"] and len(spans()) == 2 and any(x.startswith("zp · clean: proven by ZQ ") for x in rl["lines"])
                  and cl["mode"] == "redarm" and cl.get("claim") is True and cl["scopes"]["zp"]["plants"] == {"y-bad": "RED"},
                  (rl["failures"], spans(), cl))
            (zroot / "p/z.txt").write_text("z4\n", encoding="utf-8")
            real_lc = loop_checks
            trace.write_text("", encoding="utf-8")
            zforget()
            rl = swap_("loop_checks", lambda *a, **k: real_lc(*a, **dict(k, fresh=None)), claim)
            plant_("a plant check that does not read the claim's own pass: a clean arm on the same bytes",
                   len(spans()) == 3, spans())
            # -- the mutants: each turns one check above red
            real_gs, real_ev, real_fz, real_su, real_gr = green_state, evidence, fingerprint, suite_hash, green_recs
            (zroot / "e/x.txt").write_text("x2\n", encoding="utf-8")
            zrun("zg", task="ZP1")
            rcm = swap_("green_state", lambda *a, **k: (lambda st: st if st and st[1] == "ZP2" else None)(real_gs(*a, **k)),
                        lambda: zrun("zg", task="ZP2"))
            plant_("a reader keyed on the task again: another task's pass on the same bytes is run again", rcm[2] == ["e/x.txt"],
                   rcm[2])
            rcm = swap_("green_recs", lambda logs: [dict(r, box="OTHERBOX") for r in real_gr(logs)],
                        lambda: zrun("zg", task="ZP2", box="OTHERBOX"))
            plant_("a reader that reads every box's pass as this box's: another box's pass is read", rcm[2] == [], rcm[2])
            (zroot / "d/b.txt").write_text("b3\n", encoding="utf-8")
            zrun("zf", "--case", "d/a.txt", task="ZP3")
            rcm = swap_("evidence", lambda *a, **k: (lambda ev: (ev[0] or ("GO" if ev[1] and None not in ev[1].values()
                                                                             else None), ev[1]) if ev else ev)(
                real_ev(*a, **k)), lambda: zrun("zf", task="ZP3"))
            plant_("a `--case` run read as the whole scope: the whole skips a case never run (a case vouched wider than "
                   "its pass)", rcm[2] == [], rcm[2])
            (zroot / "e/x.txt").write_text("BAD\n", encoding="utf-8")
            zrun("zg", task="ZP4")
            rcm = swap_("green_state", lambda *a, **k: (lambda st: ("GO",) + st[1:] if st else st)(real_gs(*a, **k)),
                        lambda: zrun("zg", task="ZP4"))
            plant_("a red read as GO: the red is not run again", rcm[2] == [], rcm[2])
            (zroot / "e/x.txt").write_text("x3\n", encoding="utf-8")
            rcm = swap_("fingerprint", lambda *a, **k: "same" if real_fz(*a, **k) else None,
                        lambda: (zrun("zg", task="ZP5"), (zroot / "e/o.txt").write_text("o4\n", encoding="utf-8"),
                                 zrun("zg", task="ZP5"))[2])
            plant_("a key that does not read the bytes: a moved byte read as a pass", rcm[2] == [], rcm)
            rcm = swap_("suite_hash", lambda *a, **k: "s" if real_su(*a, **k) else None,
                        lambda: (zrun("zg", task="ZP6"), (zroot / "deny.txt").write_text("BAD\nNEVER\n", encoding="utf-8"),
                                 zrun("zg", task="ZP6"))[2])
            plant_("a key too narrow (a file the command reads outside `paths` not hashed): its edit read as a pass",
                   rcm[2] == [], rcm)
            zrun("zt", task="ZP7")
            (zroot / "r/k.txt").write_text("k3\n", encoding="utf-8")
            rcm = swap_("evidence", lambda r, e, fp, suite, tree=None, arms=False: real_ev(r, e, fp, suite, None, arms),
                        lambda: zrun("zt", task="ZP7"))
            plant_("a key that drops the tree for a scope with no `paths` (DEC-5): a moved tree read as a pass",
                   rcm[2] == [], rcm[2])
            rcm = swap_("green_state", lambda *a, **k: None, lambda: zrun("zg", task="ZP5"))
            plant_("a reader that never finds a pass runs the scope again (the arm the checks above stand on)",
                   rcm[2] == ["e/x.txt"], rcm)
            rep = cmd_report({"scopes": {"a": {}}, "logs_dir": "logs"}, zroot)
            check("report: the scopes not re-run are counted apart, never as a redundant loop",
                  "not re-run " in rep["counts"] and any(ln.startswith("not re-run: ") for ln in rep["lines"]),
                  (rep["counts"], rep["lines"][-4:]))
            # -- the audit: every call that starts a test command, two identical calls on unmoved bytes
            for d_ in ("e/x.txt", "d/a.txt", "d/b.txt", "w/p.txt", "w/q.txt", "p/z.txt", "deny.txt"):
                (zroot / d_).write_text("BAD\n" if d_ == "deny.txt" else "fresh\n", encoding="utf-8")
            (zroot / "anchor.json").unlink(missing_ok=True)
            for call in (("zg",), ("zf", "--case", "d/a.txt"), ("zf",), ("--changed",), ("--all", "-j", "1"),
                         ("--redarm", "zp"), ("--redarm", "--moved")):
                a1, a2 = zrun(*call, task="ZU"), zrun(*call, task="ZU")
                check(f"audit: `{' '.join(call)}` twice on the same bytes - the second starts no command, no clean arm "
                      f"(M1-T65: a plant red on these bytes is vouched, never armed twice)",
                      len(a2[2]) == 0 and " · clean · " not in a2[1] and a2[0] == 0, (a1[2], a2[2], a2[1][-300:]))

            # -- G · --redarm: one scratch copy per plant ------------------------------------------------
            proot = tmp / "proj"
            for d in ("plants", "images", "models", ".venv", "sub/data"):
                (proot / d).mkdir(parents=True)
            (proot / "emit.py").write_text(EMIT, encoding="utf-8")
            (proot / "data.txt").write_text("ok\n", encoding="utf-8")
            (proot / "other.txt").write_text("fine\n", encoding="utf-8")
            (proot / "images/a.png").write_bytes(b"\x89PNG")
            (proot / "models/m.bin").write_bytes(b"M")
            (proot / ".venv/pyvenv.cfg").write_text("x", encoding="utf-8")
            (proot / "sub/data/d.csv").write_text("d", encoding="utf-8")
            (proot / "plants/bug.patch").write_text("--- a/data.txt\n+++ b/data.txt\n@@ -1 +1 @@\n-ok\n+BUG\n", encoding="utf-8")
            (proot / "plants/nop.patch").write_text("--- a/other.txt\n+++ b/other.txt\n@@ -1 +1 @@\n-fine\n+still fine\n",
                                                    encoding="utf-8")
            (proot / "plants/off.patch").write_text("--- a/data.txt\n+++ b/data.txt\n@@ -1 +1 @@\n-not there\n+BUG\n",
                                                    encoding="utf-8")
            (proot / "plant.py").write_text("open('data.txt', 'w').write('BUG')\n", encoding="utf-8")
            pman = {"logs_dir": "logs", "vars": {"emit": ["emit.py"]},
                    "scopes": {"chk": {"cmd": f"{py} check data.txt",
                                       "plants": [{"id": "diff", "patch": "plants/bug.patch"},
                                                  {"id": "fn", "patch": "{python} -S plant.py", "targets": ["data.txt"]}]},
                               "unarmed": {"cmd": f"{py} check data.txt"}}}
            before = {p: p.read_bytes() for p in proot.rglob("*") if p.is_file()}
            rr = redarm(pman, "chk", proot, "T9", 2, box="SELFBOX")
            check("--redarm: the clean copy GO, a patch plant and a function plant each RED -> GO",
                  not rr["failures"] and not rr["nogo"] and rr["data"]["red"] == 2, (rr["lines"], rr["failures"]))
            check("--redarm writes nothing in the tree but its log and its record",
                  {p: p.read_bytes() for p in proot.rglob("*") if p.is_file() and "logs" not in p.parts} == before)
            share_n = str(max(1, (os.cpu_count() or 1) // 2))        # two arms in a pool of two: each its half of the CPUs
            tman = {"logs_dir": "logs", "vars": {"emit": ["emit.py"]},
                    "scopes": {"th": {"cmd": f"{py} threads {share_n} data.txt", "plants": [{"id": "td", "patch": "plants/bug.patch"}]}}}
            rt = redarm(tman, "th", proot, "T9", 2, box="SELFBOX", record=False)
            rm = swap_("THREAD_VARS", (), lambda: redarm(tman, "th", proot, "T9", 2, box="SELFBOX", record=False))
            check("an arm's commands get its share of the CPUs as their thread pools (cpus // max(jobs, arms x jobs each)): "
                  "the clean reads it and GO, the plant RED",
                  not rt["failures"] and rt["data"]["red"] == 1 and rt["data"]["clean"] == "GO", (rt["lines"], rt["failures"]))
            plant_("`THREAD_VARS` swapped out: red - the arm's commands read another count, the clean copy NO-GO",
                   rm["data"]["clean"] == "NO-GO", rm["lines"])
            check("arm_threads: the CPUs over the larger of the jobs and the arms x jobs each, at least 1; a caller's value wins",
                  arm_threads(4, 2, 2, env={}, cpus=32) == dict.fromkeys(THREAD_VARS, "8")
                  and arm_threads(1, 1, 1, env={}, cpus=1) == dict.fromkeys(THREAD_VARS, "1")
                  and arm_threads(2, 2, 1, env={"OMP_NUM_THREADS": "3"}, cpus=8)["OMP_NUM_THREADS"] == "3")
            # -- G2 · what a command is told, and how a stopped run stops it (M1-T37i; census L-41, L-42, L-45, L-54, L-111, L-114)
            qp = lambda p_: shlex.quote(str(p_))                                  # noqa: E731
            saved_env = {k: os.environ.pop(k, None) for k in ("PB_PYTHON", "PYTHONFAULTHANDLER", SRC_ENV)}   # a caller's own: none
            try:
                def one_run(scopes_, *args_):
                    rc_, out_ = run_({"x": clean["a"], **scopes_}, *args_)
                    return rc_, out_
                rc, out = run_({"pb": {"cmd": f"{py} pbpy"}}, "pb", "--force")
                check("every command's environment carries `PB_PYTHON` (this interpreter) and `PYTHONFAULTHANDLER=1`: GO",
                      rc == 0 and re.search(r"^pb +1/0/0 .*GO", out, re.M) is not None, out[-300:])
                real_ce = case_env
                plant_("an environment without `PB_PYTHON`: `case_env` left out - red, the command reads neither",
                       swap_("case_env", lambda env: env, lambda: run_({"pb": {"cmd": f"{py} pbpy"}}, "pb", "--force"))[0] == 1)
                check("case_env: both set, and PB_PYTHON is the harness's own interpreter",
                      real_ce({})["PB_PYTHON"] == sys.executable and real_ce({})["PYTHONFAULTHANDLER"] == "1")

                src = src_root(tmp)
                sr_scope = {"sr": {"cmd": f"{py} srcroot {qp(src)}"}}
                rc, out = run_(sr_scope, "sr", "--force")
                check("`PB_SRC_ROOT` reaches a scope command: the tree under test, absolute", rc == 0, out[-300:])
                sman = {"logs_dir": "logs", "vars": {"emit": ["emit.py"]},
                        "scopes": {"sr": {"cmd": f"{py} srcroot {qp(src_root(proot))} copy data.txt",
                                          "plants": [{"id": "fn", "patch": f"{py} bugif {qp(src_root(proot))} data.txt",
                                                      "targets": ["data.txt"]}]}}}

                def src_seen():
                    """a scope run in the tree, and a red arm: its clean copy and its plant's command each told the SOURCE tree"""
                    rc_, out_ = run_(sr_scope, "sr", "--force")
                    ra = redarm(sman, "sr", proot, "T9", 2, box="SELFBOX", record=False)
                    return rc_ == 0 and not ra["failures"] and not ra["nogo"] and ra["data"]["red"] == 1 \
                        and ra["data"]["clean"] == "GO", (rc_, ra["lines"], ra["failures"])
                ok, detail = src_seen()
                check("a red arm's clean copy and its plant's command are told the source tree, never the copy: the copy "
                      "runs elsewhere, the plant reddens it by what it was told, GO", ok, detail)
                plant_("`verify_drops_src_root`: the source tree not exported - red, the scope and the arm read another root",
                       not swap_("src_root", lambda root: "", src_seen)[0])

                # -- a stopped run stops the commands it started, and no others
                hdir = tmp / "hang"
                hdir.mkdir()
                hang = lambda pre, n: f"{py} hang {qp(hdir / pre)} {qp(hdir / 'mark')} {n}"   # noqa: E731
                hpids = lambda pre: [int(p_.name.rsplit(".", 1)[1]) for p_ in hdir.glob(pre + ".*")]   # noqa: E731
                nrec = lambda d_: (len((d_ / "loop_times.jsonl").read_text(encoding="utf-8").splitlines())   # noqa: E731
                                   if (d_ / "loop_times.jsonl").is_file() else 0)

                def stopped(sig, call, want, logs_d):
                    """a run stopped by `sig` once `want` of its commands are up -> what it left: (rc, out, ok, why)"""
                    for p_ in list(hdir.iterdir()):
                        p_.unlink()
                    n0 = nrec(logs_d)
                    foreign = subprocess.Popen([sys.executable, "-c", "import time; time.sleep(60)"], **new_group())
                    box_ = {}

                    def kick():
                        end = time.monotonic() + 30
                        while len(hpids("a")) < want and time.monotonic() < end:
                            time.sleep(0.01)
                        time.sleep(0.1)
                        os.kill(os.getpid(), sig)
                    th = threading.Thread(target=kick, daemon=True)
                    th.start()
                    try:
                        box_["rc"], box_["out"] = call()
                    finally:
                        th.join()
                        up = hpids("a")
                        alive = [pid for pid in up if not gone(pid)]
                        box_["foreign"] = foreign.poll() is None
                        foreign.kill()
                        foreign.wait()
                        for pid in alive:
                            with contextlib.suppress(OSError):
                                os.kill(pid, signal.SIGKILL)
                    name = signal.Signals(sig).name
                    bad = []
                    if box_["rc"] != 1 or not box_["out"].rstrip().endswith(f"=== NO-GO: stopped by {name} ==="):
                        bad.append(f"the ending: rc {box_['rc']}, {box_['out'][-120:]!r}")
                    if len(up) < want or alive:
                        bad.append(f"{len(up)} up, still alive after the stop: {alive}")
                    if (hdir / "mark").exists():
                        bad.append("a command ran to its end (its marker is there)")
                    if hpids("b"):
                        bad.append("a command started after the stop")
                    if not box_["foreign"]:
                        bad.append("a process the run did not start was stopped")
                    if nrec(logs_d) != n0:
                        bad.append("a stopped run wrote a record")
                    if list(logs_d.glob("*.part")):
                        bad.append(f"part files left: {[x.name for x in logs_d.glob('*.part')]}")
                    return box_["rc"], box_["out"], not bad, "; ".join(bad)
                if os.name == "nt":
                    check("a stopped run: NOT PROVEN here - a signal to this process ends it on Windows (owed on a POSIX box)", True)
                else:
                    pool2 = {"hg": {"cmd": hang("a", 3)}, "hg2": {"cmd": hang("b", 3)}}
                    pool_stop = lambda: run_(pool2, "hg", "hg2", "--force", "-j", "1")             # noqa: E731
                    _rc, _out, ok, why = stopped(signal.SIGTERM, pool_stop, 1, logs)
                    check("a scope run stopped by SIGTERM: `=== NO-GO: stopped by SIGTERM ===`, the command it started gone, "
                          "the one queued behind it never started, a process it did not start alive, no record, no part file",
                          ok, why)
                    plant_("`stop_path_off`: live commands never tracked - red, the stop reaches none and the command runs to its end",
                           not swap_("live_add", lambda proc: True, lambda: stopped(signal.SIGTERM, pool_stop, 1, logs))[2])
                    excl = {"hg": {**pool2["hg"], "exclusive": True}, "hg2": {**pool2["hg2"], "exclusive": True}}
                    _rc, _out, ok, why = stopped(signal.SIGINT, lambda: run_(excl, "hg", "hg2", "--force"), 1, logs)
                    check("... an exclusive scope (the main thread's own wait) stopped by SIGINT: the same ending, nothing left", ok, why)
                    hman = {"logs_dir": "logs", "vars": {"emit": ["emit.py"]},
                            "scopes": {"hg": {"cmd": hang("a", 3), "plants": [{"id": "diff", "patch": "plants/bug.patch"}]}}}
                    hpath = tmp / "hang_arm.json"
                    hpath.write_text(json.dumps(hman), encoding="utf-8")

                    def arm_stop():
                        out_ = io.StringIO()
                        with contextlib.redirect_stdout(out_):
                            rc_ = main(["--manifest", str(hpath), "--root", str(proot), "--redarm", "hg", "--with-clean",
                                        "--task", "T9", "-j", "2", "--no-progress"])
                        return rc_, out_.getvalue()
                    _rc, _out, ok, why = stopped(signal.SIGHUP, arm_stop, 2, proot / "logs")
                    left_ = sorted(x.name for x in Path(SCRATCH_ROOT).glob(SCRATCH_PREFIX + "*"))
                    check("a red arm campaign stopped by SIGHUP: both arms' commands gone, no later arm, no record, and its "
                          "scratch copies removed", ok and not left_, why or left_)
                    check("a run that is not stopped is untouched: the signal handlers are back, a run after a stop runs",
                          signal.getsignal(signal.SIGTERM) in (signal.SIG_DFL, None)
                          and run_({"a": clean["a"]}, "a", "--force")[0] == 0)

                    # -- an inherited ignored SIGINT never reaches a command (census L-54, L-114)
                    sg = {"sg": {"cmd": f"{py} sigint"}}

                    def sigint_run(stop_in=True):
                        was_ = signal.getsignal(signal.SIGINT)
                        signal.signal(signal.SIGINT, signal.SIG_IGN)                # arrived as `nohup ... &` hands it down
                        try:
                            if stop_in:
                                return run_(sg, "sg", "--force")[0]
                            return swap_("stop_path", lambda: contextlib.nullcontext(),
                                         lambda: run_(sg, "sg", "--force"))[0]
                        finally:
                            signal.signal(signal.SIGINT, was_)
                    check("a runner that arrives with SIGINT ignored: its command starts with it live, GO", sigint_run() == 0)
                    check("... with no stop path in force (`sigint_default` alone): GO", sigint_run(False) == 0)
                    plant_("`verify_sigint_inherited`: `sigint_default` dropped - red, the command inherits the ignore",
                           swap_("sigint_default", lambda: None, lambda: sigint_run(False)) == 1)
            finally:
                for k_, v_ in saved_env.items():
                    if v_ is not None:
                        os.environ[k_] = v_
            for name, plants_, want in (("a plant the scope cannot see", [{"id": "nop", "patch": "plants/nop.patch"}], "stayed GO"),
                                        ("a patch whose anchor is gone, refused at load (N-12)",
                                         [{"id": "off", "patch": "plants/off.patch"}], "occurs 0 times in the file, not once"),
                                        ("a plant command that fails", [{"id": "bad", "patch": "{python} -S -c \"raise SystemExit(3)\"", "targets": ["data.txt"]}],
                                         "exited 3"),
                                        ("a plant that leaves the scope unable to start",
                                         [{"id": "gone", "patch": "{python} -S -c \"import os; os.remove('emit.py')\"", "targets": ["emit.py"]}],
                                         "an error, not a red")):
                m2 = json.loads(json.dumps(pman))
                m2["scopes"]["chk"]["plants"] = plants_
                try:
                    r = redarm(m2, "chk", proot, "T9", 2, box="SELFBOX")
                except Refused as exc:
                    r = {"failures": [str(exc)]}
                plant_(f"--redarm: {name} is NO-GO, never a red", any(want in f for f in r["failures"]), r["failures"])
            r = redarm(pman, "unarmed", proot, "T9", 1, box="SELFBOX")
            plant_("--redarm: a scope that declares no plant is NO-GO", bool(r["nogo"]) and "declares no plant" in r["nogo"])
            (proot / "data.txt").write_text("ok\nBUG\n", encoding="utf-8")         # red, the plants' anchor kept (N-12)
            r = redarm(pman, "chk", proot, "T9", 1, box="SELFBOX")
            plant_("--redarm: a clean copy that is already red is NO-GO, its plants not run",
                   any(f.startswith("clean:") for f in r["failures"]) and r["data"]["red"] == 0, r["failures"])
            (proot / "data.txt").write_text("ok\n", encoding="utf-8")
            dest = tmp / "copy"
            (proot / "logs" / "T9.chk.log.1.part").write_text("a running command's output\n", encoding="utf-8")
            scratch_copy(proot, dest)
            (proot / "logs" / "T9.chk.log.1.part").unlink()
            check("the scratch copy leaves out models, data, .git at any depth; keeps images/ empty; links .venv back",
                  (dest / "data.txt").is_file() and not (dest / "models").exists() and not (dest / "sub/data").exists()
                  and (dest / "images").is_dir() and not list((dest / "images").iterdir())
                  and (os.name == "nt" or (dest / ".venv").is_symlink()))
            plant_("the scratch copy leaves out a `*.part` file - another arm's, gone mid-copy, would fail the copy",
                   (dest / "logs").is_dir() and not list((dest / "logs").glob("*.part")))
            # -- what a red-arm copy holds (M1-T37b): git's set, the root's excludes, no secret, links at any depth --
            cfiles = {"a.txt": "a", ".gitignore": "ignored.txt\ninc.cfg\n", "ignored.txt": "i", "inc.cfg": "c",
                      ".env": "TOKEN=1", ".env.local": "T", "sub/.env": "T", ".secrets/tok": "T", ".env.example": "T=",
                      ".environment": "e", "sub/s.txt": "s", "web/w.txt": "w", "build/x.txt": "b", "tests/build/x.txt": "t",
                      "data/raw.bin": "r", "src/data/d.py": "d", "images/f.png": "p", "src/images/logo.txt": "l",
                      "milestones/m1/m1_implementation_plan.md": "# plan", "milestones/m1/images/f.png": "p",
                      "logs/x.log.1.part": "o", ".venv/bin/py": "v", "sub/venv/bin/py": "v", "web/node_modules/m/i.js": "n"}

            def fixture(r, repo):
                for rp, body in cfiles.items():
                    (r / rp).parent.mkdir(parents=True, exist_ok=True)
                    (r / rp).write_bytes(body.encode("utf-8"))
                if repo:
                    subprocess.run(["git", "init", "-q"], cwd=str(r), check=True, capture_output=True)
                    subprocess.run(["git", "add", "a.txt", ".gitignore", "src/data/d.py"], cwd=str(r), check=True,
                                   capture_output=True)

            def held(d):                                    # the copy's entries: files, and links as they are
                out = set()
                for dp, dns, fns in os.walk(str(d)):
                    rd = os.path.relpath(dp, str(d)).replace(os.sep, "/")
                    pre = "" if rd == "." else rd + "/"
                    out.update(pre + n + ("@" if os.path.islink(os.path.join(dp, n)) else "") for n in dns + fns
                               if os.path.islink(os.path.join(dp, n)) or n in fns)
                return out

            def copy_of(r, tag, inc=("inc.cfg",)):
                d = tmp / f"cp-{tag}"
                shutil.rmtree(str(d), ignore_errors=True)
                how = scratch_copy(r, d, inc)
                return held(d), d, how

            nogit_ = tmp / "cnogit"
            fixture(nogit_, False)
            h, d, how = copy_of(nogit_, "walk")
            links_ok = os.name == "nt" or {".venv@", "sub/venv@", "web/node_modules@"} <= h
            check("no repository: the copy keeps its walk - the whole folder, every EXCLUDES name left out at any depth "
                  "(src/data too), `build` at the root only, no secret, images/ emptied at the root and beside a plan, "
                  "links at any depth",
                  how == "walk" and {"a.txt", "ignored.txt", "inc.cfg", ".env.example", ".environment", "tests/build/x.txt",
                                     "src/images/logo.txt", "milestones/m1/m1_implementation_plan.md"} <= h
                  and not {".env", ".env.local", "sub/.env", ".secrets/tok", "build/x.txt", "data/raw.bin", "src/data/d.py",
                           "images/f.png", "milestones/m1/images/f.png", "logs/x.log.1.part"} & h
                  and (d / "images").is_dir() and (d / "milestones/m1/images").is_dir() and links_ok, (how, sorted(h)))
            if have_git:
                grepo = tmp / "cgit"
                fixture(grepo, True)
                gsnap = {q: q.read_bytes() for q in (grepo / ".git").rglob("*") if q.is_file()}
                h, d, how = copy_of(grepo, "git")
                want_in = {"a.txt", ".gitignore", "inc.cfg", ".env.example", ".environment", "sub/s.txt", "web/w.txt",
                           "tests/build/x.txt", "src/data/d.py", "src/images/logo.txt", "milestones/m1/m1_implementation_plan.md"}
                want_out = {"ignored.txt", ".env", ".env.local", "sub/.env", ".secrets/tok", "build/x.txt", "data/raw.bin",
                            "images/f.png", "milestones/m1/images/f.png", "logs/x.log.1.part"}
                gl_ok = os.name == "nt" or {".venv@", "sub/venv@", "web/node_modules@"} <= h
                check("a repository: the copy is git's set - tracked and untracked-not-ignored - plus `scratch_include`'s "
                      "ignored file; a folder git tracks a file under kept though EXCLUDES names it (src/data); `build` "
                      "left out at the root only; no secret at any depth (.env, .env.*, .secrets; .env.example kept); "
                      "images/ emptied at the root and beside a plan, kept elsewhere; .venv, venv, node_modules linked "
                      "back at any depth; no .git in the copy",
                      how == "git" and want_in <= h and not want_out & h and not any(x.startswith(".git/") for x in h)
                      and (d / "images").is_dir() and (d / "milestones/m1/images").is_dir() and gl_ok,
                      (how, sorted(want_in - h), sorted(want_out & h), sorted(h)))
                check("git runs read-only for the copy: the source's .git holds the same bytes after it (DEC-4)",
                      {q: q.read_bytes() for q in (grepo / ".git").rglob("*") if q.is_file()} == gsnap)
                real_git_out = git_out
                for pname, fn, mutant, see in (
                        ("scratch_copies_ignored", "git_out",
                         lambda r, a, timeout=120: real_git_out(r, [x for x in a if x != "--exclude-standard"], timeout),
                         lambda h_: "ignored.txt" in h_),
                        ("copy_ignores_git", "git_set", lambda src: None, lambda h_: "ignored.txt" in h_),
                        ("v4_by_name", "git_set", lambda src, real=git_set: (real(src)[0], set()),
                         lambda h_: "src/data/d.py" not in h_),
                        ("secrets_copied", "secret", lambda n: False, lambda h_: ".env" in h_ and "sub/.env" in h_),
                        ("images_any_depth", "emptied_here", lambda *a: True, lambda h_: "src/images/logo.txt" not in h_),
                        ("images_root_only", "emptied_here", lambda src, f, memo: f == "",
                         lambda h_: "milestones/m1/images/f.png" in h_),
                        ("include_dropped", "scratch_list", lambda src, include=(), keep=(), real=scratch_list: real(src, (), keep),
                         lambda h_: "inc.cfg" not in h_)):
                    hp = swap_(fn, mutant, lambda: copy_of(grepo, pname)[0])
                    plant_(f"the copy's `{pname}` mutant: red - the copy no longer holds what git's set says", see(hp),
                           sorted(hp))
                saved_ex = (EXCLUDES, ROOT_EXCLUDES, LINKS)
                try:
                    globals().update(EXCLUDES=EXCLUDES + ROOT_EXCLUDES, ROOT_EXCLUDES=())
                    hp = copy_of(grepo, "anchor")[0]
                    plant_("the copy's root-anchor mutant (`build` at any depth): red - tests/build/x.txt is lost",
                           "tests/build/x.txt" not in hp, sorted(hp))
                    globals().update(EXCLUDES=saved_ex[0], ROOT_EXCLUDES=saved_ex[1], LINKS=(".venv", "node_modules"))
                    hp = copy_of(grepo, "novenv")[0]
                    plant_("the copy's `links_no_venv` mutant: red - sub/venv is not linked back",
                           os.name == "nt" or "sub/venv@" not in hp, sorted(hp))
                finally:
                    globals().update(EXCLUDES=saved_ex[0], ROOT_EXCLUDES=saved_ex[1], LINKS=saved_ex[2])
            else:
                check("NOT PROVEN (no git on this box): the copy's git-set cases", True)
            for nm, inc, want in (("a folder", ["plants"], "a folder"), ("a missing file", ["nope.txt"], "no such file")):
                m2 = json.loads(json.dumps(pman))
                m2["scopes"]["chk"]["scratch_include"] = inc
                r = redarm(m2, "chk", proot, "T9", 1, box="SELFBOX")
                plant_(f"--redarm: a `scratch_include` naming {nm} is NO-GO before any copy", want in (r["nogo"] or ""),
                       r["nogo"])
            # -- the copy's own keys, each arm's copy removed, old copies swept (M1-T37c) ----------------
            croot = tmp / "keys"
            for rp, body in {"emit.py": EMIT, "output/fx.txt": "ok\n", "data.txt": "ok\n",
                             "game/data/sys.json": "ok\n", "game/data/output/gen.txt": "g", "game/data/.env": "T=1",
                             "game/data/x.part": "o", "game/tests/data/t.json": "t", "data/real.csv": "r",
                             "lib/data/real.csv": "r",
                             "seedbug.py": "open('output/fx.txt', 'w').write('BUG')\n",
                             "keepbug.py": "open('game/data/sys.json', 'w').write('BUG')\n",
                             "bug.py": "open('data.txt', 'w').write('BUG')\n",
                             "seen.py": "import os, sys\nopen(sys.argv[1], 'a').write(' '.join(sorted(os.listdir('..'))) + '\\n')\n"
                                        "bad = 'BUG' in open('data.txt').read()\nprint('checks=1 failed=%d' % bad + "
                                        "('\\nFAIL planted\\n=== NO-GO: 1 check(s) failed ===' if bad else '\\n=== GO ==='))\n"
                                        "sys.exit(int(bad))\n"}.items():
                (croot / rp).parent.mkdir(parents=True, exist_ok=True)
                (croot / rp).write_text(body, encoding="utf-8")
            arm_ = lambda pid, f: {"id": pid, "patch": f"{{python}} -S {f}", "targets": [{"seedbug.py": "output/fx.txt",  # noqa: E731
                                   "keepbug.py": "game/data/sys.json", "bug.py": "data.txt"}[f]]}
            seen_f = tmp / "arms_seen.txt"
            kman = {"logs_dir": "logs", "vars": {"emit": ["emit.py"]}, "scratch_keep": ["game/data", "game/tests/data"],
                    "scopes": {"seeded": {"cmd": f"{py} check output/fx.txt", "seed": ["output/fx.txt", "output/none.txt"],
                                          "plants": [arm_("bug", "seedbug.py")]},
                               "kept": {"cmd": f"{py} check game/data/sys.json", "plants": [arm_("bug", "keepbug.py")]},
                               "arms": {"cmd": f"{{python}} -S seen.py {shlex.quote(str(seen_f))}",
                                        "plants": [arm_("b1", "bug.py"), arm_("b2", "bug.py")]}}}
            karm = lambda sc, m=None: redarm(m or kman, sc, croot, "T9", 2, box="SELFBOX", record=False)   # noqa: E731
            r = karm("seeded")
            check("--redarm: a scope's `seed` - a tree file the copy leaves out (output/) - is the tree's, copied into each "
                  "copy; one the tree lacks changes nothing: clean GO, its plant RED",
                  not r["failures"] and not r["nogo"] and r["data"]["red"] == 1, (r["lines"], r["failures"]))
            r = swap_("seed_files", lambda s_, root_: (), lambda: karm("seeded"))
            plant_("the copy's `seed_copy_off` mutant: red - the clean copy lacks output/fx.txt",
                   any(f.startswith("clean:") for f in r["failures"]) and r["data"]["red"] == 0, r["failures"])
            check("a `seed` is a list of files from the root: a string, an absolute path, `..`, a backslash, a glob, an "
                  "empty or non-string entry and a secret are refused, named",
                  not any(scope_errors("s", {"cmd": "x", "seed": ok_}) for ok_ in ([], ["output/a.json"]))
                  and all(any("`seed`" in e for e in scope_errors("s", {"cmd": "x", "seed": bad_}))
                          for bad_ in ("output/a.json", ["/etc/passwd"], ["../x"], ["a\\b"], ["o/*.json"], [""], [3],
                                       ["cfg/.env"])))
            kd = tmp / "cp-keep"
            scratch_copy(croot, kd, (), kman["scratch_keep"])
            hk = held(kd)
            check("`scratch_keep`: each folder copied whole, what EXCLUDES names under it too (game/data/output), but no "
                  "secret and no `*.part`; an undeclared `data` folder, top level or nested, still left out",
                  {"game/data/sys.json", "game/data/output/gen.txt", "game/tests/data/t.json"} <= hk
                  and not {"game/data/.env", "game/data/x.part", "data/real.csv", "lib/data/real.csv"} & hk, sorted(hk))
            r = karm("kept")
            check("--redarm reads a kept folder's file: clean GO, its plant RED",
                  not r["failures"] and not r["nogo"] and r["data"]["red"] == 1, (r["lines"], r["failures"]))
            r = swap_("kept_files", lambda src, keep: [], lambda: karm("kept"))
            plant_("the copy's `scratch_keep_off` mutant: red - the clean copy lacks game/data",
                   any(f.startswith("clean:") for f in r["failures"]) and r["data"]["red"] == 0, r["failures"])
            if have_git:
                gk = tmp / "keys-git"
                for rp, body in {"a.txt": "a", ".gitignore": "game/data/gen/\n", "game/data/sys.json": "s",
                                 "game/data/gen/big.bin": "b"}.items():
                    (gk / rp).parent.mkdir(parents=True, exist_ok=True)
                    (gk / rp).write_text(body, encoding="utf-8")
                subprocess.run(["git", "init", "-q"], cwd=str(gk), check=True, capture_output=True)
                subprocess.run(["git", "add", "a.txt", ".gitignore", "game/data/sys.json"], cwd=str(gk), check=True,
                               capture_output=True)
                shutil.rmtree(str(kd))
                scratch_copy(gk, kd, (), ["game/data"])
                check("`scratch_keep` in a repository: the kept folder whole, a file git ignores under it too",
                      {"a.txt", "game/data/sys.json", "game/data/gen/big.bin"} <= held(kd), sorted(held(kd)))
            for nm, keep_, why_ in (("not a list", "game/data", "is a list of the folders"),
                                    ("an absolute path", ["/game/data"], "no relative path"),
                                    ("a folder the copy never drops", ["game/dat"], "keeps nothing: `dat`"),
                                    ("a path inside a dropped folder", ["output/data"], "sits inside a folder"),
                                    ("`.git`", [".git"], "names `.git`")):
                try:
                    r, why = karm("kept", dict(kman, scratch_keep=keep_)), "ran"
                except Refused as exc:
                    why = str(exc)
                plant_(f"`scratch_keep` {nm}: --redarm refused, named - nothing ran",
                       why.startswith("NOT RUN (`scratch_keep`") and why_ in why and "nothing ran" in why, why)
            _l, kf = loop_checks(dict(kman, scratch_keep=["game/dat"]), croot, "T9", 1, "SELFBOX", croot / "verify.json",
                                 block=None, changed=[], mchanges={"kept": "changed"})
            plant_("the loop with a bad `scratch_keep`: a changed scope's plants NOT RUN, named, a failure",
                   any(f.startswith("redarm kept: NOT RUN (`scratch_keep` entry `game/dat` keeps nothing") for f in kf), kf)
            check("`scratch_keep` is in the copy rules: an older manifest (none) keys as before, a kept folder is new rules",
                  copy_rules(()) == copy_rules() and copy_rules(["game/data"]) != copy_rules(), copy_rules())
            r = karm("arms", dict(kman, scopes={"arms": dict(kman["scopes"]["arms"], arms_at_once=1)}))
            seen = seen_f.read_text(encoding="utf-8").splitlines()
            check("--redarm: each arm's copy removed as its result is in - 3 arms on 1 worker, each saw its own copy alone, "
                  "and the campaign's folder is gone after",
                  not r["failures"] and r["data"]["red"] == 2 and seen == ["arm0", "arm1", "arm2"]
                  and not list(scratch_root().glob(SCRATCH_PREFIX + "*")), (seen, r["failures"]))
            seen_f.unlink()
            swap_("remove_tree", lambda path, left, real=remove_tree: None if Path(path).name.startswith("arm")
                  else real(path, left), lambda: karm("arms", dict(kman, scopes={"arms": dict(kman["scopes"]["arms"],
                                                                                              arms_at_once=1)})))
            seen = seen_f.read_text(encoding="utf-8").splitlines()
            plant_("the copy's `arm_copy_kept` mutant: red - an arm sees the copies before it on the disk",
                   seen != ["arm0", "arm1", "arm2"], seen)
            old_t, victim = time.time() - 2 * 86400, tmp / "victim"
            victim.mkdir()
            (victim / "f.txt").write_text("v", encoding="utf-8")

            def sweep_root(tag):
                """pb-redarm- a(old) b(young) c(old, an arm touched now) mine(foreign name) e(a file) d(a link out),
                other-old: each with a file; every mtime set deepest first."""
                sr = tmp / f"sweep-{tag}"
                for nm in ("pb-redarm-aaaaaaaa/arm0", "pb-redarm-bbbbbbbb/arm0", "pb-redarm-cccccccc/arm1",
                           "pb-redarm-mine", "other-old"):
                    (sr / nm).mkdir(parents=True)
                    (sr / nm / "f.txt").write_text("x", encoding="utf-8")
                (sr / "pb-redarm-eeeeeeee").write_text("a file", encoding="utf-8")
                with contextlib.suppress(OSError, NotImplementedError):
                    os.symlink(str(victim), str(sr / "pb-redarm-dddddddd"), target_is_directory=True)
                for q in sorted((q for q in sr.rglob("*") if not q.is_symlink()), key=lambda q: -len(q.parts)):
                    young = "bbbbbbbb" in str(q) or q.name == "arm1"
                    os.utime(str(q), None if young else (old_t, old_t))
                for q in (victim / "f.txt", victim):
                    os.utime(str(q), (old_t, old_t))
                if (sr / "pb-redarm-dddddddd").is_symlink() and os.utime in os.supports_follow_symlinks:
                    os.utime(str(sr / "pb-redarm-dddddddd"), (old_t, old_t), follow_symlinks=False)   # the link: old too
                return sr

            def standing(sr):
                return {q.name for q in sr.iterdir()}

            sr, left_ = sweep_root("ok"), []
            got = sweep_scratch(sr, left_)
            links_ = os.name == "nt" or (sr / "pb-redarm-dddddddd").is_symlink()
            check("the sweep: the runner's own folder older than a day removed; a younger one, one an arm touched now, a "
                  "foreign name, a file, a link out of the root and the folder it points to all standing",
                  [n for n, _h in got] == ["pb-redarm-aaaaaaaa"] and not left_ and links_ and (victim / "f.txt").is_file()
                  and standing(sr) >= {"pb-redarm-bbbbbbbb", "pb-redarm-cccccccc", "pb-redarm-mine", "other-old",
                                       "pb-redarm-eeeeeeee"} and "pb-redarm-aaaaaaaa" not in standing(sr),
                  (got, left_, sorted(standing(sr))))
            for pname, fn, mutant, see in (
                    ("young_swept", "STALE_S", -1, lambda g, s_: "pb-redarm-bbbbbbbb" not in s_),
                    ("any_name_swept", "SCRATCH_RE", re.compile(r".*"),
                     lambda g, s_: "pb-redarm-mine" not in s_ or "other-old" not in s_),
                    ("link_followed", "real_dir", lambda e: e.is_dir(),
                     lambda g, s_: os.utime not in os.supports_follow_symlinks or "pb-redarm-dddddddd" in [n for n, _h in g]),
                    ("live_arm_swept", "last_touched", lambda p: os.lstat(p).st_mtime,
                     lambda g, s_: "pb-redarm-cccccccc" not in s_)):
                sr = sweep_root(pname)
                got = swap_(fn, mutant, lambda: sweep_scratch(sr, []))
                plant_(f"the sweep's `{pname}` mutant: red - it touched what is not its own stale folder",
                       see(got, standing(sr)) and (victim / "f.txt").is_file(), (got, sorted(standing(sr))))
            for nm in ("pb-redarm-zzzzzzzz", "pb-redarm-yyyyyyyy"):
                (scratch_root() / nm).mkdir()
            os.utime(str(scratch_root() / "pb-redarm-zzzzzzzz"), (old_t, old_t))
            r = karm("seeded")
            check("--redarm sweeps at its start: the stale folder in its scratch root gone, the young one standing, named",
                  not (scratch_root() / "pb-redarm-zzzzzzzz").exists() and (scratch_root() / "pb-redarm-yyyyyyyy").is_dir()
                  and any("swept 1 scratch folder(s)" in ln for ln in r["lines"]), r["lines"])
            (scratch_root() / "pb-redarm-zzzzzzzz").mkdir()
            os.utime(str(scratch_root() / "pb-redarm-zzzzzzzz"), (old_t, old_t))
            swap_("sweep_scratch", lambda base, left, now=None: [], lambda: karm("seeded"))
            plant_("the campaign's `sweep_off` mutant: red - the stale folder still stands",
                   (scratch_root() / "pb-redarm-zzzzzzzz").is_dir())
            for nm in ("pb-redarm-zzzzzzzz", "pb-redarm-yyyyyyyy"):
                (scratch_root() / nm).rmdir()
            if os.name != "nt" and os.geteuid() != 0:
                ro, rl = tmp / "ro", []
                (ro / "sub").mkdir(parents=True)
                (ro / "sub" / "f.txt").write_text("x", encoding="utf-8")
                os.chmod(str(ro / "sub"), 0o555)
                remove_tree(ro, rl)
                check("remove_tree: a read-only folder's entries go - its write bit added, its read and search kept",
                      not ro.exists() and not rl, rl)
            dpatch = tmp / "dp"
            dpatch.mkdir()
            (dpatch / "w.txt").write_bytes(b"one\r\ntwo\r\n")
            (dpatch / "k.txt").write_text("same\nsame\n", encoding="utf-8")
            try:
                applied = apply_unified(dpatch, "--- a/w.txt\n+++ b/w.txt\n@@ -1,2 +1,2 @@\n one\n-two\n+TWO\n"
                                                "--- /dev/null\n+++ b/n.txt\n@@ -0,0 +1 @@\n+new\n")
            except ValueError as exc:
                applied = str(exc)
            check("the patch applier keeps a file's CRLF, creates a new file",
                  applied == ["w.txt", "n.txt"] and (dpatch / "w.txt").read_bytes() == b"one\r\nTWO\r\n"
                  and (dpatch / "n.txt").read_text() == "new\n", applied)
            for name, patch, want in (("old lines found twice", "--- a/k.txt\n+++ b/k.txt\n@@ -1 +1 @@\n-same\n+x\n", "2 times"),
                                      ("a path outside the tree", "--- a/../x\n+++ b/../x\n@@ -1 +1 @@\n-a\n+b\n", "outside the tree"),
                                      ("no hunk", "just words\n", "no hunk")):
                try:
                    apply_unified(dpatch, patch)
                    plant_(f"the patch applier refuses {name}", False, "applied")
                except (ValueError, OSError) as exc:
                    plant_(f"the patch applier refuses {name}", want in str(exc), str(exc))

            # -- H · the loop: the plants of a changed scope, the flags --------------------------------------
            lc = lambda mch, blk=None, chg=(): loop_checks(pman, proot, "T9", 1, "SELFBOX", proot / "verify.json",  # noqa: E731
                                                          block=blk, changed=list(chg), mchanges=mch)
            forget(proot / "logs" / "loop_times.jsonl")
            lines_, fails_ = lc({"chk": "changed"})
            check("the loop runs the plants of a changed scope; all red, no failure",
                  not fails_ and any("plant diff · RED" in ln for ln in lines_), (lines_, fails_))
            m3 = json.loads(json.dumps(pman))
            m3["scopes"]["chk"]["plants"] = [{"id": "nop", "patch": "plants/nop.patch"}]
            _l, f3 = loop_checks(m3, proot, "T9", 1, "SELFBOX", proot / "verify.json", block=None, changed=[],
                                 mchanges={"chk": "added"})
            plant_("the loop: a changed scope's green plant is NO-GO", any(f.startswith("redarm chk:") for f in f3), f3)
            lines_, _f = lc({"unarmed": "added"})
            plant_("the loop flags a changed scope with no plant", any(ln.startswith("FLAG plants: scope `unarmed` added")
                                                                       for ln in lines_), lines_)
            # the plant proofs the loop reads (M1-T65): a scope whose every plant stands on its proof is not armed -
            # whichever task recorded it (Tracelax's M0-D13, M0-T64); the rules one by one: G4
            (proot / "tool.py").write_text("v1\n", encoding="utf-8")
            fman = json.loads(json.dumps(pman))
            fman["scopes"]["chk"]["paths"] = ["data.txt"]
            fman["scopes"]["chk"]["plants"] = [{"id": "diff", "patch": "plants/bug.patch"}]
            fpl = proot / "logs" / "loop_times.jsonl"

            def fgate(m=None, proven=None):                  # the proof read; the campaign's own record put back
                saved_f = fpl.read_bytes() if fpl.exists() else b""
                try:
                    ls, fl = loop_checks(m or fman, proot, "T9", 1, "SELFBOX", proot / "verify.json", block=None,
                                         changed=[], mchanges={"chk": "changed"}, tool=proot / "tool.py", proven=proven)
                finally:
                    fpl.write_bytes(saved_f)
                return ("skipped" if any("red-arm proven by" in x for x in ls) else
                        "ran" if any("plant diff · RED" in x for x in ls) else "?"), ls, fl

            forget(fpl)
            redarm(fman, "chk", proot, "T7", 1, box="SELFBOX", tool=proot / "tool.py")
            last = json.loads(fpl.read_text(encoding="utf-8").splitlines()[-1])["scopes"]["chk"]
            check("--redarm's record carries each RED plant's reach (its patch and the files it patches), the scope's "
                  "tests, check and `expected`, the plants RED and the verdict",
                  last["plants"] == {"diff": "RED"} and last["verdict"] == "GO" and set(last["reach"]["diff"]) ==
                  {"entry", "plants/bug.patch", "data.txt"} and last["check"] == check_key(fman, "chk", proot / "tool.py")
                  and isinstance(last["tests"], dict) and "expected" in last, last)
            proven_ = {}
            verdict, ls_, fl_ = fgate(proven=proven_)
            check("the loop skips a scope whose every plant stands on its proof, another task's - and says by whom",
                  verdict == "skipped" and not fl_ and any("proven by T7 " in x and "(diff)" in x for x in ls_), (ls_, fl_))
            check("... and hands the claim's record the proof it relied on",
                  list(proven_) == ["chk"] and proven_["chk"].startswith("T7 ") and proven_["chk"].endswith("(diff)"), proven_)
            with open(proot / "data.txt", "ab") as fh:
                fh.write(b"x")
            plant_("the loop re-arms a plant when one byte of a file it patches changed", fgate()[0] == "ran")
            real_pp = plant_proofs
            mutant = swap_("plant_proofs", lambda m, n, *a, **k: (lambda v: ({i: ("MUTANT", "0") for i in v[1]} | v[0], {},
                                                                              v[2]))(real_pp(m, n, *a, **k)), fgate)[0]
            plant_("an unconditional vouch (any record, whatever the bytes) is seen by the re-armed case",
                   mutant == "skipped" and fgate()[0] == "ran", mutant)
            (proot / "data.txt").write_text("ok\n", encoding="utf-8")
            check("... and skips again once the bytes are back", fgate()[0] == "skipped")
            check("a record from another box is no proof; the tree unlisted is none either",
                  plant_proofs(fman, "chk", proot, proot / "logs", "OTHERBOX", proot / "tool.py")[0] == {}
                  and "diff" in plant_proofs(fman, "chk", proot, proot / "logs", "SELFBOX", proot / "tool.py")[0]
                  and swap_("visible_files", lambda *_a: None, lambda: plant_proofs(fman, "chk", proot, proot / "logs",
                                                                                     "SELFBOX", proot / "tool.py"))[0] == {})

            # -- G4 · each plant on its own proof (census_green GM-3, M1-T65): re-armed only when what it reaches moved
            rroot = tmp / "reach"
            for d_ in ("plants", "src", "t"):
                (rroot / d_).mkdir(parents=True)
            (rroot / ".gitignore").write_text("__pycache__/\n", encoding="utf-8")
            rtool, rlogs = rroot / "tool.py", rroot / "logs"
            rtool.write_text("v1\n", encoding="utf-8")
            rrec = rlogs / "loop_times.jsonl"

            def rtest(x, head=""):                          # a test file: red when its source holds BUG; its run traced
                return (f"import os, sys, time\n{head}" + APPEND_SRC + "t0 = time.time()\n"
                        f"bad = 'BUG' in open(os.path.join('..', 'src', '{x}.txt'), encoding='utf-8').read()\n"
                        "print('=== NO-GO: planted ===' if bad else '=== GO ===')\n"
                        "tr = os.environ.get('PB_TRACE')\n"
                        f"tr and append_trace(tr, 'test_{x} %.6f %.6f\\n' % (t0, time.time()))\n"
                        "sys.exit(1 if bad else 0)\n")
            for x in "ab":
                (rroot / f"src/{x}.txt").write_text("ok\n", encoding="utf-8")
                (rroot / f"plants/{x}.patch").write_text(f"--- a/src/{x}.txt\n+++ b/src/{x}.txt\n@@ -1 +1 @@\n-ok\n+BUG\n",
                                                         encoding="utf-8")
            (rroot / "t/test_a.py").write_text(rtest("a", "import test_shared\n"), encoding="utf-8")
            (rroot / "t/test_b.py").write_text(rtest("b"), encoding="utf-8")
            (rroot / "t/test_shared.py").write_text("X = 1\n", encoding="utf-8")
            (rroot / "t/notes.txt").write_text("n\n", encoding="utf-8")
            fnb = "{python} -S -c \"open('src/b.txt', 'a').write('BUG')\""
            rman = {"logs_dir": "logs", "scopes": {"rt": {
                "cases": {"a": "{python} -S test_a.py", "b": "{python} -S test_b.py"}, "cwd": "t", "parse": "gonogo",
                "expected": 2, "paths": ["src/**", "t/**"],
                "plants": [{"id": "pa", "patch": "plants/a.patch"}, {"id": "pb", "patch": "plants/b.patch"},
                           {"id": "pf", "patch": fnb, "targets": ["src/b.txt"]}]}}}
            rcopy = lambda: json.loads(json.dumps(rman))                                  # noqa: E731
            real_pw, real_th, real_reach, real_grs = proof_why, test_hit, plant_reach, green_recs

            def rarm(m=None, task="R", **k):
                trace.write_text("", encoding="utf-8")
                return redarm(m or rman, "rt", rroot, task, 2, box="SELFBOX", tool=rtool, **k)

            def rwhy(m=None, box="SELFBOX"):
                return plant_proofs(m or rman, "rt", rroot, rlogs, box, rtool)

            def ed(path, body):                              # (an edit, its undo) of one file of the fixture
                f_ = rroot / path
                old_ = f_.read_bytes() if f_.exists() else None
                return (lambda: f_.write_text(body, encoding="utf-8"),
                        lambda: f_.write_bytes(old_) if old_ is not None else f_.unlink())

            def drop(words, what):                           # a mutant: the rule whose why holds `words`, gone
                return "proof_why", lambda *a: (lambda w: None if w and words in w else w)(real_pw(*a)), what

            def rule(name, rearm, words, edit=None, undo=None, m=None, mutant=None, booked=False):
                """One reach rule: `edit` the tree or read under `m`: the plants `rearm` re-armed, `words` in their why,
                the rest vouched; under `mutant` (booked: its own red arm recorded first) the case reads one vouched."""
                def read():
                    (edit or (lambda: None))()
                    try:
                        return rwhy(m)
                    finally:
                        (undo or (lambda: None))()
                v_, w_, _n = read()
                check(f"G4 rule: {name} - {', '.join(rearm) or 'no plant'} re-armed, the rest vouched",
                      sorted(w_) == sorted(rearm) and all(words in w_[i] for i in rearm)
                      and set(v_) == {"pa", "pb", "pf"} - set(rearm), (v_, w_))
                if mutant:
                    saved_r = rrec.read_bytes()
                    try:
                        mw = swap_(mutant[0], mutant[1], lambda: (booked and (forget(rrec), rarm(task="RB")), read())[1])[1]
                    finally:
                        rrec.write_bytes(saved_r)
                    plant_(f"G4 rule: {mutant[2]}: red - {', '.join(rearm)} read as vouched", any(i not in mw for i in rearm), mw)

            r1 = rarm(task="R1")
            rec1 = json.loads(rrec.read_text(encoding="utf-8").splitlines()[-1])["scopes"]["rt"]
            check("G4: a first campaign arms every plant (no proof yet), each RED; its record keeps each one's reach, the "
                  "scope's tests and where each red failed",
                  not r1["failures"] and r1["data"]["red"] == 3 and set(rec1["reach"]) == {"pa", "pb", "pf"}
                  and set(rec1["reach"]["pf"]) == {"entry", "src/b.txt"} and set(rec1["tests"]) == {
                      "t/notes.txt", "t/test_a.py", "t/test_b.py", "t/test_shared.py"}
                  and rec1["failed_in"]["pa"]["cases"] == ["a"] and "t/test_a.py" in rec1["failed_in"]["pa"]["tests"]
                  and all("re-armed: (a) no red proof yet" in x for x in r1["lines"][1:]), (r1["lines"], rec1))
            n0 = len(rrec.read_text(encoding="utf-8").splitlines())
            r2 = rarm(task="R2")
            check("G4: the same call on unchanged bytes arms nothing - no copy, no clean arm, no record - each plant named "
                  "on the proof it stands on", not r2["failures"] and not r2["nogo"] and spans() == []
                  and r2["data"]["clean"] == "NOT NEEDED" and len(rrec.read_text(encoding="utf-8").splitlines()) == n0
                  and len(r2["lines"]) == 3 and all(" · vouched (red at R1 " in x for x in r2["lines"]), r2["lines"])
            rm = swap_("plant_proofs", lambda m, n, *a, **k: (lambda v: ({}, {i: "MUTANT" for i in v[0]} | v[1], v[2]))(
                real_pp(m, n, *a, **k)), lambda: rarm(task="R2m", record=False))
            plant_("G4: a reader that never vouches: red - the unchanged bytes arm every plant again", rm["data"]["red"] == 3,
                   rm["lines"])
            rule("a file its patch patches moved", ["pa"], "src/a.txt moved", *ed("src/a.txt", "ok\nmore\n"),
                 mutant=drop("moved since its red", "a reader that skips the reach"))
            rule("its patch file edited", ["pa"], "plants/a.patch moved",
                 *ed("plants/a.patch", "--- a/src/a.txt\n+++ b/src/a.txt\n@@ -1 +1 @@\n-ok\n+BUG2\n"))
            rule("a function plant's `targets` moved", ["pb", "pf"], "src/b.txt moved", *ed("src/b.txt", "ok\nb\n"), booked=True,
                 mutant=("plant_reach", lambda a, r, **k: (lambda x: x and {k: v for k, v in x.items() if k == "entry" or not fn_plant(a)})(
                     real_reach(a, r, **k)), "a reach that leaves out a function plant's `targets`"))
            m_ = rcopy()
            m_["scopes"]["rt"]["plants"][0]["case"] = "a"
            rule("its manifest entry edited", ["pa"], "its manifest entry moved", m=m_)
            m_ = rcopy()
            m_["scopes"]["rt"]["plants"][0]["note"] = "wording"
            rule("only a note's wording on it", [], "", m=m_)
            rule("a file no plant reaches and no test reads moved (GM-3's saving)", [], "", *ed("other.txt", "o\n"))
            rule("a test it failed in edited", ["pa"], "t/test_a.py edited since its red (it failed there)",
                 *ed("t/test_a.py", rtest("a", "import test_shared\n") + "# edited\n"),
                 mutant=("test_hit", lambda e, f, ts, r: None if f and f.get("tests") else real_th(e, f, ts, r),
                         "a test hit blind to where a plant failed (GB-15's verify_redarm_c_blind_to_where_failed)"))
            rule("a test file the one it failed in loads, edited", ["pa"], "a test file it failed in loads it",
                 *ed("t/test_shared.py", "X = 2\n"))
            rule("a file of the tests that is no test module edited", ["pa", "pb", "pf"], "no file of tests",
                 *ed("t/notes.txt", "n2\n"))
            rule("a test module added elsewhere", [], "", *ed("t/test_c.py", "print('=== GO ===')\n"))
            m_ = rcopy()
            m_["scopes"]["rt"]["timeout_s"] = 77
            rule("the scope's check changed", ["pa", "pb", "pf"], "the scope's check changed", m=m_,
                 mutant=drop("check changed", "a reader that skips the check"))
            rule("the runner changed", ["pa", "pb", "pf"], "its entry or the runner", *ed("tool.py", "v2\n"))
            m_ = rcopy()
            m_["scopes"]["rt"]["expected"] = 1
            rule("`expected` lowered", ["pa", "pb", "pf"], "`expected` lowered", m=m_,
                 mutant=drop("`expected` lowered", "a reader blind to a lowered `expected`"))
            m_["scopes"]["rt"]["expected"] = 3
            rule("`expected` raised (a test added can only fail more)", [], "", m=m_)
            m_ = rcopy()
            m_["scopes"]["rt"]["paths"] = ["src/**"]
            rule("`paths` narrowed (they choose, they run nothing)", [], "", m=m_)
            os.environ["PB_SELF_ADAPTER"] = "z"
            try:
                rule("another adapter (GM-1)", ["pa", "pb", "pf"], "another adapter", m=dict(rcopy(), adapter_vars=["PB_SELF_ADAPTER"]),
                     mutant=drop("another adapter", "a plant proof blind to the run mode (M1-V6 F-6)"))
            finally:
                os.environ.pop("PB_SELF_ADAPTER", None)
            m_ = rcopy()
            m_["scopes"]["rt"].pop("paths")
            rule("a scope with no `paths`, nothing moved", [], "", m=m_)
            rule("a scope with no `paths`: a file no plant reaches moved - the tree (DEC-5, M1-V6 F-4)", ["pa", "pb", "pf"],
                 "the tree moved", *ed("other.txt", "o\n"), m=m_,
                 mutant=drop("the tree moved", "a plant proof that drops the tree for a scope with no `paths`"))
            v_, w_, _n = rwhy(box="OTHERBOX")
            check("G4: another box's red is no proof", v_ == {} and all("no red proof yet" in x for x in w_.values()), w_)
            saved_r = rrec.read_bytes()
            forget(rrec)
            v_, w_, _n = rwhy()
            reach_now = {a["id"]: plant_reach(a, rroot) for a in rman["scopes"]["rt"]["plants"]}
            fill = lambda r: dict(r, scopes={k: dict(e, reach=reach_now) if isinstance(e, dict) and r.get("mode") == "redarm"  # noqa: E731
                                             and "reach" not in e else e for k, e in (r.get("scopes") or {}).items()})
            mv = swap_("green_recs", lambda logs: [fill(r) for r in real_grs(logs)], lambda: rwhy()[0])
            rrec.write_bytes(saved_r)
            plant_("G4: a record that kept no reach (from before M1-T65) is no proof - a reader that fills it in: red",
                   v_ == {} and all("kept no reach" in w_[i] for i in ("pa", "pb", "pf")) and set(mv) == {"pa", "pb", "pf"}, (w_, mv))
            m_ = rcopy()
            m_["scopes"]["rt"]["plants"].append({"id": "pn", "patch": "plants/a.patch"})
            v_, w_, _n = rwhy(m_)
            mv = swap_("plant_proofs", lambda m, n, *a, **k: (lambda v: (
                v[0] | {i: ("?", "?") for i, x in v[1].items() if x == "(a) no red proof yet"},
                {i: x for i, x in v[1].items() if x != "(a) no red proof yet"}, v[2]))(real_pp(m, n, *a, **k)),
                lambda: rarm(m_, task="R3m", record=False))
            r3 = rarm(m_, task="R3", record=False)
            plant_("G4: a plant added is armed alone, the others vouched - a reader that vouches a plant with no proof "
                   "(GB-15's verify_redarm_new_plant_vouched): red", set(v_) == {"pa", "pb", "pf"} and list(w_) == ["pn"]
                   and r3["data"]["red"] == 1 and len(r3["data"]["vouched"]) == 3 and mv["data"]["red"] == 0,
                   (w_, r3["lines"], mv["lines"]))
            # -- G4b · a function plant with no `targets` (M1-D19; the lead, 2026-11-30: "Runner records them
            # (Recommended)"): armed, never refused - its reach is what its command changed in the copy, recorded at its
            # arm and read like a declared one; one that changes no file is an ERROR. It reads `plants/mode.txt` to
            # decide what to plant: `on` src/b.txt, `alt` src/a.txt, anything else nothing.
            mode_ = rroot / "plants" / "mode.txt"
            mode_.write_text("on\n", encoding="utf-8")
            fnr = ("{python} -S -c \"m = open('plants/mode.txt').read().strip(); f = 'src/b.txt' if m == 'on' else "
                   "'src/a.txt' if m == 'alt' else ''; f and open(f, 'a').write('BUG')\"")
            mb = rcopy()
            mb["scopes"]["rt"]["plants"] = [{"id": "pr", "patch": fnr}]
            last_rt = lambda: json.loads(rrec.read_text(encoding="utf-8").splitlines()[-1])["scopes"]["rt"]  # noqa: E731
            real_fw = fn_writes
            saved_r = rrec.read_bytes()
            mw = swap_("bare_plant", lambda _a: False, lambda: (rarm(mb, task="D1m"), last_rt())[1])
            rrec.write_bytes(saved_r)
            d1 = rarm(mb, task="D1")
            rec_d1 = last_rt()
            plant_("G4b: a function plant with no `targets` is armed, RED at its first arm, and its record keeps the files its "
                   "command changed as its reach, recorded and not declared - a runner that keeps no recorded reach: red",
                   d1["data"]["red"] == 1 and not d1["failures"] and rec_d1["plants"] == {"pr": "RED"}
                   and rec_d1.get("recorded") == {"pr": ["src/b.txt"]} and set(rec_d1["reach"]["pr"]) == {"entry", "src/b.txt"}
                   and any("reach recorded, not declared: src/b.txt" in x for x in d1["lines"])
                   and "pr" not in (mw.get("recorded") or {}) and "pr" not in (mw.get("reach") or {}), (d1["lines"], rec_d1, mw))
            n1 = len(rrec.read_text(encoding="utf-8").splitlines())
            d2 = rarm(mb, task="D2")
            m2 = swap_("plant_reach", lambda a, r, recorded=None: real_reach(a, r), lambda: rarm(mb, task="D2m", record=False))
            plant_("G4b: ... the next campaign on the same bytes reads it vouched - no copy, no arm, no record - the reach "
                   "never recorded (re-armed at every campaign): red", d2["data"]["red"] == 0 and list(d2["data"]["vouched"])
                   == ["pr"] and len(rrec.read_text(encoding="utf-8").splitlines()) == n1 and m2["data"]["red"] == 1,
                   (d2["lines"], m2["lines"]))
            e_, u_ = ed("src/b.txt", "ok\nb2\n")
            e_()
            try:
                w3 = rwhy(mb)[1]
                d3 = rarm(mb, task="D3", record=False)
            finally:
                u_()

            def booked_read():                               # under the mutant: a red booked, then the edit read
                rarm(mb, task="D3b")
                e_()
                try:
                    return rwhy(mb)[0]
                finally:
                    u_()
            saved_r = rrec.read_bytes()
            try:
                m3 = swap_("plant_reach", lambda a, r, recorded=None: real_reach(a, r, recorded=None if recorded is None
                                                                                  else []), booked_read)
            finally:
                rrec.write_bytes(saved_r)
            plant_("G4b: ... and is re-armed after an edit of a file it changed - the recorded files dropped from its proof "
                   "(vouched past the edit): red", "src/b.txt moved since its red" in w3.get("pr", "")
                   and d3["data"]["red"] == 1 and "pr" in m3, (w3, d3["lines"], m3))
            mode_.write_text("off\n", encoding="utf-8")       # what it reads moved, nothing it changed did: it stands
            v4 = rwhy(mb)[0]                                  # (the price the lead was shown: a file it only reads)
            e_()
            try:
                d4 = rarm(mb, task="D4")
                w4 = rwhy(mb)[1]
                m4 = swap_("fn_writes", lambda a, b, c: (real_fw(a, b, c)[0], None), lambda: rarm(mb, task="D4m", record=False))
            finally:
                u_()
            plant_("G4b: a function plant with no `targets` whose command changes no file (it reads a file to decide, and that "
                   "file moved) is an ERROR at its next arm, never a red, and not vouched after - a no-op arm read as an arm: red",
                   "pr" in v4 and d4["data"]["errors"] == 1 and d4["data"]["red"] == 0
                   and any("changed no file in the copy" in f for f in d4["failures"]) and "was ERROR" in w4.get("pr", "")
                   and m4["data"]["errors"] == 0, (v4, d4["lines"], w4, m4["lines"]))
            mode_.write_text("alt\n", encoding="utf-8")
            d5 = rarm(mb, task="D5")
            rec_d5 = last_rt()
            e5, u5 = ed("src/a.txt", "ok\na5\n")
            e5()
            try:
                w5 = rwhy(mb)[1]
            finally:
                u5()
            v5 = rwhy(mb)[0]
            check("G4b: a plant whose command writes another file at its next arm is re-armed, RED, and that arm's files are "
                  "its reach from then on: an edit of the new file re-arms it", d5["data"]["red"] == 1
                  and rec_d5.get("recorded") == {"pr": ["src/a.txt"]} and "src/a.txt moved since its red" in w5.get("pr", "")
                  and "pr" in v5, (d5["lines"], rec_d5.get("recorded"), w5, v5))
            mz = json.loads(json.dumps(mb))
            mz["scopes"]["rt"]["plants"].append({"id": "pz", "patch": fnr})
            sw_ = moved_sweep(mb, rroot, "D6", 1, box="SELFBOX", tool=rtool)
            mo = {"logs_dir": "logs", "scopes": {"rt2": mb["scopes"]["rt"]}}   # the records name a scope it does not hold
            l_ = [cmd_list(m, rroot, b)["counts"] for m, b in ((mb, "SELFBOX"), (mb, "OTHERBOX"), (mz, "SELFBOX"),
                                                              (mo, "SELFBOX"))]
            check("G4b: the sweep reads a recorded reach as a proof; `list` counts the function plants with no reach on this "
                  "box - 0 here, 1 on another box, 1 with a second one added, 1 under a scope the records do not name",
                  sw_["counts"].startswith("moved: 0 of 1")
                  and [x.split(" · ")[-1].split()[0] for x in l_] == ["0", "1", "1", "1"], (sw_["lines"], l_))
            mode_.unlink()
            m_ = rcopy()
            m_["scopes"]["rt"]["plants"] = [{"id": "fw", "patch": fnb, "targets": ["src/a.txt"]}]
            r5 = rarm(m_, task="R5")
            v_, w_, _n = rwhy(m_)
            mw = swap_("copy_marks", lambda _c: {}, lambda: rarm(m_, task="R5m", record=False))
            plant_("G4: a function plant that writes a file its `targets` leave out is an ERROR, re-armed at the next "
                   "campaign, never vouched - the write check dropped (GB-15's verify_redarm_targets_unchecked): red",
                   r5["data"]["errors"] == 1 and any("its `targets` do not name" in f for f in r5["failures"])
                   and "was ERROR" in w_.get("fw", "") and mw["data"]["red"] == 1, (r5["failures"], w_, mw["lines"]))
            e_, u_ = ed("src/a.txt", "ok\nfirst\n")
            e_()
            try:
                run_scopes(rman, ["rt"], rroot, "R6q", 1, box="SELFBOX", anchor=False, tool=rtool)   # the clean arm's pass
                r6 = rarm(task="R6", record=False)
                sp6 = [x[0] for x in spans()]
                m6 = swap_("plant_proofs", lambda m, n, *a, **k: (lambda v: (v[0], v[1], dict(v[2], failed={})))(
                    real_pp(m, n, *a, **k)), lambda: (rarm(task="R6m", record=False), [x[0] for x in spans()]))
            finally:
                u_()
            plant_("G4: a re-armed plant runs the case its last red failed in first, alone - an arm that runs the whole "
                   "scope (GB-15's verify_redarm_arm_runs_whole_scope): red", r6["data"]["red"] == 1
                   and r6["data"]["clean"] == "PROVEN" and sp6 == ["test_a"] and sorted(m6[1]) == ["test_a", "test_b"],
                   (r6["lines"], sp6, m6[1]))
            saved_r = rrec.read_bytes()
            rows_ = [json.loads(x) for x in saved_r.decode("utf-8").splitlines() if x.strip()]
            for r_ in rows_:
                e_r = (r_.get("scopes") or {}).get("rt") if r_.get("mode") == "redarm" else None
                if isinstance(e_r, dict) and "pa" in (e_r.get("failed_in") or {}):
                    e_r["failed_in"]["pa"] = {"cases": ["b"], "tests": ["t/test_b.py"], "seconds": {"b": 0.1}}
            rrec.write_text("".join(json.dumps(r_) + "\n" for r_ in rows_), encoding="utf-8")
            e_, u_ = ed("src/a.txt", "ok\nsecond\n")
            e_()
            try:
                run_scopes(rman, ["rt"], rroot, "R7q", 1, box="SELFBOX", anchor=False, tool=rtool)
                r7 = rarm(task="R7", record=False)
            finally:
                u_()
                rrec.write_bytes(saved_r)
            log7 = (rlogs / "R7.rt.redarm.log").read_text(encoding="utf-8")
            check("G4: ... and when that case stays GO, the whole scope runs in the same copy: red needs one",
                  r7["data"]["red"] == 1 and "GO in b: the whole scope, same copy" in log7, (r7["lines"], log7[-400:]))
            agree = {}                                       # N-13's falsifier, small: each plant's recorded case alone
            for a_ in rman["scopes"]["rt"]["plants"]:        # against the whole scope, in one planted copy each
                c_, cp_ = rec1["failed_in"][a_["id"]]["cases"][0], tmp / f"n13-{a_['id']}"
                scratch_copy(rroot, cp_)
                plant(a_, rroot, cp_, rman, arm_env(dict(os.environ)), tmp / "n13.log")
                agree[a_["id"]] = tuple(run_scopes(rman, ["rt"], cp_, "N13", 1, case=k_, box="SELFBOX", logs=tmp / "n13logs",
                                                   anchor=False, record=False, tracked_fn=lambda _r, _p: [], planted=True)
                                        ["data"]["rows"][0]["verdict"] for k_ in (c_, None))
                remove_tree(cp_, [])
            check("N-13: on every plant of the fixture scope the case its proof recorded, run alone, agrees with the whole "
                  "scope - both red", agree == {"pa": ("NO-GO", "NO-GO"), "pb": ("NO-GO", "NO-GO"), "pf": ("NO-GO", "NO-GO")}
                  and [rec1["failed_in"][i]["cases"] for i in ("pa", "pb", "pf")] == [["a"], ["b"], ["b"]], agree)
            e_, u_ = ed("t/test_a.py", rtest("a", "import test_shared\n") + "# its killing case, edited\n")
            e_()
            try:
                run_scopes(rman, ["rt"], rroot, "R12q", 1, box="SELFBOX", anchor=False, tool=rtool)   # the clean arm's pass
                r12 = rarm(task="R12", record=False)
                sp12 = sorted(x[0] for x in spans())
                m12 = swap_("case_moved", lambda *_a: None, lambda: (rarm(task="R12m", record=False), [x[0] for x in spans()]))
            finally:
                u_()
            log12 = (rlogs / "R12.rt.redarm.log").read_text(encoding="utf-8")
            plant_("N-13: a plant whose killing case was edited since its proof falls back to the whole scope - a re-proof "
                   "that runs the edited case alone: red", r12["data"]["red"] == 1 and sp12 == ["test_a", "test_b"]
                   and "t/test_a.py moved since its red: the whole scope" in log12 and m12[1] == ["test_a"],
                   (r12["lines"], sp12, m12[1]))
            e_, u_ = ed("src/a.txt", "ok\nthird\n")
            e_()
            try:
                sw1 = moved_sweep(rman, rroot, "R10", 2, box="SELFBOX", tool=rtool)
                sw2 = moved_sweep(rman, rroot, "R11", 2, box="SELFBOX", tool=rtool)
            finally:
                u_()
            check("G4: the sweep re-arms the moved plant alone and names the others on their proof; a second sweep on the "
                  "same bytes arms nothing", sw1["counts"].startswith("moved: 1 of 1 armed scopes, plants RED 1")
                  and any(x.startswith("rt · plant pa · RED") for x in sw1["lines"])
                  and sum(" · vouched (red at R1 " in x for x in sw1["lines"]) == 2
                  and sw2["counts"].startswith("moved: 0 of 1") and any(x.startswith("rt · proven by ") for x in sw2["lines"]),
                  (sw1["lines"], sw2["lines"]))
            gsrc = "import glob, sys; bad = [f for f in glob.glob('src/g*.txt') if 'BUG' in open(f).read()]; " \
                   "print('=== NO-GO: x ===' if bad else '=== GO ==='); sys.exit(1 if bad else 0)"
            for k in range(10):
                (rroot / f"src/g{k}.txt").write_text("ok\n", encoding="utf-8")
                (rroot / f"plants/g{k}.patch").write_text(f"--- a/src/g{k}.txt\n+++ b/src/g{k}.txt\n@@ -1 +1 @@\n-ok\n+BUG\n",
                                                          encoding="utf-8")
            gman = {"logs_dir": "logs", "scopes": {"gn": {"cmd": f"{{python}} -S -c \"{gsrc}\"", "parse": "gonogo",
                    "expected": 1, "paths": ["src/g*"], "plants": [{"id": f"g{k}", "patch": f"plants/g{k}.patch"} for k in range(10)]
                    + [{"id": "never", "patch": "plants/a.patch"}]}}}
            g1, g2 = (redarm(gman, "gn", rroot, t_, 4, box="SELFBOX", tool=rtool) for t_ in ("R8", "R9"))
            check("GN-3: a scope of 11 plants, one that never goes RED - the second campaign on the same bytes arms that one "
                  "alone, the ten vouched", g1["data"]["red"] == 10 and g1["data"]["green"] == 1 and g2["data"]["red"] == 0
                  and g2["data"]["green"] == 1 and len(g2["data"]["vouched"]) == 10 and list(g2["data"]["rearmed"]) == ["never"],
                  (g1["counts"], g2["counts"], g2["data"].get("rearmed")))
            # -- G2 · a faster red arm: the arms side by side, a plant's own case, the clean arm proven, the sweep
            qroot = tmp / "arms"
            (qroot / "plants").mkdir(parents=True)
            (qroot / "emit.py").write_text(EMIT, encoding="utf-8")
            qtool = qroot / "tool.py"
            qtool.write_text("v1\n", encoding="utf-8")
            for f in ("data", "a", "b", "x", "y"):
                (qroot / f"{f}.txt").write_text("ok\n", encoding="utf-8")
                (qroot / f"plants/{f}.patch").write_text(f"--- a/{f}.txt\n+++ b/{f}.txt\n@@ -1 +1 @@\n-ok\n+BUG\n", encoding="utf-8")
            three = [{"id": f"p{k}", "patch": "plants/data.patch"} for k in (1, 2, 3)]
            qman = {"logs_dir": "logs", "vars": {"emit": ["emit.py"]}, "scopes": {
                "par": {"cmd": f"{py} check data.txt 0.15", "paths": ["a.txt"], "plants": three},
                "ex": {"cmd": f"{py} check data.txt 0.15", "exclusive": True, "plants": three[:2]},
                "cs": {"cases": ["x", "y"], "case_cmd": f"{py} check {{case}}.txt", "expected": 2,
                       "plants": [{"id": "yb", "patch": "plants/y.patch", "case": "y"}]},
                "cf": {"cases_cmd": f"{py} rows x y", "case_cmd": f"{py} check {{case}}.txt", "expected": 2,
                       "plants": [{"id": "yb", "patch": "plants/y.patch", "case": "y"}]},
                "m1": {"cmd": f"{py} check a.txt", "paths": ["a.txt"], "plants": [{"id": "a", "patch": "plants/a.patch"}]},
                "m2": {"cmd": f"{py} check b.txt", "paths": ["b.txt"], "plants": [{"id": "b", "patch": "plants/b.patch"}]},
                "bare": {"cmd": f"{py} go"}}}
            qrecs = qroot / "logs" / "loop_times.jsonl"
            qcopy = lambda m=None: json.loads(json.dumps(m or qman))                     # noqa: E731
            overlap = lambda sp: any(a[1] < b[2] and b[1] < a[2] for i, a in enumerate(sp) for b in sp[i + 1:])  # noqa: E731

            def qarm(scope, task, m=None, jobs=4, record=True, meet=False):
                trace.write_text("", encoding="utf-8")
                with (meeting_held() if meet else contextlib.nullcontext()):       # the arms that must overlap meet (L-22, L-120)
                    r = redarm(m or qman, scope, qroot, task, jobs, box="SELFBOX", record=record, tool=qtool,
                               all_plants=True)            # the arms' own mechanics: every plant, whatever its proof
                return r, spans()

            def swap(fn_name, mutant, call):                 # one mutant of this runner, put back whatever happens
                real = globals()[fn_name]
                globals()[fn_name] = mutant
                try:
                    return call()
                finally:
                    globals()[fn_name] = real

            r, sp = qarm("par", "Q1", meet=True)
            check("--redarm: the arms side by side - the clean and three plants, each in its own copy, GO",
                  not r["failures"] and r["data"]["red"] == 3 and r["data"]["workers"] == 4 and len(sp) == 4 and overlap(sp),
                  (r["lines"], sp))
            check("... their lines in declared order, whatever order they ended in",
                  [ln.split(" · ")[1] for ln in r["lines"]] == ["clean", "plant p1", "plant p2", "plant p3"], r["lines"])
            qlog = (qroot / "logs" / "Q1.par.redarm.log").read_text(encoding="utf-8")
            heads = [qlog.find(f"par · {x} · a fresh scratch copy") for x in ("clean", "plant p1", "plant p2", "plant p3")]
            check("... the campaign's log one arm after another in declared order, no part file left",
                  -1 not in heads and heads == sorted(heads) and not list((qroot / "logs").glob("*.part")), heads)
            check("arm_workers: a `free_ports` scope one arm at a time, `arms_at_once` too; `arms_at_once` caps the arms, "
                  "read before `exclusive`, never above the jobs; a `box` serialises nothing (DEC-8); the rest up to the jobs",
                  (arm_workers({"box": "B"}, 8, 3), arm_workers({"free_ports": [9], "arms_at_once": 4}, 8, 3),
                   arm_workers({}, 8, 3), arm_workers({}, 2, 5), arm_workers({"exclusive": True, "arms_at_once": 2}, 8, 4),
                   arm_workers({"arms_at_once": 1}, 8, 4), arm_workers({"arms_at_once": 16}, 4, 9))
                  == (3, 1, 3, 2, 2, 1, 4))
            r, sp = qarm("ex", "Q2")
            check("--redarm: an `exclusive` scope's arms one at a time", not r["failures"] and r["data"]["workers"] == 1
                  and len(sp) == 3 and not overlap(sp), sp)
            _r, msp = swap("arm_workers", lambda s, j, n: max(1, min(int(j), n)), lambda: qarm("ex", "Q2m", record=False, meet=True))
            plant_("arms of an `exclusive` scope side by side: red - the serial case sees them overlap",
                   overlap(msp) and not overlap(qarm("ex", "Q2b", record=False)[1]), msp)
            # -- G2-f · the manifest forms DEC-8 takes in, in a campaign (census L-27/L-113, L-38/L-80, L-139, L-53; M1-T37a)
            aw, fq = arm_workers, qcopy()
            fq["scopes"]["exa"] = dict(qman["scopes"]["ex"], arms_at_once=2)
            fq["scopes"]["bx"] = {"cmd": f"{py} check data.txt 0.15", "box": "SELFBOX", "plants": three}
            fq["scopes"]["nar"] = {"cmd": f"{py} go", "plants": [
                {"id": "o", "patch": "plants/data.patch", "cmd": f"{py} check data.txt"}]}
            r, sp = qarm("exa", "QF1", m=fq, meet=True)
            check("--redarm: an `exclusive` scope with `arms_at_once: 2` - its arms two at a time, each in its own copy, GO",
                  not r["failures"] and r["data"]["workers"] == 2 and len(sp) == 3 and overlap(sp), (r["lines"], sp))
            _r, msp = swap("arm_workers", lambda s, j, n: 1 if s.get("exclusive") or s.get("box") or s.get("free_ports")
                           else max(1, min(int(j), n)), lambda: qarm("exa", "QF1m", m=fq, record=False))
            plant_("`arms_at_once` read as nothing (v12.3's rule): the arms one at a time - red", not overlap(msp), msp)
            r, sp = qarm("bx", "QF2", m=fq, meet=True)
            check("--redarm: a scope bound to this `box` - its arms side by side: a box names the machine, never a device",
                  not r["failures"] and r["data"]["workers"] == 4 and overlap(sp), (r["lines"], sp))
            _r, msp = swap("arm_workers", lambda s, j, n: 1 if s.get("box") else aw(s, j, n),
                           lambda: qarm("bx", "QF2m", m=fq, record=False))
            plant_("a `box` that serialises the arms (v12.3's rule): one at a time - red", not overlap(msp), msp)
            r, _sp = qarm("nar", "QF3", m=fq)
            check("a plant's own `cmd`: its arm runs the narrower command and goes RED, its `expected` none given - no floor "
                  "but zero passed; the clean arm runs the scope's own", not r["failures"] and r["data"]["red"] == 1
                  and r["data"]["clean"] == "GO" and narrowed({"cmd": "a", "expected": 5}, {"cmd": "x"})["expected"] == 0,
                  (r["lines"], r["failures"]))
            rm, _sp = swap("narrowed", lambda s, arm: s, lambda: qarm("nar", "QF3m", m=fq, record=False))
            plant_("a plant's `cmd` read as nothing: its arm runs the scope's whole command, which cannot see the bug - "
                   "GREEN, so NO-GO", rm["data"]["green"] == 1 and any("stayed GO" in f for f in rm["failures"]), rm["failures"])
            mq = {"logs_dir": "logs", "vars": {"emit": ["emit.py"]}, "scopes": {"mm": {
                "cmd": f"{py} check data.txt", "manual": "lab", "plants": [{"id": "m", "patch": "plants/data.patch"}]}}}
            sweep_ = lambda t_: moved_sweep(mq, qroot, t_, 4, box="SELFBOX", tool=qtool)  # noqa: E731
            sw, swm = sweep_("QF4"), swap("manual_of", lambda s: None, lambda: sweep_("QF4m"))
            check("--redarm --moved: a `manual` scope is never swept, named with the call that arms it",
                  not sw["failures"] and sw["data"]["moved"] == 0 and any("mm · manual (lab)" in ln for ln in sw["lines"]),
                  (sw["lines"], sw["failures"]))
            plant_("`manual` read as nothing by the sweep: the scope is armed - red", swm["data"]["moved"] == 1, swm["lines"])
            lc_ = lambda: loop_checks(mq, qroot, "QF5", 1, "SELFBOX", qroot / "verify.json", block=None, changed=[],  # noqa: E731
                                      mchanges={"mm": "added"}, tool=qtool)
            (ll, lf), (llm, _lfm) = lc_(), swap("manual_of", lambda s: None, lc_)
            check("the loop's plant check: a `manual` scope added - its plants not armed, the call named",
                  not lf and any("mm · manual (lab): its plants are armed by name" in ln for ln in ll), (ll, lf))
            plant_("`manual` read as nothing by the loop: its plants armed - red",
                   not any("mm · manual (lab)" in ln for ln in llm), llm)
            r, _sp = qarm("mm", "QF6", m=mq)
            check("--redarm <manual scope>: named, its plants armed - RED", not r["failures"] and r["data"]["red"] == 1,
                  (r["lines"], r["failures"]))
            r, sp = qarm("par", "Q3")
            check("--redarm: the clean arm a record on today's fingerprint proved is not re-run - and says by whom",
                  not r["failures"] and r["lines"][0].startswith("par · clean: proven by Q1 ") and len(sp) == 3
                  and r["data"]["clean"] == "PROVEN", (r["lines"], sp))
            last = json.loads(qrecs.read_text(encoding="utf-8").splitlines()[-1])
            check("... its record says so: clean PROVEN, the campaign GO, the fingerprint kept",
                  last["scopes"]["par"]["clean"] == "PROVEN" and last["scopes"]["par"]["verdict"] == "GO"
                  and bool(last["scopes"]["par"]["fingerprint"]), last)
            (qroot / "data.txt").write_text("ok\nmore\n", encoding="utf-8")       # a file the plants patch, outside `paths`
            r, sp = qarm("par", "Q4")
            plant_("the clean arm re-runs when a file the plants patch, outside `paths`, changed",
                   r["lines"][0] == "par · clean · GO" and len(sp) == 4 and not r["failures"], r["lines"])
            (qroot / "data.txt").write_text("ok\nthird\n", encoding="utf-8")   # bytes no pass stands on (M1-T36)
            rm, _sp = swap("clean_proof", lambda *_a, **_k: ("MUTANT", "0", None), lambda: qarm("par", "Q5m", record=False))
            r, sp = qarm("par", "Q5")
            plant_("a clean arm skipped whatever the bytes: red - the moved-bytes case runs it",
                   "proven by MUTANT" in rm["lines"][0] and r["lines"][0] == "par · clean · GO", (rm["lines"][0], r["lines"][0]))
            last = json.loads(qrecs.read_text(encoding="utf-8").splitlines()[-1])
            last["task"], last["scopes"]["par"]["clean"] = "Q6x", "NO-GO"
            with open(qrecs, "a", encoding="utf-8") as fh:
                fh.write(json.dumps(last) + "\n")
            r, _sp = qarm("par", "Q6", record=False)
            plant_("the clean arm re-runs when the newest record's clean was NO-GO", r["lines"][0] == "par · clean · GO", r["lines"])
            (qroot / "data.txt").write_text("ok\n", encoding="utf-8")
            leg = tmp / "legacy"
            leg.mkdir()
            (leg / "loop_times.jsonl").write_text(json.dumps({"ts": "t", "task": "OLD", "mode": "redarm", "box": "SELFBOX", "scopes": {
                "par": {"plants": {"p1": "RED"}, "verdict": "GO", "clean": "GO", "fingerprint": "f"}}}) + "\n", encoding="utf-8")
            old_ = clean_proof("par", leg, "SELFBOX", "f", None, {}) or clean_proof("par", leg, "SELFBOX", "f", "s", {})
            with open(leg / "loop_times.jsonl", "a", encoding="utf-8") as fh:
                fh.write(json.dumps({"ts": "t2", "task": "NEW", "mode": "redarm", "box": "SELFBOX", "scopes": {"par": {
                    "plants": {"p1": "RED"}, "verdict": "GO", "clean": "GO", "fingerprint": "f", "suite": "s"}}}) + "\n")
            plant_("the clean proof: a red arm's clean GO proves on its own box, fingerprint, suite and adapter only; a "
                   "record from before the suite field proves nothing (M1-T36)",
                   old_ is None and clean_proof("par", leg, "SELFBOX", "f", "s", {}) == ("NEW", "t2", None)
                   and clean_proof("par", leg, "OTHERBOX", "f", "s", {}) is None
                   and clean_proof("par", leg, "SELFBOX", "g", "s", {}) is None
                   and clean_proof("par", leg, "SELFBOX", "f", "s2", {}) is None
                   and clean_proof("par", leg, "SELFBOX", "f", "s", {"V": "x"}) is None)
            # -- G3 · the copy record (M1-D8, the lead at M1-V6: « One clean copy, once »): a check's first red arm runs
            # one clean copy and records it; a later one the plants only, until the entry or the copy rules change
            droot = tmp / "copyrec"
            for d_ in ("plants", "data"):
                (droot / d_).mkdir(parents=True)
            (droot / "emit.py").write_text(EMIT, encoding="utf-8")
            (droot / "ok.txt").write_text("ok\n", encoding="utf-8")
            (droot / "data/x.txt").write_text("ok\n", encoding="utf-8")                  # a folder the copy leaves out
            (droot / "plants/ok.patch").write_text("--- a/ok.txt\n+++ b/ok.txt\n@@ -1 +1 @@\n-ok\n+BUG\n", encoding="utf-8")
            dman = {"logs_dir": "logs", "vars": {"emit": ["emit.py"]}, "scopes": {
                "dc": {"cmd": f"{py} check ok.txt", "paths": ["ok.txt"], "plants": [{"id": "bug", "patch": "plants/ok.patch"}]},
                "blind": {"cmd": f"{py} check data/x.txt", "paths": ["data/x.txt"],
                          "plants": [{"id": "noop", "patch": "{python} -S -c \"pass\"", "targets": ["data/x.txt"]}]}}}
            drecs, dtool = droot / "logs" / "loop_times.jsonl", droot / "tool.py"
            dtool.write_text("v1\n", encoding="utf-8")

            def darm(scope, task, m=None, how="record", record=True):
                return redarm(m or dman, scope, droot, task, 2, box="SELFBOX", clean=how, record=record, tool=dtool,
                              all_plants=True)

            r1, r2 = darm("dc", "D1"), darm("dc", "D2")
            rec1 = [json.loads(x) for x in drecs.read_text(encoding="utf-8").splitlines()][-2]["scopes"]["dc"]
            check("the copy record: the first red arm of a scope runs one clean copy and records it under its entry and the "
                  "copy rules; the second runs the plants only, and says which copy it stands on",
                  r1["lines"][0] == "dc · clean · GO" and r1["data"]["red"] == 1 and not r1["failures"]
                  and rec1.get("copy") == {"entry": entry_key(dman["scopes"]["dc"]), "rules": copy_rules(), "case": None}
                  and r2["data"]["clean"] == "PROVEN" and "a copy passed for D1 " in r2["lines"][0]
                  and r2["data"]["red"] == 1 and not r2["failures"], (r1["lines"], rec1, r2["lines"]))
            rm = swap("copy_proof", lambda *_a, **_k: None, lambda: darm("dc", "D2m", record=False))
            plant_("a reader that never finds the copy record: red - the second campaign runs its clean copy again",
                   rm["data"]["clean"] == "GO" and darm("dc", "D2b", record=False)["data"]["clean"] == "PROVEN", rm["lines"])
            dn = qcopy(dman)
            dn["scopes"]["dc"]["note"] = "a note is no new check"
            check("... a note's wording is no new check: still the plants only", darm("dc", "D2n", m=dn, record=False)["data"]["clean"]
                  == "PROVEN")
            de = qcopy(dman)
            de["scopes"]["dc"]["timeout_s"] = 77
            plant_("the check's definition edited: the copy record of the entry before stands aside, one clean copy runs",
                   darm("dc", "D2e", m=de, record=False)["lines"][0] == "dc · clean · GO")
            rm = swap("copy_rules", lambda keep=(): "0" * 16, lambda: darm("dc", "D2r", record=False))
            plant_("the copy rules changed: every copy record stands aside, one clean copy runs", rm["lines"][0] == "dc · clean · GO",
                   rm["lines"])
            # F-1 of M1-V6: a scope GO on the tree and red in a copy - its no-op plant must never read RED
            t0_ = run_scopes(dman, ["blind"], droot, "D3", 1, box="SELFBOX", anchor=False, tool=dtool)
            rm = swap("copy_proof", lambda *_a, **_k: ("MUTANT", "0"), lambda: darm("blind", "D4m", record=False))
            bl1, bl2 = darm("blind", "D4"), darm("blind", "D5", how="auto")      # D4's clean NO-GO voids D3's pass
            plant_("a reader that takes the tree's pass with no copy record: red - the no-op plant reads RED by the copy alone",
                   rm["data"]["red"] == 1 and not rm["failures"] and bl1["data"]["red"] == 0, rm["lines"])
            bfp = fingerprint(dman, "blind", droot, visible_files(droot, dman, droot / "logs"), dtool)
            bls, blf = loop_checks(dman, droot, "D6", 1, "SELFBOX", droot / "verify.json", block=None, changed=[],
                                   mchanges={"blind": "changed"}, fresh={"blind": ("D3", "t", bfp)}, tool=dtool)
            bsw = moved_sweep(dman, droot, "D6s", 1, box="SELFBOX", tool=dtool)
            check("a scope GO on the tree and red in a copy: `--redarm`, the sweep's mode, the claim's plant check and the "
                  "sweep each end NO-GO on the clean copy, the no-op plant not counted - at the first campaign and the next",
                  not t0_["failures"] and all(b["data"]["red"] == 0 and b["data"]["clean"] == "NO-GO" and any(
                      f.startswith("clean:") for f in b["failures"]) for b in (bl1, bl2))
                  and any("the copy alone is red" in f for f in bl1["failures"])
                  and any(x.startswith("redarm blind: clean:") for x in blf) and not any("plant noop · RED" in x for x in bls)
                  and bool(bsw["failures"]) and "plants RED 0" in bsw["counts"],
                  (t0_["failures"], bl1["failures"], bl2["failures"], blf, bsw["counts"]))
            # the copy record keyed too wide: each planted record must leave the clean copy to run
            dk = qcopy(dman)
            dk["scopes"]["dk"] = dict(dman["scopes"]["dc"])
            run_scopes(dk, ["dk"], droot, "D7", 1, box="SELFBOX", anchor=False, tool=dtool)      # a pass of the tree to stand on
            ek, saved_d = entry_key(dk["scopes"]["dk"]), drecs.read_bytes()

            def wide(box_, ent, case_, rules_, clean_="GO"):
                with open(drecs, "a", encoding="utf-8") as fh:
                    fh.write(json.dumps({"ts": "2999-01-01T00:00:00", "task": "WIDE", "mode": "redarm", "box": box_, "scopes": {
                        "dk": {"plants": {"bug": "RED"}, "verdict": "GO", "clean": clean_,
                               "copy": {"entry": ent, "rules": rules_, "case": case_}}}}) + "\n")
                try:
                    return darm("dk", "D8w", m=dk, record=False)
                finally:
                    drecs.write_bytes(saved_d)

            check("... a copy record keyed right stands: the plants only", wide("SELFBOX", ek, None, copy_rules())["data"]["clean"]
                  == "PROVEN")
            for nm, args_ in (("another box's", ("OTHERBOX", ek, None, copy_rules())),
                              ("the entry's before an edit", ("SELFBOX", "0" * 16, None, copy_rules())),
                              ("a `--case` clean arm's, read as the whole scope's", ("SELFBOX", ek, "x", copy_rules())),
                              ("other copy rules'", ("SELFBOX", ek, None, "0" * 16)),
                              ("a campaign that ran no clean copy (PROVEN)", ("SELFBOX", ek, None, copy_rules(), "PROVEN"))):
                r = wide(*args_)
                plant_(f"a copy record keyed too wide - {nm} - does not stand: the clean copy runs",
                       r["lines"][0] == "dk · clean · GO" and not r["failures"], r["lines"])
            r = wide("SELFBOX", ek, None, copy_rules(), "NO-GO")
            plant_("the newest copy NO-GO voids an older GO: the clean copy runs", r["lines"][0] == "dk · clean · GO", r["lines"])

            r, sp = qarm("cs", "Q7")
            check("a plant's `case`: its arm runs that case alone and goes red - the clean arm runs the whole scope",
                  not r["failures"] and r["data"]["red"] == 1 and len(sp) == 3 and "(case y)" in r["lines"][1], (r["lines"], sp))
            qw = qcopy()
            qw["scopes"]["cs"]["plants"][0]["case"] = "x"                       # x cannot see a bug planted in y
            r, _sp = qarm("cs", "Q8", m=qw, record=False)
            check("a `case` that cannot see the plant reads GREEN, so NO-GO - never silently green",
                  r["data"]["green"] == 1 and any("stayed GO" in f for f in r["failures"]), r["failures"])
            rm, _sp = swap("plant_case", lambda _a: None, lambda: qarm("cs", "Q8m", m=qw, record=False))
            plant_("a `case` arm run as the whole scope: red - the wrong-case plant reads RED under it",
                   rm["data"]["red"] == 1 and not rm["failures"] and r["data"]["green"] == 1, rm["lines"])
            for nm, scope, case, patch_, want in (("a listed scope", "cs", "z", "y", "not one of the scope's cases"),
                                                  ("a `cases_cmd` scope", "cf", "z", "y", "not one of the scope's cases"),
                                                  ("a scope with no cases", "m1", "y", "a", "a scope that has none")):
                qz = qcopy()
                qz["scopes"][scope]["plants"] = [{"id": "z", "patch": f"plants/{patch_}.patch", "case": case}]
                r, _sp = qarm(scope, "Q9", m=qz, record=False)
                plant_(f"a plant `case` {nm} does not list: an ERROR, never a red or a skip",
                       r["data"]["errors"] == 1 and r["data"]["red"] == 0 and any(want in f for f in r["failures"]), r["failures"])
            r, _sp = qarm("cf", "Q10")
            check("a `cases_cmd` scope's plant `case`: listed in the planted copy, run alone, red",
                  not r["failures"] and r["data"]["red"] == 1, r["lines"])
            check("a plant `case` that is no id blocks its scope, named", "`case` is one case id" in blocked(
                {"scopes": {"s": {"cmd": "x", "plants": [{"id": "p", "patch": "q.patch", "case": "a b"}]}}}).get("s", ""))
            qz = qcopy()
            qz["scopes"]["cs"]["plants"][0]["case"] = "z"
            check("list shows a plant's case, and names one its scope does not list",
                  any("yb: case y)" in x for x in cmd_list(qman)["lines"])
                  and any("yb: case z - not one of its cases" in x for x in cmd_list(qz)["lines"]))
            # -- G5 · planted bugs checked before they are armed (N-12), a crash is no red (census L-69, L-86), PB_PLANT
            # (L-140), a plant's `case` on a `case_cmd`-only scope (L-147, L-85) - M1-T37d
            (qroot / "dup.txt").write_text("ok\nok\n", encoding="utf-8")
            for nm, body in (("dup", "--- a/dup.txt\n+++ b/dup.txt\n@@ -1 +1 @@\n-ok\n+BUG\n"),
                             ("junk", "--- a/a.txt\n+++ b/a.txt\n@@ -1 +1 @@\n?ok\n"),
                             ("dies", "--- a/dies.txt\n+++ b/dies.txt\n@@ -1 +1 @@\n-ok\n+FAULT\n"),
                             ("nop", "--- a/x.txt\n+++ b/x.txt\n@@ -1 +1 @@\n-ok\n+ok too\n")):
                (qroot / f"plants/{nm}.patch").write_text(body, encoding="utf-8")
            (qroot / "dies.txt").write_text("ok\n", encoding="utf-8")
            (qroot / "dies.py").write_text(               # ends as a native fault ends a process: its NTSTATUS, or a signal
                "import os, signal\nif 'FAULT' in open('dies.txt').read() or os.path.exists('crash.now'):\n"
                "    if os.name == 'nt':\n        os._exit(-1073741819)\n    os.kill(os.getpid(), signal.SIGKILL)\n"
                "print('=== GO ===')\n", encoding="utf-8")
            (qroot / "ck.py").write_text(                 # a case is a file: a missing one reads red - a red that proves nothing
                "import os, sys\nc = sys.argv[1]\nif c == 'zz':\n    print('0 passed, 0 failed, 0 skipped')\n"
                "    print('=== NO-GO: no case zz ==='); sys.exit(1)\n"
                "bad = not os.path.exists(c) or 'BUG' in open(c).read()\n"
                "print('=== NO-GO: x ===' if bad else '=== GO ==='); sys.exit(1 if bad else 0)\n", encoding="utf-8")
            pp_cmd = ("{python} -S -c \"import os, sys; bad = os.environ.get('PB_PLANT') == '1'; "
                      "print('=== NO-GO: planted ===' if bad else '=== GO ==='); sys.exit(1 if bad else 0)\"")
            g5 = qcopy()
            g5["scopes"].update({
                "st": {"cmd": f"{py} check dup.txt", "paths": ["dup.txt"],
                       "plants": [{"id": "twice", "patch": "plants/dup.patch"}, {"id": "junk", "patch": "plants/junk.patch"},
                                  {"id": "lost", "patch": "plants/none.patch"}]},
                "seq": {"cmd": f"{py} check data.txt", "arms_at_once": 1,
                        "plants": [{"id": "blind", "patch": "plants/x.patch"}, {"id": "s1", "patch": "plants/data.patch"},
                                   {"id": "s2", "patch": "plants/data.patch"}]},
                "dies": {"cmd": "{python} -S dies.py", "plants": [{"id": "fault", "patch": "plants/dies.patch"}]},
                "pp": {"cmd": pp_cmd, "plants": [{"id": "seen", "patch": "plants/nop.patch"}]},
                "oc": {"cmd": f"{py} check x.txt", "case_cmd": "{python} -S ck.py {case}.txt",
                       "plants": [{"id": "yb", "patch": "plants/y.patch", "case": "y"}]},
                "og": {"cmd": f"{py} check x.txt", "case_cmd": "{python} -S ck.py {case}",
                       "plants": [{"id": "zz", "patch": "plants/y.patch", "case": "zz"}]}})
            st5 = stale_plants(g5, qroot)
            check("N-12: the load check reads each plant on the tree - an anchor found twice, a patch that does not parse, "
                  "a patch file missing are each named in one wording; every other plant here passes",
                  list(st5) == ["st"] and "occurs 2 times in the file, not once" in st5["st"]["twice"]
                  and "is not a hunk line" in st5["st"]["junk"] and "cannot be read" in st5["st"]["lost"]
                  and all(w.startswith("stale - ") and w.endswith("re-cut it on the code as it reads now")
                          for w in st5["st"].values()), st5)

            def refused5(m, scope, task):                # a campaign's refusal, its scratch root and record untouched
                n0 = (len(list(Path(SCRATCH_ROOT).iterdir())), qrecs.read_bytes() if qrecs.exists() else b"")
                try:
                    redarm(m, scope, qroot, task, 2, box="SELFBOX", tool=qtool)
                except Refused as exc:
                    return str(exc), n0 == (len(list(Path(SCRATCH_ROOT).iterdir())), qrecs.read_bytes() if qrecs.exists() else b"")
                return None, False
            why5, clean5 = refused5(g5, "st", "Q20")
            mw5 = swap("stale_plants", lambda *_a: {}, lambda: refused5(g5, "st", "Q20m"))
            plant_("N-12: a stale plant refused at load by `--redarm` - named, no copy, no arm, no record; a runner that arms "
                   "it: red", why5 is not None and all(f"plant `{i}` stale" in why5 for i in ("twice", "junk", "lost"))
                   and clean5 and mw5[0] is None, (why5, clean5, mw5))
            (qroot / "g5.json").write_text(json.dumps(dict(g5, anchor="logs/g5.anchor.json")), encoding="utf-8")
            out5 = {}
            for k, args5 in (("run", ["st", "--task", "Q21"]), ("list", ["list"])):
                buf = io.StringIO()
                with contextlib.redirect_stdout(buf):
                    rc5 = main(["--manifest", str(qroot / "g5.json"), "--root", str(qroot), "--no-progress"] + args5)
                out5[k] = (rc5, buf.getvalue())
            rec5 = json.loads(qrecs.read_text(encoding="utf-8").splitlines()[-1])
            plant_("N-12: the load check on a call - a scope run GO on its own checks and `list` each end NO-GO naming the "
                   "stale plant; the scope's own pass is recorded GO", all(rc == 1 and "st · plant twice · stale - " in o
                                                                          for rc, o in out5.values())
                   and rec5["task"] == "Q21" and rec5["scopes"]["st"]["verdict"] == "GO", out5)
            r5, _sp = qarm("seq", "Q22", m=g5, record=False)
            m5, _sp = swap("arm_stops", lambda i, res: False, lambda: qarm("seq", "Q22m", m=g5, record=False))
            plant_("N-12: the arm ends at the first plant that stays GREEN, naming it - the plants after it never armed; an "
                   "arm that goes on past it: red", r5["data"]["green"] == 1 and r5["data"]["red"] == 0
                   and r5["data"]["unarmed"] == 2 and r5["data"]["ended"] == "blind"
                   and any("the campaign ended here, 2 plant(s) not armed" in f for f in r5["failures"])
                   and sum("not armed: the campaign ended at plant blind" in x for x in r5["lines"]) == 2
                   and m5["data"]["red"] == 2 and not m5["data"]["unarmed"], (r5["lines"], r5["failures"], m5["lines"]))
            want5 = "exit 0xC0000005" if os.name == "nt" else "signal 9 SIGKILL"
            r5, _sp = qarm("dies", "Q23", m=g5, record=False)
            m5, _sp = swap("crash_of", lambda rc: None, lambda: qarm("dies", "Q23m", m=g5, record=False))
            plant_(f"crash_reads_red: a plant arm that died of a native fault ({want5}) is an ERROR, never a red; a runner "
                   "blind to the crash: red", r5["data"]["red"] == 0 and r5["data"]["errors"] == 1
                   and any(f"died of a native fault ({want5}) - a crash, not its checks' verdict" in f for f in r5["failures"])
                   and m5["data"]["red"] == 1, (r5["failures"], m5["lines"]))
            (qroot / "crash.now").write_text("", encoding="utf-8")
            try:
                r5, _sp = qarm("dies", "Q24", m=g5, record=False)
                rs5 = run_scopes(g5, ["dies"], qroot, "Q25", 1, box="SELFBOX", anchor=False, tool=qtool)
                rs6 = run_scopes(g5, ["dies"], qroot, "Q26", 1, box="SELFBOX", anchor=False, tool=qtool, reuse=True)
            finally:
                (qroot / "crash.now").unlink()
            e5 = rs5["data"]["record"]["scopes"]["dies"]
            check("a crashed clean arm is an ERROR, not a verdict - its plants not counted; a crashed run's reason comes first, "
                  "its record holds no fingerprint, so the next call runs it again (never a known red)",
                  r5["data"]["clean"] == "ERROR" and r5["data"]["red"] == 0 and r5["failures"][0].startswith("clean: died of")
                  and "an error, not a verdict" in r5["failures"][0] and rs5["data"]["rows"][0]["reasons"][0].startswith(
                      f"died of a native fault ({want5})") and e5.get("crashed") == want5 and "fingerprint" not in e5
                  and "still_failing" not in rs6["data"]["rows"][0], (r5["failures"], e5, rs6["data"]["rows"][0]))
            os.environ["PB_PLANT"] = "1"                 # a caller's own value must reach no arm
            try:
                r5, _sp = qarm("pp", "Q27", m=g5, record=False)
                m5, _sp = swap("arm_env", lambda env, planted=False: env, lambda: qarm("pp", "Q27m", m=g5, record=False))
            finally:
                os.environ.pop("PB_PLANT", None)
            n5, _sp = swap("arm_env", lambda env, planted=False: (env.pop("PB_PLANT", None), env)[1],
                           lambda: qarm("pp", "Q27n", m=g5, record=False))
            plant_("PB_PLANT=1 in a plant arm's scope command only - the clean arm GO under a caller's own PB_PLANT=1, the "
                   "plant arm RED; an env passed through (the clean red) or never set (the plant GREEN): red",
                   not r5["failures"] and r5["data"]["red"] == 1 and r5["data"]["clean"] == "GO"
                   and m5["data"]["clean"] != "GO" and n5["data"]["green"] == 1, (r5["lines"], m5["lines"], n5["lines"]))
            r5, _sp = qarm("oc", "Q28", m=g5, record=False)
            check("a `case_cmd`-only scope's plant `case` naming a file of the copy: run alone, red (census L-85)",
                  not r5["failures"] and r5["data"]["red"] == 1, (r5["lines"], r5["failures"]))
            g5z = json.loads(json.dumps(g5))
            g5z["scopes"]["oc"]["plants"][0]["case"] = "z"                         # no z.txt: a red that proves nothing
            r5, _sp = qarm("oc", "Q29", m=g5z, record=False)
            m5, _sp = swap("case_named", lambda *_a: [], lambda: qarm("oc", "Q29m", m=g5z, record=False))
            plant_("plant_case_unchecked: a `case_cmd`-only scope's plant `case` naming no file of the planted copy is an "
                   "ERROR, never a red (L-85's pre-check); a runner that skips it: red", r5["data"]["errors"] == 1
                   and r5["data"]["red"] == 0 and any("names no file of the planted copy (z.txt)" in f for f in r5["failures"])
                   and m5["data"]["red"] == 1, (r5["failures"], m5["lines"]))
            r5, _sp = qarm("og", "Q30", m=g5, record=False)
            m5, _sp = swap("graded_none", lambda *_a: False, lambda: qarm("og", "Q30m", m=g5, record=False))
            plant_("case_arm_graded_none_red: a `case_cmd`-only scope's case arm that graded no case is an ERROR, never a red "
                   "(L-147's post-check); a runner that reads it red: red", r5["data"]["errors"] == 1 and r5["data"]["red"] == 0
                   and any("graded no case" in f for f in r5["failures"]) and m5["data"]["red"] == 1, (r5["failures"], m5["lines"]))
            mman = dict(qman, scopes={k: qman["scopes"][k] for k in ("m1", "m2", "bare")})
            mman["scopes"]["far"] = dict(qman["scopes"]["m1"], box="OTHERBOX")
            sw = lambda task, m=None: moved_sweep(m or mman, qroot, task, 2, box="SELFBOX", tool=qtool)  # noqa: E731
            r = sw("Q11")
            check("--redarm --moved: no proof yet - every armed scope here red-armed, one campaign each; the owed one named",
                  r["counts"].startswith("moved: 2 of 2 armed scopes, plants RED 2, GREEN 0, ERROR 0") and not r["failures"]
                  and not r["nogo"] and any(x.startswith("far · owed on OTHERBOX") for x in r["lines"]), (r["counts"], r["lines"]))
            r = sw("Q12")
            check("--redarm --moved: nothing moved - GO, named, each scope on the proof it stands on",
                  r["counts"].startswith("moved: 0 of 2 armed scopes") and not r["failures"] and not r["nogo"]
                  and any(x.startswith("nothing moved") for x in r["lines"]) and sum("proven by Q11" in x for x in r["lines"]) == 2,
                  r["lines"])
            (qroot / "b.txt").write_text("ok\nb\n", encoding="utf-8")
            r = sw("Q13")
            plant_("--redarm --moved: a moved scope is red-armed, the unmoved named on its proof",
                   r["counts"].startswith("moved: 1 of 2") and any(x.startswith("m2 · plant b · RED") for x in r["lines"])
                   and any(x.startswith("m1 · proven by") for x in r["lines"]), r["lines"])
            (qroot / "b.txt").write_text("ok\n", encoding="utf-8")
            rm = swap("plant_proofs", lambda m, n, *a, **k: (lambda v: ({i: ("MUTANT", "0") for i in v[1]} | v[0], {}, v[2]))(
                real_pp(m, n, *a, **k)), lambda: sw("Q14m"))
            r = sw("Q14")
            plant_("--moved skipping a moved scope: red - the moved case sees it re-armed",
                   rm["counts"].startswith("moved: 0 of 2") and r["counts"].startswith("moved: 1 of 2"), (rm["counts"], r["counts"]))
            mg = qcopy(mman)
            mg["scopes"]["m2"]["plants"] = [{"id": "nop", "patch": "plants/a.patch"}]     # m2 reads b.txt: blind to it
            r = sw("Q15", mg)
            plant_("--redarm --moved: one campaign NO-GO makes the sweep NO-GO",
                   bool(r["failures"]) and "GREEN 1" in r["counts"] and any("stayed GO" in f for f in r["failures"]), r["counts"])
            r = moved_sweep({"logs_dir": "logs", "scopes": {"bare": {"cmd": "x"}}}, qroot, "Q16", 1, box="SELFBOX")
            plant_("--redarm --moved with no armed scope: NO-GO, named", "nothing to sweep" in (r["nogo"] or ""), r["nogo"])
            for name, args in (("--moved without --redarm", ("--moved",)), ("--redarm with no scope, no --moved", ("--redarm",)),
                               ("--redarm <scope> --moved", ("--redarm", "a", "--moved"))):
                rc, out = run_(clean, *args)
                plant_(f"a wrong call ({name}) prints the right one", rc == 1 and "the calls:" in out and "--redarm --moved" in out,
                       out[-300:])
            rc, out = run_(clean, "--redarm", "--moved")
            check("--redarm --moved through the CLI: the fixture arms no scope - NO-GO, nothing to sweep",
                  rc == 1 and "nothing to sweep" in out, out[-300:])
            (proot / "tool.py").unlink()
            bman ={"scopes": {"u": {"cmd": "python3 tests/run.py --fast"},
                               "l": {"cmd": "python3 tools/pb/lint.py --plan milestones/m1/m1_implementation_plan.md"}}}
            build = {"type": "BUILD", "deliver": "src/x.py, the new parser, run by hand", "plan": "p"}
            fl = loop_flags(build, ["tests/test_a.py", "src/x.py", "tools/pb/lint.py", "tools/pb/verify.json",
                                    "milestones/m1/m1_implementation_plan.md"],
                            {"u": "changed"}, bman, "tools/pb/verify.json", "M1-T3", "HEAD")
            plant_("the oracle flag: a test, a check and the manifest the Deliver does not name - never the plan a check reads",
                   sum(ln.startswith("FLAG oracle:") for ln in fl) == 4 and not any("src/x.py" in ln for ln in fl), fl)
            fl = loop_flags(dict(build, deliver="src/x.py and tests/test_a.py; tools/pb/verify.json"),
                            ["tests/test_a.py", "src/x.py", "tools/pb/verify.json"], {"u": "changed"}, bman,
                            "tools/pb/verify.json", "M1-T3", "HEAD")
            check("no oracle flag when the Deliver names the test and the manifest", fl == [], fl)
            fl = loop_flags({"type": "CHECK", "deliver": "reports/v.md"}, ["src/x.py", "milestones/m1/reports/v.md"], {},
                            bman, "tools/pb/verify.json", "M1-V2", "HEAD")
            plant_("the type flag: a CHECK block that changed code", len(fl) == 1 and fl[0].startswith("FLAG type: src/x.py"), fl)
            fl = loop_flags({"type": "MOVE", "deliver": ""}, ["milestones/m1/m1_implementation_plan.md",
                                                              "milestones/m1/plan_archive.md", "README.md"], {}, bman,
                            "tools/pb/verify.json", "M1-TC2", "HEAD")
            plant_("the type flag: a MOVE block that wrote outside the plan", len(fl) == 1 and "README.md" in fl[0], fl)
            fl = loop_flags({"type": "MOVE", "deliver": ""}, ["milestones/m9/m9_rules.md", "src/x.py"], {}, bman,
                            "tools/pb/verify.json", "M9-TC1", "HEAD")
            plant_("the type flag: a MOVE block moving a Rules entry to m<N>_rules.md is not flagged (PLAYBOOK §0)",
                   not any("m9_rules.md" in ln for ln in fl), fl)
            plant_("the type flag: a MOVE block writing code beside it still is", len(fl) == 1 and "src/x.py" in fl[0], fl)
            check("no block: one line, no flag", loop_flags(None, ["x"], {}, bman, "v.json", "M1-T9", "HEAD")[0].startswith("flags: M1-T9"))
            proot2 = tmp / "planned"
            (proot2 / "milestones/m1").mkdir(parents=True)
            (proot2 / "milestones/m1/m1_implementation_plan.md").write_text(
                "# M1 - fixture\n\n## Flow\n| Task | Type | Goal | Order | Status |\n|---|---|---|---|---|\n"
                "| M1-V2 | CHECK | v | FIRST | TODO |\n| M1-T3 | JUDGE | t | AFTER V2 | TODO |\n\n# Tasks\n\n"
                "## M1-V2 · Validation · **CHECK** · (FIRST)\n- Status: TODO\n- Deliver: reports/v.md\n\n"
                "## M1-T3 · A tool · **JUDGE** · (AFTER V2)\n- Status: TODO\n- Deliver: tools/pb/x.py\n", encoding="utf-8")
            b2, b3, b9 = (find_block(proot2, t) for t in ("M1-V2", "M1-T3", "M1-T9"))
            check("find_block reads the type from the tag, and by id under an old word (JUDGE on a T: BUILD)",
                  b2 and b2["type"] == "CHECK" and "reports/v.md" in b2["deliver"] and b3 and b3["type"] == "BUILD"
                  and b9 is None, (b2, b3, b9))

            # -- G3 · what a claim prints: the type flag, the retry hint, a plan below the root, `anchor`, uncommitted work
            real_outside, real_anchor_read = outside_type, anchor_read
            gman = {"scopes": {"g": {"cmd": py, "paths": ["game/**", "SConstruct", "milestones/**"]},
                               "w": {"placeholder": "M9-T9", "paths": ["held/**"]}}}
            gch = ["game/data/home_system.json", "SConstruct", "README.md", "milestones/m1/reports/v.md", "held/x.dat"]

            def type_flags(kind="CHECK", paths=gch):
                """a CHECK that edited a graded .json, a graded extensionless file, a path no scope grades, the milestone's
                own report and a placeholder's path -> the paths it was flagged on"""
                fl_ = loop_flags({"type": kind, "deliver": "milestones/m1/reports/v.md"}, paths, {}, gman,
                                 "tools/pb/verify.json", "M1-V2", "HEAD")
                return sorted(x.split()[2] for x in fl_ if x.startswith("FLAG type:"))
            check("the type flag: a path a scope grades is product under a CHECK, whatever its suffix - a .json and a build file "
                  "are flagged; a path no scope grades, the milestone's report and a placeholder's path are not",
                  type_flags() == ["SConstruct", "game/data/home_system.json"], type_flags())
            check("... the same under a PLAN, and the plan it writes is no product",
                  type_flags("PLAN", ["game/data/home_system.json", "milestones/m1/m1_implementation_plan.md"])
                  == ["game/data/home_system.json"])
            check("... a BUILD block writes what it grades; a CHECK still may not write code no scope grades",
                  type_flags("BUILD") == [] and outside_type("CHECK", "src/x.py") is not None
                  and outside_type("CHECK", "README.md", graded_by(gman)) is None)
            plant_("`type_flag_reads_suffixes`: the flag back to the suffixes and a `tools/` prefix - red, the graded .json and the "
                   "build file pass unflagged",
                   swap_("outside_type", lambda typ, p, graded=None: real_outside(typ, p), type_flags)
                   != ["SConstruct", "game/data/home_system.json"])

            rt = tmp / "retry"
            rt.mkdir()
            rlog = rt / "T9.chk.log"
            tracked_all = lambda r, ps: list(ps)               # noqa: E731
            plain = refuse_log(rt, [rlog], tracked_all)
            check("a refused committed log with no task: the old text, no retry named",
                  "pass --task <YOUR-TASK-ID>" in plain and "to retry" not in plain, plain)
            named = lambda: refuse_log(rt, [rlog], tracked_all, "T9") or ""          # noqa: E731
            check("a refused committed log names the retry that works: `to retry T9, pass --task T9-r2`",
                  "to retry T9, pass --task T9-r2)" in named(), named())
            (rt / "T9-r2.chk.log").write_text("x\n", encoding="utf-8")
            (rt / "T9-r3.chk.log").write_text("x\n", encoding="utf-8")
            check("... the first N from 2 whose logs do not exist: r2 and r3 taken, `T9-r4`",
                  "to retry T9, pass --task T9-r4)" in named() and retry_id("T9", [rlog]) == "T9-r4" and retry_id(None, [rlog]) is None,
                  named())
            try:
                run_scopes({"scopes": {"a": clean["a"]}, **base_top}, ["a"], tmp, "T9", 1, tracked_fn=lambda r, ps: list(ps))
                check("a run's refusal names the retry, end to end", False, "it ran")
            except Refused as exc:
                check("a run's refusal names the retry, end to end", "to retry T9, pass --task T9-r2)" in str(exc), str(exc))
            plant_("`retry_hint_off`: the retry id never computed - red, the refusal names no retry",
                   "to retry T9, pass --task T9-r4)" not in swap_("retry_id", lambda task, paths: None, named))

            pr3 = tmp / "below"
            for sub_, tid in (("milestones/m1", "M1-T3"), ("notebooks/lucid/milestones/m0", "M0-T1"),
                              ("a/b/milestones/m2", "M2-T2"), (".hid/milestones/m5", "M5-T5")):
                (pr3 / sub_).mkdir(parents=True)
                (pr3 / sub_ / f"{sub_.rsplit('/', 1)[1]}_implementation_plan.md").write_text(
                    f"# fixture\n\n## {tid} · A tool · **BUILD** · (FIRST)\n- Status: TODO\n- Deliver: tools/pb/x.py\n", encoding="utf-8")

            def below():
                return [(find_block(pr3, t) or {}).get("plan") for t in ("M1-T3", "M0-T1", "M2-T2", "M5-T5")]
            check("find_block finds a plan below the root: the root's `milestones/`, one folder and two folders down; a hidden "
                  "folder's plan is no project's",
                  below() == ["milestones/m1/m1_implementation_plan.md", "notebooks/lucid/milestones/m0/m0_implementation_plan.md",
                              "a/b/milestones/m2/m2_implementation_plan.md", None], below())
            fl = loop_flags(find_block(pr3, "M0-T1"), [], {}, gman, "tools/pb/verify.json", "M0-T1", "HEAD")
            check("... and a claim there reads its flags, not `is no block of a plan`", not any("is no block" in x for x in fl), fl)
            plant_("`plan_below_root_blind`: the root's `milestones/` alone - red, the plan one folder down is no block",
                   swap_("PLAN_GLOBS", PLAN_GLOBS[:1], below)[1] is None)

            anr = tmp / "anchorcall"
            (anr / "src").mkdir(parents=True)
            for p_, b_ in (("src/a.py", b"A"), ("src/b.py", b"B"), ("loose.bin", b"L")):
                (anr / p_).write_bytes(b_)
            anm = {"scopes": {"s1": {"cmd": py, "paths": ["src/*.py"]}}, "logs_dir": "logs", "anchor": "anchor.json",
                   "vars": {"emit": ["emit.py"]}, "skip_classes": []}
            anmf, anp = tmp / "anchorcall.json", anr / "anchor.json"
            anmf.write_text(json.dumps(anm), encoding="utf-8")
            anchor_advance(anm, anr, {"s1"}, set(), {"src/a.py": sha1_of(anr, "src/a.py")}, arec, anp, ["src/a.py"])

            def anchor_call(*extra):
                out_ = io.StringIO()
                with contextlib.redirect_stdout(out_):
                    rc_ = main(["--manifest", str(anmf), "--root", str(anr), "--no-progress", "anchor", "--task", "T9"] + list(extra))
                return rc_, out_.getvalue()

            def anchor_read_only():
                """the anchor call on a tree with one path never checked and one unclassified -> (ok, what)"""
                before_ = anp.read_bytes()
                rc_, out_ = anchor_call()
                bad = []
                if rc_ != 1 or "=== NO-GO:" not in out_:
                    bad.append(f"rc {rc_}")
                if "NEVER CHECKED  src/b.py" not in out_ or "UNCLASSIFIED   loose.bin" not in out_ or "src/a.py  (" in out_:
                    bad.append("the paths named wrong")
                if anp.read_bytes() != before_:
                    bad.append("the anchor file changed")
                if (anr / "logs").exists():
                    bad.append("a logs folder opened - something ran")
                return not bad, "; ".join(bad) + " | " + out_[-300:]
            ok, why = anchor_read_only()
            check("`anchor`: NO-GO naming the never-checked path and the unclassified one alone, the anchor file byte for byte "
                  "what it was, no logs folder opened - nothing ran", ok, why)

            def moving_read(path):
                data = real_anchor_read(path)
                anchor_write(path, dict(data, paths={}))              # a read that advances (here: empties) what it reads
                return data
            plant_("an `anchor` call that moves the anchor it reads - red, the file's bytes change",
                   not swap_("anchor_read", moving_read, anchor_read_only)[0])
            rc_, out_ = anchor_call("--all")
            check("`anchor` takes no scope and no run flag: a wrong call prints the right one", rc_ == 1 and "the calls:" in out_, out_[-200:])
            anp.unlink()
            rc_, out_ = anchor_call()
            check("`anchor` with no anchor file: every covered path never checked, NO-GO, and no file written",
                  rc_ == 1 and "NEVER CHECKED  src/a.py" in out_ and not anp.exists(), out_[-300:])
            (anr / "loose.bin").unlink()
            anchor_advance(anm, anr, {"s1"}, set(), {p_: sha1_of(anr, p_) for p_ in ("src/a.py", "src/b.py")}, arec, anp,
                           ["src/a.py", "src/b.py"])
            rc_, out_ = anchor_call()
            check("`anchor` on a tree every path of which is checked: GO, exit 0", rc_ == 0 and out_.rstrip().endswith("=== GO ==="), out_[-300:])

            dr = tmp / "dirty"
            dr.mkdir()
            (dr / "emit.py").write_text(EMIT, encoding="utf-8")
            (dr / "a.txt").write_text("v1\n", encoding="utf-8")
            gitc = lambda *a: subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@t", "-c", "commit.gpgsign=false"]  # noqa: E731
                                             + list(a), cwd=str(dr), check=True, capture_output=True)
            subprocess.run(["git", "init", "-q"], cwd=str(dr), check=True, capture_output=True)
            gitc("add", "emit.py", "a.txt")
            gitc("commit", "-q", "-m", "fixture")
            drm = {"logs_dir": "logs", "vars": {"emit": ["emit.py"]}, "anchor": "anchor.json", "scopes": {"a": clean["a"]}}
            drmf = tmp / "dirty.json"
            drmf.write_text(json.dumps(drm), encoding="utf-8")

            def dirty_run(*args):
                out_ = io.StringIO()
                with contextlib.redirect_stdout(out_):
                    rc_ = main(["--manifest", str(drmf), "--root", str(dr), "--no-progress", "--task", "T9"] + list(args))
                return rc_, out_.getvalue()
            rc_, out_ = dirty_run("--all")
            check("a complete loop on a committed tree: `uncommitted: 0 paths`, the loop's own logs and anchor left out",
                  rc_ == 0 and "uncommitted: 0 paths - the tree is committed" in out_, out_[-400:])
            (dr / "a.txt").write_text("v2 edited\n", encoding="utf-8")
            (dr / "new").mkdir()
            (dr / "new" / "b.txt").write_text("b\n", encoding="utf-8")
            (dr / "new" / "c.txt").write_text("c\n", encoding="utf-8")

            def dirty_line():
                rc2_, out2_ = dirty_run("--all", "--force")
                return rc2_ == 0 and "uncommitted: 3 path(s) not committed (1 changed, 2 untracked)" in out2_, out2_[-400:]
            ok, why = dirty_line()
            check("a complete loop on a dirty tree: one line counting the paths - one changed, two untracked (each file of a new "
                  "folder), nothing written, the verdict GO", ok, why)
            rc_, out_ = dirty_run("a", "--claim")
            check("a claim prints the line as well", rc_ == 0 and "uncommitted: 3 path(s)" in out_, out_[-400:])
            rc_, out_ = dirty_run("a")
            check("a plain scope run prints none: only a claim and a complete loop do", rc_ == 0 and "uncommitted:" not in out_, out_[-300:])
            plant_("a dirty tree with no line - red, the loop says nothing of what is uncommitted",
                   not swap_("uncommitted_line", lambda root, man=None, git=git_out: None, dirty_line)[0])
            nr_rc, nr_out = run_({"a": clean["a"]}, "--all")
            check("a root with no repository: no uncommitted line, no error, GO",
                  nr_rc == 0 and "uncommitted" not in nr_out and "FAILED" not in nr_out and uncommitted_line(tmp) is None, nr_out[-300:])

            # -- I · report ------------------------------------------------------------------------------
            rlogs = tmp / "rep" / "logs"
            rlogs.mkdir(parents=True)
            rman = {"scopes": {"a": {}}, "logs_dir": "logs"}
            rows_ = [("T1", "all", "GO", "t1", "BOXA", 10), ("T1", "all", "GO", "t1", "BOXA", 12),
                     ("T2", "scope", "NO-GO", "t2", "BOXA", 1), ("T2", "changed", "GO", "t3", "BOXB", 90),
                     ("T2", "all", "GO", "t3", "BOXB", 95), ("T3", "changed", "GO", "t4", "BOXA", 2),
                     ("T4", "case", "GO", "t5", "BOXA", 1), ("T4", "case", "GO", "t5", "BOXA", 1)]
            (rlogs / "loop_times.jsonl").write_text("".join(json.dumps(
                {"ts": f"2999-01-0{i + 1}T00:00:00", "task": t, "mode": m, "verdict": v, "tree": tr, "box": b, "seconds": s,
                 "load": 0.0, "cpus": 8, "scopes": {"a": {"passed": 1, "failed": 0, "skipped": 0, "seconds": s}}}) + "\n"
                for i, (t, m, v, tr, b, s) in enumerate(rows_)), encoding="utf-8")
            rep = cmd_report(rman, tmp / "rep", budget=50)
            check("report: first-try passes per task (T2's scoped red before its claim no miss, M1-D21), medians per box, "
                  "loops per task",
                  rep["data"]["first_try"] == 4 and rep["data"]["tasks"] == 4 and "BOXA 11.00 s" in rep["counts"]
                  and "BOXB 95.00 s" in rep["counts"] and "loops per task 1.67" in rep["counts"], rep["counts"])
            plant_("report: a second GO loop of one kind on one tree is redundant; two case runs are no loop",
                   rep["data"]["redundant"] == 1, rep["lines"])
            plant_("report: the TR line only over --budget, on its box", rep["data"]["tr"] == ["BOXB"]
                   and cmd_report(rman, tmp / "rep", budget=500)["data"]["tr"] == [] and "TR" not in cmd_report(rman, tmp / "rep")["counts"])
            plant_("report --since a later date: NO-GO, no record", bool(cmd_report(rman, tmp / "rep", since="3000-01-01")["nogo"]))
            with open(rlogs / "loop_times.jsonl", "a", encoding="utf-8") as fh:
                fh.write("{not json\n")
            rep = cmd_report(rman, tmp / "rep")
            plant_("report: a line that is not JSON is foreign - counted, the rest read, never NO-GO on its own",
                   not rep["nogo"] and rep["data"]["foreign"] == 1 and " 1 foreign " in rep["counts"]
                   and rep["data"]["tasks"] == 4, rep["counts"])
            own = {"ts": "2999-02-01T00:00:00", "task": "T1", "mode": "all", "verdict": "GO", "tree": "t1", "box": "BOXA",
                   "seconds": 5, "load": 0.0, "cpus": 8, "scopes": {"a": {"passed": 1, "failed": 0, "skipped": 0, "seconds": 5}}}
            fman = {"scopes": {"a": {}}, "logs_dir": "logs", "budget": {"cases_scope": "plan_index", "boxes": {
                "BOXA": {"base_s": 5.0, "at_cases": 1, "per_case_s": 0.1, "load_k": 0.0, "band_pct": 50}}}}   # every reader runs
            for name, other in (("a list of scope names (one fleet runner's)",
                                 {"scopes": ["plan_lint_m7"], "per_scope": [{"scope": "plan_lint_m7", "seconds": 0.0}]}),
                                ("a list of scope objects (five fleet runners')",
                                 {"scopes": [{"name": "b", "seconds": 3.0}, {"name": "c", "seconds": 1.0}]})):
                (rlogs / "loop_times.jsonl").write_text(json.dumps(own) + "\n" + json.dumps(dict(own, task="T2", **other))
                                                        + "\n", encoding="utf-8")
                rep = cmd_report(fman, tmp / "rep")
                plant_(f"report: `scopes` as {name} is foreign - counted, never read, no traceback",
                       not rep["nogo"] and rep["data"]["foreign"] == 1 and rep["data"]["tasks"] == 1, rep["counts"])
            (rlogs / "loop_times.jsonl").write_text(json.dumps(own) + "\n" + json.dumps(dict(
                own, task="T2", seconds=7, scopes={"plan_index": [1.32, "GO"], "x": "1.2 seconds"})) + "\n", encoding="utf-8")
            rep = cmd_report(fman, tmp / "rep")
            plant_("report: `scopes` as a mapping of lists (two fleet runners') is read as a record, its entries are not - "
                   "no traceback", not rep["nogo"] and rep["data"]["foreign"] == 0 and rep["data"]["tasks"] == 2
                   and "BOXA 6.00 s" in rep["counts"], rep["counts"])
            (rlogs / "loop_times.jsonl").write_text(json.dumps(dict(own, load={"start": [0.2, 0.1], "end": [0.2, 0.1]}))
                                                    + "\n", encoding="utf-8")
            rep = cmd_report(fman, tmp / "rep")
            plant_("report: an optional field in another shape (one fleet runner's `load` as an object) reads as absent - "
                   "the record read, its budget line NO LOAD SAMPLE, no traceback", not rep["nogo"]
                   and rep["data"]["foreign"] == 0 and any("NO LOAD SAMPLE" in ln for ln in rep["lines"]), rep["lines"][-3:])
            (rlogs / "loop_times.jsonl").write_text(json.dumps(dict(own, scopes=["a"])) + "\n", encoding="utf-8")
            rep = cmd_report(rman, tmp / "rep")
            plant_("report: every line foreign - NO-GO naming the count, no traceback", "1 foreign line(s)" in (rep["nogo"] or ""),
                   rep["nogo"])
            # the loop's own seconds (M0-T63): counted once in the median and the TR line, a record without them named
            (rlogs / "loop_times.jsonl").write_text("".join(json.dumps(dict(own, box="BOXC", ts=ts, **more)) + "\n" for ts, more in (
                ("2999-03-01T00:00:00", {"seconds": 10}),
                ("2999-03-02T00:00:00", {"seconds": 10, "loop_seconds": 5}),
                ("2999-03-03T00:00:00", {"seconds": 10, "loop_seconds": 5}))), encoding="utf-8")
            rep = cmd_report(rman, tmp / "rep", budget=12)
            check("report: the median counts the scopes and the loop, each second once (10 + 5, never 20)",
                  "BOXC 15.00 s" in rep["counts"], rep["counts"])
            check("report: a complete loop without the field read as 0 and named",
                  any(ln == "loop seconds unknown before 2999-03-02 - 1 complete loop(s) read as 0" for ln in rep["lines"]),
                  rep["lines"][-4:])
            check("report: the TR line fires on the loop's seconds too", rep["data"]["tr"] == ["BOXC"], rep["lines"][-4:])
            real_total = loop_total
            globals()["loop_total"] = lambda r: float(r.get("seconds", 0))
            try:
                blind = cmd_report(rman, tmp / "rep", budget=12)["data"]["tr"]
            finally:
                globals()["loop_total"] = real_total
            plant_("report's TR line blind to `loop_seconds`: red - a 15 s loop under a 12 s budget fires", blind != ["BOXC"], blind)
            (rlogs / "loop_times.jsonl").write_text(json.dumps(dict(own, loop_seconds="5 s", touched=["a.py"], base=3)) + "\n",
                                                    encoding="utf-8")
            rep = cmd_report(rman, tmp / "rep")
            check("report: the loop's fields in another shape read as absent, the record read",
                  not rep["nogo"] and rep["data"]["foreign"] == 0 and "BOXA 5.00 s" in rep["counts"], rep["counts"])
            tw = lambda t, m, ts, touched=None: dict(own, task=t, mode=m, ts=f"2999-04-0{ts}T00:00:00",  # noqa: E731
                                                       **({"touched": touched, "base": f"{t}'s start"} if touched else {}))
            (rlogs / "loop_times.jsonl").write_text("".join(json.dumps(r) + "\n" for r in (
                tw("T1", "all", 1, {"added": ["a.py", "keep.py"], "modified": [], "deleted": []}),
                tw("T2", "changed", 2, {"added": [], "modified": ["a.py", "b/c.md"], "deleted": []}),
                tw("T1", "all", 3, {"added": [], "modified": ["keep.py", "x.py"], "deleted": []}),
                tw("T3", "all", 4),
                tw("T5", "all", 5, {"added": [], "modified": [], "deleted": ["a.py"]}),
                tw("T4", "scope", 6, {"added": ["a.py"], "modified": [], "deleted": []}))) + "{not json\n", encoding="utf-8")
            tch = cmd_touched(rman, tmp / "rep")
            check("touched: per task its last claim's files, newest first; a scoped run is no claim",
                  not tch["nogo"] and list(tch["data"]["tasks"]) == ["T5", "T1", "T2"]
                  and tch["data"]["tasks"]["T1"]["modified"] == ["keep.py", "x.py"] and tch["data"]["tasks"]["T1"]["added"] == []
                  and "1 without (before the field) · 1 foreign" in tch["counts"], (tch["counts"], tch["lines"]))
            tch = cmd_touched(rman, tmp / "rep", pattern="a.py")
            check("touched --path: every task whose last claim touched it, newest first",
                  tch["data"]["paths"] == {"a.py": ["T5 (deleted, 2999-04-05T00:00:00)", "T2 (modified, 2999-04-02T00:00:00)"]}
                  and tch["lines"] == ["a.py: T5 (deleted, 2999-04-05T00:00:00) · T2 (modified, 2999-04-02T00:00:00)"], tch["lines"])
            tch = cmd_touched(rman, tmp / "rep", pattern="b/*.md", task="T2")
            check("touched --task --path: the one task, the matching paths", not tch["nogo"]
                  and tch["data"]["paths"] == {"b/c.md": ["T2 (modified, 2999-04-02T00:00:00)"]}, tch["data"]["paths"])
            for name, kw, want in (("a task whose claims carry no list", {"task": "T3"}, "no claim record of T3"),
                                   ("a glob nothing matches", {"pattern": "*.rs"}, "matching `*.rs`")):
                check(f"touched: {name} - NO-GO, named", want in (cmd_touched(rman, tmp / "rep", **kw)["nogo"] or ""))
            (rlogs / "loop_times.jsonl").write_text(json.dumps(tw("T3", "all", 4)) + "\n", encoding="utf-8")
            check("touched: no record names its files - NO-GO", "no claim record names" in (cmd_touched(rman, tmp / "rep")["nogo"] or ""))
            bman2 = {"scopes": {"s": {}}, "budget": {"cases_scope": "s", "boxes": {
                "B": {"base_s": 100.0, "at_cases": 400, "per_case_s": 0.5, "load_k": 0.01, "band_pct": 10, "cpus": 8}}}}

            def bl(secs, cases, load, scopes=1):
                return {"task": f"t{secs}", "seconds": secs, "load": load, "cpus": 8, "verdict": "GO",
                        "scopes": {n: {"passed": cases if n == "s" else 0, "failed": 0, "seconds": secs} for n in ("s", "x")[:scopes]}}
            for name, rows, want in (("fits a loop on the line", [bl(104.0, 400, 4.0)], "+0.0%"),
                                     ("flags over band", [bl(150.0, 400, 4.0)], "OVER BAND"),
                                     ("prices the per-case term", [bl(110.0, 420, 0.0)], "110.0   110.0   +0.0%"),
                                     ("refuses an oversubscribed box", [bl(400.0, 400, 50.0)], "OUT OF RANGE"),
                                     ("names a missing load sample", [bl(999.0, 420, None)], "NO LOAD SAMPLE"),
                                     ("skips a different scope set", [bl(999.0, 400, 4.0, scopes=2)], "SCOPE SET DIFFERS")):
                check(f"budget {name}", want in "\n".join(budget_lines(bman2, "B", rows)[2:-1]))
            check("budget: inside the band is not flagged", "OVER BAND" not in "\n".join(budget_lines(bman2, "B", [bl(112.0, 400, 4.0)])))
            check("budget: an unmeasured box says so", "no budget measured" in budget_lines(bman2, "OTHER", [bl(1.0, 1, 1.0)])[0])
            check("budget: the normalised seconds beside the raw (104 s at load 4 of 8, k 0.08: 100.0)",
                  "   104.0   100.0   100.0   +0.0%" in "\n".join(budget_lines(bman2, "B", [bl(104.0, 400, 4.0)])))
            # the loop the budget grades (census L-44, L-93, L-149): by name, the manifest's smoke counted, its verdict GO
            sman = dict(bman2, smoke="run-smoke")
            sent = lambda n, v="GO": {"passed": 400 if n == "s" else 1, "failed": 0, "seconds": 104.0, "verdict": v}  # noqa: E731

            def sl(**more):                                   # a GO loop of `s`, 104 s at load 4 of 8: +0.0 % on the line
                return dict(bl(104.0, 400, 4.0), **more)

            def body(man_, r):
                return "\n".join(budget_lines(man_, "B", [r])[2:-1])
            smoked = sl(scopes={"s": sent("s"), "smoke": sent("smoke")})
            check("budget: a loop of every scope plus the manifest's smoke is graded (+0.0 %)",
                  "+0.0%" in body(sman, smoked) and "SCOPE SET DIFFERS" not in body(sman, smoked)
                  and "not graded" not in body(sman, smoked), body(sman, smoked))
            by_count = lambda rec, man_: (([], []) if len(rec.get("scopes") or {}) == len(man_.get("scopes") or {})  # noqa: E731
                                          else (["by count"], []))
            plant_("verify_budget_counts_smoke: the scope set read by its entry count - red, every loop with its smoke "
                   "reads SCOPE SET DIFFERS", "SCOPE SET DIFFERS" in swap_("scope_set", by_count, lambda: body(sman, smoked)))
            for name, man_, r, want in (
                    ("the manifest's smoke absent from the loop", sman, sl(), "SCOPE SET DIFFERS (1 of 2 by name · missing smoke)"),
                    ("the smoke NOT RUN", sman, sl(scopes={"s": sent("s"), "smoke": {"verdict": "NOT RUN", "reason": "bad"}}),
                     "missing smoke"),
                    ("a set of the manifest's size under another name", bman2, sl(scopes={"y": sent("y")}),
                     "SCOPE SET DIFFERS (0 of 1 by name · missing s · other y)"),
                    ("a scope read, not run - in the set, never graded", bman2,
                     sl(scopes={}, not_rerun={"s": "2999-01-01 by T0"}), "READ, NOT RUN (1: s): not graded"),
                    ("a NO-GO loop - its seconds shown, never graded", bman2, sl(verdict="NO-GO"), "NO-GO: not graded")):
                check(f"budget: {name}", want in body(man_, r) and "104.0" in body(man_, r)   # the row kept, its seconds shown
                      and "OVER BAND" not in body(man_, r), body(man_, r))
            plant_("budget_grades_nogo_loop: the loop's own verdict unread - red, a NO-GO loop graded",
                   "not graded" not in swap_("not_graded", lambda r: None, lambda: body(bman2, sl(verdict="NO-GO"))))
            # a test-time pass's own re-runs (N-18): `kind: measure`, never a redundant loop; a row with no kind as before
            two = [dict(own, ts="2999-06-01T00:00:00"), dict(own, ts="2999-06-02T00:00:00", kind="measure")]
            (rlogs / "loop_times.jsonl").write_text("".join(json.dumps(r) + "\n" for r in two), encoding="utf-8")
            rep = cmd_report(rman, tmp / "rep")
            check("report: a GO loop recorded `kind: measure` on the tree of a GO loop - no repeat, counted `measure 1`",
                  rep["data"]["redundant"] == 0 and rep["data"]["measure"] == 1 and " · measure 1" in rep["counts"]
                  and any(ln.startswith("measure: 1 run(s), 5.00 s") for ln in rep["lines"]), (rep["counts"], rep["lines"]))
            blind_kind = lambda p, r: bool(p and p.get("verdict") == r.get("verdict") == "GO" and r.get("tree")  # noqa: E731
                                           and p.get("tree") == r.get("tree"))
            plant_("a `kind: measure` row counted as a repeat - red, the measuring loop reads redundant",
                   swap_("is_repeat", blind_kind, lambda: cmd_report(rman, tmp / "rep"))["data"]["redundant"] == 1)
            for name, kind in (("no `kind` (a row before the field)", None), ("a `kind` in another shape", 5)):
                (rlogs / "loop_times.jsonl").write_text("".join(json.dumps({k: v for k, v in dict(r, kind=kind).items()
                                                                            if v is not None}) + "\n" for r in two),
                                                        encoding="utf-8")
                rep = cmd_report(rman, tmp / "rep")
                check(f"report: {name} reads as before - the second GO loop on one tree is redundant, no measure",
                      not rep["nogo"] and rep["data"]["redundant"] == 1 and rep["data"]["measure"] == 0
                      and rep["data"]["foreign"] == 0, rep["counts"])

            # -- I2 · report at an idle box (M0-T64d): the median beside the raw, the TR line on the normalised only
            def idle_rep(loops, budget):              # loops: (seconds, load); box BOXN, 8 CPUs, the default k
                (rlogs / "loop_times.jsonl").write_text("".join(json.dumps(dict(
                    own, box="BOXN", ts=f"2999-05-{i + 1:02d}T00:00:00", seconds=s, load=ld,
                    scopes={"a": {"passed": 1, "failed": 0, "skipped": 0, "seconds": s}})) + "\n"
                    for i, (s, ld) in enumerate(loops)), encoding="utf-8")
                return cmd_report(rman, tmp / "rep", budget=budget)
            busy = [(10.0, 8.0)] * 3                  # 10 s at load 8 of 8 CPUs: 10 / 1.15 = 8.70 s at an idle box
            rep = idle_rep(busy, 9.5)
            check("report: the complete loop's median raw and at an idle box, per box; the slowest scopes both ways",
                  "BOXN 10.00 s (8.70 s idle)" in rep["counts"] and any("a 10.00 s (8.70 s idle)" in ln for ln in rep["lines"])
                  and any(ln.startswith("BOXN: at an idle box") and "k 0.15 (default" in ln for ln in rep["lines"]),
                  (rep["counts"], rep["lines"]))
            check("report: a loop over the budget raw, under it at an idle box - no TR", rep["data"]["tr"] == [], rep["lines"])
            raw_tr = swap_("norm_factor", lambda r, man, box=None: 1.0, lambda: idle_rep(busy, 9.5))["data"]["tr"]
            plant_("the TR line reading the raw seconds: red - a loaded 10 s loop fires a 9.5 s budget", raw_tr == ["BOXN"], raw_tr)

            def against(rep_, budget):               # N-17: each complete loop on a line of its own, against the budget
                return [ln for ln in rep_["lines"] if ln.startswith("BOXN: T1 ") and " s raw · " in ln
                        and f" s idle · budget {budget:g} s - " in ln]
            check("report --budget: each complete loop printed against it, raw and normalised, its verdict on the "
                  "normalised (10 s at load 8 of 8: 8.70 s idle, under 9.5 s); the median line too",
                  len(against(rep, 9.5)) == 3 and all(ln.endswith("10.00 s raw · 8.70 s idle · budget 9.5 s - under")
                                                      for ln in against(rep, 9.5))
                  and any("against the --budget 9.5 s: raw OVER, idle under" in ln for ln in rep["lines"]), rep["lines"])
            plant_("a run printed with no budget beside it - red, the loops' lines miss the budget",
                   len(against(swap_("run_line", lambda box, r, f, man, b: f"{box}: {r.get('task')} · {loop_total(r):.2f} s raw",
                                     lambda: idle_rep(busy, 9.5)), 9.5)) != 3)
            check("report with no --budget: no loop is printed against one", not any(
                " · budget " in ln for ln in idle_rep(busy, None)["lines"]))
            rep_o = idle_rep([(9.0, 0.0), (40.0, 20.0)], 9.5)
            check("report --budget: a loop the TR line does not count says why on its line",
                  any(ln.endswith("budget 9.5 s - not counted: load 20.0 > 8 cpus") for ln in rep_o["lines"])
                  and any(ln.endswith("9.00 s raw · 9.00 s idle · budget 9.5 s - under") for ln in rep_o["lines"]), rep_o["lines"])
            rep = idle_rep([(9.0, 0.0), (12.0, 0.0), (12.0, 0.0)], 9.5)
            check("report: a tree that got slower at load 0 still fires the TR line - no load to hide behind",
                  rep["data"]["tr"] == ["BOXN"] and any(ln.startswith("TR: the last 3 counted") for ln in rep["lines"]),
                  rep["lines"])
            rep = idle_rep([(9.0, 0.0)] * 3 + [(20.0, 0.0)] * 2, 15)
            check(f"report: the TR line reads the last {TR_LOOPS} counted loops - two slow loops after three fast fire it",
                  rep["data"]["tr"] == ["BOXN"] and "BOXN 9.00 s (9.00 s idle)" in rep["counts"], (rep["counts"], rep["lines"]))
            over = [(9.0, 0.0), (40.0, 20.0), (40.0, 20.0)]           # load 20 on 8 CPUs: the queue, not the tree
            rep = idle_rep(over, 9.5)
            check("report: an oversubscribed loop is out of range - named, never counted, no TR",
                  rep["data"]["tr"] == [] and any("out of range 2 (load > cpus" in ln for ln in rep["lines"]), rep["lines"])
            oor_tr = swap_("counted", lambda r, f, man, box=None: f is not None, lambda: idle_rep(over, 9.5))["data"]["tr"]
            plant_("an oversubscribed loop counted: red - it fires the TR line", oor_tr == ["BOXN"], oor_tr)
            rep = idle_rep([(50.0, None)] * 2, 9.5)
            check("report: a box with no load sample is named - the TR line cannot read it, never the raw in its place",
                  rep["data"]["tr"] == [] and "BOXN 50.00 s (idle n/a)" in rep["counts"]
                  and any("TR: BOXN - no complete loop with a load sample" in ln for ln in rep["lines"]), rep["lines"])
            (rlogs / "loop_times.jsonl").write_text(json.dumps(dict(own, box="BOXN", seconds=10.0, load=8.0, seconds_norm=5.0))
                                                    + "\n" + json.dumps(dict(own, box="BOXN", seconds=10.0, load=8.0,
                                                                             seconds_norm=None)) + "\n", encoding="utf-8")
            rep = cmd_report(rman, tmp / "rep", budget=9.5)
            check("report: a record's own `seconds_norm` is read; a null one is not counted",
                  "BOXN 10.00 s (5.00 s idle)" in rep["counts"] and rep["data"]["tr"] == [], rep["counts"])

            # -- I3 · the two numbers v13 steers by (M1-D21): first-try on the claim run, a loop that read passes uncounted
            def d21_rep(rows_, budget=None):
                (rlogs / "loop_times.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rows_), encoding="utf-8")
                return cmd_report(rman, tmp / "rep", budget=budget)
            cr = lambda t, m, v, i: dict(own, task=t, mode=m, verdict=v, tree=f"c{i}", ts=f"2999-08-{i:02d}T00:00:00")  # noqa: E731
            tries = [cr("T1", "scope", "NO-GO", 1), cr("T1", "scope", "GO", 2), cr("T1", "claim", "GO", 3),
                     cr("T2", "scope", "GO", 4), cr("T2", "claim", "NO-GO", 5), cr("T2", "claim", "GO", 6),
                     cr("T3", "scope", "NO-GO", 7), cr("T3", "changed", "GO", 8)]
            rep = d21_rep(tries)
            check("report: first-try reads each task's claim run - a scope red then green then `--claim` GO is a try, a first "
                  "`--claim` NO-GO a miss, a task with no `claim` record its first `changed` (2/3)",
                  rep["data"]["first_try"] == 2 and rep["data"]["tasks"] == 3
                  and any(ln.startswith("T1: ") and ln.endswith(" · claim GO (claim)") for ln in rep["lines"])
                  and any(ln.startswith("T2: ") and ln.endswith(" · claim NO-GO (claim)") for ln in rep["lines"])
                  and any(ln.startswith("T3: ") and ln.endswith(" · claim GO (changed)") for ln in rep["lines"]),
                  (rep["counts"], rep["lines"]))
            plant_("report's first-try from a task's first record of any mode - red, T1's scoped red read as its claim",
                   swap_("claim_run", lambda rs: rs[0] if rs else None, lambda: d21_rep(tries))["data"]["first_try"] != 2)
            forced = lambda i: dict(own, box="BOXR", task="V1", tree="r1", ts=f"2999-09-{i:02d}T00:00:00",  # noqa: E731
                                    seconds=2.2, load=0.0, scopes={"a": {"passed": 1, "failed": 0, "skipped": 0, "seconds": 2.2}})
            readl = lambda i: dict(forced(i), seconds=0.01, scopes={},  # noqa: E731
                                   not_rerun={"a": "2999-09-01T00:00:00 by V1"})
            three = [forced(i) for i in (1, 2, 3)]
            rep0 = d21_rep(three, budget=1)
            mixed = three + [readl(i) for i in (4, 5, 6)]
            rep = d21_rep(mixed, budget=1)
            bl_r = [ln for ln in rep["lines"] if ln.startswith("BOXR: V1 ") and " budget 1 s - " in ln]
            check("report: three forced loops over the budget fire the TR line; three loops that read passes after them "
                  "leave it firing, out of the median, each printed `not counted: read 1 of 1 scopes`; the forced loops "
                  "counted, graded OVER",
                  rep0["data"]["tr"] == ["BOXR"] and rep["data"]["tr"] == ["BOXR"]
                  and "BOXR 2.20 s (2.20 s idle)" in rep["counts"] and "read loops 3 (not counted)" in rep["counts"]
                  and len(bl_r) == 6 and sum(ln.endswith("budget 1 s - OVER") for ln in bl_r) == 3
                  and sum(ln.endswith("budget 1 s - not counted: read 1 of 1 scopes") for ln in bl_r) == 3
                  and any(ln.startswith("TR: the last 3 counted complete loop(s) on BOXR take 2.20 s") for ln in rep["lines"]),
                  (rep["counts"], rep["lines"]))
            check("report: a loop that read passes is never a redundant loop - the three forced loops' two repeats only",
                  rep0["data"]["redundant"] == 2 and rep["data"]["redundant"] == 2, (rep0["counts"], rep["counts"]))
            part = dict(forced(7), scopes={"a": {"passed": 1, "failed": 0, "skipped": 0, "seconds": 1.0,
                                                 "reused": {"c1": "2999-09-01T00:00:00 by V1"}},
                                           "b": {"passed": 1, "failed": 0, "skipped": 0, "seconds": 1.0}})
            check("read_of: a known red and a scope with some cases read count as read, of the scopes that stood (one of "
                  "twelve as much as twelve)",
                  read_of(dict(forced(8), still_failing={"b": "x"})) == (["b"], 2) and read_of(part) == (["a"], 2)
                  and read_of(forced(9)) == ([], 1))
            plant_("a read loop in the median and the TR line - red, three reads at 0.01 s pull the median under the budget",
                   swap_("read_of", lambda r: ([], 1), lambda: d21_rep(mixed, budget=1))["data"]["tr"] != ["BOXR"])
            blind_read = lambda p, r: bool(p and r.get("kind") != "measure" and p.get("verdict") == r.get("verdict") == "GO"  # noqa: E731
                                           and r.get("tree") and p.get("tree") == r.get("tree"))
            plant_("a read loop counted redundant - red, the three reads on the forced loops' tree read as repeats",
                   swap_("is_repeat", blind_read, lambda: d21_rep(mixed, budget=1))["data"]["redundant"] != 2)

            # -- J · the load sample -----------------------------------------------------------------------
            stubbed = sample_load
            globals()["sample_load"] = real_sampler               # the real sampler put back, for every check from here on
            check("the real sampler is back: this box's own reading or its reason, never the stub",
                  sample_load is real_sampler and sample_load() != stub_load and sample_load is not stubbed)
            class NoLoadAvg:
                name = "nt"
            posix = type("P", (), {"getloadavg": staticmethod(lambda: (1.5, 0.9, 0.8))})
            broken = type("P", (), {"getloadavg": staticmethod(lambda: (_ for _ in ()).throw(OSError("unsupported")))})
            check("load: a POSIX box", sample_load(osmod=posix) == (1.5, "getloadavg1"))
            check("load: this box records something, or why not", (lambda g: (g[0] is None) == g[1].startswith("none: "))(sample_load()))
            check("load: a Windows box", sample_load(osmod=NoLoadAvg, win32=lambda: 4.25) == (4.25, f"GetSystemTimes/{WIN32_LOAD_WINDOW_S:g}s x ncpu"))
            check("load: a denied counter names why", (lambda g: g[0] is None and "denied" in g[1])(
                sample_load(osmod=NoLoadAvg, win32=lambda: (_ for _ in ()).throw(OSError(5, "access is denied")))))
            check("load: no sampler names why", sample_load(osmod=NoLoadAvg, win32=None)[1].startswith("none: no sampler"))
            check("load: a failing getloadavg names why", "unsupported" in sample_load(osmod=broken)[1])
            check("busy_cpus: the arithmetic", (busy_cpus(0, 100, 25, 200, 8), busy_cpus(0, 100, 100, 200, 4)) == (6.0, 0.0))
            try:
                busy_cpus(0, 100, 0, 100, 8)
                check("busy_cpus refuses a stopped clock", False)
            except OSError as exc:
                check("busy_cpus refuses a stopped clock", "did not advance" in str(exc))

            # -- L · the two tiers (M1-T55, DEC-1, N-14): a regular task's smoke claim, the phase-closing V's complete loop
            tr_ = tmp / "tiers"
            tr_.mkdir()
            (tr_ / "emit.py").write_text(EMIT, encoding="utf-8")
            (tr_ / "plant.py").write_text("import sys\nopen(sys.argv[1], 'w').write('BUG')\n", encoding="utf-8")
            (tr_ / "noop.py").write_text("pass\n", encoding="utf-8")          # a plant that plants nothing: GREEN
            tr_man = {"logs_dir": "logs", "anchor": "anchor.json", "vars": {"emit": ["emit.py"]},
                      "skip_classes": [{"match": ["emit.py", "plant.py", "noop.py", "verify.json"], "reason": "fixture"}],
                      "scopes": {n: {"cmd": f"{py} check {n}.py", "paths": [f"{n}.py", f"{n}.txt"],  # .txt: no command names it
                                     "plants": [{"id": "p", "patch": f"{{python}} -S plant.py {n}.py", "targets": [f"{n}.py"]}]}
                                 for n in ("sa", "sb", "sc")}}
            for n in ("sa", "sb", "sc"):
                (tr_ / f"{n}.py").write_text("ok\n", encoding="utf-8")
                (tr_ / f"{n}.txt").write_text("data\n", encoding="utf-8")
            tr_mf = tr_ / "verify.json"
            tr_mf.write_text(json.dumps(tr_man), encoding="utf-8")

            def tcli(*args):
                out = io.StringIO()
                with contextlib.redirect_stdout(out):
                    rc = main(["--manifest", str(tr_mf), "--root", str(tr_), "--no-progress"] + list(args))
                return rc, out.getvalue()

            def trecs():
                return [json.loads(x) for x in (tr_ / "logs" / "loop_times.jsonl").read_text(encoding="utf-8").splitlines() if x.strip()]

            tcli("sa", "sb", "sc", "--task", "T0")                                  # the tree before the phase: GO
            tcli("start", "--task", "TA")
            (tr_ / "sa.py").write_text("ok\nA\n", encoding="utf-8")
            (tr_ / "loose.bin").write_bytes(b"x")              # a path no scope covers and no skip class names
            rc_a, out_a = tcli("sa", "--claim", "--task", "TA")
            rc_a2, out_a2 = tcli("sa", "--claim", "--task", "TA")
            check("smoke tier: a claim runs its own scope, mode claim, tier smoke; the same claim again reads its pass",
                  rc_a == 0 and rc_a2 == 0 and trecs()[-2]["mode"] == "claim" and trecs()[-2]["tier"] == "smoke"
                  and "already GO on these bytes" in out_a2, out_a[-300:] + out_a2[-300:])
            tcli("start", "--task", "TB")                         # TB: its own scope, and a bug in a scope it does not run
            (tr_ / "sa.py").write_text("ok\nAB\n", encoding="utf-8")
            (tr_ / "sb.py").write_text("BUG\n", encoding="utf-8")
            (tr_ / "sb.txt").write_text("data, edited\n", encoding="utf-8")
            rc_b, out_b = tcli("sa", "--claim", "--task", "TB")
            rb = trecs()[-1]
            check("smoke tier: the claim is GO on its own scope, starts nothing of a scope it does not name (the bug in sb "
                  "unseen), names it left to the V, records what the task touched from its start",
                  rc_b == 0 and set(rb["scopes"]) == {"sa"} and not (tr_ / "logs" / "TB.sb.log").exists()
                  and rb.get("left_to_v") == {"sb": 2} and "left to the V: sb (2 path(s)" in out_b
                  and rb["touched"]["modified"] == ["sa.py", "sb.py", "sb.txt"] and rb["base"].startswith("TB's start"), out_b[-500:])
            rc_t, out_t = tcli("touched", "--task", "TB")
            check("touched reads a smoke claim's record", rc_t == 0 and "TB · claim" in out_t and "sb.py" in out_t, out_t[-300:])
            tcli("start", "--task", "TC")                         # TC: breaks a scope and runs no test at all
            (tr_ / "sc.py").write_text("BUG\n", encoding="utf-8")
            tcli("start", "--task", "TD")                         # TD: adds a check whose plant cannot fail
            (tr_ / "sd.py").write_text("ok\n", encoding="utf-8")
            tr_man["scopes"]["sd"] = {"cmd": f"{py} check sd.py", "paths": ["sd.py"],
                                      "plants": [{"id": "p", "patch": "{python} -S noop.py", "targets": ["sd.py"]}]}
            tr_mf.write_text(json.dumps(tr_man), encoding="utf-8")
            rc_d, out_d = tcli("sd", "--claim", "--task", "TD")
            check("smoke tier: the bug proof of a check the task added stays the task's - a plant that cannot fail is NO-GO",
                  rc_d == 1 and "redarm sd:" in out_d and "GREEN" in out_d, out_d[-500:])
            noop_hook = lambda *a_, **k_: (lambda fresh=None: ([], []), "", {"base": None, "touched": None,  # noqa: E731
                                                                            "loop_seconds": 0.0, "proven": {}})
            rc_dm, _o = swap_("loop_hook", noop_hook, lambda: tcli("sd", "--claim", "--task", "TD"))
            plant_("a claim that drops the bug proof of a check the task added: red - its GREEN plant unseen", rc_dm == 0, _o[-300:])
            tcli("start", "--task", "TV")                         # the phase-closing V
            rc_v, out_v = tcli("--all", "--phase", "TA", "--task", "TV")
            rv = trecs()[-1]
            check("complete tier: the V's call runs every scope, NO-GO on the bug the smoke claim left (sb) and on the one no "
                  "task ran (sc), each red naming the task whose own files reach it - read from the starts; tier complete",
                  rc_v == 1 and rv["mode"] == "all" and rv["tier"] == "complete" and rv["scopes"]["sb"]["verdict"] == "NO-GO"
                  and rv["scopes"]["sb"].get("failed") and rv["phase"]["reaches"] == {"sb": ["TB"], "sc": ["TC"]}
                  and rv["phase"]["tasks"] == {"TA": 2, "TB": 3, "TC": 1, "TD": 2} and rv["phase"]["to"].startswith("TV's start")
                  and "phase red: sb · reaches TB (sb.py, sb.txt)" in out_v and "phase red: sc · reaches TC (sc.py)" in out_v,
                  out_v[-700:])
            check("complete tier: a path the phase moved that no scope covers and no skip class names is NO-GO, named with "
                  "its task (the claim's gate, moved to the V)", rv["phase"]["unchecked"] == ["loose.bin"]
                  and "phase: loose.bin moved by TA - no scope's `paths` match it" in out_v, out_v[-500:])
            real_pr = phase_reach

            def by_runs(m, root_, ph, names_):                    # the blind spot: a task named only for what it ran
                ran_ = {}
                for r in trecs():
                    ran_.setdefault(r["task"], set()).update(r.get("scopes") or {})
                return {n: v for n in names_ if (v := [(t_, w) for t_, w in real_pr(m, root_, ph, [n]).get(n, [])
                                                         if n in ran_.get(t_, ())])}
            _rc, out_m = swap_("phase_reach", by_runs, lambda: tcli("--all", "--phase", "TA", "--task", "TV"))
            plant_("a V that names a task only for the scopes it chose to run: red - TB and TC unnamed",
                   "reaches TB" not in out_m and "reaches TC" not in out_m, out_m[-400:])
            ran_by = lambda m: sorted({n for r in trecs() if r["task"] in ("TA", "TB", "TC", "TD")  # noqa: E731
                                       for n in (r.get("scopes") or {}) if n in m["scopes"]})
            _rc, out_m2 = swap_("complete_names", ran_by, lambda: tcli("--all", "--phase", "TA", "--task", "TV"))
            plant_("a V whose loop runs what the tasks ran: red - sb and sc unseen, no red named",
                   "phase red: sb" not in out_m2 and "phase red: sc" not in out_m2, out_m2[-400:])
            n0 = len(trecs())
            rc_x, out_x = tcli("--all", "--phase", "TNONE", "--task", "TV")
            rc_y, out_y = tcli("--phase", "TA", "--task", "TV")
            rc_z, out_z = tcli("--claim", "--task", "TV")
            check("refused before anything runs: --phase with no start of that task · --phase without --all · --claim "
                  "naming no scope", rc_x == 1 and "no start of TNONE" in out_x and rc_y == 1 and "--phase goes with --all"
                  in out_y and rc_z == 1 and "--claim names" in out_z and len(trecs()) == n0, out_x[-200:] + out_z[-200:])
            rc_r, out_r = tcli("report")
            want = {}
            for r in trecs():
                want.setdefault(TIERS.get(r["mode"], "smoke") if r["mode"] != "redarm" or not r.get("tier") else r["tier"], 0)
                want[TIERS.get(r["mode"], "smoke") if r["mode"] != "redarm" or not r.get("tier") else r["tier"]] += 1
            check("report: the runs and seconds per tier, each record's own field",
                  rc_r == 0 and re.search(rf"^tiers: smoke {want.get('smoke')} run\(s\) [\d.]+ s · complete "
                                          rf"{want.get('complete')} run\(s\)", out_r, re.M) is not None, out_r[-600:])
            check("a record from before the field reads its tier from its mode",
                  tier_of({"mode": "all"}) == "complete" and tier_of({"mode": "case"}) == "smoke"
                  and tier_of({"mode": "changed"}) == "changed" and tier_of({"mode": "all", "tier": "smoke"}) == "smoke")
            swap_("TIERS", {k: "complete" for k in TIERS}, lambda: tcli("sa", "--claim", "--task", "TE"))
            plant_("a claim recorded under the V's tier: red - the report cannot tell the tiers apart",
                   trecs()[-1]["tier"] != "smoke", trecs()[-1].get("tier"))

            # -- J2 · the live line: one overwritten line on a terminal, nothing on a pipe (M1-T56, N-21) ------------
            class Tty(io.StringIO):
                def isatty(self):
                    return True

            ticks = [0.0]
            fake_clock = lambda: ticks[0]                                             # noqa: E731
            PROGRESS = True
            tty_s, pipe_s = Tty(), io.StringIO()
            lv = Live(3, {"x": 4.0, "y": 4.0, "z": 2.0}, 1, stream=tty_s, clock=fake_clock, width=60)
            lp = Live(3, {"x": 4.0, "y": 4.0, "z": 2.0}, 1, stream=pipe_s, clock=fake_clock, width=60)
            for lx in (lv, lp):
                lx.start("x")
            ticks[0] = 3.0
            lv.draw()
            first = tty_s.getvalue().split("\r")[-1]
            for lx in (lv, lp):
                lx.end("x")
                lx.start("y")
            ticks[0] = 4.0
            second = lv.text()
            for lx in (lv, lp):
                lx.end("y")
                lx.start("z")
                lx.end("z")
                lx.finish()
            wrote = tty_s.getvalue()
            check("live line, a terminal: one line overwritten in place - carriage returns, never a newline, the case "
                  "running, done of total, an ETA", "\n" not in wrote and wrote.count("\r") >= 6 and "[0/3] x" in first
                  and "ETA ~0:07" in first and "[1/3] y" in second and "ETA ~0:05" in second, repr(wrote[-160:]) + repr(first) + repr(second))
            check("live line, a terminal: cleared at the end - the last write blanks the line and returns to column 0",
                  wrote.endswith("\r") and wrote.split("\r")[-2].strip() == "" and not wrote.rstrip(" \r").endswith("]"),
                  repr(wrote[-80:]))
            check("live line, a pipe (tee, a log): nothing written - no carriage return, no heartbeat",
                  pipe_s.getvalue() == "" and not lp.on, repr(pipe_s.getvalue()))
            PROGRESS = False
            off_s = Tty()
            lo = Live(2, {"x": None, "y": None}, 1, stream=off_s)
            lo.start("x")
            lo.end("x")
            lo.finish()
            check("live line, --no-progress: nothing written even on a terminal", off_s.getvalue() == "" and not lo.on,
                  repr(off_s.getvalue()))
            PROGRESS = True
            lunk = Live(2, {"x": None, "y": None}, 1, stream=Tty(), clock=fake_clock)
            PROGRESS = False
            check("live line: an ETA with no record and nothing done is `?`, never a guess", "ETA ?" in lunk.text(),
                  lunk.text())
            (tmp / "elogs").mkdir()
            rec_ok = {"ts": "t", "task": "T", "mode": "scope", "seconds": 9.0, "verdict": "GO", "tree": None, "box": "SELFBOX",
                      "scopes": {"s1": {"passed": 3, "failed": 0, "skipped": 0, "seconds": 9.0, "verdict": "GO",
                                        "case_go": {"c1": [1, 0, 0], "c2": [1, 0, 0], "c3": [1, 0, 0]}}}}
            rec_old = dict(rec_ok, ts="t0", scopes={"s1": dict(rec_ok["scopes"]["s1"], seconds=90.0)})
            rec_other = dict(rec_ok, ts="t2", box="OTHER", scopes={"s1": dict(rec_ok["scopes"]["s1"], seconds=300.0)})
            (tmp / "elogs" / "loop_times.jsonl").write_text("\n".join(json.dumps(r) for r in (rec_old, rec_ok, rec_other))
                                                           + "\n", encoding="utf-8")
            sr1, sr2 = ScopeRun("s1", {}, 0, tmp / "x.log"), ScopeRun("s2", {}, 0, tmp / "y.log")
            est = unit_estimates(tmp / "elogs", "SELFBOX", [(sr1, "s1[c1]", "x", None), (sr2, "s2", "x", None)])
            check("live estimate: this box's last record of the scope, seconds over its cases; no record -> None",
                  est == {"s1[c1]": 3.0, "s2": None}, str(est))

            lscopes = {"live_a": {"cmd": f"{py} go"}}
            lmf = tmp / "live.json"
            lmf.write_text(json.dumps({**base_top, "scopes": lscopes}), encoding="utf-8")

            def live_run(task, *flags):
                out, err, real_err = io.StringIO(), Tty(), sys.stderr
                sys.stderr = err
                try:
                    with contextlib.redirect_stdout(out):
                        rc = main(["--manifest", str(lmf), "--root", str(tmp), "live_a", "--task", task, "--force"] + list(flags))
                finally:
                    sys.stderr = real_err
                return rc, out.getvalue(), err.getvalue()

            PROGRESS = True
            rc1, out1, err1 = live_run("L1")
            rc2, out2, err2 = live_run("L2")
            rc3, out3, err3 = live_run("L3", "--no-progress")
            PROGRESS = False
            check("live run, a terminal: the line on stderr, its first run an unknown ETA, its next run an ETA from the record",
                  rc1 == 0 and rc2 == 0 and "ETA ?" in err1 and "ETA ~" in err2 and "live_a" in err2,
                  repr(err1[-120:]) + repr(err2[-120:]))
            check("live run: the verdict lines are the same bytes as a run without the line - no carriage return on stdout, "
                  "the counts line and the verdict where a caller reads them",
                  "\r" not in out2 and out2.splitlines()[-1] == "=== GO ===" and out2.splitlines()[-2].startswith("verify: ")
                  and re.sub(r"\d+\.\d\d s", "S", out2).splitlines()[0] == re.sub(r"\d+\.\d\d s", "S", out3).splitlines()[0]
                  and out3.splitlines()[-1] == "=== GO ===" and err3 == "", repr(out2[-200:]) + repr(err3))
            mut_est = lambda logs, box, todo: {label: None for _sr, label, _c, _v in todo}   # noqa: E731
            PROGRESS = True
            _rc, _o, err_m = swap_("unit_estimates", mut_est, lambda: live_run("L4"))
            PROGRESS = False
            plant_("the estimates dropped, a record on file: red - the ETA reads `?` where a record gives one",
                   "ETA ?" not in err2 and "ETA ?" in err_m, repr(err_m[-100:]))

            class PipeLive(Live):                               # the plant: the line forced onto a stream that is no terminal
                def __init__(self, *a, **k):
                    super().__init__(*a, **k)
                    self.on = bool(self.total)

            PROGRESS = True
            sp, real_err = io.StringIO(), sys.stderr
            sys.stderr = sp
            try:
                with contextlib.redirect_stdout(io.StringIO()):
                    swap_("Live", PipeLive, lambda: main(["--manifest", str(lmf), "--root", str(tmp), "live_a", "--task", "L5", "--force"]))
            finally:
                sys.stderr = real_err
                PROGRESS = False
            check("live run, a pipe: the real Live writes nothing to a stream that is no terminal",
                  not Live(1, {"x": None}, 1, stream=io.StringIO()).on)
            plant_("the line forced onto a pipe: red - a piped run must hold no carriage return", "\r" in sp.getvalue(),
                   repr(sp.getvalue()[-80:]))

            # -- J3 · --eta, the progress file, one line per campaign (M1-T68, N-19, DEC-10) ---------------------
            eroot = tmp / "etar"
            (eroot / "plants").mkdir(parents=True)
            (eroot / "emit.py").write_text(EMIT, encoding="utf-8")
            (eroot / "data.txt").write_text("ok\n", encoding="utf-8")
            (eroot / "plants/bug.patch").write_text("--- a/data.txt\n+++ b/data.txt\n@@ -1 +1 @@\n-ok\n+BUG\n", encoding="utf-8")
            prog = lambda task: eroot / "logs" / f"{task}.progress"                 # noqa: E731
            eman = {"logs_dir": "logs", "vars": {"emit": ["emit.py"]}, "anchor": "anchor.json",
                    "scopes": {"ea": {"cmd": f"{py} check data.txt 0.3", "paths": ["data.txt", "emit.py"],
                                      "plants": [{"id": "bug", "patch": "plants/bug.patch"}]},
                               "eb": {"cases_cmd": f"{py} rows u v", "case_cmd": f"{py} go {{case}}", "paths": ["data.txt"]},
                               "ep": {"cmd": f"{py} check {shlex.quote(str(prog('EP')))}", "paths": ["emit.py"]}}}
            emf = eroot / "verify.json"
            emf.write_text(json.dumps(eman), encoding="utf-8")
            erecs = eroot / "logs" / "loop_times.jsonl"

            def ecli(*args, err=None):
                """one call on the fixture -> (rc, its JSON result, its stderr)"""
                out, real_err = io.StringIO(), sys.stderr
                sys.stderr = err if err is not None else io.StringIO()
                try:
                    with contextlib.redirect_stdout(out):
                        rc_ = main(["--manifest", str(emf), "--root", str(eroot), "--json", "-j", "2"] + list(args))
                finally:
                    got_err, sys.stderr = sys.stderr.getvalue(), real_err
                return rc_, json.loads(out.getvalue()), got_err

            def quiet(*args):
                """an --eta call -> (rc, its result, nothing started: no command traced, no file added or removed in logs/)"""
                logs_before = sorted(p.name for p in (eroot / "logs").glob("*")) if (eroot / "logs").is_dir() else None
                size = erecs.stat().st_size if erecs.is_file() else None
                trace.write_text("", encoding="utf-8")
                rc_, res_, _e = ecli(*args, "--eta")
                after = sorted(p.name for p in (eroot / "logs").glob("*")) if (eroot / "logs").is_dir() else None
                return rc_, res_, (trace.read_text(encoding="utf-8") == "" and after == logs_before
                                   and (erecs.stat().st_size if erecs.is_file() else None) == size)

            rc, res, still = quiet("ea", "eb", "--task", "E0")
            check("--eta before any record: nothing started (no command, not even `cases_cmd`, no logs folder), each unit "
                  "`first run`, the counts line, GO",
                  rc == 0 and still and not (eroot / "logs").exists() and res["counts"].startswith(
                      "eta: 2 unit(s) to run, 0 read and not run, first run on SELFBOX")
                  and any("listed when it runs" in x for x in res["lines"]), (res["counts"], res["lines"]))
            rc, res, still = quiet("--redarm", "ea", "--with-clean", "--task", "E0")
            check("--redarm <scope> --eta before any campaign: the clean copy and the plant, `first run`, nothing started",
                  rc == 0 and still and res["data"]["eta"] == {"run": 2, "read": 0, "seconds": 0.0, "unknown": 2},
                  (res["data"], res["lines"]))
            real_rs = run_scopes
            plant_("`eta_dropped`: --eta lost on its way to the runner - red, a command starts and a record is written",
                   not swap_("run_scopes", lambda *a_, **k_: real_rs(*a_, **dict(k_, eta=False)),
                             lambda: quiet("ea", "--task", "E0"))[2])
            erecs.unlink(missing_ok=True)
            rc1, _r1, _e = ecli("ea", "eb", "--task", "E1")
            e_rec = [json.loads(x) for x in erecs.read_text(encoding="utf-8").splitlines()][-1]
            rc, res, still = quiet("ea", "eb", "--force", "--task", "E1")
            sa, sb = e_rec["scopes"]["ea"]["seconds"], e_rec["scopes"]["eb"]["seconds"]
            check("--eta after a run: each unit at its recorded seconds on this box - `ea`'s own, `eb`'s over the two cases "
                  "its last run listed - the pool's bound at -j 2, nothing started",
                  rc1 == 0 and rc == 0 and still and res["data"]["eta"]["run"] == 3 and res["data"]["eta"]["unknown"] == 0
                  and abs(res["data"]["eta"]["seconds"] - max(sa, sb / 2, (sa + sb) / 2)) < 0.01
                  and any("as its last run on this box listed them" in x for x in res["lines"]), (res["data"], e_rec["scopes"]))
            t0_ = time.monotonic()
            ecli("ea", "--force", "--task", "E1b")
            took = time.monotonic() - t0_
            _rc, r_ea, _s = quiet("ea", "--force", "--task", "E1b")
            check("adversarial: an estimate that lies - `ea --force --eta` reads the seconds its last run took, and the run "
                  "it estimates takes about that (0.3 s asleep)", 0.25 <= r_ea["data"]["eta"]["seconds"] <= took + 0.05,
                  (r_ea["data"], took))
            rc, res, still = quiet("ea", "eb", "--task", "E2")
            check("--eta on bytes the record holds GO: 0 units to run, ~0:00, each scope named `read, not run` apart",
                  rc == 0 and still and res["data"]["eta"] == {"run": 0, "read": 2, "seconds": 0.0, "unknown": 0}
                  and sum("read, not run: GO on these bytes" in x for x in res["lines"]) == 2, (res["data"], res["lines"]))
            plant_("`eta_counts_read`: the passes not read - red, the ETA counts a unit the record holds GO on these bytes",
                   swap_("green_state", lambda *a_, **k_: None,
                         lambda: quiet("ea", "eb", "--task", "E2"))[1]["data"]["eta"]["run"] > 0)
            rc, res, still = quiet("eb", "--case", "u", "--task", "E2")
            rcf, resf, stillf = quiet("eb", "--case", "u", "--force", "--task", "E2")
            check("--case --eta: the case GO on these bytes read and not run; with --force its one unit, nothing started",
                  rc == 0 and still and res["data"]["eta"]["run"] == 0 and res["data"]["eta"]["read"] == 1
                  and rcf == 0 and stillf and resf["data"]["eta"]["run"] == 1 and "mode case" in resf["counts"],
                  (res["data"], resf["data"]))
            ecli("--all", "--task", "E3")                                  # seeds the anchor; then a moved file
            (eroot / "data.txt").write_text("ok\n\n", encoding="utf-8")
            calls = {"--all": ("--all",), "--claim": ("ea", "--claim"), "--changed": ("--changed",)}
            got = {k: quiet(*v, "--task", "E4") for k, v in calls.items()}
            check("--eta on --all, --claim and --changed: GO, its mode on the counts line, nothing started, no record",
                  all(rc_ == 0 and st_ and f"mode {k[2:]}" in r_["counts"] and r_["counts"].startswith("eta: ")
                      for k, (rc_, r_, st_) in got.items()), {k: (v[0], v[1]["counts"], v[2]) for k, v in got.items()})
            check("--changed --eta: the scopes the moved file reaches to run, the one it does not reach named not run",
                  got["--changed"][1]["data"]["eta"]["run"] >= 2
                  and any(x.startswith("ep") and "not run" in x for x in got["--changed"][1]["lines"]),
                  got["--changed"][1]["lines"])
            (eroot / "data.txt").write_text("ok\n", encoding="utf-8")

            class RecLive(Live):                                  # what the progress file is given, each write
                said = []

                def put(self):
                    if self.path is not None:
                        RecLive.said.append(self.text())
                    super().put()

            PROGRESS = True
            tty_e = Tty()
            rcc, _rr, _e = swap_("Live", RecLive, lambda: ecli("--redarm", "ea", "--with-clean", "--task", "E5", err=tty_e))
            PROGRESS = False
            camp = [json.loads(x) for x in erecs.read_text(encoding="utf-8").splitlines()][-1]
            check("the red arm on a terminal: one campaign line (`redarm ea: [done/2] ...`), the arms' own lines off",
                  rcc == 0 and "\rredarm ea: [0/2]" in tty_e.getvalue()
                  and re.search(r"\r\[\d+/\d+\] ea", tty_e.getvalue()) is None and "\n" not in tty_e.getvalue(),
                  repr(tty_e.getvalue()[-200:]))
            check("the red arm's progress file: the campaign's line alone, gone when the campaign ends",
                  bool(RecLive.said) and all(x.startswith("redarm ea: [") for x in RecLive.said) and not prog("E5").exists(),
                  RecLive.said[:4])
            RecLive.said = []
            PROGRESS = True
            tty_p = Tty()
            swap_("ARM_LINES", True, lambda: swap_("Live", RecLive, lambda: ecli("--redarm", "ea", "--with-clean",
                                                                                 "--task", "E5p", err=tty_p)))
            PROGRESS = False
            plant_("`arm_lines_on`: each arm's run draws its own line - red, a line and a file write that is not the campaign's",
                   re.search(r"\r\[\d+/\d+\] ea", tty_p.getvalue()) is not None
                   or any(not x.startswith("redarm ea:") for x in RecLive.said), RecLive.said[:4])
            rc, res, still = quiet("--redarm", "ea", "--with-clean", "--task", "E6")
            camp = [json.loads(x) for x in erecs.read_text(encoding="utf-8").splitlines()][-1]
            wave = camp["seconds"] / -(-2 // camp["arms_at_once"])
            check("--redarm --eta after a campaign: the ETA from this box's last campaign of the scope, nothing started",
                  rc == 0 and still and res["data"]["eta"]["unknown"] == 0
                  and abs(res["data"]["eta"]["seconds"] - wave * -(-2 // 2)) < 0.01, (res["data"], camp["seconds"]))
            rc, res, still = quiet("--redarm", "ea", "--task", "E6")
            rcm, resm, stillm = quiet("--redarm", "--moved", "--task", "E6")
            check("--redarm <scope> --eta and --redarm --moved --eta: a plant vouched by its red read and not run, 0 arms",
                  rc == 0 and still and res["data"]["eta"]["run"] == 0 and res["data"]["eta"]["read"] == 1
                  and rcm == 0 and stillm and resm["data"]["eta"]["run"] == 0 and "mode redarm --moved" in resm["counts"],
                  (res["data"], resm["data"], resm["lines"]))
            RecLive.said = []
            (eroot / "data.txt").write_text("ok\n\n", encoding="utf-8")       # its plant's proof moves: the sweep re-arms it
            swap_("Live", RecLive, lambda: ecli("--redarm", "--moved", "--task", "E7"))
            (eroot / "data.txt").write_text("ok\n", encoding="utf-8")
            check("the sweep: one line over its campaigns, no campaign's own", bool(RecLive.said)
                  and all(x.startswith("redarm --moved: [") for x in RecLive.said) and not prog("E7").exists(),
                  RecLive.said[:4])
            PROGRESS = True
            pipe_e = io.StringIO()
            rcp, rp, _e = ecli("ep", "--force", "--task", "EP", err=pipe_e)
            PROGRESS = False
            erecs_text = erecs.read_text(encoding="utf-8")
            eplog = (eroot / "logs" / "EP.ep.log").read_text(encoding="utf-8")
            check("the progress file while a run lasts: present (the scope's own command reads it), gone after, never in "
                  "its log or the record; a pipe gets nothing - no carriage return (DEC-10)",
                  rcp == 0 and not prog("EP").exists() and pipe_e.getvalue() == "" and "ETA" not in eplog
                  and "ETA" not in erecs_text, (rp["counts"], rp["failures"], pipe_e.getvalue()[-80:]))

            class LeftLive(Live):                                 # the plant: the file left behind when the run ends
                def finish(self):
                    self.stop.set()

            swap_("Live", LeftLive, lambda: ecli("ea", "--force", "--task", "EL"))
            plant_("`progress_left`: the progress file not removed - red, a finished run still reads as running",
                   prog("EL").exists(), sorted(p.name for p in (eroot / "logs").glob("*.progress")))
            ticks[0] = 0.0
            lf = Live(2, {"x": 2.0, "y": None}, 1, clock=fake_clock, path=eroot / "lf.progress", head="h: ")
            lf.start("x")
            first_f = (eroot / "lf.progress").read_text(encoding="utf-8")
            ticks[0] = 1.0
            lf.end("x")
            second_f = (eroot / "lf.progress").read_text(encoding="utf-8")
            lf.finish()
            check("the progress file holds the terminal's one line, rewritten at each unit's start and end, removed at the end",
                  first_f == "h: [0/2] x · 0:00 · ETA ?\n" and second_f == "h: [1/2] ... · 0:01 · ETA ~0:01\n"
                  and not (eroot / "lf.progress").exists() and not lf.on, (first_f, second_f))
            here_ = next((i for i, (_l, t_) in enumerate(sections) if t_.startswith("J3 ")), None)
            check("selftest: one line over its sections, read from its own `# -- ` markers - this one is J3",
                  len(sections) >= 40 and sections[0][1].startswith("A · ") and here_ is not None and at[0] == here_,
                  (len(sections), at[0], here_))
            check("selftest --task <ID> writes its progress file; the runner's own run of it (no --task) writes none",
                  selftest_progress(build_parser().parse_args(["selftest"])) is None
                  and str(selftest_progress(build_parser().parse_args(["selftest", "--task", "ST", "--manifest", str(emf),
                                                                       "--root", str(eroot)]))).replace("\\", "/")
                  .endswith("logs/ST.progress"))
            rc, out = run_(clean, "list", "--eta", task=None)
            check("--eta with list: a wrong call, the calls printed", rc == 1 and "--eta goes with a run call" in out, out[-200:])

            # -- K · the console, the list ------------------------------------------------------------------
            (tmp / "u.json").write_text(json.dumps({"scopes": {"a": {"cmd": "x", "note": "≤ 5 s"}}}), encoding="utf-8")
            env = dict(os.environ, PYTHONIOENCODING="cp1252")
            p = subprocess.run([sys.executable, str(Path(__file__).resolve()), "list", "--manifest", str(tmp / "u.json")],
                               capture_output=True, env=env, timeout=60)
            check("a cp1252 console still prints the list and its verdict", p.returncode == 0 and b"=== GO ===" in p.stdout,
                  p.stdout[-200:] + p.stderr[-200:])
            rc, out = run_(clean, "list")
            check("list: every scope and form, the counts line", rc == 0 and "placeholder until M9-T9" in out
                  and "cases from `cases_cmd`" in out and "box OTHERBOX" in out, out[-300:])
            # M1-D20: the two marks v13 changed, said at load - a `rerun` scope, and the keys each `tree_extra` file is in
            (tmp / "xk").mkdir()
            for f_ in ("doc.md", "lib.so", "skip.txt"):
                (tmp / "xk" / f_).write_text(f"{f_}\n", encoding="utf-8")
            mk = {"p1": {"cmd": f"{py} go", "paths": ["xk/lib*", "src/**"]},
                  "p2": {"cmd": f"{py} go", "paths": ["src/**"], "rerun": True}}
            mk_top = {"tree_extra": ["xk"], "skip_classes": [{"match": ["xk/skip.txt"], "reason": "fixture"}]}

            def marks_ok(out):
                return (re.search(r"^rerun +p2 - exempts nothing since v13: a pass on its bytes is read .*`outside: true`$",
                                  out, re.M) and not re.search(r"^rerun +p1\b", out, re.M)
                        and re.search(r"^tree_extra +xk/doc\.md - in every scope's key", out, re.M)
                        and re.search(r"^tree_extra +xk/lib\.so - in the key of p1 alone", out, re.M)
                        and re.search(r"^tree_extra +xk/skip\.txt - in no scope's key \(a skip class names it\)", out, re.M)
                        and "· 1 rerun mark(s) (exempt nothing since v13) · tree_extra 3 file(s): 1 in every key, 1 in some, "
                            "1 in none ·" in out)
            rc, out = run_(mk, "list", task=None, **mk_top)
            check("list (M1-D20): the `rerun` scope named, each `tree_extra` file with its keys - every scope, the scopes "
                  "named, none - and both counts", rc == 0 and marks_ok(out), out[-900:])
            _r, mout = swap_("rerun_lines", lambda man: [], lambda: run_(mk, "list", task=None, **mk_top))
            plant_("list with the `rerun` line dropped - red", not marks_ok(mout), mout[-300:])
            real_keys = extra_keys
            _r, mout = swap_("extra_keys", lambda man, root, logs: [(p, "every") for p, _h in real_keys(man, root, logs)],
                             lambda: run_(mk, "list", task=None, **mk_top))
            plant_("list printing a file some scopes hold as held by every scope - red", not marks_ok(mout), mout[-300:])
            rc, out = run_({"p1": dict(mk["p1"])}, "list", task=None, tree_extra=[])
            check("... a manifest with neither mark: no `rerun` or `tree_extra` line, both counts 0",
                  rc == 0 and not re.search(r"^(rerun|tree_extra) ", out, re.M)
                  and "· 0 rerun mark(s) (exempt nothing since v13) · tree_extra 0 file(s)" in out, out[-400:])
            (tmp / "xm").mkdir()
            for i in range(LIST_EXTRA_EACH + 3):
                (tmp / "xm" / f"f{i:02d}.txt").write_text("x\n", encoding="utf-8")
            rc, out = run_({"p1": dict(mk["p1"], paths=["xm/f0*"]), "p3": {"cmd": f"{py} go", "paths": ["src/**"]}}, "list",
                           task=None, tree_extra=["xm"])
            check("... more `tree_extra` files than one line each: one line per set of keys, its count and an example",
                  rc == 0 and len(re.findall(r"^tree_extra ", out, re.M)) == 2
                  and re.search(r"^tree_extra +10 file\(s\) - in the key of p1 alone: .* - e\.g\. xm/f00\.txt$", out, re.M)
                  and re.search(r"^tree_extra +5 file\(s\) - in every scope's key", out, re.M), out[-600:])
    except Exception as exc:                   # a crash is a failed check, never a traceback in place of the verdict
        failed.append(f"crashed after {len(checks)} checks: {type(exc).__name__}: {exc} "
                      f"({traceback.format_exc().strip().splitlines()[-3].strip()})")
    finally:
        live.finish()
        PROGRESS, SCRATCH_ROOT = saved_progress, saved_scratch
        if real_sampler is not None:
            globals()["sample_load"] = real_sampler
        for k, v in saved.items():
            if v is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = v
    counts = f"selftest: checks={len(checks)} · failed={len(failed)} · plants={plants[1]}/{plants[0]} red"
    nogo = ("zero checks ran" if not checks else f"{len(failed)} check(s) failed" if failed
            else f"{plants[0] - plants[1]} plant(s) stayed green" if plants[1] != plants[0] else None)
    return result(counts, failures=failed, nogo=nogo)


# ----------------------------------------------------------------------------------------------------- CLI
def emit(res, as_json):
    """The §4 Rule 4 ending; every printed line through `shown`."""
    notrun = (res.get("data") or {}).get("notrun")              # nothing red, a scope that could not run here (N-20, L-21)
    reason = ("; ".join(res["failures"] + [res["nogo"]]) if notrun and res["failures"]
              else res["nogo"] or ("; ".join(res["failures"]) if res["failures"] else None))
    verdict = f"NOT RUN: {reason}" if notrun and not res["failures"] else f"NO-GO: {reason}" if reason else "GO"
    if len(verdict) > 400:
        verdict = verdict[:397] + "..."
    if as_json:
        print(shown(json.dumps(dict(res, verdict=verdict), ensure_ascii=False, default=str)))
        return 1 if reason else 0
    for line in res["lines"]:
        print(shown(line))
    if res["failures"]:
        print("FAILED:")
        for f in res["failures"]:
            print("  " + shown(f))
    print(shown(res["counts"]))
    print(shown(f"=== {verdict} ==="))
    return 1 if reason else 0


class Parser(argparse.ArgumentParser):
    def error(self, message):
        raise CallError(message)


def build_parser():
    ap = Parser(prog="verify.py", description="PLAYBOOK annex §A.2 - the one runner. The calls: "
                + " · ".join(CALLS) + ". Guide: docs/agent/testing.md")
    ap.add_argument("scopes", nargs="*", metavar="scope", help="scope name(s), or one of: list, report, selftest")
    ap.add_argument("--all", action="store_true", help="the complete loop: every scope, then the smoke")
    ap.add_argument("--case", help="one case of the one scope named, through its `case_cmd` or `cases` entry")
    ap.add_argument("--changed", action="store_true", help="every scope a changed path touches, from the coverage anchor")
    ap.add_argument("--claim", action="store_true", help="<scope>... --claim: a regular task's last call (the smoke tier) - "
                    "those scopes, the plants of a scope the task added or changed, the flags; the rest left to the V")
    ap.add_argument("--phase", metavar="ID", help="--all --phase <first task>: the phase-closing V's complete loop, each red "
                    "named with the phase's tasks whose files reach it, read from their starts")
    ap.add_argument("--base", help="--changed: also every scope a path moved since this named commit touches (never HEAD)")
    ap.add_argument("--force", action="store_true", help="a scope, --case or --all run: run every scope and case named, "
                    "even one already GO on these bytes (--all --force: the budget's complete loop)")
    ap.add_argument("--measure", action="store_true", help="a scope, --case or --all run: a test-time pass's deliberate "
                    "re-run - every scope and case named runs (as --force), the record marked `kind: measure`, never "
                    "a redundant loop in `report` (N-18)")
    ap.add_argument("--fresh", action="store_true", help="start: write the task's baseline again (default: keep the first)")
    ap.add_argument("--path", help="touched: the paths matching this glob, each with every task that touched it")
    ap.add_argument("--redarm", metavar="SCOPE", nargs="?", const=True,
                    help="the scope's plants, one scratch copy each, side by side, each NO-GO - the clean copy is the "
                         "scope's own pass on these bytes (run the scope first)")
    ap.add_argument("--with-clean", action="store_true",
                    help="with --redarm <scope>: a fresh campaign - the clean arm and every plant, whatever the record says")
    ap.add_argument("--moved", action="store_true",
                    help="with --redarm alone: every armed scope with a plant whose proof no longer holds, one campaign each")
    ap.add_argument("--task", help="names the logs; required for a run (else $PB_TASK)")
    ap.add_argument("-j", "--jobs", type=int, help="parallel commands (default: min(CPUs, jobs_cap))")
    ap.add_argument("--serial", action="store_true", help="one command at a time")
    ap.add_argument("--since", help="report: records from this date (YYYY-MM-DD)")
    ap.add_argument("--budget", type=float, help="report: the complete loop's budget in plain seconds - each complete loop "
                    "printed against it, raw and normalised, and the TR line over it")
    ap.add_argument("--json", action="store_true", help="one JSON object instead of the lines, for agents")
    ap.add_argument("--manifest", help="default: tools/pb/verify.json")
    ap.add_argument("--root", help="the folder commands run from (default: the repository root)")
    ap.add_argument("--no-progress", dest="progress", action="store_false", help="no live progress on stderr")
    ap.add_argument("--eta", action="store_true", help="with any run call: what it would run and read, and how long on this "
                    "box from the records - nothing started, no log, no record (M1-T68)")
    return ap


def wrong_call(exc):
    return result("verify: wrong call - nothing run", lines=["the calls:"] + [f"  {PROG} {c}" for c in CALLS],
                  nogo=f"{exc} - the calls are listed above")


def check_call(a):
    """The combinations that are no call; raises CallError."""
    cmd = a.scopes[0] if a.scopes[:1] and a.scopes[0] in COMMANDS else None
    run_flags = [f for f, on in (("--all", a.all), ("--case", a.case is not None), ("--changed", a.changed),
                                 ("--redarm", a.redarm), ("--claim", a.claim)) if on]
    if cmd and (len(a.scopes) > 1 or run_flags):
        raise CallError(f"`{cmd}` takes no scope and no {', '.join(run_flags) or 'other name'}")
    if a.base and not a.changed:
        raise CallError("--base goes with --changed")
    if a.force and (cmd or a.changed or a.redarm or not (a.all or a.scopes or a.case is not None)):
        raise CallError("--force goes with a run: <scope>... --force, <scope> --case <id> --force, or --all --force "
                        "(the budget's loop) - --changed reads the passes, --redarm <scope> --with-clean runs a fresh clean")
    if a.measure and (cmd or a.changed or a.redarm or a.claim or not (a.all or a.scopes or a.case is not None)):
        raise CallError("--measure goes with a run: <scope>... --measure, <scope> --case <id> --measure, or --all --measure "
                        "(a test-time pass's re-run, recorded `kind: measure`) - --changed and --claim read the passes")
    if a.claim and (not a.scopes or cmd or a.all or a.case is not None or a.changed or a.redarm or a.force):
        raise CallError("--claim names the task's own scope(s) and nothing else: <scope>... --claim (it reads the passes; "
                        "--force, --case, --all, --changed and --redarm are other calls)")
    if a.phase is not None and (not a.all or not TASK_RE.match(a.phase)):
        raise CallError("--phase goes with --all and names the phase's first task: --all --phase <ID>")
    if a.with_clean and (not a.redarm or a.redarm is True):
        raise CallError("--with-clean goes with --redarm <scope>: --redarm <scope> --with-clean")
    if a.fresh and cmd != "start":
        raise CallError("--fresh goes with `start`")
    if a.path is not None and cmd != "touched":
        raise CallError("--path goes with `touched`")
    if cmd == "start" and (len(a.scopes) > 1 or a.base):
        raise CallError("`start` takes --task <ID> and --fresh, nothing else")
    if a.all and (a.scopes or a.case is not None or a.changed or a.redarm):
        raise CallError("--all takes no scope, no --case, no --changed, no --redarm")
    if a.changed and (a.scopes or a.case is not None or a.redarm):
        raise CallError("--changed takes no scope, no --case, no --redarm")
    if a.redarm and (a.scopes or a.case is not None):
        raise CallError("--redarm names its one scope itself: --redarm <scope>")
    if a.moved and a.redarm is not True:
        raise CallError("--moved goes with --redarm alone: --redarm --moved")
    if a.redarm is True and not a.moved:
        raise CallError("--redarm names its scope: --redarm <scope>, or --redarm --moved for the sweep")
    if not (cmd or run_flags or a.scopes):
        raise CallError("name a scope, or --all, --changed, --redarm, list, report or selftest")
    if a.eta and cmd:
        raise CallError("--eta goes with a run call (a scope, --case, --claim, --changed, --all, --redarm): it estimates "
                        "that call, nothing started")
    return cmd


def main(argv=None):
    global PROGRESS
    for stream in (sys.stdout, sys.stderr):      # a cp1252 pipe must not eat the verdict
        with contextlib.suppress(AttributeError, ValueError, OSError, io.UnsupportedOperation):
            stream.reconfigure(encoding="utf-8", errors="backslashreplace")
    argv = sys.argv[1:] if argv is None else list(argv)
    as_json = "--json" in argv
    try:
        a = build_parser().parse_args(argv)
        cmd = check_call(a)
    except CallError as exc:
        return emit(wrong_call(exc), as_json)
    PROGRESS = PROGRESS and a.progress
    what = cmd or ("redarm" if a.redarm else "changed" if a.changed else "all" if a.all else "claim" if a.claim else "verify")
    sigint_default()                             # an inherited ignored SIGINT never reaches a command (census L-54, L-114)
    try:
        with (contextlib.nullcontext() if cmd == "selftest" else stop_path()):
            res = run_main(a, cmd, what)
    except Interrupted as exc:                   # one stop path (census L-41, L-45): the commands stopped, no record
        res = result(f"{what}: stopped by {exc.name}", nogo=f"stopped by {exc.name}")
    return emit(res, as_json)


def selftest_progress(a):
    """`selftest --task <ID>` typed: its progress file, in the default manifest's logs folder - never $PB_TASK alone (the
    runner's own run of the selftest sets it, and holds that file)."""
    if not a.task or not TASK_RE.match(a.task):
        return None
    with contextlib.suppress(Exception):
        return logs_of(load_manifest(Path(a.manifest).resolve() if a.manifest else MANIFEST),
                       Path(a.root).resolve() if a.root else ROOT) / f"{a.task}.progress"
    return None


def run_main(a, cmd, what):
    try:
        if cmd == "selftest":
            res = selftest(selftest_progress(a))
        else:
            root = Path(a.root).resolve() if a.root else ROOT
            manifest = Path(a.manifest).resolve() if a.manifest else MANIFEST
            man = load_manifest(manifest)
            res = (with_stale(cmd_list(man, root), man, root, list(man["scopes"])) if cmd == "list" else cmd_report(man, root, a.since, a.budget) if cmd == "report"
                   else cmd_anchor(man, root) if cmd == "anchor"
                   else cmd_start(man, a, root, manifest) if cmd == "start"
                   else cmd_touched(man, root, a.task, a.path) if cmd == "touched" else cmd_run(man, a, root, manifest))
    except CallError as exc:
        res = wrong_call(exc)
    except Refused as exc:
        res = result(f"{what}: refused - nothing run", failures=exc.lines, nogo=str(exc))
    except Exception as exc:                     # a crash still ends in a verdict; the trace goes to stderr
        print(shown(traceback.format_exc()), end="", file=sys.stderr)
        res = result(f"{what}: crashed", nogo=f"{type(exc).__name__}: {exc}")
    return res


if __name__ == "__main__":
    sys.exit(main())
