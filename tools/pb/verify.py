#!/usr/bin/env python3
"""tools/pb/verify.py - the one runner, the routine's instrument (PLAYBOOK annex §A.2).

  <scope>... --task <ID>                   those scopes
  <scope>... --claim --task <ID>           a regular task's last call, the smoke tier: its own scopes, the plants of a scope it
                                           added or changed, the flags - every other scope its paths reach left to the V
  --all --task <ID>                        the complete loop: every scope, then the smoke
  --all --phase <ID> --task <ID>           the phase-closing V's: the complete loop, each red named with the phase's tasks
                                           whose own files reach it - read from the tasks' starts, from <ID>'s on
  <scope> --case <id> --task <ID>          one case - an id, a file, or <file>:<line> (the tests declared on that line):
                                           PARTIAL, never the loop
  <scope>... [--case <id>] --force ...     the same, a scope already GO on this tree run again (else it is not re-run)
  --all --measure / <scope>... --measure   a test-time pass's deliberate re-run: as --force, recorded `kind: measure`,
                                           never counted a redundant loop by `report`
  --changed [--base <commit>] --task <ID>  every scope a changed path touches, read from the coverage anchor
  --redarm <scope> --task <ID>             one scratch copy per arm, the clean alone first, then the plants side by side:
                                           clean GO, each plant NO-GO -
                                           a plant whose proof still stands (what it reaches unmoved) is named, not armed
  --redarm --moved --task <ID>             the phase's re-proof sweep: every armed scope with a plant its proof no longer vouches for
  <any run call above> --eta               what it would run and read, and ~how long on this box from the records -
                                           nothing started; while a run lasts, <logs_dir>/<TASK>.progress holds its line
  a run on a pipe (not --json) prints `progress:` lines on stderr - each scope, each campaign, a heartbeat after 30 s
  carry --from <passes.json> --task <ID>   after an edit to the harness alone (this runner, the manifest's `harness` scripts): the
                                           passes and red arms that file's hashes stood for, kept on today's - nothing run; a
                                           scope with any other file or its entry moved is not carried, the file named
  list     report [--since YYYY-MM-DD] [--budget <s>]      selftest [--shard <k>/<n> | --only <section>[,<section>]]
  options: -j N | --serial · --json · --manifest <file> · --root <dir> · --logs-root <dir> · --no-progress
  --logs-root <dir>                        a scratch copy's call: the records (the start, the claim, `arm owed` and pass lines, each
                                           scope's log, the progress file) go to <dir>'s <logs_dir> - the main checkout's - and
                                           `--phase` reads them there; the tree under test, its id and the anchor stay the copy's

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
import ast
import collections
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
COMMANDS = ("anchor", "carry", "copies", "list", "report", "selftest", "start", "touched")
BASELINES_KEPT = 20                                 # the newest starts a box keeps (M0-T62)
CALLS = ("<scope>... --task <ID>", "<scope>... --claim --task <ID>", "--all --task <ID>", "--all --phase <ID> --task <ID>",
         "<scope> --case <id> --task <ID>",
         "--changed [--base <commit>] --task <ID>", "--force <scope>... --task <ID>", "--all --force --task <ID>",
         "--all --measure --task <ID>", "<scope>... [--case <id>] --measure --task <ID>",
         "--redarm <scope> [--with-clean] --task <ID>", "--redarm --moved --task <ID>", "<any run call> --eta", "list",
         "report [--since YYYY-MM-DD] [--budget <s>]", "start [--fresh] --task <ID>",
         "touched [--task <ID>] [--path <glob>]", "anchor", "copies",
         "carry --from <passes.json> --task <ID>",
         "selftest [--shard <k>/<n> | --only <section>[,<section>]]")
TOUCH_KINDS = ("added", "modified", "deleted")
# The record's `tier` (M1-T55, DEC-1's smoke tier, N-14): what a run was - a regular task's short check (`smoke`: a scope,
# a case, its claim, a red arm it names) or the phase-closing V's complete testing (`complete`: `--all`, the sweep);
# `changed` is v12.3's per-task claim, kept for a plan not yet on v13. A record from before the field: read from its mode.
TIERS = {"scope": "smoke", "case": "smoke", "claim": "smoke", "redarm": "smoke", "all": "complete", "changed": "changed"}
NAME_RE = re.compile(r"^[a-z][a-z0-9_]*$")
ID_RE = re.compile(r"^[\w./@+-]+$")             # a case id lands in a command: no space, no shell character
# `--case` takes an id, or `<file>:<line>` - the tests declared on that line (Playwright's own form; a `describe` line,
# every test under it; MV-31). The line is digits >= 1 at the very end: `C:\...` (a backslash) and `C:/...` (no digits
# after the colon) are no case, so a drive letter is never read as a line. Every id ID_RE takes, CASE_RE takes as is.
CASE_RE = re.compile(r"^[\w./@+-]+(?::[1-9][0-9]{0,6})?$")
LINE_RE = re.compile(r":[1-9][0-9]{0,6}$")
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
            "adapter_vars", "scratch_keep", "harness"}
SCOPE_KEYS = {"cmd", "cases", "cases_cmd", "case_cmd", "placeholder", "parse", "regex", "count",
              "expected", "exclusive", "timeout_s", "cwd", "paths", "box", "plants", "free_ports", "good", "rerun",
              "outside", "arms_at_once", "manual", "scratch_include", "seed", "needs", "teardown", "holds"}
RUN_ENV = "PB_RUN"                                       # one token per command started: launch.py records it (MV-8, M0-D71)
TEARDOWN_S = 120                                         # a scope's `teardown`, run after the runner killed its command
NEED_KEYS = {"port", "path", "fix"}                      # a scope's `needs` entry (M1-T37h, N-20): what must hold to start
NOTE_KEYS = ("note", "desc", "why", "hint", "reason")    # and any `_` key: a note - read, never acted on
SPEC_KEYS = ("cmd", "cases", "cases_cmd", "case_cmd", "parse", "regex", "count", "expected", "cwd", "good")
PLANT_KEYS = {"id", "patch", "case", "args", "targets", "cmd", "expected"}
PLANT_ENV = "PB_PLANT"                                   # "1" in a plant arm's scope command only (census L-140)
SRC_ENV = "PB_SRC_ROOT"                                  # the tree under test, every scope and plant command (M1-T37i, L-42)
STOP_SIGNALS = ("SIGINT", "SIGTERM", "SIGHUP")           # one stop path (M1-T37i, L-41, L-45): `on_signal`
THREAD_VARS = ("OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS", "NUMEXPR_NUM_THREADS")  # an arm's share (L-47)
STALE = "stale - {why} - refused, never armed: re-cut it on the code as it reads now"   # N-12's words (plants.py's too)
SCHEDULE_KEYS = ("arms_at_once", "teardown", "holds")  # how a campaign is scheduled, what cleans up after a killed
                                                         # command (MV-8), the outside resource a scope holds (MV-34) -
                                                         # never what a check or plant is: no key reads them
NOT_TAKEN = {   # forms a project holds that the annex does not take (DEC-8, M1-TJ1): the scope NOT RUN, named
    "before_parallel": "`before_parallel` is not taken (DEC-8: one project's form) - make the build it orders a scope "
                       "of its own, or keep the project's runner",
    "redarm_jobs": "`redarm_jobs` is spelt `arms_at_once` here (DEC-8)",
    "owner": "`owner` is spelt `manual: \"<lane>\"` here (DEC-8)",
    "all": "`all: false` is spelt `manual: \"<lane>\"` here (DEC-8)"}
PLANT_FORM = ("a plant is {\"id\": \"<plant>\", \"patch\": \"<patch file or command>\"[, \"case\": \"<one case id>\""
              "[, \"args\": \"<added to its case's command>\"]]"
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
         "harness": "`carry`: no pass is carried past an edited script of the harness",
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
HEARTBEAT_S = 30                                         # a piped run's `progress: still running` after this silence (item 4)
PIPE = None                                              # this call's plain progress lines (`Pipe`), set by `main`; None: none
PIPE_CLOCK = time.monotonic                              # the selftest's seams: the clock the heartbeat reads,
PIPE_POLL_S = 1.0                                        # and the seconds between its looks
WIN32_LOAD_WINDOW_S = 0.25                               # the GetSystemTimes window, never inside `seconds`
DEFAULT_LOAD_K = 0.15                                    # seconds / (1 + k x load / cpus): the fleet's median, M0-T64d
TR_LOOPS = 3                                             # the TR line reads the median of a box's last 3 counted loops
LOCK = threading.Lock()
LIVE_LOCK = threading.RLock()                            # the live commands and STOP; re-entrant: a handler runs in the thread it interrupts
LIVE = set()                                             # every command this run started and has not yet seen end (Popen)
STOP = threading.Event()                                 # set once, by `on_signal`: no command or arm starts after it
STOPPED_BY = []                                          # [the signal's name] - the first one only
CUT = set()                                              # the copies of the arms a campaign ended (cause 3): nothing starts in them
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
    if "teardown" in s and not (isinstance(s["teardown"], str) and s["teardown"].strip()):
        out.append("`teardown` is a command")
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
    if "holds" in s and not (isinstance(s["holds"], str) and s["holds"].strip()):
        out.append("`holds` names the one outside resource it holds while it runs - a non-empty string")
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
        elif "args" in p and not ("case" in p and isinstance(p["args"], str) and p["args"].strip()):
            out.append(f"plant `{p['id']}`: `args` is a non-empty string added to the command of its `case` (MV-32) - "
                       f"a plant with no `case` narrows by its own `cmd`")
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
    hs = man.get("harness", [])
    if not isinstance(hs, list) or not all(isinstance(p, str) and not path_error("x", p) for p in hs):
        errs["harness"] = "`harness` is a list of paths: the scripts that start a check and grade nothing"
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


LOGS_ROOT = None        # `--logs-root` (M1-D41, X-4): the checkout whose <logs_dir> holds this call's records - None: the root's own


def logs_of(man, root):
    """<root>/<logs_dir> - refused, named, when `logs_dir` is no path this runner can use: every run opens its
    logs and appends its record there, and `report` reads them there. A scratch copy's call carries `--logs-root`
    (M1-D41, X-4): the same `<logs_dir>` under the main checkout, so the copy's start, claim, `arm owed` and pass
    lines, each scope's log and the progress file leave with no copy and the V's `--phase` reads them."""
    why = top_errors(man).get("logs_dir")
    if why:
        raise Refused(f"NOT RUN ({why}) - every run opens its logs and appends its record there: nothing ran")
    return Path(LOGS_ROOT or root) / man.get("logs_dir", "logs")


def inside(path, root):
    """True when `path` is `root` or lies under it (by absolute spelling; another drive is outside)."""
    a, b = os.path.abspath(str(path)), os.path.abspath(str(root))
    try:
        return os.path.commonpath([a, b]) == b
    except ValueError:
        return False


def tree_logs(man, root, logs):
    """The logs folder the tree's walk holds out: `logs` where it lies in the tree; where `--logs-root` put the records
    in another checkout, the tree's own `<logs_dir>` - the walk never lists it, whatever a copy holds there."""
    return Path(logs) if inside(logs, root) else Path(root) / man.get("logs_dir", "logs")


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
                and r.get("mode") not in ("case", "redarm", "carry") and r.get("case") is None):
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
        if STOP.is_set() or getattr(proc, "pb_root", None) in CUT:
            return False
        LIVE.add(proc)
        return True


def live_drop(proc):
    with LIVE_LOCK:
        LIVE.discard(proc)


def arm_key(path):
    """The key a command started in a copy is tracked by (`pb_root`, `CUT`): the copy's path, absolute and case-folded
    where the file system folds case."""
    return os.path.normcase(os.path.abspath(str(path)))


def started_in(proc, path):
    """`proc` tagged with the copy it runs in (cause 3): what `cut_arms` stops it by. -> proc."""
    proc.pb_root = arm_key(path)
    return proc


def not_started(proc=None, path=None):
    """Why a command was refused its start: its arm's campaign ended (cause 3), else the run's stop signal."""
    key = getattr(proc, "pb_root", None) if path is None else arm_key(path)
    return "the campaign ended" if key in CUT else stop_note()


def cut_arms(paths):
    """Stop the arms whose copies are `paths` - their campaign ended (cause 3, `arm_stops`): no command starts in them
    after this call, and every live group started in them is stopped as `stop_live` stops one - never another arm's,
    another campaign's or a process this run did not start."""
    keys = {arm_key(p) for p in paths}
    with LIVE_LOCK:
        CUT.update(keys)
        procs = [p for p in LIVE if getattr(p, "pb_root", None) in keys and p.poll() is None]
    stop_groups(procs)


def stop_live():
    """Stop every command the run still has live - the process GROUPS it started, never another process: SIGINT to
    each at once, SIGKILL to what is still there after the grace (all of them side by side, so the stop takes the grace
    once, never once per command). The foreign sleeper beside the run is in none of them (M1-T37i, census L-41)."""
    with LIVE_LOCK:
        procs = [p for p in LIVE if p.poll() is None]
    stop_groups(procs)


def stop_groups(procs):
    """`stop_live`'s stop of these commands' groups, side by side: the grace taken once. Each is marked `pb_killed`
    first: its own `run_command` then runs the scope's `teardown` (MV-8) - a command that ended on its own never is."""
    for p in procs:
        p.pb_killed = True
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
    CUT.clear()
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
        return (f"{self.name:<{w}}{f'{self.passed}/{self.failed}/{self.skipped}':<10}{duration_text(self.seconds):>9}  "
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
        run = f"{os.getpid()}.{PART[0]}.{os.urandom(4).hex()}"   # this command's token: what it starts is recorded under it
        with open(sr.log, "a", encoding="utf-8") as fh:
            fh.write(f"== {stamp()} {label} · task {task} · box {box} :: {cmd}\n")
    env = dict(os.environ if env is None else env, **{RUN_ENV: run})
    t0, rc, note, timed_out, out, killed, down = time.monotonic(), None, None, False, "", False, ""
    busy = [p for p in spec.get("free_ports", []) if port_open(p)]
    if STOP.is_set() or arm_key(root) in CUT:
        note = f"not started: {not_started(path=root)}"           # no command starts after a stop (census L-41, L-45, cause 3)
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
                            if not live_add(started_in(proc, root)):   # stopped between the check and the start
                                stop_tree(proc)
                                note = f"not started: {not_started(proc)}"
                            else:
                                try:
                                    rc = proc.wait(timeout=float(spec.get("timeout_s", 900)))
                                except subprocess.TimeoutExpired:
                                    timed_out = killed = True
                                    stop_tree(proc)
                        finally:                                   # an exception here (the stop signal's) leaves no group behind
                            if proc.poll() is None:
                                killed = True
                                stop_tree(proc)
                            live_drop(proc)
                            killed = killed or getattr(proc, "pb_killed", False)   # the run's stop, or its arm's cut
                            if killed and spec.get("teardown"):    # what it started outside its own tree (MV-8, M0-D71)
                                down = teardown(label, spec, root, man, env, case)
                if STOP.is_set() and rc is not None and note is None:
                    note = stop_note()                             # a command this run's stop ended: not a verdict of its own
            except Interrupted:                                    # the stop signal, in the main thread: the block still joins
                with contextlib.suppress(OSError):
                    out = part.read_bytes().decode("utf-8", "replace").replace("\r\n", "\n")
                joined(sr, label, None, stop_note(), False, time.monotonic() - t0, out, down)
                raise
            finally:                                               # the part file is this run's own: joined below, never left
                with contextlib.suppress(OSError):
                    out = part.read_bytes().decode("utf-8", "replace").replace("\r\n", "\n")
                with contextlib.suppress(OSError):
                    part.unlink()
    secs = time.monotonic() - t0
    joined(sr, label, rc, note, timed_out, secs, out, down)
    return rc, out, secs, note, timed_out


def joined(sr, label, rc, note, timed_out, secs, out, down=""):
    """The command's block in its scope's log: its end line, then what it printed, then its teardown's block."""
    crash = crash_of(rc)
    with LOCK, open(sr.log, "a", encoding="utf-8") as fh:
        fh.write(f"-- {label} · exit={'timeout' if timed_out else note or rc} · {secs:.2f} s\n"
                 + (f"(died of a native fault: {crash})\n" if crash else "")
                 + out + ("\n" if out and not out.endswith("\n") else "") + "\n" + down)


def teardown(label, spec, root, man, env, case):
    """The scope's `teardown`, once the runner killed its command (its timeout, the run's stop, its arm's cut) - MV-8,
    M0-D71. A command that started a service in a process group of its own (launch.py's) leaves it outside the tree
    the runner stops: on Windows `taskkill /T` walks parents, and the service's, `launch.py start`, has exited; on POSIX
    the service's own session is no group of the command's. The teardown runs where the command ran, with its
    environment and its `PB_RUN` token, so it stops only what that command started (`launch.py stop <svc> --same-run`).
    -> its block for the scope's log; it never changes the verdict (a killed command's scope is NO-GO already) and it is
    no part of the scope's pass key (`spec_hash` reads `SPEC_KEYS`): a key that only cleans up defines no pass."""
    t0, cmd = time.monotonic(), spec["teardown"]
    try:
        argv = argv_of(cmd, man, root, case)
        done = subprocess.run(argv, cwd=str(Path(root) / spec.get("cwd", ".")), env=env, stdin=subprocess.DEVNULL,
                              stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=TEARDOWN_S, **new_group())
        end, said = f"exit={done.returncode}", done.stdout.decode("utf-8", "replace").replace("\r\n", "\n")
    except subprocess.TimeoutExpired as exc:
        end, said = f"exit=timeout after {TEARDOWN_S} s", (exc.stdout or b"").decode("utf-8", "replace")
    except (OSError, ValueError) as exc:
        end, said = f"not started: {exc}", ""
    return (f"-- {label} (teardown) · {end} · {time.monotonic() - t0:.2f} s :: {cmd}\n"
            + said + ("\n" if said and not said.endswith("\n") else "") + "\n")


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
    """{label: Est} - what each unit still to run will take, as the basis chain reads it (`scope_est`, item 5): this box's
    last whole run of its scope (that record's scope seconds over the cases it ran, one command when it lists none), else
    another box's, else a thin basis - always a number. A case this box last ran alone (`--case`) reads that run's own
    seconds, never spread over its scope's other cases. Display only: read after the scopes are chosen; `--eta` reads the
    same (M1-T68, M1-T81)."""
    runs, one, count = whole_runs(logs), last_runs(logs, box, alone=True), {}
    for sr, *_ in todo:
        count[sr.name] = count.get(sr.name, 0) + 1
    out = {}
    for sr, label, _cmd, val in todo:
        a = one.get((sr.name, unit_case(sr.name, label, val)))
        out[label] = (Est(a["seconds"], "own", f"last `--case` run of {label} on {box} ({str(a.get('_ts'))[:10]})", "", box,
                          str(a.get("_ts"))[:10]) if a else scope_est(runs, box, sr.name, sr.spec, count[sr.name]))
    return out


def last_runs(logs, box, alone=False):
    """{scope: its entry in this box's newest record that ran it whole} - a run of the tree, never a red arm's; with
    `alone`, {(scope, case): its entry in the newest `--case` run of that case}."""
    last = {}
    for r in records_in(Path(logs) / "loop_times.jsonl")[1]:
        if r.get("box") != box or r.get("mode") == "redarm" or ("case" in r) != alone:
            continue
        for name, e in r["scopes"].items():
            if isinstance(e, dict) and e.get("verdict") in ("GO", "NO-GO") and entry_num(e, "seconds") is not None:
                last[(name, r["case"]) if alone else name] = dict(e, _ts=r.get("ts"))
    return last


# ---- an estimate is a number, its basis named in one line (item 5, m1_contrat.md §14.3) ----------------------------------
Est = collections.namedtuple("Est", "secs kind detail why src date", defaults=("", "", ""))
EST_KINDS = ("own", "other", "mean", "similar", "bound")      # the basis, first that holds - and the last three are thin
THIN_KINDS = EST_KINDS[2:]


def whole_runs(logs):
    """{scope: [(ts, box, entry)]} - every whole run of the tree on any box, oldest first (never a red arm's, never a
    `--case` run): what an estimate on another box, or for a scope this box never ran, is read from."""
    out = {}
    for r in records_in(Path(logs) / "loop_times.jsonl")[1]:
        if r.get("mode") == "redarm" or "case" in r:
            continue
        for name, e in r["scopes"].items():
            if isinstance(e, dict) and e.get("verdict") in ("GO", "NO-GO") and entry_num(e, "seconds") is not None:
                out.setdefault(name, []).append((str(r.get("ts") or ""), r.get("box"), e))
    return out


def run_cases(e):
    """How many cases an entry's run ran (a case reused ran none); one command counts one."""
    return max(1, len(e.get("case_go") or {}) + len(e.get("case_red") or []) - len(e.get("reused") or {}))


def scope_est(runs, box, name, spec, n=1):
    """The price of ONE unit of scope `name` (`n` of them to run), as `Est`: the first basis that holds, never `first run`,
    never a guess - this box's last whole run of the scope (`own`) · another box's (`other`, named) · the mean case time of
    this box's last runs (`mean`, thin) · the scope nearest by name (`similar`, thin) · the scope's `timeout_s` as its whole,
    spread over its `n` units (`bound`, thin: nothing is on record on any box)."""
    mine = runs.get(name) or []
    for kind, pool in (("own", [x for x in mine if x[1] == box]), ("other", [x for x in mine if x[1] != box])):
        if pool:
            ts, b, e = pool[-1]
            return Est(entry_num(e, "seconds") / run_cases(e), kind, f"last run of {name} on {b} ({ts[:10]})"
                       + (", not this box" if kind == "other" else ""), "", b, ts[:10])
    why = f"no record of {name} on any box"
    here = [[x for x in v if x[1] == box][-1][2] for v in runs.values() if any(x[1] == box for x in v)]
    if here:
        per = sum(entry_num(e, "seconds") for e in here) / sum(run_cases(e) for e in here)
        return Est(per, "mean", f"the mean case time {duration_text(per)} of {len(here)} scope(s)' last runs on {box}", why, box)
    near = difflib.get_close_matches(name, [k for k in runs if k != name], 1, 0.3)
    if near:
        pool = runs[near[0]]
        ts, b, e = ([x for x in pool if x[1] == box] or pool)[-1]
        return Est(entry_num(e, "seconds") / run_cases(e), "similar",
                   f"{near[0]}'s last run on {b} ({ts[:10]}), the scope nearest {name} by name", why, b, ts[:10])
    t = spec.get("timeout_s", 900) if isinstance(spec, dict) and is_num(spec.get("timeout_s", 900)) else 900
    return Est(t / max(1, n), "bound", f"{name}'s timeout of {duration_text(t)} as its whole, over {max(1, n)} unit(s)",
               "nothing on record on any box, the timeout is the most it may take")


def basis_phrase(ests, box):
    """The one line that names what an estimate was read from: `basis: <what was measured> on <box>`, or - when any unit
    is priced from something other than its own scope's record - `thin basis: <what it is read from> (<why thin>)`.
    Each kind names its records (box and date); more than two records of a kind are counted, with their dates' range."""
    parts, whys = [], []
    for kind in EST_KINDS:
        g = [e for e in ests if e.kind == kind]
        if not g:
            continue
        ds = sorted({e.detail for e in g})
        if len(ds) > 2 and kind in ("own", "other"):
            dates = sorted(e.date for e in g if e.date)
            srcs = ", ".join(sorted({e.src for e in g}))
            parts.append(f"{len(g)} units from {len(ds)} last-run records on {srcs} ({dates[0]} to {dates[-1]})"
                         + (", not this box" if kind == "other" else ""))
        else:
            parts.append("; ".join(ds[:2]) + (f" and {len(ds) - 2} more" if len(ds) > 2 else ""))
        whys += [e.why for e in g if e.why]
    if not parts:
        return f"basis: nothing to run on {box}"
    thin = any(e.kind in THIN_KINDS for e in ests)
    return ("thin basis: " if thin else "basis: ") + "; ".join(parts) + (f" ({'; '.join(sorted(set(whys)))})" if thin else "")


def eta_phrase(secs, ests, box):
    """`~<duration> — basis: ...` / `~<duration> — thin basis: ...` (§14.3): the one shape every estimate prints."""
    return f"~{duration_text(secs or 0)} — {basis_phrase(ests, box)}"


def clean_seconds(logs, box, name, jobs):
    """Seconds of a red arm's clean copy at `jobs` (cause 5): this box's last whole run of the scope (`last_runs`) - its
    cases' seconds, summed as that run recorded them, over the cases it ran (`case_go` + `case_red`, less the `reused`),
    priced for every case the run listed, pooled at the jobs the clean arm runs its cases at (`arm_jobs`, cause 1): the
    way the scope runs on the tree, never spread over the campaign's other arms. None where this box has no whole run."""
    e = last_runs(logs, box).get(name)
    return None if e is None else clean_from(e, jobs)


def clean_from(e, jobs):
    """A scope's whole-run entry priced as a red arm's clean copy at `jobs` (see `clean_seconds`)."""
    total = len(e.get("case_go") or {}) + len(e.get("case_red") or []) or 1
    ran = max(1, total - len(e.get("reused") or {}))
    return pool_seconds([entry_num(e, "seconds") / ran] * total, jobs)


def plant_arms(logs, box, name):
    """({plant id: seconds of its last arm}, {every id an arm ran}) of the scope's red-arm campaigns on this box, each
    plant read at the newest campaign that armed it (RED, GREEN or ERROR): the cheapest of its `failed_in` seconds - the
    case its arm runs first and goes red in (`redarm`) - or none where that record kept no seconds (cause 5)."""
    own, seen = {}, set()
    for r in green_recs(logs):
        e = (r.get("scopes") or {}).get(name) if r.get("mode") == "redarm" and r.get("box") == box else None
        if not isinstance(e, dict):
            continue
        for i, v in (e.get("plants") or {}).items():
            if v not in ("RED", "GREEN", "ERROR") or i in seen:
                continue
            seen.add(i)
            secs = ((e.get("failed_in") or {}).get(i) or {}).get("seconds")
            vals = [x for x in secs.values() if is_num(x)] if isinstance(secs, dict) else []
            if vals:
                own[i] = min(vals)
    return own, seen


def arm_book(logs, name):
    """[(ts, box, plant id, seconds or None)] - every arm of the scope's campaigns that reached RED, GREEN or ERROR, on any
    box, newest first (`plant_arms`' own reading, with the record each came from): the cheapest of its `failed_in` seconds."""
    out = []
    for r in green_recs(logs):
        e = (r.get("scopes") or {}).get(name) if r.get("mode") == "redarm" else None
        for i, v in ((e.get("plants") or {}).items() if isinstance(e, dict) and isinstance(e.get("plants"), dict) else ()):
            if v in ("RED", "GREEN", "ERROR"):
                secs = ((e.get("failed_in") or {}).get(i) or {}).get("seconds")
                vals = [x for x in secs.values() if is_num(x)] if isinstance(secs, dict) else []
                out.append((str(r.get("ts") or ""), r.get("box"), i, min(vals) if vals else None))
    return out


def clean_est(logs, box, name, jobs, spec=None):
    """A red arm's clean copy, as `Est` (item 5): this box's last whole run of the scope (`clean_seconds`), else another
    box's, else the scope's per-case price (`scope_est`) over the cases its manifest lists - always a number."""
    runs, secs = whole_runs(logs), clean_seconds(logs, box, name, jobs)
    mine = [x for x in runs.get(name, ()) if x[1] == box]
    if secs is not None:
        ts = mine[-1][0][:10] if mine else ""
        return Est(secs, "own", f"last whole run of {name} on {box} ({ts})", "", box, ts)
    away = [x for x in runs.get(name, ()) if x[1] != box]
    if away:
        ts, b, e = away[-1]
        return Est(clean_from(e, jobs), "other", f"last whole run of {name} on {b} ({ts[:10]}), not this box", "", b, ts[:10])
    cases = (spec or {}).get("cases") if isinstance(spec, dict) else None
    n = len(cases) if isinstance(cases, (dict, list)) and cases else 1
    u = scope_est(runs, box, name, spec, n)
    return u._replace(secs=pool_seconds([u.secs] * n, jobs), detail=f"the clean copy of {name}: {u.detail} x {n} case(s)")


def plant_est(logs, box, name, pid, own, mean, spec, runs, book):
    """One plant's arm, as `Est`: its own last arm on this box (`own`, `plant_arms`), the same plant's on another box, the
    mean of the scope's plant arms on this box (thin), else one case of the scope as `scope_est` reads it (thin)."""
    def hit(here):
        return next(((t, b, x) for t, b, i, x in book if i == pid and x is not None and (b == box) == here), None)
    if pid in own:
        ts = (hit(True) or ("", 0, 0))[0][:10]
        return Est(own[pid], "own", f"plant {pid}'s last arm on {box} ({ts})", "", box, ts)
    if (h := hit(False)) is not None:
        return Est(h[2], "other", f"plant {pid}'s last arm on {h[1]} ({h[0][:10]}), not this box", "", h[1], h[0][:10])
    why = f"no arm of plant {pid} with seconds on record"
    if mean is not None:
        return Est(mean, "mean", f"the scope's mean plant arm on {box}", why, box)
    u = scope_est(runs, box, name, spec, 1)
    return u._replace(kind="mean" if u.kind in ("own", "other") else u.kind, why=why,
                      detail=f"one case of {name}: {u.detail}")


def campaign_price(logs, box, name, jobs, workers, with_clean, armed, spec=None, narrow=()):
    """What a red-arm campaign of the scope costs -> {secs, thin, est: {"clean" | "plant <id>": seconds}, ests: {the same
    keys: Est}}. The clean arm, where one runs, at its scope's last whole run (`clean_est`); each plant `armed` (its ids)
    at its own last arm (`plant_est`); the plants pooled at `workers` (`pool_seconds`), the campaign the clean arm's
    seconds plus theirs: the clean arm runs alone before them (`arm_waves`, MV-6). Every arm has a number and the basis it was
    read from, `thin` the count read from something other than the arm's own record (item 5: never `first run`). `narrow`:
    [(label, plant id)] - each narrowed command's own clean (MV-32), pooled with the plants at that plant's price."""
    own, _seen = plant_arms(logs, box, name)
    mean = sum(own.values()) / len(own) if own else None
    runs, book = whole_runs(logs), arm_book(logs, name)
    ests = {"clean": clean_est(logs, box, name, jobs, spec)} if with_clean else {}
    for i in armed:
        ests[f"plant {i}"] = plant_est(logs, box, name, i, own, mean, spec, runs, book)
    for label, i in narrow:
        ests[label] = plant_est(logs, box, name, i, own, mean, spec, runs, book)
    plants = [e.secs for k, e in ests.items() if k != "clean"]
    clean = ests["clean"].secs if "clean" in ests else 0.0
    secs = (pool_seconds(plants, workers) if workers > 1 else sum(plants)) + clean
    return {"secs": secs, "thin": sum(e.kind in THIN_KINDS for e in ests.values()),
            "est": {k: e.secs for k, e in ests.items()}, "ests": ests}


def schedule_order(todo, est):
    """The order the shared units are SUBMITTED in - longest first (census L-32). A pool's end is bounded by
    `max(longest unit, total / workers)`: submitting in manifest order started the longest scope last and left the loop
    well above that bound. `est`: {label: seconds or None} (`unit_estimates`). A unit with no record sorts first, so a
    new scope is never starved; ties keep the manifest's order (the sort is stable). Only the submission moves: the
    lines, the record and the verdict stay in declared order."""
    return sorted(todo, key=lambda u: (est.get(u[1]) is not None, -(est.get(u[1]) or 0.0)))


def side_by_side(units, jobs, one, holds=lambda u: None):
    """Run `one` over `units`, up to `jobs` at a time, each worker taking the first unit left in their order (the order
    `schedule_order` gave) - but never two units that hold the same outside resource at once (a scope's `holds`, v13.1,
    MV-34, from a project's M0-D27: two scopes that each run a program on one controller, each refusing where the other's
    runs). A worker skips a unit whose resource a running unit holds and takes the next; it waits only when every unit
    left is held, and a held unit's end wakes it: the run ends whatever the count of holders against the jobs. The
    exclusion is between this run's own units - never a wait on the resource's own state: a program someone else left
    there is the scope's own refusal, NOT RUN, never waited out. Every unit of a holding scope holds it: its cases too."""
    pending, busy, cv = list(units), set(), threading.Condition()

    def worker():
        while True:
            with cv:
                while True:
                    if not pending:
                        return
                    u = next((x for x in pending if not holds(x) or holds(x) not in busy), None)
                    if u is not None:
                        break
                    cv.wait()
                pending.remove(u)
                h = holds(u)
                if h:
                    busy.add(h)
            try:
                one(u)
            finally:
                with cv:
                    busy.discard(h)
                    cv.notify_all()

    n = max(1, min(int(jobs), len(pending)))
    with ThreadPoolExecutor(max_workers=n) as pool:
        for f in [pool.submit(worker) for _ in range(n)]:
            f.result()


def unit_holds(u):
    """The outside resource a unit of `run_scopes` holds while it runs - its scope's `holds` - or None."""
    h = u[0].spec.get("holds")
    return h if isinstance(h, str) and h.strip() else None


def duration_text(s):
    """The one formatter of a duration a person reads (`m1_contrat.md` §14.3, item 3): `<s> s` under a minute (`2.39 s`
    under ten, `45 s` from ten), `<m> min` from a minute (rounded half up: 59.5 s is `1 min`), `<h> h <mm> min` from an
    hour (`1 h 05 min`); a ratio with no seconds (`nan`) is `n/a`. Display only: the records, `--json`, a log's block
    line and every comparison keep the seconds - a figure is compared as seconds, never as this text."""
    try:
        s = float(s or 0)
    except (TypeError, ValueError):
        return "n/a"
    if s != s:
        return "n/a"
    s = max(0.0, s)
    if s < 59.5:
        return f"{s:.2f} s" if s < 9.995 else f"{s:.0f} s"
    m = int(s / 60 + 0.5)
    return f"{m} min" if m < 60 else f"{m // 60} h {m % 60:02d} min"


class Pipe:
    """A call whose output is not a terminal - an agent's call, `tee`, a log - is never silent (m1_contrat.md §14.3,
    item 4, the lead's R2 at M1-TJ2, reversing DEC-10's pipe reading): whole plain lines on stderr, never a carriage
    return - `progress: scope ...` as each scope ends (`run_scopes`), `progress: campaign ...` as each red-arm campaign
    ends (`redarm`), and `progress: still running <what> · elapsed <duration> · ETA ~<duration>` when nothing was
    printed for `HEARTBEAT_S` seconds, <what> the newest `Live` open (`doing`), else the call. `main` opens one per call
    (`pipe_for`) and stops it before the counts line, so the counts line and the verdict stay last and no line is
    written after them: `stop` turns it off under its lock, then joins the heartbeat's thread. `--json` and
    `--no-progress` open none; on a terminal the live line stands alone, unchanged. Display only, never the record."""

    def __init__(self, stream, what, clock=None, every=None):
        self.stream, self.what = stream, what
        self.clock = clock or PIPE_CLOCK
        self.every = HEARTBEAT_S if every is None else every
        self.t0 = self.last = self.clock()
        self.lives, self.lock, self.halt, self.thread, self.on = [], threading.Lock(), threading.Event(), None, True

    def say(self, text):
        """One whole line, `progress: ` first; False once stopped - nothing is written after `stop`."""
        with self.lock:
            if not self.on:
                return False
            with contextlib.suppress(OSError, ValueError):
                self.stream.write(f"progress: {text}\n")
                self.stream.flush()
            self.last = self.clock()
            return True

    def elapsed(self):
        return duration_text(self.clock() - self.t0)

    def enter(self, live):
        with self.lock:
            self.lives.append(live)

    def leave(self, live):
        with self.lock:
            if live in self.lives:
                self.lives.remove(live)

    def beat(self):
        """One look: the heartbeat line when nothing was printed for `every` seconds -> True if it printed."""
        with self.lock:
            if not self.on or self.clock() - self.last < self.every:
                return False
            live = self.lives[-1] if self.lives else None
        if live is None:
            what, eta = self.what, f"~{duration_text(self.clock() - self.t0)} — thin basis: as long again as the time so far (no unit is open yet)"
        else:
            with live.lock:
                what, eta = live.doing(), live.eta_phrase()
        return self.say(f"still running {what} · elapsed {self.elapsed()} · ETA {eta}")

    def start(self):
        def look():
            while not self.halt.wait(PIPE_POLL_S):
                self.beat()
        self.thread = threading.Thread(target=look, name="pb-heartbeat", daemon=True)
        self.thread.start()
        return self

    def stop(self):
        with self.lock:
            self.on = False
        self.halt.set()
        if self.thread is not None:
            self.thread.join(5)


def pipe_for(what, as_json):
    """This call's `Pipe`, started - or None: `--json` (one JSON object, nothing else), `--no-progress`, or a terminal."""
    if not PROGRESS or as_json or getattr(sys.stderr, "isatty", lambda: False)():
        return None
    return Pipe(sys.stderr, what).start()


class Live:
    """The running test on ONE line of a terminal's stderr, overwritten in place (`\\r`, never a newline): the
    units done of the total, the one running (+ how many more), the time spent and an ETA - the units left, each
    at its last recorded seconds on this box (a unit with none: the mean of those done so far), over the workers
    in use. Cleared when the run ends, so only the run's last lines stay on the screen. Display only; Live itself
    never writes to a stream that is not a terminal (`tee`, a log, a pipe) - no carriage return there; `--no-progress`
    writes nothing anywhere. `clock` and `stream` are the selftest's seams.
    `pipe` (M1-T80, item 4): the call's `Pipe` where its output is not a terminal - this Live is what its heartbeat
    names while it lasts (`doing`, `eta`), and `run_scopes` prints a scope's `progress:` line through it.
    `path` (M1-T68): the same text in `<logs>/<task>.progress`, whatever the stream - what an agent whose call is piped
    reads to say where a run is - rewritten at each unit's start and end and every `PROGRESS_FILE_S` seconds, removed
    when the run ends; never a log, never the record. `head` leads the text (`redarm <scope>: `); `show` False: no line,
    no file, no pipe (a red arm's own run inside its campaign).
    `basis` (M1-T81, item 5): the line naming what the estimate was read from (`basis_phrase`) - the ETA always prints
    `~<duration> — <basis>`, never `?`: a unit with no figure takes the mean of those done, and with none done yet the
    time so far over the units left (`thin basis`)."""

    def __init__(self, total, est, jobs, stream=None, clock=time.monotonic, width=None, path=None, head="", show=True,
                 basis=None):
        self.stream = stream if stream is not None else sys.stderr
        self.on = bool(show and PROGRESS and total and getattr(self.stream, "isatty", lambda: False)())
        self.path = Path(path) if show and path and total else None
        self.pipe = PIPE if show and PROGRESS and total else None
        self.total, self.est, self.jobs, self.clock, self.width = total, est, max(1, jobs), clock, width
        self.t0, self.running, self.done_s, self.shown, self.lock = clock(), {}, {}, 0, threading.Lock()
        self.stop, self.head, self.basis = threading.Event(), head, basis
        self.ticker = None

    def over(self):
        """The units running past their own estimate (M1-D48, X-59): the figure is spent, so what is left of them is not
        `estimate - time so far` (a floor of zero, `ETA ~0.00 s` with a unit still running) - item 5's fallback reads
        them, `as long again as the time so far`."""
        now = self.clock()
        mean = sum(self.done_s.values()) / len(self.done_s) if self.done_s else None
        out = []
        for label, t in self.running.items():
            x = self.est.get(label) if self.est.get(label) is not None else mean
            if label not in self.done_s and x is not None and now - t >= x:
                out.append(label)
        return out

    def eta(self):
        """seconds left, or None when no unit has a recorded or a measured time to go on"""
        now, mean = self.clock(), (sum(self.done_s.values()) / len(self.done_s) if self.done_s else None)
        labels = [label for label in self.est if label not in self.done_s]
        left = [(self.est.get(label) if self.est.get(label) is not None else mean) for label in labels]
        if not left:
            return 0.0
        if any(x is None for x in left):
            return None
        spent = {label: now - t for label, t in self.running.items()}
        work = sum((spent[label] if label in spent and spent[label] >= x else max(0.0, x - spent.get(label, 0.0)))
                   for label, x in zip(labels, left))        # past its figure: as long again as the time so far
        return work / min(self.jobs, len(left))

    def eta_phrase(self):
        """`~<duration> — basis: ...` (item 5): the recorded seconds, else the mean of the units done, else the time so
        far over the units left - a number each time, its basis named. A unit running past its figure reads as long
        again as the time so far (M1-D48); nothing left reads `basis: nothing to run on <box>`, the one `~0.00 s`."""
        eta = self.eta()
        left = [label for label in self.est if label not in self.done_s]
        if not left:
            return f"~{duration_text(0.0)} — basis: nothing to run on {this_box()}"
        if eta is None:
            spent = self.clock() - self.t0
            return (f"~{duration_text(spent * len(left) / min(self.jobs, max(1, len(left))))} — thin basis: the time so far "
                    f"x the {len(left)} unit(s) left (nothing has ended, none has a record)")
        over = self.over()
        if over:
            return (f"~{duration_text(eta)} — thin basis: as long again as the time so far for the {len(over)} unit(s) "
                    f"running past their estimate")
        if any(self.est.get(label) is None for label in left):
            return (f"~{duration_text(eta)} — thin basis: the mean of the {len(self.done_s)} unit(s) done for "
                    f"{sum(self.est.get(label) is None for label in left)} with no record")
        return f"~{duration_text(eta)} — " + (self.basis or f"basis: each unit's last recorded seconds on {this_box()}")

    def text(self):
        names = sorted(self.running, key=self.running.get)
        what = (names[0] + (f" +{len(names) - 1}" if len(names) > 1 else "")) if names else "..."
        return (f"{self.head}[{len(self.done_s)}/{self.total}] {what} · {duration_text(self.clock() - self.t0)} · "
                f"ETA {self.eta_phrase()}")

    def doing(self):
        """What the heartbeat names (M1-T80): the head and the unit running longest (+ how many more), else the head
        and `[done/total]`."""
        names = sorted(self.running, key=self.running.get)
        what = (names[0] + (f" +{len(names) - 1}" if len(names) > 1 else "")) if names else f"[{len(self.done_s)}/{self.total}]"
        return f"{self.head}{what}"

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
        if self.on or self.path or self.pipe:
            with self.lock:
                self.running[label] = self.clock()
                self.draw()
                self.put()

    def end(self, label):
        if self.on or self.path or self.pipe:
            with self.lock:
                t = self.running.pop(label, None)
                self.done_s[label] = 0.0 if t is None else self.clock() - t
                self.draw()
                self.put()

    def begin(self):                                   # the line is redrawn each second, the file every 5 s
        if self.pipe:
            self.pipe.enter(self)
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
        if self.pipe:
            self.pipe.leave(self)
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
    return rel(tree_logs(man, root, logs), root).rstrip("/") + "/", rel(ap, root) if ap is not None else None


def is_held(p, held):
    logs, anchor = held
    return p == anchor or p.startswith(logs)


def extra_files(root, man, logs):
    """Every file under the manifest's `tree_extra` (ignored paths the scopes read), any folder named
    `logs` left out - the runner writes there. None when `tree_extra` is no list of paths (NOT RUN)."""
    if "tree_extra" in top_errors(man):
        return None
    out, logs = [], os.path.abspath(str(tree_logs(man, root, logs)))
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


def suite_hash(man, name, root, logs, was=None):
    """What every case of the scope reads beside its own file, as one hash: its manifest entry (notes, its `plants` -
    a plant's own reach keys it, cause 4 - and its scheduling aside), every file its case commands name, every
    `shared_extra` file. One rule for both readers: the anchor's case
    entries and the key a pass stands on (`green_state`, `case_greens`, the clean proof) read this same suite.
    None when `tree_extra` cannot be read: then no case is vouched for, no pass read."""
    s, extra = man["scopes"][name], shared_extra(man, root, logs)
    if extra is None:
        return None
    parts = [["entry", json.dumps({k: v for k, v in s.items() if not is_note(k) and k not in ("plants",) + SCHEDULE_KEYS},
                                  sort_keys=True)]]
    parts += [[p, hash_as(root, p, was) or "absent"] for p in sorted(named_files(man, root, s) | set(extra))]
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
            if not live_add(started_in(proc, copy)):         # a stopped run starts nothing (census L-41, L-45, cause 3)
                stop_tree(proc)
                return f"the plant's command did not run: {not_started(proc)}"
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


def land_plants(arms, root, man, env, include, keep, workers, tmp, log=None, wrote=None):
    """Cause 3: every function plant of `arms` landed as its arm lands it - a fresh scratch copy of its own
    (`scratch_copy`), its command run there (`plant`: its exit, never a stricter rule - `swap` replaces a first
    occurrence, so an anchor found twice lands as it does in its arm) - `workers` at a time, before any arm, nothing
    recorded. What it wrote (`fn_writes`: none, or a file its `targets` leave out) stays its arm's ERROR, recorded
    and re-armed (M1-D19, M1-T65). A `.patch` / `.diff` plant is read at load (`stale_plants`).
    -> ({plant id: why it cannot land, with its command's output}, the plants landed). Each copy is removed once read;
    `log` gets the landing's one line and each refusal's. `wrote` (cause 4) gets, per plant that lands, ({path: (its
    bytes before, after)} of each file it changed, why that is an ERROR or None - `fn_writes`)."""
    fns, tmp = [a for a in arms if fn_plant(a)], Path(tmp)
    if not fns:
        return {}, 0

    def land(k, arm):
        copy, part, left = tmp / f"land{k}", tmp / f"land{k}.out", []
        try:
            scratch_copy(root, copy, include, keep)
            before = copy_marks(copy) if wrote is not None else None
            err = plant(arm, root, copy, man, env, part)
            if before is not None and not err:               # cause 4: what it changed, its bytes before and after
                moved, werr = fn_writes(arm, before, copy_marks(copy))
                wrote[arm["id"]] = ({q: (short_hash(Path(root) / q), short_hash(copy / q)) for q in moved}, werr)
            out = ""
            with contextlib.suppress(OSError):
                out = part.read_text(encoding="utf-8", errors="replace").split("\n", 1)[-1].strip()
            return None if not err else err + (f" - its output: {out[-400:]}" if out else " - it printed nothing")
        except OSError as exc:
            return f"its throwaway copy cannot be made ({type(exc).__name__}: {exc})"
        finally:
            remove_tree(copy, left)
            with contextlib.suppress(OSError):
                part.unlink()

    t0 = time.monotonic()
    with ThreadPoolExecutor(max_workers=max(1, min(int(workers), len(fns)))) as pool:
        got = dict(zip([a["id"] for a in fns], pool.map(lambda ka: land(*ka), enumerate(fns))))
    bad = {i: w for i, w in got.items() if w}
    if log is not None:
        with LOCK, open(log, "a", encoding="utf-8") as fh:
            fh.write(f"==== {stamp()} landing: {len(fns)} function plant(s), each in a throwaway copy, {workers} at a time - "
                     f"{len(fns) - len(bad)} land, {len(bad)} cannot · {time.monotonic() - t0:.2f} s\n"
                     + "".join(f"  plant {i} cannot land: {w}\n" for i, w in bad.items()))
    return bad, len(fns)


LANDINGS = {}       # cause 4: {(root, tree id, plant, vars, copy rules): its landing} - this process's, never a file


def scope_landing(man, name, root, logs=None, jobs=None, log=None, task="landing", skip=()):
    """Cause 4: every function plant of scope `name` landed as its arm lands it (`land_plants`, cause 3), armed or not:
    what each changed - its bytes before and after - is its reach (`plant_reach`). -> {"bad": {plant id: why it cannot
    land}, "wrote": {plant id: ({path: (before, after)}, why it is an ERROR or None)}, "landed": the function plants,
    "fresh": those landed now, "workers", "seconds": the landing's}. A landing of the same plant on the same tree
    (`tree_id`), vars and copy rules is read from this process's own, never run twice; one that could not land is landed
    again. A landing never counts as a red. `skip` (M1-D45): plants a smoke claim leaves unlanded - touched only through
    a planting script other plants share (`touched_plants` "shared"): no reach, so no proof, so owed to the V's sweep,
    which lands them."""
    s = man["scopes"][name]
    fns = [a for a in s.get("plants") or [] if fn_plant(a) and a.get("id") not in set(skip)]
    out = {"bad": {}, "wrote": {}, "landed": len(fns), "fresh": 0, "workers": 0, "seconds": 0.0}
    if not fns:
        return out
    root = Path(root)
    logs = Path(logs) if logs else logs_of(man, root)
    keep, include = tuple(man.get("scratch_keep") or ()), tuple(s.get("scratch_include") or ()) + seed_files(s, root)
    tree = tree_id(root, man, logs)
    key = lambda a: (os.path.realpath(root), tree, json.dumps(a, sort_keys=True),        # noqa: E731
                     json.dumps(man.get("vars"), sort_keys=True), include, keep)
    with LOCK:
        out["wrote"] = {a["id"]: LANDINGS[key(a)] for a in fns if tree is not None and key(a) in LANDINGS}
    todo = [a for a in fns if a["id"] not in out["wrote"]]
    if todo:
        env = arm_env(dict(os.environ, PB_TASK=task))
        env[SRC_ENV] = src_root(root)
        env.setdefault("PYTHONIOENCODING", "utf-8")
        cap = 1 if "jobs_cap" in top_errors(man) else int(man.get("jobs_cap", 8))
        land_dir, wrote = Path(tempfile.mkdtemp(prefix=SCRATCH_PREFIX, dir=str(scratch_root()))), {}
        t0, workers = time.monotonic(), arm_workers(s, jobs or cap, len(todo))
        try:
            out["bad"], _n = land_plants(todo, root, dict(man, scopes={name: s}), env, include, keep,
                                         workers, land_dir, log, wrote=wrote)
        finally:
            remove_tree(land_dir, [])
        out.update(fresh=len(todo), workers=workers, seconds=round(time.monotonic() - t0, 3))   # M1-D45: --eta's basis
        with LOCK:
            for a in todo:
                if a["id"] in wrote and a["id"] not in out["bad"]:
                    out["wrote"][a["id"]] = wrote[a["id"]]
                    if tree is not None:
                        LANDINGS[key(a)] = wrote[a["id"]]
    if log is not None and len(todo) < len(fns):
        with LOCK, open(log, "a", encoding="utf-8") as fh:
            fh.write(f"==== {stamp()} landing: {len(fns) - len(todo)} function plant(s) read from this run's own landing "
                     f"on the same tree, not landed again\n")
    return out


# ------------------------------------- the red-arm proof: plants already red on the same bytes are not re-run
def file_sha256(path):
    """The file's content hash (CRLF read as LF, as `tree_id` reads it), or None when it cannot be read."""
    with contextlib.suppress(OSError):
        return hashlib.sha256(normalised(Path(path).read_bytes())).hexdigest()
    return None


RUNNER = "tools/pb/verify.py"                             # this runner, as a path of the tree: always a file of the harness


def hash_as(root, p, was=None):
    """`file_sha256` of the tree's file `p`; with `was` ({path: sha256}, `carry`'s), the bytes a harness file had then."""
    return was[p] if was and p in was else file_sha256(Path(root) / p)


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


def pass_files(s, root, visible):
    """{path: whether it may be absent} of the files a scope's pass is keyed on, this runner aside (`fingerprint`)."""
    root, rx = Path(root), globs(s.get("paths"))
    members = {p: False for p in visible if rx is not None and rx.match(p)}          # path -> may be absent
    cmds = list(commands(s))                                 # cause 4: a plant's command and `cmd` are its reach's
    for a in s.get("plants") or []:
        patch = a.get("patch") if isinstance(a, dict) else None
        if not isinstance(patch, str) or not patch.endswith((".patch", ".diff")):
            continue                                         # the file it patches is the check's; the patch is the plant's
        with contextlib.suppress(OSError, UnicodeDecodeError):
            members.update({t: True for t in patch_targets((root / patch).read_text(encoding="utf-8"))
                            if t not in members})
    for cmd in cmds:
        with contextlib.suppress(ValueError):
            members.update({t: False for t in shlex.split(cmd) if t.endswith(CODE_SUFFIXES) and not t.startswith("-")
                            and t not in members and (root / t).is_file()})
    return members


def fingerprint(man, name, root, visible, tool=None, was=None):
    """The key a scope's pass is read by, as one sha256 (PLAYBOOK §A.2): its manifest entry (canonical JSON, notes,
    its `plants` and its scheduling aside), every visible file its `paths` match, every file a `.patch` / `.diff`
    plant patches (outside `paths` too; one it creates reads `absent`), the scripts the scope's own commands name,
    and this runner. Left out (cause 4): what only defines a plant - its `plants` entry, a function plant's script, a
    `.patch` file, a plant's own `cmd` - which its own reach keys (`plant_reach`), so one plant's edit re-runs no
    scope (`suite_hash` leaves its `plants` out too). Left out too: the toolchain, the interpreter, the drivers, the
    box's GPU - a pass is read on its own box only. None when it cannot be told (the tree unlisted, a member
    unreadable): a key nobody can recompute proves nothing. `was` (`carry`): the harness files' hashes to read in place
    of today's."""
    s = man["scopes"].get(name)
    if visible is None or not isinstance(s, dict):
        return None
    root, members = Path(root), pass_files(s, root, visible)
    parts = [["entry", json.dumps({k: v for k, v in s.items() if not is_note(k) and k not in ("plants",) + SCHEDULE_KEYS},
                                  sort_keys=True)]]
    for p in sorted(members):
        h = hash_as(root, p, was)
        if h is None and not (members[p] and not (root / p).exists()):
            return None
        parts.append([p, h or "absent"])
    h = (was or {}).get(RUNNER) or file_sha256(Path(tool or __file__))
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


PLANTED = " (planted)"                                    # a reach key: the bytes a function plant left in that file


def reach_entry(arm):
    """A plant's manifest entry, notes aside, cut to 16 hex: the `entry` of its reach."""
    return hashlib.sha256(json.dumps({k: v for k, v in arm.items() if not is_note(k)}, sort_keys=True)
                          .encode("utf-8")).hexdigest()[:16]


def arm_scripts(arm, root):
    """The scripts a plant's own narrower command (`cmd`, DEC-8) names."""
    with contextlib.suppress(ValueError):
        return [t for t in shlex.split(str(arm.get("cmd") or "")) if t.endswith(CODE_SUFFIXES) and not t.startswith("-")
                and (Path(root) / t).is_file()]
    return []


def plant_reach(arm, root, landed=None, was=None):
    """{path: hash} of what one plant is a function of (census_green GM-3, GB-15's build; M1-T65): its manifest entry
    (`entry`, notes aside), the scripts of its own narrower `cmd` (DEC-8), and a `.patch` / `.diff` plant's file, every
    file it patches and every non-glob file its `targets` name. A function plant (cause 4): for each file it changed
    at its landing (`landed`: {path: (before, after)}, `scope_landing`), the file's bytes before it planted (`path`)
    and after (`path (planted)`) - never its script's hash, so an edit to one function of a shared script moves that
    plant's reach alone, and one that leaves what it writes the same moves none. None when that cannot be told: a
    function plant with no landing, or one that changed nothing (an ERROR at its arm), a patch file that cannot be
    read. `was` (`carry`): the harness files its own `cmd` runs, as they read then - never one it patches or targets."""
    root, patch = Path(root), str(arm.get("patch") or "")
    files = []
    if not fn_plant(arm):
        files = [t for t in arm.get("targets") or [] if not any(ch in t for ch in "*?[")]
        try:
            files += [patch] + patch_targets((root / patch).read_text(encoding="utf-8"))
        except (OSError, UnicodeDecodeError):
            return None
    elif not landed:
        return None
    planted = set(files)
    files += arm_scripts(arm, root)
    out = {"entry": reach_entry(arm)}
    out.update({p: (hash_as(root, p, None if p in planted else was) or "absent")[:16] for p in sorted(set(files))})
    for p, (before, after) in sorted((landed or {}).items()):
        out[p], out[p + PLANTED] = before, after
    return out


def reach_holds(arm, reach, root):
    """Whether `reach` - one plant's, as its arm read it - still reads the tree (cause 4): a patch plant's read again;
    a function plant's entry and every file it read before planting - what it left after is its arm's, never re-run."""
    if not fn_plant(arm):
        return plant_reach(arm, root) == reach
    return reach.get("entry") == reach_entry(arm) and all(
        short_hash(Path(root) / p) == h for p, h in reach.items() if p != "entry" and not p.endswith(PLANTED))


def scope_tests(man, name, root, visible, logs, was=None):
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
    return {p: (hash_as(root, p, was) or "absent")[:16] for p in pick}


def check_key(man, name, tool=None, was=None):
    """The scope's check as one hash (M1-T65): its manifest entry - its plants, `paths`, `expected` and notes aside (a
    plant's own entry is in its reach; `paths` choose and run nothing; a lowered `expected` is read apart: one raised can
    only fail more) - and the runner that reads its verdict. None when the runner cannot be read."""
    s, h = man["scopes"][name], (was or {}).get(RUNNER) or file_sha256(Path(tool or __file__))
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


def plant_proofs(man, name, root, logs, box, tool=None, visible=None, landing=None, was=None, recs=None):
    """Each plant's red-arm proof (census_green GM-3, M1-T65; N-16) -> (vouched {plant id: (task, ts)}, why {plant id:
    why it re-arms}, now {reach, tests, check, tree, failed}). A plant's proof is the newest `redarm` record of this
    scope on this box, any task's, that armed it: RED there, with the bytes it reached then (`reach`) today's, under
    today's adapter, for a scope with no `paths` (no file bounds what its check reads - DEC-5) on today's tree id, no
    file of the scope's tests that can turn its red green (`test_hit`) edited, added or deleted since, the same check
    (`check_key`) and no lower `expected`. A record that kept no reach for it - one from before M1-T65, or one whose
    bytes moved under its campaign - is no proof; a function plant is read on what it changes at its landing today
    (`scope_landing`, cause 4 - `landing`, when the caller landed them already): the files' bytes before and after, never
    its script's hash; one that cannot land or changes nothing has no reach (`now["unreached"]`), and a record from
    before cause 4 (no bytes after planting) re-arms it once, named so. A scope marked
    `outside` is read like any (M1-D9 guards its passes and its clean copy). `now["failed"]`: where each plant's newest
    red failed; `now["was"]`: the scope's tests that red stood on (N-13: its killing case runs first while they hold).
    A plant whose newest arm was NOT RUN - its campaign ended before it (N-12) - or STOPPED - running when its campaign
    ended (cause 3) - re-arms. A proof a `carry` kept is read where it stands in the record, by the same rules, and names
    the arm it came from. `was` (`carry`'s own reading): the harness files as they read then; nothing is landed, a
    function plant read on the files its red read before planting. `now["from"]`: the entry each plant was read in."""
    s, ad = man["scopes"][name], adapter_of(man)
    visible = visible_files(root, man, logs) if visible is None else visible
    arms_ = [a for a in s.get("plants") or [] if isinstance(a, dict)]
    landing = {} if was is not None else scope_landing(man, name, root, logs) if landing is None else landing
    lw = landing.get("wrote") or {}
    unreached = {i: f"it cannot land ({w[:160]})" for i, w in (landing.get("bad") or {}).items()}
    unreached.update({i: f"its landing: {w[1]}" for i, w in lw.items() if w[1]})
    landed = {i: w[0] for i, w in lw.items() if not w[1]}
    w_ = {} if was is None else {"was": was}
    now = {"reach": {a["id"]: plant_reach(a, root, landed=landed.get(a["id"]), **w_) for a in arms_},
           "tests": scope_tests(man, name, root, visible, logs, **w_), "check": check_key(man, name, tool, **w_), "from": {},
           "tree": None if s.get("paths") else tree_id(root, man, logs), "failed": {}, "was": {},
           "recorded": {i: sorted(w) for i, w in landed.items()}, "unreached": unreached}
    tests, vouched, why, pending = now["tests"], {}, {}, {a["id"] for a in arms_}
    if tests is None or now["check"] is None or ad is None or (not s.get("paths") and now["tree"] is None):
        return {}, {i: "(b) the tree, the runner or `adapter_vars` cannot be read - no proof" for i in pending}, now
    by_id = {a["id"]: a for a in arms_}
    for r, sc in ((r, sc) for r in (green_recs(logs) if recs is None else recs) if r.get("box") == box    # newest first
                  for r, sc in arm_entries(r, name)):
        said_ = sc.get("plants") if isinstance(sc, dict) else None
        for pid in sorted(p for p in pending if isinstance(said_, dict) and said_.get(p) not in (None, "VOUCHED")):
            pending.discard(pid)
            now["failed"][pid] = (sc.get("failed_in") or {}).get(pid) if said_[pid] == "RED" and isinstance(
                sc.get("failed_in"), dict) else None
            now["was"][pid] = sc.get("tests") if isinstance(sc.get("tests"), dict) else {}
            now["from"][pid] = (r, sc)
            if was is not None and fn_plant(by_id[pid]) and isinstance((sc.get("reach") or {}).get(pid), dict):
                now["reach"][pid] = {p: reach_entry(by_id[pid]) if p == "entry" else h if p.endswith(PLANTED)
                                     else (hash_as(root, p, was if p in arm_scripts(by_id[pid], root) else None) or "absent")[:16]
                                     for p, h in sc["reach"][pid].items()}
            w = proof_why(r, sc, pid, s, now, ad, root)
            if w:
                why[pid] = w
            else:
                vouched[pid] = (str(r.get("task", "?")), str(r.get("ts", "?")))
        if not pending:
            break
    why.update({p: "(a) no red proof yet" for p in pending})
    return vouched, why, now


def arm_entries(r, name):
    """[(the record it came from, the scope's entry)] of the red arms one record holds for a scope: a `redarm` record's own,
    or each proof a `carry` record kept (`carry_scope`), under the task and time of the arm it was carried from."""
    e = (r.get("scopes") or {}).get(name)
    if r.get("mode") == "redarm":
        return [(r, e)]
    kept = e.get("proofs") if r.get("mode") == "carry" and isinstance(e, dict) else None
    return [(dict(r, **p["from"]), p) for p in kept or [] if isinstance(p, dict) and isinstance(p.get("from"), dict)]


def older_reach(was, today):
    """A function plant's reach recorded before cause 4 - its script's hash and the files it changed, none of the bytes it
    left - read against today's, which holds them: the record is read as before, its plant re-armed once, named so."""
    return any(p.endswith(PLANTED) for p in today) and not any(p.endswith(PLANTED) for p in was)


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
        return (f"(b) a function plant whose landing reads no reach - {(now.get('unreached') or {}).get(pid, 'none ran')} "
                "- no proof" if fn_plant(next((a for a in s.get("plants") or [] if isinstance(a, dict)
                                                and a.get("id") == pid), {}))
                else "(b) its reach cannot be read (a patch file unreadable) - no proof")
    if not isinstance(was, dict):
        return f"(b) its red at {who} kept no reach (a record from before M1-T65, or bytes that moved) - no proof"
    if was != today and older_reach(was, today):
        return (f"(b) its red at {who} kept a reach from before cause 4 (its script's hash, not what it writes) - "
                "re-armed once on what it writes")
    if was != today:
        said_as = lambda p: ("its manifest entry" if p == "entry" else "what it writes to " + p[:-len(PLANTED)]   # noqa: E731
                             if p.endswith(PLANTED) else p)
        return "(b) " + next((f"{said_as(p)} moved since its red"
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


# ---------------------------------- the arm owed (item 10, `m1_contrat.md` §14.5): a changed check's arm deferred to the V
ARMED = ("RED", "GREEN", "VOUCHED")          # a word that settles an owed arm: armed, or vouched for on today's bytes


def plant_states(logs, box):
    """{scope: {plant id: its newest arm's word}} on this box - RED, GREEN, ERROR, STOPPED, NOT RUN - VOUCHED read past."""
    out = {}
    for r in green_recs(logs):                                   # newest first
        for n, e in (r.get("scopes") or {}).items() if r.get("mode") == "redarm" and r.get("box") == box else ():
            for i, v in ((e.get("plants") or {}).items() if isinstance(e, dict) and isinstance(e.get("plants"), dict) else ()):
                if v != "VOUCHED":
                    out.setdefault(n, {}).setdefault(i, v)
    return out


def owed_arms(man, logs, box, extra=None):
    """{scope: {plant id: task}} - every `arm owed` on this box the record still holds (§14.5 (1)): a claim's `arm_owed`
    names it, the task the last to leave it; a later campaign's RED, GREEN or VOUCHED settles it; a plant or scope the
    manifest lost is owed no more. `extra`: a record not yet written, read last (the claim's own)."""
    owed = {}
    for r in green_recs(logs)[::-1] + ([extra] if extra else []):          # oldest first
        if r.get("box") != box:
            continue
        for n, ids in (r.get("arm_owed") or {}).items() if isinstance(r.get("arm_owed"), dict) else ():
            owed.setdefault(n, {}).update({i: str(r.get("task", "?")) for i in ids if isinstance(ids, list)})
        for n, e in (r.get("scopes") or {}).items() if r.get("mode") == "redarm" else ():
            for i, v in ((e.get("plants") or {}).items() if isinstance(e, dict) and isinstance(e.get("plants"), dict) else ()):
                if v in ARMED:
                    owed.get(n, {}).pop(i, None)
    live = {n: {a.get("id") for a in s.get("plants") or [] if isinstance(a, dict)}
            for n, s in man["scopes"].items() if isinstance(s, dict)}
    out = {n: {i: t for i, t in d.items() if i in live.get(n, ())} for n, d in owed.items()}
    return {n: d for n, d in out.items() if d}


def owed_unlanded(man, logs, box):
    """{scope: {plant id}} - the owed arms (`owed_arms`) whose newest owing claim left them unlanded (M1-D45:
    `arm_owed_unlanded`, a planting script other plants share moved): the sweep lands them and their proof decides,
    never armed by force. A later claim that owes one landed makes it forced again."""
    how = {}
    for r in green_recs(logs)[::-1]:                                       # oldest first
        if r.get("box") != box or not isinstance(r.get("arm_owed"), dict):
            continue
        un = r.get("arm_owed_unlanded") if isinstance(r.get("arm_owed_unlanded"), dict) else {}
        for n, ids in r["arm_owed"].items():
            for i in ids if isinstance(ids, list) else ():
                how[(n, i)] = i in (un.get(n) or ())
    out = {n: {i for i in d if how.get((n, i))} for n, d in owed_arms(man, logs, box).items()}
    return {n: d for n, d in out.items() if d}


def owed_count(owed):
    return sum(len(d) for d in owed.values())


def own_files(arm, s, root):
    """The files a plant's own check is: a `.patch` / `.diff` plant's file, the scripts its planting command and its own
    `cmd` run - a file of the tree, none its `targets` or its scope's `paths` name (what it plants into is code, never
    its check). An edit to one is a change of its check (§14.5 (1)), never a code edit under it."""
    out, rx = [str(arm.get("patch"))] if not fn_plant(arm) else [], globs(list(arm.get("targets") or ()) + list(s.get("paths") or ()))
    for c in ([arm.get("patch")] if fn_plant(arm) else []) + [arm.get("cmd")]:
        with contextlib.suppress(ValueError):
            out += [t for t in shlex.split(str(c or "")) if t.endswith(CODE_SUFFIXES) and not t.startswith("-")
                    and (Path(root) / t).is_file() and not (rx is not None and rx.match(t))]
    return set(out)


def touched_plants(man, root, changed, states):
    """{scope: {plant id: "own" | "shared" | "green"}} of the plants a task's changed paths reach (§14.5 (1), (2)): "own" -
    a file of its own check moved (an arm owed); "shared" (M1-D45) - a function plant whose every moved file of its own
    check is one other plants' checks run too (one planting script, many plants): an arm owed the claim does not land,
    the V's sweep lands it and its proof decides; "green" - its newest arm here read GREEN and a file it reaches moved, or
    its scope's `paths` (armed by this claim: a GREEN plant is never owed twice)."""
    out, moved, own, users = {}, set(changed or ()), {}, collections.Counter()
    for n, s in man["scopes"].items():
        for a in (s.get("plants") or []) if isinstance(s, dict) else ():
            if isinstance(a, dict) and "id" in a:
                own[(n, a["id"])] = own_files(a, s, root)
                users.update(own[(n, a["id"])])
    for n, s in man["scopes"].items():
        rx = globs(s.get("paths")) if isinstance(s, dict) else None
        for a in (s.get("plants") or []) if isinstance(s, dict) else ():
            if not isinstance(a, dict) or "id" not in a:
                continue
            hit = own[(n, a["id"])] & moved
            if hit:
                out.setdefault(n, {})[a["id"]] = "shared" if fn_plant(a) and all(users[f] > 1 for f in hit) else "own"
            elif (states.get(n) or {}).get(a["id"]) == "GREEN" and (
                    set(plant_reach(a, root) or ()) & moved or any(rx is not None and rx.match(p) for p in moved)):
                out.setdefault(n, {})[a["id"]] = "green"
    return out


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


def who_of(r, e, case=None):
    """(task, ts) a pass is named by: the run's own; a carried one's is the run it came from, `carried by` said."""
    f = (e.get("from") or {}) if r.get("mode") == "carry" else {}
    f = f.get("whole") if case is None else (f.get("cases") or {}).get(case)
    return ((f"{f['task']}, carried by {r.get('task', '?')}", str(f["ts"])) if isinstance(f, dict)
            else (str(r.get("task", "?")), str(r.get("ts", "?"))))


def case_unkeyed(s, case, root, visible):
    """A `--case` whose file - the id, its `:<line>` dropped, read from the scope's `cwd` - is a file under the root that
    the scope's key does not hold (MV-31): outside its `paths`, or, for a scope with no `paths` (keyed on the tree,
    DEC-5), not a file the tree lists. Its bytes are in no key, so an edit to it would not void a pass: such a case reads
    and writes no pass and no known red - it runs at every call. A case id that is no file keys as before."""
    f = posixpath.normpath(posixpath.join(str(s.get("cwd", ".")).replace("\\", "/"), LINE_RE.sub("", case)))
    if not (Path(root) / f).is_file():
        return False
    rx = globs(s.get("paths"))
    return f not in set(visible or ()) or (rx is not None and not rx.match(f))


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
        (whole, cases), who = ev, who_of(r, e, case if case is not None and case in ev[1] else None)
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
                out[c] = (*who_of(r, e, c), ev[1][c])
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
    rules, and every copy record stands aside. (A scope's `scratch_include` and `seed` are its entry's, in `copy_key`.)"""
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


COPY_ASIDE = ("plants", "paths", "expected")              # never what a clean copy runs (cause 2; as `check_key`)


def copy_key(s):
    """What a clean copy runs, as one hash (cause 2 of the test-time measure): the scope's entry with notes, the
    schedule keys and `COPY_ASIDE` set aside, as `check_key` sets them aside - its `plants` (each runs in its own arm,
    never in the clean one), its `paths` (they choose, run nothing) and its `expected` (graded on the pass of these
    bytes `clean_proof` reads beside the record). Every command, `cases`, `scratch_include`, `seed`, `cwd`,
    `timeout_s` and every other key stay: one changed, the copy record stands aside."""
    return hashlib.sha256(json.dumps({k: v for k, v in s.items() if not is_note(k) and k not in COPY_ASIDE + SCHEDULE_KEYS},
                                     sort_keys=True).encode("utf-8")).hexdigest()[:16]


def copy_keys(s):
    """The keys a copy record of this entry is read under: `copy_key`, the one written since cause 2, then
    `entry_key`, the one written before it - a record of the whole entry as it reads now ran no less than the clean
    copy runs, so it reads as before."""
    return (copy_key(s), entry_key(s))


def copy_proof(name, logs, box, entry, rules):
    """That a copy of the tree can pass this check (M1-D8; the lead at M1-V6: « One clean copy, once ») -> (task,
    ts) or None. The newest red arm on this box, any task's, whose clean arm ran whole in a copy under one of these
    copy keys (`entry`: a key or a tuple of keys - `copy_keys`: the entry without its plants, `paths` and
    `expected`, then a record written under the whole entry before cause 2) and these copy rules (its `copy`)
    speaks: GO stands, NO-GO does not. Not keyed on the bytes: a copy that passed once stands until what a clean copy
    runs or the copy rules change - a plant added, a `paths` entry or `expected` moved keep it. A clean arm of one
    case, a record of another box, entry or rules says nothing - a scope red in a copy and GO on the tree reads every
    plant RED by the copy alone: a whole pass now has each copy compared in this record's place (`copy_lacks`, M1-D14)."""
    entries = (entry,) if isinstance(entry, str) else tuple(entry)
    for r in green_recs(logs):
        e = (r.get("scopes") or {}).get(name) if r.get("mode") == "redarm" and r.get("box") == box else None
        c = e.get("copy") if isinstance(e, dict) else None
        if (not isinstance(c, dict) or c.get("entry") not in entries or c.get("rules") != rules or c.get("case") is not None
                or e.get("clean") not in ("GO", "NO-GO")):
            continue
        return (str(r.get("task", "?")), str(r.get("ts", "?"))) if e["clean"] == "GO" else None
    return None


def spared(proof, copied):
    """The pass a campaign's clean copy is spared by, or None (M1-D14; the lead: « I dont want to re-run stuff we already
    ran »): the whole scope GO on these bytes spares it with or without a copy record - `copy_lacks` compares every arm's
    copy in its place; a pass of the plants' cases alone (`clean_proof`'s third) only beside a copy record, as before."""
    return proof if proof and (copied or proof[2] is None) else None


def raw_hash(path):
    """A file's sha256 byte for byte (`file_sha256` reads CRLF as LF), or None when it cannot be read."""
    with contextlib.suppress(OSError):
        return hashlib.sha256(Path(path).read_bytes()).hexdigest()
    return None


def keyed_bytes(s, root, visible):
    """{path: `raw_hash`} of the files the scope's pass is keyed on (`pass_files`), None for one absent from the tree. This
    runner is not among them: it is the process that runs the arms, never read from a copy."""
    return {} if visible is None else {p: raw_hash(Path(root) / p) for p in pass_files(s, root, visible)}


def copy_lacks(copy, keyed):
    """Why the pass does not speak for this fresh copy, before its plant is applied, or None (M1-D14): each file the pass
    is keyed on (`keyed_bytes`, read when the campaign began) is in the copy byte for byte. A copy that lacks one would
    read its plant RED by the copy alone. A file no key names - git-ignored, under no `paths` - is not seen here: a red
    with no copy record beside it names its failing check instead (`failing_checks`)."""
    bad = [f"{'lacks' if h is not None and not (Path(copy) / p).is_file() else 'holds other bytes of'} {p}"
           for p, h in sorted(keyed.items()) if raw_hash(Path(copy) / p) != h]
    return (f"its copy {', '.join(bad[:3])}{f' and {len(bad) - 3} more' if len(bad) > 3 else ''} - the pass is keyed on "
            f"{'it' if len(bad) == 1 else 'them'}, so it does not stand for this copy") if bad else None


FAILING_RE = re.compile(r"^(?:    (\w+(?:::\w+)+)|(?:FAIL|ERROR): (\S.*))$", re.M)


def failing_checks(text):
    """The checks an arm's log names as failed: libtest's `failures:` list, unittest's `FAIL: <test>` - [] when none is."""
    return sorted({(a or b).strip() for a, b in FAILING_RE.findall(text)})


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
    race for one port) or an outside resource, `holds` (v13.1, MV-34: each arm in its own copy still runs against the one
    controller or device - two arms would meet on it; `arms_at_once` raises it never); else up to the scope's `arms_at_once` when it declares one (DEC-8, census L-27, L-113, L-49:
    read before `exclusive` - the scope stays alone in a loop, its arms each in its own copy - never above the jobs);
    else one at a time for an `exclusive` scope. A `box` names the machine that can run the scope, never a device:
    it serialises nothing (census L-38, L-80)."""
    if s.get("free_ports") or s.get("holds"):
        return 1
    cap = s.get("arms_at_once") if is_int(s.get("arms_at_once")) else None
    if cap is None and s.get("exclusive"):
        return 1
    return max(1, min(int(jobs), n, cap or n))


def sweep_shares(s):
    """True when the scope's campaign may run beside another scope's in the sweep (M1-D16): it declares `arms_at_once`
    above 1 - its author's word that its arms stand company - and is not `exclusive`, holds no port and no outside
    resource. A scope that declares none, or 1 (a timing or frame-paced check), is swept alone, as every scope was."""
    k = s.get("arms_at_once")
    return is_int(k) and k > 1 and not (s.get("exclusive") or s.get("free_ports") or s.get("holds"))


def arm_slots(s, jobs, at_once=1):
    """How many of the sweep's `jobs` slots one arm holds (M1-D16): `arms_at_once: k` says k arms of the scope fill the
    machine, so an arm holds `jobs // k`, at least 1, for each of its cases running at once - never above the jobs."""
    jobs, k = max(1, int(jobs)), s.get("arms_at_once")
    return min(jobs, max(1, jobs // k if is_int(k) and k > 0 else 1) * max(1, at_once))


class Slots:
    """The sweep's one machine-wide limit (M1-D16): `total` slots every arm of every campaign running side by side takes
    its share of (`arm_slots`) before it copies the tree, first come first served, so an arm that needs many is never
    passed over for ever. `peak`: the most held at once."""

    def __init__(self, total):
        self.total = self.free = max(1, int(total))
        self.peak, self.line, self.cv = 0, [], threading.Condition()

    @contextlib.contextmanager
    def held(self, n, off=lambda: False):
        """Hold `n` slots for the block -> True; False, holding none, once `off()` (its campaign ended, the run stopped)."""
        n, me, got = max(1, min(int(n), self.total)), object(), False
        with self.cv:
            self.line.append(me)
            try:
                while not off():
                    got = self.line[0] is me and self.free >= n
                    if got:
                        break
                    self.cv.wait(0.5)
            finally:
                self.line.remove(me)
                self.cv.notify_all()
            if got:
                self.free -= n
                self.peak = max(self.peak, self.total - self.free)
        try:
            yield got
        finally:
            if got:
                with self.cv:
                    self.free += n
                    self.cv.notify_all()


def arm_jobs(clean, jobs, inner):
    """How many of its scope's cases one arm runs at once (cause 1 of the test-time measure): the clean arm, the run's
    `jobs` - its cases as `run_scopes` runs them on the tree, longest first - beside the plant arms; a plant arm, its
    share `inner` of them. Before it the clean arm was given `inner` too, which is 1 whenever the arms fill the jobs:
    a scope of 22 case files run one after another in its clean copy. Since MV-6 the clean arm runs alone, before the
    plant arms (`arm_waves`): the run's jobs are all its own."""
    return max(1, int(jobs)) if clean else inner


def arm_waves(todo):
    """The arms of a campaign in the waves they start in (MV-6; the clean arm runs first and alone at the run's jobs,
    the plant arms start only once it is green): the clean arm (`None`) alone, then the plant arms side by side. Each
    wave starts once the one before it has ended; a clean arm that is not GO ends the campaign (`arm_stops`), so no
    plant arm starts. Side by side, the plant arms' processes stretched a clean copy of browser tests past its case
    timeout and starved its frame-paced checks, and a red clean copy counts none of their reds anyway. In the second
    wave each narrowed command's own clean (`narrow_of`, MV-32) is submitted before the plant arms: a short run, and
    one that is not GO ends the campaign before the plants that read it start."""
    rest = [u for u in todo if u[1] is not None]
    return [w for w in ([u for u in todo if u[1] is None], sorted(rest, key=lambda u: not narrow_of(u[1]))) if w]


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


def arm_stops(i, res, clean=None):
    """The campaign ends at this arm (N-12): a clean arm that is not GO - the scope's (arm 0) or a narrowed command's
    (`clean`, MV-32) - or a plant arm that errors or stays GREEN - the arms not started never start, each named. A RED
    goes on."""
    return (res[1] is None or res[1]["verdict"] != "GO" or bool(res[1].get("crashed"))) if (i == 0 if clean is None
                                                                                             else clean) \
        else arm_state(*res)[0] != "RED"


def ended_words(here, n, stopped=0):
    """The tail of the failure of the arm a campaign ended at: the `n` plants it left unarmed, the `stopped` arms it
    stopped running (cause 3)."""
    return (f" - the campaign ended here, {n} plant(s) not armed" if here and n else
            " - the campaign ended here" if here and stopped else "") + (f", {stopped} arm(s) stopped" if here and stopped else "")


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


def plant_args(arm):
    """What a plant's arm adds to its case's command (`args`, MV-32: a narrower run of that case - `selftest --only
    <section>`), or None."""
    return arm.get("args") if isinstance(arm, dict) and isinstance(arm.get("args"), str) and arm["args"].strip() else None


def narrow_of(arm):
    """(case, args) of a narrowed command's own clean arm - no plant, that command alone (MV-32) - or None: any other arm."""
    return arm.get("clean_of") if isinstance(arm, dict) else None


def narrow_cmds(armed):
    """The narrowed commands the plants `armed` run, each once (MV-32): [(case, args)] - two plants with one `args`
    on one case share their command, so its clean runs once for both."""
    return sorted({(plant_case(a), plant_args(a)) for a in armed if plant_args(a)})


def narrow_pairs(armed):
    """[(label, plant id)] - each narrowed command's own clean arm (MV-32) and the first plant that runs it: the arm the
    campaign's price reads it at (`campaign_price`), no record of its own."""
    return [(arm_label({"clean_of": ca}), next(a["id"] for a in armed if (plant_case(a), plant_args(a)) == ca))
            for ca in narrow_cmds(armed)]


def with_args(s, case, args):
    """The scope's entry with `args` added to `case`'s command (MV-32): the arm runs `<the case's command> <args>` - its
    `cases` entry, else its `case_cmd`; the scope's parse, `count` and timeout kept."""
    if not args:
        return s
    if isinstance(s.get("cases"), dict) and case in s["cases"]:
        return dict(s, cases=dict(s["cases"], **{case: f"{s['cases'][case]} {args}"}))
    return dict(s, case_cmd=f"{s['case_cmd']} {args}") if "case_cmd" in s else s


def narrow_why(nwhy, nrow, args):
    """Why a red under the narrowed command `args` proves nothing (MV-32), or None: that command's own clean (no plant)
    did not run, errored, or is not GO with at least one check - a filter on nothing, on zero checks or on a fixture it
    cannot build is red with no plant, so a red under it is an ERROR, never a RED."""
    if not nwhy and nrow is not None and nrow["verdict"] == "GO" and not nrow.get("crashed") and (nrow.get("passed") or 0) >= 1:
        return None
    what = nwhy or ("ERROR: " + (nrow.get("crashed") or "crashed") if nrow is not None and nrow.get("crashed") else
                    f"NO-GO: {'; '.join(nrow['reasons'])[:160] or 'zero checks'}" if nrow is not None else "not run")
    return f"its narrowed command (`{args}`) is {what} with no plant - a red under it proves nothing"


def arm_label(arm):
    """An arm's name in a campaign's lines and log: `clean`, `clean (case <c> <args>)` (MV-32), `plant <id>`."""
    n = narrow_of(arm)
    return "clean" if arm is None else f"clean (case {n[0]} {n[1]})" if n else f"plant {arm['id']}"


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
           clean="auto", given=None, claim=False, all_plants=False, tier="smoke", show=True, only=None, force=(), skip=(),
           settle=(), slots=None):
    """The red-arm campaign of one scope: a fresh scratch copy per arm - the clean copy must go GO (a red
    with no plant proves nothing), each declared plant, planted in its own copy, must go NO-GO; a timeout
    or a command that did not start is an error, never a red. The arms run side by side, up to `jobs`
    (`arm_workers`: a scope that must run alone, one at a time), the jobs shared out between the plant arms; the
    clean arm runs first and alone, its cases at the run's jobs, as the scope runs on the tree (`arm_jobs`, cause 1),
    and the plant arms start only once it has ended GO (`arm_waves`, MV-6); their
    lines, logs and record in declared order. A plant's `case` runs that case alone; its `args` (MV-32) are added to that
    case's command (`with_args`: `selftest --only <section>`), and each such narrowed command also runs once with no plant,
    in its own copy, first in the plant wave (`narrow_cmds`, one per command whichever plants share it) - a plant's red
    under it counts only while that clean is GO with at least one check (`narrow_why`), else an ERROR: a filter on
    nothing is red with no plant; one not GO ends the campaign (`arm_stops`). It is never read from a record: no pass
    of the scope is a pass of the narrowed command. The clean arm is not run when
    the record of passes has the scope GO, whole, on these bytes on this box and adapter (`clean_proof`: a run of
    the real tree, any task's, or a red arm's clean arm; or, when every plant names a `case`, each of those cases GO
    on its own), or `given` ((task, ts): the claim's own green run, not yet read back) stands for it - never for a
    scope marked `outside` (M1-D9: its clean copy runs at every campaign, as `--with-clean`). A whole pass needs no more
    (M1-D14, `spared`): every arm's fresh copy is compared, byte for byte, with the files that pass is keyed on
    (`copy_lacks`), one missing or different an ERROR naming it, so NO-GO - never a silent re-run. The cases' passes stand
    only beside the copy record (`copy_proof`, M1-D8): a clean arm GO in a copy under this copy key (`copy_key`: a plant
    added, `paths` or `expected` moved keep it) and these copy rules on this box. With no pass standing and no copy record,
    one clean copy runs whatever the mode, and is recorded (`copy`); a clean copy NO-GO ends the campaign NO-GO, its plants not counted. `clean`: "auto" - the record when
    one stands, else the clean arm (the sweep, the claim's plant check); "record" - the CLI's `--redarm <scope>`:
    the plants only, and with a copy record but no pass nothing runs, NO-GO naming why (`green_why`) and the run to
    make first; "fresh" - `--with-clean`: the clean arm and every plant whatever the record says. The tree itself is
    never written but for the campaign's log.
    Each plant on its own proof (census_green GM-3, M1-T65): a plant `plant_proofs` vouches for - RED at its newest
    arm, nothing it reaches, no test that can turn it green, its check and its `expected` moved since - is not armed,
    named on the proof it stands on; only the others are (all of them with `all_plants`, "fresh" or `outside`), and
    with none to arm no copy is made, no clean arm runs and nothing is recorded. A re-armed plant whose last red
    failed in some of the scope's cases runs the cheapest of them first, the whole scope in the same copy only when it
    stays GO (red needs one). A function plant's reach is what it changes - each file's bytes before and after it
    planted (cause 4), the files of one with no `targets` recorded (`recorded`, M1-D19) - and one that changed none is
    an ERROR; one that declares `targets` and writes a file they do not name is an ERROR. Before anything else the
    campaign reads or runs - the plants' proofs, the clean copy's, the « make it first » refusal - every function plant
    of the scope, armed or not, lands in a throwaway copy of its own (`scope_landing`, cause 4, over cause 3's
    `land_plants`): what it changed there is the reach its proof is read on, and an armed one that cannot land refuses
    the campaign NO-GO, named with its command's output, nothing armed or recorded. The arm that ends a campaign stops the arms still running (`cut_arms`): each is named `stopped`,
    never a verdict - a stopped clean arm counts no red of its campaign. The record keeps, per plant RED on bytes that
    held still, its `reach`, and the scope's `tests`, `check`, `expected` and where each red failed (`failed_in`) - what
    the next reader compares.
    Item 10 (`m1_contrat.md` §14.5): `only` - a regular task's claim arms these plants alone, the others its proof does
    not vouch for left unarmed and unrecorded (an `arm owed`, or `moved`: the phase-closing V's); `force` - the sweep
    arms these owed plants whatever their proof says. A plant `arm owed` that this campaign reads GREEN is charged to the
    task that left it owed (`charged`, §14.5 (6)); every record carries `split` - the claim's arms told apart (§14.5 (7)).
    M1-D45: `skip` - plants the claim leaves unlanded (`claim_defer`); `settle` - the sweep's owed plants a claim left
    unlanded, armed only where their proof, on this landing, falls: one it vouches for settles VOUCHED, and a campaign
    with nothing to arm writes that word alone (`"settled": true`, no clean, no arm). Each record keeps its landing's
    `landing` {plants, workers, seconds} - `--eta`'s basis for the next landing.
    M1-D16: `slots` - the sweep's (`Slots`): each arm starts once it holds its share of them (`arm_slots`), whatever other
    campaign runs beside this one; none, the arms are bounded by `arm_workers` alone."""
    box, root = box or this_box(), Path(root)
    logs = Path(logs) if logs else logs_of(man, root)
    s, keep = redarm_gate(man, name, root, box), tuple(man.get("scratch_keep") or ())
    plants = s.get("plants") or []
    if not plants:
        return result(f"redarm: 0 plants · scope {name} · box {box}",
                      nogo=f"`{name}` declares no plant - an unarmed scope (§8: a check ships red-armed)")
    ad, tree = adapter_of(man), None if s.get("paths") else tree_id(root, man, logs)
    logs.mkdir(parents=True, exist_ok=True)
    log = logs / f"{task}.{name}.redarm.log"
    refused = refuse_log(root, [log], tracked_fn, task)
    if refused:
        raise Refused(refused)
    t0 = time.monotonic()
    visible = visible_files(root, man, logs)
    fp = fingerprint(man, name, root, visible, tool)       # the bytes, before
    keyed = keyed_bytes(s, root, visible)                  # the same files, as every arm's copy must hold them (M1-D14)
    suite = suite_hash(man, name, root, logs)
    landing = scope_landing(man, name, root, logs, jobs, log=log, task=task, skip=skip)   # cause 4: every function plant, armed or not
    landed_ = ({"landing": {"plants": landing["fresh"], "workers": landing["workers"], "seconds": landing["seconds"]}}
               if landing["fresh"] else {})
    vouch, why, now = plant_proofs(man, name, root, logs, box, tool, visible, landing=landing)
    all_plants = all_plants or clean == "fresh"
    if all_plants:
        vouch, why = {}, {a["id"]: "every plant (a fresh campaign)" for a in plants}
    vouch = {i: w for i, w in vouch.items() if i not in force}             # item 10: an owed arm runs, its proof aside
    why.update({i: "its arm was owed" for i in force})
    held = {a["id"] for a in plants if a["id"] not in vouch and only is not None and a["id"] not in only}
    armed = [a for a in plants if a["id"] not in vouch and a["id"] not in held]
    need = {plant_case(a) for a in armed}                    # a plant with no `case` needs the whole scope's pass
    if not armed:                                            # every plant on its proof: no copy, no arm, no record
        lines = [f"{name} · plant {a['id']}" + (f" (case {plant_case(a)})" if plant_case(a) is not None else "")
                 + (f" · vouched (red at {vouch[a['id']][0]} {vouch[a['id']][1]})" if a["id"] in vouch
                    else " · not armed by this claim (arm owed or moved: the phase-closing V arms it)") for a in plants]
        with LOCK, open(log, "a", encoding="utf-8") as fh:
            fh.write(f"==== {stamp()} {name} · every plant stands on its proof - no copy made, no arm run\n"
                     + "\n".join(lines) + "\n")
        settled = sorted(set(settle) & set(vouch))
        if record and settled:                               # M1-D45: an owed plant its landing vouches for, settled
            rec = {"ts": stamp(), "task": task, "mode": "redarm", "seconds": round(time.monotonic() - t0, 2),
                   "tree": tree or tree_id(root, man, logs), "verdict": "GO", "box": box, "python": PYTHON,
                   "arms_at_once": 0, "tier": tier, "split": True, "settled": True,
                   "scopes": {name: {"plants": {i: "VOUCHED" for i in settled}, "verdict": "GO", "clean": "NOT NEEDED",
                                     **landed_}}}
            normalise(rec, man)
            with LOCK, open(logs / "loop_times.jsonl", "a", encoding="utf-8") as fh:
                fh.write(json.dumps(rec, ensure_ascii=False) + "\n")
        return result(f"redarm: {len(plants)} plants · 0 red · {len(plants)} vouched · 0 green · 0 errors · scope {name} · "
                      f"{duration_text(time.monotonic() - t0)} · 0 arm(s) at a time · box {box} · log {rel(log, root)}", lines=lines,
                      red=0, green=0, errors=0, clean="NOT NEEDED", workers=0, vouched=vouch, rearmed={},
                      arms={i: "VOUCHED" for i in vouch})
    if include_error(root, s):
        return result(f"redarm: {len(plants)} plants · 0 run · scope {name} · box {box}",
                      lines=[f"{name} · copy: {include_error(root, s)} - no arm run"],
                      nogo=f"`{name}`'s copy cannot be made: {include_error(root, s)}")
    one = dict(man, scopes={name: s})
    env = arm_env(dict(os.environ, PB_TASK=task))           # planting, listing: no `PB_PLANT`, the caller's neither
    env[SRC_ENV] = src_root(root)                           # a plant's command and every arm's: the SOURCE tree, never the copy
    env.setdefault("PYTHONIOENCODING", "utf-8")
    include = tuple(s.get("scratch_include") or ()) + seed_files(s, root)
    fns, landed = [a for a in armed if fn_plant(a)], landing["landed"]
    if fns:                         # cause 3: every armed function plant landed first - before the clean copy's proof is read
        bad = {a["id"]: landing["bad"][a["id"]] for a in fns if a["id"] in landing["bad"]}
        if bad:
            return result(f"redarm: {len(plants)} plants · {len(bad)} cannot land · 0 armed · scope {name} · "
                          f"{duration_text(time.monotonic() - t0)} · box {box} · log {rel(log, root)}",
                          failures=[f"plant {i} cannot land: {w} - the campaign refused before any arm"
                                    for i, w in bad.items()],
                          lines=[f"{name} · plant {i} · cannot land: {w}" for i, w in bad.items()],
                          red=0, green=0, errors=0, clean="NOT RUN", workers=0, vouched=vouch, rearmed={},
                          landed=landed, unlanded=sorted(bad))
    ekey, rkey = copy_key(s), copy_rules(keep)                      # written under `copy_key`, read under `copy_keys`
    marked, clean = outside(s), "fresh" if outside(s) else clean    # a marked scope: its clean copy at every campaign
    copied = None if clean == "fresh" else copy_proof(name, logs, box, copy_keys(s), rkey)
    proof = None if clean == "fresh" else spared(tuple(given[:2]) + (None,) if given else clean_proof(
        name, logs, box, fp, suite, ad, tree, cases=None if None in need else need), copied)   # M1-D14: a whole pass is enough
    if clean == "record" and copied and not proof:
        each = "" if None in need else " (or each case its plants name: " + ", ".join(
            f"python3 tools/pb/verify.py {name} --case {c} --task {task}" for c in sorted(need)) + ")"
        return result(f"redarm: {len(plants)} plants · 0 run · scope {name} · box {box}",
                      lines=[f"{name} · clean: no pass of the whole scope on these bytes on {box}"
                             + ("" if None in need else ", nor of every case its plants name")
                             + f" ({green_why(name, logs, box, fp, suite, ad, tree)}) - no arm run"],
                      nogo=f"no pass of `{name}` on these bytes to stand for the clean copy - make it first: "
                           f"python3 tools/pb/verify.py {name} --task {task}{each} (or --with-clean for a fresh campaign)")
    todo = [(i, arm) for i, arm in enumerate([None] + plants) if (arm is None and not proof)
            or (arm is not None and arm["id"] not in vouch and arm["id"] not in held)]   # D35: a held plant is no arm
    nclean = {ca: len(plants) + 1 + j for j, ca in enumerate(narrow_cmds(armed))}   # MV-32: each narrowed command's clean
    todo += [(i, {"clean_of": ca}) for ca, i in nclean.items()]
    label_of = lambda i: "clean" if i == 0 else f"plant {plants[i - 1]['id']}" if i <= len(plants) else \
        arm_label({"clean_of": next(ca for ca, j in nclean.items() if j == i)})   # noqa: E731
    texts = {}                                               # a re-armed plant's own log, read before it is joined
    wrote = {}                                               # M1-D19, cause 4: {plant id: (files it changed, this arm's reach)}
    workers = arm_workers(s, jobs, len(todo))
    inner = max(1, int(jobs) // workers)                     # the run's jobs shared out between the arms
    share = arm_threads(jobs, workers, inner)                # a test process's BLAS / OpenMP pool: its arm's share (L-47)
    env.update(share)
    share = {**share, SRC_ENV: env[SRC_ENV]}                 # the arm's run_scopes is given the same source tree (L-42)
    cjobs = arm_jobs(True, jobs, inner)                      # cause 1: the clean arm, at the run's jobs - its own share
    cshare = {**arm_threads(jobs, 1, cjobs), SRC_ENV: env[SRC_ENV]}
    part = lambda i: Path(f"{log}.arm{i}.part")              # noqa: E731 - each arm's own log, joined in order
    left = []                                                # what a removal could not delete
    swept = sweep_scratch(scratch_root(), left)              # the runner's own folders older than a day (Q8)
    tmp = Path(tempfile.mkdtemp(prefix=SCRATCH_PREFIX, dir=str(scratch_root())))

    def arm_run(i, arm):
        """`arm_go`, once the arm holds its share of the sweep's slots (M1-D16); at once where the campaign runs by itself."""
        if slots is None:
            return arm_go(i, arm)
        whole = arm is None or not narrow_of(arm) and plant_case(arm) is None and "cmd" not in arm
        cases = s.get("cases") if whole else None
        n = 1 if not whole or "cmd" in s else min(cjobs if arm is None else inner, len(cases) if cases else int(jobs))
        with slots.held(arm_slots(s, jobs, n), lambda: bool(halt) or STOP.is_set()) as go:
            return arm_go(i, arm) if go else None

    def arm_go(i, arm):
        """One arm in its own copy -> (why it is an error, or None; its scope's row, or None), or None: never started,
        the campaign ended at an arm before it (`arm_stops`, N-12) - decided by that arm, so no later arm starts. The arm
        that ends it stops the arms still running (cause 3, `cut_arms`): each is named `stopped`, its row never read."""
        with LOCK:
            if halt or STOP.is_set():                        # the campaign ended, or the run was stopped: no arm starts
                return None
            running.add(i)
        label = arm_label(arm)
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
            running.discard(i)
            if i in cut or halt or not arm_stops(i, res, arm is None or bool(narrow_of(arm))):
                return res
            halt.append(i)
            cut.update(running)                              # the arms still running when the campaign ended
        cut_arms([tmp / f"arm{j}" for j in cut])
        return res

    def arm_in(i, arm, label, copy):
        scratch_copy(root, copy, include, keep)
        lacks = copy_lacks(copy, keyed) if proof else None    # M1-D14: in place of a clean copy, no test run
        if lacks:
            return lacks, None
        nar = narrow_of(arm)                                  # MV-32: a narrowed command's own clean - no plant
        case, first = (nar[0] if nar else plant_case(arm)), None
        args = nar[1] if nar else plant_args(arm)
        if arm is not None and not nar:
            before = copy_marks(copy) if fn_plant(arm) else None
            err = plant(arm, root, copy, one, env, part(i))
            if err:
                return err, None
            if before is not None:
                written, err = fn_writes(arm, before, copy_marks(copy))
                if err:
                    return err, None                          # cause 4: its reach, the bytes this arm planted on
                wrote[arm["id"]] = (written, plant_reach(arm, root, landed={
                    q: (short_hash(root / q), short_hash(copy / q)) for q in written}))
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
        spec = (dict(one, scopes={name: narrowed(s, arm)}) if arm is not None and "cmd" in arm
                else dict(one, scopes={name: with_args(s, case, args)}) if args else one)
        n_jobs, add = (cjobs, cshare) if arm is None else (arm_jobs(False, jobs, inner), share)
        run = lambda c: run_scopes(spec, [name], copy, task, n_jobs, case=c, mode="redarm", box=box, logs=logs, env_add=add,  # noqa: E731
                                   log_for=lambda n: part(i), anchor=False, record=False,
                                   tracked_fn=lambda _r, _p: [], planted=arm is not None and not nar)["data"]["rows"][0]
        row = run(case or first)
        if first is not None and row["verdict"] == "GO":         # its red's case is green now: the whole scope
            with LOCK, open(part(i), "a", encoding="utf-8") as fh:
                fh.write(f"==== {stamp()} {name} · {label} · GO in {first}: the whole scope, same copy\n")
            row = run(None)
        if arm is not None and graded_none(s, case, row):        # census L-147: counted nothing, proves nothing
            return "its `case` arm graded no case (the scope lists none to check it against)", None
        if arm is not None and not nar:
            with contextlib.suppress(OSError):
                texts[i] = part(i).read_text(encoding="utf-8", errors="replace")
        return None, row

    stood = (f"{len(keyed)} keyed file(s) compared in each arm's copy, no clean copy run"
             + (f" · a copy passed for {copied[0]} {copied[1]}" if copied else " · no copy record"))
    done, halt = {}, []                                      # halt: [the arm the campaign ended at] (N-12)
    running, cut = set(), set()                              # the arms in flight; those the end stopped (cause 3)
    price = campaign_price(logs, box, name, jobs, workers, any(a is None for _i, a in todo),   # before this campaign's own record
                           [a["id"] for _i, a in todo if a is not None and not narrow_of(a)], s, narrow=narrow_pairs(armed))
    live = Live(len(todo), price["est"], workers, path=logs / f"{task}.progress", head=f"redarm {name}: ", show=show,
                basis=basis_phrase(list(price["ests"].values()), box)).begin()   # one line: the campaign's
    try:
        with ThreadPoolExecutor(max_workers=workers) as pool:
            for wave in arm_waves(todo):                     # MV-6: the clean arm alone, then the plant arms
                futs = {i: pool.submit(arm_run, i, arm) for i, arm in wave}
                done.update({i: r for i, f in futs.items() if (r := f.result()) is not None})
    finally:
        live.finish()
        with LIVE_LOCK:                                      # this campaign's copies are gone: their keys with them
            CUT.difference_update(arm_key(tmp / f"arm{j}") for j in cut)
        with LOCK, open(log, "a", encoding="utf-8") as fh:
            if proof:
                fh.write(f"==== {stamp()} {name} · clean: proven by {proof[0]} {proof[1]} (fingerprint {(fp or '?')[:12]})"
                         + (f" - its cases {', '.join(proof[2])}" if proof[2] else "")
                         + f" · {stood}\n")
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
    ended = halt[0] if halt else None
    stop = None if ended is None else label_of(ended)
    never = [i for i, a in todo if i not in done and not narrow_of(a)]
    if proof:
        clean = "PROVEN"
        lines.append(f"{name} · clean: proven by {proof[0]} {proof[1]} (fingerprint {(fp or '?')[:12]})"
                     + (f" - its cases {', '.join(proof[2])}" if proof[2] else "")
                     + f" · {stood}")
    elif 0 in cut or 0 not in done:                         # cause 3: stopped (or never started) by the campaign's end
        clean = "STOPPED"
        lines.append(f"{name} · clean · stopped: the campaign ended at {stop}")
        fails.append(f"clean: stopped: the campaign ended at {stop} - no verdict, so no red of this campaign is counted")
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
            lines += [f"{name} · {label_of(j)} · stopped: the campaign ended at {stop}" for j in sorted(cut) if j]
    nwhy = {}                                                # MV-32: (case, args) -> why its plants' reds prove nothing
    for ca, i in nclean.items():
        if clean not in ("GO", "PROVEN", "STOPPED"):
            break
        lab = label_of(i)
        if i in cut or i not in done:
            nwhy[ca] = narrow_why(f"{'stopped' if i in cut else 'not run'}: the campaign ended at {stop}", None, ca[1])
            lines.append(f"{name} · {lab} · {'stopped' if i in cut else 'not run'}: the campaign ended at {stop}")
            continue
        nwhy[ca] = narrow_why(*done[i], ca[1])
        err, nrow = done[i]
        lines.append(f"{name} · {lab} · " + ("ERROR" if err or nrow.get("crashed") else nrow["verdict"])
                     + (f" ({nwhy[ca]})" if nwhy[ca] else f" ({nrow.get('passed')} passed - its plants' reds count)"))
        if nwhy[ca]:
            fails.append(f"{lab}: {nwhy[ca]}" + ended_words(i == ended, len(never), len(cut)))
    for i, arm in enumerate(plants, 1):
        if clean not in ("GO", "PROVEN", "STOPPED"):
            break
        label = f"plant {arm['id']}" + (f" (case {plant_case(arm)}" + (f" {plant_args(arm)}" if plant_args(arm) else "")
                                        + ")" if plant_case(arm) is not None else "")
        if arm["id"] in held:                                # item 10: not this claim's to arm - nothing recorded
            lines.append(f"{name} · {label} · not armed by this claim (arm owed or moved: the phase-closing V arms it)")
            continue
        if arm["id"] in vouch:
            arms[arm["id"]] = "VOUCHED"
            lines.append(f"{name} · {label} · vouched (red at {vouch[arm['id']][0]} {vouch[arm['id']][1]})")
            continue
        because = f" · re-armed: {why.get(arm['id'], '?')}"
        if i in cut:                                         # cause 3: running when the campaign ended - stopped, no verdict
            arms[arm["id"]] = "STOPPED"
            lines.append(f"{name} · {label} · stopped: the campaign ended at {stop}{because}")
            continue
        if i not in done:                                    # never started: the campaign ended at `stop` (N-12)
            arms[arm["id"]] = "NOT RUN"
            lines.append(f"{name} · {label} · not armed: the campaign ended at {stop}{because}")
            continue
        state, err = arm_state(*done[i])
        row = done[i][1]
        if state == "RED" and plant_args(arm) and nwhy.get((plant_case(arm), plant_args(arm))):
            j = nclean[(plant_case(arm), plant_args(arm))]
            if j in cut or j not in done:
                arms[arm["id"]] = "STOPPED"                  # its narrowed clean has no verdict: the campaign ended first
                lines.append(f"{name} · {label} · red, not counted: {nwhy[(plant_case(arm), plant_args(arm))]}{because}")
                continue
            state, err = "ERROR", nwhy[(plant_case(arm), plant_args(arm))]   # MV-32: a red its own clean does not stand beside
        if err:
            errors += 1
            arms[arm["id"]] = "ERROR"
            lines.append(f"{name} · {label} · ERROR ({err}){because}")
            fails.append(f"{label}: {err} - an error, not a red" + ended_words(i == ended, len(never), len(cut)))
            continue
        honest = state == "RED"
        arms[arm["id"]] = state
        if honest and clean == "STOPPED":                    # no clean verdict stands beside it: no proof, never counted
            lines.append(f"{name} · {label} · red, not counted: the clean arm was stopped{because}")
        elif honest:
            red += 1
            where[arm["id"]] = arm_failed(texts.get(i, ""), name, s, one, root, now["tests"] or {})
            shown_ = failing_checks(texts.get(i, "")) if proof and not copied else []
            lines.append(f"{name} · {label} · RED (proven: {'; '.join(row['reasons'])[:120]}){because}"
                         + (f" · no copy record: its failing check must be the plant's own - "
                            f"{', '.join(shown_[:3]) or 'read it in the log'}{' ...' if len(shown_) > 3 else ''}"
                            if proof and not copied else "")
                         + (f" · reach recorded, not declared: {', '.join(wrote[arm['id']][0][:3])}"
                            f"{' ...' if len(wrote[arm['id']][0]) > 3 else ''}" if arm["id"] in wrote and bare_plant(arm)
                            else ""))
        else:
            green += 1
            lines.append(f"{name} · {label} · GREEN (unfailable){because}")
            fails.append(f"{label}: stayed GO - the scope cannot see this bug" + ended_words(i == ended, len(never), len(cut)))
    secs = round(time.monotonic() - t0, 2)
    unarmed = sum(v == "NOT RUN" for v in arms.values())
    proven = red + len(vouch) if clean in ("GO", "PROVEN") else 0
    if record:
        vis1 = visible_files(root, man, logs)
        if fp is not None and (fingerprint(man, name, root, vis1, tool) != fp
                               or suite_hash(man, name, root, logs) != suite or (tree and tree_id(root, man, logs) != tree)
                               or scope_tests(man, name, root, vis1, logs) != now["tests"]):
            fp = None                          # the bytes moved under the campaign: its arms saw two trees, no proof
        reach = dict(now["reach"], **{i: w[1] for i, w in wrote.items()})   # a function plant's: this arm's (cause 4)
        arm_of = {a["id"]: a for a in plants}
        kept = {} if fp is None or clean == "STOPPED" else {i: reach[i] for i, v in arms.items() if v == "RED" and reach.get(i)
                                                             and reach_holds(arm_of[i], reach[i], root)}
        owed = owed_arms(man, logs, box).get(name) or {}
        charged = {i: owed[i] for i, v in arms.items() if v == "GREEN" and i in owed}       # §14.5 (6): the block charged
        rec = {"ts": stamp(), "task": task, "mode": "redarm", "seconds": secs, "tree": tree or tree_id(root, man, logs),
               "verdict": "NO-GO" if fails or not proven else "GO", "box": box, "python": PYTHON, "arms_at_once": workers,
               "tier": tier, **({"claim": True} if claim else {}), "split": True,
               "scopes": {name: {"plants": arms, "verdict": "NO-GO" if fails or not proven else "GO",
                                 "clean": clean, "fingerprint": fp, "suite": suite, **({"adapter": ad} if ad else {}),
                                 "reach": kept, **landed_, **({"recorded": rec_}
                                                   if (rec_ := {i: wrote[i][0] for i in sorted(kept) if i in wrote
                                                                and bare_plant(arm_of[i])}) else {}),
                                 "tests": now["tests"], "check": now["check"], "expected": s.get("expected"),
                                 "failed_in": {i: f for i, f in where.items() if f and i in kept},
                                 **({"clean_cases": proof[2]} if proof and proof[2] else {}),
                                 **({"charged": charged} if charged else {}),
                                 **({"copy": {"entry": ekey, "rules": rkey, "case": None}}    # the clean arm ran, whole
                                    if not proof else {})}}}
        load, load_source = sample_load()                  # after `secs`: sampling never bills the campaign
        rec.update(load=load, load_source=load_source, cpus=os.cpu_count())
        normalise(rec, man)
        with LOCK, open(logs / "loop_times.jsonl", "a", encoding="utf-8") as fh:
            fh.write(json.dumps(rec, ensure_ascii=False) + "\n")
    counts = (f"redarm: {len(plants)} plants · {red} red · {len(vouch)} vouched · {green} green · {errors} errors · "
              + (f"{unarmed} not armed (ended at {stop}) · " if unarmed else "")
              + (f"{len(cut)} stopped (ended at {stop}) · " if cut else "")
              + f"scope {name} · {duration_text(secs)} · {workers} arm(s) at a time · box {box} · log {rel(log, root)}")
    if PROGRESS and PIPE is not None:                      # the campaign's line on a pipe (item 4, M1-T80)
        PIPE.say(f"campaign {name} {sum(v in ('RED', 'GREEN', 'ERROR') for v in arms.values())}/{len(plants)} plants · "
                 f"RED {red} · GREEN {green} · ERROR {errors} · {duration_text(secs)}")
    return result(counts, failures=fails, lines=lines,
                  nogo=None if not fails and proven else ("zero plants red" if not fails else None),
                  red=red, green=green, errors=errors, clean=clean, workers=workers, vouched=vouch,
                  rearmed={i: why.get(i) for i in (a["id"] for a in armed)}, swept=swept, left=left,
                  unarmed=unarmed, ended=(plants[ended - 1]["id"] if ended <= len(plants) else label_of(ended)) if ended else None,
                  stopped=["clean" if j == 0 else plants[j - 1]["id"] if j <= len(plants) else label_of(j) for j in sorted(cut)],
                  landed=landed, arms=arms, narrowed={label_of(i): (None if not nwhy.get(ca) else nwhy[ca]) for ca, i in nclean.items()
                                                      if ca in nwhy})


def sweep_plan(man, root, box, logs, tool=None):
    """The sweep's reading of each armed scope, in manifest order, nothing started: [{name, moved (re-armed), here (1:
    swept on this box), vouch, line, fail, owed}] - `moved_sweep` runs the moved ones, `--redarm --moved --eta` estimates them.
    A scope with an `arm owed` (item 10, §14.5 (3)) is moved whatever its proofs say, `owed` {plant id: task} armed by
    force but `unlanded` (M1-D45: a claim left them unlanded - armed where this landing's proof falls); one the sweep cannot arm here (NOT RUN, a placeholder, another box's, `manual`) names each owed plant, a fail."""
    bl, out, visible, owed = blocked(man), [], None, owed_arms(man, logs, box)
    unl = owed_unlanded(man, logs, box)
    for name, s in man["scopes"].items():
        if not (isinstance(s, dict) and s.get("plants")):
            continue
        p = {"name": name, "moved": False, "here": 0, "vouch": {}, "line": None, "fail": None, "owed": owed.get(name) or {},
             "unlanded": unl.get(name) or set()}                  # M1-D45: owed, landed here, their proof decides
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
            p.update(here=1, vouch=vouch, moved=not (vouch and not why) or bool(p["owed"]))
            if not p["moved"]:
                p["line"] = f"{name} · proven by {proof_words(vouch)} - not moved"
        if p["owed"] and not p["here"]:
            p["fail"] = "; ".join([p["fail"]] * bool(p["fail"]) + [f"{name} · arm owed by {t}: cannot be armed here - "
                                                                    f"{p['line'] or 'NOT RUN'}" for i, t in sorted(p["owed"].items())])
    return out


def moved_sweep(man, root, task, jobs, box=None, logs=None, tool=None):
    """--redarm --moved, the heavy tier's re-proof sweep (PLAYBOOK §A.2): every armed scope with a plant its proof no
    longer vouches for on this box (`plant_proofs`: no red yet, a file it reaches moved, a test it failed in, its check
    or its `expected`) is red-armed, one campaign each, re-arming those plants alone and writing its own record; the rest
    are named with the proof each plant stands on. GO only when every campaign is GO; nothing moved is GO, named; no
    armed scope at all is NO-GO.
    M1-D16: the campaigns of the scopes that share the machine (`sweep_shares`) run first, side by side, the longest
    first, their arms within one limit of `jobs` slots (`Slots`); then the others, one after another, each alone.
    Lines and verdict stay in manifest order."""
    box, root = box or this_box(), Path(root)
    logs = Path(logs) if logs else logs_of(man, root)
    if not any(isinstance(s, dict) and s.get("plants") for s in man["scopes"].values()):
        return result(f"moved: 0 of 0 armed scopes, plants RED 0, GREEN 0, ERROR 0 · box {box}",
                      nogo="no scope declares plants - nothing to sweep (§8: a check ships red-armed)")
    plan = sweep_plan(man, root, box, logs, tool)
    t0, lines, fails, n = time.monotonic(), [], [], {"moved": 0, "here": 0, "red": 0, "green": 0, "errors": 0}
    moved = [p["name"] for p in plan if p["moved"]]
    price = {i: campaign_eta(man, i, root, jobs, box, logs, "auto", landing=True) for i in moved}
    est = {i: c["secs"] for i, c in price.items()}            # each campaign at its last seconds on this box (else its basis chain)
    beside, alone = sweep_order(man, est, jobs)
    slots, done = Slots(jobs), {}
    live = Live(len(est), est, max(1, min(len(beside), int(jobs))), path=logs / f"{task}.progress",
                head="redarm --moved: ").begin()              # one line, the sweep's

    def campaign(p, shared=None):
        """One scope's campaign -> (its lines, its failures, its counts)."""
        name = p["name"]
        live.start(name)
        try:
            r = redarm(man, name, root, task, jobs, box=box, logs=logs, tool=tool, tier="complete", show=False,
                       force=set(p["owed"]) - p["unlanded"], settle=p["unlanded"], slots=shared)
        except Refused as exc:
            return [f"{name} · refused ({exc})"], [f"redarm {name}: {exc}"], {}
        finally:
            live.end(name)
        owed = [f"{name} · arm owed by {t}: {(r['data'].get('arms') or {}).get(i, 'not armed')}"
                for i, t in sorted(p["owed"].items())]        # §14.5 (3): one line per owed plant
        return (r["lines"] + [r["counts"]] + owed,
                [f"redarm {name}: {x}" for x in (r["failures"] or ([r["nogo"]] if r["nogo"] else []))], r["data"])

    by = {p["name"]: p for p in plan}
    try:
        if beside:
            with ThreadPoolExecutor(max_workers=max(1, int(jobs))) as pool:
                futs = {i: pool.submit(campaign, by[i], slots) for i in beside}
                done.update({i: f.result() for i, f in futs.items()})
        for i in alone:
            done[i] = campaign(by[i])
    finally:
        live.finish()
    for p in plan:                                            # manifest order, whatever order they ended in
        n["here"] += p["here"]
        if not p["moved"]:
            lines.append(p["line"])
            fails += [p["fail"]] if p["fail"] else []
            continue
        n["moved"] += 1
        says, bad, data = done[p["name"]]
        lines, fails = lines + says, fails + bad
        for k in ("red", "green", "errors"):
            n[k] += data.get(k, 0)
    if beside:
        lines.append(f"{len(beside)} group(s) side by side within {slots.total} slots (at most {slots.peak} held at once), then "
                     f"{len(alone)} alone, one after another")
    if not n["moved"] and not fails:
        lines.append(f"nothing moved: every armed scope on this box stands on its proof ({n['here']})")
    left = owed_count(owed_arms(man, logs, box))                  # §14.5 (4): the V's gate reads ` · 0 arms owed`
    if left and not fails:
        fails.append(f"{left} arms still owed - each named above; the complete tier refuses until none is")
    counts = (f"moved: {n['moved']} of {n['here']} armed scopes, plants RED {n['red']}, GREEN {n['green']}, "
              f"ERROR {n['errors']} · {duration_text(time.monotonic() - t0)} · box {box} · {left} arms owed")
    return result(counts, failures=fails, lines=lines, slots=slots.peak, **n)


def sweep_order(man, est, jobs):
    """(the scopes the sweep runs side by side, longest first; those it runs one after another, in manifest order) of the
    moved ones, `est` {name: seconds} (M1-D16). One job, or one sharing scope: nothing to run beside, all in order."""
    beside = sorted((i for i in est if sweep_shares(man["scopes"][i])), key=lambda i: -(est[i] or 0.0))
    if int(jobs) < 2 or len(beside) < 2:
        return [], list(est)
    return beside, [i for i in est if i not in beside]


def sweep_seconds(man, price, jobs):
    """The sweep's length from its campaigns' prices {name: `campaign_eta`'s}: those side by side at the longest one, or
    their slots x seconds over the jobs where that is more; the others summed (M1-D16)."""
    beside, alone = sweep_order(man, {i: c["secs"] for i, c in price.items()}, jobs)
    held = lambda i: min(int(jobs), arm_slots(man["scopes"][i], jobs) * max(1, price[i].get("workers") or 1))  # noqa: E731
    side = max([price[i]["secs"] for i in beside] + [sum(price[i]["secs"] * held(i) for i in beside) / max(1, int(jobs))])
    return side + sum(price[i]["secs"] for i in alone)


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
    wording and the schedule keys aside (M1-D16: `arms_at_once` raised is no change of a check, so no claim arms the
    scope's plants again for it, as no key reads it); None when `olds` is no mapping."""
    if not isinstance(olds, dict):
        return None
    canon = lambda s: json.dumps({k: v for k, v in s.items() if not is_note(k) and k not in SCHEDULE_KEYS}  # noqa: E731
                                 if isinstance(s, dict) else s, sort_keys=True)
    return {n: Change.of(s, olds.get(n)) for n, s in man["scopes"].items()
            if n not in olds or not isinstance(olds[n], dict) or canon(s) != canon(olds[n])}


class Change(str):
    """A scope's manifest change, `added` or `changed`, and per plant what moved in it (item 10, `m1_contrat.md` §14.5):
    `new` the plants its old entry lacked (armed at the claim), `checked` those whose check moved - the scope's own entry
    (`check_key`'s part of it) or the plant's own - each `arm owed` at a regular task's claim."""
    new, checked = frozenset(), frozenset()

    @classmethod
    def of(cls, s, old):
        ids = lambda e: {a["id"]: reach_entry(a) for a in (e.get("plants") or []) if isinstance(a, dict) and "id" in a}  # noqa: E731
        now = ids(s) if isinstance(s, dict) else {}
        if not isinstance(old, dict):
            c = cls("added")
            c.new = frozenset(now)
            return c
        was, c = ids(old), cls("changed")
        part = lambda e: {k: v for k, v in e.items() if not is_note(k) and k not in ("plants", "paths", "expected")  # noqa: E731
                          + SCHEDULE_KEYS}
        c.new = frozenset(i for i in now if i not in was)
        c.checked = frozenset(i for i in now if i in was and (part(s) != part(old) or now[i] != was[i]))
        return c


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


# ------------------------------------------- carry: the passes kept past an edit to the harness alone (M1-D13)
def harness_files(man):
    """The declared files of the harness: this runner, then the manifest's `harness` - the scripts that start a check and
    grade nothing. Editing one says nothing of the code under test; `carry` keeps a pass past these alone."""
    return (RUNNER,) + tuple(man.get("harness") or () if "harness" not in top_errors(man) else ())


def runs_as(root, p):
    """A harness file's hash today: the runner's is this file's, the key every pass is written under."""
    return file_sha256(Path(__file__) if p == RUNNER else Path(root) / p)


def read_passes(man, path):
    """(the harness files' hashes then, {scope: its pass then}) of a passes file - one `carry` wrote, or one taken by hand in
    its shape: `runner`, `scopes` {name: {entry, members {path: sha256}, ...}}, `harness` where it has one. The hashes of
    the declared harness files alone are read: any other file reads as it is today. It vouches for nothing: a pass is
    carried only where loop_times.jsonl holds its run."""
    try:
        d = json.loads(Path(path).read_text(encoding="utf-8"))
        scopes = {n: e for n, e in d["scopes"].items() if isinstance(e["members"], dict) and isinstance(e["entry"], dict)}
        seen = [(RUNNER, d["runner"])] + list((d.get("harness") or {}).items())
    except (OSError, ValueError, KeyError, TypeError, AttributeError) as exc:
        raise Refused(f"carry: {shown(str(path))} is no passes file ({type(exc).__name__}: {exc})")
    seen += [(p, h) for e in scopes.values() for p, h in e["members"].items()]
    was = {}
    for p, h in seen:
        if p in harness_files(man) and was.setdefault(p, h) != h:
            raise Refused(f"carry: {shown(str(path))} holds two hashes of {p} - its passes were not earned under one harness")
    return was, scopes


def pass_moved(man, name, root, visible, then):
    """What moved in a scope's pass since the passes file: its entry's first key, or the files that are no harness file -
    each named -> a phrase, or None when nothing did."""
    aside = lambda s: {k: v for k, v in s.items() if not is_note(k) and k not in ("plants",) + SCHEDULE_KEYS}    # noqa: E731
    a, b, own = aside(then["entry"]), aside(man["scopes"][name]), harness_files(man)
    if a != b:
        return "its manifest entry moved: " + ", ".join(f"`{k}`" for k in sorted(set(a) | set(b)) if a.get(k) != b.get(k))
    now = {p: file_sha256(Path(root) / p) or "absent" for p in pass_files(man["scopes"][name], root, visible)}
    old = then["members"]
    out = [p for p in sorted(set(now) | set(old)) if p not in own and now.get(p) != old.get(p)]
    return f"{', '.join(out[:3])}{f' (+{len(out) - 3})' if len(out) > 3 else ''} moved" if out else None


def carry_graded(s, root, moved):
    """The moved harness files a scope grades itself - one a plant of its patches, or the runner under its `paths`: an edit
    there is an edit to what the scope tests, so nothing of it is carried."""
    rx, hit = globs(s.get("paths")), set()
    for a in s.get("plants") or []:
        patch = str(a.get("patch") or "") if isinstance(a, dict) else ""
        with contextlib.suppress(OSError, UnicodeDecodeError):
            hit |= set(patch_targets((Path(root) / patch).read_text(encoding="utf-8")) if patch.endswith((".patch", ".diff")) else ())
    return sorted(p for p in moved if p in hit or (p == RUNNER and rx is not None and rx.match(p)))


def carry_scope(man, name, root, visible, logs, box, ad, recs, moved):
    """One scope's entry of a `carry` record -> (entry or None, plants kept, why its pass is not kept or None). Its pass, or
    each case's, is kept when the record holds it GO on today's bytes with the moved harness files read as they were
    (`moved`: {path: sha256 then}), and no run spoke on today's bytes since - a red there stays the newest word. Each red
    arm is kept by `plant_proofs`' own rules read the same way: one it would re-arm for any other cause is not kept."""
    s, ent, src = man["scopes"][name], {}, lambda t, ts: {"task": t.split(", carried by ")[0], "ts": ts}    # noqa: E731
    keys = [(fingerprint(man, name, root, visible, was=w), suite_hash(man, name, root, logs, w)) for w in (moved, None)]
    (fp0, su0), (fp1, su1) = keys
    today = green_state(name, logs, box, fp1, su1, ad, recs=recs)
    then = green_state(name, logs, box, fp0, su0, ad, recs=recs)
    why = None
    if today:
        why = f"red on today's bytes since {today[2]} by {today[1]}" if today[0] == "NO-GO" else None
    elif outside(s) or fp1 is None or su1 is None:
        why = OUTSIDE_WHY if outside(s) else "its files cannot be read"
    elif then and then[0] == "GO":
        ent = {"verdict": "GO", "fingerprint": fp1, "suite": su1, "from": {"whole": src(then[1], then[2])}, **then[3]}
    else:
        why = "no pass of it stood under that harness"
    if not ent and fp1 is not None and su1 is not None and not outside(s):
        ids = {c for r in recs for e in [(r.get("scopes") or {}).get(name)] if isinstance(e, dict) for c in e.get("case_go") or {}}
        ids -= set(case_greens(name, logs, box, fp1, su1, ad, ids, recs=recs)) | set(case_reds(name, logs, box, fp1, su1, ad, ids, recs=recs))
        got = case_greens(name, logs, box, fp0, su0, ad, ids, recs=recs) if not (today and today[0] == "GO") else {}
        if got:
            ent = {"case_fingerprint": fp1, "suite": su1, "case_go": {c: n for c, (_t, _s, n) in sorted(got.items())},
                   "case_red": [], "from": {"cases": {c: src(t, ts) for c, (t, ts, _n) in sorted(got.items())}}}
    proofs = {}
    if s.get("plants"):
        vouched, _why, now = plant_proofs(man, name, root, logs, box, visible=visible, was=moved, recs=recs)
        check, arms = check_key(man, name), {a["id"]: a for a in s["plants"] if isinstance(a, dict)}
        swap = lambda d, ps: {p: (runs_as(root, p) or "absent")[:16] if p in moved and p in ps else h for p, h in d.items()}    # noqa: E731
        for pid in sorted(vouched):
            r, sc = now["from"][pid]
            tests, reach = swap(sc["tests"], sc["tests"]), swap(sc["reach"][pid], arm_scripts(arms[pid], root))
            if (check, tests, reach) == (sc.get("check"), sc["tests"], sc["reach"][pid]):
                continue                                              # it stands on today's bytes as it is
            p = proofs.setdefault((r["task"], r["ts"]), {
                "from": {"task": r["task"], "ts": r["ts"]}, "plants": {}, "reach": {}, "failed_in": {}, "tests": tests,
                "check": check, "adapter": ad, **({"expected": sc["expected"]} if "expected" in sc else {})})
            p["plants"][pid], p["reach"][pid] = "RED", reach
            p["failed_in"][pid] = (sc.get("failed_in") or {}).get(pid)
    if proofs:
        ent["proofs"] = list(proofs.values())
    if ent and ad:
        ent["adapter"] = ad
    return ent or None, sum(len(p["plants"]) for p in proofs.values()), why


def write_passes(man, root, visible, logs, box, ad, path, why):
    """The passes file of today's tree: each scope's pass that stands, the files it is keyed on and the harness it was read
    under - what the next edit to the harness carries from. -> how many passes it holds."""
    recs, out = green_recs(logs), {}
    for name, s in man["scopes"].items():
        if name in blocked(man) or not s.get("paths") or outside(s):
            continue
        fp, su = fingerprint(man, name, root, visible), suite_hash(man, name, root, logs)
        st = green_state(name, logs, box, fp, su, ad, recs=recs)
        if st and st[0] == "GO":
            out[name] = {"task": st[1], "ts": st[2], "box": box, "fingerprint": fp, "suite": su, "entry": s, "members": {
                p: file_sha256(Path(root) / p) or "absent" for p in sorted(pass_files(s, root, visible))}}
    body = {"made": stamp(), "why": why, "runner": runs_as(root, RUNNER), "harness": {p: runs_as(root, p) for p in harness_files(man)},
            "scopes": out}
    Path(path).write_text(json.dumps(body, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    return len(out)


def cmd_carry(man, root, task, src):
    """`carry --from <passes.json> --task <ID>` (M1-D13): after an edit to the harness alone, the passes and red arms earned
    under the harness that file names, kept on today's as one `mode: carry` record - nothing run. Each names the run it
    came from; a scope whose entry or any other file moved is not carried, the file named. It trusts that the harness
    edit left what each check runs as it was (the entry is compared, a script's inside is not): a script edit that changes
    a filter, a flag or a variable is the editing task's to show. Then `<logs_dir>/<TASK>.passes.json`, for the next one."""
    root, box, logs, ad = Path(root), this_box(), logs_of(man, root), adapter_of(man)
    was, held = read_passes(man, src)
    visible = visible_files(root, man, logs)
    if visible is None or ad is None:
        raise Refused("carry: the tree or `adapter_vars` cannot be read - no key of a pass can be told")
    now = {p: runs_as(root, p) for p in dict.fromkeys(harness_files(man) + tuple(was))}
    if None in now.values():
        raise Refused(f"carry: {', '.join(p for p, h in now.items() if h is None)} of the harness cannot be read")
    moved = {p: h for p, h in was.items() if h != now[p]}
    recs, bl, ents, lines, n_pass, n_arm, n_not, stood = green_recs(logs), blocked(man), {}, [], 0, 0, 0, 0
    lines += [f"harness: {p} moved {h[:12]} -> {now[p][:12]}" for p, h in sorted(moved.items())]
    lines += [f"harness: {p} - no hash of it in the passes file: read as it is today" for p in now if p not in was]
    for name in sorted(set(man["scopes"]) | set(held)) if moved else ():
        s = man["scopes"].get(name)
        if s is None or name in bl or not s.get("paths"):
            why, ent, arms = "gone from the manifest" if s is None else bl.get(name) or "no `paths`: keyed on the whole tree", None, 0
        elif own := carry_graded(s, root, moved):
            why, ent, arms = f"it grades {', '.join(own)}", None, 0
        else:
            ent, arms, why = carry_scope(man, name, root, visible, logs, box, ad, recs, moved)
            why = why and name in held and pass_moved(man, name, root, visible, held[name]) or why
        whole = bool(ent and ent.get("verdict"))
        stood += name in held and not whole and not why              # its pass stands on today's bytes as it is
        n_pass, n_arm = n_pass + whole, n_arm + arms
        if ent:
            ents[name] = ent
        said = ([f"pass of {ent['from']['whole']['ts']} by {ent['from']['whole']['task']}"] if whole else
                [f"{len(ent['case_go'])} case(s)"] if ent and ent.get("case_go") else []) + ([f"{arms} red arm(s)"] if arms else [])
        if said:
            lines.append(f"{name} · carried: {' · '.join(said)}")
        if why and name in held and not whole:
            n_not += 1
            lines.append(f"{name} · pass not carried: {why}")
    if ents:
        rec = {"ts": stamp(), "task": task, "mode": "carry", "seconds": 0.0, "verdict": "GO", "tree": tree_id(root, man, logs),
               "box": box, "from": rel(Path(src).resolve(), root), "harness": {p: [h, now[p]] for p, h in sorted(moved.items())}, "scopes": ents}
        with LOCK, open(logs / "loop_times.jsonl", "a", encoding="utf-8") as fh:   # append-only: one line
            fh.write(json.dumps(rec, ensure_ascii=False) + "\n")
    keep = logs / f"{task}.passes.json"
    n = write_passes(man, root, visible, logs, box, ad, keep, f"the passes standing after {task}'s carry")
    lines.append(f"passes: {n} stand on this tree - {rel(keep, root)} (the next harness edit's --from)")
    return result(f"carry: {n_pass} pass(es) and {n_arm} red arm(s) carried · {n_not} pass(es) not carried · "
                  f"{f'{stood} standing already · ' if stood else ''}{len(moved)} harness file(s) "
                  f"moved · nothing run · box {box}", lines=lines, carried=sorted(ents),
                  nogo="nothing carried: no pass or red arm stood under that harness on the bytes as they are" if moved and not ents and not stood else None)


# ------------------------------------------- copies: each annex tool against the root's own PLAYBOOK.md marker (item 6)
COPY_MARKER_RE = re.compile(r"^<!-- pb:file (tools/pb/[\w./-]+) md5:([0-9a-f]{12}) -->$")    # the annex's marker line
COPY_VERSION_RE = re.compile(r"^\*\*Version:? ?([0-9]+(?:\.[0-9]+)*)")
COPY_STATES = ("OK", "PROPOSED", "DRIFT", "ADOPTION OWED", "ABSENT")
COPY_OWED = ("TODO", "IN PROGRESS", "BLOCKED", "DEFERRED")                  # a TE-V<N> in these: its swap not run yet
PROPOSALS = "tools/pb/proposals.md"
PLAN_ID_RE = re.compile(r"^## [0-9]*M[0-9.]+[a-z]?-(\S+)")


def copy_md5(path):
    """A copy's md5, 12 characters, its CRLF read as LF - a Windows checkout of an unchanged tool is no drift."""
    return hashlib.md5(Path(path).read_bytes().replace(b"\r\n", b"\n")).hexdigest()[:12]


def copy_markers(text):
    """[(tools/pb/<file>, marker md5)] of a PLAYBOOK.md copy's `<!-- pb:file ... -->` lines, in order, each file once."""
    out, seen = [], set()
    for ln in text.splitlines():
        m = COPY_MARKER_RE.match(ln.rstrip("\r"))
        if m and m.group(1) not in seen:
            seen.add(m.group(1))
            out.append((m.group(1), m.group(2)))
    return out


def open_proposals(root):
    """{(tools/pb/<file>, md5): block id} of `tools/pb/proposals.md`'s rows whose `State` is `open` (`| Block | Tool | md5 |
    Red shown | What it fixes | Approval | State |`); no file -> {}. A row stands for a copy by its md5 alone: an edit made
    after the row is no longer the row's, and reads DRIFT."""
    try:
        text = (Path(root) / PROPOSALS).read_text(encoding="utf-8")
    except FileNotFoundError:
        return {}
    except (OSError, UnicodeDecodeError) as exc:
        raise Refused(f"copies: {PROPOSALS} cannot be read ({type(exc).__name__}) - an open proposal cannot be told from drift")
    out = {}
    for ln in text.splitlines():
        cells = [c.strip().strip("`").strip() for c in ln.strip().strip("|").split("|")]
        if len(cells) < 7 or cells[0] == "Block" or not cells[0] or set(cells[0]) <= set("-: "):
            continue
        tool = cells[1] if cells[1].startswith("tools/pb/") else "tools/pb/" + cells[1]
        if cells[-1].lower() == "open" and re.fullmatch(r"[0-9a-f]{12}", cells[2]):
            out.setdefault((tool, cells[2]), cells[0])
    return out


def plan_state(line):
    """A `- Status:` line's word: TODO, IN PROGRESS, DONE, BLOCKED, DEFERRED, N/A, or ? - its `**` and backticks dropped."""
    t = re.sub(r"^-\s*\**Status\**:\s*", "", line.strip()).lstrip("*` ").upper()
    return next((w for w in ("IN PROGRESS", "TODO", "DONE", "BLOCKED", "DEFERRED", "N/A") if t.startswith(w)), "?")


COPY_SWAP_RE = re.compile(r"^## [0-9]*M[0-9.]+[a-z]?-TH-adopt-[A-Za-z0-9]+ · Adopt the toolkit — the tools v([0-9]+(?:\.[0-9]+)*)"
                          r" changed(?: |$)")                         # the roll-out's tool swap, told by its title (SWAP_TITLE)


def copy_roots(root):
    """The roots whose plans speak for the toolkit at `root` (M1-D44, X-63): the root, then `<root>/<t>` for each folder
    `tools/pb/tracks/<t>/` whose `<root>/<t>` is a folder - a shared toolkit (`notebooks/`) holds no milestones/ of its own,
    its plans sit in the tracks it serves. check_drift.sh reads the same roots, and the listed roots under it besides."""
    r = Path(root)
    with contextlib.suppress(OSError):
        tracks = sorted(t.name for t in (r / "tools" / "pb" / "tracks").iterdir() if t.is_dir() and (r / t.name).is_dir())
        return [r] + [r / t for t in tracks]
    return [r]


def adoption_reads(plan, version):
    """(live, [TE-V<version> states], [states of the version's tool swap]) of one plan: live where a block is TODO or IN
    PROGRESS; the swap is a `TH-adopt-<x>` titled `Adopt the toolkit — the tools v<version> changed`. A heading or a Status
    inside a code fence is text. An unreadable plan reads (False, [], [])."""
    try:
        lines = plan.read_text(encoding="utf-8", errors="replace").splitlines()
    except OSError:
        return False, [], []
    fence, at, swap, live, te, sw = None, None, False, False, [], []
    for ln in lines:
        s = ln.strip()
        if fence:
            fence = None if s.startswith(fence) and not s.strip(fence[0]) else fence
            continue
        if s.startswith(("```", "~~~")):
            fence = s[:3]
            continue
        m = PLAN_ID_RE.match(ln)
        if m or ln.startswith(("# ", "## ")):
            at = m.group(1).rstrip(".-") if m else None
            swap = bool((w := COPY_SWAP_RE.match(ln)) and w.group(1) == version)
        elif at is not None and re.match(r"^- \**Status\**:", ln):
            st = plan_state(ln)
            live |= st in ("TODO", "IN PROGRESS")
            if at == f"TE-V{version}":
                te.append(st)
            if swap:
                sw.append(st)
            at, swap = None, False
    return live, te, sw


def adoption_owed(root, version):
    """[(plan, state)] of the live plans (one TODO or IN PROGRESS block at least) whose `<pfx>-TE-V<version>` is TODO, IN
    PROGRESS, BLOCKED or DEFERRED - the copy's swap not run yet - read in the plans of `copy_roots`; none while any of
    those plans, live or closed, holds that `TE-V<version>` or its tool swap DONE: a DONE swap ends the owing, and a parked
    milestone's block keeps no root owed after a later plan's swap ran (M1-D44, X-51). N/A owes nothing and ends nothing."""
    owing, ran = [], False
    for r in copy_roots(root):
        for plan in sorted(r.glob("milestones/*/*implementation_plan.md")):
            live, te, sw = adoption_reads(plan, version)
            ran |= "DONE" in te or "DONE" in sw
            if live and any(st in COPY_OWED for st in te):
                owing.append((plan, next(st for st in te if st in COPY_OWED)))
    return [] if ran else owing


def copy_state(got, marker, block, owed):
    """One annex file's state (item 6, the contract's order): the root lacks it -> ABSENT; the root's swap not run ->
    ADOPTION OWED, never DRIFT; equal to its marker -> OK; equal to an open proposal's md5 -> PROPOSED; else DRIFT."""
    if got is None:
        return "ABSENT"
    if owed:
        return "ADOPTION OWED"
    if got == marker:
        return "OK"
    return "PROPOSED" if block else "DRIFT"


def cmd_copies(root):
    """`copies`: each annex file in the root's tools/pb/ against its own PLAYBOOK.md copy's marker, CRLF read as LF - OK,
    PROPOSED <block> (an open row of tools/pb/proposals.md holds its md5), DRIFT, ADOPTION OWED (a live plan's TE-V<N> of
    the copy's version not DONE, and no plan's TE-V<N> or swap DONE - the root's plans and its tracks': `adoption_owed`),
    ABSENT (a project extracts the tools it uses: no NO-GO). Read-only: no log, no record, nothing written - NO-GO on a
    drifted copy alone."""
    try:
        text = (Path(root) / "PLAYBOOK.md").read_text(encoding="utf-8", errors="replace")
    except OSError as exc:
        raise Refused(f"copies: no PLAYBOOK.md at the root ({type(exc).__name__}) - nothing to read the tools against")
    marks = copy_markers(text)
    if not marks:
        raise Refused("copies: the root's PLAYBOOK.md holds no `<!-- pb:file ... -->` marker - nothing to read the tools against")
    ver = next((m.group(1) for m in map(COPY_VERSION_RE.match, text.splitlines()) if m), None)
    owed, rows = bool(ver and adoption_owed(root, ver)), open_proposals(root)
    lines, tally = [], dict.fromkeys(COPY_STATES, 0)
    for path, marker in marks:
        f = Path(root) / path
        got = copy_md5(f) if f.is_file() else None
        block = rows.get((path, got))
        state = copy_state(got, marker, block, owed)
        tally[state] += 1
        lines.append(f"copy {path[len('tools/pb/'):]} {state}{' ' + block if state == 'PROPOSED' else ''} · md5 {got or '-'}"
                     f" · marker {marker}")
    counts = f"copies: {len(marks)} files · " + " · ".join(f"{k} {tally[k]}" for k in COPY_STATES)
    return result(counts, lines=lines, nogo=f"{tally['DRIFT']} drifted" if tally["DRIFT"] else None, states=tally)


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
                mchanges=False, label=None, tool=None, proven=None, fresh=None, tier="changed", owed=None, unlanded=None,
                landings=None):
    """What the loop adds to its scopes (PLAYBOOK §8, §A.2): the plants of every scope added or changed
    since the base run, and must each go NO-GO - unless each plant's red-arm proof on this box, any task's, stands
    (`plant_proofs`, M1-T65: then the scope is not armed; else only its moved plants are; `proven` collects {scope:
    "<task> <ts> (<plants>)"} for the claim's record); a function plant with no `targets` arms once, its reach recorded (M1-D19); a campaign that does run is recorded like an explicit `--redarm` (agenda A-45: its proof is read
    by the next claim) and takes its clean copy from a pass on these bytes - the claim's own (`fresh`: {scope: (task,
    ts, fingerprint)}) or the record's; a scope the claim itself ran red (`fresh` {scope: None}) arms nothing: the
    claim is NO-GO already. The flags. The base is the task's own start (`loop_base`, which hands `changed`,
    `mchanges` and `label` in); a `--base` commit reads git; passing neither reads HEAD. -> (lines, failures).
    A regular task's claim (`tier` "smoke"; item 10, `m1_contrat.md` §14.5 (2)): a plant the task added, or whose newest
    arm read GREEN, is armed; one whose check it changed (`Change.checked`, or a file of its own check it moved -
    `touched_plants`) is landed and not armed - `arm owed`, one line per scope, `owed` ({scope: [plant]}) filled for
    the record; one that cannot land makes the claim NO-GO at once. M1-D45: a function plant touched only through a
    planting script other plants share (`touched_plants` "shared") is owed and NOT landed - its own line, `unlanded`
    ({scope: [plant]}) filled for the record, the V's sweep lands it and its proof decides; a scope holding no other work
    is neither landed nor proved. `landings` ({scope: {plants, workers, seconds}}) gets each landing this claim ran -
    `--eta`'s basis. Every other tier arms as v13 does."""
    rev, lines, fails = base_sha or "HEAD", [], []
    label = label or rev[:12]
    manifest_rel = rel(manifest, root)
    block = find_block(root, task) if block is False else block
    changed = changed_paths(root, rev, git) if changed is False else changed
    mchanges = manifest_changes(man, root, manifest, rev, git) if mchanges is False else mchanges
    if mchanges is None:
        lines.append(f"plants: {manifest_rel} as of {label} cannot be read - the scopes added or changed are unknown")
    bl, logs, visible = blocked(man), logs_of(man, root), False
    states = plant_states(logs, box) if tier == "smoke" else {}
    touched = touched_plants(man, root, changed, states) if tier == "smoke" and changed else {}
    for n, how in sorted({**dict.fromkeys(touched), **(mchanges or {})}.items()):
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
        defer = claim_defer(how, touched.get(n) or {}, states.get(n) or {}) if tier == "smoke" else set()
        if defer and how is None and set(touched.get(n) or {}) == defer:     # M1-D45: nothing here to land or to arm
            lines.append(unlanded_line(n, s, root, defer, changed))
            if owed is not None:
                owed[n] = sorted(defer)
            if unlanded is not None:
                unlanded[n] = sorted(defer)
            continue
        landing = scope_landing(man, n, root, logs, jobs, task=task, skip=defer)
        if landings is not None and landing["fresh"]:
            landings[n] = {"plants": landing["fresh"], "workers": landing["workers"], "seconds": landing["seconds"]}
        vouch, why, _now = plant_proofs(man, n, root, logs, box, tool, visible, landing=landing)
        if vouch and not why:
            lines.append(f"{n} · red-arm proven by {proof_words(vouch)} - not re-run")
            if proven is not None:
                proven[n] = proof_words(vouch)
            continue
        only = None
        if tier == "smoke":                              # item 10: what this claim arms, what it leaves owed to the V
            arm_, owe_, bad_ = claim_split(s, how, touched.get(n) or {}, vouch, states.get(n) or {}, landing)
            fails += [f"plant {i} cannot land: {w} - the claim is NO-GO, never an arm owed (M1-T74)" for i, w in bad_.items()]
            lines += [f"{n} · plant {i} · cannot land: {w}" for i, w in bad_.items()]
            un_ = [i for i in owe_ if i in defer]
            if len(owe_) > len(un_):
                lines.append(f"{n} · arm owed: {len(owe_) - len(un_)} plant(s) landed, not armed — the phase-closing V "
                             "arms them (§8)")
            if un_:
                lines.append(unlanded_line(n, s, root, un_, changed))
                if unlanded is not None:
                    unlanded[n] = sorted(un_)
            if owe_ and owed is not None:
                owed[n] = sorted(owe_)
            if bad_ or not arm_:
                continue
            only = set(arm_)
        fp, mine = fingerprint(man, n, root, visible, tool), (fresh or {}).get(n)
        try:
            r = redarm(man, n, root, task, jobs, box=box, tool=tool, claim=True, tier=tier, only=only, skip=defer,
                       given=mine[:2] if mine and fp is not None and mine[2] == fp else None)
        except Refused as exc:
            lines.append(f"{n} · refused ({exc})")
            fails.append(f"redarm {n}: {exc}")
            continue
        lines += r["lines"] + [r["counts"]]
        fails += [f"redarm {n}: {x}" for x in (r["failures"] or ([r["nogo"]] if r["nogo"] else []))]
    return lines + loop_flags(block, changed, mchanges, man, manifest_rel, task, label), fails


def claim_split(s, how, touched, vouch, states, landing):
    """A regular task's claim over one scope (§14.5 (2)) -> (arm, owed, cannot land {id: why}): of the plants no proof
    vouches for, those it added (`Change.new`, or a scope `added`) or whose newest arm read GREEN are armed; those whose
    check it changed (`Change.checked`, or a file of their own moved - `touched` "own") are owed, a function plant among
    them that cannot land its own refusal; the rest of a scope the manifest changed armed as v13 arms them, of a scope
    only `touched`, left to the V (`moved`)."""
    ids = [a["id"] for a in s.get("plants") or [] if isinstance(a, dict) and a.get("id") not in vouch]
    new = set(ids) if how == "added" else set(getattr(how, "new", ()))
    checked = set(getattr(how, "checked", ())) | {i for i, k in touched.items() if k in ("own", "shared")}
    arm, owed = [], []
    for i in ids:
        if i in new or states.get(i) == "GREEN":
            arm.append(i)
        elif i in checked:
            owed.append(i)
        elif how is not None:
            arm.append(i)
    bad = {i: w for i, w in (landing.get("bad") or {}).items() if i in owed}
    return arm, [i for i in owed if i not in bad], bad


def claim_defer(how, touched, states):
    """M1-D45: the plants a smoke claim leaves unlanded in one scope - touched only through a planting script other plants
    share ("shared"), neither added, nor changed in the manifest, nor last read GREEN (each of those is landed: an added
    plant and a GREEN one are armed, a changed entry is owed landed). Their landing is the sweep's, as their arm is."""
    if how == "added":
        return set()
    new, checked = set(getattr(how, "new", ())), set(getattr(how, "checked", ()))
    return {i for i, k in touched.items() if k == "shared" and states.get(i) != "GREEN" and i not in new | checked}


def unlanded_line(n, s, root, ids, changed):
    """The claim's line for a scope's plants owed unlanded (M1-D45), naming the shared script(s) that moved."""
    moved, ids = set(changed or ()), set(ids)
    via = sorted(set().union(*[own_files(a, s, root) & moved for a in s.get("plants") or []
                               if isinstance(a, dict) and a.get("id") in ids]) or {"?"})
    return (f"{n} · arm owed: {len(ids)} plant(s) not landed — a planting script other plants share moved "
            f"({', '.join(via[:3])}{' ...' if len(via) > 3 else ''}); the phase-closing V lands and arms them (§8)")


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
               and (s.get("paths") or tree) and not (case is not None and case_unkeyed(s, case, root, vis0))}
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
    env.setdefault(SHARE_ENV, run_share(jobs, env_add))         # what a pool inside a command may start (MV-28)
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

    ests = unit_estimates(logs, box, todo)             # read before the pool starts: the scheduler's read bills no unit
    est = {label: e.secs for label, e in ests.items()}
    if eta:                                              # nothing started: the estimate, from this box's records
        return eta_result(man, root, task, jobs, box, logs, mode, runs, todo, ests, hook, not_run)
    live = Live(len(todo), est, jobs, path=logs / f"{task}.progress", show=show and (ARM_LINES or mode != "redarm"),
                basis=basis_phrase(list(ests.values()), box))
    live.begin()
    units_left = {}                                          # a scope's units not ended yet: its pipe line at the last
    for u in todo:
        units_left[id(u[0])] = units_left.get(id(u[0]), 0) + 1
    scopes_done = []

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
            units_left[id(sr)] -= 1
            if units_left[id(sr)] or not live.pipe:
                return
            scopes_done.append(sr.name)                   # the scope's last unit: its line on a pipe (item 4, M1-T80)
            said = (f"scope {sr.name} {'NO-GO' if sr.red() else 'GO'} {duration_text(sr.ended - sr.started)} wall · "
                    f"{len(scopes_done)}/{len(units_left)} scopes · elapsed {live.pipe.elapsed()} · ETA ")
        with live.lock:
            said += live.eta_phrase()
        live.pipe.say(said)

    try:
        known = {label: e.secs if e.kind in ("own", "other") else None for label, e in ests.items()}   # a thin figure sorts first
        side_by_side(schedule_order([u for u in todo if not u[0].spec.get("exclusive")], known), jobs, one,
                     holds=unit_holds)                  # MV-34: two units holding one resource never at once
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
        for k_ in ("arm_owed", "arm_owed_unlanded", "landings"):   # item 10, M1-D45: only where the claim left some
            if not rec.get(k_):
                rec.pop(k_, None)
    n_owed = owed_count(owed_arms(man, logs, box, dict(rec, box=box))) if hook else None   # §14.5 (2): every one left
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
              f"{'' if n_owed is None else f'{n_owed} arms owed · '}{f'{len(kept)} not re-run · ' if kept else ''}{f'{len(still)} still failing · ' if still else ''}"
              f"{len(unrun) + len(unable)} NOT RUN · {len(not_run)} not impacted · {duration_text(elapsed)}"
              + (f" + loop {duration_text(rec['loop_seconds'])}" if is_num(rec.get("loop_seconds")) else "") + f" · mode {mode}{partial} · "
              f"jobs {jobs} · box {box} · "
              f"python {PYTHON} · load {load_start}->{load if load is not None else load_source}")
    rows = [dict(sr.record(), scope=sr.name, reasons=sr.red(), log=str(sr.log), started=sr.started, ended=sr.ended,
                 crashed=sr.crashed) for sr in runs]
    return result(counts, failures=failures, lines=lines, nogo=notrun, notrun=bool(notrun), rows=rows, record=rec)


def arms_line(man, root, recs):
    """`report`'s split of the red arms (item 10, §14.5 (7)) -> (the `arms:` line, {task charged}): `added` the plants a
    claim's campaign armed since the split (its record marked `split`), `owed` the arms claims left owed - `deferred` each
    at its own last arm on its box (`plant_arms`) - `swept` those a later campaign settled, `GREEN charged` the plants a
    campaign read GREEN that were owed (§14.5 (6): their task's first try a miss); a claim's campaign from before the
    split is counted ` · <u> before the split`, never as added or owed."""
    logs, n, owed, secs, charged = logs_of(man, Path(root)), dict.fromkeys(("added", "before", "owed", "swept"), 0), {}, 0.0, {}
    for r in recs:
        for sc, ids in (r.get("arm_owed") or {}).items() if isinstance(r.get("arm_owed"), dict) else ():
            for i in ids if isinstance(ids, list) else ():
                owed[(r.get("box"), sc, i)], n["owed"] = r.get("task"), n["owed"] + 1
                secs += plant_arms(logs, r.get("box"), sc)[0].get(i) or 0.0
        for sc, e in (r.get("scopes") or {}).items() if r.get("mode") == "redarm" else ():
            said = e.get("plants") if isinstance(e, dict) and isinstance(e.get("plants"), dict) else {}
            if r.get("claim"):
                n["added" if r.get("split") else "before"] += sum(v in ("RED", "GREEN", "ERROR") for v in said.values())
            for i, v in said.items():
                if v in ARMED and owed.pop((r.get("box"), sc, i), None) is not None:
                    n["swept"] += 1
            charged.update({t: sc for t in (e.get("charged") or {}).values()} if isinstance(e, dict)
                           and isinstance(e.get("charged"), dict) else {})
    g = sum(len(e.get("charged") or {}) for r in recs if r.get("mode") == "redarm" for e in (r.get("scopes") or {}).values()
            if isinstance(e, dict) and isinstance(e.get("charged"), dict))
    return (f"arms: added {n['added']} · owed {n['owed']} (deferred ~{duration_text(secs)}) · swept {n['swept']} · "
            f"GREEN charged {g}" + (f" · {n['before']} before the split" if n["before"] else "")), set(charged)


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
def pool_seconds(vals, jobs):
    """The shared pool's end at `jobs` workers: max(the longest unit, the work over the workers) - schedule_order's bound."""
    return max(max(vals), sum(vals) / min(max(1, jobs), len(vals))) if vals else 0.0


def eta_line(n_run, n_read, secs, ests, box, mode, jobs):
    """`--eta`'s counts line (§14.3, item 5): `~<duration> — basis: <what was measured> on <box>` or `— thin basis: ...`."""
    return (f"eta: {n_run} unit(s) to run, {n_read} read and not run, {eta_phrase(secs, ests, box)} · mode {mode} · "
            f"jobs {jobs} · nothing started")


def eta_result(man, root, task, jobs, box, logs, mode, runs, todo, est, hook, not_run):
    """`run_scopes(eta=True)`'s end: one line per scope - the units it would run, each at its last recorded seconds on
    this box, and those it would read and not run (a pass or a known red on these bytes, a case GO or red on them, a
    case the anchor vouches for) - then the plants the loop would arm after the scopes (`hook.mchanges`), and the counts
    line. A unit read and not run is never in the estimate. GO; NO-GO only where the call itself would refuse a scope."""
    w = max([len(sr.name) for sr in runs] + [len(n) for n, _g in not_run] + [8]) + 2
    lines, fails, n_run, n_read, used, shared, alone, held = [], [], 0, 0, [], [], 0.0, {}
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
        got = [est[u[1]].secs for u in mine]
        used += [est[u[1]] for u in mine]
        if sr.spec.get("exclusive"):
            alone += sum(got)
        else:
            shared += got
            if mine and unit_holds(mine[0]):              # MV-34: one resource's units run one after another
                held[unit_holds(mine[0])] = held.get(unit_holds(mine[0]), 0.0) + sum(got)
        read = {"GO on these bytes": len(sr.reused), "still failing": len(sr.still), "vouched by the anchor": sr.vouched}
        n_run, n_read = n_run + len(mine), n_read + sum(read.values())
        lines.append(f"{sr.name:<{w}}{len(mine)} unit(s) to run ({eta_phrase(sum(got), [est[u[1]] for u in mine], box)})"
                     + (" · " + str(sum(read.values())) + " read and not run ("
                        + ", ".join(f"{k} {v}" for k, v in read.items() if v) + ")" if any(read.values()) else "")
                     + (" · its cases as its last run on this box listed them" if "cases_cmd" in sr.spec and sr.listed
                        else " · its cases are listed when it runs: one unit, its last whole run here"
                        if any(u[2] is None and u[1] != sr.name and "[" not in u[1] for u in mine) else "")
                     + (f" · would end NO-GO: {'; '.join(sr.reasons)}" if sr.reasons else ""))
        fails += [f"{sr.name}: {r}" for r in sr.reasons if not mine]
    lines += [f"{n:<{w}}not run ({g})" for n, g in not_run]
    secs = max([pool_seconds(shared, jobs)] + list(held.values())) + alone
    mch = getattr(hook, "mchanges", None)
    if mch is not None:                                  # the loop's plants, armed after the scopes
        ch = getattr(hook, "changed", None)
        p = eta_plants(man, root, jobs, box, logs, mch(), {sr.name for sr in runs if sr.green or sr.ran()},
                       getattr(hook, "tier", None), changed=ch() if ch else None)
        lines += p["lines"]
        n_run, n_read, secs, used = n_run + p["run"], n_read + p["read"], secs + p["secs"], used + p["ests"]
    return result(eta_line(n_run, n_read, secs, used, box, mode, jobs), failures=fails, lines=lines,
                  eta=eta_data(n_run, n_read, secs, used, box))


def eta_data(n_run, n_read, secs, ests, box):
    """`--json`'s `eta` object: the seconds a number always, the basis as the line prints it, how many units are thin."""
    return {"run": n_run, "read": n_read, "seconds": round(secs, 3), "basis": basis_phrase(ests, box),
            "thin": sum(e.kind in THIN_KINDS for e in ests)}


def campaign_eta(man, name, root, jobs, box, logs, clean, given=False, all_plants=False, force=(), tier=None, how=None,
                 touched=None, skip=(), landing=False):
    """What `redarm` would arm, read the way it reads it, nothing started: {line, run, read, secs, ests, nogo}.
    `run`: the arms (the clean copy where nothing stands for it, each plant its proof does not vouch for); `read`: the
    plants vouched; `secs` and `ests` from the records (`campaign_price`, cause 5; item 5's basis chain): the clean arm from its
    scope's last whole run, each plant from its own last arm. A smoke claim's (M1-D45): `touched` its plants the task's
    paths reach (`touched_plants`), `skip` those it leaves unlanded - read as `loop_checks` splits them (`claim_split`).
    `landing` (M1-D52, X-57): a campaign of its own (`--redarm <scope>`, `--redarm --moved`) lands every function plant
    before it reads a proof, armed or not - one unit, priced at the scope's recorded landing (`landing_est`, the claim's
    basis) and named in the line; the claim's plant check prices its landing itself (`eta_plants`), so it leaves this off."""
    s, logs = man["scopes"][name], Path(logs)
    plants = [a for a in s.get("plants") or [] if isinstance(a, dict)]
    out = {"run": 0, "read": 0, "secs": 0.0, "ests": [], "nogo": None, "workers": 0}
    if not plants:
        return dict(out, line=f"{name} · no plant", nogo=f"`{name}` declares no plant - an unarmed scope (§8)")
    n_land = sum(1 for a in plants if fn_plant(a) and a.get("id") not in set(skip)) if landing else 0
    land = landing_est(logs, box, name, n_land, arm_workers(s, jobs, n_land)) if n_land else None
    lnote = f"landing: {n_land} function plant(s) ({eta_phrase(land.secs, [land], box)}) · " if land else ""
    if land:                                                     # the run lands them before it arms or reads a proof
        out.update(run=1, secs=land.secs, ests=[land])
    vouch, _why, _now = plant_proofs(man, name, root, logs, box,
                                     landing=scope_landing(man, name, root, logs, skip=skip) if skip else None)
    if all_plants or clean == "fresh":
        vouch = {}
    vouch = {i: w for i, w in vouch.items() if i not in force}             # item 10: an owed arm, priced whatever its proof
    if tier == "smoke" and (how is not None or touched):                    # item 10: a claim prices no owed arm
        arm_, owe, _bad = claim_split(s, how, touched or {}, vouch, plant_states(logs, box).get(name) or {}, {})
        armed = [a for a in plants if a["id"] in set(arm_)]
    else:
        owe, armed = [], [a for a in plants if a["id"] not in vouch]
    out["read"] = len(vouch)
    if not armed:
        return dict(out, line=f"{name} · {lnote}0 arm(s) to run · {len(vouch)} plant(s) read and not run (each vouched by its red)"
                    + (f" · {len(owe)} arm(s) owed to the phase-closing V" if owe else ""))
    clean = "fresh" if outside(s) else clean
    copied = None if clean == "fresh" else copy_proof(name, logs, box, copy_keys(s), copy_rules(tuple(man.get("scratch_keep") or ())))
    need = {plant_case(a) for a in armed}
    proof = clean != "fresh" and bool(spared(("given", "", None) if given else clean_proof(
        name, logs, box, fingerprint(man, name, root, visible_files(root, man, logs)), suite_hash(man, name, root, logs),
        adapter_of(man), None if s.get("paths") else tree_id(root, man, logs), cases=None if None in need else need), copied))
    if clean == "record" and copied and not proof:
        return dict(out, line=f"{name} · 0 arm(s) to run: no pass of the scope on these bytes stands for the clean copy",
                    nogo=f"no pass of `{name}` on these bytes to stand for the clean copy - run it first: "
                         f"{PROG} {name} --task <ID> (or --with-clean)")
    nar = narrow_pairs(armed)                               # MV-32: each narrowed command's own clean, once
    n = len(armed) + (0 if proof else 1) + len(nar)
    workers = arm_workers(s, jobs, n)
    price = campaign_price(logs, box, name, jobs, workers, not proof, [a["id"] for a in armed], s, narrow=nar)
    return dict(out, workers=workers, run=n + out["run"], secs=price["secs"] + out["secs"], ests=out["ests"] + list(price["ests"].values()),
                line=f"{name} · {lnote}{n} arm(s) to run ({'' if proof else 'the clean copy + '}"
                     f"{f'{len(nar)} narrowed clean(s) + ' if nar else ''}{len(armed)} plant(s), {workers} at "
                     f"a time, {eta_phrase(price['secs'], price['ests'].values(), box)})"
                     + (f" · {len(vouch)} plant(s) read and not run (vouched)" if vouch else "")
                     + (f" · {len(owe)} arm(s) owed to the phase-closing V" if owe else ""))


def eta_plants(man, root, jobs, box, logs, mchanges, given, tier=None, changed=None):
    """The loop's plant check after its scopes (`loop_checks`), estimated: each scope added or changed since the base that
    it would red-arm, its clean copy spared where the run itself passes it (`given`) - and, at the smoke tier (M1-D45),
    each scope whose plants the task's `changed` paths touch (`touched_plants`). The landing the loop runs first is
    priced too, one unit per scope (`landing_est`); a scope whose touched plants are all owed unlanded (`claim_defer`)
    lands nothing and arms nothing, named so."""
    bl, out = blocked(man), {"lines": [], "run": 0, "read": 0, "secs": 0.0, "ests": []}
    states = plant_states(logs, box) if tier == "smoke" and changed else {}
    touched = touched_plants(man, root, changed, states) if tier == "smoke" and changed else {}
    for name, how in sorted({**dict.fromkeys(touched), **(mchanges or {})}.items()):
        s = man["scopes"].get(name)
        if (not isinstance(s, dict) or name in bl or "placeholder" in s or owed_on(s, box) or not s.get("plants")
                or manual_of(s)):
            continue
        t_ = touched.get(name) or {}
        defer = claim_defer(how, t_, states.get(name) or {}) if tier == "smoke" else set()
        if defer and how is None and set(t_) == defer:
            out["lines"].append(f"plants: {name} · 0 arm(s) to run · {len(defer)} arm(s) owed to the phase-closing V, not "
                                "landed (a planting script other plants share moved) · nothing to land")
            continue
        n_land = sum(1 for a in s["plants"] if isinstance(a, dict) and fn_plant(a) and a.get("id") not in defer)
        if n_land:                                       # cause 4: the loop lands them before it reads a proof
            e_ = landing_est(logs, box, name, n_land, arm_workers(s, jobs, n_land))
            out["lines"].append(f"plants: {name} · landing: {n_land} function plant(s) ({eta_phrase(e_.secs, [e_], box)})")
            out["run"], out["secs"], out["ests"] = out["run"] + 1, out["secs"] + e_.secs, out["ests"] + [e_]
        c = campaign_eta(man, name, root, jobs, box, logs, "auto", given=name in given, tier=tier, how=how,
                         touched=t_, skip=defer)
        out["lines"].append("plants: " + c["line"]
                            + (f" · {len(defer)} of them not landed (a planting script other plants share moved)"
                               if defer else ""))
        for k in ("run", "read", "secs", "ests"):
            out[k] += c[k]
    return out


def landing_est(logs, box, name, n, workers):
    """M1-D45: what landing `n` function plants of scope `name`, `workers` at a time, costs, as `Est` - a landing is one
    throwaway copy of the tree per plant (`land_plants`), so each wave of `workers` is priced at the scope's newest
    recorded landing on this box (`own`: a campaign's or a claim's `landing`), else at this box's newest landing of any
    scope (`similar`, thin: the same tree is copied), else `bound` - 0 s, unpriced, named."""
    waves = lambda k, w: -(-int(k) // max(1, int(w or 1)))                      # noqa: E731
    other = None
    for r in green_recs(logs):                                                  # newest first
        if r.get("box") != box:
            continue
        got = ({sc: e.get("landing") for sc, e in (r.get("scopes") or {}).items() if isinstance(e, dict)}
               if r.get("mode") == "redarm" else r.get("landings") if isinstance(r.get("landings"), dict) else {})
        for sc, ld in got.items():
            if not (isinstance(ld, dict) and is_num(ld.get("seconds")) and is_num(ld.get("plants")) and ld["plants"] > 0):
                continue
            per, date = ld["seconds"] / waves(ld["plants"], ld.get("workers")), str(r.get("ts") or "")[:10]
            if sc == name:
                return Est(per * waves(n, workers), "own", f"last landing of {name} on {box} ({date})", "", box, date)
            other = other or Est(per * waves(n, workers), "similar", f"last landing of {sc} on {box} ({date})",
                                 f"no landing of {name} on record", box, date)
    return other or Est(0.0, "bound", f"no landing on record on {box}", f"a landing of {n} plant(s) unpriced", box, "")


def owed_price(man, logs, box, owed):
    """`--redarm --moved --eta`'s line for the owed arms (§14.5 (3)), in §14.3's estimate format: each plant at its own
    last arm on this box (`plant_arms`, M1-T78's basis); one with none at its scope's mean plant arm - a thin basis."""
    secs, thin, n = 0.0, 0, owed_count(owed)
    for name, d in owed.items():
        own, _seen = plant_arms(logs, box, name)
        mean = sum(own.values()) / len(own) if own else 0.0
        secs += sum(own.get(i, mean) for i in d)
        thin += sum(1 for i in d if i not in own)
    return (f"arm owed: {n} plant(s) · ~{duration_text(secs)} — " + (f"thin basis: the scope's mean plant arm on {box} "
            f"({thin} of {n} with no seconds of its own on record)" if thin else f"basis: each plant's last arm on {box}"))


def refuse_owed(man, root, task, exempt=False, box=None):
    """A claim at the complete tier (the phase-closing V's, a `TR<n>`'s) refuses while an arm is owed on this box
    (§14.5 (4)), each named - nothing runs; a measuring run or an estimate is no claim (`exempt`)."""
    box = box or this_box()
    owed = {} if exempt else owed_arms(man, logs_of(man, Path(root)), box)
    if owed:
        raise Refused(f"{owed_count(owed)} arms owed — python3 tools/pb/verify.py --redarm --moved --task {task}",
                      lines=[f"{n} · plant {i} · arm owed by {t}" for n, d in sorted(owed.items()) for i, t in sorted(d.items())])


def redarm_eta(man, a, root, task, jobs, box=None):
    """`--redarm <scope> --eta` and `--redarm --moved --eta`: the campaigns, nothing started, refused as the run refuses."""
    box, logs = box or this_box(), logs_of(man, root)
    if a.moved:
        plan = sweep_plan(man, root, box, logs)
        lines, fails, n, price = [], [], {"run": 0, "read": 0, "secs": 0.0, "ests": []}, {}
        for p in plan:
            if not p["moved"]:
                lines.append(p["line"])
                fails += [p["fail"]] if p["fail"] else []
                n["read"] += len(p["vouch"])
                continue
            c = campaign_eta(man, p["name"], root, jobs, box, logs, "auto", force=set(p["owed"]) - p["unlanded"],
                             landing=True)
            lines.append(c["line"])
            price[p["name"]] = c
            for k in n:
                n[k] += c[k]
        n["secs"] = sweep_seconds(man, price, jobs)           # M1-D16: side by side where the sweep runs them so
        lines += [owed_price(man, logs, box, {p["name"]: p["owed"] for p in plan if p["owed"]})] * any(p["owed"] for p in plan)
        return result(eta_line(n["run"], n["read"], n["secs"], n["ests"], box, "redarm --moved", jobs),
                      failures=fails, lines=lines, eta=eta_data(n["run"], n["read"], n["secs"], n["ests"], box))
    redarm_gate(man, a.redarm, root, box)
    c = campaign_eta(man, a.redarm, root, jobs, box, logs, "fresh" if a.with_clean else "record", landing=True)
    return result(eta_line(c["run"], c["read"], c["secs"], c["ests"], box, "redarm", jobs), lines=[c["line"]],
                  nogo=c["nogo"], eta=eta_data(c["run"], c["read"], c["secs"], c["ests"], box))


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
            return result(eta_line(0, 0, 0.0, [], box, "changed", jobs), lines=[f"{n}  not run ({g})" for n, g in not_run])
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
    t0, proven, owed, unlanded, landings = time.monotonic(), {}, {}, {}, {}
    if sha:
        hook = lambda fresh=None: loop_checks(man, root, task, jobs, this_box(), manifest, sha,  # noqa: E731
                                              proven=proven, fresh=fresh, tier=tier, owed=owed, unlanded=unlanded,
                                              landings=landings)
        line, touched = f"base: commit {sha[:12]}", touched_git(root, sha)
        hook.mchanges = lambda: manifest_changes(man, root, manifest, sha)      # what --eta reads (M1-T68)
        hook.changed = lambda: changed_paths(root, sha)                         # M1-D45: the plants it touches
    else:
        lb = loop_base(man, root, task, manifest)
        hook = lambda fresh=None: loop_checks(man, root, task, jobs, this_box(), manifest,  # noqa: E731
                                              changed=lb["changed"], mchanges=lb["mchanges"], label=lb["label"],
                                              proven=proven, fresh=fresh, tier=tier, owed=owed, unlanded=unlanded,
                                              landings=landings)
        line, touched = lb["line"], lb["touched"]
        hook.mchanges = lambda: lb["mchanges"]
        hook.changed = lambda: lb["changed"]
    hook.tier = tier
    fields = {"base": line[len("base: "):], "touched": touched, "loop_seconds": round(time.monotonic() - t0, 3),
              "proven": proven, "arm_owed": owed, "arm_owed_unlanded": unlanded, "landings": landings}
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
        refuse_owed(man, root, task, a.measure or a.eta)                     # §14.5 (4): the complete tier, no arm owed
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
        if not CASE_RE.match(a.case):
            raise Refused(f"--case `{a.case}` is no case: an id or a file (no space, no shell character), or "
                          f"`<file>:<line>` - the line digits >= 1, at the very end")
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
        cased = [f"{p['id']}: case {p['case']}" + (f" {plant_args(p)}" if plant_args(p) else "")
                 + ("" if not isinstance(s.get("cases"), (list, dict)) or p["case"]
                    in s["cases"] else " - not one of its cases: its arm is an ERROR")
                 for p in s.get("plants") or [] if "case" in p]
        more = [f for f, on in ((f"paths {len(s.get('paths', []))}", s.get("paths")),
                                (f"plants {len(s.get('plants', []))}" + (f" ({'; '.join(cased)})" if cased else ""),
                                 s.get("plants")),
                                (f"{len(bare.get(name, []))} with no reach yet (each arms once)", bare.get(name)),
                                (f"box {s.get('box')}", s.get("box")), ("exclusive", s.get("exclusive")), ("rerun", s.get("rerun")),
                                (f"manual {manual_of(s)}", manual_of(s)),
                                (f"arms_at_once {s.get('arms_at_once')}", s.get("arms_at_once")),
                                (f"holds {s.get('holds')}", s.get("holds")),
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
    out = [f"{box or '?':<8} {len(rows)} loops · budget E = {duration_text(base)} + {per:g} s/case x (cases - {ref}) at an idle box"
           f" · seconds normalised by (1 + k x load / cpus), k {k:g} ({src}) · band +/-{band * 100:.0f} % · stated for"
           f" load <= cpus" + (f" · {bb['measured']}" if bb.get("measured") else ""),
           f"{'':<8} {'task':<16}{'obs':>10}{'norm':>10}{'E':>10}{'delta':>8}{'load':>7}{'cases':>7}"]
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
        out.append(f"{'':<8} {str(r.get('task')):<16}{duration_text(obs):>10}{duration_text(norm if norm is not None else float('nan')):>10}"
                   f"{duration_text(exp):>10}{delta:>+7.1f}%"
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
    return (f"{box}: {str(r.get('task')):<14} {r.get('ts')} · {duration_text(raw)} raw · "
            + (f"{duration_text(norm)} idle" if norm is not None else "idle n/a") + f" · budget {duration_text(budget)} - {state}"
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
    """`tiers: smoke <n> run(s) <duration> · complete ...` - each tier's runs and seconds (the scopes' and the loop's, each
    second once), and how many records carry the field; the keep test of DEC-1 reads the tests' share per tier."""
    got = {}
    for r in recs:
        g = got.setdefault(tier_of(r), [0, 0.0])
        g[0], g[1] = g[0] + 1, g[1] + loop_total(r)
    named = sum(1 for r in recs if r.get("tier") in ("smoke", "complete", "changed"))
    return ("tiers: " + " · ".join(f"{k} {got[k][0]} run(s) {duration_text(got[k][1])}" for k in ("smoke", "complete", "changed")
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
    n_carry, recs = sum(r["mode"] == "carry" for r in recs), [r for r in recs if r["mode"] != "carry"]    # no run: it ran nothing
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
                 "counted at their first record)")
    aline, charged = arms_line(man, root, recs)              # item 10: §14.5 (6), (7)
    first = {t: claim[t].get("verdict") == "GO" and t not in charged for t in by_task}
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
        raw_t = duration_text(med) if med is not None else "n/a"
        medians.append(f"{box} {raw_t}" + (f" ({duration_text(nmed)} idle)" if nmed is not None else " (idle n/a)"))
        k, src = norm_k(man, box, loop_cpus(rows[-1], man))
        lines.append(f"{box}: at an idle box, seconds / (1 + k x load / cpus), k {k:g} ({src}): median "
                     + (f"{duration_text(nmed)} over {len(idle)} counted complete loop(s), raw {raw_t}" if idle
                        else f"n/a - no complete loop counted, raw {raw_t}")
                     + (f" · read {len(read)} (a pass or a known red read, never counted: --all --force is the "
                        "budget's loop)" if read else "")
                     + (f" · out of range {len(oor)} (load > cpus, never counted: "
                        + ", ".join(f"{r.get('task')} load {r.get('load')}" for r in oor[:3]) + ("..." if len(oor) > 3 else "")
                        + ")" if oor else "")
                     + (f" · NO LOAD SAMPLE {[f for _r, f in timed].count(None)} of {len(rows)} (never counted)"
                        if any(f is None for _r, f in timed) else "")
                     + (f" · against the --budget {duration_text(budget)}: raw "
                        + ("n/a" if med is None else 'OVER' if med > budget else 'under') + ", idle "
                        + ("n/a" if nmed is None else 'OVER' if nmed > budget else 'under') if budget is not None else ""))
        if budget is not None:                       # N-17: each run printed against the budget, raw and normalised
            lines += [run_line(box, r, f, man, budget) for r, f in zip(rows, fs)]
        billed = [float(r["loop_seconds"]) for r, _f in timed if is_num(r.get("loop_seconds"))]
        if billed:
            lines.append(f"{box}: the loop's plants and flags, median {duration_text(statistics.median(billed))} over {len(billed)} "
                         f"complete loop(s) - counted in the median and the TR line")
        slow = sorted(((statistics.median(v[0]), k_, v[1]) for k_, v in per_scope.items()), reverse=True)
        if slow:
            lines.append(f"{box}: slowest scopes (median over {len(timed)} complete loops, idle over {len(idle)}): "
                         + " · ".join(f"{k_} {duration_text(m)}" + (f" ({duration_text(statistics.median(n))} idle)" if n else "")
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
            lines.append(f"TR: the last {len(last)} counted complete loop(s) on {box} take {duration_text(tmed)} at an idle box "
                         f"(median; raw {duration_text(statistics.median(loop_total(r) for r, _f in last))}, the loop's own "
                         f"{duration_text(own)} in it) - over the --budget {duration_text(budget)}: a TR fires (§4 Rule 4)")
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
        lines.append(f"measure: {len(measured)} run(s), {duration_text(sum(loop_total(r) for r in measured))} - a test-time pass's "
                     f"own re-runs (`kind: measure`, N-18), {sum(r.get('mode') == 'all' for r in measured)} complete "
                     "loop(s) among them: in the medians, never a redundant loop")
    n_loop = sum(r.get("mode") in ("all", "changed") for r in recs)
    n_read = sum(1 for r in loops if read_of(r)[0])
    tline, tiers = tier_line(recs)
    lines += [tline, aline] + ([f"carry: {n_carry} record(s) - passes and red arms kept past a harness edit, nothing run, "
                               "in no count above"] if n_carry else [])
    counts = (f"report: {len(recs)} runs · {foreign} foreign · {len(loops)} complete loops · "
              f"{sum(r.get('mode') == 'changed' for r in recs)} changed · {len(by_task)} task label(s) · loops per "
              f"task {n_loop / (sum(1 for t in looped if any(r.get('mode') in ('all', 'changed') for r in by_task[t])) or 1):.2f} · redundant {len(redundant)} · first-try "
              f"{sum(first.values())}/{len(first)}" + (f" · not re-run {n_kept}" if kept else "") + (f" · still failing {n_held}" if held else "")
              + (f" · measure {len(measured)}" if measured else "")
              + (f" · read loops {n_read} (not counted)" if n_read else "")
              + f" · median complete loop {' · '.join(medians) or 'n/a'}"
              + (f" · TR {', '.join(trs) or 'none'} (budget {duration_text(budget)})" if budget is not None else ""))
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
if kind == "pw":                        # MV-31: Playwright's `<file>[:<line>]` - each row of the file one test, a line its row
    spec, line = (args[0].rsplit(":", 1) + [""])[:2] if ":" in args[0] else (args[0], "")
    rows = [r for r in open(spec, encoding="utf-8").read().splitlines() if r.strip()]
    n, tag = (len(rows) if not line else int(1 <= int(line) <= len(rows))), "pw:" + args[0]
    pw = ("  %d passed (0.1s)" % n, 0) if n else ("Error: No tests found.", 1)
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
def same_tree(told, tree):             # an absolute path resolving to `tree`, never a text compare: the runner resolves its
    return bool(told) and os.path.isabs(told) and \
        os.path.normcase(os.path.realpath(told)) == os.path.normcase(os.path.realpath(tree))   # root, the caller may name an 8.3 form (MV-11)
if kind == "srcroot":                   # args: the source tree, then `copy` (this command runs elsewhere), then a file that must not read BUG (L-42)
    ok = same_tree(os.environ.get("PB_SRC_ROOT"), args[0])
    if len(args) > 1 and args[1] == "copy":
        ok = ok and os.path.realpath(os.getcwd()) != os.path.realpath(args[0])
    if len(args) > 2:
        ok = ok and "BUG" not in open(args[2], encoding="utf-8").read()
    kind = "go" if ok else "nogo"
if kind == "bugif":                     # a plant's command: BUG in the file only where it is told the source tree (L-42)
    if same_tree(os.environ.get("PB_SRC_ROOT"), args[0]):
        open(args[1], "w", encoding="utf-8").write("BUG")
    kind = "go"
if kind == "threads":                   # an arm's thread share reaches its commands (census L-47)
    kind = "go" if os.environ.get("OMP_NUM_THREADS") == args[0] and "BUG" not in open(args[1], encoding="utf-8").read() else "nogo"
if kind == "only":                      # MV-32: files as sections - `--only <f>` a strict filter (a name it lacks is red),
    cut = next((k for k, a in enumerate(args) if a.startswith("--only")), len(args))      # `--only-lax <f>` a lax one
    files, flag, picked = args[:cut], (args[cut] if cut < len(args) else ""), args[cut + 1:]
    if flag == "--only" and any(f not in files for f in picked):
        kind = "nogo"
    else:
        seen = [f for f in files if not flag or f in picked]
        bad = sum("BUG" in open(f, encoding="utf-8").read() for f in seen)
        kind, counted = "counted", (len(seen) - bad, bad)
if kind == "check":
    if len(args) > 1:
        meet()
        time.sleep(float(args[1]))
    kind = "nogo" if "BUG" in open(args[0], encoding="utf-8").read() else "go"
if kind == "exit":
    text, rc = "", int(args[0])
elif kind == "pw":
    text, rc = pw
elif kind == "verdict":
    text, rc = ("\n".join(args[1:]) + "\n=== %s ===" % args[0]), (0 if args[0] == "GO" else 1)
elif kind == "count":
    text, rc = "checked: %s repositories\n=== GO ===" % args[0], 0
elif kind == "counted":                 # a counts line, then GO while nothing failed - zero checks included
    text, rc = ("%d passed, %d failed, 0 skipped\n=== %s ===" % (counted[0], counted[1], "NO-GO: %d check(s) failed"
                                                                  % counted[1] if counted[1] else "GO")), int(bool(counted[1]))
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


# MV-8's fixture (M0-D71): a service in a process group of its own (launch.py's way), serving on <argv 1> after writing its
# pid to <argv 2>; it ends by itself after 60 s, so a broken teardown under a red arm leaves nothing for long.
D71_SERVE = ('import http.server as h, os, pathlib, sys, threading; pathlib.Path(sys.argv[2]).write_text(str(os.getpid())); '
             'threading.Timer(60, os._exit, (0,)).start(); '
             'h.test(HandlerClass=h.SimpleHTTPRequestHandler, port=int(sys.argv[1]), bind="127.0.0.1")')
# The scope's command: `launch.py start <argv 1>` (which exits once its service is ready), its exit code written to
# `<argv 1>.booted`, then a hang its timeout ends - the shape of a check that serves the build and never reaches its finally.
D71_BOOT = ('import subprocess, sys, time\n'
            't = time.monotonic()\n'
            'r = subprocess.run([sys.executable, "launch.py", "start", sys.argv[1], "--manifest", "d71.launch.json", '
            '"--task", "T9"], stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)\n'
            'open(sys.argv[1] + ".booted", "w").write("%d %.2f" % (r.returncode, time.monotonic() - t))\n'
            'time.sleep(60)\n')
D71_FILTER = "if args.same_run and entry and entry.get('run') != run:"   # launch.py's own line (M1-T103), planted out below


def d71_case(tmp, run_, check, plant_, swap_):
    """MV-8 (M0-D71) - a scope whose command starts a server through launch.py and hangs: at its timeout the runner kills
    the command's tree, which the server is not in, then runs the scope's `teardown` (`launch.py stop <svc> --same-run`),
    which stops the server that command started and leaves alone one another run started. Two plants: launch.py's run
    filter dropped (a third scope tears down through that copy: the other run's server it names is stopped), in the
    clean run itself; then the teardown never run (the timed-out command's server still holds its port)."""
    real = Path(__file__).resolve().with_name("launch.py")
    if not real.is_file():
        check("MV-8: launch.py beside the runner, to serve the timed-out scope's fixture", False, str(real))
        return
    src = real.read_text(encoding="utf-8")
    planted = src.replace(D71_FILTER, "if False:")
    (tmp / "launch.py").write_text(src, encoding="utf-8")
    (tmp / "launch_planted.py").write_text(planted, encoding="utf-8")
    (tmp / "d71_boot.py").write_text(D71_BOOT, encoding="utf-8")
    names, ports = ("own", "other", "spill"), {}
    for n in names:
        with socket.socket() as s_:
            s_.bind(("127.0.0.1", 0))
            ports[n] = s_.getsockname()[1]
    (tmp / "d71.launch.json").write_text(json.dumps({"root": str(tmp), "pid_file": "d71.pids.json", "logs_dir": "logs",
                                                     "services": {n: {"cmd": [sys.executable, "-c", D71_SERVE, str(ports[n]),
                                                                              str(tmp / f"{n}.pid")],
                                                                      "port": ports[n], "deadline_s": 20} for n in names}}),
                                         encoding="utf-8")
    secs = 6 if os.name == "nt" else 3                   # `launch.py start` is ready well inside it (`.booted` says how fast)
    scopes = {n: {"cmd": f"{{python}} -S d71_boot.py {n}", "timeout_s": secs,
                  "teardown": f"{{python}} -S {'launch_planted' if n == 'spill' else 'launch'}.py stop {n} --same-run "
                              f"--manifest d71.launch.json"} for n in names}

    def launch(*args, run=None):
        env = {k: v for k, v in os.environ.items() if k != RUN_ENV}
        if run:
            env[RUN_ENV] = run
        return subprocess.run([sys.executable, "launch.py", *args, "--manifest", "d71.launch.json", "--task", "T9"],
                              cwd=str(tmp), env=env, stdin=subprocess.DEVNULL, capture_output=True, timeout=120)

    def held(port, want, wait=5.0):                      # the port reads `want` (held or free) within `wait` seconds
        end = time.monotonic() + wait
        while port_open(port) != want and time.monotonic() < end:
            time.sleep(0.1)
        return port_open(port) == want

    def booted():                                        # `start`'s exit code and seconds, as the own scope's command saw them
        f = tmp / "own.booted"
        return f.read_text().split() if f.is_file() else ["none", "-"]

    def records():
        f = tmp / "d71.pids.json"
        return json.loads(f.read_text(encoding="utf-8") or "{}") if f.is_file() else {}

    try:
        up = launch("start", "other", "spill", run="another-run")   # another run's two stacks, up before the scopes start
        rc, out = run_(scopes, "--all", "-j", "3")
        log = (tmp / "logs" / "T9.own.log").read_text(encoding="utf-8") if (tmp / "logs" / "T9.own.log").is_file() else ""
        code, took = booted()
        check(f"MV-8: a scope that serves through launch.py and hangs - its command started the server (`start` exit 0, "
              f"{took} s), then was killed at its timeout ({secs} s), and its teardown ran (exit 0)",
              up.returncode == 0 and code == "0" and rc == 1 and f"timed out after {secs} s" in out
              and "exit=timeout" in log and "own (teardown) · exit=0" in log,
              f"others up {up.returncode}, own booted {code}, rc {rc}: {out[-300:]} | {log[-400:]}")
        check("MV-8: ... the port of the server it started reads free after the run, its record dropped",
              held(ports["own"], False) and "own" not in records())
        check("MV-8: ... a server another run started is never touched: its port still held, its record kept",
              held(ports["other"], True, 0) and "other" in records())
        plant_("MV-8 `same_run_ignored`: launch.py's `--same-run` stops any recorded entry - red, the other run's server "
               "that scope names is stopped", planted != src and held(ports["spill"], False) and "spill" not in records())
        launch("stop", *names)

        swap_("teardown", lambda *a, **k: "", lambda: run_({"own": scopes["own"]}, "--all"))
        code, took = booted()
        plant_("MV-8 `teardown_dropped`: the scope's teardown never run - red, the timed-out command's server still "
               "holds its port", code == "0" and held(ports["own"], True, 0), f"own booted {code} in {took} s")
    finally:
        launch("stop", *names)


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


SHARD_RE = re.compile(r"(\d+)/(\d+)")
SHARD = None                                        # "k/n" while a shard of the selftest runs (the counts line names it)
ONLY = None                                         # (the call, the sections picked, of how many) while `selftest --only` runs
RUN = None                                          # the sections this run holds, named: None is all of them (M1-T110)
SECTION_RE = re.compile(r"([A-Z][\w'-]*)(?: ·|:)(?: |$)")    # a section's name: the first word of its title, `G4 · …`, `M1-D22: …`


def parse_shard(text):
    """`--shard k/n` -> (k, n), 1 <= k <= n; raises CallError."""
    m = SHARD_RE.fullmatch(text or "")
    if not m or not 1 <= int(m.group(1)) <= int(m.group(2)):
        raise CallError("--shard is <k>/<n> with 1 <= k <= n, e.g. `selftest --shard 2/4`")
    return int(m.group(1)), int(m.group(2))


def selftest_units(src, first):
    """[(line, title, root)] of the top-level `# -- <title>` markers of `selftest`, read from its source `src` (its first line
    is `first`). `root` is the index of the unit a section is dealt with: itself, or - where the next line reads
    `# shard: joins <start of an earlier title>` - the unit that one is dealt with, for a section that reads the names or the
    files an earlier one sets (M1-D31). A fourth element is the index of the unit its `joins` names, None where it has none -
    the edge `selftest --only` follows (M1-T110)."""
    pad = " " * next(len(ln) - len(ln.lstrip()) for ln in src if ln.lstrip().startswith("# -- A "))
    units = []
    for i, ln in enumerate(src):
        m = re.match(pad + r"# -- (.+?)[\s-]*$", ln)
        if not m:
            continue
        j = re.match(pad + r"# shard: joins (.+?)\s*$", src[i + 1]) if i + 1 < len(src) else None
        hits = [u for u in units if j and u[1].startswith(j.group(1))]
        if j and len(hits) != 1:
            raise ValueError(f"selftest line {first + i}: `joins {j.group(1)}` names {len(hits)} earlier sections, not one")
        units.append((first + i, m.group(1), hits[0][2] if j else len(units), units.index(hits[0]) if j else None))
    return units


def shard_deal(units, n):
    """The shard (1..n) each unit is dealt to: the roots in order, root number r to shard r mod n + 1 - each section once."""
    roots = sorted({u[2] for u in units})
    return [roots.index(u[2]) % n + 1 for u in units]


def shard_sections(units, n, k):
    """The sections shard k of n holds, named - the ones whose first unit it is dealt: the sections its verdict reads (M1-T110)."""
    deal = shard_deal(units, n)
    return [nm for nm, idx, _r in selftest_map(units) if deal[idx[0]] == k]


def selftest_body(src, first):
    """(tree, the statements of the fixture's `with`) of `selftest`'s source, its line numbers the file's."""
    tree = ast.parse("".join(src))
    ast.increment_lineno(tree, first - 1)
    return tree, next(s for s in tree.body[0].body if isinstance(s, ast.Try)).body[0].body


def shard_keep(body, units, deal, k):
    """The statements of `body` shard k runs: the setup before the first section, and the sections `deal` gives it."""
    return [s for s in body if (lambda u: u == 0 or deal[u - 1] == k)(sum(1 for x in units if x[0] <= s.lineno))]


def selftest_shard(progress, shard):
    """`selftest --shard k/n`: the setup, and the sections dealt to shard k (shard_deal) - the function's own source, its other
    top-level statements dropped before it is compiled, so each section runs once across the n shards and the line numbers its
    progress line reads are the file's. Its counts line names the shard."""
    global SHARD, RUN
    k, n = shard
    src, first = inspect.getsourcelines(selftest)
    tree, body = selftest_body(src, first)
    units = selftest_units(src, first)
    body[:] = shard_keep(body, units, shard_deal(units, n), k)
    ns = {}
    exec(compile(tree, inspect.getsourcefile(selftest) or __file__, "exec"), globals(), ns)
    SHARD, RUN = f"{k}/{n}", shard_sections(units, n, k)
    try:
        return ns["selftest"](progress)
    finally:
        SHARD, RUN = None, None


def selftest_map(units):
    """[(name, [unit indexes], [names it reads])] of the selftest's sections, in order, from its units (`selftest_units`):
    a unit whose title opens with a name (`SECTION_RE`) starts a section, the unnamed units after it (a `# -- the cases:`
    marker) belong to it; a name used twice takes a `'` the second time (`G2'`). What a section reads is the sections its
    units' `joins` name, itself left out - the fixture it needs run before it (M1-T110). A unit before the first name is
    a section the map lacks: ValueError, so it is the full selftest's NO-GO and never a section no `--only` can pick."""
    sections, owner = [], []
    for ln, title, _root, _target in units:
        m = SECTION_RE.match(title)
        if m:
            name = m.group(1)
            while name in {s[0] for s in sections}:
                name += "'"
            sections.append((name, []))
        elif not sections:
            raise ValueError(f"selftest line {ln}: `{title[:30]}` comes before the first named section - a section the map lacks")
        sections[-1][1].append(len(owner))
        owner.append(len(sections) - 1)
    return [(name, idx, sorted({sections[owner[units[i][3]]][0] for i in idx if units[i][3] is not None} - {name},
                               key=lambda n: [s[0] for s in sections].index(n))) for name, idx in sections]


def selftest_plan():
    """(units, the section map) of this runner's own selftest, read from its source."""
    src, first = inspect.getsourcelines(selftest)
    units = selftest_units(src, first)
    return units, selftest_map(units)


def selftest_picked(only, units=None, named=None):
    """`selftest --only <a,b>` (M1-T110): (the sections it runs, in the selftest's order, their unit indexes) - the names
    given and, followed to the end, the sections whose fixture each reads. A name that is no section, or no name at all, is a
    wrong call: CallError, never a run of zero checks."""
    if units is None or named is None:
        units, named = selftest_plan()
    reads = {nm: r for nm, _idx, r in named}
    names = [n.strip() for n in str(only).split(",")]
    bad = [n for n in names if n not in reads]
    if bad:
        raise CallError(f"--only {only}: {', '.join(repr(b) for b in bad)} is no section of the selftest - its sections: "
                        f"{', '.join(reads)}")
    todo, picked = list(names), set()
    while todo:
        n = todo.pop()
        if n not in picked:
            picked.add(n)
            todo.extend(reads[n])
    got = [(nm, idx) for nm, idx, _r in named if nm in picked]
    return [nm for nm, _i in got], sorted(i for _n, idx in got for i in idx)


def only_keep(body, units, keep):
    """The statements of `body` that `selftest --only` runs: the setup before the first section, and the units in `keep`."""
    return [s for s in body if (lambda u: u == 0 or (u - 1) in keep)(sum(1 for x in units if x[0] <= s.lineno))]


def selftest_only(progress, only):
    """`selftest --only <section>[,<section>]` (M1-T110): the setup, the sections named and the ones whose fixture they read -
    the function's own source with the other sections dropped before it is compiled, as `--shard` does, so a section runs the
    code the full selftest runs and its progress line reads the file's line numbers. Its counts line names the sections."""
    global ONLY, RUN
    units, named = selftest_plan()
    names, keep = selftest_picked(only, units, named)
    src, first = inspect.getsourcelines(selftest)
    tree, body = selftest_body(src, first)
    body[:] = only_keep(body, units, set(keep))
    ns = {}
    exec(compile(tree, inspect.getsourcefile(selftest) or __file__, "exec"), globals(), ns)
    ONLY, RUN = (only, names, len(named)), names
    try:
        return ns["selftest"](progress)
    finally:
        ONLY, RUN = None, None


# The pool (v13.1, MV-28, M1-T114; ported as logic from a project's build, never its file - its cut list named that
# build's sections): `selftest` and `selftest --shard k/n` run the sections they hold as jobs side by side, each job a
# `selftest --only <its sections> --json` child of this same file, its checks merged back in the selftest's order.
SELFTEST_WORKERS = 4         # the cap: measured on the canonical's box, the wall's floor is its longest part (the red arms')
SEQ_ENV = "PB_SELFTEST_SEQ"  # "1": the run's --json carries its checks in order, each with its section - the pool's children
SHARE_ENV = "PB_SHARE"       # a command's share of the box: CPUs // the run's jobs (`run_share`); a caller's own value wins


def run_share(jobs, env_add=None, cpus=None):
    """`PB_SHARE` for the commands of a run at `jobs`: a red arm's own share (its `THREAD_VARS`, L-47) where it has one, else
    the box's CPUs over the run's jobs, at least 1 - what a pool inside one of those commands may start at once."""
    own = (env_add or {}).get(THREAD_VARS[0]) if THREAD_VARS else None
    return str(own or max(1, (cpus or os.cpu_count() or 1) // max(1, int(jobs or 1))))


def selftest_workers(jobs=None, env=None, cpus=None):
    """How many jobs the pool runs at once: `-j` typed, else the share of the run that started this one (`PB_SHARE`), else
    the box's CPUs - those two at most SELFTEST_WORKERS. 1 runs the selftest whole, in this process."""
    env = os.environ if env is None else env
    if jobs:
        return max(1, int(jobs))
    share = str(env.get(SHARE_ENV) or "")
    return max(1, min(int(share) if share.isdigit() else (cpus or os.cpu_count() or 1), SELFTEST_WORKERS))


def selftest_parts(named, held=None):
    """[[section names]] - the sections a run holds (`held`; None: all) cut where no `joins` crosses: a section and the
    sections it reads, followed both ways - the map `--only` and `--shard` read (`selftest_map`) - each part in the
    selftest's order, the parts by their first section. A held section that reads one the run does not hold: ValueError."""
    names = [nm for nm, _i, _r in named if held is None or nm in held]
    top = {nm: nm for nm in names}

    def root(x):
        while top[x] != x:
            x = top[x]
        return x
    for nm, _i, reads in named:
        for r in reads if nm in top else ():
            if r not in top:
                raise ValueError(f"section {nm} reads {r}, which this run does not hold")
            top[root(nm)] = root(r)
    parts = {}
    for nm in names:
        parts.setdefault(root(nm), []).append(nm)
    return list(parts.values())


def pool_merge(order, rows):
    """[[section, check]] - the jobs' checks (`rows`: each job's `seq`) in the selftest's order: by section (`order`, the
    map's), each section's checks as its job ran them. A check with no section (the setup's) stays once, first."""
    at = {nm: i for i, nm in enumerate(order)}
    seq = [c for r in rows for c in r["seq"]]
    head = [c for c in rows[0]["seq"] if c[0] is None] if rows else []
    return head + sorted((c for c in seq if c[0] is not None), key=lambda c: at.get(c[0], len(at)))


def pool_result(rows, held, workers, which="", seq=None):
    """The pool's result from its jobs' rows: the checks merged (`pool_merge`), the plants summed, the failures in the
    sections' order, a job with no verdict a failure of its own - its sections then ran no check, NO-GO - and the verdict
    the serial run reads (`selftest_verdict`) over every section the run holds. `seq` (None: `PB_SELFTEST_SEQ`) puts the
    merged checks in its data."""
    _u, named = selftest_plan()
    order = [nm for nm, _i, _r in named]
    seq = pool_merge(order, rows)
    ran = dict.fromkeys(held, 0)
    for r in rows:
        ran.update({k: v for k, v in (r.get("held") or {}).items() if k in ran})
    failed = [f for r in rows for f in r["failures"]]
    plants = [sum(r["plants"][0] for r in rows), sum(r["plants"][1] for r in rows)]
    slow = max(rows, key=lambda r: r["seconds"]) if rows else None
    counts = f"selftest{which}: checks={len(seq)} · failed={len(failed)} · plants={plants[1]}/{plants[0]} red"
    lines = [f"selftest: {len(rows)} jobs on {workers} workers, the longest « {','.join(slow['names'])[:60]} » "
             f"{duration_text(slow['seconds'])}"] if slow else []
    out = result(counts, failures=failed, lines=lines, nogo=selftest_verdict(len(seq), failed, plants, ran))
    if os.environ.get(SEQ_ENV) == "1" if seq is None else seq:
        out["data"].update(seq=seq, held=ran)
    return out


def selftest_pool(progress, parts, workers, which="", show=True, keep=False):
    """The pool: `parts` (`selftest_parts`) as jobs, the longest source first, at most `workers` at once, each `verify.py
    selftest --only <its sections> --json` on this same file (a red arm's patched copy runs its own patch in each), its
    share 1; the rows merged by `pool_result` (`keep`: the rows in its data too). A job that prints no verdict is a
    failure, never a job left out."""
    units, named = selftest_plan()
    src, first = inspect.getsourcelines(selftest)
    ends = [u[0] for u in units[1:]] + [first + len(src)]
    span = {nm: sum(ends[i] - units[i][0] for i in idx) for nm, idx, _r in named}
    jobs = sorted(parts, key=lambda p: -sum(span.get(nm, 0) for nm in p))
    live = Live(len(jobs), {",".join(p): None for p in jobs}, workers, path=progress, head="selftest: ", show=show).begin()
    procs, lock = [], threading.Lock()

    def run(names):
        label, t0 = ",".join(names), time.monotonic()
        live.start(label)
        with lock:
            p = subprocess.Popen([sys.executable, str(Path(__file__).resolve()), "selftest", "--only", label, "--json"],
                                 stdout=subprocess.PIPE, stderr=subprocess.PIPE, stdin=subprocess.DEVNULL,
                                 env=dict(os.environ, **{SEQ_ENV: "1", SHARE_ENV: "1"}))
            procs.append(p)
        out, err = p.communicate()
        live.end(label)
        row = {"names": names, "seconds": time.monotonic() - t0}
        with contextlib.suppress(ValueError, TypeError, KeyError, IndexError):
            res = json.loads(next(x for x in reversed(out.decode("utf-8", "replace").splitlines()) if x.startswith("{")))
            m = re.search(r"plants=(\d+)/(\d+) red", res["counts"])
            return dict(row, seq=res["data"]["seq"], held=res["data"]["held"], plants=(int(m.group(2)), int(m.group(1))),
                        failures=list(res["failures"]) or ([res["nogo"]] if res["nogo"] else []))
        tail = (err.decode("utf-8", "replace").strip().splitlines() or ["no output"])[-1]
        return dict(row, seq=[], held={}, plants=(0, 0),
                    failures=[f"selftest job « {label[:60]} »: no verdict (exit {p.returncode}): {tail[-200:]}"])

    try:
        with ThreadPoolExecutor(max_workers=max(1, min(workers, len(jobs)))) as ex:
            futs = {",".join(p): ex.submit(run, p) for p in jobs}
            rows = [futs[",".join(p)].result() for p in parts]           # the rows in the selftest's order
    finally:
        live.finish()
        for p in procs:
            if p.poll() is None:
                p.kill()
    out = pool_result(rows, [nm for p in parts for nm in p], workers, which)
    if keep:
        out["data"]["rows"] = rows
    return out


def selftest_call(a):
    """`selftest [--shard k/n | --only …] [-j N | --serial]`: `--only` runs its sections here, one process (the pool's own
    child); the whole selftest and a shard run as a pool (`selftest_pool`) when more than one worker is theirs
    (`selftest_workers`) and their sections hold more than one part - else whole, in this process, as before."""
    progress = selftest_progress(a)
    if a.only is not None:
        return selftest_only(progress, a.only)
    shard = parse_shard(a.shard) if a.shard else None
    workers = 1 if a.serial else selftest_workers(a.jobs)
    if workers > 1:
        units, named = selftest_plan()
        with contextlib.suppress(ValueError):
            parts = selftest_parts(named, shard_sections(units, shard[1], shard[0]) if shard else None)
            if len(parts) > 1:
                return selftest_pool(progress, parts, workers, f" {shard[0]}/{shard[1]}" if shard else "")
    return selftest_shard(progress, shard) if shard else selftest(progress)


def selftest_verdict(n_checks, failed, plants, ran):
    """The selftest's NO-GO reason, or None: zero checks, a failed check, a plant left green, or a section run that ran no
    check - `ran` is {section: checks} of the sections this run holds; a section whose checks never run proves nothing."""
    empty = [s for s, n in ran.items() if not n]
    return ("zero checks ran" if not n_checks else f"{len(failed)} check(s) failed" if failed
            else f"{plants[0] - plants[1]} plant(s) stayed green" if plants[1] != plants[0]
            else f"section(s) {', '.join(empty)} ran no check" if empty else None)


def selftest(progress=None):
    """A temp root and a fake command per scope: GO clean; every planted violation must redden on its OWN
    reason. Never touches the real logs, the real anchor or the tree it sits in. One line over its sections on a
    terminal, and in `progress` (`selftest --task <ID>`: `<logs_dir>/<ID>.progress`) - never when the runner runs it,
    whose own file names it (M1-T68)."""
    global PROGRESS, SCRATCH_ROOT
    checks, failed, plants = [], [], [0, 0]           # plants: [planted, red]
    sections, at = selftest_sections(), [-1]
    sx_units, sx_named = selftest_plan()
    sx_lines = sorted((sx_units[i][0], nm) for nm, idx, _r in sx_named for i in idx)    # the section each line is in (M1-T110)
    sx_held = {nm: 0 for nm, _i, _r in sx_named if RUN is None or nm in RUN}
    sx_seq = [] if os.environ.get(SEQ_ENV) == "1" else None    # [section, check] in order: a pool's child hands it back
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
        while f is not None and f.f_code.co_name != "selftest":       # (a shard's is the same function, compiled again)
            f = f.f_back
        mine = [nm for ln, nm in sx_lines if f is not None and ln <= f.f_lineno]
        if mine and mine[-1] in sx_held:
            sx_held[mine[-1]] += 1                        # a check counts to its section: one that ran none is NO-GO
        if sx_seq is not None:
            sx_seq.append([mine[-1] if mine else None, name])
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
            have_git = shutil.which("git") is not None       # two names more than one section reads (M1-D31: set in the setup)
            real_pp = plant_proofs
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
            # shard: joins A ·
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

            # -- `holds` (v13.1, MV-34; a project's M0-D27): two scopes holding one outside resource never run at once
            # shard: joins A ·
            meets = lambda a, b: a[1] < b[2] and b[1] < a[2]                             # noqa: E731

            def hold_run(scopes, jobs, *extra, parties=2):
                trace.write_text("", encoding="utf-8")
                with meeting_held(parties):              # the units that may overlap meet: an overlap, never a sleep
                    rc_, out_ = run_(scopes, "--all", "--force", "-j", str(jobs), *extra)
                return rc_, out_, {x[0]: x for x in spans()}
            hscopes = {"hd1": {"cmd": f"{py} trace hd1 0.1", "holds": "rig"},
                       "hd2": {"cmd": f"{py} trace hd2 0.1", "holds": "rig"},
                       "hdf": {"cmd": f"{py} trace hdf 0.1"}}
            rc_h, out_h, th = hold_run(hscopes, 3)
            check("`holds`: two scopes holding one resource never run at once, three jobs; the free scope runs beside one "
                  "of them; GO", rc_h == 0 and set(th) == {"hd1", "hd2", "hdf"} and not meets(th["hd1"], th["hd2"])
                  and (meets(th["hdf"], th["hd1"]) or meets(th["hdf"], th["hd2"])), (th, out_h[-300:]))
            _rc, _out, thm = swap_("unit_holds", lambda u: None, lambda: hold_run(hscopes, 3, parties=3))  # all three meet
            plant_("`holds_ignored`: the pool ignores `holds` - red, the two scopes naming one resource run side by side",
                   set(thm) >= {"hd1", "hd2"} and meets(thm["hd1"], thm["hd2"]), thm)
            many = {**{f"hm{k}": {"cmd": f"{py} trace hm{k} 0.02", "holds": "rig"} for k in range(4)},
                    "hmd": {"cmd": f"{py} trace hmd 0.02", "holds": "dev"}}
            rc_m, out_m, tm = hold_run(many, 2)
            rig = [tm[f"hm{k}"] for k in range(4) if f"hm{k}" in tm]
            check("`holds`: more holders than jobs (four on one resource, one on another, two jobs) - the run ends, every "
                  "scope run once, no two on one resource at once", rc_m == 0 and len(tm) == 5 and len(rig) == 4
                  and not any(meets(a, b) for i, a in enumerate(rig) for b in rig[i + 1:]), (tm, out_m[-300:]))
            seen, live_, peak, lk = [], {}, {}, threading.Lock()

            def held_one(u):
                with lk:
                    live_[u[1]] = live_.get(u[1], 0) + 1
                    peak[u[1]] = max(peak.get(u[1], 0), live_[u[1]])
                time.sleep(0.01)
                with lk:
                    live_[u[1]] -= 1
                    seen.append(u[0])
            units_ = [(k, "r") for k in range(5)] + [("f", None)]
            th_ = threading.Thread(target=side_by_side, args=(units_, 3, held_one), kwargs={"holds": lambda u: u[1]},
                                   daemon=True)
            th_.start()
            th_.join(30)
            check("side_by_side: five units on one resource and a free one, three workers - every unit run once, never two "
                  "on the resource at once, the run ends", not th_.is_alive() and sorted(map(str, seen)) == sorted(
                      map(str, [u[0] for u in units_])) and peak.get("r") == 1, (seen, peak))
            ex_h = {"hx": {"cmd": f"{py} trace hx 0.02", "holds": "rig", "exclusive": True},
                    "hd1": hscopes["hd1"], "hdf": hscopes["hdf"]}
            rc_x, out_x, tx = hold_run(ex_h, 2)
            check("`holds` beside `exclusive`: the exclusive scope still runs alone after the rest, the pool's holder and "
                  "free scope side by side before it", rc_x == 0 and len(tx) == 3 and tx["hx"][1] >= max(tx["hd1"][2], tx["hdf"][2])
                  and meets(tx["hd1"], tx["hdf"]), (tx, out_x[-300:]))
            with open(logs / "loop_times.jsonl", "a", encoding="utf-8") as fh:        # what this box last measured (injected)
                fh.write(json.dumps({"ts": stamp(), "task": "HE", "mode": "all", "seconds": 4.0, "verdict": "GO", "tree": None,
                                     "box": "SELFBOX", "scopes": {n: {"verdict": "GO", "seconds": 2.0}
                                                                  for n in ("he1", "he2", "hef")}}) + "\n")
            he = {"he1": {"cmd": f"{py} go", "holds": "rig"}, "he2": {"cmd": f"{py} go", "holds": "rig"},
                  "hef": {"cmd": f"{py} go"}}

            def he_secs():
                _rc_, out_ = run_(he, "--all", "--force", "--eta", "--json", "-j", "4")
                return json.loads(out_)["data"]["eta"]["seconds"]
            he_s = he_secs()
            check("--eta: two scopes on one resource at 2 s each, a free one beside - ~4 s, the held pair one after the "
                  "other, not the pool's 2 s", abs(he_s - 4.0) < 0.05, he_s)
            plant_("`holds` read as nothing by --eta: the held pair priced side by side - red, 2 s",
                   abs(swap_("unit_holds", lambda u: None, he_secs) - 4.0) >= 0.05)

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
            check("MV-8: a manifest with no `teardown` reads as before - the hung command killed, no teardown block in its log",
                  "(teardown)" not in (logs / "T9.a.log").read_text(encoding="utf-8"))
            tk = {"cmd": f"{py} go", "teardown": f"{py} marker"}
            rc, out = run_({"tk": tk}, "tk", "--force")
            check("MV-8: a command that ends on its own runs no teardown - GO, no teardown block, its command never started",
                  rc == 0 and "(teardown)" not in (logs / "T9.tk.log").read_text(encoding="utf-8")
                  and not (tmp / "ran.marker").exists(), out[-300:])
            rc, out = run_({"tk": {**tk, "teardown": " "}}, "tk")
            check("MV-8: a blank `teardown` is refused - `is a command`, the scope NOT RUN",
                  rc == 1 and "`teardown` is a command" in out, out[-300:])
            d71_case(tmp, run_, check, plant_, swap_)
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
                "v_holds": ({"cmd": tr("v_holds"), "holds": ""}, "`holds` names the one outside resource"),
                "v_holdsn": ({"cmd": tr("v_holdsn"), "holds": 3}, "`holds` names the one outside resource"),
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
            # shard: joins C ·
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
            # shard: joins A ·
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
            def walk_bar():
                """(the walk's work within the tree's own: each folder listed at most once and each entry matched at most once,
                against a bare `os.walk` of the same tree; the figures) - calls counted, never seconds: a CPU-time bar read
                ~3x a bare listing on Linux but under 1x on Windows, where the listing's system calls dominate both, so a
                10x slower walk passed it there (MV-9, M0-D70; census L-9, L-24, L-75, L-100, L-107) - and a loaded box
                moves no count"""
                dirs = entries = 0
                for _d, sub, fs in os.walk(str(big)):
                    dirs, entries = dirs + 1, entries + len(sub) + len(fs)
                n, real = {"scandir": 0, "ignored": 0}, {"scandir": os.scandir, "ignored": globals()["ignored"]}

                def counted(k):
                    def call(*a, **kw):
                        n[k] += 1
                        return real[k](*a, **kw)
                    return call
                os.scandir, globals()["ignored"] = counted("scandir"), counted("ignored")
                try:
                    nfiles = len(walk_tree(big))
                finally:
                    os.scandir, globals()["ignored"] = real["scandir"], real["ignored"]
                return (nfiles == 3001 and n["scandir"] <= dirs and n["ignored"] <= entries,
                        (nfiles, n["scandir"], dirs, n["ignored"], entries))
            ok_bar, fig = walk_bar()
            check("the walk of 3001 files lists each folder at most once and matches each entry at most once, against a bare "
                  "directory listing of the same tree (calls counted, not seconds)", ok_bar, fig)
            real_walk = walk_tree

            def ten_times_slower(r):
                return [real_walk(r) for _ in range(10)][-1]
            slow_ok, slow_fig = swap_("walk_tree", ten_times_slower, walk_bar)
            plant_("a walk 10x slower: red - its work passes the bar", not slow_ok, slow_fig)

            def stats_on_files(fn):
                """the per-path system queries that name one of the fixture's files while `fn` runs: `os.stat`, `os.lstat` and
                `os.path`'s isfile, isdir, islink, exists, lexists, each put back after - Windows' `os.path.isfile` (Python
                3.12+, `nt._path_isfile`) asks the system without `os.stat`, so a counter of `os.stat` alone saw no call
                there (MV-10, M0-D70, M3-D2)"""
                seen, real = [], [(os, "stat"), (os, "lstat")] + [(os.path, k) for k in
                                                                  ("isfile", "isdir", "islink", "exists", "lexists")]
                real = [(mod, k, getattr(mod, k)) for mod, k in real]

                def counting(f):
                    def call(path, *a, **kw):
                        seen.append(os.fspath(path) if isinstance(path, (str, bytes, os.PathLike)) else "")
                        return f(path, *a, **kw)
                    return call
                for mod, k, f in real:
                    setattr(mod, k, counting(f))
                try:
                    fn()
                finally:
                    for mod, k, f in real:
                        setattr(mod, k, f)
                return sum(1 for x in seen if isinstance(x, str) and x.endswith(".txt"))
            check("the walk reads each directory entry's own type: not one `stat` of the 3000 files (census L-131)",
                  stats_on_files(lambda: walk_tree(big)) == 0)
            if os.name != "nt":
                check("MV-10: the stat counter on Windows' `os.path.isfile` (`nt._path_isfile`, no `os.stat`) - NOT RUN — owed on "
                      "a Windows box", True)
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
            # shard: joins D3 ·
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
            tman = {**zman, "scopes": {**zman["scopes"], "zg": {**zman["scopes"]["zg"], "teardown": f"{py} trace td 0.0"}}}
            rc, out, ran = zrun("zg", man=tman)
            check("MV-8: `teardown` is no part of the pass key - a scope GO on these bytes, given a teardown, is read, not "
                  "re-run (a key that only cleans up defines no pass)",
                  rc == 0 and ran == [] and "already GO on these bytes" in out, (rc, ran, out[-300:]))
            plant_("MV-8: `teardown` read into the pass key - red, adding a cleanup re-runs a scope GO on these bytes",
                   swap_("SCHEDULE_KEYS", ("arms_at_once", "holds"), lambda: zrun("zg", man=tman))[2] == ["e/x.txt"])
            hman = {**zman, "scopes": {**zman["scopes"], "zg": {**zman["scopes"]["zg"], "holds": "rig"}}}
            rc, out, ran = zrun("zg", man=hman)
            check("MV-34: `holds` is no part of the pass key - a scope GO on these bytes, given an outside resource, is "
                  "read, not re-run (it schedules, it defines no pass)",
                  rc == 0 and ran == [] and "already GO on these bytes" in out, (rc, ran, out[-300:]))
            plant_("MV-34: `holds` read into the pass key - red, naming a resource re-runs a scope GO on these bytes",
                   swap_("SCHEDULE_KEYS", ("arms_at_once", "teardown"), lambda: zrun("zg", man=hman))[2] == ["e/x.txt"])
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
            # shard: joins F3 ·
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
            # shard: joins F3 ·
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
            # shard: joins F3 ·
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
            # shard: joins F3 ·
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
            # shard: joins F3 ·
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
            # shard: joins F3 ·
            first = "make it first: python3 tools/pb/verify.py zp --task ZR"
            zrun("--redarm", "zp", "--with-clean", task="ZR0")               # a copy record: only then does no pass mean no arm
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
            # shard: joins F3 ·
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
            # shard: joins F3 ·
            for d_ in ("e/x.txt", "d/a.txt", "d/b.txt", "w/p.txt", "w/q.txt", "p/z.txt", "deny.txt"):
                (zroot / d_).write_text("BAD\n" if d_ == "deny.txt" else "fresh\n", encoding="utf-8")
            (zroot / "anchor.json").unlink(missing_ok=True)
            for call in (("zg",), ("zf", "--case", "d/a.txt"), ("zf",), ("--changed",), ("--all", "-j", "1"),
                         ("--redarm", "zp"), ("--redarm", "--moved")):
                a1, a2 = zrun(*call, task="ZU"), zrun(*call, task="ZU")
                check(f"audit: `{' '.join(call)}` twice on the same bytes - the second starts no command, no clean arm "
                      f"(M1-T65: a plant red on these bytes is vouched, never armed twice)",
                      len(a2[2]) == 0 and " · clean · " not in a2[1] and a2[0] == 0, (a1[2], a2[2], a2[1][-300:]))

            # -- F5 · `--case <file>:<line>` (MV-31): one test of a spec file, its pass its own; a case outside the key
            lroot = tmp / "lines"
            (lroot / "l").mkdir(parents=True)
            (lroot / "emit.py").write_text(EMIT, encoding="utf-8")
            (lroot / "l/s.txt").write_text("t1\nt2\nt3\n", encoding="utf-8")
            (lroot / "o.txt").write_text("t1\n", encoding="utf-8")                    # a file outside the scope's paths
            (lroot / "ign.txt").write_text("t1\n", encoding="utf-8")                  # a file the tree does not list
            (lroot / ".gitignore").write_text("ign.txt\n", encoding="utf-8")
            pw_rx = r"(?:^ +(?P<failed>\d+) failed\n(?:.*\n)*?)?^ +(?P<passed>\d+) passed \("
            lman = {"logs_dir": "logs", "vars": {"emit": ["emit.py"]},
                    "scopes": {"zl": {"cases_cmd": f"{py} ls l", "case_cmd": f"{py} pw {{case}}", "parse": "regex",
                                      "regex": pw_rx, "paths": ["l/**"]},
                               "zn": {"cases_cmd": f"{py} ls l", "case_cmd": f"{py} pw {{case}}", "parse": "regex",
                                      "regex": pw_rx}}}

            def lrun(*args, task="L"):
                trace.write_text("", encoding="utf-8")
                (tmp / "lines.json").write_text(json.dumps(lman), encoding="utf-8")
                out = io.StringIO()
                with contextlib.redirect_stdout(out):
                    rc = main(["--manifest", str(tmp / "lines.json"), "--root", str(lroot), "--no-progress",
                               "--task", task] + list(args))
                return rc, out.getvalue(), [s_[0] for s_ in spans() if s_[0].startswith("pw:")]

            def llast():
                return records_in(lroot / "logs" / "loop_times.jsonl")[1][-1]
            rc, out, ran = lrun("zl", "--case", "l/s.txt:2")
            check("`--case <file>:<line>`: the command gets the line - one test, GO 1, PARTIAL; the record keeps the case "
                  "verbatim under the scope's key", rc == 0 and ran == ["pw:l/s.txt:2"] and re.search(r"^zl +1/0/0", out, re.M)
                  and "PARTIAL" in out and "l/s.txt:2" in (llast()["scopes"]["zl"].get("case_go") or {})
                  and llast()["scopes"]["zl"].get("case_fingerprint"), (rc, ran, out[-400:]))
            rc, out, ran = lrun("zl", "--case", "l/s.txt:2")
            check("... the same line again on the same bytes: read, not re-run", rc == 0 and ran == [] and "already GO" in out,
                  (ran, out[-300:]))
            rc, out, ran = lrun("zl", "--case", "l/s.txt")
            rc2, out2, ran2 = lrun("zl", "--case", "l/s.txt:3")
            rc3, out3, ran3 = lrun("zl", "--case", "l/s.txt")
            check("... a line's pass never stands for its file, nor the file's for a line: the file runs (every test), "
                  "line 3 runs, the file again is read", rc == 0 and ran == ["pw:l/s.txt"]
                  and re.search(r"^zl +3/0/0", out, re.M) is not None and rc2 == 0 and ran2 == ["pw:l/s.txt:3"]
                  and ran3 == [] and "already GO" in out3, (ran, ran2, ran3))
            (lroot / "l/s.txt").write_text("t1\nt2\nt3\nt4\n", encoding="utf-8")
            rc, out, ran = lrun("zl", "--case", "l/s.txt:2")
            check("... an edit anywhere in the file (line 2 not moved) voids the line's pass: it runs",
                  rc == 0 and ran == ["pw:l/s.txt:2"], (ran, out[-300:]))
            lrun("zl", "--case", "l/s.txt")                                          # the file GO on these bytes
            real_gs = green_state
            rc, out, ran = swap_("green_state", lambda n_, lg_, bx_, fp_, su_, ad_, case=None, *a_, **k_: real_gs(
                n_, lg_, bx_, fp_, su_, ad_, None if case is None else LINE_RE.sub("", case), *a_, **k_),
                lambda: lrun("zl", "--case", "l/s.txt:4"))
            rc2, out2, ran2 = lrun("zl", "--case", "l/s.txt:4")
            plant_("`line_reads_file`: a key that drops the line - the file's pass read for line 4, nothing run",
                   ran == [] and "already GO" in out and ran2 == ["pw:l/s.txt:4"], (ran, ran2, out[-300:]))
            rc, out, ran = lrun("zl", "--case", "l/s.txt:9999")
            check("a line that matches no test (« No tests found »): NO-GO, never a vacuous GO",
                  rc == 1 and ran == ["pw:l/s.txt:9999"] and "already GO" not in out, (rc, out[-300:]))
            for name, c in (("a line that is no number", "l/s.txt:abc"), ("line 0", "l/s.txt:0"),
                            ("a negative line", "l/s.txt:-1"), ("a path with a space", "l/s x.txt:2"),
                            ("a Windows drive and backslash", "C:\\l\\s.txt:2"), ("a Windows drive, no line", "C:/l/s.txt"),
                            ("two lines", "l/s.txt:2:3")):
                rc, out, ran = lrun("zl", "--case", c)
                check(f"--case refuses {name} (`{c}`), nothing run", rc == 1 and "is no case" in out and ran == [],
                      (rc, ran, out[-200:]))
            olds = ("d/a.txt", "verify.py@1/5", "a+b-c_d", "x", "C", "tests/e2e/a.spec.ts")
            check("every id the old form took is a case as before - no line read off it (a drive letter `C` alone too)",
                  all(ID_RE.match(o) and CASE_RE.match(o) and not LINE_RE.search(o) for o in olds)
                  and not CASE_RE.match("C:\\l\\s.txt") and LINE_RE.sub("", "C:9") == "C", olds)
            rc, out, ran = lrun("zl", "--case", "o.txt:1")
            rc2, out2, ran2 = lrun("zl", "--case", "o.txt:1")
            check("a case whose file is outside the scope's `paths` (its bytes in no key): no pass read or written - it "
                  "runs each time", rc == 0 and rc2 == 0 and ran == ran2 == ["pw:o.txt:1"]
                  and not llast()["scopes"]["zl"].get("case_fingerprint"), (ran, ran2, llast()["scopes"].get("zl")))
            rc, out, ran = lrun("zn", "--case", "l/s.txt:1")
            rc2, out2, ran2 = lrun("zn", "--case", "l/s.txt:1")
            rc3, out3, ran3 = lrun("zn", "--case", "ign.txt:1")
            check("... a scope with no `paths` (keyed on the tree, DEC-5): a case in the tree is keyed - read the second "
                  "time; one the tree does not list (.gitignore) runs, no pass written", ran == ["pw:l/s.txt:1"] and ran2 == []
                  and "already GO" in out2 and ran3 == ["pw:ign.txt:1"]
                  and not llast()["scopes"]["zn"].get("case_fingerprint"), (ran, ran2, ran3, out2[-300:]))
            rc, out, ran = swap_("case_unkeyed", lambda *a_: False, lambda: lrun("zl", "--case", "o.txt:1"))
            (lroot / "o.txt").write_text("t1\nt2\n", encoding="utf-8")               # an edit the key does not see
            rc2, out2, ran2 = swap_("case_unkeyed", lambda *a_: False, lambda: lrun("zl", "--case", "o.txt:1"))
            plant_("`case_keyed_outside`: a case outside `paths` keyed - a pass read across an edit of its file",
                   ran == ["pw:o.txt:1"] and ran2 == [] and "already GO" in out2, (ran, ran2))
            real_argv_src, line_fix = inspect.getsource(argv_of), 'toks.append(tok.replace("{case}", case) if'

            def line_dropped():                          # the line dropped before the command: the whole file runs
                ns_ = {}
                exec(real_argv_src.replace(line_fix, 'toks.append(tok.replace("{case}", LINE_RE.sub("", case)) if'),
                     globals(), ns_)
                return ns_["argv_of"]
            rc, out, ran = swap_("argv_of", line_dropped(), lambda: lrun("zl", "--case", "l/s.txt:3", "--force"))
            plant_("`line_dropped`: `--case <file>:<line>` runs the whole file - the line dropped before the command",
                   real_argv_src.count(line_fix) == 1 and ran == ["pw:l/s.txt"] and re.search(r"^zl +4/0/0", out, re.M),
                   (ran, out[-300:]))
            ok_ = CASE_RE.pattern
            globals()["CASE_RE"] = re.compile(r"^[\w./@+:\\-]+$")
            try:
                rc, out, ran = lrun("zl", "--case", "C:\\l\\s.txt:2")
            finally:
                globals()["CASE_RE"] = re.compile(ok_)
            plant_("`drive_as_line`: a form that takes a colon anywhere - `C:\\l\\s.txt:2` reaches the command, never refused",
                   "is no case" not in out and re.search(r"^zl ", out, re.M) is not None, (rc, ran, out[-200:]))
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
            cman = {"logs_dir": "logs", "vars": {"emit": ["emit.py"]},          # cause 1: two cases, one plant, two jobs
                    "scopes": {"cc": {"cases": ["c1", "c2"], "case_cmd": f"{py} check data.txt 0.2 {{case}}",
                                      "expected": 2, "plants": [{"id": "cb", "patch": "plants/bug.patch"}]}}}

            def clean_campaign(wait="5"):
                """a fresh campaign of `cc`, two jobs, two arms, its commands meeting in twos -> (the result, the clean arm's
                `go` spans, the plant arm's `nogo` spans - the plant's cases read BUG)"""
                trace.write_text("", encoding="utf-8")
                with meeting_held(2):
                    os.environ["PB_MEET_WAIT"] = wait
                    r_ = redarm(cman, "cc", proot, "T9", 2, box="SELFBOX", record=False, clean="fresh")
                return r_, [x for x in spans() if x[0] == "go"], [x for x in spans() if x[0] == "nogo"]

            def clean_overlap(wait="5"):
                """do the clean arm's own two cases overlap? A meeting of two proves it - no plant arm runs beside the
                clean arm to meet them (MV-6): a clean arm at one job brings its second only after its first has left
                (L-22: a meeting, never a sleep)"""
                r_, g_, _b = clean_campaign(wait)
                return (not r_["failures"] and r_["data"]["clean"] == "GO" and r_["data"]["red"] == 1 and len(g_) == 2
                        and g_[0][1] < g_[1][2] and g_[1][1] < g_[0][2]), (r_["lines"], r_["failures"], g_)

            def clean_alone():
                """does the clean arm end before the plant arm starts? Every `go` span of the clean arm ends before the
                plant arm's first `nogo` span begins; side by side, the plant's first case meets the clean arm's two"""
                r_, g_, b_ = clean_campaign()
                return (not r_["failures"] and r_["data"]["clean"] == "GO" and r_["data"]["red"] == 1 and len(g_) == 2
                        and bool(b_) and max(x[2] for x in g_) < min(x[1] for x in b_)), (r_["lines"], r_["failures"], g_, b_)
            ok, detail = clean_overlap()
            check("the clean arm runs its scope's cases at the run's jobs: its two cases at once, the plant RED, GO "
                  "(cause 1)", ok, detail)
            ok, detail = swap_("arm_jobs", lambda _c, _j, inner: inner, lambda: clean_overlap("1"))
            plant_("`clean_at_inner`: the clean arm given the plant arms' share again - red, its cases one after another",
                   not ok, detail)
            ok, detail = clean_alone()
            check("the clean arm runs first and alone: its cases end before the plant arm starts, the plant RED, GO (MV-6)",
                  ok, detail)
            ok, detail = swap_("arm_waves", lambda todo: [todo], clean_alone)
            plant_("`clean_beside_plants`: the clean arm and the plant arms in one wave again (cause 1's schedule) - red, "
                   "the plant's first case runs inside the clean arm's window", not ok, detail)
            check("arm_waves: the clean arm alone first, then the plant arms; no clean arm (a clean read from the record, "
                  "not run), the plants alone, at once; none, no wave",
                  arm_waves([(0, None), (1, "a"), (2, "b")]) == [[(0, None)], [(1, "a"), (2, "b")]]
                  and arm_waves([(1, "a")]) == [[(1, "a")]] and arm_waves([(0, None)]) == [[(0, None)]] and arm_waves([]) == [])
            copies_, real_copy = [], scratch_copy
            rman = {"logs_dir": "logs", "vars": {"emit": ["emit.py"]},       # MV-6: a clean copy NO-GO, one plant that applies
                    "scopes": {"cr": {"cmd": f"{py} verdict NO-GO", "plants": [{"id": "cb", "patch": "plants/bug.patch"}]}}}

            def red_clean():
                """a fresh campaign of `cr` at two jobs -> (the result, the scratch copies it made)"""
                copies_.clear()
                r_ = swap_("scratch_copy", lambda src_, dest_, *a_, **k_: (copies_.append(Path(dest_).name),
                                                                          real_copy(src_, dest_, *a_, **k_))[1],
                           lambda: redarm(rman, "cr", proot, "T9", 2, box="SELFBOX", record=False, clean="fresh"))
                ok_ = (r_["data"]["clean"] == "NO-GO" and r_["data"]["red"] == 0 and bool(r_["failures"])
                       and copies_ == ["arm0"])
                return ok_, (r_["lines"], r_["failures"], list(copies_))
            ok, detail = red_clean()
            check("a clean arm not GO ends the campaign with no plant armed: one scratch copy made, the clean's, NO-GO (MV-6)",
                  ok, detail)
            ok, detail = swap_("arm_waves", lambda todo: [todo], red_clean)
            plant_("`plants_beside_red_clean`: the plant arms in the clean arm's wave again - red, a plant arm's copy made "
                   "beside a clean copy that is not GO", not ok, detail)
            check("arm_jobs: the clean arm the run's jobs, a plant arm its share",
                  arm_jobs(True, 8, 1) == 8 and arm_jobs(False, 8, 1) == 1 and arm_jobs(True, 0, 1) == 1)
            # -- G2 · what a command is told, and how a stopped run stops it (M1-T37i; census L-41, L-42, L-45, L-54, L-111, L-114)
            # shard: joins G · --redarm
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
                alias = tmp.parent / (tmp.name + "-alias")      # MV-11: the tree told by another spelling of it - a symlink
                try:                                             # here, an 8.3 short name on Windows
                    alias.symlink_to(tmp, target_is_directory=True)
                except (OSError, NotImplementedError):
                    alias = None
                if alias is None or os.name == "nt":
                    check("MV-11: `PB_SRC_ROOT` against the tree's 8.3 short name (an 8.3 temp root) - NOT RUN — owed on "
                          "a Windows box", True)
                else:
                    try:
                        al_scope = {"sr": {"cmd": f"{py} srcroot {qp(str(alias))}"}}
                        rc, out = run_(al_scope, "sr", "--force")
                        check("MV-11: `PB_SRC_ROOT` compared as a resolved path - a command told the tree through a "
                              "symlink to it reads it as the same tree: GO", rc == 0, out[-300:])
                        text_emit = EMIT.replace("return bool(told) and os.path.isabs(told) and \\",
                                                 "return told == tree\n    return \\")
                        (tmp / "emit.py").write_text(text_emit, encoding="utf-8")
                        try:
                            rc_t, out_t = run_(al_scope, "sr", "--force")
                        finally:
                            (tmp / "emit.py").write_text(EMIT, encoding="utf-8")
                        plant_("MV-11: `PB_SRC_ROOT` compared as text - red, the same tree by another spelling reads "
                               "another root", text_emit != EMIT and rc_t == 1, out_t[-300:])
                        plant_("MV-11: an empty `PB_SRC_ROOT` never names the tree - red",
                               not swap_("src_root", lambda root: "", lambda: run_(al_scope, "sr", "--force"))[0] == 0)
                    finally:
                        with contextlib.suppress(OSError):
                            alias.unlink()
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
                    _rc, _out, ok, why = stopped(signal.SIGHUP, arm_stop, 1, proot / "logs")   # MV-6: the clean arm alone
                    left_ = sorted(x.name for x in Path(SCRATCH_ROOT).glob(SCRATCH_PREFIX + "*"))
                    n_up = len(hpids("a"))
                    check("a red arm campaign stopped by SIGHUP while its clean arm runs (alone, MV-6): its command gone, "
                          "the plant arm never started, no record, and its scratch copies removed",
                          ok and not left_ and n_up == 1, why or (left_, n_up))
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
            # shard: joins G · --redarm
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
            # shard: joins what a red-arm copy holds
            croot = tmp / "keys"
            for rp, body in {"emit.py": EMIT, "output/fx.txt": "ok\n", "data.txt": "ok\n",
                             "game/data/sys.json": "ok\n", "game/data/output/gen.txt": "g", "game/data/.env": "T=1",
                             "game/data/x.part": "o", "game/tests/data/t.json": "t", "data/real.csv": "r",
                             "lib/data/real.csv": "r",
                             "seedbug.py": "import os\nos.makedirs('output', exist_ok=True)\n"     # lands in any copy (cause 3):
                                           "open('output/fx.txt', 'w').write('BUG')\n",          # the clean arm reads the copy
                             "keepbug.py": "import os\nos.makedirs('game/data', exist_ok=True)\n"
                                           "open('game/data/sys.json', 'w').write('BUG')\n",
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
            # shard: joins G · --redarm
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
            # shard: joins H ·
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
                  and set(rec1["reach"]["pf"]) == {"entry", "src/b.txt", "src/b.txt" + PLANTED} and set(rec1["tests"]) == {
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
            reach_now = _n["reach"]                          # a function plant's: its landing's (cause 4)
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
            # shard: joins G4 ·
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
                   and rec_d1.get("recorded") == {"pr": ["src/b.txt"]}
                   and set(rec_d1["reach"]["pr"]) == {"entry", "src/b.txt", "src/b.txt" + PLANTED}
                   and any("reach recorded, not declared: src/b.txt" in x for x in d1["lines"])
                   and "pr" not in (mw.get("recorded") or {}), (d1["lines"], rec_d1, mw))
            n1 = len(rrec.read_text(encoding="utf-8").splitlines())
            d2 = rarm(mb, task="D2")
            m2 = swap_("plant_reach", lambda a, r, landed=None: real_reach(a, r), lambda: rarm(mb, task="D2m", record=False))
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
                m3 = swap_("plant_reach", lambda a, r, landed=None: (lambda x: x and {k_: v for k_, v in x.items()
                                                                                    if k_ == "entry"})(real_reach(a, r, landed=landed)),
                           booked_read)
            finally:
                rrec.write_bytes(saved_r)
            plant_("G4b: ... and is re-armed after an edit of a file it changed - the recorded files dropped from its proof "
                   "(vouched past the edit): red", "src/b.txt moved since its red" in w3.get("pr", "")
                   and d3["data"]["red"] == 1 and "pr" in m3, (w3, d3["lines"], m3))
            mode_.write_text("off\n", encoding="utf-8")       # what it reads moved, nothing it changed did: its landing
            v4, w4a, _n = rwhy(mb)                            # changes nothing - no reach, never vouched (cause 4)
            e_()
            try:
                d4 = rarm(mb, task="D4")
                w4 = rwhy(mb)[1]
                m4 = swap_("fn_writes", lambda a, b, c: (real_fw(a, b, c)[0], None), lambda: rarm(mb, task="D4m", record=False))
            finally:
                u_()
            plant_("G4b: a function plant with no `targets` whose command changes no file (it reads a file to decide, and that "
                   "file moved) is read so at its landing, not vouched (cause 4), an ERROR at its next arm, never a red, and not "
                   "vouched after - a no-op arm read as an arm: red",
                   "pr" not in v4 and "changed no file" in w4a.get("pr", "") and d4["data"]["errors"] == 1 and d4["data"]["red"] == 0
                   and any("changed no file in the copy" in f for f in d4["failures"]) and "was ERROR" in w4.get("pr", "")
                   and m4["data"]["errors"] == 0, (v4, w4a, d4["lines"], w4, m4["lines"]))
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
                    "arms_at_once": 1,           # the ten end RED before `never` arms: side by side its GREEN stops them (cause 3)
                    "expected": 1, "paths": ["src/g*"], "plants": [{"id": f"g{k}", "patch": f"plants/g{k}.patch"} for k in range(10)]
                    + [{"id": "never", "patch": "plants/a.patch"}]}}}
            g1, g2 = (redarm(gman, "gn", rroot, t_, 4, box="SELFBOX", tool=rtool) for t_ in ("R8", "R9"))
            check("GN-3: a scope of 11 plants, one that never goes RED - the second campaign on the same bytes arms that one "
                  "alone, the ten vouched", g1["data"]["red"] == 10 and g1["data"]["green"] == 1 and g2["data"]["red"] == 0
                  and g2["data"]["green"] == 1 and len(g2["data"]["vouched"]) == 10 and list(g2["data"]["rearmed"]) == ["never"],
                  (g1["counts"], g2["counts"], g2["data"].get("rearmed")))
            # G4c · cause 4: one plant's edit moves that plant alone - the pass keyed without what only defines a plant, a
            # function plant's reach what it writes at its landing (its bytes before and after), never its script's hash.
            # Inside G4b's unit (its names: rroot, rlogs, rtool, rrec, ed, rtest, forget): no section marker of its own.
            fns_ = ("import sys\n\ndef one():\n    open('src/c.txt', 'a').write('BUG')\n\n\n"
                    "def two():\n    open('src/d.txt', 'a').write('BUG')\n\n\n{'one': one, 'two': two}[sys.argv[1]]()\n")
            (rroot / "plants/fns.py").write_text(fns_, encoding="utf-8")
            for x in "cdx":
                (rroot / f"src/{x}.txt").write_text("ok\n", encoding="utf-8")
            for x in "cd":
                (rroot / f"t/test_{x}.py").write_text(rtest(x), encoding="utf-8")
            (rroot / "plants/x.patch").write_text("--- a/src/x.txt\n+++ b/src/x.txt\n@@ -1 +1 @@\n-ok\n+BUG\n", encoding="utf-8")
            sman = {"logs_dir": "logs", "scopes": {"rs": {
                "cases": {"c": "{python} -S test_c.py", "d": "{python} -S test_d.py"}, "cwd": "t", "parse": "gonogo",
                "expected": 2, "paths": ["src/c.txt", "src/d.txt", "t/test_c.py", "t/test_d.py"],
                "plants": [{"id": "p1", "patch": "{python} -S plants/fns.py one"},
                           {"id": "p2", "patch": "{python} -S plants/fns.py two"}]}}}
            smx = json.loads(json.dumps(sman))                # + a `.patch` plant on a file outside `paths`
            smx["scopes"]["rs"]["plants"].append({"id": "px", "patch": "plants/x.patch"})
            real_fp, real_suite = fingerprint, suite_hash
            sfp = lambda m=None: fingerprint(m or smx, "rs", rroot, visible_files(rroot, m or smx, rlogs), rtool)  # noqa: E731
            spp = lambda m=None: plant_proofs(m or sman, "rs", rroot, rlogs, "SELFBOX", rtool)                  # noqa: E731

            def sarm(task_, m=None, **k):
                trace.write_text("", encoding="utf-8")
                return redarm(m or sman, "rs", rroot, task_, 2, box="SELFBOX", tool=rtool, **k)

            def srun(task_, m=None):                         # the scope on the tree, a pass read where one stands: what ran
                trace.write_text("", encoding="utf-8")
                run_scopes(m or smx, ["rs"], rroot, task_, 1, box="SELFBOX", anchor=False, tool=rtool, reuse=True)
                return sorted(x[0] for x in spans())

            fn2 = ed("plants/fns.py", fns_.replace("write('BUG')\n\n\n{", "write('BUG!')\n\n\n{"))   # `two` writes other bytes
            fnc = ed("plants/fns.py", fns_.replace("def two", "# a comment, nothing it writes moved\ndef two"))
            m3_ = json.loads(json.dumps(smx))
            m3_["scopes"]["rs"]["plants"].append({"id": "p3", "patch": "{python} -S plants/fns.py one"})
            m4_ = json.loads(json.dumps(smx))
            m4_["scopes"]["rs"]["plants"][0]["case"] = "c"
            s0 = srun("S0")
            fx0 = sfp()
            same, ran = [], []
            for e_, u_, m_ in ((*fn2, None), (*fnc, None), (None, None, m3_), (None, None, m4_),
                               (*ed("plants/x.patch", "--- a/src/x.txt\n+++ b/src/x.txt\n@@ -1 +1 @@\n-ok\n+BUG2\n"), None)):
                (e_ or (lambda: None))()
                try:
                    same.append(sfp(m_) == fx0)
                    ran.append(srun("S0r", m_))
                finally:
                    (u_ or (lambda: None))()

            def booked_then(edit=None, m=None):              # under a mutant: a pass booked, then a plant-only edit: what ran
                srun("S0b")
                (edit or (None, None))[0] and edit[0]()
                try:
                    return srun("S0c", m)
                finally:
                    (edit or (None, None))[1] and edit[1]()
            mfp = swap_("fingerprint", lambda m, n, r, v, tool=None: (lambda f: f and hashlib.sha256(
                (f + json.dumps(m["scopes"][n].get("plants"), sort_keys=True) + "".join(
                    file_sha256(Path(r) / q) or "" for q in ("plants/fns.py", "plants/x.patch"))).encode("utf-8")).hexdigest())(
                real_fp(m, n, r, v, tool)), lambda: booked_then(fn2))
            msu = swap_("suite_hash", lambda m, n, r, lg: (lambda h: h and hashlib.sha256((h + json.dumps(
                m["scopes"][n].get("plants"), sort_keys=True)).encode("utf-8")).hexdigest()[:16])(real_suite(m, n, r, lg)),
                lambda: booked_then(m=m3_))
            plant_("cause 4: a plant-only edit keeps the scope's pass - one function of the plants' shared script edited, a "
                   "comment added to it, a plant added, a plant's entry edited, a `.patch` plant's file edited: the same key, "
                   "the pass read, nothing run - a key that hashes the plants and their scripts, or a suite that holds the "
                   "plants: red", s0 == ["test_c", "test_d"] and fx0 is not None and same == [True] * 5
                   and ran == [[]] * 5 and mfp == ["test_c", "test_d"] and msu == ["test_c", "test_d"], (s0, same, ran, mfp, msu))
            e_, u_ = ed("src/x.txt", "ok\nmoved\n")
            mpt0 = swap_("patch_targets", lambda _t: [], sfp)
            e_()
            try:
                fx1 = sfp()
                rx1 = srun("S0x")
                mpt1 = swap_("patch_targets", lambda _t: [], sfp)
            finally:
                u_()
            plant_("cause 4: a file a `.patch` plant patches, outside `paths`, moved: the key moves - the scope runs again, no "
                   "pass read across it - a key that leaves out what a plant patches: red",
                   fx1 is not None and fx1 != fx0 and rx1 == ["test_c", "test_d"] and mpt0 == mpt1, (fx0, fx1, rx1, mpt0, mpt1))
            s1 = sarm("S1")
            rs1 = json.loads(rrec.read_text(encoding="utf-8").splitlines()[-1])["scopes"]["rs"]

            def booked(edit):                                # under a mutant: a red booked, then `edit` read
                forget(rrec)
                sarm("S1b")
                edit[0]()
                try:
                    return spp()[0]
                finally:
                    edit[1]()
            fn2[0]()
            try:
                v2, w2, _n = spp()
                s2 = sarm("S2", record=False)
            finally:
                fn2[1]()
            saved_r = rrec.read_bytes()
            try:
                m2r = swap_("plant_reach", lambda a, r, landed=None: (lambda x: x and {k_: v for k_, v in x.items()
                            if not k_.endswith(PLANTED)})(real_reach(a, r, landed=landed)), lambda: booked(fn2))
            finally:
                rrec.write_bytes(saved_r)
            plant_("cause 4: one plant's function edited in the plants' shared script re-arms that plant alone - its reach the "
                   "bytes it wrote, before and after, never the script's hash - a reach blind to what it writes: red",
                   s1["data"]["red"] == 2 and not s1["failures"]
                   and set(rs1["reach"]["p1"]) == {"entry", "src/c.txt", "src/c.txt" + PLANTED}
                   and not any("plants/fns.py" in r_ for r_ in rs1["reach"].values())
                   and set(v2) == {"p1"} and "what it writes to src/d.txt moved since its red" in w2.get("p2", "")
                   and s2["data"]["red"] == 1 and list(s2["data"]["vouched"]) == ["p1"] and "p2" in m2r,
                   (s1["lines"], rs1.get("reach"), v2, w2, s2["lines"], m2r))
            fnc[0]()
            try:
                v3, w3, _n = spp()
                s3 = sarm("S3", record=False)
            finally:
                fnc[1]()
            saved_r = rrec.read_bytes()
            try:
                m3r = swap_("plant_reach", lambda a, r, landed=None: (lambda x: x and dict(x, **{
                    "plants/fns.py": short_hash(Path(r) / "plants/fns.py")}) if fn_plant(a) else x)(
                    real_reach(a, r, landed=landed)), lambda: booked(fnc))
            finally:
                rrec.write_bytes(saved_r)
            plant_("cause 4: an edit of the shared script that leaves what each plant writes the same re-arms none - no copy, "
                   "no arm - a reach that hashes the plant's script: red",
                   set(v3) == {"p1", "p2"} and not w3 and s3["data"]["clean"] == "NOT NEEDED" and s3["data"]["red"] == 0
                   and set(m3r) != {"p1", "p2"}, (v3, w3, s3["lines"], m3r))
            (rroot / "plants/y.patch").write_text("--- a/src/c.txt\n+++ b/src/c.txt\n@@ -1 +1 @@\n-ok\n+BUG\n", encoding="utf-8")
            smy = json.loads(json.dumps(sman))                # + a `.patch` plant a test reads: red
            smy["scopes"]["rs"]["plants"].append({"id": "py", "patch": "plants/y.patch"})
            sarm("S4", m=smy)                                 # py armed (no proof yet), p1 and p2 vouched
            saved_r = rrec.read_bytes()
            rows_ = [json.loads(x) for x in saved_r.decode("utf-8").splitlines() if x.strip()]
            old_fn = short_hash(rroot / "plants/fns.py")
            for r_ in rows_:                                  # every record of `rs` as a runner before cause 4 wrote it:
                e_r = (r_.get("scopes") or {}).get("rs") if r_.get("mode") == "redarm" else None
                for pid_, rc_ in ((e_r or {}).get("reach") or {}).items():       # a function plant's reach its script's hash
                    if pid_ in ("p1", "p2"):                                    # and the files it changed, no bytes after
                        e_r["reach"][pid_] = dict({k_: v for k_, v in rc_.items() if not k_.endswith(PLANTED)},
                                                  **{"plants/fns.py": old_fn})
            rrec.write_text("".join(json.dumps(r_) + "\n" for r_ in rows_), encoding="utf-8")
            try:
                v5, w5, _n = spp(smy)
                m5 = swap_("older_reach", lambda *_a: False, lambda: spp(smy)[1])
                s5 = sarm("S5", m=smy)
                v6, w6, _n = spp(smy)
            finally:
                rrec.write_bytes(saved_r)
            plant_("cause 4: a proof record from before cause 4 is read as before - a `.patch` plant on it still vouched - and "
                   "each function plant on it re-armed once, named so, then vouched on what it writes - a reader that names "
                   "that re-arm a move of the plant's script: red",
                   set(v5) == {"py"} and all("from before cause 4" in w5.get(i, "") for i in ("p1", "p2"))
                   and s5["data"]["red"] == 2 and list(s5["data"]["vouched"]) == ["py"] and set(v6) == {"p1", "p2", "py"}
                   and not all("from before cause 4" in m5.get(i, "") for i in ("p1", "p2")), (v5, w5, s5["lines"], v6, m5))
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
            check("arm_workers with `holds` (MV-34): one arm at a time - beside `arms_at_once`, beside `exclusive` and "
                  "`arms_at_once`, alone; a scope with neither, up to the jobs",
                  (arm_workers({"holds": "rig"}, 8, 3), arm_workers({"holds": "rig", "arms_at_once": 4}, 8, 3),
                   arm_workers({"holds": "rig", "exclusive": True, "arms_at_once": 2}, 8, 4), arm_workers({}, 8, 3))
                  == (1, 1, 1, 3))
            r, sp = qarm("ex", "Q2")
            check("--redarm: an `exclusive` scope's arms one at a time", not r["failures"] and r["data"]["workers"] == 1
                  and len(sp) == 3 and not overlap(sp), sp)
            _r, msp = swap("arm_workers", lambda s, j, n: max(1, min(int(j), n)), lambda: qarm("ex", "Q2m", record=False, meet=True))
            plant_("arms of an `exclusive` scope side by side: red - the serial case sees them overlap",
                   overlap(msp) and not overlap(qarm("ex", "Q2b", record=False)[1]), msp)
            # -- G2-f · the manifest forms DEC-8 takes in, in a campaign (census L-27/L-113, L-38/L-80, L-139, L-53; M1-T37a)
            # shard: joins G2 · a faster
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
            fq["scopes"]["hs"] = dict(qman["scopes"]["par"], holds="rig", arms_at_once=3)
            r, sp = qarm("hs", "QF4", m=fq)
            check("--redarm: a scope that `holds` an outside resource, `arms_at_once: 3` - its arms one at a time, GO",
                  not r["failures"] and r["data"]["workers"] == 1 and len(sp) >= 3 and not overlap(sp), (r["lines"], sp))
            _r, msp = swap("arm_workers", lambda s, j, n: aw({k: v for k, v in s.items() if k != "holds"}, j, n),
                           lambda: qarm("hs", "QF4m", m=fq, record=False, meet=True))
            plant_("`holds` read as nothing by `arm_workers`: the arms of a holding scope side by side - red", overlap(msp), msp)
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
            # the sweep's campaigns side by side within one limit (M1-D16): sa and sb share (2 arms fill the machine), al, which declares nothing, never
            (qroot / "timed.py").write_text(                 # its trace line names the file it read: whose arm it was
                "import os, sys, time\nt0 = time.time(); time.sleep(0.3); bad = 'BUG' in open(sys.argv[1]).read()\n"
                "open(os.environ['PB_TRACE'], 'a').write('%s %f %f\\n' % (sys.argv[1], t0, time.time()))\n"
                "print('=== NO-GO: x ===' if bad else '=== GO ==='); sys.exit(1 if bad else 0)\n", encoding="utf-8")
            sm = {"logs_dir": "logs", "vars": {"timed": ["timed.py"]}, "scopes": {
                i: dict({"cmd": f"{{python}} timed.py {f}.txt", "paths": [f"{f}.txt"], "plants": [
                    {"id": f"{i}{j}", "patch": f"plants/{f}.patch"} for j in (1, 2)]}, **k)
                for i, f, k in (("sa", "a", {"arms_at_once": 2}), ("al", "x", {}), ("sb", "b", {"arms_at_once": 2}))}}
            at_once = lambda sp: max((sum(b[1] <= a[1] < b[2] for b in sp) for a in sp), default=0)   # noqa: E731

            def swept(task):
                trace.write_text("", encoding="utf-8")
                for f in ("a", "b", "x"):                    # bytes no arm has stood on: every plant armed again
                    (qroot / f"{f}.txt").write_text("ok\n", encoding="utf-8")
                with contextlib.suppress(OSError):
                    qrecs.rename(qrecs.with_suffix(".aside"))
                try:
                    return moved_sweep(sm, qroot, task, 4, box="SELFBOX", tool=qtool), spans()
                finally:
                    with contextlib.suppress(OSError):
                        qrecs.unlink()
                    with contextlib.suppress(OSError):
                        qrecs.with_suffix(".aside").rename(qrecs)
            names_ = lambda sp, f: [x for x in sp if f in x[0]]  # noqa: E731
            r, sp = swept("QS1")
            check("the sweep's groups side by side: arms of two groups overlap, never more at once than the limit holds; the "
                  "group that declares no `arms_at_once` alone, the lines in manifest order, every plant RED",
                  not r["failures"] and r["data"]["red"] == 6 and len(sp) == 9 and at_once(sp) == 2 and r["data"]["slots"] == 4
                  and any(overlap([a, b]) for a in names_(sp, "a.txt") for b in names_(sp, "b.txt"))
                  and not any(overlap([a, b]) for a in names_(sp, "x.txt") for b in sp if a[0] != b[0])
                  and [x.split(" · ")[0] for x in r["lines"] if " · clean · GO" in x] == ["sa", "al", "sb"], (r["lines"], sp))

            @contextlib.contextmanager
            def no_limit(_self, _n, off=lambda: False):
                yield True
            real_held, Slots.held = Slots.held, no_limit
            try:
                _r, msp = swept("QS1m")
            finally:
                Slots.held = real_held
            plant_("the sweep's machine-wide limit ignored: more arms at once than it holds - red", at_once(msp) > 2, msp)
            _r, msp = swap("sweep_shares", lambda s: True, lambda: swept("QS1n"))
            plant_("a scope that declares no `arms_at_once` swept beside the others: red - its arms overlap theirs",
                   any(overlap([a, b]) for a in names_(msp, "x.txt") for b in msp if a[0] != b[0]), msp)
            check("arm_slots and sweep_shares: k arms of a scope fill the machine, each case its share; never above the jobs; "
                  "none declared, 1, `exclusive`, a port or an outside resource - swept alone",
                  [arm_slots({"arms_at_once": 4}, 8), arm_slots({"arms_at_once": 4}, 8, 3), arm_slots({"arms_at_once": 4}, 8, 8),
                   arm_slots({"arms_at_once": 16}, 8), arm_slots({"arms_at_once": 1}, 8), arm_slots({}, 8)] == [2, 6, 8, 1, 8, 1]
                  and [sweep_shares(x) for x in ({"arms_at_once": 2}, {}, {"arms_at_once": 1}, {"arms_at_once": 2, "exclusive": True},
                                                 {"arms_at_once": 2, "free_ports": [9]}, {"arms_at_once": 2, "holds": "rig"})]
                  == [True] + [False] * 5)
            so_ = json.loads(json.dumps(sm["scopes"]))
            so_["sa"]["arms_at_once"], so_["sb"]["cmd"] = 1, "other"
            sc_ = scope_changes(sm, so_)
            plant_("the claim's plant check: a scope whose `arms_at_once` alone moved is not changed, one whose command moved "
                   "is - the schedule keys read as part of the check: red", sc_ == {"sb": "changed"}
                   and swap("SCHEDULE_KEYS", (), lambda: set(scope_changes(sm, so_))) == {"sa", "sb"}, sc_)
            sl_ = Slots(4)
            with sl_.held(4) as g1, sl_.held(1, lambda: True) as g2:
                check("Slots: an arm whose campaign has ended waits for nothing and holds nothing", g1 and not g2
                      and sl_.free == 0 and not sl_.line, (g1, g2, sl_.free))
            pr_ = {"sa": {"secs": 100.0, "workers": 2}, "sb": {"secs": 60.0, "workers": 1}, "al": {"secs": 5.0, "workers": 1}}
            ps_ = dict(pr_, sa={"secs": 10.0, "workers": 1})
            es_ = [sweep_seconds(sm, pr_, 4), sweep_seconds(sm, ps_, 4), sweep_seconds(sm, pr_, 1)]
            check("sweep_seconds: the sharing campaigns at their slots over the jobs, or the longest where that is more, the "
                  "others summed; one job: the plain sum", es_ == [135.0, 65.0, 165.0], es_)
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
            # -- G6 · a plant's `args` (MV-32): its arm runs its case's command narrowed, red only while that command's own clean is GO
            nroot = tmp / "narrow"
            (nroot / "plants").mkdir(parents=True)
            (nroot / "emit.py").write_text(EMIT, encoding="utf-8")
            for f in ("a", "b"):
                (nroot / f"{f}.txt").write_text("ok\n", encoding="utf-8")
                (nroot / f"plants/{f}.patch").write_text(f"--- a/{f}.txt\n+++ b/{f}.txt\n@@ -1 +1 @@\n-ok\n+BUG\n", encoding="utf-8")
            narm = lambda pid, args, case="w": {"id": pid, "patch": "plants/a.patch", "case": case, "args": args}  # noqa: E731
            nsc = lambda *ps: {"cases": {"w": f"{py} only a.txt b.txt", "v": f"{py} go"}, "expected": 2,  # noqa: E731
                               "plants": list(ps)}
            nman = {"logs_dir": "logs", "vars": {"emit": ["emit.py"]}, "scopes": {
                "na": nsc(narm("hit", "--only a.txt"), narm("hit2", "--only a.txt"),
                          {"id": "whole", "patch": "plants/a.patch", "case": "w"}),
                "nb": nsc(narm("nothing", "--only z.txt")),
                "nc": nsc(narm("lax", "--only-lax z.txt")),
                "nd": nsc(narm("skips", "--only b.txt")),
                "ne": {"cases": ["a", "b"], "case_cmd": f"{py} only {{case}}.txt", "expected": 2,
                       "plants": [narm("cc", "--only a.txt", case="a")]}}}

            def narm_run(scope, task, m=None):
                r_ = redarm(m or nman, scope, nroot, task, 4, box="SELFBOX", record=False, clean="fresh")
                lg = nroot / "logs" / f"{task}.{scope}.redarm.log"
                return r_, lg.read_text(encoding="utf-8") if lg.is_file() else ""

            def nswap(fn_name, mutant, call):                # one mutant of this runner, put back whatever happens
                real = globals()[fn_name]
                globals()[fn_name] = mutant
                try:
                    return call()
                finally:
                    globals()[fn_name] = real

            r, nlog = narm_run("na", "N1")
            arms = r["data"]["arms"]
            check("a plant's `args`: its arm runs its case's command with them added, and goes RED; a plant with a `case` "
                  "and no `args` runs that case whole, as before - the campaign GO",
                  not r["failures"] and arms == {"hit": "RED", "hit2": "RED", "whole": "RED"}
                  and "only a.txt b.txt --only a.txt" in nlog
                  and any(x.startswith("na · plant hit (case w --only a.txt) · RED") for x in r["lines"])
                  and any(x.startswith("na · plant whole (case w) · RED") for x in r["lines"]), (arms, r["lines"], r["failures"]))
            check("... two plants with one `args`: their narrowed command's own clean runs once, with no plant, in its own copy, "
                  "its line after the scope's clean - GO with its passes named",
                  nlog.count("na · clean (case w --only a.txt) · a fresh scratch copy") == 1
                  and [x.split(" · ")[1] for x in r["lines"]][:2] == ["clean", "clean (case w --only a.txt)"]
                  and any(x.startswith("na · clean (case w --only a.txt) · GO (1 passed") for x in r["lines"])
                  and r["data"]["narrowed"] == {"clean (case w --only a.txt)": None}, (nlog[-1500:], r["lines"]))
            r, _l = narm_run("nb", "N2")
            check("... a strict filter on nothing (a name it lacks): its own clean is NO-GO with no plant - the plant an "
                  "ERROR, never a red, the campaign NO-GO and ended there",
                  r["data"]["arms"].get("nothing") in ("ERROR", "NOT RUN", "STOPPED") and r["data"]["red"] == 0
                  and any(f.startswith("clean (case w --only z.txt): its narrowed command") for f in r["failures"])
                  and r["data"]["ended"] == "clean (case w --only z.txt)", (r["lines"], r["failures"], r["data"]["arms"]))
            r, _l = narm_run("nc", "N3")
            check("... a lax filter that selects nothing: its clean is GO by its own word over zero checks - read as zero "
                  "passed, so NO-GO: a narrowed clean counts only GO with at least one check",
                  r["data"]["red"] == 0 and any("--only-lax z.txt" in f and "zero passed" in f for f in r["failures"]),
                  (r["lines"], r["failures"]))
            check("narrow_why: GO with no pass, a crash, an arm that errored or never ran - each a reason; GO with a pass - none",
                  narrow_why(None, {"verdict": "GO", "passed": 0, "reasons": []}, "x") is not None
                  and narrow_why(None, {"verdict": "GO", "passed": 2, "reasons": [], "crashed": "exit 0xC0000005"}, "x")
                  and narrow_why("its case ...", None, "x") and narrow_why(None, None, "x")
                  and narrow_why(None, {"verdict": "GO", "passed": 1, "reasons": []}, "x") is None)
            for sc_, task_ in (("nb", "N2m"), ("nc", "N3m")):
                rm, _l = nswap("narrow_cmds", lambda _armed: [], lambda: narm_run(sc_, task_))
                plant_(f"narrow_clean_unread ({sc_}): a narrowed red read without its own clean - the filter on nothing "
                       f"reads RED under it", rm["data"]["red"] == 1 and not rm["failures"], (rm["lines"], rm["failures"]))
            r, _l = narm_run("nd", "N4")
            check("... a filter that skips the planted check: GREEN, so NO-GO - never a red",
                  r["data"]["arms"].get("skips") == "GREEN" and any("plant skips" in f and "stayed GO" in f
                                                                     for f in r["failures"]), (r["lines"], r["failures"]))
            r, nlog = narm_run("ne", "N5")
            check("... on a scope whose cases share a `case_cmd`: `args` added to it, `{case}` filled - RED, its clean GO",
                  not r["failures"] and r["data"]["arms"] == {"cc": "RED"} and "only {case}.txt --only a.txt" in nlog
                  and nlog.count("ne[a] · exit=0") == 2 and "ne[b] · exit=0" in nlog, (r["lines"], nlog[-800:]))
            check("with_args: a `cases` entry, else the `case_cmd`; no `args` - the entry itself",
                  with_args({"cases": {"w": "x"}}, "w", "--only F")["cases"] == {"w": "x --only F"}
                  and with_args({"cases": ["w"], "case_cmd": "y {case}"}, "w", "--only F")["case_cmd"] == "y {case} --only F"
                  and with_args(nman["scopes"]["na"], "w", None) is nman["scopes"]["na"])
            check("arm_waves: each narrowed command's clean submitted first in the plant wave; arm_stops: a narrowed clean "
                  "not GO ends the campaign, GO goes on",
                  arm_waves([(0, None), (1, {"id": "a"}), (3, {"clean_of": ("w", "x")})])
                  == [[(0, None)], [(3, {"clean_of": ("w", "x")}), (1, {"id": "a"})]]
                  and arm_stops(3, (None, {"verdict": "NO-GO", "reasons": []}), True)
                  and not arm_stops(3, (None, {"verdict": "GO", "reasons": []}), True))
            bad_ = lambda p: blocked({"scopes": {"s": {"cases": ["c"], "case_cmd": "x {case}", "plants": [p]}}}).get("s", "")  # noqa: E731
            check("`args` with no `case`, empty, or beside a plant's own `cmd`: its scope blocked, named",
                  all("`args` is a non-empty string" in bad_(p) for p in (
                      {"id": "p", "patch": "q.patch", "args": "--only A"}, {"id": "p", "patch": "q.patch", "case": "c", "args": " "},
                      {"id": "p", "patch": "q.patch", "cmd": "y", "args": "--only A"}))
                  and not bad_({"id": "p", "patch": "q.patch", "case": "c", "args": "--only A"}), bad_({"id": "p", "patch": "q.patch"}))
            moved_ = json.loads(json.dumps(nman))
            moved_["scopes"]["na"]["plants"][0]["args"] = "--only b.txt"
            check("`args` defines a plant, never the scope's pass (M1-T77's rule): the pass key, the suite, the check and the "
                  "copy key unmoved when it moves - the plant's own reach entry moved",
                  all(f(moved_) == f(nman) for f in (
                      lambda m: fingerprint(m, "na", nroot, visible_files(nroot, m, nroot / "logs")),
                      lambda m: suite_hash(m, "na", nroot, nroot / "logs"), lambda m: check_key(m, "na"),
                      lambda m: copy_key(m["scopes"]["na"])))
                  and reach_entry(moved_["scopes"]["na"]["plants"][0]) != reach_entry(nman["scopes"]["na"]["plants"][0]))
            check("list shows a plant's `args` beside its case",
                  any("hit: case w --only a.txt" in x for x in cmd_list(nman)["lines"]), cmd_list(nman)["lines"])
            ce = campaign_eta(nman, "na", nroot, 4, "SELFBOX", nroot / "logs", "fresh")
            check("--eta: the narrowed command's clean priced once beside the plants it serves",
                  ce["run"] == 5 and "1 narrowed clean(s) + 3 plant(s)" in ce["line"], ce)
            r, nlog = narm_run("na", "N6", m={"logs_dir": "logs", "vars": {"emit": ["emit.py"]},
                                              "scopes": {"na": nsc({"id": "whole", "patch": "plants/a.patch", "case": "w"})}})
            check("a manifest with no `args`, read as before: no narrowed clean, the clean and the plant alone",
                  not r["failures"] and r["data"]["narrowed"] == {} and "clean (case" not in nlog
                  and [x.split(" · ")[1] for x in r["lines"]] == ["clean", "plant whole (case w)"], r["lines"])
            # -- G3 · the copy record (M1-D8, the lead at M1-V6: « One clean copy, once »): a check with no pass runs
            # shard: joins G2 · a faster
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
                  and rec1.get("copy") == {"entry": copy_key(dman["scopes"]["dc"]), "rules": copy_rules(), "case": None}
                  and r2["data"]["clean"] == "PROVEN" and "a copy passed for D1 " in r2["lines"][0]
                  and r2["data"]["red"] == 1 and not r2["failures"], (r1["lines"], rec1, r2["lines"]))
            # M1-D14: a whole pass on these bytes spares the clean copy with no copy record; each arm's copy is compared
            bare = lambda task, m=None: swap("copy_proof", lambda *_a, **_k: None, lambda: darm("dc", task, m=m, record=False))   # noqa: E731
            rm = bare("D2m")
            check("a whole pass and no copy record: the plant only, its copy compared, its red asked for its failing check",
                  rm["data"]["clean"] == "PROVEN" and rm["data"]["red"] == 1 and not rm["failures"]
                  and "1 keyed file(s) compared in each arm's copy, no clean copy run · no copy record" in rm["lines"][0]
                  and "its failing check must be the plant's own" in rm["lines"][1], rm["lines"])
            ce = lambda: swap("copy_proof", lambda *_a, **_k: None, lambda: campaign_eta(     # noqa: E731
                dman, "dc", droot, 2, "SELFBOX", droot / "logs", "record", all_plants=True))
            ce1 = swap("fingerprint", lambda m, n, r, v, t_=None, was=None, real=fingerprint: real(m, n, r, v, t_ or dtool, was), ce)
            check("... and --eta reads it the same: one arm, no clean copy", ce1["run"] == 1 and "the clean copy" not in ce1["line"],
                  ce1["line"])
            rm = swap("spared", lambda proof, copied: proof if copied else None, lambda: bare("D2o"))
            plant_("the rule before M1-D14, a pass that counts beside a copy record alone: red - the clean copy runs again",
                   rm["lines"][0] == "dc · clean · GO", rm["lines"])
            check("the plants' cases green, not the whole scope: spared beside a copy record alone, as before M1-D14",
                  spared(("T", "t", ["x"]), None) is None and spared(("T", "t", ["x"]), ("D1", "t")) == ("T", "t", ["x"])
                  and spared(None, ("D1", "t")) is None)
            real_sc = scratch_copy

            def off_copy(edit):                          # a copy that is not the tree: `edit` on the one file the pass is keyed on
                def go(src, dest, *a_, **k_):
                    how_ = real_sc(src, dest, *a_, **k_)
                    edit(Path(dest) / "ok.txt")
                    return how_
                return swap("scratch_copy", go, lambda: darm("dc", "D2x", record=False))
            for nm, edit_, want in (("lacks a keyed file", lambda f: f.unlink(), "its copy lacks ok.txt"),
                                    ("holds other bytes of one, a line end", lambda f: f.write_bytes(b"ok\r\n"),
                                     "its copy holds other bytes of ok.txt")):
                rm = off_copy(edit_)
                plant_(f"a copy that {nm}: NO-GO naming it, no clean copy run in its place",
                       any(want in f for f in rm["failures"]) and rm["data"]["red"] == 0 and rm["data"]["errors"] == 1
                       and rm["data"]["clean"] == "PROVEN", (rm["failures"], rm["lines"]))
            check("failing_checks: libtest's failures and unittest's, each once; none named reads none", failing_checks(
                "failures:\n\nfailures:\n    age::a_b\n    age::a_b\n\nFAIL: test_x (m.T)\n") == ["age::a_b", "test_x (m.T)"]
                and failing_checks("nothing\n    plain words\n") == [])
            lone = lambda call: swap("clean_proof", lambda *_a, **_k: None, call)     # noqa: E731 - no pass stands: the copy record's
            stood_ = lambda r: str(r["nogo"]).startswith("no pass of")                 # noqa: E731   own case - found, nothing runs
            dn = qcopy(dman)
            dn["scopes"]["dc"]["note"] = "a note is no new check"
            check("... a note's wording is no new check: still the plants only", darm("dc", "D2n", m=dn, record=False)["data"]["clean"]
                  == "PROVEN")
            de = qcopy(dman)
            de["scopes"]["dc"]["timeout_s"] = 77
            plant_("the check's definition edited: the copy record of the entry before stands aside, one clean copy runs",
                   darm("dc", "D2e", m=de, record=False)["lines"][0] == "dc · clean · GO")
            rm = swap("copy_rules", lambda keep=(): "0" * 16, lambda: lone(lambda: darm("dc", "D2r", record=False)))
            plant_("the copy rules changed, no pass standing: every copy record stands aside, one clean copy runs",
                   rm["lines"][0] == "dc · clean · GO" and stood_(lone(lambda: darm("dc", "D2q", record=False))), rm["lines"])
            # cause 2 · the copy record keyed on what a clean copy runs: a plant added, `paths` or `expected` moved
            # keep it; a command, a case or the copy rules changed lose it (the last is the plant above)
            real_ck = copy_key

            def recut(edit, task, key=None):             # a campaign of the edited entry, no pass on these bytes (M1-D14);
                dv, saved_v = json.loads(json.dumps(dman)), drecs.read_bytes()   # under `key`, the record it stands on is seeded by that key
                edit(dv["scopes"]["dc"])
                try:
                    def go():
                        if key:
                            darm("dc", task + "s", how="fresh")   # a clean copy run and recorded
                        return lone(lambda: darm("dc", task, m=dv, record=False))
                    return swap("copy_key", key, go) if key else go()
                finally:
                    drecs.write_bytes(saved_v)

            def grown(sc):                               # a plant added, a path given, `expected` stated
                sc["plants"] = sc["plants"] + [{"id": "bug2", "patch": "plants/ok.patch"}]
                sc["paths"], sc["expected"] = sc["paths"] + ["emit.py"], 1
            rk = recut(grown, "D2k")
            check("the copy key (cause 2): a plant added, a path given and `expected` stated keep the copy record - no "
                  "clean copy runs, the scope's own pass asked for", stood_(rk), rk["lines"])
            rm = recut(grown, "D2km", key=entry_key)
            plant_("a copy record keyed on the whole entry (`entry_key`): a plant added loses it, one clean copy runs again",
                   rm["lines"][0] == "dc · clean · GO", rm["lines"])
            rc_ = recut(lambda sc: sc.update(cmd=sc["cmd"] + " 0"), "D2c")
            check("... a command changed loses it: one clean copy runs", rc_["lines"][0] == "dc · clean · GO"
                  and not rc_["failures"], rc_["lines"])
            rm = recut(lambda sc: sc.update(cmd=sc["cmd"] + " 0"), "D2cm",
                       key=lambda s: real_ck({k: v for k, v in s.items() if k not in ("cmd", "case_cmd", "cases_cmd")}))
            plant_("a copy key that drops the commands: a command changed reads the copy record of another check",
                   stood_(rm), rm["lines"])
            ks = {"cmd": "c", "cases": ["x"], "case_cmd": "c {case}", "scratch_include": ["a"], "seed": ["b"], "cwd": ".",
                  "timeout_s": 9, "plants": [{"id": "p"}], "paths": ["p"], "expected": 1, "note": "n", "arms_at_once": 1}
            moved = [k for k in ks if k not in COPY_ASIDE + ("note", "arms_at_once")]
            alt = {"cmd": "d", "cases": ["x", "y"], "case_cmd": "d {case}", "scratch_include": ["z"], "seed": ["z"],
                   "cwd": "t", "timeout_s": 10}

            def keys_hold(fn):                           # what moves the key, what does not
                return (all(fn(ks) == fn(dict(ks, **{k: v})) for k, v in
                            (("plants", []), ("paths", ["q"]), ("expected", 2), ("note", "m"), ("arms_at_once", 3)))
                        and all(fn(ks) != fn(dict(ks, **{k: alt[k]})) for k in moved))
            check("... each command, `cases`, `scratch_include`, `seed`, `cwd` and `timeout_s` moves the key; the plants, "
                  "`paths`, `expected`, a note and the schedule do not", keys_hold(copy_key))
            plant_("a copy key that drops `cases`: a case changed would keep the copy record",
                   not keys_hold(lambda s: real_ck({k: v for k, v in s.items() if k != "cases"})))
            plant_("a copy key that drops `scratch_include`: what the copy carries changed would keep the record",
                   not keys_hold(lambda s: real_ck({k: v for k, v in s.items() if k != "scratch_include"})))
            # F-1 of M1-V6: a scope GO on the tree and red in a copy - its no-op plant must never read RED
            t0_ = run_scopes(dman, ["blind"], droot, "D3", 1, box="SELFBOX", anchor=False, tool=dtool)
            rm = swap("copy_lacks", lambda *_a, **_k: None, lambda: darm("blind", "D4m", record=False))
            blc = darm("blind", "D4c", how="fresh", record=False)
            bl1, bl2 = darm("blind", "D4"), darm("blind", "D5", how="auto")
            plant_("an arm whose copy is not compared: red - the no-op plant reads RED by the copy alone",
                   rm["data"]["red"] == 1 and not rm["failures"] and bl1["data"]["red"] == 0, rm["lines"])
            check("... a fresh clean copy of it (--with-clean): NO-GO, the copy alone named red", blc["data"]["clean"] == "NO-GO"
                  and blc["data"]["red"] == 0 and any("the copy alone is red" in f for f in blc["failures"]), blc["failures"])
            bfp = fingerprint(dman, "blind", droot, visible_files(droot, dman, droot / "logs"), dtool)
            bls, blf = loop_checks(dman, droot, "D6", 1, "SELFBOX", droot / "verify.json", block=None, changed=[],
                                   mchanges={"blind": "changed"}, fresh={"blind": ("D3", "t", bfp)}, tool=dtool)
            bsw = moved_sweep(dman, droot, "D6s", 1, box="SELFBOX", tool=dtool)
            check("a scope GO on the tree and red in a copy: `--redarm`, the sweep's mode, the claim's plant check and the "
                  "sweep each end NO-GO on the file the copy lacks, the no-op plant not counted - at the first campaign and the next",
                  not t0_["failures"] and all(b["data"]["red"] == 0 and b["data"]["errors"] == 1 and any(
                      "its copy lacks data/x.txt" in f for f in b["failures"]) for b in (bl1, bl2))
                  and any(x.startswith("redarm blind: ") and "lacks data/x.txt" in x for x in blf)
                  and not any("plant noop · RED" in x for x in bls)
                  and bool(bsw["failures"]) and "plants RED 0" in bsw["counts"],
                  (t0_["failures"], bl1["failures"], bl2["failures"], blf, bsw["counts"]))
            # the copy record keyed too wide: each planted record must leave the clean copy to run
            dk = qcopy(dman)
            dk["scopes"]["dk"] = dict(dman["scopes"]["dc"])
            ek, saved_d = copy_key(dk["scopes"]["dk"]), drecs.read_bytes()

            def wide(box_, ent, case_, rules_, clean_="GO"):
                with open(drecs, "a", encoding="utf-8") as fh:
                    fh.write(json.dumps({"ts": "2999-01-01T00:00:00", "task": "WIDE", "mode": "redarm", "box": box_, "scopes": {
                        "dk": {"plants": {"bug": "RED"}, "verdict": "GO", "clean": clean_,
                               "copy": {"entry": ent, "rules": rules_, "case": case_}}}}) + "\n")
                try:
                    return lone(lambda: darm("dk", "D8w", m=dk, record=False))
                finally:
                    drecs.write_bytes(saved_d)

            check("... a copy record keyed right stands: no clean copy runs", stood_(wide("SELFBOX", ek, None, copy_rules())))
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
            old_k = entry_key(dk["scopes"]["dk"])          # a record written before cause 2: keyed on the whole entry
            check("... a copy record written under the older key (`entry_key`, the entry as it reads now) reads as before: "
                  "no clean copy runs", old_k != ek and stood_(wide("SELFBOX", old_k, None, copy_rules())))
            r = swap("copy_keys", lambda s: (copy_key(s),), lambda: wide("SELFBOX", old_k, None, copy_rules()))
            plant_("a reader of the new key alone: a copy record written under the older key is lost, one clean copy runs again",
                   r["lines"][0] == "dk · clean · GO", r["lines"])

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
            # shard: joins G2 · a faster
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
            m5, _sp = swap("arm_stops", lambda i, res, *_c: False, lambda: qarm("seq", "Q22m", m=g5, record=False))
            plant_("N-12: the arm ends at the first plant that stays GREEN, naming it - the plants after it never armed; an "
                   "arm that goes on past it: red", r5["data"]["green"] == 1 and r5["data"]["red"] == 0
                   and r5["data"]["unarmed"] == 2 and r5["data"]["ended"] == "blind"
                   and any("the campaign ended here, 2 plant(s) not armed" in f for f in r5["failures"])
                   and sum("not armed: the campaign ended at plant blind" in x for x in r5["lines"]) == 2
                   and m5["data"]["red"] == 2 and not m5["data"]["unarmed"], (r5["lines"], r5["failures"], m5["lines"]))
            # -- G5b · cause 3: every armed function plant lands in a throwaway copy before any arm - one that cannot land
            # shard: joins G5 · planted bugs
            # refuses the campaign, named with its command's output, nothing armed or recorded (an anchor found twice lands,
            # as `swap` lands it); a campaign that ends stops the arms still running, each named `stopped`, never a verdict
            g5b = qcopy(g5)
            g5b["scopes"]["lf"] = {"cmd": f"{py} check data.txt 0.5", "plants": [
                {"id": "lands", "patch": "{python} -S -c \"open('data.txt', 'a').write('BUG')\""},
                {"id": "twice", "patch": "{python} -S -c \"t = open('dup.txt').read(); "
                                         "open('dup.txt', 'w').write(t.replace('ok', 'BUG', 1))\""},
                {"id": "lost", "patch": "{python} -S -c \"import sys; sys.exit('plant cannot land: ANCHOR is not in data.txt')\""}]}
            n0b = qrecs.read_bytes() if qrecs.exists() else b""
            rl, spl = qarm("lf", "Q22l", m=g5b)
            logl = (qroot / "logs" / "Q22l.lf.redarm.log").read_text(encoding="utf-8")
            ml, _sp = swap("land_plants", lambda *_a, **_k: ({}, 0), lambda: qarm("lf", "Q22lm", m=g5b, record=False))
            plant_("cause 3: a function plant that cannot land refuses the campaign NO-GO before any arm - named with its "
                   "command's output, no arm, no record, the landing's line in the log; an anchor found twice lands; a runner "
                   "that lands nothing first arms it: red",
                   rl["failures"] and rl["data"]["unlanded"] == ["lost"] and rl["data"]["landed"] == 3
                   and any(f.startswith("plant lost cannot land: the plant's command exited 1") and
                           "plant cannot land: ANCHOR is not in data.txt" in f for f in rl["failures"])
                   and not spl and "a fresh scratch copy" not in logl and "landing: 3 function plant(s)" in logl
                   and "2 land, 1 cannot" in logl and (qrecs.read_bytes() if qrecs.exists() else b"") == n0b
                   and ml["data"].get("errors") == 1, (rl["lines"], rl["failures"], spl, logl[-600:], ml["lines"]))
            hang = (qroot.parent / "hang").as_posix()            # outside every copy: an arm that runs to its end writes it
            slow_cmd = f"{py} hang {hang}.pid {hang}.done 4"      # MV-6: the clean arm ends before any plant arm starts,
            g5b["scopes"]["hs"] = {"cmd": f"{py} check data.txt", "plants": [   # so two slow plants are what the end stops
                {"id": "blind", "patch": "plants/x.patch",   # GREEN once both slow arms' commands are up: it stops live groups
                 "cmd": "{python} -S -c \"import glob, time; e = time.time() + 20; [time.sleep(0.02) for _ in iter(lambda: "
                        f"len(glob.glob('{hang}.pid.*')) < 2 and time.time() < e, False)]; print('checks=1 failed=0'); "
                        "print('=== GO ===')\""},
                {"id": "slow", "patch": "plants/data.patch", "cmd": slow_cmd},
                {"id": "slow2", "patch": "plants/data.patch", "cmd": slow_cmd}]}
            rh, _sp = qarm("hs", "Q22h", m=g5b, record=False)
            ran_on = Path(hang + ".done").exists()
            pids = [int(p.name.rsplit(".", 1)[1]) for p in qroot.parent.glob("hang.pid.*")]
            Path(hang + ".done").unlink(missing_ok=True)
            for p_ in qroot.parent.glob("hang.pid.*"):
                p_.unlink()
            mh, _sp = swap("cut_arms", lambda _p: None, lambda: qarm("hs", "Q22hm", m=g5b, record=False))
            plant_("cause 3: a campaign that ends stops the arms still running - their groups gone, the two slow plants "
                   "each named `stopped: the campaign ended at plant blind`, no red, the clean arm GO before them (MV-6); "
                   "a runner that lets them run on: red",
                   rh["data"]["green"] == 1 and rh["data"]["red"] == 0 and rh["data"]["clean"] == "GO"
                   and rh["data"]["stopped"] == ["slow", "slow2"] and not ran_on and len(pids) == 2 and all(map(gone, pids))
                   and all(any(x.startswith(f"hs · plant {k} · stopped: the campaign ended at plant blind") for x in rh["lines"])
                           for k in ("slow", "slow2"))
                   and any("the campaign ended here, 2 arm(s) stopped" in f for f in rh["failures"])
                   and Path(hang + ".done").exists(), (rh["lines"], rh["failures"], ran_on, pids, mh["lines"]))
            def cut_one():                               # three sleepers in their own groups: an arm of copy A, an arm of
                cmd_ = [sys.executable, "-S", "-c", "import time; time.sleep(30)"]      # copy B, one this run did not start
                ps_ = [subprocess.Popen(cmd_, stdin=subprocess.DEVNULL, **new_group()) for _k in range(3)]
                try:
                    tagged = [live_add(started_in(ps_[0], qroot.parent / "cutA")), live_add(started_in(ps_[1], qroot.parent / "cutB"))]
                    cut_arms([qroot.parent / "cutA"])
                    late = subprocess.Popen(cmd_, stdin=subprocess.DEVNULL, **new_group())
                    took = live_add(started_in(late, qroot.parent / "cutA"))
                    stop_tree(late)
                    return tagged, [x.poll() is None for x in ps_], took
                finally:
                    for x in ps_:
                        stop_tree(x)
                        live_drop(x)
                    with LIVE_LOCK:
                        CUT.difference_update({arm_key(qroot.parent / "cutA"), arm_key(qroot.parent / "cutB"), "x"})
            ct = cut_one()
            mc = swap("arm_key", lambda _p: "x", cut_one)
            plant_("cause 3: the stop reaches only the arms its campaign ended - the arm of copy A stopped, the arm of another "
                   "copy and a process this run did not start still running, no command starts in A after it; a stop keyed "
                   "on no copy: red", ct == ([True, True], [False, True, True], False) and mc[1][1] is False, (ct, mc))
            want5 = "exit 0xC0000005" if os.name == "nt" else "signal 9 SIGKILL"
            r5, _sp = qarm("dies", "Q23", m=g5, record=False)
            m5, _sp = swap("crash_of", lambda rc: None, lambda: qarm("dies", "Q23m", m=g5, record=False))
            plant_(f"crash_reads_red: a plant arm that died of a native fault ({want5}) is an ERROR, never a red; a runner "
                   "blind to the crash: red", r5["data"]["red"] == 0 and r5["data"]["errors"] == 1
                   and any(f"died of a native fault ({want5}) - a crash, not its checks' verdict" in f for f in r5["failures"])
                   and m5["data"]["red"] == 1, (r5["failures"], m5["lines"]))
            (qroot / "crash.now").write_text("", encoding="utf-8")
            try:
                d1 = json.loads(json.dumps(g5))           # one arm at a time: the clean arm crashes first and ends the
                d1["scopes"]["dies"]["arms_at_once"] = 1  # campaign - side by side, the plant's crash may stop it (cause 3)
                r5, _sp = qarm("dies", "Q24", m=d1, record=False)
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
            # shard: joins E ·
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
                  rep["data"]["first_try"] == 4 and rep["data"]["tasks"] == 4 and "BOXA 11 s" in rep["counts"]
                  and "BOXB 2 min" in rep["counts"] and "loops per task 1.67" in rep["counts"], rep["counts"])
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
                  "BOXC 15 s" in rep["counts"], rep["counts"])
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
                                     ("prices the per-case term", [bl(110.0, 420, 0.0)], "2 min     2 min   +0.0%"),
                                     ("refuses an oversubscribed box", [bl(400.0, 400, 50.0)], "OUT OF RANGE"),
                                     ("names a missing load sample", [bl(999.0, 420, None)], "NO LOAD SAMPLE"),
                                     ("skips a different scope set", [bl(999.0, 400, 4.0, scopes=2)], "SCOPE SET DIFFERS")):
                check(f"budget {name}", want in "\n".join(budget_lines(bman2, "B", rows)[2:-1]))
            check("budget: inside the band is not flagged", "OVER BAND" not in "\n".join(budget_lines(bman2, "B", [bl(112.0, 400, 4.0)])))
            check("budget: an unmeasured box says so", "no budget measured" in budget_lines(bman2, "OTHER", [bl(1.0, 1, 1.0)])[0])
            check("budget: the normalised seconds beside the raw (104 s at load 4 of 8, k 0.08: 100.0)",
                  "     2 min     2 min     2 min   +0.0%" in "\n".join(budget_lines(bman2, "B", [bl(104.0, 400, 4.0)])))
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
            # shard: joins I ·
            def idle_rep(loops, budget):              # loops: (seconds, load); box BOXN, 8 CPUs, the default k
                (rlogs / "loop_times.jsonl").write_text("".join(json.dumps(dict(
                    own, box="BOXN", ts=f"2999-05-{i + 1:02d}T00:00:00", seconds=s, load=ld,
                    scopes={"a": {"passed": 1, "failed": 0, "skipped": 0, "seconds": s}})) + "\n"
                    for i, (s, ld) in enumerate(loops)), encoding="utf-8")
                return cmd_report(rman, tmp / "rep", budget=budget)
            busy = [(10.0, 8.0)] * 3                  # 10 s at load 8 of 8 CPUs: 10 / 1.15 = 8.70 s at an idle box
            rep = idle_rep(busy, 9.5)
            check("report: the complete loop's median raw and at an idle box, per box; the slowest scopes both ways",
                  "BOXN 10 s (8.70 s idle)" in rep["counts"] and any("a 10 s (8.70 s idle)" in ln for ln in rep["lines"])
                  and any(ln.startswith("BOXN: at an idle box") and "k 0.15 (default" in ln for ln in rep["lines"]),
                  (rep["counts"], rep["lines"]))
            check("report: a loop over the budget raw, under it at an idle box - no TR", rep["data"]["tr"] == [], rep["lines"])
            raw_tr = swap_("norm_factor", lambda r, man, box=None: 1.0, lambda: idle_rep(busy, 9.5))["data"]["tr"]
            plant_("the TR line reading the raw seconds: red - a loaded 10 s loop fires a 9.5 s budget", raw_tr == ["BOXN"], raw_tr)

            # item 3 (M1-T79): one formatter for every duration a person reads; the records and `--json` keep seconds
            dgrid = [(0.0, "0.00 s"), (2.39, "2.39 s"), (45.4, "45 s"), (59.0, "59 s"), (59.6, "1 min"), (60.0, "1 min"),
                     (89.0, "1 min"), (960.0, "16 min"), (3599.0, "1 h 00 min"), (3600.0, "1 h 00 min"),
                     (3900.0, "1 h 05 min"), (float("nan"), "n/a")]
            check("durations: 59 s, 60 s, 89 s, 3,599 s and 3,600 s (and the rest of the grid) in seconds under a minute, "
                  "minutes, hours and minutes - rounded half up",
                  [duration_text(s_) for s_, _w in dgrid] == [w_ for _s, w_ in dgrid], [duration_text(s_) for s_, _w in dgrid])
            plant_("a duration over a minute printed in seconds: red - the formatter's grid reads 60 s as `60.00 s`",
                   swap_("duration_text", lambda s_: f"{float(s_):.2f} s",
                         lambda: [duration_text(s_) for s_, _w in dgrid] != [w_ for _s, w_ in dgrid]))
            raw_min = re.compile(r"(?<![\d.])(\d+(?:\.\d+)?) s\b(?!/)")        # a figure in seconds that is a minute or more

            def over_minute(rep_):
                return [m_.group(0) for ln in [rep_["counts"]] + list(rep_["lines"]) for m_ in raw_min.finditer(ln)
                        if float(m_.group(1)) >= 60]
            long_rep = idle_rep([(95.0, 0.0)] * 3, 50)
            check("durations: the report's counts line and every line beside it - a 95 s loop read in minutes, a budget "
                  "table likewise; no figure of a minute or more left in seconds",
                  "BOXN 2 min (2 min idle)" in long_rep["counts"] and over_minute(long_rep) == []
                  and "budget 50 s" in "\n".join(long_rep["lines"])
                  and over_minute({"counts": "", "lines": budget_lines(bman2, "B", [bl(104.0, 400, 4.0)])}) == [],
                  (long_rep["counts"], over_minute(long_rep)))
            plant_("the report printing a 95 s loop in raw seconds: red - the scan finds it",
                   over_minute(swap_("duration_text", lambda s_: f"{float(s_):.2f} s", lambda: idle_rep([(95.0, 0.0)] * 3, 50)))
                   != [])
            same_txt = idle_rep([(10.0, 0.0)] * 3, 9.996)           # 10 s and a 9.996 s budget both print `10 s`
            check("durations: a budget compared on the seconds, never on the rounded text - a 10 s loop over a 9.996 s budget "
                  "still fires the TR line though both read `10 s`",
                  same_txt["data"]["tr"] == ["BOXN"] and "against the --budget 10 s: raw OVER" in "\n".join(same_txt["lines"]),
                  (same_txt["data"], same_txt["lines"]))

            def against(rep_, budget):               # N-17: each complete loop on a line of its own, against the budget
                return [ln for ln in rep_["lines"] if ln.startswith("BOXN: T1 ") and " raw · " in ln
                        and f" idle · budget {duration_text(budget)} - " in ln]
            check("report --budget: each complete loop printed against it, raw and normalised, its verdict on the "
                  "normalised (10 s at load 8 of 8: 8.70 s idle, under 9.5 s); the median line too",
                  len(against(rep, 9.5)) == 3 and all(ln.endswith("10 s raw · 8.70 s idle · budget 9.50 s - under")
                                                      for ln in against(rep, 9.5))
                  and any("against the --budget 9.50 s: raw OVER, idle under" in ln for ln in rep["lines"]), rep["lines"])
            plant_("a run printed with no budget beside it - red, the loops' lines miss the budget",
                   len(against(swap_("run_line", lambda box, r, f, man, b: f"{box}: {r.get('task')} · {loop_total(r):.2f} s raw",
                                     lambda: idle_rep(busy, 9.5)), 9.5)) != 3)
            check("report with no --budget: no loop is printed against one", not any(
                " · budget " in ln for ln in idle_rep(busy, None)["lines"]))
            rep_o = idle_rep([(9.0, 0.0), (40.0, 20.0)], 9.5)
            check("report --budget: a loop the TR line does not count says why on its line",
                  any(ln.endswith("budget 9.50 s - not counted: load 20.0 > 8 cpus") for ln in rep_o["lines"])
                  and any(ln.endswith("9.00 s raw · 9.00 s idle · budget 9.50 s - under") for ln in rep_o["lines"]), rep_o["lines"])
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
                  rep["data"]["tr"] == [] and "BOXN 50 s (idle n/a)" in rep["counts"]
                  and any("TR: BOXN - no complete loop with a load sample" in ln for ln in rep["lines"]), rep["lines"])
            (rlogs / "loop_times.jsonl").write_text(json.dumps(dict(own, box="BOXN", seconds=10.0, load=8.0, seconds_norm=5.0))
                                                    + "\n" + json.dumps(dict(own, box="BOXN", seconds=10.0, load=8.0,
                                                                             seconds_norm=None)) + "\n", encoding="utf-8")
            rep = cmd_report(rman, tmp / "rep", budget=9.5)
            check("report: a record's own `seconds_norm` is read; a null one is not counted",
                  "BOXN 10 s (5.00 s idle)" in rep["counts"] and rep["data"]["tr"] == [], rep["counts"])

            # -- I3 · the two numbers v13 steers by (M1-D21): first-try on the claim run, a loop that read passes uncounted
            # shard: joins I ·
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
            bl_r = [ln for ln in rep["lines"] if ln.startswith("BOXR: V1 ") and " budget 1.00 s - " in ln]
            check("report: three forced loops over the budget fire the TR line; three loops that read passes after them "
                  "leave it firing, out of the median, each printed `not counted: read 1 of 1 scopes`; the forced loops "
                  "counted, graded OVER",
                  rep0["data"]["tr"] == ["BOXR"] and rep["data"]["tr"] == ["BOXR"]
                  and "BOXR 2.20 s (2.20 s idle)" in rep["counts"] and "read loops 3 (not counted)" in rep["counts"]
                  and len(bl_r) == 6 and sum(ln.endswith("budget 1.00 s - OVER") for ln in bl_r) == 3
                  and sum(ln.endswith("budget 1.00 s - not counted: read 1 of 1 scopes") for ln in bl_r) == 3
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

            # -- L2 · the arm owed (item 10, m1_contrat.md §14.5): a changed check landed at the claim, armed by the V's sweep
            ow_ = tmp / "owed"
            ow_.mkdir()
            (ow_ / "emit.py").write_text(EMIT, encoding="utf-8")
            (ow_ / "plant.py").write_text("import sys\nopen(sys.argv[1], 'w').write('BUG')\n", encoding="utf-8")
            (ow_ / "noop.py").write_text("pass\n", encoding="utf-8")
            (ow_ / "oa.py").write_text("ok\n", encoding="utf-8")
            fnp = lambda pid, s_="plant.py oa.py": {"id": pid, "patch": f"{{python}} -S {s_}", "targets": ["oa.py"]}  # noqa: E731
            ow_man = {"logs_dir": "logs", "anchor": "anchor.json", "vars": {"emit": ["emit.py"]},
                      "skip_classes": [{"match": ["emit.py", "plant.py", "noop.py", "verify.json"], "reason": "fixture"}],
                      "scopes": {"oa": {"cmd": f"{py} check oa.py", "paths": ["oa.py"], "plants": [fnp("p1")]}}}
            ow_mf = ow_ / "verify.json"

            def ocli(*args, m=None):
                ow_mf.write_text(json.dumps(m or ow_man), encoding="utf-8")
                out = io.StringIO()
                with contextlib.redirect_stdout(out):
                    rc = main(["--manifest", str(ow_mf), "--root", str(ow_), "--no-progress"] + list(args))
                return rc, out.getvalue()
            orecs = lambda: [json.loads(x) for x in (ow_ / "logs" / "loop_times.jsonl").read_text(  # noqa: E731
                encoding="utf-8").splitlines() if x.strip()]

            def oguard(fn):                                   # a mutant's run: its records put back
                saved_o = (ow_ / "logs" / "loop_times.jsonl").read_bytes()
                try:
                    return fn()
                finally:
                    (ow_ / "logs" / "loop_times.jsonl").write_bytes(saved_o)
            ocli("oa", "--task", "T0")
            ocli("--redarm", "oa", "--task", "T0")                      # p1 RED: its own last arm on record
            ocli("start", "--task", "TA")                               # TA: the scope's check and p1 changed, p2 added
            ow_man["scopes"]["oa"].update(timeout_s=120, plants=[fnp("p1", "plant.py oa.py x"), fnp("p2")])
            real_cs = claim_split
            rc_ce, out_ce = ocli("oa", "--claim", "--task", "TA", "--eta")
            check("a claim's --eta prices the added plant and leaves the owed one unpriced, named",
                  rc_ce == 0 and "1 plant(s)" in out_ce and "1 arm(s) owed to the phase-closing V" in out_ce, out_ce[-400:])
            _rc, out_cem = swap_("claim_split", lambda *a_: ([], [], {}), lambda: ocli("oa", "--claim", "--task", "TA", "--eta"))
            plant_("`eta_owed_priced`: an estimate blind to the split - red, no owed arm named", "owed to the phase-closing V"
                   not in out_cem, out_cem[-300:])
            ra_m = oguard(lambda: swap_("claim_split", lambda s_, h_, *a_: (lambda r_: ([], r_[0] + r_[1], r_[2]))(
                real_cs(s_, h_, *a_)), lambda: (ocli("oa", "--claim", "--task", "TA9"), orecs()[-1])[1]))
            rc_oa, out_oa = ocli("oa", "--claim", "--task", "TA")
            ra = orecs()
            camp = next((r for r in ra[::-1] if r["mode"] == "redarm" and r["task"] == "TA"), {})
            check("a claim lands a changed check's plant and does not arm it: its line, ` · 0 owed · 1 arms owed` - two "
                  "numbers, never one - the record's `arm_owed`, no scope verdict OWED; GO (§14.5 (1), (2))",
                  rc_oa == 0 and "oa · arm owed: 1 plant(s) landed, not armed — the phase-closing V arms them (§8)" in out_oa
                  and " · 0 owed · 1 arms owed · " in out_oa and ra[-1].get("arm_owed") == {"oa": ["p1"]}
                  and ra[-1]["scopes"]["oa"]["verdict"] == "GO", out_oa[-600:])
            check("... and the plant it added in that same changed scope is armed in the task, RED, its campaign marked "
                  "`split` - an added plant is never owed", camp.get("claim") and camp.get("split")
                  and camp["scopes"]["oa"]["plants"] == {"p2": "RED"}, camp)
            _rc, out_v13 = oguard(lambda: swap_("claim_split", lambda s_, h_, *a_: (lambda r_: (r_[0] + r_[1], [], r_[2]))(
                real_cs(s_, h_, *a_)), lambda: ocli("oa", "--claim", "--task", "TA9")))
            plant_("`changed_armed`: v13's per-claim arm of a changed check - red, no arm owed line", "arm owed:" not in out_v13,
                   out_v13[-300:])
            plant_("`added_owed`: a claim that owes the plant it added - red, p2 in its `arm_owed`",
                   ra_m.get("arm_owed") != {"oa": ["p1"]}, ra_m.get("arm_owed"))
            got_add = real_cs({"plants": [fnp("p1"), fnp("p2")]}, Change.of({"plants": [fnp("p1"), fnp("p2")]},
                              {"plants": [fnp("p1", "plant.py oa.py x")]}), {}, {}, {}, {"bad": {}})
            check("claim_split: a scope that changed one plant and gained another arms the new one, owes the changed one",
                  got_add == (["p2"], ["p1"], {}), got_add)
            check("a plant that cannot land is the claim's NO-GO at once, never an arm owed",
                  real_cs({"plants": [fnp("p1")]}, Change.of({"plants": [fnp("p1")]}, {"plants": [fnp("p1", "x.py")]}),
                          {}, {}, {}, {"bad": {"p1": "it exited 2"}}) == ([], [], {"p1": "it exited 2"}))
            rc_v, out_v = ocli("--all", "--task", "TV")
            check("a complete-tier claim refuses while an arm is owed: the contract's line, each owed plant named, nothing "
                  "run (§14.5 (4))", rc_v == 1 and "=== NO-GO: 1 arms owed — python3 tools/pb/verify.py --redarm --moved "
                  "--task TV ===" in out_v and "oa · plant p1 · arm owed by TA" in out_v
                  and not any(r["task"] == "TV" for r in orecs()), out_v[-400:])
            _rc, out_vm = oguard(lambda: swap_("refuse_owed", lambda *a_, **k_: None, lambda: ocli("--all", "--task", "TV9")))
            plant_("`refusal_off`: a complete tier that ignores an owed arm - red, no refusal", "arms owed —" not in out_vm,
                   out_vm[-300:])
            rc_e, out_e = ocli("--redarm", "--moved", "--eta", "--task", "TV")
            check("--redarm --moved --eta prices the owed arms from each plant's own last arm, in §14.3's format",
                  rc_e == 0 and re.search(r"^arm owed: 1 plant\(s\) · ~[\d.]+ s — (basis: each plant's last arm|thin basis: "
                                          r"the scope's mean plant arm) on ", out_e, re.M) is not None, out_e[-400:])
            _rc, out_em = swap_("owed_arms", lambda *a_, **k_: {}, lambda: ocli("--redarm", "--moved", "--eta", "--task", "TV"))
            plant_("`sweep_blind`: a sweep that reads no owed arm - red, nothing priced", "arm owed: 1 plant" not in out_em,
                   out_em[-300:])
            rc_s, out_s = ocli("--redarm", "--moved", "--task", "TV")
            check("the V's sweep arms the owed plant with the moved ones, one line per owed plant, ` · 0 arms owed`; GO "
                  "(§14.5 (3))", rc_s == 0 and "oa · arm owed by TA: RED" in out_s
                  and re.search(r"^moved: .* · 0 arms owed$", out_s, re.M) is not None, out_s[-500:])
            rc_v2, out_v2 = ocli("--all", "--task", "TV")
            check("... after which the complete tier runs, ` · 0 arms owed`", rc_v2 == 0 and " · 0 arms owed · " in out_v2,
                  out_v2[-300:])
            ocli("start", "--task", "TB")                               # TB: p2's planting changed - it plants nothing now
            ow_man["scopes"]["oa"]["plants"][1] = fnp("p2", "noop.py")
            rc_b, out_b = ocli("oa", "--claim", "--task", "TB")
            rc_g, out_g = ocli("--redarm", "--moved", "--task", "TV2")
            sw = next(r for r in orecs()[::-1] if r["mode"] == "redarm" and r["task"] == "TV2")
            check("an owed plant the sweep reads GREEN: the sweep NO-GO, its line, the campaign's record charging the task "
                  "that left it owed (§14.5 (4), (6))", rc_b == 0 and rc_g == 1 and "oa · arm owed by TB: GREEN" in out_g
                  and sw["scopes"]["oa"].get("charged") == {"p2": "TB"}, out_g[-500:])
            orep = cmd_report(load_manifest(ow_mf), ow_)
            real_al = arms_line
            orep_m = swap_("arms_line", lambda *a_: (real_al(*a_)[0], set()), lambda: cmd_report(load_manifest(ow_mf), ow_))
            check("report: the `arms:` line - added, owed and deferred, swept, GREEN charged - and the charged task's first "
                  "try a miss (§14.5 (6), (7))", re.search(r"^arms: added 1 · owed 2 \(deferred ~[\d.]+ s\) · swept 2 · GREEN "
                                                            r"charged 1$", "\n".join(orep["lines"]), re.M) is not None
                  and orep["data"]["first_try"] < orep_m["data"]["first_try"], (orep["lines"][-3:], orep["data"]["first_try"]))
            plant_("`charge_dropped`: a report that ignores the charge - red, TB's first try counted a pass",
                   orep_m["data"]["first_try"] != orep["data"]["first_try"])
            ocli("start", "--task", "TC")                               # TC: a file the GREEN plant reaches moved
            (ow_ / "oa.py").write_text("ok\nC\n", encoding="utf-8")
            rc_c, out_c = ocli("oa", "--claim", "--task", "TC")
            check("a plant last read GREEN is armed by the next claim that touches it, never owed twice: NO-GO on it",
                  rc_c == 1 and "redarm oa:" in out_c and "arm owed:" not in out_c and not orecs()[-1].get("arm_owed"),
                  out_c[-500:])
            _rc, out_cm = oguard(lambda: swap_("plant_states", lambda *a_: {}, lambda: ocli("oa", "--claim", "--task", "TC")))
            plant_("`green_deferred`: a claim blind to a GREEN plant - red, the claim GO", "redarm oa:" not in out_cm,
                   out_cm[-300:])
            om = json.loads(json.dumps(ow_man))
            om["scopes"]["om"] = {"cmd": f"{py} check oa.py", "manual": "lane", "plants": [fnp("q")]}
            with open(ow_ / "logs" / "loop_times.jsonl", "a", encoding="utf-8") as fh_:
                fh_.write(json.dumps({"ts": stamp(), "task": "TX", "mode": "claim", "box": this_box(),
                                      "arm_owed": {"om": ["q"]}}) + "\n")
            sw_m = moved_sweep(om, ow_, "TV3", 1, box=this_box(), logs=ow_ / "logs")
            try:
                refuse_owed(om, ow_, "TV3")
                refused_ = ""
            except Refused as exc:
                refused_ = str(exc)
            check("a sweep that cannot arm an owed plant (a manual scope) names it, NO-GO, and the complete tier still "
                  "refuses - never a silent GO", any("om · arm owed by TX: cannot be armed here" in f for f in sw_m["failures"])
                  and sw_m["counts"].endswith(" · 1 arms owed") and refused_.startswith("1 arms owed — "),
                  (sw_m["failures"], sw_m["counts"], refused_))
            synth = [{"box": "B", "task": "T1", "mode": "claim", "arm_owed": {"oa": ["p1"]}},
                     {"box": "C", "task": "T2", "mode": "redarm", "scopes": {"oa": {"plants": {"p1": "RED"}}}}]
            check("owed_arms: another box's arm settles nothing here; a later RED on this box does",
                  swap_("green_recs", lambda _l: synth[::-1], lambda: owed_arms(ow_man, ow_, "B")) == {"oa": {"p1": "T1"}}
                  and swap_("green_recs", lambda _l: (synth + [dict(synth[1], box="B")])[::-1],
                            lambda: owed_arms(ow_man, ow_, "B")) == {})

            # -- L2c · a planting script many plants share, edited (M1-D45): owed unlanded at the claim, landed by the sweep
            sh_ = tmp / "shared"
            sh_.mkdir()
            (sh_ / "emit.py").write_text(EMIT, encoding="utf-8")
            pl_ = "import sys\nopen(sys.argv[1], 'w').write('BUG' + sys.argv[2])\n"
            (sh_ / "pl.py").write_text(pl_, encoding="utf-8")
            (sh_ / "own.py").write_text("import sys\nopen(sys.argv[1], 'w').write('BUG')\n", encoding="utf-8")
            for f_ in ("a", "c", "d"):
                (sh_ / f"{f_}.txt").write_text("ok\n", encoding="utf-8")
            spl = lambda pid, f_, s_, w_="": {"id": pid, "patch": f"{{python}} -S {s_} {f_}.txt {w_}".rstrip(),  # noqa: E731
                                              "targets": [f"{f_}.txt"]}
            sh_man = {"logs_dir": "logs", "anchor": "anchor.json", "vars": {"emit": ["emit.py"]},
                      "skip_classes": [{"match": ["emit.py", "pl.py", "own.py", "verify.json"], "reason": "fixture"}],
                      "scopes": {"sa": {"cmd": f"{py} check a.txt", "paths": ["a.txt"],
                                        "plants": [spl("p1", "a", "pl.py", "1"), spl("p2", "a", "pl.py", "2")]},
                                 "sb": {"cmd": f"{py} check c.txt", "paths": ["c.txt"], "plants": [spl("p3", "c", "pl.py", "3")]},
                                 "sc": {"cmd": f"{py} check d.txt", "paths": ["d.txt"], "plants": [spl("p4", "d", "own.py")]}}}
            sh_mf = sh_ / "verify.json"
            sh_mf.write_text(json.dumps(sh_man), encoding="utf-8")

            def scli(*args):
                out = io.StringIO()
                with contextlib.redirect_stdout(out):
                    rc = main(["--manifest", str(sh_mf), "--root", str(sh_), "--no-progress"] + list(args))
                return rc, out.getvalue()
            srecs = lambda: [json.loads(x) for x in (sh_ / "logs" / "loop_times.jsonl").read_text(  # noqa: E731
                encoding="utf-8").splitlines() if x.strip()]

            def sguard(fn):                                   # a mutant's run: its records put back
                saved_s = (sh_ / "logs" / "loop_times.jsonl").read_bytes()
                try:
                    return fn()
                finally:
                    (sh_ / "logs" / "loop_times.jsonl").write_bytes(saved_s)
            real_lp, lands = land_plants, []

            def counted(fn):                                  # how many plants the call lands
                lands.clear()
                return swap_("land_plants", lambda arms, *a_, **k_: (lands.extend(x["id"] for x in arms if fn_plant(x)),
                                                                     real_lp(arms, *a_, **k_))[1], fn)
            scli("sa", "sb", "sc", "--task", "S0")
            for sc_ in ("sa", "sb", "sc"):
                scli("--redarm", sc_, "--task", "S0")                   # each plant RED, its reach what it writes
            scli("start", "--task", "TD")                               # TD: one plant's line of the shared script edited
            (sh_ / "pl.py").write_text(pl_.replace("sys.argv[2]", "('X' if sys.argv[2] == '1' else sys.argv[2])"),
                                       encoding="utf-8")
            check("touched_plants: a function plant reached only through a script other plants run too is `shared`; one "
                  "whose own script moved is `own` (M1-D45)",
                  touched_plants(sh_man, sh_, ["pl.py"], {}) == {"sa": {"p1": "shared", "p2": "shared"}, "sb": {"p3": "shared"}}
                  and touched_plants(sh_man, sh_, ["own.py"], {}) == {"sc": {"p4": "own"}})
            rc_se, out_se = counted(lambda: scli("sa", "--claim", "--eta", "--task", "TD"))
            check("a claim's --eta names each scope the shared script reaches, owed, not landed, nothing priced for it - and "
                  "lands nothing itself", rc_se == 0 and "plants: sa · 0 arm(s) to run · 2 arm(s) owed to the phase-closing V, "
                  "not landed" in out_se and "plants: sb · 0 arm(s) to run · 1 arm(s) owed" in out_se and not lands,
                  (out_se[-500:], lands))
            _rc, out_sem = swap_("touched_plants", lambda *a_: {}, lambda: scli("sa", "--claim", "--eta", "--task", "TD"))
            plant_("`eta_touched_blind`: an estimate that reads only the manifest's changes - red, no owed scope named",
                   "plants: sa ·" not in out_sem, out_sem[-300:])
            real_tp = touched_plants
            sr_m = sguard(lambda: counted(lambda: swap_(
                "touched_plants", lambda *a_: {n: {i: "own" for i in d} for n, d in real_tp(*a_).items()},
                lambda: (scli("sa", "--claim", "--task", "TD9"), list(lands))[1])))
            plant_("`shared_landed`: a claim that lands every plant a shared script reaches - red, plants landed", sr_m != [],
                   sr_m)
            rc_sd, out_sd = counted(lambda: scli("sa", "--claim", "--task", "TD"))
            rs_ = srecs()[-1]
            check("a claim after an edit to a shared planting script lands nothing, names its plants `arm owed`, not landed, "
                  "per scope, the script named, ` · 0 owed · 3 arms owed`; the record's `arm_owed` and "
                  "`arm_owed_unlanded`; GO (M1-D45)",
                  rc_sd == 0 and not lands and "sa · arm owed: 2 plant(s) not landed — a planting script other plants share "
                  "moved (pl.py); the phase-closing V lands and arms them (§8)" in out_sd
                  and "sb · arm owed: 1 plant(s) not landed" in out_sd and " · 0 owed · 3 arms owed · " in out_sd
                  and rs_.get("arm_owed") == {"sa": ["p1", "p2"], "sb": ["p3"]} == rs_.get("arm_owed_unlanded")
                  and "landings" not in rs_, (out_sd[-700:], lands, rs_.get("arm_owed")))
            check("owed_unlanded: the sweep reads those plants as landed by it, never forced",
                  owed_unlanded(sh_man, sh_ / "logs", this_box()) == {"sa": {"p1", "p2"}, "sb": {"p3"}})
            rc_sf, out_sf = sguard(lambda: swap_("owed_unlanded", lambda *a_: {},
                                                 lambda: scli("--redarm", "--moved", "--task", "TV9")))
            plant_("`unlanded_forced`: a sweep that arms by force what no claim landed - red, p2 re-armed though its "
                   "landing reads the same", "sa · arm owed by TD: RED" in out_sf and "sa · arm owed by TD: VOUCHED" not in out_sf
                   and "sb · arm owed by TD: RED" in out_sf, out_sf[-500:])
            real_ra = redarm
            rc_sn, out_sn = sguard(lambda: swap_("redarm", lambda *a_, **k_: real_ra(*a_, **dict(k_, settle=())),
                                                 lambda: scli("--redarm", "--moved", "--task", "TV9")))
            plant_("`settle_dropped`: a sweep whose vouched owed plant writes no word - red, an arm still owed",
                   rc_sn == 1 and " · 1 arms owed" in out_sn, out_sn[-300:])
            rc_sw, out_sw = scli("--redarm", "--moved", "--task", "TV")
            check("the V's sweep lands the owed plants: the one whose writes moved re-armed RED, the others vouched by their "
                  "landing and settled - a scope with nothing to arm writes that word alone; ` · 0 arms owed`, GO",
                  rc_sw == 0 and "sa · arm owed by TD: RED" in out_sw and "sa · arm owed by TD: VOUCHED" in out_sw
                  and "sb · arm owed by TD: VOUCHED" in out_sw and re.search(r"^moved: .* · 0 arms owed$", out_sw, re.M)
                  and any(r.get("settled") and r["scopes"]["sb"]["plants"] == {"p3": "VOUCHED"} for r in srecs()),
                  out_sw[-700:])
            scli("start", "--task", "TE")                               # TE: p4's own script, which no other plant runs
            (sh_ / "own.py").write_text("import sys\nopen(sys.argv[1], 'w').write('BUG!')\n", encoding="utf-8")
            rc_te, out_te = scli("sa", "--claim", "--eta", "--task", "TE")
            check("a claim's --eta prices the landing it will run, on the scope's last landing here - never ~0.00 s on a call "
                  "that lands", rc_te == 0 and re.search(r"^plants: sc · landing: 1 function plant\(s\) \(~[\d.]+ s — basis: "
                                                         r"last landing of sc on ", out_te, re.M) is not None, out_te[-500:])
            _rc, out_tem = swap_("landing_est", lambda *a_: Est(0.0, "bound", "x", "y"),
                                 lambda: scli("sa", "--claim", "--eta", "--task", "TE"))
            plant_("`landing_unpriced`: an estimate that prices no landing - red, no landing basis",
                   "basis: last landing of sc" not in out_tem, out_tem[-300:])
            LANDINGS.clear()                                  # the estimate's own landing is this process's: a claim runs apart
            rc_tc, out_tc = scli("sa", "--claim", "--task", "TE")
            check("... and the claim lands it, owed landed, its landing kept for the next estimate",
                  rc_tc == 0 and "sc · arm owed: 1 plant(s) landed, not armed" in out_tc
                  and (srecs()[-1].get("landings") or {}).get("sc", {}).get("plants") == 1, out_tc[-500:])
            rc_tj, out_tj = scli("--redarm", "sc", "--eta", "--json", "--task", "TE")
            ld_sc = ((srecs()[-1].get("landings") or {}).get("sc") or {}).get("seconds")
            eta_tj = ((json.loads(out_tj).get("data") or {}).get("eta") or {}) if out_tj.lstrip().startswith("{") else {}
            check("a campaign's --eta (`--redarm <scope>`, `--redarm --moved`) prices the landing it will run, from the "
                  "scope's recorded landing, named in its line and its basis - never ~0 s on a call that lands (M1-D52, X-57)",
                  rc_tj == 0 and ld_sc and re.search(r"landing: 1 function plant\(s\) \(~[\d.]+ s — basis: last landing of sc on ",
                                                    out_tj) and (eta_tj.get("seconds") or 0) >= ld_sc * 0.9, (out_tj[-600:], ld_sc))
            rc_tk, out_tk = scli("--redarm", "--moved", "--eta", "--task", "TE")
            check("... and `--redarm --moved --eta` prices each moved scope's landing the same way (M1-D52)",
                  re.search(r"^sc · landing: 1 function plant\(s\) \(~[\d.]+ s — basis: last landing of sc on ", out_tk, re.M)
                  is not None, out_tk[-600:])
            _rc, out_tjm = swap_("landing_est", lambda *a_: Est(0.0, "bound", "x", "y"),
                                 lambda: scli("--redarm", "sc", "--eta", "--task", "TE"))
            plant_("`campaign_landing_unpriced`: a campaign's --eta that drops the landing from its sum - red, no landing basis",
                   "basis: last landing of sc" not in out_tjm, out_tjm[-300:])

            # -- L2b · a plant held by `only` is no arm (M1-D35, item 10): no copy, no arm, no worker, never the arm a campaign ends at
            hroot = tmp / "held"
            (hroot / "plants").mkdir(parents=True)
            (hroot / "emit.py").write_text(EMIT, encoding="utf-8")
            for f in ("a", "b"):
                (hroot / f"{f}.txt").write_text("ok\n", encoding="utf-8")
                (hroot / f"plants/{f}.patch").write_text(f"--- a/{f}.txt\n+++ b/{f}.txt\n@@ -1 +1 @@\n-ok\n+BUG\n",
                                                         encoding="utf-8")
            hman = {"logs_dir": "logs", "vars": {"emit": ["emit.py"]}, "scopes": {
                "hs": {"cmd": f"{py} check a.txt", "arms_at_once": 1,
                       "plants": [{"id": "held_green", "patch": "plants/b.patch"}, {"id": "mine", "patch": "plants/a.patch"}]},
                "hn": {"cases": {"w": f"{py} only a.txt b.txt"}, "expected": 2,
                       "plants": [{"id": "hit", "patch": "plants/a.patch", "case": "w", "args": "--only a.txt"},
                                  {"id": "mine", "patch": "plants/a.patch", "case": "w"}]}}}

            def held_run(scope, task, **kw):
                r_ = redarm(hman, scope, hroot, task, 1, box="SELFBOX", record=False, **kw)
                lg = hroot / "logs" / f"{task}.{scope}.redarm.log"
                return r_, lg.read_text(encoding="utf-8") if lg.is_file() else ""

            real_redarm_src = inspect.getsource(redarm)
            held_fix = ' and arm["id"] not in held)]'

            def held_mutant():                               # the fix taken out: `todo` filters on `vouch` alone, as at M1-T100
                ns_ = {}
                exec(real_redarm_src.replace(held_fix, ")]"), globals(), ns_)
                return ns_["redarm"]
            r, hlog = held_run("hs", "H1", only={"mine"})
            check("a plant held by `only` is never armed: its line says so, no copy of its own, the plant it leaves "
                  "(GREEN, a patch the scope cannot see) never the arm the campaign ends at - `mine` RED, the claim GO",
                  not r["failures"] and r["data"]["red"] == 1 and r["data"]["arms"] == {"mine": "RED"}
                  and "hs · plant held_green · not armed by this claim" in "\n".join(r["lines"])
                  and "plant held_green · a fresh scratch copy" not in hlog and "plant mine · a fresh scratch copy" in hlog,
                  (r["lines"], r["failures"], hlog[-600:]))
            r_m, hlog_m = swap_("redarm", held_mutant(), lambda: held_run("hs", "H2", only={"mine"}))
            plant_("`held_armed`: a held plant armed anyway - red, its GREEN ends the campaign before `mine` arms",
                   r_m["data"]["red"] == 0 and r_m["data"]["arms"].get("mine") != "RED"
                   and "plant held_green · a fresh scratch copy" in hlog_m,
                   (r_m["lines"], r_m["failures"], hlog_m[-400:]))
            r, hlog = held_run("hs", "H3", only=None)
            check("the phase-closing V's sweep (`only` None) still arms every owed plant: `held_green` copied and read "
                  "GREEN, the campaign NO-GO on it, as before", r["data"]["arms"].get("held_green") == "GREEN"
                  and real_redarm_src.count(held_fix) == 1 and "plant held_green · a fresh scratch copy" in hlog and bool(r["failures"]), (r["data"]["arms"], r["failures"]))
            r, hlog = held_run("hn", "H4", only={"mine"}, clean="fresh")
            check("a held plant that is a narrowed command's only user: its narrowed clean is not run either - no "
                  "`clean (case w --only a.txt)` arm, no copy, `mine` RED, the campaign GO",
                  not r["failures"] and r["data"]["arms"] == {"mine": "RED"} and not r["data"].get("narrowed")
                  and "--only a.txt" not in hlog and "plant hit" not in hlog.replace("plant hit · not armed", ""),
                  (r["data"]["arms"], r["failures"], hlog[-600:]))
            r, hlog = held_run("hn", "H5", only=None, clean="fresh")
            check("... and the sweep (`only` None) arms it again, its narrowed clean run", r["data"]["arms"].get("hit") == "RED"
                  and "clean (case w --only a.txt) · a fresh scratch copy" in hlog, (r["data"]["arms"], hlog[-600:]))

            # -- L2c · a scratch copy's records go to the main checkout's logs (M1-D41, X-4): `--logs-root`
            lm, lc = tmp / "logs_main", tmp / "logs_copy"           # the main checkout and its scratch copy, two roots
            for r_ in (lm, lc):
                r_.mkdir()
                (r_ / "emit.py").write_text(EMIT, encoding="utf-8")
                (r_ / "plant.py").write_text("import sys\nopen(sys.argv[1], 'w').write('BUG')\n", encoding="utf-8")
                (r_ / "ca.py").write_text("ok\n", encoding="utf-8")
                (r_ / "verify.json").write_text(json.dumps({
                    "logs_dir": "logs", "anchor": "anchor.json", "vars": {"emit": ["emit.py"]},
                    "skip_classes": [{"match": ["emit.py", "plant.py", "verify.json"], "reason": "fixture"}],
                    "scopes": {"ca": {"cmd": f"{py} check ca.py", "paths": ["ca.py"],
                                      "plants": [{"id": "p", "patch": "{python} -S plant.py ca.py", "targets": ["ca.py"]}]}}}),
                    encoding="utf-8")

            def lcli(root, *args, logs_root=None):
                out = io.StringIO()
                with contextlib.redirect_stdout(out):
                    rc = main(["--manifest", str(root / "verify.json"), "--root", str(root), "--no-progress"]
                              + (["--logs-root", str(logs_root)] if logs_root else []) + list(args))
                return rc, out.getvalue()
            lc_tree = lambda: sorted(str(x.relative_to(lc)) for x in lc.rglob("*") if "logs" in x.parts)  # noqa: E731
            lm_recs = lambda: [json.loads(x) for x in (lm / "logs" / "loop_times.jsonl").read_text(  # noqa: E731
                encoding="utf-8").splitlines() if x.strip()] if (lm / "logs" / "loop_times.jsonl").is_file() else []
            rc_s, out_s = lcli(lc, "start", "--task", "C1", logs_root=lm)
            (lc / "ca.py").write_text("ok\nedited in the copy\n", encoding="utf-8")
            rc_r, out_r = lcli(lc, "ca", "--task", "C1", logs_root=lm)
            rc_k, out_k = lcli(lc, "ca", "--claim", "--task", "C1", logs_root=lm)
            check("`--logs-root`: a copy's start, run and claim write into the main checkout's logs - its baseline, its `ca` log "
                  "and the pass record - and the copy's own logs folder holds nothing",
                  rc_s == 0 and rc_r == 0 and rc_k == 0 and (lm / "logs" / ".baseline" / "C1.json").is_file()
                  and (lm / "logs" / "C1.ca.log").is_file() and [r_["task"] for r_ in lm_recs()][:1] == ["C1"]
                  and all(r_["scopes"]["ca"]["verdict"] == "GO" for r_ in lm_recs() if r_.get("mode") == "scope")
                  and not lc_tree() and not (lc / "logs").exists(), (out_s[-200:], out_r[-300:], out_k[-300:], lc_tree()))
            lcl = lm / "logs"
            (lm / "ca.py").write_text("ok\n", encoding="utf-8")
            lcli(lm, "start", "--task", "CV")
            rc_v, out_v = lcli(lm, "--all", "--phase", "C1", "--task", "CV")
            rec_v = lm_recs()[-1]
            check("... and the V in the main checkout reads the copy's start there: `--all --phase C1` names C1 among the "
                  "phase's tasks, and the claim read the copy's own tree - the edit it made was the task's, not the tree's id held back",
                  rec_v.get("mode") == "all" and "C1" in json.dumps(rec_v.get("phase")) and "no start of C1" not in out_v
                  and json.loads((lcl / ".baseline" / "C1.json").read_text(encoding="utf-8"))["files"].get("ca.py"),
                  (out_v[-400:], rec_v.get("phase")))
            rc_p, out_p = lcli(lc, "--redarm", "ca", "--task", "C1", "--with-clean", logs_root=lm)
            check("... a red arm from the copy: its campaign log and record in the main checkout's logs too, the plant RED, "
                  "the copy's own logs folder still untouched",
                  rc_p == 0 and (lcl / "C1.ca.redarm.log").is_file() and any(r_.get("mode") == "redarm" for r_ in lm_recs())
                  and not (lc / "logs").exists(), (out_p[-400:], lc_tree()))
            rc_n, out_n = lcli(lc, "--task", "C3", "ca", logs_root=tmp / "no_such_checkout")
            rc_e, out_e = lcli(lc, "selftest", logs_root=lm)
            check("a `--logs-root` that names no folder is a wrong call (nothing run, nothing created), and `selftest` takes none",
                  rc_n == 1 and "names no folder" in out_n and not (tmp / "no_such_checkout").exists()
                  and rc_e == 1 and "--logs-root goes with" in out_e, (out_n[-200:], out_e[-200:]))
            real_logs_of = logs_of
            swap_("logs_of", lambda man_, root_: Path(root_) / man_.get("logs_dir", "logs"),
                  lambda: lcli(lc, "ca", "--force", "--task", "C2", logs_root=lm))
            plant_("`records_in_copy`: the option read and dropped - red, the run's records back in the copy's logs, none in the main checkout's",
                   (lc / "logs" / "C2.ca.log").is_file() and not any(r_["task"] == "C2" for r_ in lm_recs()), lc_tree())
            shutil.rmtree(lc / "logs", ignore_errors=True)
            check("... the plant's copy folder removed, the real `logs_of` restored", logs_of is real_logs_of and not (lc / "logs").exists())
            lman = load_manifest(lc / "verify.json")
            tid_a = tree_id(lc, lman, lm / "logs")
            (lc / "logs").mkdir()
            (lc / "logs" / "x.txt").write_text("a file the copy holds in its own logs folder", encoding="utf-8")
            check("the tree's walk holds out the copy's own `logs` folder, whatever `--logs-root` names: a file there moves no "
                  "tree id and no `snapshot`", tid_a is not None and tid_a == tree_id(lc, lman, lm / "logs")
                  and not any(p_.startswith("logs/") for p_ in (snapshot(lc, lman, lm / "logs") or {})), tid_a)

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
                  and "ETA ~7.00 s" in first and "[1/3] y" in second and "ETA ~5.00 s" in second, repr(wrote[-160:]) + repr(first) + repr(second))
            check("live line, a terminal: cleared at the end - the last write blanks the line and returns to column 0",
                  wrote.endswith("\r") and wrote.split("\r")[-2].strip() == "" and not wrote.rstrip(" \r").endswith("]"),
                  repr(wrote[-80:]))
            check("live line, a pipe (tee, a log): the Live writes nothing there - no carriage return (the plain lines are "
                  "the call's `Pipe`, M1-T80)", pipe_s.getvalue() == "" and not lp.on, repr(pipe_s.getvalue()))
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
            check("live line: an ETA with no record and nothing done is a number with its thin basis - the time so far over "
                  "the units left - never `?`", "ETA ?" not in lunk.text() and "ETA ~0.00 s — thin basis: the time so far "
                  in lunk.text(), lunk.text())

            class FlooredLive(Live):                       # the plant: the estimate less the time so far, floored at zero
                def over(self):
                    return []

                def eta(self):
                    now = self.clock()
                    left = [label for label in self.est if label not in self.done_s]
                    return sum(max(0.0, self.est[label] - (now - self.running[label] if label in self.running else 0.0))
                               for label in left) / min(self.jobs, max(1, len(left)))

            def past_estimate(cls):                        # a unit 5 s into a 2 s figure, one not started (3 s), one alone
                ticks[0] = 0.0
                two, one = cls(2, {"x": 2.0, "y": 3.0}, 1, stream=Tty(), clock=fake_clock), cls(1, {"x": 2.0}, 1, stream=Tty(),
                                                                                              clock=fake_clock)
                two.start("x")
                one.start("x")
                ticks[0] = 5.0
                got = (two.eta_phrase(), one.eta_phrase())
                one.end("x")
                return got + (one.eta_phrase(),)

            def past_ok(texts):
                return (texts[0].startswith("~8.00 s — thin basis: as long again as the time so far for the 1 unit(s) running "
                                            "past their estimate") and texts[1].startswith("~5.00 s — thin basis: as long again"))

            PROGRESS = True
            over_t, old_t = past_estimate(Live), past_estimate(FlooredLive)
            PROGRESS = False
            check("live ETA past the estimate (M1-D48, X-59): a running unit over its figure is priced as long again as the time "
                  "so far (5 s), the unit not started at its own (3 s) - never `~0.00 s` while a unit is left, the basis named",
                  past_ok(over_t), over_t)
            check("live ETA at the run's end (M1-D48): nothing left reads `~0.00 s — basis: nothing to run on <box>`",
                  over_t[2] == f"~0.00 s — basis: nothing to run on {this_box()}", over_t[2])
            plant_("`eta_floored`: the estimate less the time so far, floored at zero - red, `ETA ~0.00 s` with a unit still "
                   "running past its figure", not past_ok(old_t) and old_t[1].startswith("~0.00 s"), old_t)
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
            check("live estimate: this box's last record of the scope, seconds over its cases, its basis naming box and day; "
                  "no record of the scope: the mean case time here, a thin basis",
                  est["s1[c1]"].secs == 3.0 and est["s1[c1]"].kind == "own" and "SELFBOX" in est["s1[c1]"].detail
                  and est["s2"].kind == "mean" and est["s2"].secs == 3.0, str(est))
            # item 5 (M1-T81, inside J2, no section of its own): an estimate is a number, its basis named in one line - a case per basis
            (tmp / "blogs").mkdir()
            rb = lambda ts, box, scope, secs, n=3: {"ts": ts, "task": "T", "mode": "scope", "seconds": secs, "verdict": "GO",   # noqa: E731
                                                  "tree": None, "box": box, "scopes": {scope: {
                                                      "seconds": secs, "verdict": "GO", "passed": n, "failed": 0, "skipped": 0,
                                                      "case_go": {f"c{i}": [1, 0, 0] for i in range(n)}}}}
            (tmp / "blogs" / "loop_times.jsonl").write_text("\n".join(json.dumps(r) for r in (
                rb("2026-12-01T10:00:00+00:00", "OLDBOX", "b_alike", 40.0, 4), rb("2026-12-02T10:00:00+00:00", "HOMEBOX", "b_here", 6.0),
                rb("2026-12-03T10:00:00+00:00", "OTHERBOX", "b_away", 30.0))) + "\n", encoding="utf-8")
            bl, bsp = tmp / "blogs", {"cmd": "x", "timeout_s": 60}

            def best(box, name, n=1):
                u = unit_estimates(bl, box, [(ScopeRun(name, bsp, 0, tmp / "b.log"), name, "x", None)] * n)[name]
                return u, basis_phrase([u], box)
            e_own, p_own = best("HOMEBOX", "b_here")
            e_oth, p_oth = best("HOMEBOX", "b_away")
            e_mean, p_mean = best("HOMEBOX", "b_new")
            e_sim, p_sim = best("NEWBOX", "b_alike2")
            e_bnd, p_bnd = best("NEWBOX", "zz", 2)
            real_scope_est = scope_est
            check("an estimate's basis, first that holds - this box's own last run: `basis:`, the scope's seconds over its cases, "
                  "the box and the day named", e_own.kind == "own" and e_own.secs == 2.0
                  and p_own == "basis: last run of b_here on HOMEBOX (2026-12-02)", (e_own, p_own))
            check("... the scope's run on another box, named and said not to be this box: `basis:`",
                  e_oth.kind == "other" and e_oth.secs == 10.0
                  and p_oth == "basis: last run of b_away on OTHERBOX (2026-12-03), not this box", (e_oth, p_oth))
            check("... a scope with no record anywhere: the case count x the mean case time on this box, `thin basis:`",
                  e_mean.kind == "mean" and e_mean.secs == 2.0 and p_mean.startswith("thin basis: the mean case time 2.00 s of 1 "
                  "scope(s)' last runs on HOMEBOX (no record of b_new on any box)"), (e_mean, p_mean))
            check("... a box with no record at all: the scope nearest by name, the box and day named, `thin basis:`",
                  e_sim.kind == "similar" and e_sim.secs == 10.0 and p_sim.startswith("thin basis: b_alike's last run on OLDBOX "
                  "(2026-12-01), the scope nearest b_alike2 by name"), (e_sim, p_sim))
            check("... nothing on record on any box: the scope's `timeout_s` as its whole over its units, `thin basis:` - a number, "
                  "never `first run`, never `?`", e_bnd.kind == "bound" and e_bnd.secs == 30.0 and p_bnd.startswith(
                      "thin basis: zz's timeout of 1 min as its whole, over 2 unit(s)") and "first run" not in p_bnd
                  and eta_phrase(60.0, [e_bnd, e_bnd], "NEWBOX").startswith("~1 min — thin basis: "), (e_bnd, p_bnd))
            check("a mixed estimate is thin and names each basis; more than two records are counted with their dates' range",
                  basis_phrase([e_own, e_mean], "HOMEBOX").startswith("thin basis: last run of b_here on HOMEBOX (2026-12-02); the mean case")
                  and "2 units from 2 last-run records on" not in basis_phrase([e_own], "HOMEBOX")
                  and "3 units from 3 last-run records on HOMEBOX (2026-12-01 to 2026-12-03)" in basis_phrase(
                      [e_own._replace(detail=f"d{i}", date=f"2026-12-0{i + 1}") for i in range(3)], "HOMEBOX"), p_mean)
            plant_("`est_first_run`: a scope with no record anywhere priced `first run` again - red, the line names no basis",
                   "first run" in swap_("scope_est", lambda runs, box, name, spec, n=1: (
                       Est(0.0, "own", "first run", "", box) if not runs.get(name) else real_scope_est(runs, box, name, spec, n)),
                       lambda: best("NEWBOX", "zz", 2)[1]), "first run")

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
            check("live run, a terminal: the line on stderr, its first run an ETA with a thin basis, its next run an ETA read "
                  "from the record - a number each time, never `?`",
                  rc1 == 0 and rc2 == 0 and "ETA ?" not in err1 and "ETA ~" in err1 and "ETA ~" in err2
                  and "last run of live_a on SELFBOX" in err2 and "last run of live_a on" not in err1,
                  repr(err1[-120:]) + repr(err2[-120:]))
            check("live run: the verdict lines are the same bytes as a run without the line - no carriage return on stdout, "
                  "the counts line and the verdict where a caller reads them",
                  "\r" not in out2 and out2.splitlines()[-1] == "=== GO ===" and out2.splitlines()[-2].startswith("verify: ")
                  and re.sub(r"\d+\.\d\d s", "S", out2).splitlines()[0] == re.sub(r"\d+\.\d\d s", "S", out3).splitlines()[0]
                  and out3.splitlines()[-1] == "=== GO ===" and err3 == "", repr(out2[-200:]) + repr(err3))
            mut_est = lambda logs, box, todo: {label: Est(0.0, "bound", "x", "y") for _sr, label, _c, _v in todo}   # noqa: E731
            PROGRESS = True
            _rc, _o, err_m = swap_("unit_estimates", mut_est, lambda: live_run("L4"))
            PROGRESS = False
            plant_("the estimates dropped, a record on file: red - the ETA is priced from no record where a record gives one",
                   "last run of live_a" in err2 and "last run of live_a" not in err_m, repr(err_m[-100:]))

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

            # item 4 (M1-T80, R2): a piped call is never silent - the heartbeat, on a clock this case holds (no 30 s sleep)
            tk = [0.0]
            ps_ = io.StringIO()
            pp = Pipe(ps_, "claim", clock=lambda: tk[0], every=30)         # no thread: each look is called here
            tk[0] = 29.0
            b29 = pp.beat()
            tk[0] = 31.0
            b31 = pp.beat()
            pp.say("scope x GO 1.00 s · 1/2 scopes · elapsed 31 s · ETA ~1.00 s")
            tk[0] = 60.0
            b60 = pp.beat()
            ticks[0] = 0.0
            lvp = Live(2, {"u1": 4.0, "u2": 4.0}, 1, stream=io.StringIO(), clock=fake_clock)
            lvp.pipe = pp
            lvp.begin()
            lvp.start("u1")
            ticks[0], tk[0] = 1.0, 62.0
            b62 = pp.beat()
            lvp.end("u1")
            lvp.finish()
            pp.stop()
            tk[0] = 200.0
            b200, s200, text_ = pp.beat(), pp.say("after the verdict"), ps_.getvalue()
            check("the heartbeat: none before 30 s of silence, one at 31 s naming the call; a line printed resets it; then it "
                  "names the Live open, its unit and its ETA - whole lines, no carriage return",
                  not b29 and b31 and not b60 and b62 and "\r" not in text_
                  and text_.splitlines()[0].startswith("progress: still running claim · elapsed 31 s · ETA ~31 s — thin basis: ")
                  and "ETA ?" not in text_
                  and text_.splitlines()[2].startswith("progress: still running u1 · elapsed 1 min · ETA ~7.00 s — basis: "), text_)
            check("the heartbeat stops with the run: after `stop` no line is written - no heartbeat, no scope's line",
                  not b200 and not s200 and "after the verdict" not in text_ and pp.lives == [] and len(text_.splitlines()) == 3,
                  text_)

            class LongPipe(Pipe):                               # the plant: a stop that ends the thread, the pipe left on
                def stop(self):
                    self.halt.set()

            lp_s, tk[0] = io.StringIO(), 0.0
            lpp = LongPipe(lp_s, "claim", clock=lambda: tk[0], every=30)
            lpp.stop()
            tk[0] = 40.0
            lpp.beat()
            plant_("`heartbeat_outlives`: a stop that leaves the pipe on - red, a heartbeat written after the verdict",
                   lp_s.getvalue() != "", repr(lp_s.getvalue()))

            # a piped run, whole: a line per scope, the heartbeat, the counts line and the verdict last; `--json` none
            (tmp / "pdata.txt").write_text("ok\n", encoding="utf-8")
            pmf = tmp / "piped.json"
            pmf.write_text(json.dumps({**base_top, "scopes": {"pipe_a": {"cmd": f"{py} check pdata.txt 0.3"},
                                                              "pipe_b": {"cmd": f"{py} go"}}}), encoding="utf-8")
            jumps = [0.0]

            def jump_clock():                                   # the heartbeat's clock: 31 s on at each look
                jumps[0] += 31.0
                return jumps[0]

            def piped_run(task, *flags):
                out, err, real_err = io.StringIO(), io.StringIO(), sys.stderr
                sys.stderr = err
                try:
                    with contextlib.redirect_stdout(out):
                        rc_ = swap_("PIPE_POLL_S", 0.005, lambda: swap_("PIPE_CLOCK", jump_clock, lambda: main(
                            ["--manifest", str(pmf), "--root", str(tmp), "pipe_a", "pipe_b", "--task", task, "--force"]
                            + list(flags))))
                finally:
                    sys.stderr = real_err
                return rc_, out.getvalue(), err.getvalue()

            def piped_ok(rc_, out, err):
                pl = err.splitlines()
                return (rc_ == 0 and "\r" not in err + out and bool(pl) and all(x.startswith("progress: ") for x in pl)
                        and any(re.match(r"progress: scope pipe_a GO \S+ s wall · [12]/2 scopes · elapsed .+ · ETA [~?]", x)
                                for x in pl)
                        and any(x.startswith("progress: scope pipe_b GO ") for x in pl) and any(" · 2/2 scopes · " in x for x in pl)
                        and any(re.match(r"progress: still running .+ · elapsed .+ · ETA [~?]", x) for x in pl)
                        and out.splitlines()[-1] == "=== GO ===" and out.splitlines()[-2].startswith("verify: "))

            outer_pipe, beats_before = PIPE, set(threading.enumerate())
            PROGRESS = True
            try:
                got_p = piped_run("P1")
                beats_left = [t_ for t_ in threading.enumerate() if t_.name == "pb-heartbeat" and t_ not in beats_before]
                got_j = piped_run("P2", "--json")
                got_m = swap_("pipe_for", lambda *_a: None, lambda: piped_run("P3"))
            finally:
                PROGRESS = False
            check("a piped run: a `progress: scope` line as each scope ends, a heartbeat, whole lines on stderr, no carriage "
                  "return - the counts line and the verdict last on stdout", piped_ok(*got_p),
                  repr(got_p[2][-400:]) + repr(got_p[1][-160:]))
            check("a piped run: its heartbeat stops with it - no heartbeat thread left, the call's pipe closed after the verdict",
                  not beats_left and PIPE is outer_pipe, (beats_left, PIPE))
            check("a piped run with --json: no `progress:` line - one JSON object, nothing else for a parser",
                  got_j[0] == 0 and "progress:" not in got_j[2] + got_j[1] and json.loads(got_j[1]).get("counts", "").startswith("verify: "),
                  repr(got_j[2][-200:]))
            plant_("`pipe_silent`: no pipe opened - red, a piped run prints nothing before its verdict",
                   not piped_ok(*got_m) and "progress:" not in got_m[2], repr(got_m[2][-200:]))

            # -- J3 · --eta, the progress file, one line per campaign (M1-T68, N-19, DEC-10) ---------------------
            # shard: joins J2 ·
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
                  "a number with its thin basis - the scope's timeout - never `first run`, the counts line, GO",
                  rc == 0 and still and not (eroot / "logs").exists() and re.match(
                      r"eta: 2 unit\(s\) to run, 0 read and not run, ~\d+ min — thin basis: ea's timeout of 15 min as its whole",
                      res["counts"]) and "first run" not in res["counts"] and "ETA ?" not in res["counts"]
                  and any("listed when it runs" in x for x in res["lines"]), (res["counts"], res["lines"]))
            rc, res, still = quiet("--redarm", "ea", "--with-clean", "--task", "E0")
            check("--redarm <scope> --eta before any campaign: the clean copy and the plant, each a number on a thin basis, "
                  "nothing started",
                  rc == 0 and still and res["data"]["eta"]["run"] == 2 and res["data"]["eta"]["thin"] == 2
                  and res["data"]["eta"]["seconds"] > 0 and res["data"]["eta"]["basis"].startswith("thin basis: ")
                  and "first run" not in res["counts"],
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
            check("durations: the run's record keeps seconds - `seconds` and each scope's a number, never the printed text - and "
                  "`--json` carries the estimate in seconds beside its `~<duration>` line",
                  is_num(e_rec["seconds"]) and is_num(e_rec["scopes"]["ea"]["seconds"]) and is_num(res["data"]["eta"]["seconds"])
                  and re.search(r"^eta: .* ~(\d+\.\d\d s|\d+ s|\d+ min|\d+ h \d\d min) — basis: .* on SELFBOX", res["counts"]),
                  (e_rec["seconds"], res["data"], res["counts"]))
            check("--eta after a run: each unit at its recorded seconds on this box - `ea`'s own, `eb`'s over the two cases "
                  "its last run listed - the pool's bound at -j 2, nothing started",
                  rc1 == 0 and rc == 0 and still and res["data"]["eta"]["run"] == 3 and res["data"]["eta"]["thin"] == 0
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
            check("--eta on bytes the record holds GO: 0 units to run, ~0.00 s, each scope named `read, not run` apart",
                  rc == 0 and still and {k: res["data"]["eta"][k] for k in ("run", "read", "seconds", "thin")} == {"run": 0, "read": 2, "seconds": 0.0, "thin": 0}
                  and res["data"]["eta"]["basis"] == "basis: nothing to run on SELFBOX"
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
            whole = next(r_["scopes"]["ea"]["seconds"] for r_ in reversed(                  # the scope's last whole run here
                [json.loads(x) for x in erecs.read_text(encoding="utf-8").splitlines()])
                if r_.get("mode") != "redarm" and "case" not in r_ and "ea" in r_["scopes"])
            check("--redarm --eta after a campaign (cause 5): the clean copy at the scope's last whole run on this box, the "
                  "plant its arm kept no seconds for priced at one case of the scope, a thin basis - not the campaign's "
                  "seconds spread over its arms, nothing started",
                  rc == 0 and still and res["data"]["eta"]["thin"] == 1 and res["data"]["eta"]["run"] == 2
                  and res["data"]["eta"]["seconds"] >= whole - 0.01 and "first run" not in res["counts"]
                  and "thin basis: last whole run of ea on SELFBOX (" in res["counts"],
                  (res["data"], whole, camp["seconds"], res["counts"]))
            # J3b (inside J3, no section of its own) · the campaign's estimate: one long clean arm, many short plants, each priced apart (cause 5)
            ploc = tmp / "etap" / "logs"
            ploc.mkdir(parents=True)

            def prec(mode, scopes, **extra):
                return json.dumps({"ts": "2026-12-08T10:00:00-05:00", "task": "P", "mode": mode, "box": "SELFBOX",
                                   "verdict": "GO", "tree": "t", "seconds": 1.0, "scopes": scopes, **extra}) + "\n"

            cases4 = {f"c{k}": [1, 0, 0] for k in range(4)}
            plants_in = {f"p{k}": "RED" for k in range(20)} | {"g": "GREEN", "n": "RED"}
            seen_in = {f"p{k}": {"cases": ["c0"], "seconds": {"c0": 5.0}} for k in range(18)}
            seen_in["p18"] = {"cases": ["c0", "c1"], "seconds": {"c0": 9.0, "c1": 40.0}}    # two cases: its arm runs the cheapest first
            seen_in["p19"] = {"cases": ["c1"], "seconds": {"c1": 40.0}}
            (ploc / "loop_times.jsonl").write_text(
                prec("scope", {"sx": {"verdict": "GO", "seconds": 800.0, "case_go": cases4, "case_red": []},
                               "sy": {"verdict": "GO", "seconds": 90.0, "case_go": cases4, "case_red": [],
                                      "reused": {"c0": "a", "c1": "b"}}})
                + prec("redarm", {"sx": {"plants": plants_in, "verdict": "GO", "clean": "GO", "failed_in": seen_in}},
                       seconds=999.0, arms_at_once=8), encoding="utf-8")
            armed_p = [f"p{k}" for k in range(20)] + ["g", "n", "new"]
            px = campaign_price(ploc, "SELFBOX", "sx", 8, 8, True, armed_p)
            plants_px = [px["est"][f"plant {i}"] for i in armed_p]
            want_mean = (18 * 5.0 + 9.0 + 40.0) / 20            # `g`, `n` and `new`, no seconds kept: the scope's mean plant arm
            check("the estimate prices the clean arm from its scope's own whole run (800 s summed over 4 cases, at 8 jobs: its "
                  "longest case, 200 s) and each plant from its own last arm - the cheapest failing case - apart",
                  px["est"]["clean"] == 200.0 and px["est"]["plant p0"] == 5.0 and px["est"]["plant p18"] == 9.0
                  and px["est"]["plant p19"] == 40.0 and abs(px["est"]["plant g"] - want_mean) < 1e-9
                  and abs(px["est"]["plant n"] - want_mean) < 1e-9, px["est"])
            check("the campaign is the clean arm and then the plants pooled at its workers - the clean arm alone first "
                  "(MV-6), their sum; a plant no arm of this box ever ran is priced the scope's mean plant arm - counted `thin`, "
                  "never `first run`",
                  px["thin"] == 3 and abs(plants_px[-1] - want_mean) < 1e-9 and px["ests"]["plant new"].kind == "mean"
                  and px["est"]["clean"] == 200.0 and px["ests"]["plant p0"].kind == "own"
                  and abs(px["secs"] - (200.0 + pool_seconds(plants_px, 8))) < 1e-9
                  and px["secs"] == 240.0
                  and abs(campaign_price(ploc, "SELFBOX", "sx", 8, 1, True, armed_p[:3])["secs"] - (200.0 + 15.0)) < 1e-9
                  and abs(campaign_price(ploc, "SELFBOX", "sx", 8, 8, False, armed_p[:3])["secs"] - 5.0) < 1e-9,
                  (px, campaign_price(ploc, "SELFBOX", "sx", 8, 1, True, armed_p[:3])))
            pn = campaign_price(ploc, "OTHERBOX", "sx", 8, 8, True, armed_p[:2])
            py_ = campaign_price(ploc, "SELFBOX", "sy", 8, 8, True, ["p0"])
            check("no record on this box: the clean copy at the other box's whole run and each plant at its arm there, both named "
                  "`not this box`, none thin, the campaign their sum (200 s + 5 s, MV-6); a whole run that reused two of its four cases (90 s over the 2 it ran) is priced "
                  "for all four (180 s, pooled at 8: 45 s each, 4 at once); a scope with no arm of its own: one case of it, thin",
                  pn["thin"] == 0 and pn["secs"] == 205.0 and pn["ests"]["clean"].kind == "other"
                  and pn["ests"]["plant p0"].kind == "other" and "not this box" in pn["ests"]["plant p0"].detail
                  and py_["est"]["clean"] == 45.0 and py_["thin"] == 1 and py_["est"]["plant p0"] == 45.0,
                  (pn, py_))

            def even_waves(logs_, box_, name_, jobs_, workers_, with_clean_, armed_):
                """the old pricing: the newest campaign's seconds over its waves, times the waves to come"""
                r_ = next(r for r in green_recs(logs_) if r.get("mode") == "redarm")
                ran_ = len(r_["scopes"][name_]["plants"])
                wave_ = r_["seconds"] / -(-ran_ // r_["arms_at_once"])
                return {"secs": wave_ * -(-(len(armed_) + with_clean_) // workers_), "unknown": 0, "est": {}}

            plant_("`eta_even_waves`: a campaign's seconds spread evenly over its waves - red, one long clean arm and 20 short "
                   "plants read as nine waves of the same length",
                   abs(swap_("campaign_price", even_waves, lambda: campaign_price(
                       ploc, "SELFBOX", "sx", 8, 8, True, armed_p))["secs"] - 240.0) > 1.0)
            plant_("`eta_clean_unpriced`: the clean arm read as free - red, a campaign of one long clean arm reads as its plants",
                   swap_("clean_seconds", lambda *a_, **k_: 0.0, lambda: campaign_price(
                       ploc, "SELFBOX", "sx", 8, 8, True, armed_p))["secs"] < 100.0)
            plant_("`eta_plants_one_mean`: every plant priced at the scope's mean arm - red, a 5 s plant and a 40 s one read alike",
                   swap_("plant_arms", lambda *a_: ({i: want_mean for i in seen_in}, set(plants_in)), lambda: campaign_price(
                       ploc, "SELFBOX", "sx", 8, 8, True, armed_p))["est"]["plant p0"] != 5.0)
            plant_("`eta_pool_serial`: the pool read as the plain sum - red, the clean arm's four cases at 8 jobs cost all four",
                   swap_("pool_seconds", lambda vals, jobs: sum(vals), lambda: campaign_price(
                       ploc, "SELFBOX", "sx", 8, 8, True, armed_p))["est"]["clean"] != 200.0)
            plant_("`eta_thin_unnamed`: a plant priced from no arm of its own read as its own - red, the `thin` count is lost",
                   swap_("plant_est", lambda *a_: Est(5.0, "own", "x"), lambda: campaign_price(
                       ploc, "SELFBOX", "sx", 8, 8, True, armed_p))["thin"] == 0)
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
            PROGRESS = True                                     # item 4 (M1-T80): a campaign on a pipe ends in its line
            cp_err, cp_out, real_err = io.StringIO(), io.StringIO(), sys.stderr
            sys.stderr = cp_err
            try:
                with contextlib.redirect_stdout(cp_out):
                    rc_cp = main(["--manifest", str(emf), "--root", str(eroot), "-j", "2", "--redarm", "ea", "--with-clean",
                                  "--task", "E8"])
            finally:
                sys.stderr = real_err
                PROGRESS = False
            check("a red-arm campaign on a pipe: one `progress: campaign` line as it ends - the plants armed of its total, RED, "
                  "GREEN, ERROR, its duration - the counts line and the verdict after it, on stdout",
                  rc_cp == 0 and re.search(r"^progress: campaign ea 1/1 plants · RED 1 · GREEN 0 · ERROR 0 · \S+ s$",
                                           cp_err.getvalue(), re.M) is not None and "\r" not in cp_err.getvalue()
                  and cp_out.getvalue().splitlines()[-1] == "=== GO ===", repr(cp_err.getvalue()[-300:]))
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
                  "its log or the record; a --json call's pipe gets nothing - no `progress:` line, no carriage return",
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
                  first_f.startswith("h: [0/2] x · 0.00 s · ETA ~0.00 s — thin basis: the time so far x the 2 unit(s) left")
                  and second_f == "h: [1/2] ... · 1.00 s · ETA ~1.00 s — thin basis: the mean of the 1 unit(s) done for 1 with "
                  "no record\n"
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

            # -- S · the shards (M1-D31): each section dealt to one shard - none to two, none to none -------------
            src_s, first_s = inspect.getsourcelines(selftest)
            units_s = selftest_units(src_s, first_s)
            _tree_s, body_s = selftest_body(src_s, first_s)
            sections_s = sorted(st.lineno for st in body_s if st.lineno >= units_s[0][0])

            def dealt(deal, n_):
                return sorted(st.lineno for k_ in range(1, n_ + 1) for st in shard_keep(body_s, units_s, deal, k_)
                              if st.lineno >= units_s[0][0])

            check("selftest --shard: a section is a unit of a root, the setup comes first, and a `joins` names one earlier section",
                  len(units_s) >= 40 and len({u[2] for u in units_s}) >= 12 and units_s[0][1].startswith("A · ")
                  and all(u[2] <= i for i, u in enumerate(units_s)), (len(units_s), len({u[2] for u in units_s})))
            for n_ in (1, 2, 3, 4, 7):
                check(f"selftest --shard k/{n_}: the sections of the {n_} shards, summed, are every section once",
                      dealt(shard_deal(units_s, n_), n_) == sections_s and
                      all(shard_keep(body_s, units_s, shard_deal(units_s, n_), k_)[0] is body_s[0] for k_ in range(1, n_ + 1)),
                      n_)
            drop_s = shard_deal(units_s, 4)
            drop_s[len(drop_s) // 2] = 0                                  # one section dealt to no shard
            plant_("a section dealt to no shard: the sections summed over the shards fall short of the whole",
                   dealt(drop_s, 4) != sections_s)
            twice_s = shard_deal(units_s, 4)
            mid_s = next(i for i, u in enumerate(units_s) if u[2] != i)   # a joined section (one more section moved the middle)
            twice_s[mid_s] = 5 - twice_s[mid_s]                           # a section moved off its root's shard
            plant_("a joined section dealt away from the section it joins: not the same shard",
                   any(twice_s[i] != twice_s[u[2]] for i, u in enumerate(units_s)) and
                   not any(shard_deal(units_s, 4)[i] != shard_deal(units_s, 4)[u[2]] for i, u in enumerate(units_s)))
            for bad_s in ("0/4", "5/4", "2", "a/b", "1/0", ""):
                try:
                    parse_shard(bad_s)
                    ok_s = False
                except CallError:
                    ok_s = True
                check(f"--shard {bad_s!r} is a wrong call", ok_s)
            check("... `--shard` with any other call is a wrong call, and `2/4` reads as 2 of 4",
                  parse_shard("2/4") == (2, 4) and run_(clean, "--shard", "1/2")[0] == 1
                  and "--shard goes with `selftest`" in run_(clean, "--shard", "1/2")[1])
            try:
                selftest_units(["            # -- A · x\n", "            # shard: joins nothing here\n"], 1)
                ok_s = False
            except ValueError:
                ok_s = True
            plant_("a `joins` that names no section: refused, never dealt to a shard of its own", ok_s)

            # M1-T110 (census_v13_1 MV-33): `selftest --only <section>[,<section>]`, the sections and the ones they read
            units_o, named_o = selftest_plan()
            check("selftest --only: every unit in one named section, each name once, the setup before the first",
                  len(named_o) >= 30 and len({n_[0] for n_ in named_o}) == len(named_o) and named_o[0][0] == "A"
                  and sorted(i_ for _n, idx_, _r in named_o for i_ in idx_) == list(range(len(units_o))), len(named_o))
            picks_o = {k_: selftest_picked(k_, units_o, named_o)[0] for k_ in ("A", "C-m", "G4", "C-m, A")}
            check("selftest --only: the sections named and those they read, to the end, in the selftest's order",
                  picks_o == {"A": ["A"], "C-m": ["C", "C-m"], "G4": ["G", "H", "G4"], "C-m, A": ["A", "C", "C-m"]}, picks_o)
            check("selftest --only: the shards' sections, summed, are every section once (a shard's verdict reads its own)",
                  sorted(nm_ for k_ in range(1, 4) for nm_ in shard_sections(units_o, 3, k_)) == sorted(n_[0] for n_ in named_o))
            fixtureless_o = [u_[:3] + (None,) for u_ in units_o]
            plant_("a map that forgets what a section reads: C-m picked alone runs without the C it needs",
                   selftest_picked("C-m", fixtureless_o, selftest_map(fixtureless_o))[0] != picks_o["C-m"])
            try:
                selftest_map([(1, "the cases: x", 0, None), (2, "A · y", 1, None)])
                ok_o = False
            except ValueError:
                ok_o = True
            plant_("a unit before the first named section is a section the map lacks: refused, so the full selftest is NO-GO", ok_o)
            for bad_o in ("ZZ", "", "A,,B", " ", "a"):
                try:
                    selftest_picked(bad_o, units_o, named_o)
                    ok_o = False
                except CallError as exc_o:
                    ok_o = "is no section of the selftest" in str(exc_o)
                plant_(f"selftest --only {bad_o!r}: a name that is no section is a wrong call, never a run", ok_o)
            for nm_o, args_o, want_o in (("a name that is no section", ("selftest", "--only", "ZZ"), "'ZZ' is no section"),
                                         ("--only without selftest", ("--all", "--only", "A"), "--only goes with `selftest`"),
                                         ("--only beside --shard", ("selftest", "--only", "A", "--shard", "1/2"), "name one")):
                rc_o, out_o = run_(clean, *args_o)
                plant_(f"selftest --only, {nm_o}: a wrong call, refused before anything runs",
                       rc_o == 1 and want_o in out_o and "the calls:" in out_o, out_o[-300:])
            verdicts_o = lambda: (selftest_verdict(0, [], [0, 0], {}), selftest_verdict(3, [], [1, 1], {"A": 3, "J": 0}),
                                  selftest_verdict(3, [], [1, 1], {"A": 3}))
            want_v = ("zero checks ran", "section(s) J ran no check", None)
            check("the selftest's verdict: zero checks, or a section run that ran no check, is NO-GO; else GO",
                  verdicts_o() == want_v, verdicts_o())
            real_sv = selftest_verdict
            plant_("selftest_zero_checks_go: a verdict that reads zero checks as GO",
                   swap_("selftest_verdict", lambda n_, f_, p_, r_: None if not n_ else real_sv(n_, f_, p_, r_),
                         verdicts_o) != want_v)
            plant_("selftest_empty_section_go: a verdict that never reads a section's own count",
                   swap_("selftest_verdict", lambda n_, f_, p_, r_: real_sv(n_, f_, p_, {}), verdicts_o) != want_v)
            for pick_o, shows_o in (("A", "--only A (of "), ("C-m", "--only C,C-m (of ")):          # a real run, a process of its own
                done_o = subprocess.run([sys.executable, str(Path(__file__).resolve()), "selftest", "--only", pick_o],
                                        capture_output=True, text=True, timeout=120)
                check(f"selftest --only {pick_o}: GO, its counts line naming the sections it ran",
                      done_o.returncode == 0 and shows_o in done_o.stdout and "=== GO ===" in done_o.stdout
                      and re.search(r"checks=[1-9]\d* ", done_o.stdout), (done_o.stdout[-300:], done_o.stderr[-200:]))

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

            # -- CP · copies (item 6): each annex file against its root's own marker, an open proposal, the swap owed ----
            cp_body = {"ok.py": "ok\n", "crlf.py": "crlf\nline\n", "prop.py": "prop\n", "drift.py": "drift\n",
                       "late.py": "late\n", "closed.py": "closed\n", "gone.py": "gone\n"}
            cp_disk = {"ok.py": b"ok\n", "crlf.py": b"crlf\r\nline\r\n", "prop.py": b"prop\nfix\n", "drift.py": b"drift\nedit\n",
                       "late.py": b"late\nedit 2\n", "closed.py": b"closed\nfix\n"}            # gone.py: the root lacks it

            def cp_md5(b):
                return hashlib.md5(b).hexdigest()[:12]
            cp_k = {n: cp_md5(b.encode()) for n, b in cp_body.items()}               # the markers
            cp_m = {n: cp_md5(b) for n, b in cp_disk.items()}                         # the copies, as hashed raw
            cp_late = cp_md5(b"late\nedit 1\n")                                          # the row written before the last edit

            def cp_root(name, version="13", plan=None, rows=True):
                """a root: PLAYBOOK.md v<version> with one marked block per file, tools/pb/ as `cp_disk`, the proposals file"""
                r_ = tmp / name
                (r_ / "tools" / "pb").mkdir(parents=True)
                marks_ = "".join(f"<!-- pb:file tools/pb/{n} md5:{cp_md5(b.encode())} -->\n~~~~python\n{b}~~~~\n\n"
                                 for n, b in cp_body.items())
                (r_ / "PLAYBOOK.md").write_text(f"# P\n\n**Version: {version} — 2026-12-09.**\n\n{marks_}", encoding="utf-8")
                for n, b in cp_disk.items():
                    (r_ / "tools" / "pb" / n).write_bytes(b)
                if rows:
                    (r_ / "tools" / "pb" / "proposals.md").write_text(
                        "| Block | Tool | md5 | Red shown | What it fixes | Approval | State |\n|---|---|---|---|---|---|---|\n"
                        f"| M2-D7 | tools/pb/prop.py | {cp_m['prop.py']} | p red @ t1 | a fix | asked | open |\n"
                        f"| M2-D8 | `tools/pb/late.py` | {cp_late} | p red @ t2 | edited after | asked | open |\n"
                        f"| M2-D9 | tools/pb/closed.py | {cp_m['closed.py']} | p red @ t3 | carried | approved | carried v13.1 |\n",
                        encoding="utf-8")
                if plan is not None:
                    (r_ / "milestones" / "m2").mkdir(parents=True)
                    (r_ / "milestones" / "m2" / "m2_implementation_plan.md").write_text(plan, encoding="utf-8")
                return r_

            def cp_call(r_, *extra):
                out_ = io.StringIO()
                with contextlib.redirect_stdout(out_):
                    rc_ = main(["--root", str(r_), "--no-progress", "copies"] + list(extra))
                return rc_, out_.getvalue()

            def cp_tree(r_):
                return {str(p_.relative_to(r_)): p_.read_bytes() for p_ in sorted(r_.rglob("*")) if p_.is_file()}

            cpr = cp_root("copies")
            cp_want = [f"copy ok.py OK · md5 {cp_m['ok.py']} · marker {cp_k['ok.py']}",
                       f"copy crlf.py OK · md5 {cp_k['crlf.py']} · marker {cp_k['crlf.py']}",
                       f"copy prop.py PROPOSED M2-D7 · md5 {cp_m['prop.py']} · marker {cp_k['prop.py']}",
                       f"copy drift.py DRIFT · md5 {cp_m['drift.py']} · marker {cp_k['drift.py']}",
                       f"copy late.py DRIFT · md5 {cp_m['late.py']} · marker {cp_k['late.py']}",
                       f"copy closed.py DRIFT · md5 {cp_m['closed.py']} · marker {cp_k['closed.py']}",
                       f"copy gone.py ABSENT · md5 - · marker {cp_k['gone.py']}"]

            def copies_ok():
                """the fixture root read: each state as built, the counts line, NO-GO naming the drift, nothing written"""
                before_ = cp_tree(cpr)
                rc_, out_ = cp_call(cpr)
                got_ = out_.splitlines()
                bad = [w for w in cp_want if w not in got_]
                if "copies: 7 files · OK 2 · PROPOSED 1 · DRIFT 3 · ADOPTION OWED 0 · ABSENT 1" not in got_:
                    bad.append("the counts line")
                if rc_ != 1 or got_[-1:] != ["=== NO-GO: 3 drifted ==="]:
                    bad.append(f"rc {rc_}, the verdict")
                if cp_tree(cpr) != before_:
                    bad.append("a file written or changed")
                return not bad, "; ".join(bad) + " | " + out_[-500:]
            ok, why = copies_ok()
            check("copies: OK (CRLF read as LF), PROPOSED <block> by an open row's md5, DRIFT with no row, with a row edited "
                  "after (its md5 no longer the copy's) and with a row not `open`, ABSENT - the counts line, NO-GO on 3 "
                  "drifted, and the tree byte for byte what it was (read-only)", ok, why)
            plant_("`copy_drift_read_ok`: a copy that differs with no open row read OK - red",
                   not swap_("copy_state", lambda got, marker, block, owed: "OK" if got else "ABSENT", copies_ok)[0])
            plant_("`copy_open_row_ignored`: proposals.md never read - red, the proposed copy reads DRIFT",
                   not swap_("open_proposals", lambda root: {}, copies_ok)[0])
            plant_("`copy_crlf_drift`: the copy's bytes hashed as they are - red, a CRLF checkout reads DRIFT",
                   not swap_("copy_md5", lambda p: hashlib.md5(Path(p).read_bytes()).hexdigest()[:12], copies_ok)[0])
            live_plan = ("# M2\n\n## M2-T1 · open\n- Status: TODO\n\n```markdown\n## M2-TE-V13 · a fenced example\n"
                         "- Status: TODO\n```\n\n## M2-TE-V13.1 · PLAYBOOK v13.1 adoption · **PLAN**\n- Status: {st}\n")
            rc, out = cp_call(cp_root("copies_owed", version="13.1", plan=live_plan.format(st="TODO")))
            check("copies: a live plan's TE-V<N> of the copy's version TODO - every file it holds ADOPTION OWED, never DRIFT or "
                  "OK, the absent one ABSENT, GO", rc == 0 and "copy drift.py ADOPTION OWED · md5 " in out
                  and "copy ok.py ADOPTION OWED · md5 " in out and "copy gone.py ABSENT · md5 - " in out
                  and "copies: 7 files · OK 0 · PROPOSED 0 · DRIFT 0 · ADOPTION OWED 6 · ABSENT 1" in out
                  and out.rstrip().endswith("=== GO ==="), out[-500:])
            rc, out = cp_call(cp_root("copies_done", version="13.1", plan=live_plan.format(st="DONE (2026-12-09 10:00)")))
            check("... the same plan, its TE-V13.1 DONE: read as any root - OK, PROPOSED, DRIFT", rc == 1
                  and "copies: 7 files · OK 2 · PROPOSED 1 · DRIFT 3 · ADOPTION OWED 0 · ABSENT 1" in out, out[-300:])
            rc, out = cp_call(cp_root("copies_other", version="13", plan=live_plan.format(st="DONE (2026-12-09)")))
            check("... a copy on v13: the fenced TE-V13 TODO is text, TE-V13.1 another version - nothing owed, the drift read",
                  rc == 1 and "ADOPTION OWED 0" in out and "DRIFT 3" in out, out[-300:])
            rc, out = cp_call(cp_root("copies_norows", rows=False))
            check("... no proposals file: the proposed copy reads DRIFT", rc == 1 and "copy prop.py DRIFT · " in out
                  and "DRIFT 4" in out, out[-300:])
            # (M1-D44, X-51) a parked plan's TE-V<N> TODO owes nothing once any plan's TE-V<N> or its swap is DONE;
            # (X-63) a shared toolkit's root reads the plans of the tracks it serves, tools/pb/tracks/<t>/ -> <root>/<t>
            te_ = "## M{m}-TE-V13.1 · PLAYBOOK v13.1 adoption · **PLAN**\n- Status: {st}\n\n"
            sw_ = "## M{m}-TH-adopt-b · Adopt the toolkit — the tools v{v} changed · **BUILD** · (AFTER M{m}-TE-V13.1)\n- Status: {st}\n\n"
            open_ = "## M{m}-T1 · open\n- Status: TODO\n\n"

            def cp_plans(r_, **plans):
                for m_, body_ in plans.items():
                    (r_ / "milestones" / m_).mkdir(parents=True)
                    (r_ / "milestones" / m_ / f"{m_}_implementation_plan.md").write_text(f"# {m_}\n\n{body_}", encoding="utf-8")
                return r_
            cp_drift = "copies: 7 files · OK 2 · PROPOSED 1 · DRIFT 3 · ADOPTION OWED 0 · ABSENT 1"
            cp_owed = "copies: 7 files · OK 0 · PROPOSED 0 · DRIFT 0 · ADOPTION OWED 6 · ABSENT 1"
            cp_park = cp_plans(cp_root("copies_parked", version="13.1"),
                               m4=open_.format(m=4) + te_.format(m=4, st="TODO"),
                               m5="## M5-T1 · closed\n- Status: DONE (2026-12-01)\n\n" + te_.format(m=5, st="DONE (2026-12-10)"))
            cp_swap = cp_plans(cp_root("copies_swapped", version="13.1"),
                               m5=open_.format(m=5) + te_.format(m=5, st="TODO") + sw_.format(m=5, v="13.1", st="TODO"),
                               m9=te_.format(m=9, st="IN PROGRESS") + sw_.format(m=9, v="13", st="DONE (2026-12-01)")
                               + sw_.format(m=9, v="13.1", st="DONE (2026-12-10)"))
            cp_old = cp_plans(cp_root("copies_old_swap", version="13.1"), m5=open_.format(m=5) + te_.format(m=5, st="TODO")
                              + "## M5-TE-V13 · PLAYBOOK v13 adoption\n- Status: DONE (2026-11-30)\n\n"
                              + sw_.format(m=5, v="13", st="DONE (2026-11-30)") + sw_.format(m=5, v="13.10", st="DONE (2026-12-10)"))

            def cp_ran():
                """the parked root and the swapped one read their drift; an older version's TE-V and swap owe and end nothing"""
                got_ = {n_: cp_call(r_) for n_, r_ in (("parked", cp_park), ("swapped", cp_swap), ("old", cp_old))}
                bad = [n_ for n_ in ("parked", "swapped") if got_[n_][0] != 1 or cp_drift not in got_[n_][1]]
                bad += [] if got_["old"][0] == 0 and cp_owed in got_["old"][1] else ["old"]
                return not bad, "; ".join(f"{n_}: {got_[n_][1][-200:]}" for n_ in bad)
            ok, why = cp_ran()
            check("copies: a parked plan's TE-V13.1 TODO beside a closed plan's TE-V13.1 DONE, or beside a TE-V13.1 IN PROGRESS "
                  "whose plan's v13.1 swap is DONE - nothing owed, the drift read, NO-GO; v13's TE-V and swap DONE and a "
                  "v13.10 swap DONE end nothing for v13.1 - still owed (M1-D44, X-51)", ok, why)
            real_reads = adoption_reads
            plant_("`copy_owed_parked`: a DONE TE-V<N> or swap never ends the owing - red, the parked root's drift hidden",
                   not swap_("adoption_reads", lambda p, v: (lambda r_: (r_[0], [s_ for s_ in r_[1] if s_ != "DONE"], []))(
                       real_reads(p, v)), cp_ran)[0])
            plant_("`copy_swap_unread`: the version's tool swap not read - red, the swapped root's drift hidden",
                   not swap_("adoption_reads", lambda p, v: real_reads(p, v)[:2] + ([],), cp_ran)[0])
            plant_("`copy_swap_prefix`: the swap's version read by its prefix - red, v13.10's swap ends v13.1's owing",
                   not swap_("COPY_SWAP_RE", re.compile(r"^## [0-9]*M[0-9.]+[a-z]?-TH-adopt-[A-Za-z0-9]+ · Adopt the toolkit — "
                                                        r"the tools v([0-9]+(?:\.[0-9])?)"), cp_ran)[0])
            cp_kit = cp_root("copies_kit", version="13.1")                      # notebooks/: the copy, tools/pb/, no milestones/
            (cp_kit / "tools" / "pb" / "tracks" / "trk").mkdir(parents=True)
            (cp_kit / "tools" / "pb" / "tracks" / "gone").mkdir()               # a track folder with no track: nothing read
            cp_plans(cp_kit / "trk", m2=open_.format(m=2) + te_.format(m=2, st="TODO"))
            cp_plans(cp_kit / "other", m2=te_.format(m=2, st="DONE (2026-12-10)"))   # not a served track: never read

            def cp_kit_read():
                rc_, out_ = cp_call(cp_kit)
                return rc_ == 0 and cp_owed in out_ and out_.rstrip().endswith("=== GO ==="), out_[-300:]
            ok, why = cp_kit_read()
            check("copies: a shared toolkit's root (no milestones/ of its own) reads its track's plan through tools/pb/tracks/trk/ "
                  "- TE-V13.1 TODO there, every file ADOPTION OWED, GO; a folder that is no served track never read (M1-D44, X-63)",
                  ok, why)
            plant_("`copy_tracks_unread`: the toolkit's own milestones/ alone - red, its never-swapped copies read DRIFT",
                   not swap_("copy_roots", lambda root: [Path(root)], cp_kit_read)[0])
            (tmp / "copies_none").mkdir()
            rc, out = cp_call(tmp / "copies_none")
            check("copies at a root with no PLAYBOOK.md: refused, NO-GO", rc == 1 and "no PLAYBOOK.md at the root" in out
                  and "refused - nothing run" in out, out[-300:])
            rc, out = cp_call(cpr, "--all")
            check("`copies` takes no scope and no run flag: a wrong call prints the right one", rc == 1
                  and "the calls:" in out and f"{PROG} copies" in out, out[-300:])
            # -- CY · carry (M1-D13): the passes and red arms kept past an edit to the harness alone --------------------
            cy = tmp / "carry"
            cy_files = {"game.py": "V = 1\n", "run.py": "import runpy, sys\nrunpy.run_path(sys.argv[1])\n", "p.patch":
                        "--- a/game.py\n+++ b/game.py\n@@ -1 +1 @@\n-V = 1\n+V = 2\n", "t.py":
                        "g = {}\nexec(open('game.py').read(), g)\nok = g['V'] == 1\n"
                        "print('%d passed, %d failed, 0 skipped' % (ok, not ok))\nprint('=== GO ===' if ok else '=== NO-GO: V ===')\n"
                        "raise SystemExit(0 if ok else 1)\n"}
            cy_cmd = "{python} -S run.py t.py"
            cy_man = {"logs_dir": "logs", "harness": ["run.py"], "scopes": {
                "game": {"cmd": cy_cmd, "expected": 1, "paths": ["game.py", "run.py"], "plants": [
                    {"id": "whole", "patch": "p.patch"}, {"id": "short", "patch": "p.patch", "cmd": cy_cmd + " short", "expected": 1}]},
                "own": {"cmd": cy_cmd, "expected": 1, "paths": ["tools/pb/*.py"]}}}
            (cy / "tools" / "pb").mkdir(parents=True)
            (cy / "tools" / "pb" / "verify.py").write_text("# the runner's place in this tree\n", encoding="utf-8")
            for n_, b_ in cy_files.items():
                (cy / n_).write_text(b_, encoding="utf-8")
            (cy / "verify.json").write_text(json.dumps(cy_man), encoding="utf-8")
            real_fs, cy_n = file_sha256, [0]
            cy_old = lambda p: "0" * 64 if Path(p).name == "verify.py" else real_fs(p)      # noqa: E731 - the runner before its edit

            def cy_call(r_, *args):
                out_ = io.StringIO()
                with contextlib.redirect_stdout(out_), contextlib.redirect_stderr(io.StringIO()):
                    rc_ = main(["--root", str(r_), "--manifest", str(r_ / "verify.json"), "--no-progress", "--task", "Y-1", *args])
                return rc_, out_.getvalue()

            def cy_then():                                    # both scopes GO, both plants RED, the passes file - under the old runner
                got_ = [cy_call(cy, "game", "own"), cy_call(cy, "--redarm", "game")]
                m_ = load_manifest(cy / "verify.json")
                write_passes(m_, cy, visible_files(cy, m_, cy / "logs"), cy / "logs", "SELFBOX", {}, cy / "logs" / "then.json", "t")
                return got_
            cy_got = swap_("file_sha256", cy_old, cy_then)
            check("carry's fixture: two scopes GO, two plants RED, under the runner before its edit",
                  [rc_ for rc_, _o in cy_got] == [0, 0], [o_[-300:] for _r, o_ in cy_got])

            def cy_root(edits=(), man_=None):                 # a copy of that tree, the harness edited: this runner and run.py
                cy_n[0] += 1
                r_ = tmp / f"carry{cy_n[0]}"
                shutil.copytree(cy, r_)
                for n_ in ("run.py",) + tuple(edits):
                    (r_ / n_).write_text(cy_files[n_] + "# edited\n", encoding="utf-8")
                if man_:
                    (r_ / "verify.json").write_text(json.dumps(man_), encoding="utf-8")
                return r_
            cy_go = lambda r_, *a_: cy_call(r_, *(a_ or ("carry", "--from", str(r_ / "logs" / "then.json"))))     # noqa: E731
            cy_rows = lambda r_: [json.loads(x_) for x_ in (r_ / "logs" / "loop_times.jsonl").read_text(encoding="utf-8").splitlines()]    # noqa: E731

            def cy_kept():
                """the harness alone edited: the pass and both red arms read, none run; a second carry adds no record"""
                r_ = cy_root()
                before_ = cy_go(r_, "game", "--eta")[1] + cy_go(r_, "--redarm", "game", "--eta")[1]
                rc_, out_ = cy_go(r_)
                run_, arm_ = cy_go(r_, "game", "--eta")[1], cy_go(r_, "--redarm", "game", "--eta")[1]
                n_, last_ = len(cy_rows(r_)), cy_rows(r_)[-1]
                rc2, out2 = cy_go(r_)
                bad = [w for w, ok_ in (
                    ("the edit voided nothing", "1 unit(s) to run" in before_ and "the clean copy + 2 plant(s)" in before_),
                    ("the carry", rc_ == 0 and "carry: 1 pass(es) and 2 red arm(s) carried · 1 pass(es) not carried · 2 harness" in out_),
                    ("the scope that grades the runner", "own · pass not carried: it grades tools/pb/verify.py" in out_),
                    ("the pass", "eta: 0 unit(s) to run, 1 read" in run_ and "by Y-1, carried by Y-1" in run_),
                    ("the red arms", "0 arm(s) to run · 2 plant(s) read" in arm_),
                    ("the record", last_["mode"] == "carry" and last_["from"] == "logs/then.json" and set(last_["harness"]) == {
                        RUNNER, "run.py"} and "seconds" not in last_["scopes"]["game"]),
                    ("the second carry", rc2 == 0 and len(cy_rows(r_)) == n_),
                    ("the report", "carry: 1 record(s)" in cy_go(r_, "report")[1])) if not ok_]
                return not bad, "; ".join(bad) + " | " + "\n".join((before_, out_, run_, arm_, out2))[-1500:]

            def cy_moved():
                """a test file, the graded code or the entry moved too: nothing carried, what moved named"""
                bad, flag = [], json.loads(json.dumps(cy_man))
                flag["scopes"]["game"]["cmd"] += " --quick"
                for what_, edits, man_, said_ in (("t.py", ("t.py",), None, "t.py moved"), ("game.py", ("game.py",), None, "game.py moved"),
                                                  ("the entry", (), flag, "its manifest entry moved: `cmd`")):
                    r_ = cy_root(edits, man_)
                    rc_, out_ = cy_go(r_)
                    if not (rc_ == 1 and f"game · pass not carried: {said_}" in out_ and "carry: 0 pass(es) and 0 red arm(s)" in out_
                            and all(x_["mode"] != "carry" for x_ in cy_rows(r_)) and "1 unit(s) to run" in cy_go(r_, "game", "--eta")[1]):
                        bad.append(f"{what_}: {out_[-500:]}")
                return not bad, " | ".join(bad)

            def cy_red():
                """a red written on today's bytes after the harness edit: never covered by the older pass"""
                r_ = cy_root()
                m_ = load_manifest(r_ / "verify.json")
                vis_ = visible_files(r_, m_, r_ / "logs")
                ent_ = {"verdict": "NO-GO", "passed": 0, "failed": 1, "skipped": 0, "fingerprint": fingerprint(m_, "game", r_, vis_),
                        "suite": suite_hash(m_, "game", r_, r_ / "logs")}
                with open(r_ / "logs" / "loop_times.jsonl", "a", encoding="utf-8") as fh_:
                    fh_.write(json.dumps({"ts": stamp(), "task": "Y-2", "mode": "scope", "seconds": 1.0, "verdict": "NO-GO", "tree": None,
                                          "box": "SELFBOX", "scopes": {"game": ent_}}) + "\n")
                _rc, out_ = cy_go(r_)
                return "game · pass not carried: red on today's bytes since" in out_ and "carry: 0 pass(es)" in out_, out_[-500:]
            ok, why = cy_kept()
            check("carry: this runner and a `harness` script edited - the pass and both red arms (one through its own `cmd`) kept, "
                  "nothing run, each naming its run; the scope that grades the runner not; a second carry writes nothing", ok, why)
            ok, why = cy_moved()
            check("carry: a test file, the graded code or the manifest entry moved too - not carried, what moved named, the scope runs",
                  ok, why)
            ok, why = cy_red()
            check("carry: a red on today's bytes stays the newest word, never covered by the pass from before", ok, why)
            plant_("`carry_moved_test`: any file read as the passes file has it - red, a pass kept past a moved test file",
                   not swap_("harness_files", lambda man: (RUNNER, "run.py", "t.py"), cy_moved)[0])
            plant_("`carry_graded_unread`: a scope that grades the runner carried like any - red",
                   not swap_("carry_graded", lambda s, root, moved: [], cy_kept)[0])
            real_gs = green_state
            plant_("`carry_over_red`: today's red read as no word - red, the older pass laid over it",
                   not swap_("green_state", lambda *a_, **k_: (lambda st_: None if st_ and st_[0] == "NO-GO" else st_)(real_gs(*a_, **k_)),
                             cy_red)[0])
            rc, out = cy_call(cy, "carry")
            check("`carry` with no --from: a wrong call prints the right one", rc == 1 and "carry --from <passes.json>" in out, out[-300:])
            # -- P · the pool (v13.1, MV-28, M1-T114): the sections as jobs side by side, merged in the serial order ----
            units_p, named_p = selftest_plan()
            order_p, reads_p = [nm_ for nm_, _i, _r in named_p], {nm_: r_ for nm_, _i, r_ in named_p}
            parts_p, idx_p = selftest_parts(named_p), {nm_: i_ for nm_, i_, _r in named_p}
            closed_p = lambda ps: (sorted(n_ for p_ in ps for n_ in p_) == sorted(order_p)      # noqa: E731
                                   and all(set(reads_p[n_]) <= set(p_) for p_ in ps for n_ in p_))
            check("the pool's parts: every section once, each part holding every section its sections read - no `joins` cut",
                  len(parts_p) > 1 and closed_p(parts_p), parts_p)
            plant_("pool_cut_joins: a part per section, `joins` ignored - a job runs a section without the fixture it reads",
                   not closed_p([[n_] for n_ in order_p]))
            check("... one map read by both: a shard's parts hold its units, unit for unit, as `--shard` keeps them (k/5)",
                  all(sorted(i_ for p_ in selftest_parts(named_p, shard_sections(units_p, 5, k_)) for n_ in p_
                             for i_ in idx_p[n_]) == [i_ for i_, d_ in enumerate(shard_deal(units_p, 5)) if d_ == k_]
                      for k_ in range(1, 6)))
            check("... and each part is what `selftest --only <its sections>` picks - the job's own call",
                  all(selftest_picked(",".join(p_), units_p, named_p)[0] == p_ for p_ in parts_p))
            try:
                selftest_parts(named_p, ["C-m"])
                ok_p = False
            except ValueError as exc_p:
                ok_p = "reads C" in str(exc_p)
            check("... a held section that reads one the run does not hold: refused (the run is then whole, in one process)", ok_p)
            work_p = lambda: [selftest_workers(None, {}, 32), selftest_workers(None, {SHARE_ENV: "1"}, 32),   # noqa: E731
                              selftest_workers(None, {SHARE_ENV: "2"}, 32), selftest_workers(6, {SHARE_ENV: "1"}, 32),
                              selftest_workers(None, {}, 2)]
            check("the pool's workers: -j typed, else the run's share, else the box's CPUs - those two at most the cap",
                  work_p() == [SELFTEST_WORKERS, 1, 2, 6, 2], work_p())
            real_sw = selftest_workers
            plant_("pool_share_ignored: a pool that reads the box's CPUs, not its run's share - eight jobs, each the box",
                   swap_("selftest_workers", lambda j_=None, e_=None, c_=None: real_sw(j_, {}, c_), work_p)
                   != [SELFTEST_WORKERS, 1, 2, 6, 2])
            check("... the share a run gives its commands: CPUs over its jobs, a red arm's own thread share where it has one",
                  [run_share(8, None, 32), run_share(64, None, 32), run_share(4, {THREAD_VARS[0]: "3"}, 32),
                   run_share(None, None, 4)] == ["4", "1", "3", "4"])
            (tmp / "share.py").write_text("import os\nopen(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'share.out'), "
                                          "'w').write(os.environ.get('PB_SHARE', '-'))\nprint('=== GO ===')\n", encoding="utf-8")
            cpus_p, was_p = os.cpu_count() or 1, os.environ.pop(SHARE_ENV, None)      # the outer run's share: not this run's
            try:
                share_p = lambda: (run_({"sh": {"cmd": "{python} -S share.py", "parse": "gonogo"}}, "sh", "--force",   # noqa: E731
                                        "-j", str(cpus_p), task="TP"), (tmp / "share.out").read_text(encoding="utf-8"))[1]
                check("... a case of a run at -j <the box's CPUs> reads a share of 1 (`PB_SHARE`)", share_p() == run_share(cpus_p))
                real_rs = run_share
                plant_("pool_share_unset: the run hands its commands the box's whole share, not its own",
                       cpus_p == 1 or swap_("run_share", lambda j_, e_=None, c_=None: real_rs(1, e_, c_), share_p) != "1")
            finally:
                if was_p is not None:
                    os.environ[SHARE_ENV] = was_p
            pick_p = [p_ for p_ in parts_p if p_ in (["F2"], ["L"])]
            done_p = subprocess.run([sys.executable, str(Path(__file__).resolve()), "selftest", "--only", "F2,L", "--json"],
                                    capture_output=True, text=True, timeout=120,
                                    env=dict(os.environ, **{SEQ_ENV: "1", SHARE_ENV: "1"}))
            serial_p = json.loads(([x for x in done_p.stdout.splitlines() if x.startswith("{")] or ["{}"])[-1])
            seq_s = (serial_p.get("data") or {}).get("seq") or []
            pooled_p = selftest_pool(None, pick_p, 2, show=False, keep=True)
            rows_p = pooled_p["data"]["rows"]
            nums_p = lambda r_: re.findall(r"=(\d+)", r_.get("counts", ""))                      # noqa: E731
            check("a real pool (F2, L on two workers): GO, its checks the serial run's, the same in the same order",
                  len(pick_p) == 2 and serial_p.get("verdict") == "GO" and not pooled_p["nogo"] and len(seq_s) > 10
                  and pool_merge(order_p, rows_p) == seq_s and nums_p(pooled_p) == nums_p(serial_p),
                  (pooled_p["counts"], serial_p.get("counts"), done_p.stderr[-200:]))
            real_pm = pool_merge
            plant_("pool_drops_job: a merge that leaves one job's checks out - the sequence against the serial run's",
                   swap_("pool_merge", lambda o_, r_: real_pm(o_, r_[:-1]),
                         lambda: pool_result(rows_p, ["F2", "L"], 2, seq=True))["data"]["seq"] != seq_s)
            lost_p = [rows_p[0], dict(rows_p[1], seq=[], held={}, plants=(0, 0), failures=["selftest job « L »: no verdict"])]
            lost_r = pool_result(lost_p, ["F2", "L"], 2)
            check("... a job with no verdict: a failure of its own and NO-GO; its rows gone, its sections ran no check",
                  lost_r["nogo"] == "1 check(s) failed" and "no verdict" in lost_r["failures"][0]
                  and pool_result([rows_p[0], dict(lost_p[1], failures=[])], ["F2", "L"], 2)["nogo"]
                  == "section(s) L ran no check", lost_r["nogo"])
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
    which = ONLY and f" --only {','.join(ONLY[1])} (of {ONLY[2]} sections)" or SHARD and ' ' + SHARD or ''
    counts = f"selftest{which}: checks={len(checks)} · failed={len(failed)} · plants={plants[1]}/{plants[0]} red"
    return result(counts, failures=failed, nogo=selftest_verdict(len(checks), failed, plants, sx_held),
                  **({"seq": sx_seq, "held": sx_held} if sx_seq is not None else {}))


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
    ap.add_argument("scopes", nargs="*", metavar="scope", help="scope name(s), or one of: anchor, carry, copies, list, report, selftest, start, touched")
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
    ap.add_argument("--from", dest="from_", metavar="FILE", help="carry: the passes file (`carry` writes <logs_dir>/<TASK>.passes.json) "
                    "that names the harness files' hashes the passes were earned under")
    ap.add_argument("--path", help="touched: the paths matching this glob, each with every task that touched it")
    ap.add_argument("--redarm", metavar="SCOPE", nargs="?", const=True,
                    help="the scope's plants, one scratch copy each, side by side once the clean copy is GO, each NO-GO - "
                         "the clean copy is the "
                         "scope's own pass on these bytes (run the scope first)")
    ap.add_argument("--with-clean", action="store_true",
                    help="with --redarm <scope>: a fresh campaign - the clean arm and every plant, whatever the record says")
    ap.add_argument("--moved", action="store_true",
                    help="with --redarm alone: every armed scope with a plant whose proof no longer holds, one campaign each")
    ap.add_argument("--task", help="names the logs; required for a run (else $PB_TASK)")
    ap.add_argument("-j", "--jobs", type=int, help="parallel commands (default: min(CPUs, jobs_cap)); selftest: its pool's "
                    "workers (default: the run's share, else the CPUs, at most 4)")
    ap.add_argument("--serial", action="store_true", help="one command at a time; selftest: whole, in one process")
    ap.add_argument("--since", help="report: records from this date (YYYY-MM-DD)")
    ap.add_argument("--budget", type=float, help="report: the complete loop's budget in plain seconds - each complete loop "
                    "printed against it, raw and normalised, and the TR line over it")
    ap.add_argument("--json", action="store_true", help="one JSON object instead of the lines, for agents")
    ap.add_argument("--manifest", help="default: tools/pb/verify.json")
    ap.add_argument("--root", help="the folder commands run from (default: the repository root)")
    ap.add_argument("--logs-root", metavar="DIR", help="a scratch copy's call (M1-D41): the checkout whose <logs_dir> holds the "
                    "records - the start, the claim, `arm owed` and pass lines, each scope's log, the progress file; the tree "
                    "under test stays --root's (default: --root's own <logs_dir>)")
    ap.add_argument("--no-progress", dest="progress", action="store_false", help="no progress on stderr: no live line, no piped `progress:` lines")
    ap.add_argument("--shard", metavar="K/N", help="selftest only: the sections whose index mod N is K-1 (each once across the N "
                    "shards; the unsharded `selftest` runs them all)")
    ap.add_argument("--only", metavar="SECTIONS", help="selftest only: the named sections (`A`, `G4`, `J3`, …) and the ones whose "
                    "fixture they read; a name that is no section is a wrong call (M1-T110)")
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
    if a.shard is not None and cmd != "selftest":
        raise CallError("--shard goes with `selftest`: selftest --shard <k>/<n>")
    if a.shard is not None:
        parse_shard(a.shard)
    if a.only is not None and cmd != "selftest":
        raise CallError("--only goes with `selftest`: selftest --only <section>[,<section>]")
    if a.only is not None and a.shard is not None:
        raise CallError("--only and --shard are two cuts of the selftest: name one")
    if a.only is not None:
        selftest_picked(a.only)                  # a name that is no section: refused before anything runs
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
    if (a.from_ is not None) != (cmd == "carry"):
        raise CallError("`carry` takes the passes file it keeps from: carry --from <passes.json> --task <ID>")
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
    if a.logs_root is not None and cmd in ("selftest", "copies"):
        raise CallError(f"`{cmd}` writes no record: --logs-root goes with a run, `start`, `touched`, `report`, `list` or `anchor`")
    if a.logs_root is not None and not os.path.isdir(a.logs_root):
        raise CallError(f"--logs-root names no folder: {shown(a.logs_root)} - the main checkout whose <logs_dir> holds the records")
    if a.eta and cmd:
        raise CallError("--eta goes with a run call (a scope, --case, --claim, --changed, --all, --redarm): it estimates "
                        "that call, nothing started")
    return cmd


def main(argv=None):
    global PROGRESS, PIPE, LOGS_ROOT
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
    outer, PIPE = PIPE, (None if a.eta else pipe_for(what, as_json))   # a piped call is never silent (item 4)
    outer_logs, LOGS_ROOT = LOGS_ROOT, (Path(a.logs_root).resolve() if a.logs_root else None)
    try:
        with (contextlib.nullcontext() if cmd == "selftest" else stop_path()):
            res = run_main(a, cmd, what)
    except Interrupted as exc:                   # one stop path (census L-41, L-45): the commands stopped, no record
        res = result(f"{what}: stopped by {exc.name}", nogo=f"stopped by {exc.name}")
    finally:
        if PIPE is not None:                     # stopped before the counts line: nothing written after the verdict
            PIPE.stop()
        PIPE, LOGS_ROOT = outer, outer_logs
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
            res = selftest_call(a)                      # a pool of jobs where more than one worker is its (MV-28)
        elif cmd == "copies":                    # the root's own PLAYBOOK.md and tools/pb/ alone: no manifest read
            res = cmd_copies(Path(a.root).resolve() if a.root else ROOT)
        else:
            root = Path(a.root).resolve() if a.root else ROOT
            manifest = Path(a.manifest).resolve() if a.manifest else MANIFEST
            man = load_manifest(manifest)
            res = (with_stale(cmd_list(man, root), man, root, list(man["scopes"])) if cmd == "list" else cmd_report(man, root, a.since, a.budget) if cmd == "report"
                   else cmd_anchor(man, root) if cmd == "anchor"
                   else cmd_carry(man, root, task_of(a), a.from_) if cmd == "carry"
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
