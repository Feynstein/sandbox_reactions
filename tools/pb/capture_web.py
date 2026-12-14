#!/usr/bin/env python3
"""capture_web.py - deterministic captures for web stacks, in Python (PLAYBOOK annex §A.11).

The twin of `capture_web.mjs` (§A.5) for a project whose browser driver is the Python Playwright and
that has no Node Playwright (§A.0: a tool that needs a dependency the project lacks is not built, so
the annex names this fallback). The two take the same flags, read the same `routes.json`, plan the same
captures and write the same `captions.json`; the selftest runs both on one fixture and compares them.

  python3 tools/pb/capture_web.py --routes tools/pb/routes.json --base <url> [--base <name>=<url> ...] --out <dir>
        [--viewports 1280x800,390x844] [--fail-on-overflow] [--only <route>[/<state>],...]
        [--langs <code>,...] [--timeout-ms 20000] [--lanes <1-8>] [--browser <exe>] [--channel <name>]
        [--playwright <dir>] [--task <ID>] [--json]
  python3 tools/pb/capture_web.py --routes ... --boot-seed --task <ID> --out <dir>   this run owns the stack
  python3 tools/pb/capture_web.py browsers [--routes <file>] [--playwright <dir>] [--browser <exe>] [--json]
  python3 tools/pb/capture_web.py selftest [--live] [--verbose] [--json]

Standard library only here; the browser half imports the Python Playwright the project already has,
never installed. Every command prints one counts line, failures only when non-zero, then `=== GO ===` /
`=== NO-GO: <reason> ===` (exit 0 / 1); `--json` for agents. A capture whose stderr is no terminal (an agent's call, a
log) is never silent (m1_contrat.md §14.3, item 4): on stderr, whole lines, `progress: shot <stem> <ok|FAIL> <duration>
· <done>/<total> shots · elapsed <duration> · ETA ~<duration>` as each shot ends and `progress: still running <shot |
phase> · elapsed <duration> · ETA ~<duration>` after 30 s with no line, stopped before the counts line. On a terminal,
or with --json, nothing more than before.

What this build holds: the flags (parsed strictly - an unknown option or a value flag with no value is
refused by name, never guessed), `routes.json` read into the list of captures (route x state x language x
viewport, in manifest order, one stem each), the capture itself - a fresh browser context per shot, the
network settle (no request in flight for 100 ms), every ready selector waited on, the actions, animations
frozen, a BLANK page refused, overflow measured at every viewport (the narrowest included), the full-page PNG
written whole or not at all and taken again once on `Unable to capture screenshot`, up to --lanes groups at
once - `captions.json` as §A.5 words it (a list of {id, file, route, path, state, lang, viewport, overflow,
overflow_doc, overflow_px, overflow_at, caption}, whole or not at all, a stale PNG in --out named and never
deleted), the `browsers` command, the counts line `declared · captured · failed · overflow · retried` and the
verdict, and the two-driver check. The Python Playwright is the one the project already has (--playwright
<dir>, else the manifest's, else the interpreter's), never installed; where it is absent a call that would
open a browser ends NO-GO, `NOT RUN (playwright missing)`, never GO. `--boot-seed`: this run owns the stack -
the manifest's `boot.base` probed (one that answers is `NOT RUN (a stack this run did not start)`, never
reused, never stopped), `boot.start`, wait until it answers, capture, `boot.stop` in every case, then the base
must go quiet. Three things the second build adds, which `capture_web.mjs` reads the same way
(M1-D12; the selftest runs both on a fixture that uses them): `--base` repeated - `<url>` the default, `<name>=<url>` a
named stack a route picks with its `"base": "<name>"`; `{w}` in a path and in an action's text, the
viewport's width; `{"shot": {"id", "caption", "frame": "viewport"}}` mid-story, a capture there named
`<state>-<id>` (a state with shots captures only at them, all in one context).

routes.json is §A.5's LIST, or an object carrying it as "routes" beside the project's values: base,
viewports, locale, timezone, lang_key, langs, playwright, boot. A route with no "states" captures one
unnamed state. Ids - route, state, language - match [A-Za-z0-9][A-Za-z0-9.-]*: no "_", so a stem cut on
"__" gives its parts back. An unknown key is refused (a misspelt key is a value silently dropped); a key
starting with "_" is a note. A route's actions run first, then its state's.
"""
from __future__ import annotations

import asyncio
import contextlib
import http.server
import importlib
import importlib.util
import io
import json
import os
import re
import shutil
import socket
import subprocess
import struct
import sys
import tempfile
import threading
import time
from pathlib import Path
from urllib.parse import urljoin, urlsplit

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
ID_RE = re.compile(r"[A-Za-z0-9][A-Za-z0-9.-]*")            # no `_`: every part of a stem survives a cut on `__`
VP_RE = re.compile(r"(\d{2,5})x(\d{2,5})")
ACTIONS = ("click", "fill", "press", "wait", "waitMs", "shot")      # `shot`: a capture mid-story (the second build's)
TOP_KEYS = ("routes", "base", "viewports", "locale", "timezone", "lang_key", "langs", "playwright", "boot")
ROUTE_KEYS = ("id", "path", "ready", "actions", "states", "viewports", "caption", "base")     # `base`: a named --base
SHOT_KEYS = ("id", "caption", "frame")
STATE_KEYS = ("id", "ready", "actions", "caption")
BOOT_KEYS = ("base", "start", "stop", "deadline_s")
DEFAULT_VIEWPORTS = "1280x800,390x844"
DEFAULT_TIMEOUT_MS = 20000
DEADLINE_S = 120                      # the stack's start and stop, when the manifest gives no deadline_s
VALUE_FLAGS = ("routes", "base", "out", "viewports", "only", "langs", "task", "timeout-ms", "lanes",
               "browser", "channel", "playwright")
BOOL_FLAGS = ("json", "fail-on-overflow", "boot-seed", "live", "verbose", "help")
COMMANDS = ("capture", "browsers", "selftest")
CAPTION_KEYS = ("id", "file", "route", "path", "state", "lang", "viewport", "overflow", "overflow_doc",
                "overflow_px", "overflow_at", "caption")
NOT_RUN_STACK = "NOT RUN (a stack this run did not start)"
NOT_RUN_PW = "NOT RUN (playwright missing)"
NO_BROWSER = "Playwright browser absent - the install is the lead's"
READY_MS = 5000                       # the first ready wait, on a page already loaded and quiet
NO_FRAME = re.compile(r"Unable to capture screenshot")     # the one screenshot error taken again, once
LIVE_CHECKS = 6                       # the checks of `selftest --live`, which need a real browser
FREEZE = ("*,*::before,*::after{animation:none!important;transition:none!important;"
          "caret-color:transparent!important;scroll-behavior:auto!important}")
PROGRESS = {"clock": time.monotonic, "poll_s": 1.0, "every_s": 30.0, "stream": None}   # a piped run's clock, looks, silence, stream (None: stderr): the selftest's seams
TUNE = {"replace": os.replace, "tries": 6, "delay_s": 0.05, "quiet_s": 0.1, "grace_s": 3.0, "poll_s": 0.05}   # the selftest's seams: the replace, retried; the quiet window; the stack's grace and poll
USAGE = "\n".join([
    "usage: python3 tools/pb/capture_web.py --routes tools/pb/routes.json --base <url> [--base <name>=<url> ...] --out <dir>",
    "         [--viewports 1280x800,390x844] [--fail-on-overflow] [--only <route>[/<state>],...] [--langs <code>,...]",
    "         [--timeout-ms 20000] [--lanes <1-8>] [--browser <exe>] [--channel <name>] [--playwright <dir>]"
    " [--task <ID>] [--json]",
    "       python3 tools/pb/capture_web.py --routes ... --boot-seed --task <ID> --out <dir>   (the manifest's \"boot\")",
    "       python3 tools/pb/capture_web.py browsers [--routes <file>] [--playwright <dir>] [--browser <exe>] [--json]",
    "       python3 tools/pb/capture_web.py selftest [--live] [--verbose] [--json]",
])


class Refuse(Exception):
    """The command must not write; the verdict is NO-GO with this reason (and the counts it had reached)."""

    def __init__(self, why, counts=None):
        super().__init__(why)
        self.counts = counts


# ------------------------------------------------------------------ output, files, arguments
def shown(text) -> str:
    """A printed path: relative under the project root, `~` under the home folder."""
    s = str(text)
    for frm, to in ((str(ROOT), ""), (str(Path.home()), "~")):
        if not frm or frm == os.path.sep or frm == Path(frm).anchor:
            continue

        def sub(m, to=to):
            return ((to + os.sep) if to else "") if m.group(0)[-1:] in "\\/" else (to or ".")
        s = re.sub(r"(?<![\w./\\-])" + re.escape(frm) + r"(?:[\\/]|(?=$|[\s\"'`:,;)\]]))", sub, s)
    return s


def verdict(a, cmd, counts, fails=(), notes=(), reason=None) -> int:
    ok = not fails and not reason
    why = reason or (f"{len(fails)} failure(s)" if fails else "")
    if a.json:
        print(shown(json.dumps({"cmd": cmd, "counts": counts, "failures": list(fails), "notes": list(notes),
                                "verdict": "GO" if ok else "NO-GO", "reason": why}, ensure_ascii=False)))
    else:
        for n in notes:
            print(shown(f"NOTE {n}"))
        print(f"{cmd}: " + " · ".join(f"{k}={v}" for k, v in counts.items()))
        for f in fails:
            print(shown(f"FAIL {f}"))
        print("=== GO ===" if ok else shown(f"=== NO-GO: {why} ==="))
    return 0 if ok else 1


def duration_text(s) -> str:
    """A duration a person reads (m1_contrat.md §14.3, item 3): `<s> s` under a minute (`2.39 s` under ten, `45 s` from
    ten), `<m> min` from a minute (rounded half up), `<h> h <mm> min` from an hour - verify.py's own formatter."""
    s = max(0.0, float(s or 0))
    if s < 59.5:
        return f"{s:.2f} s" if s < 9.995 else f"{s:.0f} s"
    m = int(s / 60 + 0.5)
    return f"{m} min" if m < 60 else f"{m // 60} h {m % 60:02d} min"


class Progress:
    """A capture whose stderr is no terminal is never silent (m1_contrat.md §14.3, item 4): whole plain lines on stderr,
    never a carriage return - `progress: shot <stem> <ok|FAIL> <duration> · <done>/<total> shots · elapsed <duration> ·
    ETA ~<duration>` as each shot ends, and `progress: still running <what> · elapsed <duration> · ETA ~<duration>` when
    nothing was printed for PROGRESS["every_s"], <what> the oldest shot in flight (`+n` the others), else the run's
    phase; a daemon thread looks every PROGRESS["poll_s"]. The ETA is always a number (item 5): the mean wall time per
    ended shot x the shots left; before any ended, the time spent so far x the shots left / lanes. `main` stops it
    before the counts line: `stop` turns it off under its lock, then joins the thread - nothing is written after it.
    On a terminal, or with --json, QUIET stands in."""
    piped = True

    def __init__(self, stream, clock=None):
        self.stream, self.clock = stream, clock or PROGRESS["clock"]
        self.t0 = self.last = self.clock()
        self.total, self.done, self.lanes, self.phase = 0, 0, 1, "capture"
        self.running = {}                                    # stem -> when it began, oldest first
        self.lock, self.halt, self.thread, self.on = threading.Lock(), threading.Event(), None, True

    def say(self, text) -> bool:
        with self.lock:
            if not self.on:
                return False
            with contextlib.suppress(OSError, ValueError):
                self.stream.write(f"progress: {text}\n")
                self.stream.flush()
            self.last = self.clock()
            return True

    def tail(self) -> str:
        e, left = self.clock() - self.t0, self.total - self.done
        eta = e / self.done * left if self.done else e * left / self.lanes
        return f"elapsed {duration_text(e)} · ETA ~{duration_text(eta)}"

    def start(self, total, lanes):
        self.total, self.lanes = total, lanes

        def look():
            while not self.halt.wait(PROGRESS["poll_s"]):
                self.beat()
        self.thread = threading.Thread(target=look, name="pb-capture-heartbeat", daemon=True)
        self.thread.start()
        return self

    def begin(self, stem):
        with self.lock:
            self.running[stem] = self.clock()

    def end(self, stem, ok) -> bool:
        with self.lock:
            t = self.running.pop(stem, None)
            self.done += 1
            took = 0.0 if t is None else self.clock() - t        # a story's shots after a failure never began
            text = f"shot {stem} {'ok' if ok else 'FAIL'} {duration_text(took)} · {self.done}/{self.total} shots · {self.tail()}"
        return self.say(text)

    def doing(self) -> str:
        k = list(self.running)
        return k[0] + (f" +{len(k) - 1}" if len(k) > 1 else "") if k else self.phase

    def beat(self) -> bool:
        """One look: the heartbeat when nothing was printed for PROGRESS["every_s"] -> True if it printed."""
        with self.lock:
            if not self.on or self.clock() - self.last < PROGRESS["every_s"]:
                return False
            text = f"still running {self.doing()} · {self.tail()}"
        return self.say(text)

    def stop(self):
        with self.lock:
            self.on = False
        self.halt.set()
        if self.thread is not None and self.thread is not threading.current_thread():
            self.thread.join(5)


class Quiet:
    """No progress: a terminal, or --json."""
    piped = on = False
    phase = ""

    def start(self, total, lanes):
        return self

    def begin(self, stem):
        pass

    def end(self, stem, ok):
        return False

    def beat(self):
        return False

    def stop(self):
        pass


QUIET = Quiet()


def progress_for(a, stream=None):
    """The capture's progress: a Progress on stderr when stderr is no terminal and --json is not given, else QUIET."""
    stream = stream or PROGRESS["stream"] or sys.stderr
    return QUIET if a.json or getattr(stream, "isatty", lambda: False)() else Progress(stream)


def write_atomic(path, data: bytes) -> None:
    """A temp file beside the target, then a replace retried while another process still holds the target;
    the temp is this run's own to remove. Whole or not at all."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(f"{path.name}.tmp{os.getpid()}")
    tmp.write_bytes(data)
    wait = TUNE["delay_s"]
    n = 1
    while True:
        try:
            TUNE["replace"](str(tmp), str(path))
            return
        except OSError as e:
            if n >= TUNE["tries"] or not isinstance(e, PermissionError):
                with contextlib.suppress(OSError):
                    tmp.unlink()
                raise
            time.sleep(wait)
            n += 1
            wait *= 2


def read_json(path, what):
    try:
        text = Path(path).read_text(encoding="utf-8-sig")
    except OSError as e:
        raise Refuse(f"{what} {shown(path)}: {e.strerror or e}")
    try:
        return json.loads(text)
    except ValueError as e:
        raise Refuse(f"{what} {shown(path)}: {e}")


class Args(dict):
    """The parsed command line: every flag a key (underscored), a value flag absent being None."""
    __getattr__ = dict.get


def parse_args(argv) -> Args:
    """The flag interface, strictly: an unknown option or a value flag with no value is refused, never guessed."""
    a = Args({k.replace("-", "_"): None for k in VALUE_FLAGS})
    a.update({k.replace("-", "_"): False for k in BOOL_FLAGS})
    a["bases"] = []                                     # --base repeats: <url>, or <name>=<url>
    rest = []
    i = 0
    while i < len(argv):
        t = argv[i]
        i += 1
        if t == "-h":
            a["help"] = True
        elif not t.startswith("--"):
            rest.append(t)
        else:
            eq = t.find("=")
            k = t[2:eq] if eq > 0 else t[2:]
            if k in BOOL_FLAGS:
                if eq > 0:
                    raise Refuse(f"--{k} takes no value")
                a[k.replace("-", "_")] = True
            elif k in VALUE_FLAGS:
                if eq > 0:
                    v = t[eq + 1:]
                else:
                    v = argv[i] if i < len(argv) else None
                    i += 1
                if v is None or v == "" or (eq < 0 and v.startswith("--")):
                    raise Refuse(f"--{k} needs a value")
                a[k.replace("-", "_")] = v
                if k == "base":
                    a["bases"].append(v)
            else:
                raise Refuse(f"unknown option --{k} (known: --" + " --".join(VALUE_FLAGS + BOOL_FLAGS) + ")")
    if len(rest) > 1:
        raise Refuse("one command at a time, got: " + " ".join(rest))
    a["cmd"] = rest[0] if rest else "capture"
    if a["cmd"] not in COMMANDS:
        raise Refuse(f"unknown command {json.dumps(a['cmd'])} ({' | '.join(COMMANDS)})")
    return a


# ------------------------------------------------------------------ the manifest, and the plan
def parse_viewports(spec) -> list:
    out = []
    items = spec if isinstance(spec, list) else str(spec).split(",")
    for raw in (str(s).strip() for s in items):
        if not raw:
            continue
        m = VP_RE.fullmatch(raw)
        if not m:
            raise Refuse(f"viewport {json.dumps(raw)}: expected <w>x<h>")
        out.append({"w": int(m.group(1)), "h": int(m.group(2)), "label": f"{m.group(1)}x{m.group(2)}"})
    if not out:
        raise Refuse("no viewport declared")
    return out


def parse_langs(spec, where) -> list:
    items = spec if isinstance(spec, list) else [s.strip() for s in str(spec).split(",") if s.strip()]
    if not items:
        raise Refuse(f"{where} names no language")
    for item in items:
        if not isinstance(item, str) or not ID_RE.fullmatch(item):
            raise Refuse(f"{where}: language {json.dumps(item)} must match {ID_RE.pattern}")
    if len(set(items)) != len(items):
        raise Refuse(f"{where}: a language named twice")
    return items


def known_keys(where, obj, keys) -> None:
    bad = [k for k in obj if k not in keys and not str(k).startswith("_")]
    if bad:
        raise Refuse(f"{where}: unknown key {', '.join(map(str, bad))} (known: {', '.join(keys)}) - "
                     "a misspelt key would be a value silently dropped")


def check_url(where, v) -> None:
    ok = False
    if isinstance(v, str):
        try:
            u = urlsplit(v)
            u.port  # noqa: B018 - a port off the range raises
            ok = u.scheme in ("http", "https") and bool(u.hostname)
        except ValueError:
            ok = False
    if not ok:
        raise Refuse(f"{where} {json.dumps(v)}: expected an http(s) URL")


def argv_of(spec, where) -> list:
    """A command: a list of strings, or {"posix": [...], "nt": [...]} - the one for this box."""
    v = spec.get("nt" if os.name == "nt" else "posix") if isinstance(spec, dict) else spec
    if not isinstance(v, list) or not v or not all(isinstance(x, str) and x for x in v):
        raise Refuse(f"{where}: a command is a non-empty list of strings, or {{\"posix\": [...], \"nt\": [...]}} "
                     f"(this box: {'nt' if os.name == 'nt' else 'posix'})")
    return v


def check_actions(where, actions) -> list:
    if actions is None:
        return []
    if not isinstance(actions, list):
        raise Refuse(f"{where}: actions must be a list")
    for act in actions:
        if not isinstance(act, dict):
            raise Refuse(f"{where}: an action is an object")
        bad = [k for k in act if k not in ACTIONS]
        if bad:
            raise Refuse(f"{where}: unknown action {', '.join(bad)} (known: {', '.join(ACTIONS)})")
        if len(act) != 1:
            raise Refuse(f"{where}: one action per object, got {len(act)}")
        if "fill" in act and not (isinstance(act["fill"], list) and len(act["fill"]) == 2):
            raise Refuse(f"{where}: fill takes [selector, text]")
        if "shot" in act:
            sh = act["shot"]
            if not isinstance(sh, dict) or not ID_RE.fullmatch(str(sh.get("id") or "")):
                raise Refuse(f"{where}: shot takes an object with an \"id\" matching {ID_RE.pattern} (it joins the stem)")
            known_keys(f"{where}: shot", sh, SHOT_KEYS)
            if "caption" in sh and not isinstance(sh["caption"], str):
                raise Refuse(f"{where}: shot caption is a text")
            if sh.get("frame", "page") not in ("page", "viewport"):
                raise Refuse(f"{where}: shot frame is \"page\" (the default) or \"viewport\"")
    return actions


def load_manifest(path) -> dict:
    raw = read_json(path, "routes")
    doc = {"routes": raw} if isinstance(raw, list) else raw
    where = f"routes {shown(path)}"
    if not isinstance(doc, dict) or not isinstance(doc.get("routes"), list):
        raise Refuse(f"{where}: expected a list of routes, or an object carrying \"routes\"")
    known_keys(where, doc, TOP_KEYS)
    for k in ("locale", "timezone", "lang_key", "playwright"):
        if k in doc and (not isinstance(doc[k], str) or not doc[k].strip()):
            raise Refuse(f"{where}: \"{k}\" is a non-empty string")
    if "base" in doc:
        check_url(f"{where}: \"base\"", doc["base"])
    if "langs" in doc:
        parse_langs(doc["langs"], f"{where}: \"langs\"")
        if not doc.get("lang_key"):
            raise Refuse(f"{where}: \"langs\" are declared but no \"lang_key\" names the localStorage key to set them with")
    if "boot" in doc:
        b = doc["boot"]
        if not isinstance(b, dict):
            raise Refuse(f"{where}: \"boot\" is an object {{base, start, stop}}")
        known_keys(f"{where}: \"boot\"", b, BOOT_KEYS)
        check_url(f"{where}: \"boot.base\"", b.get("base"))
        argv_of(b.get("start"), f"{where}: \"boot.start\"")
        argv_of(b.get("stop"), f"{where}: \"boot.stop\"")
        if "deadline_s" in b and not (isinstance(b["deadline_s"], (int, float)) and not isinstance(b["deadline_s"], bool)
                                      and b["deadline_s"] > 0):
            raise Refuse(f"{where}: \"boot.deadline_s\" is a number of seconds")
    seen = set()
    for r in doc["routes"]:
        if not isinstance(r, dict):
            raise Refuse(f"{where}: a route is an object")
        rid = str(r.get("id") or "")
        if not ID_RE.fullmatch(rid):
            raise Refuse(f"route id {json.dumps(r.get('id'))}: {ID_RE.pattern} (the PNG stem is cut on \"__\")")
        if rid in seen:
            raise Refuse(f"two routes share the id {json.dumps(rid)}")
        seen.add(rid)
        known_keys(f"route {rid}", r, ROUTE_KEYS)
        if not isinstance(r.get("path"), str) or not r["path"].startswith("/"):
            raise Refuse(f"route {rid}: path must be a string starting with \"/\"")
        if "ready" in r and not isinstance(r["ready"], str):
            raise Refuse(f"route {rid}: ready is a selector")
        if "base" in r and not ID_RE.fullmatch(str(r["base"])):
            raise Refuse(f"route {rid}: base names a --base <name>=<url> and matches {ID_RE.pattern}")
        if "caption" in r and not isinstance(r["caption"], str):
            raise Refuse(f"route {rid}: caption is a text")
        check_actions(f"route {rid}", r.get("actions"))
        if "viewports" in r:
            parse_viewports(r["viewports"])
        if "states" in r:
            if not isinstance(r["states"], list) or not r["states"]:
                raise Refuse(f"route {rid}: states is a non-empty list")
            sseen = set()
            for s in r["states"]:
                if not isinstance(s, dict):
                    raise Refuse(f"route {rid}: a state is an object")
                sid = str(s.get("id") or "")
                if not ID_RE.fullmatch(sid):
                    raise Refuse(f"route {rid}: state id {json.dumps(s.get('id'))} must match {ID_RE.pattern}")
                if sid in sseen:
                    raise Refuse(f"route {rid}: two states share the id {json.dumps(sid)}")
                sseen.add(sid)
                known_keys(f"route {rid} state {sid}", s, STATE_KEYS)
                if "ready" in s and not isinstance(s["ready"], str):
                    raise Refuse(f"route {rid} state {sid}: ready is a selector")
                if "caption" in s and not isinstance(s["caption"], str):
                    raise Refuse(f"route {rid} state {sid}: caption is a text")
                check_actions(f"route {rid} state {sid}", s.get("actions"))
    if "viewports" in doc:
        parse_viewports(doc["viewports"])
    return doc


def only_cells(doc, raw):
    """`--only <route>[/<state>],...` -> the names kept, or None for all; every name must be declared."""
    if raw is None:
        return None
    known = set()
    for r in doc["routes"]:
        known.add(r["id"])
        known.update(f"{r['id']}/{s['id']}" for s in r.get("states", []))
    picked = set()
    for tok in (t.strip() for t in str(raw).split(",")):
        if not tok or tok not in known:
            raise Refuse(f"--only {json.dumps(tok)}: no such route or route/state in the manifest - nothing captured")
        picked.add(tok)
    return picked


def pick_langs(doc, flag) -> list:
    """The languages to capture: --langs, else the manifest's; [''] when none (a stem with no language)."""
    where = "--langs" if flag is not None else "\"langs\""
    spec = flag if flag is not None else doc.get("langs")
    if spec is None:
        return [""]
    langs = parse_langs(spec, where)
    if not doc.get("lang_key"):
        raise Refuse(f"{where}: languages are declared but the manifest names no \"lang_key\" to set them with")
    return langs


def sub_w(v, w):
    """`{w}` is the viewport's width, in a path and in the text of an action: each viewport walks its own story."""
    if isinstance(v, str):
        return v.replace("{w}", str(w))
    if isinstance(v, (list, dict)):
        return [sub_w(x, w) for x in v] if isinstance(v, list) else {k: sub_w(x, w) for k, x in v.items()}
    return v


def plan(doc, viewports, langs=("",), only=None) -> list:
    """route x state x language x viewport, in manifest order - one shot per PNG. A story (one such cell) with `shot`
    actions has one shot at each, named `<state>-<id>` in the stem and the caption's state, and none at its end."""
    shots = []
    for r in doc["routes"]:
        vps = parse_viewports(r["viewports"]) if "viewports" in r else viewports
        states = r["states"] if r.get("states") else [{"id": ""}]
        for s in states:
            if only is not None and r["id"] not in only and f"{r['id']}/{s['id']}" not in only:
                continue
            for lang in langs:
                for vp in vps:
                    acts = sub_w(list(r.get("actions") or []) + list(s.get("actions") or []), vp["w"])
                    for mark in [a["shot"] for a in acts if "shot" in a] or [None]:
                        part = "-".join(x for x in (s["id"], mark["id"] if mark else "") if x)
                        stem = "__".join(x for x in (r["id"], part, lang, vp["label"]) if x)
                        shots.append({"route": r["id"], "path": sub_w(r["path"], vp["w"]), "state": part, "lang": lang, "vp": vp,
                                      "stem": stem, "file": f"{stem}.png", "base": r.get("base"),
                                      "story": (r["id"], s["id"], lang, vp["label"]), "frame": (mark or {}).get("frame"),
                                      "ready": s.get("ready") or r.get("ready") or "body", "actions": acts,
                                      "caption": (mark or {}).get("caption") or s.get("caption") or r.get("caption") or ""})
    if not shots:
        raise Refuse("the manifest declares no route")
    names = [x["stem"] for x in shots]
    if len(set(names)) != len(names):
        raise Refuse("two captures share a stem: " + ", ".join(sorted({n for n in names if names.count(n) > 1})[:3]))
    return shots


def caption_of(shot, m) -> dict:
    """One captions.json entry, as review_page.py reads it; the TV adds `flag` and `note`. `m` is the overflow
    measure of the page at its viewport: {"document": bool, "px": int, "at": selector}."""
    return {"id": shot["stem"], "file": shot["file"], "route": shot["route"], "path": shot["path"],
            "state": " · ".join(x for x in (shot["state"], shot["lang"]) if x), "lang": shot["lang"],
            "viewport": shot["vp"]["label"], "overflow": bool(m["document"] or m["px"] > 0),
            "overflow_doc": bool(m["document"]), "overflow_px": m["px"], "overflow_at": m["at"],
            "caption": shot["caption"]}


def captions_text(caps) -> str:
    return json.dumps(caps, indent=1, ensure_ascii=False) + "\n"


def write_captions(out_dir, caps) -> list:
    """`captions.json` beside the PNGs, whole or not at all; the notes name a PNG in the folder that no entry
    names (review_page.py refuses one) - left in place, never deleted."""
    out_dir = Path(out_dir)
    write_atomic(out_dir / "captions.json", captions_text(caps).encode("utf-8"))
    named = {c["file"] for c in caps}
    stale = sorted(p.name for p in out_dir.iterdir() if p.suffix.lower() == ".png" and p.name not in named)
    if not stale:
        return []
    return [f"{len(stale)} PNG(s) in {shown(out_dir)} are not this run's and were left untouched "
            f"(review_page.py refuses an image no entry names - use a fresh --out): {', '.join(stale[:5])}"]


def tally(shots, caps, fails, fail_on_overflow):
    over = sum(1 for c in caps if c["overflow"])
    counts = {"declared": len(shots), "captured": len(caps), "failed": len(fails), "overflow": over}
    reason = None
    if not shots:
        reason = "no route declared"
    elif not caps:
        reason = "zero captures"
    elif len(caps) < len(shots):
        reason = f"{len(shots) - len(caps)} of {len(shots)} shot(s) not captured"
    elif fail_on_overflow and over:
        reason = f"{over} capture(s) overflow at their viewport"
    return counts, reason


# ------------------------------------------------------------------ the stack: someone else's, or this run's
def answering(base, timeout=1.0) -> bool:
    """Does anything accept a connection at the URL's host and port? A probe only - nothing is sent."""
    u = urlsplit(base)
    port = u.port or (443 if u.scheme == "https" else 80)
    try:
        with socket.create_connection((u.hostname, port), timeout=timeout):
            return True
    except OSError:
        return False


def resolve_bases(raws) -> dict:
    """The --base values as {name: url}: `<url>` is the default (key None), `<name>=<url>` a named one a route picks
    with its "base". A second default, a name twice, a name off the id rule or a value that is no URL is refused."""
    out = {}
    for raw in raws:
        name, sep, url = raw.partition("=")
        if not sep or "://" in name:
            name, url = None, raw
        elif not ID_RE.fullmatch(name):
            raise Refuse(f"--base {json.dumps(raw)}: a name matches {ID_RE.pattern}")
        if name in out:
            raise Refuse("--base: " + ("a second unnamed one - name it <name>=<url>" if name is None else f"the name {name} twice"))
        check_url("--base" if name is None else f"--base {name}", url)
        out[name] = url
    return out


def base_for(bases, shot) -> str:
    return bases[shot["base"]]


def run_cmd(argv, env, secs):
    """(exit code or None, why, the last lines it printed): a command of the manifest, run from the project root with a
    time limit. Its output goes to a temp file, not a pipe: a launcher's detached children may hold a pipe open."""
    with tempfile.TemporaryFile() as f:
        try:
            kid = subprocess.Popen(argv, cwd=str(ROOT), env=env, stdin=subprocess.DEVNULL, stdout=f, stderr=subprocess.STDOUT)
        except OSError as e:
            return None, f"could not start ({type(e).__name__})", ""
        try:
            code = kid.wait(timeout=secs)
            why = f"exited {code}"
        except subprocess.TimeoutExpired:
            kid.kill()
            kid.wait()
            code, why = None, f"was stopped after {secs:g} s"
        f.seek(0)
        tail = " | ".join(f.read()[-2000:].decode("utf-8", "replace").strip().splitlines()[-3:])
    return code, why, tail


def wait_base(base, want, secs) -> bool:
    """Wait until the base answers (want) or goes quiet (not want); False when the time runs out first."""
    end = time.monotonic() + secs
    while True:
        if answering(base, min(1.0, secs)) == want:
            return True
        if time.monotonic() >= end:
            return False
        time.sleep(TUNE["poll_s"])


def owned_stack(boot, task, fn, prog=QUIET):
    """--boot-seed: start the manifest's stack, run fn against it, stop it in every case (a failed start and a crash
    included), then the base must go quiet. -> (fn's result or None, failures, notes)."""
    env = dict(os.environ, PB_TASK=task)
    secs = boot.get("deadline_s") or DEADLINE_S
    start, stop = argv_of(boot["start"], "\"boot.start\""), argv_of(boot["stop"], "\"boot.stop\"")
    fails, crash, got = [], None, None
    try:
        prog.phase = "the stack's start"
        code, why, tail = run_cmd(start, env, secs)
        if code != 0:
            fails.append(f"--boot-seed: the start command {why} - nothing captured" + (f": {tail}" if tail else ""))
        elif not wait_base(boot["base"], True, secs):
            fails.append(f"--boot-seed: {boot['base']} never answered after the start command ({secs:g} s)")
        else:
            got = fn()
    except BaseException as e:          # the stop below runs for a refusal, a crash and an interrupt alike
        crash = e
    prog.phase = "the stack's stop"
    code, why, tail = run_cmd(stop, env, secs)           # every case: a start that failed may have left half a stack
    if code != 0:
        fails.append(f"--boot-seed: the stop command {why}" + (f": {tail}" if tail else ""))
    if not wait_base(boot["base"], False, TUNE["grace_s"]):
        fails.append(f"a stack this run started still answers after the stop command: {boot['base']}")
    if isinstance(crash, Refuse):
        raise Refuse(" · ".join([str(crash)] + fails), crash.counts)
    if crash:
        raise crash
    return got, fails, [f"stack: started and stopped by this run (start: {' '.join(start)} · stop: {' '.join(stop)})"]


# ------------------------------------------------------------------ the browser, never installed
OVERFLOW_JS = r"""(() => {
  const vw = innerWidth, de = document.documentElement, body = document.body;
  const hidden = (el) => {
    for (let n = el; n && n.nodeType === 1; n = n.parentElement) if (n.getAttribute('aria-hidden') === 'true' || n.hasAttribute('inert')) return true;
    return getComputedStyle(el).visibility === 'hidden';
  };
  const inScroller = (el) => {
    for (let n = el.parentElement; n && n !== body && n !== de; n = n.parentElement) {
      const ox = getComputedStyle(n).overflowX;
      if ((ox === 'auto' || ox === 'scroll') && n.scrollWidth > n.clientWidth) return true;
    }
    return false;
  };
  let px = 0, at = '';
  for (const el of body ? body.querySelectorAll('*') : []) {
    const r = el.getBoundingClientRect(), past = r.right - vw;
    if (!(r.width > 0 && r.height > 0) || past <= 1 || past <= px || hidden(el) || inScroller(el)) continue;
    px = past;
    const cls = typeof el.className === 'string' ? el.className.trim().split(/\s+/).filter(Boolean).slice(0, 2) : [];
    at = el.tagName.toLowerCase() + (el.id ? '#' + el.id : '') + cls.map((c) => '.' + c).join('');
  }
  return { document: Math.max(de ? de.scrollWidth : 0, body ? body.scrollWidth : 0) > vw, px: Math.round(px), at };
})()"""
ALIVE_JS = r"""(() => { const b = document.body;
  return !!b && b.childElementCount > 0 && ((b.innerText || '').trim().length > 0 || !!b.querySelector('img,svg,canvas,input,button,video')); })()"""


def lang_script(key, lang) -> str:
    return f"try {{ localStorage.setItem({json.dumps(key)}, {json.dumps(lang)}); }} catch (e) {{}}"


def load_playwright(folder=None):
    """(the Python Playwright's async API, where it came from), or (None, why). A folder named (--playwright,
    else the manifest's) is the only place looked in - the folder itself and a `.venv` inside it; none named,
    the interpreter's own. Never installed."""
    where = "the interpreter"
    if folder:
        top = Path(folder)
        found = [d for d in [top] + sorted(top.glob(".venv/lib/python*/site-packages")) + sorted(top.glob(".venv/Lib/site-packages"))
                 if (d / "playwright").is_dir()]
        if not found:
            return None, f"no `playwright` package in {shown(top)} or its .venv - the install is the lead's"
        where = shown(found[0])
        have = sys.modules.get("playwright.async_api")
        if have is not None and str(found[0]) not in str(getattr(have, "__file__", "")):
            for m in [m for m in sys.modules if m == "playwright" or m.startswith("playwright.")]:
                del sys.modules[m]
        if str(found[0]) not in sys.path:
            sys.path.insert(0, str(found[0]))
    try:
        return importlib.import_module("playwright.async_api"), where
    except ImportError as e:
        return None, f"the Python Playwright does not import from {where} ({e}) - the install is the lead's"


def browser_candidates(a, p) -> list:
    """The browsers a capture tries, in order: --browser, $PB_CAPTURE_BROWSER, --channel, Playwright's pinned build,
    the newest in its cache, the installed channels."""
    out = []

    def push(exe, label):
        if exe and os.path.exists(exe):
            out.append({"executable_path": str(exe), "label": label})
    push(a.browser, f"--browser {a.browser}")
    push(os.environ.get("PB_CAPTURE_BROWSER"), "PB_CAPTURE_BROWSER")
    if a.channel:
        out.append({"channel": a.channel, "label": f"--channel {a.channel}"})
    with contextlib.suppress(Exception):
        push(p.chromium.executable_path, "playwright pinned chromium")
    home = Path.home()
    cache = Path(os.environ.get("PLAYWRIGHT_BROWSERS_PATH") or (
        home / "AppData" / "Local" / "ms-playwright" if os.name == "nt"
        else home / "Library" / "Caches" / "ms-playwright" if sys.platform == "darwin" else home / ".cache" / "ms-playwright"))
    dirs = [d.name for d in cache.iterdir() if d.name.startswith("chromium")] if cache.is_dir() else []
    def rev(name):
        m = re.search(r"-(\d+)$", name)
        return -int(m.group(1)) if m else 0
    for d in sorted(dirs, key=rev):
        for rel in ("chrome-linux64/chrome", "chrome-linux/chrome", "chrome-win/chrome.exe",
                    "chrome-headless-shell-linux64/chrome-headless-shell", "chrome-linux/headless_shell",
                    "chrome-mac/Chromium.app/Contents/MacOS/Chromium"):
            push(cache / d / rel, f"ms-playwright/{d}")
    if not a.channel:
        out += [{"channel": ch, "label": f"channel {ch}"} for ch in ("chrome", "chromium", "msedge")]
    return out


async def open_browser(a, p):
    tried = []
    for c in browser_candidates(a, p):
        try:
            kw = {"channel": c["channel"]} if "channel" in c else {"executable_path": c["executable_path"]}
            return await p.chromium.launch(headless=True, **kw), c["label"]
        except Exception as e:
            tried.append(f"{c['label']}: {str(e).strip().splitlines()[0] if str(e).strip() else type(e).__name__}")
    raise Refuse(f"{NO_BROWSER} (tried {len(tried)}: {' | '.join(tried[:3])})")


# ------------------------------------------------------------------ one capture: context, ready, settle, shot
class Watch:
    """Counts the requests in flight on a page; settled() is true once none has been for a quiet window."""

    def __init__(self, page):
        self.page, self.n, self.last = page, 0, time.monotonic()
        self.on, self.off = self._on, self._off
        for ev, fn in (("request", self.on), ("requestfinished", self.off), ("requestfailed", self.off)):
            page.on(ev, fn)

    def _on(self, _r=None):
        self.n, self.last = self.n + 1, time.monotonic()

    def _off(self, _r=None):
        self.n, self.last = max(0, self.n - 1), time.monotonic()

    async def settled(self, quiet_s, timeout_s) -> bool:
        end = time.monotonic() + timeout_s
        while time.monotonic() < end:
            if self.n == 0 and time.monotonic() - self.last >= quiet_s:
                return True
            await asyncio.sleep(0.005)
        return False

    def stop(self):
        for ev, fn in (("request", self.on), ("requestfinished", self.off), ("requestfailed", self.off)):
            with contextlib.suppress(Exception):
                self.page.remove_listener(ev, fn)


async def open_context(browser, doc, shot):
    """A fresh browser context for one shot, never shared: no storage, cookie or cache carries over."""
    vp = shot["vp"]
    return await browser.new_context(viewport={"width": vp["w"], "height": vp["h"]}, device_scale_factor=1,
                                     reduced_motion="reduce", locale=doc.get("locale") or "en-US",
                                     timezone_id=doc.get("timezone") or "UTC")


async def settle(net, timeout_ms, shot, notes):
    if not await net.settled(TUNE["quiet_s"], timeout_ms / 1000):
        notes.append(f"{shot['stem']}: the network never went quiet - captured after load")


async def ready_wait(page, shot, timeout_ms):
    await page.wait_for_selector(shot["ready"], timeout=min(timeout_ms, READY_MS), state="attached")


async def freeze(page):
    await page.add_style_tag(content=FREEZE)


async def alive(page) -> bool:
    return bool(await page.evaluate(ALIVE_JS))


async def measure(page, shot) -> dict:
    return await page.evaluate(OVERFLOW_JS)


async def screenshot(page, stem, r, full=True) -> bytes:
    """The full-page PNG (the viewport's, for a shot that asks); `Unable to capture screenshot` alone is taken again,
    once, noted and counted."""
    try:
        return await page.screenshot(full_page=full, animations="disabled")
    except Exception as e:
        if not NO_FRAME.search(str(e)):
            raise
        r["retried"].append(stem)
        r["notes"].append(f"{stem}: the browser could not capture the screenshot (Unable to capture screenshot) - taken again once")
        return await page.screenshot(full_page=full, animations="disabled")


def put_png(path, data) -> None:
    write_atomic(path, data)             # a temp file, then a replace: the PNG is whole or not there


async def do_action(page, act, timeout_ms):
    if "click" in act:
        await page.click(act["click"], timeout=timeout_ms)
    elif "fill" in act:
        await page.fill(act["fill"][0], act["fill"][1], timeout=timeout_ms)
    elif "press" in act:
        sel, key = (act["press"][0], act["press"][1]) if isinstance(act["press"], list) else ("body", act["press"])
        await page.press(sel, key, timeout=timeout_ms)
    elif "wait" in act:
        await page.wait_for_selector(act["wait"], timeout=timeout_ms)
    elif "waitMs" in act:
        await page.wait_for_timeout(act["waitMs"])


def is_shot(act) -> bool:
    return "shot" in act


async def snap(page, shot, r, out_dir):
    """One capture of the page as it stands: freeze, the blank test, overflow, the PNG (the viewport's alone for
    `"frame": "viewport"`, a modal being fixed to it), its caption."""
    await freeze(page)
    if not await alive(page):
        raise RuntimeError("the page rendered BLANK (ready matched, nothing drawn)")
    m = await measure(page, shot)
    put_png(out_dir / shot["file"], await screenshot(page, shot["stem"], r, shot["frame"] != "viewport"))
    r["caps"].append(caption_of(shot, m))


async def shoot(browser, doc, story, base, out_dir, timeout_ms, r, prog=QUIET):
    """One story - the shots of a route x state x language x viewport - in its own context: navigate, settle, the ready
    selector, then its actions in order, a `shot` snapping where it stands and the story's one shot with none at its
    end. A failure is a line in r["fails"] naming the first shot not taken, never a half-written PNG."""
    first, left = story[0], list(story)
    prog.begin(first["stem"])
    ctx = await open_context(browser, doc, first)
    try:
        if first["lang"]:
            await ctx.add_init_script(lang_script(doc["lang_key"], first["lang"]))
        page = await ctx.new_page()
        net = Watch(page)
        try:
            url = urljoin(base, first["path"])
            resp = await page.goto(url, wait_until="load", timeout=timeout_ms)
            if resp is not None and resp.status >= 400:
                raise RuntimeError(f"HTTP {resp.status} at {url}")
            await settle(net, timeout_ms, first, r["notes"])
            await ready_wait(page, first, timeout_ms)
            for act in first["actions"]:
                if is_shot(act):
                    await snap(page, left[0], r, out_dir)
                    prog.end(left.pop(0)["stem"], True)
                    if left:
                        prog.begin(left[0]["stem"])
                else:
                    await do_action(page, act, timeout_ms)
            if left:
                await snap(page, left[0], r, out_dir)
                prog.end(left.pop(0)["stem"], True)
        finally:
            net.stop()
    except Exception as e:
        r["fails"].append(f"{(left or story)[0]['stem']} at {first['path']}: {(str(e).strip().splitlines() or [type(e).__name__])[0]}")
        for s in left:
            prog.end(s["stem"], False)
    finally:
        with contextlib.suppress(Exception):
            await ctx.close()


async def capture(a, api, doc, shots, out_dir, bases, timeout_ms, lanes, prog=QUIET):
    """Every story, up to `lanes` (viewport x language) groups at once, each group's stories in order; each group
    keeps its own lists, joined in the groups' order, so captions, failures and notes read the same at any n."""
    async with api.async_playwright() as p:
        prog.phase = "the browser's launch"
        browser, how = await open_browser(a, p)
        prog.phase = "capture"
        try:
            out_dir.mkdir(parents=True, exist_ok=True)
            stories, groups = {}, {}
            for s in shots:
                stories.setdefault(s["story"], []).append(s)
            for k, st in stories.items():
                groups.setdefault((k[3], k[2]), []).append(st)
            mine = [{"caps": [], "fails": [], "notes": [], "retried": []} for _ in groups]
            gate = asyncio.Semaphore(lanes)

            async def lane(group, r):
                async with gate:
                    for story in group:
                        await shoot(browser, doc, story, base_for(bases, story[0]), out_dir, timeout_ms, r, prog)
            await asyncio.gather(*(lane(g, r) for g, r in zip(groups.values(), mine)))
        finally:
            await browser.close()
    order = {s["stem"]: i for i, s in enumerate(shots)}
    caps = sorted((c for r in mine for c in r["caps"]), key=lambda c: order[c["id"]])
    return (caps, [f for r in mine for f in r["fails"]], [f"browser: {how}"] + [n for r in mine for n in r["notes"]],
            sum(len(r["retried"]) for r in mine))


# ------------------------------------------------------------------ the capture command
def run_capture(a, prog=QUIET) -> int:
    """The capture command: a refusal raises having written nothing; past its checks a browser opens. `prog` is stopped
    before the counts line (and by `main` when this raises)."""
    routes = Path(a.routes).resolve() if a.routes else HERE / "routes.json"
    doc = load_manifest(routes)
    if a.boot_seed and a.bases:
        raise Refuse("--base and --boot-seed name two different stacks - pass one (--boot-seed starts and stops its own)")
    if not a.out:
        raise Refuse("--out <dir> is required")
    task = a.task or os.environ.get("PB_TASK") or ""
    if a.boot_seed and "boot" not in doc:
        raise Refuse("--boot-seed: the manifest declares no \"boot\" {base, start, stop}")
    if a.boot_seed and not task:
        raise Refuse("--boot-seed needs --task <ID> (or $PB_TASK): the launcher keys its logs by task")
    bases = resolve_bases(a.bases)
    if a.boot_seed:
        bases = {None: doc["boot"]["base"]}
    elif None not in bases and doc.get("base"):
        bases[None] = doc["base"]
    raw_t = DEFAULT_TIMEOUT_MS if a.timeout_ms is None else a.timeout_ms
    if not re.fullmatch(r"[1-9]\d*", str(raw_t)):
        raise Refuse(f"--timeout-ms {json.dumps(a.timeout_ms)}: a whole number of milliseconds")
    raw_l = "1" if a.lanes is None else str(a.lanes)
    if not (re.fullmatch(r"\d+", raw_l) and 1 <= int(raw_l) <= 8):
        raise Refuse(f"--lanes {json.dumps(a.lanes)}: a whole number from 1 to 8")
    viewports = parse_viewports(a.viewports or doc.get("viewports") or DEFAULT_VIEWPORTS)
    shots = plan(doc, viewports, pick_langs(doc, a.langs), only_cells(doc, a.only))
    used = sorted({s["base"] for s in shots}, key=str)
    if None in used and None not in bases:
        raise Refuse("--base <url> is required (or a \"base\" in the manifest, or --boot-seed)")
    if a.boot_seed and used != [None]:
        raise Refuse(f"--boot-seed starts one stack: a route names the base {', '.join(str(n) for n in used if n)}")
    if [n for n in used if n not in bases]:
        raise Refuse("a route names the base " + ", ".join(str(n) for n in used if n not in bases) + " and no --base <name>=<url> gives it")
    for n in used:
        up = answering(bases[n])
        if a.boot_seed and up:
            raise Refuse(f"--boot-seed: {NOT_RUN_STACK} - {bases[n]} already answers; not reused, not stopped, nothing started")
        if not a.boot_seed and not up:
            raise Refuse(f"--base {bases[n]}: not answering - nothing started, nothing written")
    folder = a.playwright or (str(ROOT / doc["playwright"]) if doc.get("playwright") else None)
    api, why = load_playwright(folder)
    counts = {"declared": len(shots), "captured": 0, "failed": 0}
    if api is None:
        raise Refuse(f"{NOT_RUN_PW} - {why}", counts=counts)
    out_dir = Path(a.out).resolve()
    prog.start(len(shots), int(raw_l))

    def run():
        caps, fails, notes, retried = asyncio.run(capture(a, api, doc, shots, out_dir, bases, int(raw_t), int(raw_l), prog))
        return caps, fails, notes + write_captions(out_dir, caps), retried
    if a.boot_seed:
        got, more, note = owned_stack(doc["boot"], task, run, prog)
        caps, fails, notes, retried = got or ([], [], [], 0)
        fails, notes = fails + more, notes + note
    else:
        caps, fails, notes, retried = run()
    counts, reason = tally(shots, caps, fails, a.fail_on_overflow)
    counts["retried"] = retried          # last: the four counts before it read as before
    prog.stop()                          # before the counts line: no progress line after it
    return verdict(a, "capture", counts, fails, notes, reason)


def cmd_browsers(a) -> int:
    file = Path(a.routes).resolve() if a.routes else HERE / "routes.json"
    doc = load_manifest(file) if a.routes or file.is_file() else {}
    folder = a.playwright or (str(ROOT / doc["playwright"]) if doc.get("playwright") else None)
    api, why = load_playwright(folder)
    if api is None:
        raise Refuse(f"{NOT_RUN_PW} - {why}")

    async def listed():
        async with api.async_playwright() as p:
            return browser_candidates(a, p)
    found = asyncio.run(listed())
    notes = [f"playwright: found, resolved from {why}"] + [
        c["label"] + (f" -> {c['executable_path']}" if "executable_path" in c else " (probed by launching)") for c in found]
    return verdict(a, "browsers", {"playwright": 1, "candidates": len(found)}, [], notes, None if found else NO_BROWSER)


# ------------------------------------------------------------------ selftest, red-armed
# Offline: python builtins, 127.0.0.1 only, one temp folder removed at the end. No browser: a call that needs
# one is checked to end NO-GO and write nothing. The two-driver check runs `capture_web.mjs`, when node and the
# file are beside, against a synthetic Playwright written into the temp folder, on the same fixture
# `routes.json`, and compares the captures and the captions.json - key for key.

FIXTURE = {
    "_note": "the selftest's fixture", "base": "http://127.0.0.1:9", "viewports": "1280x800,390x844",
    "lang_key": "app.lang", "langs": ["en", "fr"],
    "routes": [
        {"id": "home", "path": "/", "ready": "#app", "caption": "the front page", "actions": [{"click": "#menu"}],
         "states": [{"id": "empty", "caption": "nothing yet"},
                    {"id": "full", "ready": "#list",
                     "actions": [{"fill": ["#q", "text"]}, {"press": "Enter"}, {"wait": "#hit"}, {"waitMs": 10}]}]},
        {"id": "about.us", "path": "/about", "viewports": "360x640"},
        {"id": "plain", "path": "/p?x=1", "ready": "main", "states": [{"id": "a", "caption": "c"}]},
    ],
}
FLAG_SETS = (("the manifest's own viewports and languages", []),
             ("--viewports, --langs, --only and --lanes", ["--viewports", "800x600,420x900", "--langs", "fr",
                                                          "--only", "home/empty,about.us,plain", "--lanes", "4"]))

FAKE_PLAYWRIGHT = r"""'use strict';
const PNG = Buffer.from('89504e470d0a1a0a', 'hex');
const measure = (vw) => (vw < 500 ? { document: true, px: 12, at: 'div#wide.row' } : { document: false, px: 0, at: '' });
const newPage = (vw) => {
  let url = '';
  let acts = 0;
  return {
    on() {}, off() {},
    async goto(u) { url = u; return { status: () => 200 }; },
    async waitForSelector() {}, async click() { acts += 1; }, async fill() { acts += 1; }, async press() { acts += 1; }, async waitForTimeout() {},
    async addStyleTag() {},
    async evaluate(src) { return /childElementCount/.test(String(src)) ? true : measure(vw); },
    async screenshot(o) { return Buffer.concat([PNG, Buffer.from(JSON.stringify({ url, acts, full: !!(o && o.fullPage) }))]); },
    async close() {},
  };
};
module.exports = { chromium: {
  executablePath: () => process.execPath,
  launch: async () => ({
    newContext: async (o) => ({ addInitScript: async () => {}, newPage: async () => newPage(o.viewport.width), close: async () => {} }),
    close: async () => {},
  }),
} };
"""


FAKE_PW_PY = r'''import asyncio, json, time, urllib.request
from urllib.error import HTTPError
STATE = {}


def reset(exes=(), channels=(), exe=None):
    STATE.clear()
    STATE.update(contexts=[], open=0, max_open=0, waits=[], exes=list(exes), channels=list(channels), exe=exe)


class Error(Exception):
    pass


class Page:
    def __init__(self, ctx):
        self.ctx, self.t0, self.body, self.on_, self.frozen, self.taken, self.inflight, self.status, self.acts, self.url = ctx, 0, {}, {}, False, 0, 0, 200, 0, ''

    def on(self, ev, fn):
        self.on_.setdefault(ev, []).append(fn)

    def remove_listener(self, ev, fn):
        self.on_[ev].remove(fn)

    def emit(self, ev):
        self.inflight += 1 if ev == "request" else -1
        for fn in list(self.on_.get(ev, [])):
            fn(None)

    def present(self, sel):
        late = self.body.get("late", {})
        return sel == "body" or sel in self.body.get("has", []) or (sel in late and time.monotonic() - self.t0 >= late[sel])

    async def goto(self, url, wait_until=None, timeout=None):
        self.url = url

        def get():
            try:
                with urllib.request.urlopen(url, timeout=5) as r:
                    return r.status, json.loads(r.read())
            except HTTPError as e:
                return e.code, {}
        self.status, self.body = await asyncio.get_running_loop().run_in_executor(None, get)
        self.t0 = time.monotonic()
        await asyncio.sleep(self.body.get("slow", 0))
        if self.body.get("busy"):
            self.emit("request")
            asyncio.get_running_loop().call_later(self.body["busy"], self.emit, "requestfinished")
        return self

    async def wait_for_selector(self, sel, timeout=30000, state="visible"):
        STATE["waits"].append([sel, state, timeout])
        end = time.monotonic() + timeout / 1000
        while not self.present(sel):
            if time.monotonic() > end:
                raise Error(f"Timeout {timeout}ms exceeded waiting for {sel}")
            await asyncio.sleep(0.01)

    async def click(self, sel, *a, **k):
        self.acts += 1
        await self.wait_for_selector(sel, 1)

    fill = press = click
    wait_for_timeout = lambda self, ms: asyncio.sleep(ms / 1000)

    async def add_style_tag(self, content=""):
        self.frozen = True

    async def evaluate(self, js):
        if "childElementCount" in js:
            return self.body.get("draw", True)
        wide = self.body.get("wide") and self.ctx.vw < 500
        return {"document": True, "px": 12, "at": "div#wide.row"} if wide else {"document": False, "px": 0, "at": ""}

    async def screenshot(self, full_page=False, animations=None):
        self.taken += 1
        if self.taken <= self.body.get("noframe", 0) or self.body.get("shotfail"):
            raise Error("Page.screenshot: " + ("Unable to capture screenshot" if self.taken <= self.body.get("noframe", 0) else "Target closed"))
        late = all(self.present(s) for s in self.body.get("late", {}))
        return bytes.fromhex("89504e470d0a1a0a") + json.dumps({"late": late, "busy": self.inflight > 0, "frozen": self.frozen,
                                                               "acts": self.acts, "full": full_page, "who": self.body.get("who"), "url": self.url}).encode()


class Context:
    def __init__(self, o):
        self.o, self.vw, self.scripts, self.shut = o, o["viewport"]["width"], [], False
        STATE["contexts"].append(self)
        STATE["open"] += 1
        STATE["max_open"] = max(STATE["max_open"], STATE["open"])

    async def add_init_script(self, s):
        self.scripts.append(s)

    async def new_page(self):
        await asyncio.sleep(0)
        return Page(self)

    async def close(self):
        STATE["open"] -= not self.shut
        self.shut = True


class Browser:
    async def new_context(self, **o):
        await asyncio.sleep(0)
        return Context(o)

    async def close(self):
        pass


class Chromium:
    executable_path = property(lambda self: STATE["exe"] or "/no/such/chrome")

    async def launch(self, headless=True, channel=None, executable_path=None):
        if channel in STATE["channels"] or executable_path in STATE["exes"]:
            return Browser()
        raise Error("not installed")


class async_playwright:
    async def __aenter__(self):
        return type("PW", (), {"chromium": Chromium()})()

    async def __aexit__(self, *a):
        return False


reset()
'''


STACK_SERVER = ("import http.server, json, sys\n"
                "class H(http.server.BaseHTTPRequestHandler):\n"
                "    def do_GET(self):\n"
                "        d = json.dumps({'has': ['#app'], 'who': 'owned'}).encode()\n"
                "        self.send_response(200); self.send_header('Content-Length', str(len(d))); self.end_headers(); self.wfile.write(d)\n"
                "    def log_message(self, *a): pass\n"
                "http.server.ThreadingHTTPServer(('127.0.0.1', int(sys.argv[1])), H).serve_forever()\n")
LAUNCHER = r'''import json, os, signal, subprocess, sys
verb, port, state = sys.argv[1:4]
st = json.load(open(state)) if os.path.exists(state) else {"calls": [], "pids": []}
st["calls"].append(verb + ":" + os.environ.get("PB_TASK", ""))
if verb.startswith("start"):       # `start-fail` starts the stack, then fails: half a stack left running
    st["pids"].append(subprocess.Popen([sys.executable, "-c", sys.argv[4], port], stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
                                       stderr=subprocess.DEVNULL, start_new_session=True).pid)
elif verb == "stop":               # `stop-noop` stops nothing
    for pid in st["pids"]:
        try:
            os.kill(pid, signal.SIGTERM)
        except OSError:
            pass
json.dump(st, open(state, "w"))
sys.exit(3 if verb == "start-fail" else 0)
'''


def free_url() -> str:
    """A loopback URL whose port nothing holds, for the moment."""
    sock = socket.socket()
    sock.bind(("127.0.0.1", 0))
    url = f"http://127.0.0.1:{sock.getsockname()[1]}"
    sock.close()
    return url


def serve(pages):
    """A real HTTP server on 127.0.0.1 (a thread): path -> (status, body); a dict is JSON, a text is HTML."""
    class H(http.server.BaseHTTPRequestHandler):
        def do_GET(self):
            status, body = pages.get(urlsplit(self.path).path, (404, {}))
            data = (json.dumps(body) if isinstance(body, dict) else body).encode()
            self.send_response(status)
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)

        def log_message(self, *args):
            pass
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), H)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv, f"http://127.0.0.1:{srv.server_address[1]}"


@contextlib.contextmanager
def patched(**fns):
    """Plant a bug: replace some of this file's own functions for a moment."""
    old = {k: globals()[k] for k in fns}
    globals().update(fns)
    try:
        yield
    finally:
        globals().update(old)


def png_marks(folder) -> dict:
    """What the synthetic Playwright wrote into each PNG: the late node there, the network busy, the page frozen."""
    return {p.name: json.loads(p.read_bytes()[8:]) for p in sorted(Path(folder).glob("*.png"))}


def selftest_capture(t, tmp, nopw):
    """The capture itself, on a synthetic Playwright written into the temp folder (real HTTP to a fixture server, a
    fake page): the ready wait, the settle, a fresh context per shot, overflow at the narrow viewport, each PNG whole
    or not there. Never a proof of a real browser: `selftest --live` is that."""
    pwdir = tmp / "pw_ok"
    (pwdir / "playwright").mkdir(parents=True)
    (pwdir / "playwright" / "__init__.py").write_text("", encoding="utf-8")
    (pwdir / "playwright" / "async_api.py").write_text(FAKE_PW_PY, encoding="utf-8")
    api, where = load_playwright(pwdir)
    t.check("a Playwright named by --playwright is loaded from that folder alone; a folder without one is refused, never searched around",
            api is not None and str(pwdir) in api.__file__ and "no `playwright` package" in (load_playwright(nopw)[1] or ""), where)
    TUNE["quiet_s"] = 0.01
    exe = tmp / "chrome-fake"
    exe.write_text("x", encoding="utf-8")
    srv, base = serve({"/": (200, {"has": ["#app", "#menu"], "busy": 0.02}),
                       "/late": (200, {"has": [], "late": {"#list": 0.4}, "slow": 0.05}), "/about": (200, {"has": ["main"], "wide": True}),
                       "/blank": (200, {"has": ["#app"], "draw": False}), "/gone": (404, {}), "/none": (200, {"has": []}),
                       "/frame": (200, {"has": ["#app"], "noframe": 1}), "/frame2": (200, {"has": ["#app"], "noframe": 2}),
                       "/closed": (200, {"has": ["#app"], "shotfail": True}),
                       "/u/1280": (200, {"has": ["#app", "#name-1280"]}), "/u/390": (200, {"has": ["#app", "#name-390"]})})
    n = [0]

    def go(doc, extra=(), out=None):
        n[0] += 1
        o, f = tmp / (out or f"cap{n[0]}"), tmp / f"cap{n[0]}.json"
        f.write_text(json.dumps(doc), encoding="utf-8")
        api.reset(exes=[str(exe)])
        code, text = call(["--routes", str(f), "--base", base, "--out", str(o), "--playwright", str(pwdir), "--browser", str(exe)]
                          + list(extra), {"PB_TASK": None})
        return code, text, o, json.loads((o / "captions.json").read_text(encoding="utf-8")) if (o / "captions.json").is_file() else None

    def names(o):
        return sorted(x.name for x in o.iterdir())
    try:
        man = {"viewports": "1280x800,390x844", "lang_key": "app.lang", "langs": ["en", "fr"], "routes": [
            {"id": "home", "path": "/", "ready": "#app", "caption": "front", "states": [{"id": "empty"}, {"id": "full", "ready": "#menu", "actions": [
                {"click": "#menu"}, {"fill": ["#app", "x"]}, {"press": "Enter"}, {"wait": "#app"}, {"waitMs": 1}]}]},
            {"id": "late", "path": "/late", "ready": "#list", "viewports": "390x844"}, {"id": "about", "path": "/about", "ready": "main"}]}
        zero = {"document": False, "px": 0, "at": ""}
        shots = plan(man, parse_viewports(man["viewports"]), ["fr"])
        want = [caption_of(s, fake_measure(s["vp"]["w"]) if s["route"] == "about" else zero) for s in shots]
        code, text, o, caps = go(man, ["--langs", "fr"])
        t.check("the capture ends GO: 7 declared, 7 captured, none failed, 1 overflow, none retried",
                code == 0 and "capture: declared=7 · captured=7 · failed=0 · overflow=1 · retried=0" in text and "=== GO ===" in text, text)
        t.check("captions.json is the planned captions in the plan's order, the overflow the page measured, one PNG per stem, no temp file",
                caps == want and names(o) == sorted([s["file"] for s in shots] + ["captions.json"]), names(o))
        t.check("every PNG was taken after its ready selector (the late node there), the network quiet, the page frozen",
                all(m["late"] and not m["busy"] and m["frozen"] for m in png_marks(o).values()), png_marks(o))
        ctxs, waits = api.STATE["contexts"], api.STATE["waits"]
        t.check("a fresh context per shot, at its viewport, en-US, UTC, reduced motion, the language set before the page's first script",
                len(ctxs) == 7 and sorted(c.o["viewport"]["width"] for c in ctxs) == sorted(s["vp"]["w"] for s in shots)
                and all(c.o["locale"] == "en-US" and c.o["timezone_id"] == "UTC" and c.o["reduced_motion"] == "reduce"
                        and len(c.scripts) == 1 and "app.lang" in c.scripts[0] and '"fr"' in c.scripts[0] for c in ctxs))
        t.check("every ready selector was waited on, attached, for 5 s at most: #app, #menu, #list, main - once per shot",
                sorted({w[0] for w in waits if w[1] == "attached"}) == ["#app", "#list", "#menu", "main"]
                and [w[2] for w in waits if w[1] == "attached"] == [5000] * 7, waits[:4])
        t.check("overflow is measured at the narrowest viewport: the 390 shot of the wide page is flagged, the 1280 one is not",
                [c["overflow"] for c in caps if c["route"] == "about"] == [False, True])
        code4, _, o4, caps4 = go(man, ["--langs", "fr", "--lanes", "4"])
        t.check("--lanes 4 against --lanes 1: the same captions.json bytes, the shots really in flight together, and one at a time at 1",
                code4 == 0 and (o4 / "captions.json").read_bytes() == (o / "captions.json").read_bytes() and api.STATE["max_open"] > 1
                and (go(man, ["--langs", "fr"])[0], api.STATE["max_open"]) == (0, 1), api.STATE["max_open"])
        selftest_progress(t, tmp, api, pwdir, exe, base)
        bad = {"routes": [{"id": "ok", "path": "/", "ready": "#app"}, {"id": "gone", "path": "/gone"}, {"id": "none", "path": "/none", "ready": "#nowhere"},
                          {"id": "blank", "path": "/blank", "ready": "#app"}, {"id": "act", "path": "/", "ready": "#app", "actions": [{"click": "#nope"}]}]}
        small = ["--viewports", "800x600", "--timeout-ms", "150"]
        code, text, ob, capsb = go(bad, small)
        t.check("an HTTP status >= 400, a ready selector that never appears, a BLANK page, an action that throws: four NO-GO shots, one captured, "
                "and a failed shot leaves no PNG and no temp file",
                code == 1 and "declared=5 · captured=1 · failed=4" in text and "=== NO-GO: 4 of 5 shot(s) not captured ===" in text
                and all(x in text for x in ("HTTP 404", "BLANK", "#nowhere", "#nope")) and names(ob) == ["captions.json", "ok__800x600.png"], text)
        fr = {"routes": [{"id": "frame", "path": "/frame"}, {"id": "frame2", "path": "/frame2"}, {"id": "closed", "path": "/closed"}]}
        code, text, of, _ = go(fr, small)
        t.check("`Unable to capture screenshot` is taken again once, noted and counted; a second failure and any other error fail the shot",
                "captured=1 · failed=2 · overflow=0 · retried=2" in text and "NOTE frame__800x600: the browser could not capture" in text
                and names(of) == ["captions.json", "frame__800x600.png"], text)
        plain = {"routes": [{"id": "ok", "path": "/", "ready": "#app"}]}
        real = TUNE["replace"]

        def refuse(src, dst):
            if str(dst).endswith(".png"):
                raise PermissionError(13, "held")
            return real(src, dst)
        TUNE["replace"], TUNE["tries"] = refuse, 1
        try:
            code, text, oh, _ = go(plain, small)
        finally:
            TUNE["replace"], TUNE["tries"] = real, 6
        t.check("a PNG whose replace is refused for good: the shot fails, no PNG, no temp file left", code == 1 and names(oh) == ["captions.json"], names(oh))
        (tmp / "stale").mkdir()
        (tmp / "stale" / "old.png").write_bytes(b"x")
        code, text, _, _ = go(plain, small, out="stale")
        t.check("a stale PNG in --out is named in a NOTE and left in place", "old.png" in text and (tmp / "stale" / "old.png").exists(), text)
        code, text, _, _ = go(man, ["--langs", "fr", "--fail-on-overflow"])
        t.check("overflow fails the run only with --fail-on-overflow", code == 1 and "1 capture(s) overflow at their viewport" in text, text)
        code, text = call(["--routes", str(tmp / "cap1.json"), "--base", base, "--out", str(tmp / "nobrowser"), "--playwright", str(pwdir)], {"PB_TASK": None})
        t.check("no browser that launches: NO-GO naming what was tried, nothing written",
                code == 1 and NO_BROWSER in text and not (tmp / "nobrowser").exists(), text)
        cache, other = tmp / "cache", tmp / "chrome-other"
        (cache / "chromium-1000" / "chrome-linux").mkdir(parents=True)
        (cache / "chromium-1000" / "chrome-linux" / "chrome").write_text("x", encoding="utf-8")
        other.write_text("x", encoding="utf-8")
        api.reset(exe=str(other))
        code, text = call(["browsers", "--playwright", str(pwdir), "--browser", str(exe)], {"PB_CAPTURE_BROWSER": str(other), "PLAYWRIGHT_BROWSERS_PATH": str(cache)})
        labels = [x[5:].split(" ->")[0] for x in text.splitlines() if x.startswith("NOTE ") and "playwright:" not in x]
        t.check("`browsers` lists, in order: --browser, $PB_CAPTURE_BROWSER, the pinned build, the cache, the channels",
                code == 0 and "candidates=7" in text and labels[:4] == [f"--browser {exe}", "PB_CAPTURE_BROWSER", "playwright pinned chromium",
                "ms-playwright/chromium-1000"] and labels[4:] == [f"channel {c} (probed by launching)" for c in ("chrome", "chromium", "msedge")], labels)
        code, text = call(["--routes", str(tmp / "cap1.json"), "--base", base, "--out", str(tmp / "p"), "--playwright", str(nopw)], {"PB_TASK": None})
        with patched(load_playwright=lambda folder=None: (api, "the synthetic one")):
            code2, text2 = call(["--routes", str(tmp / "cap1.json"), "--base", base, "--out", str(tmp / "p2"), "--playwright", str(nopw)], {"PB_TASK": None})
        t.plant("a missing Playwright that reads as present: the NOT RUN (playwright missing) answer is gone", NOT_RUN_PW in text and NOT_RUN_PW not in text2, text2)

        # what the second build adds: mid-story shots, {w}, --base named
        srv2, base2 = serve({"/admin": (200, {"has": ["#app"], "who": "second"})})
        story = {"routes": [{"id": "tour", "path": "/", "ready": "#app", "caption": "the tour", "states": [{"id": "menu", "actions": [
            {"click": "#menu"}, {"shot": {"id": "open", "caption": "menu open"}}, {"fill": ["#app", "x"]}, {"shot": {"id": "typed", "frame": "viewport"}}]}]}]}
        vp8 = ["--viewports", "800x600"]
        code, text, osh, csh = go(story, vp8)
        marks, shot_ctx = png_marks(osh), len(api.STATE["contexts"])
        t.check("a story with two `shot`s: one PNG at each, named <state>-<id>, none at its end, both from one context",
                code == 0 and "declared=2 · captured=2 · failed=0" in text and sorted(marks) == ["tour__menu-open__800x600.png", "tour__menu-typed__800x600.png"]
                and shot_ctx == 1, (text, sorted(marks), shot_ctx))
        t.check("each shot was taken where the story stood (1 action done, then 2), the viewport's alone for \"frame\": \"viewport\"; "
                "its caption, else the state's, else the route's, and the shot in the state field",
                [(m["acts"], m["full"]) for m in marks.values()] == [(1, True), (2, False)]
                and [(c["state"], c["caption"]) for c in csh] == [("menu-open", "menu open"), ("menu-typed", "the tour")], (marks, csh))
        cut = {"routes": [dict(story["routes"][0], id="cut", states=[{"id": "s", "actions": [{"shot": {"id": "a"}}, {"click": "#nope"}, {"shot": {"id": "b"}}]}])]}
        code, text, ocut, _ = go(cut, vp8 + ["--timeout-ms", "150"])
        t.check("a story that fails after its first shot: that PNG stays, the next shot is the failure, the counts say 1 of 2",
                code == 1 and "declared=2 · captured=1 · failed=1" in text and "FAIL cut__s-b__800x600 at /" in text
                and names(ocut) == ["captions.json", "cut__s-a__800x600.png"], text)
        with patched(alive=lambda p: asyncio.sleep(0, False)):
            code, text, _, _ = go(story, vp8)
        t.check("a shot taken on a BLANK page: the failure names that shot, not the next one", code == 1 and "FAIL tour__menu-open__800x600 at /" in text, text[-200:])
        with patched(is_shot=lambda act: False):
            code, text, _, _ = go(story, vp8)
        t.plant("a `shot` action that is not read as one: the story ends with one capture of two", "captured=2" not in text, text[-160:])
        with patched(screenshot=lambda pg, stem, r, full=True: pg.screenshot(full_page=True)):
            _, _, ofr, _ = go(story, vp8)
        t.plant("a shot's \"frame\": \"viewport\" not honoured: every shot is the full page", all(m["full"] for m in png_marks(ofr).values()))
        wide = {"routes": [{"id": "me", "path": "/u/{w}", "ready": "#app", "actions": [{"fill": ["#name-{w}", "x"]}]}]}
        code, text, _, cw = go(wide)
        t.check("`{w}` is the viewport's width in a path and in an action's text: each viewport walks its own story",
                code == 0 and [c["path"] for c in cw] == ["/u/1280", "/u/390"] and "captured=2" in text, text)
        with patched(sub_w=lambda v, w: v):
            code, text, _, _ = go(wide)
        t.plant("a `{w}` left as written: the path is asked for as it stands and fails", code == 1 and "failed=2" in text, text[-160:])
        two = {"routes": [{"id": "home", "path": "/", "ready": "#app"}, {"id": "admin", "path": "/admin", "ready": "#app", "base": "adm"}]}
        try:
            code, text, o2, c2 = go(two, ["--base", f"adm={base2}"] + vp8)
            t.check("`--base` repeated and named: a route picks its stack by name, the others the unnamed one",
                    code == 0 and {k: m["who"] for k, m in png_marks(o2).items()} == {"admin__800x600.png": "second", "home__800x600.png": None}, text)
            with patched(base_for=lambda bases, shot: bases[None]):
                code, text, _, _ = go(two, ["--base", f"adm={base2}"] + vp8)
            t.plant("every route sent to the unnamed base: the named route lands on the wrong stack and fails", code == 1 and "HTTP 404" in text, text[-160:])
        finally:
            srv2.shutdown()
        selftest_stack(t, tmp, api, pwdir, exe)

        # one plant per failure the Fail line names: a bug put in this file, and the check that must go red
        gap = lambda *a, **k: asyncio.sleep(0)
        shared = []

        async def one_context(browser, doc, shot):
            shared.append(shared[0] if shared else await open_ctx(browser, doc, shot))
            return shared[0]

        def half_png(path, data):
            Path(path).write_bytes(data[:5])
            raise OSError("disk full")
        open_ctx, late = open_context, {"routes": [r for r in man["routes"] if r["id"] == "late"]}
        clean = go(late, ["--viewports", "390x844"])
        t.check("the late route's clean run at the default timeout captures at least one PNG, filled in and frozen (zero PNGs never reads as a pass)",
                clean[0] == 0 and bool(png_marks(clean[2])) and all(m["late"] and m["frozen"] for m in png_marks(clean[2]).values()), clean[1][-200:])
        for name, patch, doc, extra, bug in (
                ("a capture with no wait on its ready selector: the PNG is taken before the page filled in", dict(ready_wait=gap), late,
                 ["--viewports", "390x844"], lambda r: not all(m["late"] for m in png_marks(r[2]).values())),
                ("a capture with no settle: a request still in flight when the PNG is taken", dict(settle=gap), plain, small,
                 lambda r: any(m["busy"] for m in png_marks(r[2]).values())),
                ("a capture that never freezes animations: not frozen in the PNG", dict(freeze=gap), late, ["--viewports", "390x844"],
                 lambda r: not all(m["frozen"] for m in png_marks(r[2]).values())),
                ("an overflow never measured: the narrow viewport reads clean", dict(measure=lambda p, s: asyncio.sleep(0, zero)), man,
                 ["--langs", "fr"], lambda r: not any(c["overflow"] for c in r[3])),
                ("a blank page counted as captured: the run no longer reads 4 failures", dict(alive=lambda p: asyncio.sleep(0, True)), bad, small,
                 lambda r: "failed=4" not in r[1]),
                ("a PNG written straight to its name: a half-written PNG left behind", dict(put_png=half_png), plain, small,
                 lambda r: any(x.suffix == ".png" for x in r[2].iterdir())),
                ("a screenshot never taken again: the shot that needed it is lost", dict(screenshot=lambda pg, stem, r, full=True: pg.screenshot(full_page=True)), fr, small,
                 lambda r: "retried=2" not in r[1]),
                ("one context shared by every shot: fewer contexts than shots", dict(open_context=one_context), man, ["--langs", "fr"],
                 lambda r: len(api.STATE["contexts"]) < 7)):
            with patched(**patch):
                got = go(doc, extra)
            t.plant(name, bug(got), got[1][-200:])
    finally:
        srv.shutdown()
        TUNE["quiet_s"] = 0.1


class Rec:
    """A stream that keeps what it is given, in order, from any thread; never a terminal."""

    def __init__(self):
        self.text, self.lock = "", threading.Lock()

    def write(self, s):
        with self.lock:
            self.text += s
        return len(s)

    def flush(self):
        pass

    def isatty(self):
        return False

    def lines(self):
        with self.lock:
            return self.text.splitlines(keepends=True)


def selftest_progress(t, tmp, api, pwdir, exe, base):
    """A piped run is never silent (m1_contrat.md §14.3, item 4): on a held clock, the lines and their numbers; on a fast
    clock (a millisecond read as a second), whole runs through main - a line per shot, a heartbeat, the verdict last,
    nothing after it, none with --json; and the plants: a line after the stop, the run silent again, a heartbeat that
    outlives the capture."""
    clk = [0.0]
    hs = Rec()
    hp = Progress(hs, lambda: clk[0])
    hp.total, hp.lanes = 4, 2
    clk[0] = 29.9
    quiet0 = hp.beat()
    clk[0] = 31.0
    beat1 = hp.beat()
    hp.begin("a__390x844")
    hp.begin("b__390x844")
    clk[0] = 40.0
    hp.end("a__390x844", True)
    clk[0] = 69.9
    quiet1 = hp.beat()
    hp.begin("c__390x844")
    clk[0] = 71.0
    hp.beat()
    hp.end("b__390x844", False)
    t.check("on a held clock: no heartbeat before 30 s of silence, one after; a line per shot that ends, ok or FAIL, its time, "
            "the count, elapsed and a numeric ETA",
            not quiet0 and beat1 and not quiet1 and hs.lines() == [
                "progress: still running capture · elapsed 31 s · ETA ~1 min\n",              # nothing ended: 31 s x 4 left / 2 lanes
                "progress: shot a__390x844 ok 9.00 s · 1/4 shots · elapsed 40 s · ETA ~2 min\n",   # 40 s per shot x 3 left
                "progress: still running b__390x844 +1 · elapsed 1 min · ETA ~4 min\n",       # the oldest in flight, +1; 71 s x 3 left
                "progress: shot b__390x844 FAIL 40 s · 2/4 shots · elapsed 1 min · ETA ~1 min\n"], hs.lines())
    hp.stop()
    clk[0] = 500.0
    t.plant("a line after the stop: none is written - the heartbeat, a shot, a bare line",
            [hp.beat(), hp.end("c__390x844", True), hp.say("x")] == [False] * 3 and len(hs.lines()) == 4, hs.lines()[4:])

    man = tmp / "progress.json"
    man.write_text(json.dumps({"routes": [{"id": "slow", "path": "/late", "ready": "#list"}]}), encoding="utf-8")
    stems = ("slow__1280x800", "slow__390x844")

    def loud(lines):
        lines = [x for x in lines if x.startswith("progress")]
        return (all(sum(x.startswith(f"progress: shot {s} ok ") for x in lines) == 1 for s in stems)
                and any(re.match(r"progress: still running slow__\d+x\d+ · elapsed \d[^·]* · ETA ~\d", x) for x in lines)
                and all(re.fullmatch(r"progress: [^\r\n]+\n", x) for x in lines))

    def run(cls, out, extra=()):
        rec, made, live, real = Rec(), [], [], verdict

        def seen(*args, **kw):                                   # the progress, still on as the verdict prints?
            live.append(any(m.on for m in made))
            return real(*args, **kw)

        class Kept(cls):
            def __init__(self, *args, **kw):
                super().__init__(*args, **kw)
                made.append(self)
        saved = dict(PROGRESS)
        PROGRESS.update(clock=lambda: time.monotonic() * 1000, poll_s=0.005, stream=rec)
        api.reset(exes=[str(exe)])
        try:
            with patched(Progress=Kept, verdict=seen), contextlib.redirect_stdout(rec):
                code = main(["--routes", str(man), "--base", base, "--out", str(tmp / out), "--playwright", str(pwdir),
                             "--browser", str(exe), "--viewports", "1280x800,390x844", *extra])
            n = len(rec.lines())
            time.sleep(0.08)
            return code, rec.lines(), len(rec.lines()) - n, live
        finally:
            PROGRESS.update(saved)
            for m in made:
                m.on = False
                m.halt.set()

    code, lines, after, live = run(Progress, "piped")
    ci = next((i for i, x in enumerate(lines) if x.startswith("capture: declared=2")), -1)
    t.check("a piped capture through main: a line as each shot ends and a heartbeat naming the shot in flight, whole lines; "
            "the progress stopped before the verdict prints, the counts line and the verdict last, nothing after them 80 ms (80 s on its clock) on",
            code == 0 and ci > 0 and loud(lines[:ci]) and not any(x.startswith("progress") for x in lines[ci:])
            and lines[-1] == "=== GO ===\n" and after == 0 and live == [False], (live, lines))
    code, lines, _, _ = run(Progress, "piped-json", ["--json"])
    t.check("--json: one JSON object, no progress line", code == 0 and len(lines) == 1 and json.loads(lines[0])["verdict"] == "GO", lines)

    class Mute(Progress):
        def say(self, text):
            return False

    class Outlives(Progress):
        def stop(self):
            pass
    t.plant("the run silent again (every progress line dropped): read silent", not loud(run(Mute, "piped-mute")[1]))
    code, lines, after, _ = run(Outlives, "piped-outlives")
    t.plant("a heartbeat that outlives the capture (stop does nothing): a line after the verdict, read",
            after > 0 or lines[-1].startswith("progress"), lines[-3:])


def selftest_stack(t, tmp, api, pwdir, exe):
    """--boot-seed through a synthetic launcher (a Python file in the temp folder that starts a real HTTP server, the
    owned stack): GO, a start that fails half-way, a stop that stops nothing, a capture that crashes, a driver that
    never stops - each time the stack is proven stopped, and what is left of it killed here."""
    (tmp / "launch.py").write_text(LAUNCHER, encoding="utf-8")
    at = free_url()
    port, files = urlsplit(at).port, []

    def boot(start, stop):
        st, man = tmp / f"stack{len(files)}.json", tmp / f"boot{len(files)}.json"
        files.append(st)
        cmd = lambda verb: [sys.executable, str(tmp / "launch.py"), verb, str(port), str(st), STACK_SERVER]
        man.write_text(json.dumps({"boot": {"base": at, "deadline_s": 5, "start": cmd(start), "stop": cmd(stop)},
                                   "routes": [{"id": "ok", "path": "/", "ready": "#app"}]}), encoding="utf-8")
        return man, st

    def own(man, out):
        api.reset(exes=[str(exe)])
        with contextlib.redirect_stderr(io.StringIO()):
            return call(["--routes", str(man), "--boot-seed", "--task", "SELFTEST", "--out", str(out), "--playwright", str(pwdir),
                         "--browser", str(exe), "--viewports", "800x600"], {"PB_TASK": None})

    def calls(st):
        return json.loads(st.read_text())["calls"] if st.exists() else []

    def kill_left():
        for st in files:
            for pid in (json.loads(st.read_text())["pids"] if st.exists() else []):
                with contextlib.suppress(OSError):
                    os.kill(pid, 15)
        wait_base(at, False, 3)
    TUNE["grace_s"] = 0.5
    try:
        man, st = boot("start", "stop")
        code, text = own(man, tmp / "own1")
        t.check("--boot-seed: start, capture against the stack it started, stop - GO; the PNG is the owned stack's, start then stop once each "
                "keyed by the task, the stack quiet after, and the run says it owned it",
                code == 0 and "captured=1" in text and "started and stopped by this run" in text and png_marks(tmp / "own1")["ok__800x600.png"]["who"] == "owned"
                and calls(st) == ["start:SELFTEST", "stop:SELFTEST"] and not answering(at), text)
        man, st = boot("start-fail", "stop")
        code, text = own(man, tmp / "own2")
        t.plant("a start that fails after starting half the stack: NO-GO naming it, nothing captured, the half stopped",
                code == 1 and "start command exited 3" in text and calls(st) == ["start-fail:SELFTEST", "stop:SELFTEST"] and not answering(at)
                and not (tmp / "own2").exists(), text)
        man, st = boot("start", "stop-noop")
        code, text = own(man, tmp / "own3")
        t.plant("a stop that leaves the stack running: NO-GO, still answering after the stop", code == 1 and "still answers after the stop" in text, text)
        kill_left()
        (tmp / "afile").write_text("", encoding="utf-8")
        man, st = boot("start", "stop")
        code, text = own(man, tmp / "afile" / "below")
        t.plant("a capture that crashes mid-run: the stack it started is still stopped",
                code == 1 and "crashed" in text and calls(st) == ["start:SELFTEST", "stop:SELFTEST"] and not answering(at), text)
        man, st = boot("start", "stop")
        real = run_cmd
        with patched(run_cmd=lambda argv, env, secs: (0, "exited 0", "") if argv[2] == "stop" else real(argv, env, secs)):
            code, text = own(man, tmp / "own5")
        t.plant("a driver that never stops what it started: the stack still answers after the run, said so", code == 1 and "still answers after the stop" in text, text)
        kill_left()
    finally:
        TUNE["grace_s"] = 3.0
        kill_left()


LIVE_PAGES = {
    "/late": (200, "<!doctype html><div id=app>app</div><script>setTimeout(function(){var d=document.createElement('div');"
                   "d.id='late';d.style.height='900px';document.body.appendChild(d)},1200)</script>"),
    "/wide": (200, "<!doctype html><div id=app style='width:600px;height:10px'>wide</div>"),
    "/count": (200, "<!doctype html><div id=app></div><script>var n=(+localStorage.getItem('n')||0)+1;localStorage.setItem('n',n);"
                    "document.getElementById('app').style.height=(150*n)+'px'</script>"),
    "/lang": (200, "<!doctype html><div id=app></div><script>document.getElementById('app').style.height="
                   "(localStorage.getItem('app.lang')==='fr'?600:200)+'px'</script>")}


def live_tier(a, t, tmp):
    """The same loop in a real browser, through the project's Playwright: returns a reason when it cannot run."""
    api, why = load_playwright(a.playwright)
    if api is None:
        return f"{NOT_RUN_PW} - {why}"
    srv, base = serve(LIVE_PAGES)
    n = [0]

    def go(doc, extra=()):
        n[0] += 1
        f, o = tmp / f"live{n[0]}.json", tmp / f"live{n[0]}"
        f.write_text(json.dumps(doc), encoding="utf-8")
        call(["--routes", str(f), "--base", base, "--out", str(o), "--viewports", "400x100", "--timeout-ms", "10000"]
             + (["--playwright", a.playwright] if a.playwright else []) + list(extra))
        return o

    def heights(o):
        return {p.name: struct.unpack(">II", p.read_bytes()[16:24]) for p in sorted(o.glob("*.png"))}
    try:
        late = {"routes": [{"id": "late", "path": "/late", "ready": "#late"}]}
        o = go(late)
        t.check("a late-filling page captured in a real browser: the PNG holds the late node (900 px or more)",
                [h[1] >= 900 for h in heights(o).values()] == [True], heights(o))
        with patched(ready_wait=lambda page, shot, timeout_ms: asyncio.sleep(0), settle=lambda net, timeout_ms, shot, notes: asyncio.sleep(0)):
            o = go(late)
        t.plant("a capture with no wait on its ready selector, in a real browser: the PNG is taken before the page fills in",
                [h[1] < 900 for h in heights(o).values()] == [True], heights(o))
        o = go({"routes": [{"id": "wide", "path": "/wide", "ready": "#app"}]}, ["--viewports", "1280x800,390x844"])
        caps = json.loads((o / "captions.json").read_text(encoding="utf-8"))
        t.check("overflow measured in a real browser: flagged at 390 wide, not at 1280", [c["overflow"] for c in caps] == [False, True], caps)
        o = go({"routes": [{"id": "count", "path": "/count", "ready": "#app", "states": [{"id": "a"}, {"id": "b"}]}]})
        t.check("a fresh context per shot: the second shot of a counting page reads 1, never 2 (the height is the count)",
                len({h[1] for h in heights(o).values()}) == 1 and len(heights(o)) == 2, heights(o))
        o = go({"lang_key": "app.lang", "routes": [{"id": "lang", "path": "/lang", "ready": "#app"}]}, ["--langs", "fr"])
        t.check("the language is in localStorage before the page's first script: the page drew its French height (600 px or more)",
                [h[1] >= 600 for h in heights(o).values()] == [True], heights(o))
        t.check("every PNG is whole: its signature and its width, and no temp file beside it",
                all(p.read_bytes()[:8] == bytes.fromhex("89504e470d0a1a0a") and struct.unpack(">I", p.read_bytes()[16:20])[0] == 400
                    for p in o.glob("*.png")) and not [x for x in o.iterdir() if ".tmp" in x.name])
    finally:
        srv.shutdown()
    return None


def fake_measure(vw):
    """What the synthetic Playwright's page answers to the overflow probe at a viewport of this width."""
    return {"document": True, "px": 12, "at": "div#wide.row"} if vw < 500 else {"document": False, "px": 0, "at": ""}


def drivers_differ(py_caps, js_caps, py_files, js_files) -> list:
    """What differs between the captures this driver plans and the ones the Node driver wrote, key for key."""
    out = []
    if len(py_caps) != len(js_caps):
        out.append(f"{len(py_caps)} capture(s) here, {len(js_caps)} by the Node driver")
    for i, (p, j) in enumerate(zip(py_caps, js_caps)):
        mine, theirs = set(p), set(j)
        if mine - theirs:
            out.append(f"capture {i} ({p.get('id')}): key(s) only here: {', '.join(sorted(mine - theirs))}")
        if theirs - mine:
            out.append(f"capture {i} ({p.get('id')}): key(s) only in the Node driver's: {', '.join(sorted(theirs - mine))}")
        if mine == theirs and list(p) != list(j):
            out.append(f"capture {i} ({p.get('id')}): the keys come in another order")
        out += [f"capture {i} ({p.get('id')}): {k} is {p[k]!r} here, {j[k]!r} there" for k in p if k in j and p[k] != j[k]]
    if list(py_files) != list(js_files):
        out.append(f"the PNGs differ: {list(py_files)[:3]} here, {list(js_files)[:3]} there")
    return out


class Tally:
    def __init__(self, verbose):
        self.verbose, self.passed, self.failed, self.not_run = verbose, 0, 0, 0
        self.plants_red, self.plants = 0, 0
        self.fails, self.notes = [], []

    def check(self, name, ok, detail=""):
        if ok:
            self.passed += 1
        else:
            self.failed += 1
            self.fails.append(f"{name}" + (f" - {detail}" if detail != "" else ""))
        if self.verbose:
            print(f"  {'ok  ' if ok else 'FAIL'} {name}")

    def plant(self, name, red, detail=""):
        """A planted violation: red (refused, flagged) is the pass; one that stays green fails the selftest."""
        self.plants += 1
        self.plants_red += bool(red)
        self.check(f"PLANT {name}", red, "stayed green" + (f": {detail}" if detail else ""))

    def skip(self, name, why):
        self.not_run += 1
        self.notes.append(f"NOT RUN {name} ({why})")


def flags_differ(mine, theirs) -> list:
    """The flags one driver takes and the other does not, by name, for each of the three lists."""
    out = []
    for name, x, y in zip(("value flags", "boolean flags", "commands"), mine, theirs):
        out += [f"{name}: {', '.join(sorted(set(x) ^ set(y)))}"] * (set(x) != set(y))
        out += [f"{name}: the same names in another order"] * (set(x) == set(y) and list(x) != list(y))
    return out


def call(argv, env=None):
    """main() in this process: (exit code, what it printed on stdout). `env` entries are set for the call, then
    restored; its stderr - a piped capture's progress lines, a crash's trace - is its own, never the selftest's."""
    old = {k: os.environ.get(k) for k in (env or {})}
    for k, v in (env or {}).items():
        os.environ.pop(k, None) if v is None else os.environ.__setitem__(k, v)
    buf = io.StringIO()
    try:
        with contextlib.redirect_stdout(buf), contextlib.redirect_stderr(io.StringIO()):
            code = main(argv)
    finally:
        for k, v in old.items():
            os.environ.pop(k, None) if v is None else os.environ.__setitem__(k, v)
    return code, buf.getvalue()


def refused(argv, text, env=None):
    code, out = call(argv, env)
    return code == 1 and "=== NO-GO:" in out and text in out, out.strip().splitlines()[-1:] or out


def selftest(a) -> int:
    t = Tally(a.verbose)
    tmp = Path(tempfile.mkdtemp(prefix="pb-capture-py-"))
    listener = socket.socket()
    path0, had_pw = list(sys.path), bool(importlib.util.find_spec("playwright"))
    reason = None
    try:
        listener.bind(("127.0.0.1", 0))
        listener.listen(8)
        base = f"http://127.0.0.1:{listener.getsockname()[1]}"
        free = socket.socket()
        free.bind(("127.0.0.1", 0))
        dead = f"http://127.0.0.1:{free.getsockname()[1]}"
        free.close()
        selftest_body(a, t, tmp, base, dead)
        if a.live:
            reason = live_tier(a, t, tmp)
        else:
            t.not_run += LIVE_CHECKS
            t.notes.append(f"{'NOT RUN (--live not given)' if had_pw else NOT_RUN_PW}: "
                           f"the live tier - {LIVE_CHECKS} checks in a real browser, none run; the capture loop above ran on a "
                           "synthetic Playwright: NOT PROVEN in a browser")
    except Exception as e:  # a crash in the selftest is a failure, with its place
        import traceback
        t.check("the selftest ran to its end", False, f"{type(e).__name__}: {e} at line {traceback.extract_tb(e.__traceback__)[-1].lineno}")
    finally:
        listener.close()
        sys.path[:] = path0
        for m in [m for m in sys.modules if m == "playwright" or m.startswith("playwright.")]:
            del sys.modules[m]
        shutil.rmtree(tmp, ignore_errors=True)
    counts = {"passed": t.passed, "failed": t.failed, "not_run": t.not_run, "plants_red": f"{t.plants_red}/{t.plants}"}
    reason = reason or ("no check passed" if not t.passed else None)
    return verdict(a, "selftest", counts, t.fails, t.notes, reason)


def selftest_body(a, t, tmp, base, dead):
    def wj(name, doc):
        p = tmp / name
        p.write_text(json.dumps(doc), encoding="utf-8")
        return str(p)

    def mutate(**kw):
        d = json.loads(json.dumps(FIXTURE))
        d.update(kw)
        return d

    routes = wj("routes.json", FIXTURE)
    out = str(tmp / "out")
    base_args = ["--routes", routes, "--base", base, "--out", out]

    # --- the flags: every one the Node driver takes
    mjs = HERE / "capture_web.mjs"
    mjs_src = mjs.read_text(encoding="utf-8") if mjs.is_file() else ""
    lists = {n: re.search(rf"const {n} = \[(.*?)\];", mjs_src, re.S) for n in ("VALUE_FLAGS", "BOOL_FLAGS", "COMMANDS")}
    if all(lists.values()):
        theirs = {n: tuple(re.findall(r"'([^']+)'", m.group(1))) for n, m in lists.items()}
        their = (theirs["VALUE_FLAGS"], theirs["BOOL_FLAGS"], theirs["COMMANDS"])
        diff = flags_differ((VALUE_FLAGS, BOOL_FLAGS, COMMANDS), their)
        t.check("the value flags, the boolean flags and the commands are the Node driver's, in its order", not diff, diff)
        t.plant("a driver that refuses a value flag the other takes: the flag lists differ",
                bool(flags_differ((VALUE_FLAGS[:-1], BOOL_FLAGS, COMMANDS), their)))
        t.plant("a driver with a boolean flag the other lacks: the flag lists differ",
                bool(flags_differ((VALUE_FLAGS, BOOL_FLAGS + ("dry-run",), COMMANDS), their)))
        t.plant("a driver that reads its flags in another order: the flag lists differ",
                bool(flags_differ((VALUE_FLAGS[::-1], BOOL_FLAGS, COMMANDS), their)))
        vocab = {n: tuple(re.findall(r"'([^']+)'", m.group(1))) for n in ("ACTIONS", "ROUTE_KEYS", "SHOT_KEYS")
                 if (m := re.search(rf"const {n} = \[(.*?)\];", mjs_src, re.S))}
        mine_v = {"ACTIONS": ACTIONS, "ROUTE_KEYS": ROUTE_KEYS, "SHOT_KEYS": SHOT_KEYS}
        t.check("the actions, the route keys and the shot keys are the Node driver's, in its order: the manifest both drivers read",
                vocab == mine_v, {n: (mine_v[n], vocab.get(n)) for n in mine_v if vocab.get(n) != mine_v[n]})
        t.plant("a driver that takes an action the other refuses: the manifest vocabularies differ",
                vocab != dict(mine_v, ACTIONS=ACTIONS + ("hover",)))
    else:
        t.skip("the flag lists against the Node driver's", "capture_web.mjs is not beside this file")
    every = [x for k in VALUE_FLAGS for x in (f"--{k}", "5")] + [f"--{k}" for k in BOOL_FLAGS]
    p = parse_args(every)
    t.check("every flag the Node driver takes is parsed", all(p[k.replace("-", "_")] == "5" for k in VALUE_FLAGS)
            and all(p[k.replace("-", "_")] is True for k in BOOL_FLAGS) and p.cmd == "capture", p)
    t.check("`--flag=value` and `-h` are read", parse_args(["--out=x", "-h"]).out == "x" and parse_args(["-h"]).help is True)
    t.check("a command is read, `capture` the default", parse_args(["browsers"]).cmd == "browsers" and parse_args([]).cmd == "capture")
    for name, argv, text in (
            ("an unknown option, by name", ["--nope"], "unknown option --nope"),
            ("a misspelt flag (an abbreviation of a real one)", ["--view", "1"], "unknown option --view"),
            ("a value flag with no value (at the end)", ["--out"], "--out needs a value"),
            ("a value flag followed by another flag", ["--out", "--lanes"], "--out needs a value"),
            ("a value flag with an empty `=`", ["--out="], "--out needs a value"),
            ("a boolean flag given a value", ["--json=1"], "--json takes no value"),
            ("two commands", ["capture", "browsers"], "one command at a time"),
            ("an unknown command", ["frobnicate"], "unknown command")):
        ok, got = refused(argv, text)
        t.plant(f"{name}: refused", ok, got)
    # --- validation, each ahead of anything written
    for name, extra, text in (
            ("--lanes 0", ["--lanes", "0"], "--lanes"), ("--lanes 9", ["--lanes", "9"], "--lanes"),
            ("--lanes 1.5", ["--lanes", "1.5"], "--lanes"), ("--lanes x", ["--lanes", "x"], "--lanes"),
            ("--timeout-ms 0", ["--timeout-ms", "0"], "--timeout-ms"), ("--timeout-ms -5", ["--timeout-ms", "-5"], "--timeout-ms"),
            ("--timeout-ms 1.5", ["--timeout-ms", "1.5"], "--timeout-ms"),
            ("--viewports 1280", ["--viewports", "1280"], "viewport"), ("--viewports axb", ["--viewports", "axb"], "viewport"),
            ("--viewports 5x5", ["--viewports", "5x5"], "viewport"), ("--viewports ,", ["--viewports", ","], "no viewport"),
            ("--langs with a bad code", ["--langs", "e_n"], "language"), ("--langs naming one twice", ["--langs", "en,en"], "twice"),
            ("--only a route the manifest does not declare", ["--only", "nowhere"], "no such route"),
            ("--only a typo beside real names", ["--only", "home,hmoe"], "no such route"),
            ("--only a state of the wrong route", ["--only", "plain/empty"], "no such route")):
        ok, got = refused(base_args + extra, text)
        t.plant(f"{name}: refused", ok, got)
    nopw = tmp / "nopw"
    nopw.mkdir()
    for k in ("08", "1", "8"):
        ok, _ = refused(base_args + ["--lanes", k, "--playwright", str(nopw)], NOT_RUN_PW)
        t.check(f"--lanes {k} is a whole number from 1 to 8: read, the call goes on to its end", ok)
    nobase = mutate()
    del nobase["base"]
    ok, got = refused(["--routes", wj("nobase.json", nobase), "--out", out], "--base <url> is required")
    t.plant("no --base, none in the manifest, no stack of its own: refused", ok, got)
    ok, got = refused(["--routes", routes, "--base", base], "--out <dir> is required")
    t.plant("no --out: refused", ok, got)
    ok, got = refused(["--routes", routes, "--base", "ftp://x", "--out", out], "expected an http(s) URL")
    t.plant("a --base that is no http(s) URL: refused", ok, got)
    ok, got = refused(["--routes", routes, "--base", dead, "--out", out], "not answering - nothing started, nothing written")
    t.plant("a --base that does not answer: refused, nothing started, nothing written", ok and not Path(out).exists(), got)
    ok, got = refused(["--routes", str(tmp / "missing.json"), "--base", base, "--out", out], "routes")
    t.plant("a --routes file that does not exist: refused", ok, got)
    t.check("--base repeats: every value kept in order; `<url>` is the default, `<name>=<url>` a named one (an `=` in a URL's query is no name)",
            parse_args(["--base", "a=http://x", "--base", "http://y"]).bases == ["a=http://x", "http://y"]
            and resolve_bases(["http://h/?q=1", "adm=http://a"]) == {None: "http://h/?q=1", "adm": "http://a"})
    named = wj("named.json", mutate(routes=[dict(FIXTURE["routes"][2], base="adm")]))
    for name, extra, text in (("two unnamed", ["--base", base], "a second unnamed one"),
                              ("one name twice", ["--base", f"adm={base}", "--base", f"adm={base}"], "twice"),
                              ("a name off the id rule", ["--base", f"a_b={base}"], "a name matches"),
                              ("a named one that is no URL", ["--base", "adm=nope"], "http(s) URL"),
                              ("a route naming a base no --base gives", [], "no --base <name>=<url> gives it"),
                              ("a named one that does not answer", ["--base", f"adm={dead}"], "not answering")):
        ok, got = refused(["--routes", named, "--base", base, "--out", out] + extra, text)
        t.plant(f"--base with {name}: refused, nothing written", ok and not Path(out).exists(), got)
    ok, got = refused(["--routes", wj("bootnamed.json", mutate(routes=[dict(FIXTURE["routes"][2], base="adm")], boot={"base": base, "start": ["x"], "stop": ["y"]})),
                       "--boot-seed", "--task", "T", "--out", out], "starts one stack")
    t.plant("--boot-seed with a route that names a base: refused, one stack only", ok, got)
    ok, got = refused(["--routes", routes, "--base", base, "--boot-seed", "--out", out, "--task", "T"], "two different stacks")
    t.plant("--boot-seed beside --base: refused", ok, got)
    ok, got = refused(["--routes", routes, "--boot-seed", "--out", out, "--task", "T"], "declares no \"boot\"")
    t.plant("--boot-seed with no \"boot\" in the manifest: refused", ok, got)
    marker = tmp / "started"
    booted = wj("boot.json", mutate(boot={"base": base, "start": [sys.executable, "-c", f"open({str(marker)!r}, 'w')"],
                                         "stop": [sys.executable, "-c", "pass"]}))
    ok, got = refused(["--routes", booted, "--boot-seed", "--out", out], "--task <ID>", {"PB_TASK": None})
    t.plant("--boot-seed with no --task and no $PB_TASK: refused", ok, got)
    ok, got = refused(["--routes", booted, "--boot-seed", "--out", out], NOT_RUN_STACK, {"PB_TASK": "T-1"})
    t.plant("--boot-seed over a base that already answers: NOT RUN, nothing started", ok and not marker.exists() and not Path(out).exists(), got)
    # --- no Python Playwright: NOT RUN, never GO, nothing written
    code, text = call(base_args + ["--playwright", str(nopw)], {"PB_TASK": None})
    t.plant("a valid capture call with no Python Playwright: NO-GO, NOT RUN (playwright missing), never GO",
            code == 1 and NOT_RUN_PW in text and "=== GO ===" not in text, text.strip().splitlines()[-1:])
    t.check("that call wrote nothing: no --out folder, no captions.json", not Path(out).exists())
    t.check("that call's counts line says what was declared and that nothing was captured", "capture: declared=14 · captured=0 · failed=0" in text, text)
    code, text = call(["browsers", "--routes", routes, "--playwright", str(nopw)])
    t.plant("`browsers` with no Python Playwright: NO-GO, NOT RUN (playwright missing)", code == 1 and NOT_RUN_PW in text and "=== GO ===" not in text, text)
    why = live_tier(Args(playwright=str(nopw)), Tally(False), tmp)
    t.plant("`selftest --live` with no Python Playwright: a reason that says NOT RUN (playwright missing), never none",
            bool(why) and NOT_RUN_PW in why, why)

    # --- the manifest
    t.check("the list form and the object form both load",
            len(load_manifest(wj("l.json", FIXTURE["routes"]))["routes"]) == 3 and len(load_manifest(routes)["routes"]) == 3)
    bom = tmp / "bom.json"
    bom.write_bytes(b"\xef\xbb\xbf" + json.dumps(FIXTURE).encode())
    t.check("a byte-order mark is accepted", len(load_manifest(bom)["routes"]) == 3)
    t.check("a key starting with `_` is a note, at the top, in a route and in a state",
            load_manifest(wj("n.json", {"_a": 1, "routes": [{"_b": 1, "id": "x", "path": "/", "states": [{"_c": 1, "id": "y"}]}]})) is not None)
    r0 = FIXTURE["routes"][0]

    def route(**kw):
        return {"routes": [dict(r0, **kw)]}
    for name, doc, text in (
            ("an unknown top key", mutate(bogus=1), "unknown key bogus"),
            ("an unknown route key", route(captoin="x"), "unknown key captoin"),
            ("an unknown state key", route(states=[{"id": "s", "reddy": "x"}]), "unknown key reddy"),
            ("an id with `_`", route(id="a_b"), "route id"), ("an id with `__`", route(id="a__b"), "route id"),
            ("an empty id", route(id=""), "route id"),
            ("two routes with one id", {"routes": [r0, r0]}, "two routes share"),
            ("two states with one id", route(states=[{"id": "s"}, {"id": "s"}]), "two states share"),
            ("a state id off the rule", route(states=[{"id": "s_1"}]), "state id"),
            ("a path not starting with /", route(path="home"), "path must be"),
            ("a ready that is no selector", route(ready=3), "ready is a selector"),
            ("a caption that is no text", route(caption=3), "caption is a text"),
            ("an empty list of states", route(states=[]), "non-empty list"),
            ("an unknown action", route(actions=[{"hover": "#x"}]), "unknown action hover"),
            ("a shot with no id", route(actions=[{"shot": {}}]), "shot takes"),
            ("a shot id off the rule", route(actions=[{"shot": {"id": "a_b"}}]), "shot takes"),
            ("a shot with an unknown key", route(actions=[{"shot": {"id": "a", "captoin": "x"}}]), "unknown key captoin"),
            ("a shot frame that is neither", route(actions=[{"shot": {"id": "a", "frame": "x"}}]), "shot frame"),
            ("a route base off the id rule", route(base="a_b"), "base names"),
            ("two captures with one stem", route(states=[{"id": "a-b"}, {"id": "a", "actions": [{"shot": {"id": "b"}}]}]), "share a stem"),
            ("two actions in one object", route(actions=[{"click": "#a", "wait": "#b"}]), "one action per object"),
            ("a fill with one argument", route(actions=[{"fill": ["#a"]}]), "fill takes"),
            ("a route viewport off the rule", route(viewports="wide"), "viewport"),
            ("a base that is no URL", mutate(base="localhost"), "http(s) URL"),
            ("langs with no lang_key", mutate(lang_key=None) if False else {"langs": ["en"], "routes": [r0]}, "lang_key"),
            ("a boot with no stop", mutate(boot={"base": base, "start": ["x"]}), "boot.stop"),
            ("a boot with an unknown key", mutate(boot={"base": base, "start": ["x"], "stop": ["y"], "when": 1}), "unknown key when"),
            ("a boot deadline that is no number", mutate(boot={"base": base, "start": ["x"], "stop": ["y"], "deadline_s": "9"}), "deadline_s"),
            ("an object with no routes list", {"base": base}, "expected a list of routes")):
        ok, got = refused(["--routes", wj("bad.json", doc), "--base", base, "--out", out], text)
        t.plant(f"a manifest with {name}: refused", ok, got)
    (tmp / "junk.json").write_text("{not json", encoding="utf-8")
    ok, got = refused(["--routes", str(tmp / "junk.json"), "--base", base, "--out", out], "routes")
    t.plant("a manifest that is no JSON: refused", ok, got)
    ok, got = refused(["--routes", wj("none.json", {"routes": []}), "--base", base, "--out", out], "declares no route")
    t.plant("a manifest with no route at all: refused", ok, got)

    # --- the plan
    doc = load_manifest(routes)
    shots = plan(doc, parse_viewports(doc["viewports"]), pick_langs(doc, None))
    t.check("routes x states x languages x viewports counted: home 2 x 2 x 2, about.us 1 x 2 x 1, plain 1 x 2 x 2 = 14",
            len(shots) == 2 * 2 * 2 + 1 * 2 * 1 + 1 * 2 * 2 == 14, len(shots))
    t.check("the stems, in manifest order: route, state, language, viewport",
            [s["stem"] for s in shots[:4]] == ["home__empty__en__1280x800", "home__empty__en__390x844",
                                               "home__empty__fr__1280x800", "home__empty__fr__390x844"],
            [s["stem"] for s in shots[:4]])
    t.check("a route with no states captures one unnamed state: no empty field in the stem",
            [s["stem"] for s in shots if s["route"] == "about.us"] == ["about.us__en__360x640", "about.us__fr__360x640"])
    t.check("a route's own viewports replace the run's", {s["vp"]["label"] for s in shots if s["route"] == "about.us"} == {"360x640"})
    t.check("--viewports replaces the manifest's for the routes that name none",
            {s["vp"]["label"] for s in plan(doc, parse_viewports("800x600"), [""]) if s["route"] != "about.us"} == {"800x600"})
    t.check("a stem cut on `__` gives its parts back", all(s["stem"].split("__") == [x for x in (s["route"], s["state"], s["lang"], s["vp"]["label"]) if x] for s in shots))
    t.check("every stem and file is unique", len({s["stem"] for s in shots}) == len(shots) == len({s["file"] for s in shots}))
    full = next(s for s in shots if s["state"] == "full")
    t.check("a route's actions run first, then its state's", [list(x)[0] for x in full["actions"]] == ["click", "fill", "press", "wait", "waitMs"])
    t.check("a state's ready replaces the route's; none at all is `body`; a caption falls back to the route's",
            full["ready"] == "#list" and next(s for s in shots if s["route"] == "about.us")["ready"] == "body"
            and full["caption"] == "the front page")
    only = plan(doc, parse_viewports("800x600"), [""], {"home/empty", "plain"})
    t.check("--only keeps a route/state row and a whole route, in manifest order",
            [s["stem"] for s in only] == ["home__empty__800x600", "plain__a__800x600"], [s["stem"] for s in only])
    t.check("languages: --langs replaces the manifest's, none declared is one unnamed language",
            pick_langs(doc, "fr") == ["fr"] and pick_langs({"routes": []}, None) == [""])

    wd = plan({"routes": [{"id": "u", "path": "/u/{w}", "actions": [{"fill": ["#n-{w}", "x"]}]}]}, parse_viewports("1280x800,390x844"))
    t.check("`{w}` is each viewport's width, in a path and in an action's text", [x["path"] for x in wd] == ["/u/1280", "/u/390"]
            and [x["actions"][0]["fill"][0] for x in wd] == ["#n-1280", "#n-390"], [x["path"] for x in wd])
    with patched(sub_w=lambda v, w: v):
        wd = plan({"routes": [{"id": "u", "path": "/u/{w}"}]}, parse_viewports("390x844"))
    t.plant("a `{w}` that is not replaced: the planned path still holds it", wd[0]["path"] == "/u/{w}")
    ms = plan({"routes": [{"id": "r", "path": "/", "states": [{"id": "s", "actions": [{"shot": {"id": "a"}}, {"shot": {"id": "b"}}]}]}]},
              parse_viewports("800x600"), ["fr"])
    t.check("a story with two `shot`s plans two captures, `<route>__<state>-<id>__<lang>__<viewport>`, one story, the shot in the state field",
            [x["stem"] for x in ms] == ["r__s-a__fr__800x600", "r__s-b__fr__800x600"] and len({x["story"] for x in ms}) == 1
            and [caption_of(x, fake_measure(800))["state"] for x in ms] == ["s-a · fr", "s-b · fr"], [x["stem"] for x in ms])

    # --- captions.json
    caps = [caption_of(s, fake_measure(s["vp"]["w"])) for s in shots]
    t.check("a caption holds §A.5's keys, in order", all(tuple(c) == CAPTION_KEYS for c in caps), list(caps[0]))
    narrow, wide = next(c for c in caps if c["viewport"] == "390x844"), next(c for c in caps if c["viewport"] == "1280x800")
    t.check("overflow is true when either metric fires, its px and its element kept",
            narrow["overflow"] and narrow["overflow_doc"] and narrow["overflow_px"] == 12 and narrow["overflow_at"] == "div#wide.row"
            and not wide["overflow"] and not wide["overflow_doc"])
    t.check("the element metric alone fires `overflow` and leaves `overflow_doc` false",
            caption_of(shots[0], {"document": False, "px": 7, "at": "p"})["overflow"] is True
            and caption_of(shots[0], {"document": False, "px": 7, "at": "p"})["overflow_doc"] is False)
    t.check("the state field joins the state and the language: `empty · fr`", next(c for c in caps if c["id"] == "home__empty__fr__390x844")["state"] == "empty · fr")
    cdir = tmp / "caps"
    cdir.mkdir()
    notes = write_captions(cdir, caps)
    got = (cdir / "captions.json").read_bytes()
    t.check("captions.json is UTF-8, indented by one, ends in one LF, and reads back whole",
            got.endswith(b"\n }\n]\n") and not got.endswith(b"\n\n") and json.loads(got.decode()) == caps and got[:3] == b"[\n " and not notes)
    t.check("no temp file is left beside it", sorted(x.name for x in cdir.iterdir()) == ["captions.json"])
    (cdir / "old.png").write_bytes(b"x")
    notes = write_captions(cdir, caps)
    t.plant("a stale PNG in --out: named in a NOTE, left in place, never deleted", len(notes) == 1 and "old.png" in notes[0] and (cdir / "old.png").exists())
    (cdir / "captions.json").write_text("held\n")
    real, calls = TUNE["replace"], []

    def held(src, dst):
        calls.append(1)
        if len(calls) < 3:
            raise PermissionError(13, "held by another process")
        return real(src, dst)
    TUNE["replace"], TUNE["delay_s"] = held, 0.001
    try:
        write_atomic(cdir / "captions.json", b"[]\n")
        retried = (cdir / "captions.json").read_bytes() == b"[]\n" and len(calls) == 3
        calls.clear()
        TUNE["replace"] = lambda s, d: (_ for _ in ()).throw(PermissionError(13, "held for good"))
        try:
            write_atomic(cdir / "captions.json", b"new\n")
            never = False
        except PermissionError:
            never = True
        intact = (cdir / "captions.json").read_bytes() == b"[]\n" and not [x for x in cdir.iterdir() if ".tmp" in x.name]
        TUNE["replace"] = lambda s, d: (_ for _ in ()).throw(FileNotFoundError(2, "gone"))
        try:
            write_atomic(cdir / "captions.json", b"new\n")
            other = False
        except FileNotFoundError:
            other = True
    finally:
        TUNE["replace"], TUNE["delay_s"] = real, 0.05
    t.check("a replace refused while another process holds the file is retried and then lands", retried)
    t.plant("a replace that is refused for good: raises, the old file whole, the temp removed", never and intact)
    t.plant("a failure that is no `held` one is not retried: raised at once", other)
    t.check("the verdict: nothing declared, nothing captured, a part captured, overflow only with the flag",
            tally([], [], [], False)[1] == "no route declared" and tally(shots, [], [], False)[1] == "zero captures"
            and "not captured" in tally(shots, caps[:3], [], False)[1] and tally(shots, caps, [], False)[1] is None
            and "overflow" in tally(shots, caps, [], True)[1] and tally(shots, caps, [], True)[0]["overflow"] == sum(c["overflow"] for c in caps))
    ok = Args(json=False)
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        c1 = verdict(ok, "capture", {"declared": 2, "captured": 2}, [], ["n"], None)
        c2 = verdict(ok, "capture", {"declared": 2, "captured": 1}, ["f one"], [], None)
    lines = buf.getvalue().splitlines()
    t.check("the output shape: NOTE, counts line, FAIL only when non-zero, then GO / NO-GO with exit 0 / 1",
            lines[:3] == ["NOTE n", "capture: declared=2 · captured=2", "=== GO ==="] and lines[3:] ==
            ["capture: declared=2 · captured=1", "FAIL f one", "=== NO-GO: 1 failure(s) ==="] and (c1, c2) == (0, 1), lines)
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        verdict(Args(json=True), "capture", {"declared": 1}, [], [], "why")
    js = json.loads(buf.getvalue())
    t.check("--json: one object, cmd, counts, failures, notes, verdict, reason", js == {"cmd": "capture", "counts": {"declared": 1},
            "failures": [], "notes": [], "verdict": "NO-GO", "reason": "why"}, js)
    outside = os.path.join(str(Path.home()), "no_such_folder_here", "b")
    t.check("printed paths are relative under the project root, and start with ~ under the home folder",
            shown(str(ROOT / "tools" / "pb" / "x.json")) == os.path.join("tools", "pb", "x.json") and shown(str(ROOT)) == "."
            and (shown(outside) == os.path.join("~", "no_such_folder_here", "b") or str(Path.home()) == str(ROOT)),
            shown(outside))
    code, text = call(["-h"])
    t.check("-h prints the usage and exits 0", code == 0 and text.startswith("usage: python3 tools/pb/capture_web.py"))
    child = subprocess.run([sys.executable, str(Path(__file__).resolve()), "--nope", "--json"], capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=60)
    cj = json.loads(child.stdout.strip().splitlines()[-1]) if child.stdout.strip() else {}
    t.check("the command line as a child: an unknown option, --json, exit 1, a NO-GO object naming it",
            child.returncode == 1 and cj.get("verdict") == "NO-GO" and "unknown option --nope" in cj.get("reason", ""), child.stdout)

    selftest_capture(t, tmp, nopw)

    # --- the two drivers, planned on one fixture: the captures and captions.json compared
    node = shutil.which("node")
    if not node or not mjs.is_file():
        t.skip("the two-driver check", "node is missing" if not node else "capture_web.mjs is not beside this file")
        return
    pw = tmp / "node_modules" / "playwright"
    pw.mkdir(parents=True)
    (pw / "index.js").write_text(FAKE_PLAYWRIGHT, encoding="utf-8")
    (tmp / "package.json").write_text("{}\n", encoding="utf-8")
    runs = []
    for n, (label, extra) in enumerate(FLAG_SETS):
        jout = tmp / f"js{n}"
        p = subprocess.run([node, str(mjs), "--routes", routes, "--base", base, "--out", str(jout), "--playwright", str(tmp)] + extra,
                           capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=120, cwd=str(tmp))
        ran = p.returncode == 0 and (jout / "captions.json").is_file()
        t.check(f"the Node driver ran on the fixture, {label}", ran, (p.stdout + p.stderr)[-300:])
        if not ran:
            continue
        mine = parse_args(extra)
        d = load_manifest(routes)
        vps = parse_viewports(mine.viewports or d.get("viewports") or DEFAULT_VIEWPORTS)
        runs.append((label, extra, jout, (mine, d, vps)))
    for label, extra, jout, (mine, d, vps) in runs:
        js_caps = json.loads((jout / "captions.json").read_text(encoding="utf-8"))
        js_files = sorted(x.name for x in jout.glob("*.png"))

        def planned(plan_fn=plan, caption_fn=caption_of):
            sh = plan_fn(d, vps, pick_langs(d, mine.langs), only_cells(d, mine.only))
            return [caption_fn(s, fake_measure(s["vp"]["w"])) for s in sh], sorted(s["file"] for s in sh)
        py_caps, py_files = planned()
        diff = drivers_differ(py_caps, js_caps, py_files, js_files)
        t.check(f"the two lists of captures and the captions.json keys agree, {label}: {len(py_caps)} captures", not diff, diff[:3])
        t.check(f"captions.json is the same bytes from both drivers, {label}", captions_text(py_caps) == (jout / "captions.json").read_text(encoding="utf-8"))

        def forgets_route_viewports(doc_, viewports, langs=("",), only_=None):
            return plan(dict(doc_, routes=[{k: v for k, v in r.items() if k != "viewports"} for r in doc_["routes"]]), viewports, langs, only_)

        def drops_a_key(s, m):
            c = caption_of(s, m)
            c.pop("overflow_at")
            return c

        def renames_a_key(s, m):
            c = caption_of(s, m)
            return {("viewport_label" if k == "viewport" else k): v for k, v in c.items()}

        def adds_a_key(s, m):
            return dict(caption_of(s, m), flag=False)

        def wrong_overflow(s, m):
            return caption_of(s, dict(m, px=m["px"] + 1))

        def state_without_lang(s, m):
            return dict(caption_of(s, m), state=s["state"])
        for name, kw in (("a route that forgets its own viewports", {"plan_fn": forgets_route_viewports}),
                         ("a caption that drops a key", {"caption_fn": drops_a_key}),
                         ("a caption that renames a key", {"caption_fn": renames_a_key}),
                         ("a caption that adds a key the other driver lacks", {"caption_fn": adds_a_key}),
                         ("a caption whose overflow differs", {"caption_fn": wrong_overflow}),
                         ("a state field that leaves the language out", {"caption_fn": state_without_lang})):
            bad = planned(**kw)
            t.plant(f"{name}: the two-driver check is red, {label}", bool(drivers_differ(bad[0], js_caps, bad[1], js_files)))
        t.plant(f"two captures swapped: red, {label}", bool(drivers_differ(py_caps[1:2] + py_caps[:1] + py_caps[2:], js_caps, py_files, js_files)))
        t.plant(f"a capture missing: red, {label}", bool(drivers_differ(py_caps[:-1], js_caps, py_files[:-1], js_files)))
        t.plant(f"a PNG named another way: red, {label}", bool(drivers_differ(py_caps, js_caps, ["x.png"] + py_files[1:], js_files)))
    selftest_extensions(t, tmp, node, mjs, base, dead)


EXT_FIXTURE = {
    "_note": "the three things the second build adds: a named --base, {w}, mid-story shots", "viewports": "1280x800,390x844",
    "routes": [
        {"id": "tour", "path": "/u/{w}", "ready": "#app", "caption": "the tour", "states": [
            {"id": "menu", "actions": [{"click": "#m-{w}"}, {"shot": {"id": "open", "caption": "open at {w}"}},
                                       {"fill": ["#q", "x{w}"]}, {"shot": {"id": "typed", "frame": "viewport"}}]},
            {"id": "plain"}]},
        {"id": "admin", "path": "/admin", "ready": "#app", "base": "adm", "actions": [{"shot": {"id": "top"}}]}],
}
# (manifest, extra flags, the text both drivers print when they refuse it) - `{A}` the default stack, `{B}` the named one
EXT_REFUSALS = (
    ("a route naming a base no --base gives", EXT_FIXTURE, ["--base", "{A}"], "no --base <name>=<url> gives it"),
    ("only a named base, the default routes unserved", EXT_FIXTURE, ["--base", "adm={B}"], "--base <url> is required"),
    ("a second unnamed --base", EXT_FIXTURE, ["--base", "{A}", "--base", "{B}"], "a second unnamed one"),
    ("a name twice", EXT_FIXTURE, ["--base", "{A}", "--base", "adm={B}", "--base", "adm={A}"], "the name adm twice"),
    ("a name off the id rule", EXT_FIXTURE, ["--base", "{A}", "--base", "a_b={B}"], "a name matches"),
    ("a value that is no URL", EXT_FIXTURE, ["--base", "{A}", "--base", "adm=nope"], "expected an http(s) URL"),
    ("a named base that does not answer", EXT_FIXTURE, ["--base", "{A}", "--base", "adm={DEAD}"], "not answering"),
    ("a route base off the id rule", {"routes": [{"id": "a", "path": "/", "base": "a_b"}]}, ["--base", "{A}"], "base names a --base"),
    ("a shot with no id", {"routes": [{"id": "a", "path": "/", "actions": [{"shot": {}}]}]}, ["--base", "{A}"], "shot takes an object"),
    ("a shot frame that is neither", {"routes": [{"id": "a", "path": "/", "actions": [{"shot": {"id": "s", "frame": "x"}}]}]}, ["--base", "{A}"], "shot frame"),
    ("a misspelt shot key", {"routes": [{"id": "a", "path": "/", "actions": [{"shot": {"id": "s", "frm": "viewport"}}]}]}, ["--base", "{A}"], "unknown key frm"),
    ("two captures with one stem", {"routes": [{"id": "a", "path": "/", "actions": [{"shot": {"id": "s"}}, {"shot": {"id": "s"}}]}]}, ["--base", "{A}"], "share a stem"),
    ("an action only one build used (`hover`)", {"routes": [{"id": "a", "path": "/", "actions": [{"hover": "#x"}]}]}, ["--base", "{A}"], "unknown action hover"),
    ("a state key only one build used (`stubs`)", {"routes": [{"id": "a", "path": "/", "states": [{"id": "s", "stubs": []}]}]}, ["--base", "{A}"], "unknown key stubs"),
    ("a route naming a base under --boot-seed", {"boot": {"base": "{DEAD}", "start": ["x"], "stop": ["y"]}, "routes": [{"id": "a", "path": "/", "base": "adm"}]},
     ["--boot-seed", "--task", "T"], "--boot-seed starts one stack"),
)


def ext_differ(pout, jout) -> list:
    """The captures of the two drivers on the extension fixture: the PNG names, what each PNG was taken of (the URL it was
    asked for, the actions done, the page or the viewport alone) and the captions.json bytes."""
    marks = lambda d: {p.name: {k: v for k, v in json.loads(p.read_bytes()[8:]).items() if k in ("url", "acts", "full")}
                       for p in sorted(Path(d).glob("*.png"))}
    out = []
    if sorted(marks(pout)) != sorted(marks(jout)):
        out.append(f"PNGs: {sorted(marks(pout))[:3]} here, {sorted(marks(jout))[:3]} there")
    out += [f"{k}: {v} here, {marks(jout)[k]} there" for k, v in marks(pout).items() if k in marks(jout) and v != marks(jout)[k]]
    pj, jj = Path(pout) / "captions.json", Path(jout) / "captions.json"
    if not pj.is_file() or not jj.is_file() or pj.read_bytes() != jj.read_bytes():
        out.append("captions.json differs or is missing")
    return out


def selftest_extensions(t, tmp, node, mjs, base, dead):
    """The two drivers run on a fixture that uses the three things the second build adds (`--base <name>=<url>` with a
    route's "base", `{w}`, a state with two `shot`s): the PNG names, what each PNG was taken of and the captions.json
    bytes compared, each drift a plant that goes red; the refusals of both drivers on the same bad input."""
    pwd, exe = tmp / "pw_ok", tmp / "chrome-fake"
    api, _ = load_playwright(pwd)
    page = {"has": ["#app", "#m-1280", "#m-390", "#q"], "wide": True}
    srv_a, url_a = serve({"/u/1280": (200, page), "/u/390": (200, page)})
    srv_b, url_b = serve({"/admin": (200, page)})
    TUNE["quiet_s"] = 0.01
    sub = lambda xs: [x.replace("{A}", url_a).replace("{B}", url_b).replace("{DEAD}", dead) for x in xs]
    try:
        doc = tmp / "ext-routes.json"
        doc.write_text(json.dumps(EXT_FIXTURE), encoding="utf-8")
        flags = ["--base", url_a, "--base", f"adm={url_b}"]
        jout = tmp / "ext-js"
        q = subprocess.run([node, str(mjs), "--routes", str(doc), "--out", str(jout), "--playwright", str(tmp)] + flags,
                           capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=120, cwd=str(tmp))
        t.check("the Node driver ran on the fixture with the three extensions: 8 captures, GO",
                q.returncode == 0 and "declared=8 · captured=8 · failed=0" in q.stdout, (q.stdout + q.stderr)[-300:])

        def mine(**patch):
            out = tmp / f"ext-py{len(list(tmp.glob('ext-py*')))}"
            api.reset(exes=[str(exe)])
            with patched(**patch):
                code, text = call(["--routes", str(doc), "--out", str(out), "--playwright", str(pwd), "--browser", str(exe)] + flags, {"PB_TASK": None})
            return code, text, out
        code, text, pout = mine()
        t.check("this driver ran on the same fixture: 8 captures, GO", code == 0 and "declared=8 · captured=8 · failed=0" in text, text[-200:])
        diff = ext_differ(pout, jout)
        t.check("the PNG names, what each PNG was taken of (URL, actions done, page or viewport) and the captions.json bytes are the same from both "
                "drivers: a named --base, {w} in a path, in an action and in a caption, two shots in one state", not diff, diff[:3])
        names = sorted(p.name for p in pout.glob("*.png"))
        t.check("the fixture really uses them: a shot named <state>-<id>, {w} in a path, a route on the named stack",
                "tour__menu-open__390x844.png" in names and "admin__top__1280x800.png" in names
                and json.loads((pout / "captions.json").read_text(encoding="utf-8"))[0]["caption"] == "open at 1280", names)
        orig_caption = caption_of
        for name, patch in (("a `{w}` left as written", {"sub_w": lambda v, w: v}),
                            ("a `shot` not read as one", {"is_shot": lambda act: False}),
                            ("a shot's frame ignored", {"screenshot": lambda pg, stem, r, full=True: pg.screenshot(full_page=True)}),
                            ("every route sent to the unnamed base", {"base_for": lambda bases, shot: bases[None]}),
                            ("a caption whose state forgets the shot", {"caption_of": lambda s, m: dict(orig_caption(s, m), state=s["story"][1])})):
            _, _, bad = mine(**patch)
            t.plant(f"{name}: the two-driver check on the extensions is red", bool(ext_differ(bad, jout)))
        for what, manifest, extra, word in EXT_REFUSALS:
            raw, args = json.dumps(manifest).replace("{DEAD}", dead), sub(extra)
            f = tmp / "ext-refused.json"
            f.write_text(raw, encoding="utf-8")
            jo, po = tmp / "ext-refused-js", tmp / "ext-refused-py"
            q = subprocess.run([node, str(mjs), "--routes", str(f), "--out", str(jo), "--playwright", str(tmp)] + args,
                               capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=120, cwd=str(tmp))
            code, text = call(["--routes", str(f), "--out", str(po)] + args, {"PB_TASK": None})
            t.check(f"{what}: both drivers refuse it by name, nothing written",
                    q.returncode == 1 and word in q.stdout and code == 1 and word in text and not jo.exists() and not po.exists(),
                    (q.stdout.strip().splitlines()[-1:], text.strip().splitlines()[-1:]))
    finally:
        TUNE["quiet_s"] = 0.1
        srv_a.shutdown()
        srv_b.shutdown()


# ------------------------------------------------------------------ main
def main(argv=None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    try:
        a = parse_args(argv)
    except Refuse as e:
        return verdict(Args(json="--json" in argv), "capture", {"declared": 0, "captured": 0, "failed": 0}, [], [], f"{e} - see -h")
    if a.help:
        print(USAGE)
        return 0
    try:
        if a.cmd == "selftest":
            return selftest(a)
        if a.cmd == "browsers":
            return cmd_browsers(a)
        prog = progress_for(a)
        try:
            return run_capture(a, prog)
        finally:
            prog.stop()                  # a refusal or a crash: stopped before main prints its verdict
    except Refuse as e:
        return verdict(a, a.cmd, e.counts or {"declared": 0, "captured": 0, "failed": 0}, [], [], str(e))
    except Exception as e:  # a crash is a verdict, with its place, never a trace over the counts line
        import traceback
        sys.stderr.write(traceback.format_exc())
        return verdict(a, a.cmd, {"declared": 0, "captured": 0, "failed": 0}, [], [], f"crashed: {str(e).splitlines()[0] if str(e) else type(e).__name__}")


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main())
