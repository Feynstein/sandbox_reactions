#!/usr/bin/env python3
"""tools/pb/plan.py - every edit an agent makes to the plan, one call each.

PLAYBOOK annex §A.0 (conventions) + §A.1 (this tool).  Python 3.9+, standard library only.
UTF-8 in and out, on any console; line endings preserved; atomic writes, the replace retried
while another process still holds the file; a lock around every read-modify-write; nothing
deleted; git never run.  Every call ends in the §4 Rule 4 shape: one counts line,
failures/warnings only when non-zero, `=== GO ===` / `=== NO-GO: <reason> ===` derived from the
counts, exit 0 / 1, `--json` behind a flag.  A refusal writes nothing and says so; a wrong call
prints the right one.

The calls: show · status · close · handoff · flag · append · file-d · move · stub · register · lint ·
header · selftest.  The ones a task makes sit in the plan's Repo facts (PLAYBOOK §14.1).
"""
from __future__ import annotations

import argparse
import contextlib
import datetime
import difflib
import glob
import importlib.util
import io
import json
import os
import re
import shutil
import stat
import subprocess
import sys
import tempfile
import time
import traceback

try:                      # POSIX advisory locks
    import fcntl
except ImportError:       # pragma: no cover - Windows has none
    fcntl = None
try:                      # Windows byte-range locks
    import msvcrt
except ImportError:       # pragma: no cover - POSIX has none
    msvcrt = None

PROG = "python3 tools/pb/plan.py"
STATES = ("N/A", "IN PROGRESS", "TODO", "DONE", "BLOCKED", "DEFERRED")
STUBBABLE = ("DONE", "N/A", "DEFERRED")
OPEN_STATES = ("TODO", "IN PROGRESS", "BLOCKED", "DEFERRED")
FINISHED = ("DONE", "N/A")      # a finished block is history to the lint: read, counted, never a failure
# A state word in the plan's own language (the fleet's other one is French): read, never written -
# `status` and `append` take §3.3's words only.
LANG_STATES = ((r"[ÀA] FAIRE", "TODO"), (r"EN COURS", "IN PROGRESS"),
               (r"TERMIN[ÉE]E?S?|FAITE?S?|COMPL[ÉE]T[ÉE]E?S?", "DONE"), (r"BLOQU[ÉE]E?S?", "BLOCKED"),
               (r"REPORT[ÉE]E?S?|DIFF[ÉE]R[ÉE]E?S?", "DEFERRED"), (r"ANNUL[ÉE]E?S?|SANS OBJET", "N/A"))
# A block heading: group 1 the id, a letter-suffixed milestone (`M1b-`) included (§A.1).
BLOCK_RE = re.compile(r"^## (\d*M[\d.]+[a-z]?-[A-Za-z][A-Za-z0-9.-]*)")
ID_START_RE = re.compile(r"[\[\s]*\d*M[\d.]+[a-z]?-[A-Za-z]")   # a Flow cell naming a block id
STATUS_FIELD_RE = re.compile(r"^- \**Status\**:")
# `Kind kept: <id> = <TYPE> (<the kind its plan gave it>)` - a Repo facts line, one per pre-v12 id (§0).
KIND_KEPT_RE = re.compile(r"Kind kept:\**\s*`?(\d*M[\d.]+[a-z]?-[A-Za-z][A-Za-z0-9.-]*?)`?\s*=\s*\**"
                          r"(BUILD|CHECK|PLAN|MOVE)(?![A-Za-z])")
TOP_RE = re.compile(r"^##? ")
TRAILER_RE = re.compile(r">|[ \t]*-{3,}[ \t]*$")   # a trailer line: a `>` banner line, a `---` rule
SUBHEAD_RE = re.compile(r"#{3,6}(?:[ \t]|$)")      # a `###`-`######` heading at column 0: a lot, a phase's part
GATE_RE = re.compile(r">|-{3,}[ \t]*$")            # at column 0: a `>` gate line, a `---` rule
HEADER_SECTIONS = ("## Flow", "## Rules", "## Superseded", "## Repo facts", "## Pipeline state")
FIELD_RE = re.compile(r"^- ([A-Za-z][A-Za-z0-9 ()/'-]*):")
DATE_RE = re.compile(r"\d{4}-\d{2}-\d{2}")
OPEN_RE = re.compile(r"^[ \t]*(?:[-*+]|\d+[.)])?[ \t]*(`{3,}|~{3,})")
RUNTAG_RE = re.compile(r"\[(ALREADY RUN|NOT RUN)")
PASS_RE, FAIL_RE = re.compile(r"Pass(\*\*)?:"), re.compile(r"Fail(\*\*)?:")
TAG_RE = re.compile(r"\*\*([^*]+)\*\*")
STAMP_RE = re.compile(r"IN PROGRESS \((\d{4}-\d{2}-\d{2}) (\d{2}:\d{2})\)")
TODAY = datetime.date.today().isoformat()
DIRS = ("logs", "reports", "tasks", "images")
READ_CAP = 500            # a `Read:` file over this many lines is named by section or range (§11)
REPEAT_MIN = 50           # shorter lines repeat by nature (field labels, placeholders)

# §3.3's closed set: a status starts with one of these words and has that word's shape.
CLOSED_SET = (
    ("TODO", re.compile(r"TODO$"),
     "TODO stands alone - a stall is BLOCKED (+ what unblocks it) or IN PROGRESS (awaiting: <question>)"),
    ("IN PROGRESS", re.compile(r"IN PROGRESS(?: \(.+)?$"),
     "IN PROGRESS stands alone or carries its (<stamp>) / (awaiting: <question>)"),
    ("DONE", re.compile(r"DONE\b.*\d{4}-\d{2}-\d{2}"), "DONE carries its date: DONE (YYYY-MM-DD ...)"),
    ("BLOCKED", re.compile(r"BLOCKED(?![A-Za-z])"), ""),
    ("DEFERRED", re.compile(r"DEFERRED \(wake: .+"),
     "DEFERRED carries its trigger: DEFERRED (wake: <condition>)"),
    ("N/A", re.compile(r"N/A(?![A-Za-z])"), ""),
)
CLOSED_SHAPES = ("TODO · IN PROGRESS (<stamp> | awaiting: <question>) · DONE (<date> ...) · BLOCKED "
                 "(+ what unblocks it) | BLOCKED-D<n> · DEFERRED (wake: <condition>) · N/A (<reason>)")

# §0's block types, set by the id.  Pre-v12 words (BUILDER, JUDGE, HUMAN and their composites)
# are read as aliases: never flagged, never rewritten.  A pre-v12 id whose plan gave it another
# kind carries it in a `Kind kept:` Repo facts line, which the lint reads before this table.
TYPES = ("BUILD", "CHECK", "PLAN", "MOVE")
ID_TYPES = (              # (the id's local part, the types it may carry, the tag `append` writes)
    (r"TC\d", ("MOVE",), "MOVE"),
    (r"TC(?![A-Za-z0-9])", ("PLAN",), "PLAN"),
    (r"TE-V\d", ("PLAN", "MOVE"), "PLAN"),               # MOVE: a TE-V<N>'s rename sweep
    (r"TB-V", ("PLAN",), "PLAN"),
    (r"TH(?![A-Z])", ("BUILD",), "BUILD"),
    (r"TW(?![A-Z])", ("CHECK",), "LEAD walk + CHECK"),
    (r"TV", ("BUILD",), "BUILD"),
    (r"TR", ("BUILD",), "BUILD"),
    (r"TD\d*(?:[a-z]\d*)?(?![A-Za-z0-9])", ("BUILD",), "BUILD"),         # TD, TDa - never TDOC
    (r"TE(?!-V\d)\d*(?:[a-z]\d*)?(?![A-Za-z0-9])", ("BUILD",), "BUILD"),  # TE, TE2, TEa, TE-<name>
    (r"T[LA]", ("CHECK",), "CHECK"),
    (r"T[IJ]", ("PLAN",), "PLAN + LEAD answers"),
    (r"T[PGBZ]", ("PLAN",), "PLAN"),
    (r"TM\d", ("PLAN",), "PLAN"),                         # the rating pass (v12.1); a bare v9 `TM` is no id here
    (r"DBG", ("BUILD",), "BUILD"),
    (r"[TRD]\d", ("BUILD",), "BUILD"),
    (r"V(?:\d|[a-z](?![A-Za-z]))", ("CHECK",), "CHECK"),                 # V1, and a split `Vf`
    (r"Q\d", (), "LEAD answers"),
)

# The calls, exactly as typed: a wrong call prints its line (§A.1).
CALLS = {
    "show": "show <ID> [--logs-root <main checkout>]",
    "status": 'status <ID> "<STATUS>"',
    "close": 'close <ID> --status "<STATUS>" --text "<handoff>" [--set "<Key>=<value>"]...',
    "handoff": 'handoff <ID> --text "<handoff>"   (or --file <md>)',
    "flag": 'flag <ID> "<text>" --from <ID>',
    "append": 'append <block.md> --after <ID> [--goal "<one line>"]',
    "file-d": 'file-d <D.md> --above <ID> [--goal "<one line>"]',
    "move": "move <ID> --after <ID2>",
    "stub": "stub <ID>... --by <ID> [--archive <file>]",
    "register": 'register --set "<Key>=<value>"...',
    "lint": "lint [--budget-header 600] [--budget-pipeline 60] [--tc-margin 100]   (default: the Rules' `Header budget: <h> / <p>`)",
    "header": "header [--budget-header 600] [--budget-pipeline 60]   (default: the Rules' `Header budget: <h> / <p>`)",
    "selftest": "selftest",
}
REMOVED = {"dt": "`dt` left with the D:T count (v12 §2.3: D per task is read from git by the audits)"}


# --------------------------------------------------------------------------- files
def read_text(path):
    with open(path, "rb") as fh:
        raw = fh.read()
    text = raw.decode("utf-8")
    nl = "\r\n" if "\r\n" in text else "\n"
    return text.replace("\r\n", "\n"), nl


def mixed_endings(raw):
    """Both a CRLF and a bare LF ending in these bytes: no one ending to preserve - read, never written (L-19)."""
    crlf = raw.count(b"\r\n")
    return 0 < crlf < raw.count(b"\n")


def mixed_refusal(path):
    return ("%s mixes CRLF and LF line endings - read, never written (a write would re-end every line): give "
            "the whole file one ending, then re-run" % path)


class PlanWriteError(OSError):
    """The atomic write could not land.  Reported as a counted `REFUSED:` line, never as
    a traceback: a NO-GO writes nothing *and* says so."""


REPLACE_ATTEMPTS = 6          # 0.05+0.1+0.2+0.4+0.8 s of backoff, then refuse


def _injected_replace_failure():
    """Test seams: `PB_PLAN_TEST_REPLACE_SKIP=<k>` lets the next k replaces through, then
    `PB_PLAN_TEST_REPLACE_FAIL=<n>` fails the next n.

    A replace refused on Windows is a race against a scanner or an indexer holding the file,
    so it cannot be *scheduled*; the seam forces it, which is how the retry arm and the
    archive roll-back are red-armed on any box.
    """
    skip = int(os.environ.get("PB_PLAN_TEST_REPLACE_SKIP", "0") or 0)
    if skip > 0:
        os.environ["PB_PLAN_TEST_REPLACE_SKIP"] = str(skip - 1)
        return False
    n = int(os.environ.get("PB_PLAN_TEST_REPLACE_FAIL", "0") or 0)
    if n <= 0:
        return False
    os.environ["PB_PLAN_TEST_REPLACE_FAIL"] = str(n - 1)
    return True


def backoff():
    """The first retry's wait, doubling after; `PB_PLAN_TEST_BACKOFF` shortens it for the selftest."""
    return float(os.environ.get("PB_PLAN_TEST_BACKOFF", "0.05") or 0.05)


def replace_atomic(tmp, path, attempts=REPLACE_ATTEMPTS):
    """os.replace, retried on a transient PermissionError.

    On Windows a scanner or the search indexer can still hold the just-closed temp file (or
    the destination) for a few hundred ms; os.replace then raises PermissionError
    [WinError 5] - measured in the fleet twice in 8 selftest runs, once turning a full loop
    red.  The write stays atomic either way (the destination is never partial), so a bounded
    retry is safe; a permanent failure becomes a PlanWriteError that main() turns into a
    `REFUSED:` line.
    """
    delay, last = backoff(), None
    for i in range(attempts):
        try:
            if _injected_replace_failure():
                raise PermissionError(5, "injected [WinError 5] (PB_PLAN_TEST_REPLACE_FAIL)")
            os.replace(tmp, path)
            if i:
                print("WARN: replace of %s needed %d attempts - transient lock on this box"
                      % (os.path.basename(path), i + 1))
            return
        except PermissionError as exc:
            last = exc
            if i < attempts - 1:
                time.sleep(delay)
                delay *= 2
    raise PlanWriteError("could not replace %s after %d attempts (%s) - nothing was written"
                         % (path, attempts, last))


def _drop(tmp):
    """Remove a temp that never landed, retried like the replace: on Windows the process that
    refused the replace may still hold the temp too.  A temp that stays is left, never raised."""
    delay = backoff()
    for i in range(REPLACE_ATTEMPTS):
        try:
            os.unlink(tmp)
            return
        except FileNotFoundError:
            return
        except PermissionError:
            if i == REPLACE_ATTEMPTS - 1:
                return
            time.sleep(delay)
            delay *= 2


def write_text(path, text, nl):
    if os.path.exists(path):          # L-19: the archive too - checked before a byte is written
        with open(path, "rb") as fh:
            if mixed_endings(fh.read()):
                raise PlanWriteError(mixed_refusal(path))
    data = text.replace("\n", nl).encode("utf-8")
    folder = os.path.dirname(os.path.abspath(path)) or "."
    fd, tmp = tempfile.mkstemp(dir=folder, prefix=".pbplan.", suffix=".tmp")
    try:
        with os.fdopen(fd, "wb") as fh:
            fh.write(data)
        if os.path.exists(path):          # mkstemp makes the temp 0600: keep the file's own mode
            shutil.copymode(path, tmp)
        replace_atomic(tmp, path)
    finally:
        if os.path.exists(tmp):
            _drop(tmp)


LOCK_TIMEOUT_S = float(os.environ.get("PB_PLAN_LOCK_TIMEOUT", "20") or 20)
WRITE_CMDS = ("status", "close", "handoff", "flag", "append", "file-d", "move", "stub", "register")


def lock_path_for(path):
    """A SIBLING lock file, never the plan itself: write_text lands by os.replace, and on
    Windows an open handle to the destination blocks that replace."""
    folder = os.path.dirname(os.path.abspath(path)) or "."
    return os.path.join(folder, "." + os.path.basename(path) + ".lock")


class PlanLock:
    """Advisory lock held across the whole load -> modify -> save window (§A.0).

    Every write call is a read-modify-write.  Unlocked, two agents that load before either
    saves both print `=== GO ===` with exit 0 and the second silently overwrites the first -
    measured in the fleet: 2 of 4 and 3 of 4 concurrent `status` writes landed, all four
    green.  A lost `- Handoff:` is a lost report.

    fcntl.flock on POSIX, msvcrt.locking on Windows; on any third platform this degrades to a
    documented no-op with a printed WARN rather than an ImportError.  On timeout the caller
    REFUSES - it never falls through to an unprotected write.
    """

    def __init__(self, path, timeout=None, shared=False):
        self.path = lock_path_for(path)
        self.timeout = LOCK_TIMEOUT_S if timeout is None else timeout
        self.shared = shared
        self.fh = None
        self.noop = fcntl is None and msvcrt is None

    def _try_once(self):
        if fcntl is not None:
            fcntl.flock(self.fh.fileno(), (fcntl.LOCK_SH if self.shared else fcntl.LOCK_EX)
                        | fcntl.LOCK_NB)
        else:
            self.fh.seek(0)
            msvcrt.locking(self.fh.fileno(), msvcrt.LK_NBLCK, 1)

    def acquire(self):
        if self.noop:
            print("WARN: no advisory file locking on this platform (%s) - concurrent"
                  " plan.py writes are UNPROTECTED" % sys.platform)
            return True
        self.fh = open(self.path, "a+b")
        deadline = time.time() + self.timeout
        while True:
            try:
                self._try_once()
                return True
            except OSError:
                if time.time() >= deadline:
                    self.fh.close()
                    self.fh = None
                    return False
                time.sleep(0.05)

    def release(self):
        if self.fh is None:
            return
        try:
            if fcntl is not None:
                fcntl.flock(self.fh.fileno(), fcntl.LOCK_UN)
            else:
                self.fh.seek(0)
                msvcrt.locking(self.fh.fileno(), msvcrt.LK_UNLCK, 1)
        except OSError:
            pass
        self.fh.close()
        self.fh = None

    def __enter__(self):
        return self.acquire()

    def __exit__(self, *exc):
        self.release()
        return False


def load_delay():
    """Test seam: `PB_PLAN_TEST_DELAY=<s>` widens load -> save so the race is FORCED rather
    than hoped for: a concurrency case must not pass merely because the box was fast."""
    d = float(os.environ.get("PB_PLAN_TEST_DELAY", "0") or 0)
    if d > 0:
        time.sleep(d)


def clock():
    """HH:MM for the §3.3 stamps; `PB_PLAN_TEST_CLOCK` pins it for the selftest."""
    return os.environ.get("PB_PLAN_TEST_CLOCK") or datetime.datetime.now().strftime("%H:%M")


def default_plan():
    cands = sorted(glob.glob("milestones/*/*implementation_plan.md"), key=os.path.getmtime, reverse=True)
    for path in cands:
        text, _ = read_text(path)
        for ln in text.split("\n"):
            if ln.startswith("- Status:") and state_of(ln.split(":", 1)[1]) in ("TODO", "IN PROGRESS"):
                return path
    return cands[0] if cands else None


# ------------------------------------------------------------------------- parsing
def fence_spans(lines):
    """[(open, end)] of every code fence, `end` exclusive: a heading inside one is no block.

    A fence opens on three or more backticks or tildes, after any indentation and at most one
    list marker (`  1. ` then the fence, as Verify steps are written); it closes on a line of
    the same character, as many or more, alone on its line (blanks and a CR trimmed).  A fence
    opened off column 0 also ends at the first non-blank line that starts at column 0 - its
    list item ends there - and that line is read as ordinary text.  A plain toggle on any
    fence-looking line loses real blocks on plans that open fences after a list marker
    (measured in the fleet: 1 block for 80, 11 for 24, 6 for 26).
    """
    spans, i, n = [], 0, len(lines)
    while i < n:
        m = OPEN_RE.match(lines[i])
        if not m:
            i += 1
            continue
        ch, width = m.group(1)[0], len(m.group(1))
        indented = lines[i][:1] not in ("`", "~")
        j, end = i + 1, None
        while j < n:
            t = lines[j].strip(" \t\r")
            if t[:1] == ch and len(t) >= width and t == ch * len(t):
                end = j + 1
                break
            if indented and re.match(r"[^ \t\r]", lines[j]):
                end = j
                break
            j += 1
        end = n if end is None else end
        spans.append((i, end))
        i = end
    return spans


def fence_mask(lines, spans=None):
    mask = [False] * len(lines)
    for lo, hi in (fence_spans(lines) if spans is None else spans):
        for k in range(lo, hi):
            mask[k] = True
    return mask


def gate_line(lines, mask, i):
    """A `>` line or a `---` rule at column 0, outside a fence, with a blank line above it: where a
    phase's gate starts (§10).  Glued to the line above, a `>` line is that line's quote."""
    return not mask[i] and GATE_RE.match(lines[i]) is not None and i > 0 and not lines[i - 1].strip()


def body_end(lines, mask, start, end):
    """One past a block's last body line.  The block's *trailer* is not the block's: from the first
    section line under its last field - a `###`-`######` heading, or a gate line (`gate_line`): a
    phase's `> **Commit gate (lead):**` banner (§10), the next lot's heading, a closing note after
    them - to the span's end; with none, the `>` lines and `---` rules at the span's end, blanks
    between.  A `>` line glued to the body (no blank above it) is the body's: a quote that ends a
    field; a `###` with a field of the block below it is the block's own."""
    fields = [i for i in range(start + 1, end) if not mask[i] and FIELD_RE.match(lines[i])]
    for i in range(fields[-1] + 1 if fields else end, end):
        if not mask[i] and (SUBHEAD_RE.match(lines[i]) or gate_line(lines, mask, i)):
            while i > start + 1 and not mask[i - 1] and not lines[i - 1].strip():
                i -= 1
            return i
    k = end
    while k > start + 1 and not mask[k - 1] and (not lines[k - 1].strip() or TRAILER_RE.match(lines[k - 1])):
        k -= 1
    if lines[k - 1].strip():
        while k < end and lines[k].startswith(">"):
            k += 1
    return k


class Block:
    def __init__(self, bid, start, end, lines, mask):
        self.id, self.start, self.end, self._lines, self._mask = bid, start, end, lines, mask
        self.last = body_end(lines, mask, start, end)

    @property
    def lines(self):
        return self._lines[self.start:self.end]

    @property
    def body(self):
        """The block's own lines, heading first: its trailer and the blanks around it left out."""
        return self._lines[self.start:self.last]

    @property
    def trailer(self):
        """The trailer's lines, blanks dropped: [] for a block that has none."""
        return [l for l in self._lines[self.last:self.end] if l.strip()]

    @property
    def heading(self):
        return self._lines[self.start]

    def status_index(self):
        for i in range(self.start + 1, self.end):
            if self._lines[i].strip():
                return i
        return -1

    @property
    def status_line(self):
        i = self.status_index()
        return self._lines[i] if i >= 0 else ""

    @property
    def status_text(self):
        ln = self.status_line
        return ln.split(":", 1)[1].strip() if ln.startswith("- Status:") else None

    @property
    def state(self):
        ln = self.status_line
        return state_of(ln.split(":", 1)[1]) if ":" in ln else None

    def field(self, name):
        """(first_line_index, end_index_exclusive) of `- <name>:` incl. continuations,
        trailing blank lines excluded so an edit never eats a block separator, nor the trailer; a
        line inside a fence neither starts nor ends a field, and no field runs over a gate line
        (a quote or a rule after a blank: a note between two fields is no field's)."""
        want = "- %s:" % name
        for i in range(self.start + 1, self.last):
            if not self._mask[i] and self._lines[i].startswith(want):
                j = i + 1
                while j < self.last and (self._mask[j] or not (FIELD_RE.match(self._lines[j])
                                                              or self._lines[j].startswith("## ")
                                                              or gate_line(self._lines, self._mask, j))):
                    j += 1
                while j - 1 > i and not self._lines[j - 1].strip():
                    j -= 1
                return i, j
        return None

    def field_text(self, name):
        span = self.field(name)
        if not span:
            return None
        return "\n".join(self._lines[span[0]:span[1]]).split(":", 1)[1]


def state_of(text):
    """A §3.3 state, anchored: the status text *starts* with it, as a whole word, after bold or
    code marks. `ALMOST DONE` is not a state; a state word in the plan's own language (`TERMINÉ`,
    `À FAIRE`) reads as its state, and nothing else does."""
    t = text.strip().lstrip("*`").strip().upper()
    for st in STATES:
        if re.match(re.escape(st) + r"(?!\w)", t):
            return st
    for rx, st in LANG_STATES:
        if re.match(r"(?:%s)(?!\w)" % rx, t):
            return st
    return None


def block_state(b):
    """The state the lint reads a block by, wherever an old plan keeps it: the `- Status:` first
    line, else the first `- Status:` field further down, else the heading after its type tag (an
    old stub's `**JUDGE** · **DONE (2026-08-12)**`); None when none of them starts with a state."""
    if b.status_line.startswith("- Status:"):
        return state_of(b.status_text)
    for i in range(b.start + 1, b.end):
        if not b._mask[i] and STATUS_FIELD_RE.match(b._lines[i]):
            return state_of(b._lines[i].split(":", 1)[1])
    tag = TAG_RE.search(b.heading)
    for seg in re.split(r"\s[·—–]\s", b.heading[tag.end():]) if tag else ():
        st = state_of(re.sub(r"^[\s(*`_]*(?:Status\W*)?", "", seg))
        if st:
            return st
    return None


def status_error(text):
    """Why `text` is off §3.3's closed set, else None: a stall written in prose or in another
    language is refused, never guessed, so it is counted like any other status."""
    t = text.strip()
    for st, shape, why in CLOSED_SET:
        if re.match(re.escape(st) + r"(?![A-Za-z])", t):
            return None if shape.match(t) else "%r: %s" % (t, why)
    return "%r is off §3.3's closed set - the statuses: %s" % (t, CLOSED_SHAPES)


def stamped(text, old, date, now):
    """§3.3's stamps: a bare `IN PROGRESS` / `DONE` (or one carrying only today's date) gains
    the date and time; DONE gains the start time read from the IN PROGRESS stamp it replaces.
    Any other text is written as typed."""
    for st in ("IN PROGRESS", "DONE"):
        if text in (st, "%s (%s)" % (st, date)):
            if st == "IN PROGRESS":
                return "IN PROGRESS (%s %s)" % (date, now)
            m = STAMP_RE.match(old or "")
            if not m:
                return "DONE (%s %s)" % (date, now)
            began = m.group(2) if m.group(1) == date else "%s %s" % (m.group(1), m.group(2))
            return "DONE (%s %s, started %s)" % (date, now, began)
    return text


def id_tail(bid):
    """`M4-TH-adopt-a` -> `TH-adopt-a`; `M12.1-T2a` -> `T2a`."""
    return bid.split("-", 1)[1] if "-" in bid else bid


def id_type(bid):
    """(the types the id may carry, the tag `append` writes) from §0's table, else None."""
    tail = id_tail(bid)
    for rx, allowed, written in ID_TYPES:
        if re.match(rx, tail):
            return allowed, written
    return None


def split_of(tail, tails):
    """True when `tail` is a split of a number the plan already holds (`T24a` beside `T24`,
    `D6b2` beside `D6b`, `TH-d` beside `TH-a`): §3.1 - a split mints no new number."""
    m = re.match(r"^([A-Z]+)(\d*)(.*)$", tail)
    if not m or not m.group(3):
        return False
    cls, num, rest = m.groups()
    if num and rest[:1].islower():
        fam = re.compile(r"^%s%s(?!\d)" % (cls, num))
    elif not num and re.fullmatch(r"(?:-[A-Za-z0-9]+)*-[a-z]", rest):
        fam = re.compile(r"^%s%s-" % (cls, re.escape(rest.rsplit("-", 1)[0])))
    else:
        return False
    return any(t != tail and fam.match(t) for t in tails)


def find_blocks(lines, mask):
    tops = [i for i, ln in enumerate(lines) if not mask[i] and TOP_RE.match(ln)]
    out = []
    for k, i in enumerate(tops):
        m = BLOCK_RE.match(lines[i])
        if m:
            out.append(Block(m.group(1), i, tops[k + 1] if k + 1 < len(tops) else len(lines), lines, mask))
    return out


def header_end(lines, blocks):
    return blocks[0].start if blocks else len(lines)


# ------------------------------------------------------------------ the ladder and the rating
# §0: the header's `Models:` line is the ladder once it reads `<agent> — <rung> · <rung> · … —
# strongest first; read <date> from <source>`; any other `Models:` line (a v12 plan's "the lead's
# pick") is no ladder.  §3.2: a heading's rating is the segment right after its bold type tag,
# `<model>, <level>`; ` · switch` may follow it (the lead deletes it to bypass Claude Code's switch).
MODELS_RE = re.compile(r"^[-*\s]*\**Models:\**\s*(.*)$")
MARK_RE = re.compile(r"\s+\((gate|usual|gate, usual)\)$")
LEVEL_RE = re.compile(r"[A-Za-z0-9][\w.-]*(?: [\w.-]+)*$")
ROLE_WORDS = ("gate rung", "usual rung", "lowest rung")    # a plan with no ladder yet (§3.2)
SWITCH = "switch"
TYPE_WORDS = set(TYPES) | {"BUILDER", "JUDGE", "HUMAN", "LEAD"}


def parse_rung(text):
    """(model, level, marks) for `<model>, <level>` with an optional ` (gate)` / ` (usual)` /
    ` (gate, usual)`, else None.  The level is the text after the last `, ` - a model may carry a
    comma or a dot (`Sonnet 5.5`, `gpt-5.5-codex`) and parses whole; `none` is a level."""
    t, marks = text.strip(), ()
    m = MARK_RE.search(t)
    if m:
        marks, t = tuple(w.strip() for w in m.group(1).split(",")), t[:m.start()]
    if ", " not in t:
        return None
    model, level = (s.strip() for s in t.rsplit(", ", 1))
    if not model or re.search(r"[·*`()\[\]]", model) or not LEVEL_RE.match(level):
        return None
    return model, level, marks


def rung_key(model, level):
    return " ".join(model.split()).casefold(), " ".join(level.split()).casefold()


class Ladder:
    """The header's `Models:` ladder: the agent, the rungs strongest first, what is wrong with it."""

    def __init__(self, line, text):
        self.line, self.text, self.rungs, self.errors = line, text, [], []
        parts = text.split(" — ")
        if len(parts) < 3 or not parts[2].startswith("strongest first"):
            self.agent = parts[0].strip()
            self.errors.append("the `Models:` line (line %d) says `strongest first` but is not `<agent> — "
                               "<model>, <level> (gate) · … — strongest first; read <date> from <source>` "
                               "(§0)" % (line + 1))
            return
        self.agent = parts[0].strip()
        for raw in parts[1].split(" · "):
            r = parse_rung(raw)
            if r:
                self.rungs.append((raw.strip(),) + r)
            else:
                self.errors.append("the ladder's rung %r (line %d) is not `<model>, <level>` (§0)"
                                   % (raw.strip(), line + 1))
        for mark in ("gate", "usual"):
            n = sum(mark in r[3] for r in self.rungs)
            if n != 1:
                self.errors.append("the ladder (line %d) marks %d rung(s) `(%s)` - exactly one (§0)"
                                   % (line + 1, n, mark))
        if not self.agent:
            self.errors.append("the ladder (line %d) names no agent (§0)" % (line + 1))

    def words(self):
        return " · ".join(r[0] for r in self.rungs) or "(no rung parses)"

    def holds(self, rating):
        r = parse_rung(rating)
        return bool(r) and not r[2] and rung_key(r[0], r[1]) in {rung_key(x[1], x[2]) for x in self.rungs}


def read_ladder(lines, mask, end):
    """The header's ladder, or None: the first `Models:` line above the first block, outside a
    fence, that says `strongest first` (§0) - every plan before its v12.1 adoption has none."""
    for i in range(end):
        if not mask[i]:
            m = MODELS_RE.match(lines[i])
            if m and "strongest first" in m.group(1):
                return Ladder(i, m.group(1).strip())
    return None


def type_tag(heading):
    """The heading's bold type tag (§0): the first bold segment naming a type or an alias - never
    a bold word in the title, never an old stub's `**DONE (…)**`."""
    for m in TAG_RE.finditer(heading):
        if TYPE_WORDS & set(re.findall(r"[A-Z]+", m.group(1))):
            return m
    return None


def rating_seg(seg):
    """True when a heading segment sits in the rating's slot: a role word, the switch, or
    `<model>, <level>` - on the ladder or off it (the check says which)."""
    s = seg.strip()
    r = parse_rung(s)
    return s in ROLE_WORDS or s == SWITCH or bool(r and not r[2])


def heading_title(heading):
    """The heading's title (§3.2): the text between `## <ID> · ` and ` · **<TYPE>**` - a bare `·`
    inside it (`B·S`) and a spaced one are the title's, never a field separator (L-25).  With no
    type tag, the segments up to the rating, the switch or the order clause."""
    m = BLOCK_RE.match(heading)
    rest = heading[m.end():] if m else ""
    if not rest.startswith(" · "):
        return None
    tag = type_tag(rest)
    if tag:
        t = rest[3:tag.start()]
        return (t[:-3] if t.endswith(" · ") else t).strip() or None
    segs = rest[3:].split(" · ")
    at = next((k for k in range(1, len(segs)) if segs[k].startswith("(") or rating_seg(segs[k])), len(segs))
    return " · ".join(segs[:at]).strip() or None


def heading_rating(heading):
    """(rating, switch) from a heading (§3.2): the segment right after the type tag when it reads
    `<model>, <level>` or a role word, else None; `switch` True when ` · switch` sits right after
    the type tag or the rating.  The order clause, `∥ set-X` and an old stub's `**DONE (…)**` are
    never a rating; the switch is read, never written."""
    tag = type_tag(heading)
    segs = heading[tag.end():].rstrip().split(" · ") if tag else [""]
    segs = [s.strip() for s in segs[1:]] if segs[0] == "" else []
    if not segs:
        return None, False
    if segs[0] == SWITCH:
        return None, True
    r = parse_rung(segs[0])
    if segs[0] in ROLE_WORDS or (r and not r[2]):
        return segs[0], len(segs) > 1 and segs[1] == SWITCH
    return None, False


def rated(bid):
    """A block the rating rule binds: every id but a Q, which the lead answers (§3.2)."""
    typed = id_type(bid)
    return not (typed and typed[0] == ())


def rating_error(bid, heading, ladder):
    """Why a block's heading fails the plan's ladder (§3.2), else None."""
    rating, switch = heading_rating(heading)
    if rating is None:
        return ("%s: no rating after its type tag%s - write one rung of the ladder there: %s"
                % (bid, " (` · switch` with no rating before it)" if switch else "", ladder.words()))
    if not ladder.holds(rating):
        return ("%s: rating %r is off the ladder%s - its rungs: %s"
                % (bid, rating, " (a role word: the adoption converts it to a rung)"
                   if rating in ROLE_WORDS else "", ladder.words()))
    return None


# §0 and §11 (v13, DEC-7): a rating pass fires on the lead's word or at a gate, never on a count of carried
# flags - the lint counts none, `flag` and `header` print none.  A plan's Rules may still carry v12's
# `Rating refresh: <n> flags`: read as history (named on the lint's HISTORY line), never counted or red.
REFRESH_RE = re.compile(r"Rating refresh:\**\s*(\d+)\s*flags?\b")


def refresh_history(plan):
    """The Rules' v12 `Rating refresh: <n> flags` entry, or None: a line the lint reads as history."""
    span = plan.section("## Rules")
    for i in range(*span) if span else ():
        m = None if plan.mask[i] else REFRESH_RE.search(plan.lines[i])
        if m:
            return m.group(0)
    return None


def section_span(lines, prefix, limit, mask=None):
    for i in range(min(limit, len(lines))):
        if (mask is None or not mask[i]) and lines[i].startswith(prefix):
            j = i + 1
            while j < limit and not ((mask is None or not mask[j]) and TOP_RE.match(lines[j])):
                j += 1
            return i, j
    return None


class Flow:
    """The first markdown table under `## Flow`, and how the plan's Flow reads (`kind`): `per-task`
    when most of its rows name a block (or it has none yet) - checked row by row; `prose` (a
    section with no table), `phase-table` (most rows name no block) or `none` (no `## Flow`) are
    history: no block needs a row and none is written, as `propagate.py` reads them (§6.4)."""

    def __init__(self, lines, limit, mask=None):
        self.rows = []          # list of (line_index, [cells])
        self.head = []
        self.start = self.stop = -1
        self.kind = "none"
        span = section_span(lines, "## Flow", limit, mask)
        if not span:
            return
        self.kind = "prose"
        i, end = span
        while i < end and not lines[i].lstrip().startswith("|"):
            i += 1
        j = i
        while j < end and lines[j].lstrip().startswith("|"):
            j += 1
        if j - i < 2:
            return
        self.start, self.stop = i, j
        self.head = cells(lines[i])
        for k in range(i + 2, j):
            self.rows.append((k, cells(lines[k])))
        named = sum(1 for _, cell in self.ids() if ID_START_RE.match(cell))
        self.kind = "per-task" if 2 * named > len(self.rows) or not self.rows else "phase-table"

    def col(self, *names):
        low = [c.strip().lower() for c in self.head]
        for n in names:
            if n in low:
                return low.index(n)
        return -1

    def status_col(self):
        c = self.col("status")
        return c if c >= 0 else len(self.head) - 1

    def row_for(self, bid):
        c = self.col("task", "id", "block")
        c = c if c >= 0 else 0
        for idx, cs in self.rows:
            if len(cs) > c and clean(cs[c]) == bid:
                return idx, cs
        return None

    def ids(self):
        c = self.col("task", "id", "block")
        c = c if c >= 0 else 0
        return [(idx, clean(cs[c])) for idx, cs in self.rows if len(cs) > c]


def cells(line):
    s = line.strip()
    if s.startswith("|"):
        s = s[1:]
    if s.endswith("|"):
        s = s[:-1]
    return s.split("|")


def render_row(cs):
    return "|" + "|".join(cs) + "|"


def clean(cell):
    return cell.replace("`", "").replace("*", "").strip()


def set_cell(cs, idx, value):
    out = list(cs)
    while len(out) <= idx:
        out.append(" ")
    out[idx] = " %s " % value.strip()
    return out


# ------------------------------------------------------------------------- verdict
def counts_line(name, checks, nfails, nwarns, counts=()):
    """The one counts line every call prints (and `show` stores in the task's baseline record)."""
    return "%s: checks=%d failed=%d warnings=%d%s" % (name, checks, nfails, nwarns,
                                                        "".join(" · %s=%s" % kv for kv in counts))


def verdict(name, checks, fails, warns=(), payload=None, as_json=False, refused=False, counts=(), history=""):
    """The §4 Rule 4 shape; `history` - what the lint read as history - is one `HISTORY:` line, never a failure."""
    if as_json:
        print(json.dumps({"cmd": name, "checks": checks, "failed": len(fails),
                          "warnings": len(warns), "failures": list(fails),
                          "warns": list(warns), "refused": bool(refused), "history": history,
                          "counts": dict(counts), "data": payload or {}}, indent=1))
    else:
        print(counts_line(name, checks, len(fails), len(warns), counts))
        if history:
            print("HISTORY: " + history)
        for f in fails:
            print("FAIL: " + f)
        for w in warns:
            print("WARN: " + w)
        if refused:
            print("REFUSED: %s wrote nothing - the failed check(s) above blocked the write" % name)
    if checks == 0:
        print("=== NO-GO: zero checks ===")
        return 1
    if fails:
        print("=== NO-GO: %d violation(s) ===" % len(fails))
        return 1
    print("=== GO ===")
    return 0


class Plan:
    def __init__(self, path):
        self.path = path
        text, self.nl = read_text(path)
        with open(path, "rb") as fh:          # L-19: read, never written
            self.mixed = mixed_endings(fh.read())
        load_delay()
        self.lines = text.split("\n")
        self.reparse()

    def reparse(self):
        self.spans = fence_spans(self.lines)
        self.mask = fence_mask(self.lines, self.spans)
        self.blocks = find_blocks(self.lines, self.mask)
        self.header_end = header_end(self.lines, self.blocks)
        self.flow = Flow(self.lines, self.header_end, self.mask)
        self.ladder = read_ladder(self.lines, self.mask, self.header_end)

    def block(self, bid):
        for b in self.blocks:
            if b.id == bid:
                return b
        return None

    def section(self, prefix):
        return section_span(self.lines, prefix, self.header_end, self.mask)

    def save(self):
        write_text(self.path, "\n".join(self.lines), self.nl)
        self.reparse()

    def save_if(self, fails):
        """A call whose own checks failed writes NOTHING: the in-memory edit is dropped, so a
        NO-GO always leaves the plan byte-identical and the same call can be retried without
        duplicating anything.  Returns True when the plan was written."""
        if fails:
            return False
        self.save()
        return True


def no_block(plan, bid, what="block"):
    """The refusal for an id the plan does not hold, naming the whole ids it may have meant."""
    near = [b.id for b in plan.blocks if id_tail(b.id) == bid or b.id.lower() == bid.lower()]
    return "no %s %s in %s%s" % (what, bid, plan.path,
                                 " - ids are written whole: %s" % " · ".join(near) if near else "")


def trailer_note(b):
    """A block's trailer named for a WARN: its first line, cut to 60 characters."""
    t = b.trailer[0].strip()
    return t if len(t) <= 60 else t[:59] + "…"


def above_trailer(bid, anchor):
    """The WARN when `bid` goes in right after `anchor`'s body, above its trailer (§10's banner)."""
    return ("%s went in above %s's trailer (%s), which stays last - check which side of it the block "
            "belongs on" % (bid, anchor.id, trailer_note(anchor)))


# ------------------------------------------------------------------------ the edits
def edit_status(plan, bid, text, a):
    """The Status line and its Flow cell, in memory: (checks, fails, final text)."""
    b = plan.block(bid)
    if not b:
        return 1, [no_block(plan, bid)], None
    if not b.status_line.startswith("- Status:"):
        return 1, ["%s: its first line is not `- Status:` (line %d) - fix the block first"
                   % (bid, b.status_index() + 1)], None
    text = stamped(text.strip(), b.status_text, a.date, clock())
    why = status_error(text)
    if why:
        return 1, [why], None
    # A Flow read as history (prose, a phase table, none) holds no row to keep in step.
    row = plan.flow.row_for(bid) if plan.flow.kind == "per-task" else None
    if plan.flow.kind == "per-task" and not row:
        return 1, ["no Flow row for %s - add the row first, then re-run (nothing was written)" % bid], None
    plan.lines[b.status_index()] = "- Status: " + text
    if row:
        idx, cs = row
        plan.lines[idx] = render_row(set_cell(cs, plan.flow.status_col(), text))
    plan.reparse()
    return 1 + bool(row), [], text


def cmd_status(plan, a):
    text = " ".join(a.status).strip()
    checks, fails, final = edit_status(plan, a.id, text, a)
    saved = plan.save_if(fails)
    return verdict("status", checks, fails, payload={"id": a.id, "status": final}, as_json=a.json,
                   refused=not saved, counts=[("flow", plan.flow.kind)])


def handoff_body(a):
    """The handoff's lines from --text or --file: (lines, fails)."""
    if a.file and not os.path.isfile(a.file):
        return None, ["no handoff file %s - nothing was written" % a.file]
    try:
        text = read_text(a.file)[0] if a.file else a.text
    except (OSError, UnicodeDecodeError) as exc:
        return None, ["cannot read %s: %s" % (a.file, exc)]
    body = [l.rstrip() for l in text.strip("\n").split("\n")]
    if not body or not body[0].strip():
        return None, ["an empty handoff - nothing was written"]
    return body, []


def edit_handoff(plan, bid, body, allow_long):
    """Replaces the `- Handoff:` field in memory: (checks, fails, warns)."""
    b = plan.block(bid)
    if not b:
        return 1, [no_block(plan, bid)], []
    if len(body) > 8 and not allow_long:
        return 1, ["handoff is %d lines (max 8; detail goes to tasks/<ID>.md, or --allow-long)"
                   % len(body)], []
    warns = []
    if len(body) > 8:
        warns.append("handoff is %d lines - over the 8-line bar, allowed by --allow-long" % len(body))
    detail = os.path.join(os.path.dirname(plan.path), "tasks", "%s.md" % bid)
    if not os.path.exists(detail):
        warns.append("no %s - detail belongs there, not in the plan" % detail)
    new = ["- Handoff: " + body[0]] + ["  " + l.lstrip() for l in body[1:]]
    span = b.field("Handoff")
    if span:
        plan.lines[span[0]:span[1]] = new
    else:
        plan.lines[b.last:b.last] = new
        # Not a partial edit: the handoff IS written, at the end of the block's body - above its
        # trailer.  A warning, not a failure, so the write is complete and lands.
        warns.append("block %s had no `- Handoff:` field; one was appended at the end of the block" % bid)
    plan.reparse()
    return 1, [], warns


def cmd_handoff(plan, a):
    body, fails = handoff_body(a)
    if fails:
        return verdict("handoff", 1, fails, as_json=a.json, refused=True)
    checks, fails, warns = edit_handoff(plan, a.id, body, a.allow_long)
    saved = plan.save_if(fails)
    return verdict("handoff", checks, fails, warns, payload={"lines": len(body)}, as_json=a.json,
                   refused=not saved)


def cmd_close(plan, a):
    """A task's whole close-out in one write: status, handoff, register lines (§A.1)."""
    body, fails = handoff_body(a)
    if fails:
        return verdict("close", 1, fails, as_json=a.json, refused=True)
    checks, fails, final = edit_status(plan, a.id, a.status, a)
    warns = []
    if not fails:
        c, f, warns = edit_handoff(plan, a.id, body, a.allow_long)
        checks, fails = checks + c, f
    counts = []
    if not fails and a.set:
        c, f, w, counts = edit_register(plan, a.set)
        checks, fails, warns = checks + c, f, warns + w
    saved = plan.save_if(fails)
    return verdict("close", checks, fails, warns, payload={"id": a.id, "status": final},
                   as_json=a.json, refused=not saved,
                   counts=[("handoff_lines", len(body)), ("flow", plan.flow.kind)] + counts)


def cmd_flag(plan, a):
    b = plan.block(a.id)
    if not b:
        return verdict("flag", 1, [no_block(plan, a.id)], as_json=a.json, refused=True)
    entry = "· [%s, %s] %s" % (a.frm, a.date, a.text)
    span = b.field("Carried flags")
    if span:
        plan.lines[span[1] - 1] = plan.lines[span[1] - 1].rstrip() + " " + entry
    else:
        plan.lines[b.status_index() + 1:b.status_index() + 1] = ["- Carried flags: " + entry[2:].strip()]
    saved = plan.save_if([])
    # v13 (DEC-7): no count of carried flags - a flag fires no rating pass, so `flag` prints none.
    return verdict("flag", 1, [], payload={"id": a.id}, as_json=a.json, refused=not saved)


def read_new_block(plan, call, path, as_json):
    """The block file a filing call reads: (a refusal verdict, None) or (None, (id, body, status line, warns)).
    Shared by `append` and `file-d`: the heading, a fresh id, a Status of §3.3's set, the type written from
    §0's table when the heading has none, and - once the header holds a ladder - a rung of it."""
    def refuse(why):
        return verdict(call, 1, [why], as_json=as_json, refused=True), None
    if not os.path.isfile(path):
        return refuse("no block file %s - nothing to %s" % (path, "append" if call == "append" else "file"))
    try:
        text, _ = read_text(path)
    except (OSError, UnicodeDecodeError) as exc:
        return refuse("cannot read %s: %s" % (path, exc))
    body = [l.rstrip() for l in text.strip("\n").split("\n")]
    m = BLOCK_RE.match(body[0])
    if not m:
        return refuse("%s does not start with a `## <ID> · <title> · **<TYPE>**` heading" % path)
    new_id = m.group(1)
    if plan.block(new_id):
        return refuse("id %s is already in the plan" % new_id)
    first = next((l for l in body[1:] if l.strip()), "")
    why = status_error(first.split(":", 1)[1]) if first.startswith("- Status:") else \
        "the block's first line is not `- Status:`"
    if why:
        return refuse("%s: %s" % (new_id, why))
    warns = []
    # §0: the type follows the id - written from the table when the heading has none.
    typed = id_type(new_id)
    if not TAG_RE.search(body[0]):
        if typed:
            parts = body[0].split(" · ")    # the type goes before the rating, the switch, the order
            at = next((k for k in range(2, len(parts))
                       if parts[k].startswith("(") or rating_seg(parts[k])), len(parts))
            parts[at:at] = ["**%s**" % typed[1]]
            body[0] = " · ".join(parts)
        else:
            warns.append("no type written: %s's class is not in §0's id table" % new_id)
    # §3.2: once the header carries a ladder, a block is filed with a rung of it - by its filer, in
    # this edit; the heading is never rated (nor its switch written) by the tool.
    if plan.ladder and rated(new_id):
        why = rating_error(new_id, body[0], plan.ladder)
        if why:
            return refuse(why)
    return None, (new_id, body, first, warns)


def new_flow_row(plan, cs, body, new_id, goal, order, status):
    """The Flow row of a filed block, rendered from the row `cs` it is laid out like."""
    bold = TAG_RE.search(body[0])
    out = [" " for _ in cs] or [" ", " ", " ", " ", " "]
    for k, name in enumerate(c.strip().lower() for c in plan.flow.head):
        if k >= len(out):
            out.append(" ")
        if name in ("task", "id", "block"):
            out[k] = " %s " % new_id
        elif name in ("type", "stance", "role", "model", "who"):
            out[k] = " %s " % (bold.group(1) if bold else "")
        elif name == "goal":
            out[k] = " %s " % (goal or heading_title(body[0]) or new_id)
        elif name == "order":
            out[k] = " %s " % order
        elif name == "status":
            out[k] = " %s " % status.split(":", 1)[1].strip()
    return render_row(out)


def bump_counter(plan, new_id):
    """`<class>=<n>` +1 on the Pipeline state's Counters line, in place (no line moves). A split mints
    no number. Returns (counts, line index or None, the class letters, split) - `counts` False when a
    number was due and the line holds no such counter."""
    tail = id_tail(new_id)
    letters = re.match(r"^[A-Z]+", tail)
    split = split_of(tail, [id_tail(b.id) for b in plan.blocks])
    if not letters or split:
        return True, None, letters.group(0) if letters else "", split
    span = plan.section("## Pipeline state")
    if span:
        for i in range(*span):
            if plan.lines[i].startswith("- Counters:"):
                pat = re.compile(r"(?<![A-Za-z])%s=(\d+)" % re.escape(letters.group(0)))
                mm = pat.search(plan.lines[i])
                if mm:
                    plan.lines[i] = pat.sub("%s=%d" % (letters.group(0), int(mm.group(1)) + 1),
                                            plan.lines[i], count=1)
                    return True, i, letters.group(0), split
                break
    return False, None, letters.group(0), split


def counter_fix(plan, letters, call):
    # A hard refusal that writes nothing, NOT a warning that lands the block: `lint` has
    # no counter check, so a warning here would rot unseen.
    return ("no `%s=<n>` counter in the `- Counters:` line of the Pipeline state - "
            "nothing was written; add it first, e.g. `%s --plan %s register "
            "--set \"Counters=<the whole line> · %s=0\"`, then re-run this %s"
            % (letters, PROG, plan.path, letters, call))


def cmd_append(plan, a):
    anchor = plan.block(a.after)
    if not anchor:
        return verdict("append", 1, [no_block(plan, a.after, "anchor block")], as_json=a.json, refused=True)
    refusal, got = read_new_block(plan, "append", a.block, a.json)
    if refusal:
        return refusal
    new_id, body, first, warns = got
    checks, fails = 0, []
    at = anchor.last                  # above the anchor's trailer, which stays last (§10's banner)
    if anchor.trailer:
        warns.append(above_trailer(new_id, anchor))
    plan.lines[at:at] = [""] + body
    checks += 1
    plan.reparse()
    per_task = plan.flow.kind == "per-task"    # a Flow read as history gets no row (§6.4, as propagate.py)
    row = plan.flow.row_for(a.after) if per_task else None
    if row:
        idx, cs = row
        plan.lines[idx + 1:idx + 1] = [new_flow_row(plan, cs, body, new_id, a.goal, "AFTER %s" % a.after, first)]
        checks += 1
    elif per_task:
        fails.append("anchor %s has no Flow row - a block with no row would be a partial file; "
                     "nothing was written" % a.after)
    counted, _, letters, split = bump_counter(plan, new_id)
    if letters and not split:
        checks += 1
        if not counted:
            fails.append(counter_fix(plan, letters, "append"))
    saved = plan.save_if(fails)
    return verdict("append", checks, fails, warns, payload={"id": new_id, "after": a.after,
                                                            "split": split},
                   as_json=a.json, refused=not saved,
                   counts=[("flow", plan.flow.kind), ("flow_row", "written" if row and saved else "none")])


BLOCKED_D_RE = re.compile(r"^BLOCKED-(D[0-9][A-Za-z0-9.]*(?:\s*[,·+&]\s*D[0-9][A-Za-z0-9.]*)*)")


def blocked_by(status_text):
    """The D tails a `BLOCKED-D<n>[, D<m>…]` status names, else []."""
    m = BLOCKED_D_RE.match(status_text.strip().lstrip("*`").strip())
    return re.findall(r"D[0-9][A-Za-z0-9.]*", m.group(1)) if m else []


def blocker_block(plan, finder, tail):
    """The block `BLOCKED-<tail>` names, in the finder's milestone: the one whose id is `<prefix>-<tail>`."""
    prefix = finder.id[:len(finder.id) - len(id_tail(finder.id))]
    return plan.block(prefix + tail)


STRAY = "PB_PLAN_TEST_STRAY"          # test seams of `file-d`: a byte written elsewhere, the Flow row left below
ROW_BELOW = "PB_PLAN_TEST_ROW_BELOW"


def blocks_line(body, finder_id):
    """The D's body with its `- Blocks:` line naming the finder: (body, refusal or None). An absent line is
    added under the Status line; a placeholder or `nothing` is replaced; a line already naming the finder
    stays; one naming another block is refused (the D would block two)."""
    out, hit = list(body), None
    for i, l in enumerate(out):
        if l.startswith("- Blocks:"):
            hit = i
            break
    if hit is None:
        at = next(i for i, l in enumerate(out) if l.startswith("- Status:")) + 1
        out.insert(at, "- Blocks: %s" % finder_id)
        return out, None
    rest = out[hit].split(":", 1)[1].strip()
    head, sep, tail = rest.partition(" · ")
    head = head.strip()
    if head == finder_id:
        return out, None
    if head.lower() in ("nothing", "none", "") or head.startswith("<"):
        out[hit] = "- Blocks: %s%s%s" % (finder_id, sep, tail)
        return out, None
    return out, "the D's `- Blocks:` line names %s, not %s - one D blocks one block; fix the file first" % (head, finder_id)


def cmd_file_d(plan, a):
    """R40 / §5 E1: a D that blocks its finder goes above the finder's block, and the finder goes
    `BLOCKED-D<n>` - the D's block, its Flow row, the finder's Status line and Flow cell and the D counter, one write."""
    call = "file-d"
    finder = plan.block(a.above)
    if not finder:
        return verdict(call, 1, [no_block(plan, a.above, "finder block")], as_json=a.json, refused=True)
    refusal, got = read_new_block(plan, call, a.block, a.json)
    if refusal:
        return refusal
    new_id, body, first, warns = got
    tail = id_tail(new_id)

    def refuse(why):
        return verdict(call, 1, [why], as_json=a.json, refused=True)
    if not re.match(r"^D[0-9]", tail):
        return refuse("%s is no D (D<n>) - only a defect that blocks its finder is filed above it; any other "
                      "block: %s %s" % (new_id, PROG, CALLS["append"]))
    if finder.state not in ("TODO", "IN PROGRESS", "BLOCKED"):
        return refuse("%s is %s - a D blocks a block still to run (TODO · IN PROGRESS · BLOCKED-D<n>)"
                      % (finder.id, finder.state or "stateless"))
    held = blocked_by(finder.status_text) if finder.state == "BLOCKED" else []
    if finder.state == "BLOCKED" and not held:
        return refuse("%s is `%s` - not BLOCKED-D<n>; set it TODO or IN PROGRESS first (%s %s)"
                      % (finder.id, finder.status_text, PROG, CALLS["status"]))
    per_task = plan.flow.kind == "per-task"
    frow = plan.flow.row_for(finder.id) if per_task else None
    if per_task and not frow:
        return refuse("finder %s has no Flow row - a block with no row would be a partial file; nothing was written"
                      % finder.id)
    body, why = blocks_line(body, finder.id)
    if why:
        return refuse("%s: %s" % (new_id, why))
    before = list(plan.lines)
    o_status, o_start = finder.status_index(), finder.start
    prev = next((b for b in reversed(plan.blocks) if b.start < o_start), None)
    # 1. the in-place writes (no line moves): the counter, the finder's Status and Flow cell
    counted, o_counter, letters, split = bump_counter(plan, new_id)
    if not counted:
        return refuse(counter_fix(plan, letters, call))
    status = "BLOCKED-" + ", ".join(held + [tail])
    checks, fails, final = edit_status(plan, finder.id, status, a)
    checks += 1
    if fails:
        return verdict(call, checks, fails, as_json=a.json, refused=True)
    # 2. the two inserts, the later position first so each keeps its original index
    block_lines = body + [""]
    o_row, cs = (frow[0], frow[1]) if frow else (None, None)
    row_line = None
    if frow:
        order = "AFTER %s" % prev.id if prev else "FIRST"
        row_line = new_flow_row(plan, cs, body, new_id, a.goal, order, first)
    row_at = o_row + (1 if os.environ.get(ROW_BELOW) else 0) if frow else None
    ops = [(o_start, block_lines)] + ([(row_at, [row_line])] if frow else [])
    ops.sort(key=lambda t: -t[0])
    for at, lines in ops:
        plan.lines[at:at] = lines
    checks += 1
    # 3. the write touches the new D, the finder's Status and its Flow cell, the two Flow rows and the counter - a
    #    byte elsewhere is refused, and so is a Flow row left below its finder's
    sizes = {o_start: len(block_lines)}
    if frow:
        sizes[row_at] = 1

    def shifted(at):
        return at + sum(n for k, n in sizes.items() if k < at)
    final_ins = {j for at, n in sizes.items() for j in range(shifted(at), shifted(at) + n)}
    if os.environ.get(STRAY):
        k = next(i for i, l in enumerate(plan.lines) if i not in final_ins and l.startswith("## Rules"))
        plan.lines[k] += " "
    rest = [l for i, l in enumerate(plan.lines) if i not in final_ins]
    allowed = {o_status, o_counter if o_counter is not None else -1}
    if frow:
        allowed.add(o_row)
    stray = [i + 1 for i, (x, y) in enumerate(zip(before, rest)) if x != y and i not in allowed]
    if len(rest) != len(before) or stray:
        return refuse("the write would touch more than the new D, the finder's Status and the two Flow rows "
                      "(line %s) - nothing was written" % (", ".join(map(str, stray[:3])) or "count"))
    if frow:
        f_row = o_row + sum(n for k, n in sizes.items() if k <= o_row)
        if shifted(row_at) >= f_row:
            return refuse("%s's Flow row would stand below %s's (line %d) - the plan would not run top to "
                          "bottom; nothing was written" % (new_id, finder.id, f_row + 1))
    plan.reparse()
    got_d, got_f = plan.block(new_id), plan.block(finder.id)
    if not got_d or not got_f or got_d.start >= got_f.start or blocked_by(got_f.status_text)[-1:] != [tail]:
        return refuse("the D did not land above %s as BLOCKED-%s - nothing was written" % (finder.id, tail))
    saved = plan.save_if([])
    return verdict(call, checks, [], warns, payload={"id": new_id, "above": finder.id, "status": final},
                   as_json=a.json, refused=not saved,
                   counts=[("flow", plan.flow.kind), ("flow_row", "written" if frow and saved else "none")])


def cmd_move(plan, a):
    b, anchor = plan.block(a.id), plan.block(a.after)
    if not b or not anchor:
        return verdict("move", 1, [no_block(plan, a.id) if not b else no_block(plan, a.after, "anchor block")],
                       as_json=a.json, refused=True)
    if b.id == anchor.id:
        return verdict("move", 1, ["cannot move %s after itself" % a.id], as_json=a.json, refused=True)
    body = b.body
    original = list(body)
    row = plan.flow.row_for(a.id)
    row_line = plan.lines[row[0]] if row else None
    warns, stop = [], b.end
    if b.trailer:
        # The trailer stays where it sat: the block goes from its heading to the trailer's first line.
        stop = next(j for j in range(b.last, b.end) if plan.lines[j].strip())
        warns.append("%s's trailer (%s) stays where it sat - the block moved without it"
                     % (a.id, trailer_note(b)))
    drop = set(range(b.start, stop)) | ({row[0]} if row else set())
    plan.lines = [l for i, l in enumerate(plan.lines) if i not in drop]
    plan.reparse()
    anchor = plan.block(a.after)
    if anchor.trailer:
        warns.append(above_trailer(a.id, anchor))
    plan.lines[anchor.last:anchor.last] = [""] + body
    if row_line is not None:
        plan.reparse()
        arow = plan.flow.row_for(a.after)
        if arow:
            plan.lines[arow[0] + 1:arow[0] + 1] = [row_line]
    plan.reparse()
    moved = plan.block(a.id)
    got = moved.body if moved else []
    if got != original:
        return verdict("move", 1, ["the block's bytes would change (%d -> %d lines)"
                                   % (len(original), len(got))], as_json=a.json, refused=True)
    saved = plan.save_if([])
    print("moved %s after %s (%d lines, byte-identical). Write the ordering note (E8)." %
          (a.id, a.after, len(original)))
    return verdict("move", 1, [], warns, payload={"id": a.id, "lines": len(original)}, as_json=a.json,
                   refused=not saved)


ARCHIVE_PART_RE = re.compile(r"^plan_archive_(\d+)\.md$")
ARCHIVE_PAST = 800            # a part past about this many lines is full: the next stub's WARN names the next part
STUB_BY_FIX = "pass --by <ID> or set PB_TASK=<ID> - the call: %s %s" % (PROG, CALLS["stub"])


def archive_parts(plan_path):
    """The archive parts beside the plan, newest first: `plan_archive_<n>.md` by its number, then
    `plan_archive.md` - part 1, and the index once a later part exists (§2.6)."""
    home = os.path.dirname(os.path.abspath(plan_path))
    parts = sorted(((int(m.group(1)), n) for n in os.listdir(home) for m in [ARCHIVE_PART_RE.match(n)] if m),
                   reverse=True)
    return [os.path.join(home, n) for _, n in parts] + [os.path.join(home, "plan_archive.md")]


def archive_for(plan_path, name):
    """The archive a `stub` writes to: a bare `--archive` name beside the plan, whatever the working folder; a
    name with a folder as given; none: the newest part beside the plan, else `plan_archive.md`."""
    if name:
        return name if os.path.dirname(name) else os.path.join(os.path.dirname(os.path.abspath(plan_path)), name)
    return archive_parts(plan_path)[0]


def next_part(archive):
    """The part after `archive`: `plan_archive.md` and `plan_archive_<n>.md` are parts 1 and n."""
    m = ARCHIVE_PART_RE.match(os.path.basename(archive))
    return "plan_archive_%d.md" % ((int(m.group(1)) if m else 1) + 1)


def is_stub(b):
    """A block already stubbed: a `- Full block:` field, or `· archived by` on its Status line (an old stub's
    heading state has neither and reads as the block it is)."""
    return bool(b.field("Full block")) or " · archived by " in b.status_line


def cmd_stub(plan, a):
    if not a.by:
        a.by = os.environ.get("PB_TASK", "").strip()
    if not a.by:
        print("stub: 0 lines moved - no signer; the archive and the plan are untouched")
        return verdict("stub", 1, ["a stub is signed: " + STUB_BY_FIX], as_json=a.json, refused=True)
    archive = archive_for(plan.path, a.archive)
    checks, fails, moved, picked = 0, [], 0, []
    # Phase 1 - resolve and check every id BEFORE a single byte moves: the archive is
    # append-only, so archiving id #1 and then failing on id #2 would leave a block in the
    # archive that the plan never stubbed, and a retry would double it.
    for bid in a.ids:
        b = plan.block(bid)
        checks += 1
        if not b:
            fails.append(no_block(plan, bid))
            continue
        if b.state not in STUBBABLE:
            fails.append("%s is %s - only %s may be stubbed" % (bid, b.state, "/".join(STUBBABLE)))
            continue
        if is_stub(b):
            fails.append("%s is already a stub - never stub a stub (its block is in the archive, `- Full block:`)" % bid)
            continue
        picked.append((bid, b.body))
    if fails:
        print("stub: 0 lines moved - a check failed; %s and the plan are untouched" % archive)
        return verdict("stub", checks, fails, payload={"archive": archive}, as_json=a.json, refused=True)
    # Phase 2 - one archive write for every block, then read it back whole and compare byte
    # for byte.  Any failure from here on puts the archive's prior bytes back, so a refusal
    # leaves both files as they were and a re-run never appends a block twice.
    if not os.path.exists(archive):
        write_text(archive, "# Archived plan blocks (full text; the plan keeps the stub)\n", plan.nl)
    before, nl = read_text(archive)
    after = before.rstrip("\n") + "\n\n" + "\n\n".join("\n".join(body) for _, body in picked) + "\n"
    write_text(archive, after, nl)
    back, _ = read_text(archive)
    if os.environ.get("PB_PLAN_TEST_READBACK_FAIL"):      # test seam: a read-back that differs
        back += "\n"
    moved = sum(len(body) for _, body in picked)
    if back != after:
        write_text(archive, before, nl)
        print("stub: 0 lines moved - the archive read back different; both files are untouched")
        return verdict("stub", checks, ["the archive %s did not read back byte for byte - its prior bytes "
                                        "are back, the plan is untouched" % archive],
                       payload={"archive": archive}, as_json=a.json, refused=True)
    # Phase 3 - the archive is known good; stub the plan.  The stub keeps the block's own
    # Status text - and so its own date - before the `archived by` clause (§3.3); a trailer stays
    # under the stub, where it sat, with its blanks.
    rel = os.path.relpath(os.path.abspath(archive), os.path.dirname(os.path.abspath(plan.path)))
    kept, warns = 0, []
    part_lines = len(after.splitlines())
    if part_lines > ARCHIVE_PAST:
        warns.append("%s holds %d lines, past ~%d: start %s (`stub --archive %s`) - it is then the newest part, "
                     "and this one stays as it is" % (os.path.basename(archive), part_lines, ARCHIVE_PAST,
                                                     next_part(archive), next_part(archive)))
    for bid, _ in picked:
        b = plan.block(bid)
        hs = b.field("Handoff")
        hline = plan.lines[hs[0]].split(":", 1)[1].strip() if hs else "(none recorded)"
        stub = [b.heading,
                "- Status: %s · archived by %s, %s" % (b.status_line.split(":", 1)[1].strip(), a.by, a.date),
                "- Handoff (one line): " + hline,
                "- Full block: %s § %s" % (rel, bid)]
        if b.trailer:
            kept += 1
            warns.append("%s's trailer (%s) stays in the plan under its stub, not archived" % (bid, trailer_note(b)))
        plan.lines[b.start:b.end] = stub + (plan.lines[b.last:b.end] if b.trailer else [""])
        plan.reparse()
    try:
        plan.save()
    except PlanWriteError as exc:
        write_text(archive, before, nl)
        return verdict("stub", checks, ["%s - the archive's prior bytes are back" % exc],
                       payload={"archive": archive}, as_json=a.json, refused=True)
    print("stub: %d lines moved, %d verified byte-for-byte -> %s" % (moved, moved, archive))
    return verdict("stub", checks, [], warns, payload={"archive": archive, "moved": moved, "verified": moved},
                   as_json=a.json, counts=[("stubbed", len(picked)), ("moved_lines", moved),
                                           ("verified_lines", moved), ("trailers_kept", kept)])


REG_KEY_RE = re.compile(r"^- (.+?):(?= |$)")
MARKUP = set('*`_[]{}<>|#"\\\t\n')


def register_key(line):
    """The WHOLE label of a `## Pipeline state` register line.

    The label runs to the first colon followed by a space or end of line, so `- D:T: builder
    ...` is the key `D:T` and not the key `D`.  Matched by bare prefix, `--set "D=1"` overwrote
    the `- D:T:` line and still printed `=== GO ===` (a fleet defect): of the register's
    failure modes this one DESTROYS DATA, so it is matched exactly and, where a key is
    ambiguous against an existing label, refused rather than rewritten.
    """
    m = REG_KEY_RE.match(line)
    return m.group(1).strip() if m else None


def key_error(key, val):
    """Why `<key>=<val>` cannot land as one register row, else None - judged before any line
    moves.  A key is a LABEL: non-empty, at most 64 characters, starting with a letter or a
    digit, free of markup, carrying no `: `, parentheses balanced; its value stays on one line.
    Such a key reads back through `register_key` as itself, so the row lands where it was meant
    to.  Without the predicate an `=` inside a value makes a key out of the prose before it, and
    the register grows a second copy of a live row."""
    if not key:
        return "is empty"
    if len(key) > 64:
        return "is %d characters (> 64)" % len(key)
    if not key[0].isalnum():
        return "starts with neither a letter nor a digit"
    bad = "".join(sorted(set(key) & MARKUP))
    if bad:
        return "carries markup %r" % bad
    if ": " in key or key.endswith(":"):
        return "carries `: `"
    depth = 0
    for ch in key:
        depth += (ch == "(") - (ch == ")")
        if depth < 0:
            return "has an unbalanced `)`"
    if depth:
        return "has an unbalanced `(`"
    if "\n" in val or "\r" in val:
        return "has a value that carries a line break"
    return None


RULE_RE = re.compile(r"^ {0,3}([-*_])(?:[ \t]*\1){2,}[ \t]*$")     # a markdown rule: `---`, `***`, `___`


def edit_register(plan, pairs):
    """Rewrites register rows in memory: (checks, fails, warns, counts)."""
    span = plan.section("## Pipeline state")
    if not span:
        return 1, ["no `## Pipeline state` section"], [], []
    lo, hi = span
    checks, fails, warns, replaced, appended = 0, [], [], 0, 0
    for pair in pairs:
        checks += 1
        if "=" not in pair:
            fails.append("'%s' is not <Key>=<value> - the call: %s %s" % (pair, PROG, CALLS["register"]))
            continue
        key, val = pair.split("=", 1)
        key = key.strip()
        why = key_error(key, val)
        if why:
            fails.append("--set '%s': the key %r %s - no line was rewritten" % (pair, key, why))
    if fails:
        return checks, fails, [], []
    for pair in pairs:
        key, val = pair.split("=", 1)
        key = key.strip()
        want = "- %s:" % key
        hit = next((i for i in range(lo, hi) if register_key(plan.lines[i]) == key), None)
        if hit is None:
            # The bare-prefix match this replaces would have silently rewritten one of these.
            # Refuse the whole call instead: an ambiguous key is a typo, and the register line
            # it would have eaten is unrecoverable.
            near = [register_key(plan.lines[i]) or plan.lines[i].strip()
                    for i in range(lo, hi) if plan.lines[i].startswith(want)]
            if near:
                fails.append("--set key '%s' is ambiguous against the existing register line"
                             " `- %s:` - no line was rewritten; pass its whole label" % (key, near[0]))
                continue
            end = hi
            while end > lo and not plan.lines[end - 1].strip():
                end -= 1
            # A rule closing the section is not a register row: the new row goes above it, after
            # the last row (L-26).
            if end - 1 > lo and RULE_RE.match(plan.lines[end - 1]):
                end -= 1
                while end > lo and not plan.lines[end - 1].strip():
                    end -= 1
            plan.lines[end:end] = ["%s %s" % (want, val.strip())]
            hi += 1
            appended += 1
            warns.append("appended a new register row `- %s:` - there was no such key" % key)
        else:
            end = hit + 1                  # L-20: the row's indented continuation lines are the row's
            while end < hi and plan.lines[end].strip() and plan.lines[end][:1] in " \t":
                end += 1
            plan.lines[hit:end] = ["%s %s" % (want, val.strip())]
            hi -= end - hit - 1
            replaced += 1
    plan.reparse()
    return checks, fails, warns, [("set", len(pairs)), ("replaced", replaced), ("appended", appended)]


def cmd_register(plan, a):
    checks, fails, warns, counts = edit_register(plan, a.set)
    saved = plan.save_if(fails)
    return verdict("register", checks, fails, warns, as_json=a.json, refused=not saved, counts=counts)


# ------------------------------------------------------------------------ the reads
def track_manifest(plan_path, tools):
    """OPT-F (PLAYBOOK §13): a shared toolkit keeps each track's manifest at `<tools>/tracks/<track>/verify.json`,
    `<track>` being the folder that holds the plan's `milestones/`. -> the path, or None when the plan sits
    elsewhere or the file is not there."""
    mdir = os.path.dirname(os.path.abspath(plan_path))
    if os.path.basename(os.path.dirname(mdir)) != "milestones":
        return None
    track = os.path.basename(os.path.dirname(os.path.dirname(mdir)))
    path = os.path.join(tools, "tracks", track, "verify.json")
    return path if track and os.path.isfile(path) else None


def fit_roots(plan_path, manifest):
    """The folders above the plan from which the manifest's `logs_dir` names the plan's own `logs/` folder - the
    root `verify.py start` must run with, for the start to land where the claims read it. One at most, but
    every fit is returned."""
    try:
        with open(manifest, encoding="utf-8") as fh:
            logs_dir = json.load(fh).get("logs_dir", "logs")
    except (OSError, ValueError, AttributeError):
        return []
    if not isinstance(logs_dir, str) or not logs_dir:
        return []
    mdir = os.path.dirname(os.path.abspath(plan_path))
    want, found, d = os.path.realpath(os.path.join(mdir, "logs")), [], mdir
    while True:
        if os.path.realpath(os.path.join(d, logs_dir)) == want:
            found.append(d)
        up = os.path.dirname(d)
        if up == d:
            return found
        d = up


def baseline_line(plan_path, task, tools_dir=None, logs_root=None):
    """The task's own start (annex §A.2): `verify.py start --task <ID>` records the tree as the task found it,
    and this is its one `baseline: <ID>, <n> files, <ts>` line - or `baseline: not recorded - <why>`. Show's
    verdict never depends on it. The manifest is the one beside verify.py, run from the project root; else
    the track's (OPT-F), with the root its `logs_dir` fits to the plan's own `logs/`. A plan outside the
    project the tools sit in (a fixture, another checkout) records nothing: the start would write into a tree
    that is not the plan's. `logs_root` (M1-D41, X-4): a scratch copy's call - the start goes to that checkout's
    `<logs_dir>` (`verify.py start --logs-root`), the main checkout's, never the copy's."""
    return start_record(plan_path, task, tools_dir, logs_root)[0]


def start_record(plan_path, task, tools_dir=None, logs_root=None):
    """`baseline_line`'s run, and where it landed: (the line, the record's path or None, True when this call
    wrote the start - `verify.py start` printed `written`, not `kept`)."""
    tools = os.path.abspath(tools_dir or os.path.dirname(os.path.abspath(__file__)))
    root = os.path.dirname(os.path.dirname(tools))
    verify, manifest = os.path.join(tools, "verify.py"), os.path.join(tools, "verify.json")
    args, why = ["--root", root], None
    if not os.path.isfile(verify):
        why = "no verify.py beside plan.py"
    elif os.path.isfile(manifest):
        if os.path.commonpath([root, os.path.abspath(plan_path)]) != root:
            why = "the plan sits outside %s, the project the tools sit in" % os.path.basename(root)
    else:
        track = track_manifest(plan_path, tools)
        if track is None:
            why = "no verify.json beside verify.py, and none under tracks/ for this plan's track"
        else:
            fits, name = fit_roots(plan_path, track), os.path.basename(os.path.dirname(track))
            if len(fits) != 1:
                why = ("no folder above the plan makes %s's `logs_dir` the plan's own logs/" % name if not fits
                       else "%d folders above the plan fit %s's `logs_dir`" % (len(fits), name))
            else:
                root, args, manifest = fits[0], ["--manifest", track, "--root", fits[0]], track
    if why is None and logs_root is not None and not os.path.isdir(logs_root):
        why = "--logs-root names no folder: %s" % logs_root
    if why is None:
        if logs_root is not None:
            args = args + ["--logs-root", os.path.abspath(logs_root)]
        try:
            run = subprocess.run([sys.executable, verify, "start", "--task", task] + args, cwd=root,
                                 capture_output=True, timeout=120)
            out = run.stdout.decode("utf-8", "replace").splitlines()
            line = next((x for x in out if x.startswith("baseline: ")), None)
            if run.returncode == 0 and line:
                written = any(x.startswith("start: ") and " · written" in x for x in out)
                return line, record_path(logs_root or root, manifest, task), written
            reason = next((x for x in reversed(out) if x.startswith("=== NO-GO")), "exit %d" % run.returncode)
            why = "verify.py start: " + reason.strip("= ")
        except (OSError, subprocess.SubprocessError) as exc:
            why = "verify.py start: %s" % exc
    return "baseline: not recorded - " + why, None, False


# §4 Rule 1's trial (v12): the start read's own counts line, kept in the task's baseline record beside
# `verify.py start`'s fields, so the next bump's keep test reads every task's `show:` line, not the six a
# terminal kept.  One `show` key, written by the first `show` that finds none - the launch's when the same
# call wrote the start - and never rewritten.  A record with no such key (any start written before) is read
# as before: `read_show` answers None, never a refusal, and `verify.py` reads a record by `task` and `files`.
SHOW_KEY = "show"


def now_stamp():
    return datetime.datetime.now().astimezone().isoformat(timespec="seconds")


def record_path(root, manifest, task):
    """<root>/<the manifest's logs_dir>/.baseline/<task>.json - where `verify.py start` writes - or None."""
    try:
        with open(manifest, encoding="utf-8") as fh:
            man = json.load(fh)
    except (OSError, ValueError):
        return None
    logs = man.get("logs_dir", "logs") if isinstance(man, dict) else None
    return os.path.join(root, logs, ".baseline", task + ".json") if isinstance(logs, str) and logs else None


def read_record(path, task):
    """The baseline record at `path` as `verify.py` reads one (a dict with `files` and its `task`), or None."""
    try:
        with open(path, encoding="utf-8") as fh:
            rec = json.load(fh)
    except (OSError, ValueError, TypeError):
        return None
    return rec if isinstance(rec, dict) and isinstance(rec.get("files"), dict) and rec.get("task") == task else None


def read_show(path, task):
    """The `show` entry a record holds - {"line", "fields", "ts", "with_start"} - or None: no record, or a
    record written before the field existed, read as before."""
    rec = read_record(path, task) if path else None
    got = rec.get(SHOW_KEY) if rec else None
    return got if isinstance(got, dict) and isinstance(got.get("line"), str) else None


def store_show(path, task, line, fields, with_start):
    """Writes the `show` entry into the task's record once: 'stored', 'kept' (one is there) or 'not stored -
    <why>'. The record's other keys are left byte for byte as `verify.py` wrote them, the write atomic."""
    rec = read_record(path, task) if path else None
    if rec is None:
        return "not stored - no baseline record of %s" % task
    if read_show(path, task) is not None:
        return "kept"
    rec[SHOW_KEY] = {"line": line, "fields": fields, "ts": now_stamp(), "with_start": bool(with_start)}
    tmp = path + ".tmp"
    try:
        with open(tmp, "w", encoding="utf-8") as fh:
            fh.write(json.dumps(rec, ensure_ascii=False))
        os.replace(tmp, path)
    except OSError as exc:
        return "not stored - %s" % exc
    return "stored"


def cmd_show(plan, a):
    """The block's start read (§4 Rule 1): the header without its Flow table, then the block, then the baseline
    line - `verify.py start` run for the task (annex §A.2); the verdict is the read's alone."""
    b = plan.block(a.id)
    if not b:
        return verdict("show", 1, [no_block(plan, a.id)], as_json=a.json)
    head = plan.lines[:plan.header_end]
    span = plan.section("## Flow")
    left_out = 0
    if span:
        left_out = span[1] - span[0]
        head = head[:span[0]] + head[span[1]:]
    while head and not head[-1].strip():
        head.pop()
    body = list(b.lines)
    while body and not body[-1].strip():
        body.pop()
    text = "\n".join(head + [""] + body)
    base, rec, written = start_record(plan.path, b.id, logs_root=getattr(a, "logs_root", None))
    counts = [("header", len(head)), ("flow_left_out", left_out), ("block", len(body)), ("total", len(head) + 1 + len(body))]
    fields = dict([("checks", 2), ("failed", 0), ("warnings", 0)] + counts)
    stored = store_show(rec, b.id, counts_line("show", 2, 0, 0, counts), fields, written) if rec else "not stored - " + base
    if not a.json:
        print(text)
        print()
        print(base)
    return verdict("show", 2, [], payload={"id": b.id, "text": text, "baseline": base, "stored": stored}
                   if a.json else {"id": b.id}, as_json=a.json, counts=counts)


BUDGET_DEFAULTS = (600, 60)
PLAN_MARK = 4000          # §2.4: a plan past this many lines closes its milestone at the next gate


def plan_size(plan):
    """The plan's line count as `wc -l` reads it (the split's empty last element is no line)."""
    return len(plan.lines) - (1 if plan.lines and plan.lines[-1] == "" else 0)
BUDGET_RE = re.compile(r"Header budget:\**\s*(\d+)(?:\s*\**\s*/\s*(\d+))?")


def budgets(plan, a):
    """Each budget from its flag, else the Rules' `Header budget: <h> / <p>` line (bold read, the pipeline
    figure optional, a line inside a fence skipped, the first one wins), else §A.1's 600 / 60.  Sets
    a.budget_header and a.budget_pipeline; returns where each came from, printed on the counts line:
    `flag`, `Rules` or `default`, or `<header's>/<pipeline's>` when the two differ (§A.1)."""
    span, got = plan.section("## Rules"), None
    for i in range(*span) if span else ():
        m = None if plan.mask[i] else BUDGET_RE.search(plan.lines[i])
        if m:
            got = m.groups()
            break
    src = []
    for k, attr in enumerate(("budget_header", "budget_pipeline")):
        ruled = got[k] if got else None
        src.append("flag" if getattr(a, attr) is not None else "Rules" if ruled else "default")
        if getattr(a, attr) is None:
            setattr(a, attr, int(ruled) if ruled else BUDGET_DEFAULTS[k])
    return src[0] if src[0] == src[1] else "/".join(src)


def cmd_header(plan, a):
    src = budgets(plan, a)
    rows, total = [], plan.header_end
    for name in HEADER_SECTIONS:
        span = plan.section(name)
        rows.append((name, (span[1] - span[0]) if span else 0))
    pipeline = dict(rows)["## Pipeline state"]
    if not a.json:
        for name, n in rows:
            print("%-20s %4d lines%s" % (name, n, "" if n else "   (absent)"))
        print("header total       %5d / %d lines" % (total, a.budget_header))
        print("pipeline state     %5d / %d lines" % (pipeline, a.budget_pipeline))
    fails = []
    if total > a.budget_header:
        fails.append("header %d > budget %d" % (total, a.budget_header))
    if pipeline > a.budget_pipeline:
        fails.append("Pipeline state %d > budget %d" % (pipeline, a.budget_pipeline))
    if any(n == 0 for _, n in rows):
        fails.append("missing header section(s): %s" % ", ".join(n for n, c in rows if c == 0))
    return verdict("header", len(rows) + 2, fails, payload={"header": total, "pipeline": pipeline},
                   as_json=a.json, counts=[("header", "%d/%d" % (total, a.budget_header)),
                                           ("pipeline", "%d/%d" % (pipeline, a.budget_pipeline)), ("budgets", src),
                                           ("plan", "%d/%d" % (plan_size(plan), PLAN_MARK))])


def phase_of(lines, idx):
    for i in range(idx, -1, -1):
        if re.match(r"^#{1,2} (Phase\b|P\d)", lines[i]):
            return lines[i].lstrip("# ").split("—")[0].split("-")[0].strip()
    return "(no phase)"


SECTION_RE = re.compile(r"§|:\d|#L\d|\b(?:lines?|rows?|sections?|part|cell|heading|head|tail|range)\b", re.I)
PATH_RE = re.compile(r"[\w./-]*\w\.[A-Za-z]{1,5}(?![\w/])")
# A `Deliver:` map is `→ Verify <steps>` or `→ none — <why>`, read outside code spans (§3.2); the lint warns on an
# item with neither, and never fails a plan for it (DEC-12).
VERIFY_MAP_RE = re.compile(r"→\s*Verify\s+(\d+(?:(?:\s*,\s*(?:and\s+)?|\s+and\s+|\s*&\s*|\s*[–-]\s*)\d+)*)")
NONE_MAP_RE = re.compile(r"→\s*none\s+[—–-]")
STEP_RE = re.compile(r"^[ \t]*(?:- Verify:[ \t]*)?(\d+)[.)][ \t]")


def file_lines(plan, tok, cache):
    """Lines in the file a `Read:` token names, looked up from the working folder and from the
    plan's folder upwards; None when no such file exists."""
    if tok in cache:
        return cache[tok]
    bases, d = [os.getcwd()], os.path.dirname(os.path.abspath(plan.path))
    for _ in range(5):
        bases.append(d)
        d = os.path.dirname(d)
    n = None
    for base in bases:
        p = os.path.join(base, tok)
        if os.path.isfile(p):
            with open(p, "rb") as fh:
                n = sum(1 for _ in fh)
            break
    cache[tok] = n
    return n


def whole_reads(plan, b, cache):
    """[(path, lines)] a block's `Read:` names whole although it runs over READ_CAP (§11)."""
    text = b.field_text("Read")
    out = []
    for item in re.split(r"\s\+\s", text or ""):
        if SECTION_RE.search(item):
            continue
        for tok in PATH_RE.findall(item.replace("`", " ")):
            n = file_lines(plan, tok, cache)
            if n and n > READ_CAP and (tok, n) not in out:
                out.append((tok, n))
    return out


def code_spans(t):
    """[(start, end)] of the inline code spans in `t`: a run of n backticks opens one and the next run
    of exactly n closes it; a run with no closer is text (CommonMark), so it guards nothing."""
    runs, out, k = [m.span() for m in re.finditer(r"`+", t)], [], 0
    while k < len(runs):
        n = runs[k][1] - runs[k][0]
        j = next((j for j in range(k + 1, len(runs)) if runs[j][1] - runs[j][0] == n), None)
        if j is None:
            k += 1
        else:
            out.append((runs[k][0], runs[j][1]))
            k = j + 1
    return out


def deliver_items(text):
    """A `Deliver:` field's items: split at `; ` and ` · ` outside code spans, so a contract literal
    quoted in backticks (`a · b`) stays one item; bullets and line breaks split nothing."""
    t = " ".join(text.split())
    spans, out, last = code_spans(t), [], 0
    for m in re.finditer(r"\s·\s|;\s", t):
        if not any(s <= m.start() < e for s, e in spans):
            out.append(t[last:m.start()])
            last = m.end()
    return [x.strip() for x in out + [t[last:]] if x.strip()]


def verify_steps(b):
    """The numbers of a block's `Verify:` steps: its numbered items outside a fence, one written on
    its fence's opening line (`  1. ```) included; a Verify with no numbered item is one step."""
    span, steps = b.field("Verify"), set()
    for i in range(*span) if span else ():
        m = STEP_RE.match(b._lines[i])
        if m and (not b._mask[i] or OPEN_RE.match(b._lines[i])):
            steps.add(int(m.group(1)))
    return steps or {1}


def map_steps(listed):
    """The steps a map's list names: `1, 2` and `1 and 3` each one, a range `1–3` every step in it."""
    out, prev, rng = set(), None, False
    for tok in re.findall(r"\d+|[–-]", listed):
        if not tok.isdigit():
            rng = True
            continue
        n = int(tok)
        out.update(range(min(prev, n), max(prev, n) + 1) if rng and prev is not None else (n,))
        prev, rng = n, False
    return out


def item_mapped(item, steps):
    """An item is mapped by `→ Verify <n>` whose every step the block has, or by `→ none — <why>`,
    each outside code spans: a bare arrow states a result, and `→ Verify 9` on a two-step block
    names no step (§3.2)."""
    kept, last = [], 0
    for s, e in code_spans(item):
        kept.append(item[last:s])
        last = e
    t = " ".join(kept + [item[last:]])
    named = [map_steps(m.group(1)) for m in VERIFY_MAP_RE.finditer(t)]
    if any(not ns <= steps for ns in named):
        return False
    return bool(named) or NONE_MAP_RE.search(t) is not None


def unmapped_deliver(b):
    """The `Deliver:` items no Verify step names (§3.2): each item needs a map of its own,
    `→ Verify <n>` or `→ none — <why>` (item_mapped); a Verify that is `none` asks for none."""
    dtext, vtext = b.field_text("Deliver"), b.field_text("Verify")
    if dtext is None or vtext is None or re.match(r"\s*\"?none\b", vtext, re.I):
        return []
    steps = verify_steps(b)
    return [item for item in deliver_items(dtext) if not item_mapped(item, steps)]


def repeated_lines(plan, blocks):
    """{line: [ids]} for a line of REPEAT_MIN or more characters held by three or more of
    `blocks` (§11: a shape repeated in three blocks is stated once, in Rules)."""
    seen = {}
    for b in blocks:
        mine = set()
        for i in range(b.start + 1, b.last):
            t = " ".join(plan.lines[i].split())
            if plan.mask[i] or len(t) < REPEAT_MIN or t.startswith(("- Status:", "- Handoff:")):
                continue
            mine.add(t)
        for t in mine:
            seen.setdefault(t, []).append(b.id)
    return {t: ids for t, ids in seen.items() if len(ids) >= 3}


def kinds_kept(plan):
    """{id: type} from the plan's Repo facts: `Kind kept: <id> = <TYPE> (<the kind its plan gave
    it>)`, one line per pre-v12 id whose plan gave it another kind than its letters say (§0).  Read
    there only - the same words anywhere else keep nothing."""
    span, out = plan.section("## Repo facts"), {}
    for i in range(*span) if span else ():
        if not plan.mask[i]:
            for m in KIND_KEPT_RE.finditer(plan.lines[i]):
                out[m.group(1)] = m.group(2)
    return out


FLOW_WORDS = {"prose": "prose, no table", "phase-table": "a phase table", "none": "absent (no `## Flow`)"}


def cmd_lint(plan, a):
    src = budgets(plan, a)
    fails, warns, checks = [], [], 0
    L = plan.lines
    fence_counts = {}
    # v12's rules bind the blocks still to run.  A finished block (DONE, N/A, as block_state reads
    # it) that one of them would refuse is history: named on the HISTORY line, never a failure.  A
    # block whose state reads as nothing is held to the rules - it may be open.
    history, states, kept = {}, {}, kinds_kept(plan)
    ladder, unrated = plan.ladder, []
    checks += 1
    if ladder:
        checks += 1
        fails.extend(ladder.errors)
    if not plan.blocks:
        fails.append("no task blocks in %s - nothing to lint" % plan.path)
    seen = {}
    for b in plan.blocks:
        checks += 1
        if b.id in seen:
            fails.append("duplicate id %s (lines %d and %d)" % (b.id, seen[b.id] + 1, b.start + 1))
        seen[b.id] = b.start
        state = states[b.id] = block_state(b)
        bad = []
        if not b.status_line.startswith("- Status:"):
            bad.append("%s: first line is not `- Status:` (line %d)" % (b.id, b.start + 2))
        else:
            why = status_error(b.status_text)
            if why:
                bad.append("%s: %s (line %d)" % (b.id, why, b.status_index() + 1))
        if b.start > 0 and L[b.start - 1].strip():
            bad.append("%s: heading not preceded by a blank line (line %d)" % (b.id, b.start + 1))
        # R40 / §5 E1: a block that waits on a D stands below it, so the first block not DONE is the next to run.
        for dt in blocked_by(b.status_text) if state == "BLOCKED" else ():
            d = blocker_block(plan, b, dt)
            if d and d.start > b.start:
                up = next((x.id for x in reversed(plan.blocks) if x.start < b.start), "<the block before it>")
                bad.append("%s: BLOCKED-%s but %s stands below it (line %d) - a D that blocks is filed above its "
                           "finder (R40): %s %s move %s --after %s" % (b.id, dt, d.id, d.start + 1, PROG,
                                                                       "--plan " + plan.path, d.id, up))
        tag, typed = TAG_RE.search(b.heading), id_type(b.id)
        allowed = (kept[b.id],) if b.id in kept else typed[0] if typed is not None else None
        if tag and allowed is not None:
            new = [w for w in re.findall(r"[A-Z]+", tag.group(1)) if w in TYPES]
            if new and new[0] not in allowed and b.id in kept:
                bad.append("%s: typed **%s**, but its Repo facts keep it %s (`Kind kept: %s = %s`)"
                           % (b.id, tag.group(1), kept[b.id], b.id, kept[b.id]))
            elif new and new[0] not in allowed:
                bad.append("%s: typed **%s**, but its id makes it %s (PLAYBOOK §0; BUILDER, JUDGE and HUMAN "
                           "are read as aliases; a pre-v12 id keeps another kind only by a `Kind kept: %s = "
                           "<TYPE> (...)` line in Repo facts)" % (b.id, tag.group(1), " or ".join(allowed)
                                                                  or "no type (LEAD answers)", b.id))
        # §3.2: once the header carries a ladder, every block still to run carries a rung of it; a
        # finished block is history and never rated after the fact - not counted either.
        if state not in FINISHED and rated(b.id):
            if ladder:
                checks += 1
                why = rating_error(b.id, b.heading, ladder)
                if why:
                    bad.append(why)
            elif heading_rating(b.heading)[0] is None:
                unrated.append(b.id)
        hs = b.field("Handoff")
        if hs and (hs[1] - hs[0]) > 8:
            warns.append("%s: handoff is %d lines (max 8)" % (b.id, hs[1] - hs[0]))
        vs = b.field("Verify")
        if vs:
            # Per command fence: the text after its close, up to the next fence or the field's
            # end, carries its own `Pass:` and `Fail:` - one pair above or inside a fence never
            # covers it (§3.2).
            inner = [(o, e) for o, e in plan.spans if vs[0] <= o < vs[1]]
            if inner:
                fence_counts[b.id] = len(inner)
            for k, (o, e) in enumerate(inner):
                stop = inner[k + 1][0] if k + 1 < len(inner) else vs[1]
                tail = "\n".join(L[e:stop])
                checks += 1
                missing = [w for w, rx in (("Pass:", PASS_RE), ("Fail:", FAIL_RE)) if not rx.search(tail)]
                if missing:
                    bad.append("%s: the `Verify:` fence at line %d has no %s line of its own"
                               % (b.id, o + 1, "/".join(missing)))
        if bad and state in FINISHED:
            history[b.id] = state
        else:
            fails.extend(bad)
    # The Flow: a per-task table is checked row by row; prose, a phase table or no Flow is history
    # (Flow.kind).  In a per-task table a gate or phase row an old plan keeps names no block: history.
    flow, gates = plan.flow, []
    flow_ids = flow.ids()
    checks += 1
    fseen = set()
    rows = dict(flow.rows)
    for idx, fid in flow_ids if flow.kind == "per-task" else ():
        if not ID_START_RE.match(fid):
            gates.append(fid or "(empty)")
            continue
        if fid in fseen:
            fails.append("duplicate Flow row for %s (line %d)" % (fid, idx + 1))
        fseen.add(fid)
        b = plan.block(fid)
        if not b:
            fails.append("Flow row %s (line %d) has no block" % (fid, idx + 1))
            continue
        checks += 1
        cs = rows[idx]
        cell = clean(cs[flow.status_col()]) if len(cs) > flow.status_col() else ""
        off = None
        if state_of(cell) != states[fid]:
            off = "Flow row %s says %r, block says %r" % (fid, state_of(cell), states[fid])
        else:
            d1, d2 = DATE_RE.search(cell), DATE_RE.search(b.status_line)
            if d1 and d2 and d1.group(0) != d2.group(0):
                off = "Flow row %s date %s disagrees with block date %s" % (fid, d1.group(0), d2.group(0))
        if off and states[fid] in FINISHED:
            history.setdefault(fid, states[fid])
        elif off:
            fails.append(off)
    for b in plan.blocks if flow.kind == "per-task" else ():
        if b.id in fseen:
            continue
        if states[b.id] in FINISHED:
            history.setdefault(b.id, states[b.id])
        else:
            fails.append("block %s has no Flow row" % b.id)
    notes = []
    if history:
        notes.append("%d finished block(s) a v12 check would refuse, read as history, never a failure: %s%s"
                     % (len(history), " · ".join(list(history)[:6]), " ..." if len(history) > 6 else ""))
    if flow.kind != "per-task":
        notes.append("the Flow is %s - no block needs a row, `append` writes none" % FLOW_WORDS[flow.kind])
    if gates:
        names = sorted(set(gates))
        notes.append("%d Flow row(s) name no block - gate or phase rows: %s%s"
                     % (len(gates), " · ".join(names[:4]), " ..." if len(names) > 4 else ""))
    rr = refresh_history(plan)
    if rr:
        notes.append("the Rules' `%s` - v12's rating-refresh count, read as history: no pass fires on a count "
                     "of carried flags (§0)" % rr)
    for lo, hi in plan.spans:
        checks += 1
        for i in range(lo, hi):
            if RUNTAG_RE.search(L[i]):
                fails.append("run tag inside a fenced block (line %d) - the tag goes on the line above" % (i + 1))
    # Only a TODO `TC<n>` (a compaction) discharges a budget: a bare `TC` is the contract.
    tc_todo = any(re.match(r"TC\d", id_tail(b.id)) and states[b.id] == "TODO" for b in plan.blocks)
    span = plan.section("## Pipeline state")
    pipeline = (span[1] - span[0]) if span else 0
    checks += 2
    # §2.3, §11 (v12.2): a TC<n> fires only past a budget by more than the margin, 100 lines by
    # default; `header` still measures against the budget itself, the compaction's target.
    if plan.header_end > a.budget_header + a.tc_margin and not tc_todo:
        fails.append("header %d > %d + %d and no TODO TC<n> block"
                     % (plan.header_end, a.budget_header, a.tc_margin))
    if pipeline > a.budget_pipeline + a.tc_margin and not tc_todo:
        fails.append("Pipeline state %d > %d + %d and no TODO TC<n> block"
                     % (pipeline, a.budget_pipeline, a.tc_margin))
    root = os.path.dirname(plan.path) or "."
    for d in DIRS:
        checks += 1
        home = os.path.join(root, d)
        if os.path.exists(home) and not os.path.isdir(home):
            fails.append("%s exists but is not a directory" % home)
        elif not os.path.isdir(home):
            fails.append("missing %s/ beside the plan - git carries no empty folder: create it with a"
                         " 0-byte .gitkeep inside" % home)
    cur = next((phase_of(L, b.start) for b in plan.blocks if states[b.id] in ("TODO", "IN PROGRESS")), None)
    for b in plan.blocks:           # longer than a stub (5 lines at most), its trailer not counted
        if states[b.id] == "DONE" and cur and phase_of(L, b.start) != cur and (b.last - b.start) > 5 \
                and not is_stub(b):
            warns.append("%s: DONE outside the current phase and %d lines long - stub it (§2.6)"
                         % (b.id, b.last - b.start))
    # The authoring warnings read the open blocks only: a closed block is not rewritten.
    live, cache = [b for b in plan.blocks if states[b.id] in OPEN_STATES], {}
    for b in live:
        for tok, n in whole_reads(plan, b, cache):
            warns.append("%s: `Read:` names %s whole (%d lines > %d) - name a section or a line range"
                         % (b.id, tok, n, READ_CAP))
    for t, ids in sorted(repeated_lines(plan, live).items(), key=lambda kv: -len(kv[1])):
        warns.append("a line in %d blocks (%s%s): '%s' - state it once in Rules and cite it"
                     % (len(ids), " · ".join(ids[:4]), " ..." if len(ids) > 4 else "",
                        t if len(t) <= 72 else t[:72] + "..."))
    unmapped = [(b.id, n) for b in live for n in [len(unmapped_deliver(b))] if n]
    if unmapped:
        warns.append("`Deliver:` items no Verify step names (write `→ Verify <n>`, a step the block has, or "
                     "`→ none — <why>`): %s" % " · ".join("%s %d" % kv for kv in unmapped))
    if unrated:
        # No ladder yet (every plan before its v12.1 adoption): counted, never red, so a project's
        # agents keep filing blocks between the bump and the adoption that rates them (§3.2).
        warns.append("%d open block(s) carry no rating - no `Models:` ladder in the header yet, so nothing is "
                     "red; the plan's v12.1 adoption writes the ladder and rates them (§3.2): %s%s"
                     % (len(unrated), " · ".join(unrated[:6]), " ..." if len(unrated) > 6 else ""))
    checks += 1
    if plan_size(plan) > PLAN_MARK:         # §2.4: a warning, never a failure - the rule closes a milestone at a gate
        warns.append("plan %d lines > %d (§2.4): a plan past the mark closes at its next gate - its open blocks "
                     "move to the next milestone's first phase" % (plan_size(plan), PLAN_MARK))
    nfences = sum(fence_counts.values())
    return verdict("lint", checks, fails, warns,
                   payload={"blocks": len(plan.blocks), "flow_rows": len(flow_ids),
                            "verify_blocks": len(fence_counts), "verify_fences": nfences,
                            "fences_by_block": fence_counts, "history": list(history), "flow": flow.kind,
                            "gate_rows": gates, "ladder": [r[0] for r in ladder.rungs] if ladder else None,
                            "unrated": unrated},
                   as_json=a.json, history=" · ".join(notes),
                   counts=[("blocks", len(plan.blocks)), ("flow_rows", len(flow_ids)),
                           ("verify_fences", nfences), ("history", len(history)), ("flow", flow.kind),
                           ("header", "%d/%d" % (plan.header_end, a.budget_header)),
                           ("pipeline", "%d/%d" % (pipeline, a.budget_pipeline)), ("budgets", src),
                           ("plan", "%d/%d" % (plan_size(plan), PLAN_MARK)),
                           ("ladder", "%d rungs" % len(ladder.rungs) if ladder else "none")])


# ------------------------------------------------------------------------ selftest
FIXTURE = """# M12.1 - Implementation plan (fixture)

Intro line.

## Flow
| Status | Task | Goal | Order | Stance |
|---|---|---|---|---|
| DONE (2026-01-02) | M12.1-TP | Red-team the plan | FIRST | JUDGE |
| DONE (2026-01-02) | M12.1-T1 | Open the widget | AFTER TP | BUILDER |
| TODO | M12.1-T2a | Extend the widget | AFTER T1 | BUILD |
| TODO | M12.1-T2b | Extend the widget, part two | AFTER T2a | BUILDER |
| TODO | M12.1-D1 | Debug the widget seam | AFTER T2a | BUILD |

## Rules
Header budget: 600 / 60.

## Superseded / retired
- none.

## Repo facts
- One widget, one seam.

## Pipeline state
- Next task: M12.1-T2a
- Counters: T=2 · D=1 · V=0 · TC=0
- D:T: builder - milestone 0/0 - gates 0 - DBG 0
- Loop count: not measured

# Phase 0 - gates

## M12.1-TP · Red-team the plan · **JUDGE** · (FIRST)
- Status: DONE (2026-01-02)
- Handoff: DONE - nothing to report.

# Phase A - build

## M12.1-T1 · Open the widget · **BUILDER** · (AFTER M12.1-TP)
- Status: DONE (2026-01-02)
- Deliver: widget.py
- Verify: `python3 widget.py --selftest` - Pass: GO · Fail: otherwise.
- Handoff: DONE - widget.py exists.

## M12.1-T2a · Extend the widget · **BUILD** · (AFTER M12.1-T1)
- Status: TODO
- Deliver: widget.py grows a seam
- Handoff: <placeholder>

## M12.1-T2b · Extend the widget, part two · **BUILDER** · (AFTER M12.1-T2a)
- Status: TODO
- Deliver: `widget.py` grows its second half → Verify 1, 2
- Verify:
  1. the check
     [NOT RUN - for you]
     ```
     python3 widget.py --check
     ```
     Pass: GO, 0 failed.
     Fail: NO-GO.
  2. the seam
     [NOT RUN - for you]
     ```
     python3 widget.py --seam
     ```
     Pass: the seam prints OK.
     Fail: anything else.
- Handoff: <placeholder>

## M12.1-D1 · Debug the widget seam · **BUILD** · (raised by M12.1-TP)
- Status: TODO
- Created by: M12.1-TP
- Deliver: the fix in `widget.py` → Verify 1
- Verify:
  [NOT RUN - for you]
  1. ```
     python3 widget.py --fixed
     ```
     Pass: GO.
     Fail: NO-GO.
- Handoff: <placeholder>
"""

NEWBLOCK = """## M12.1-D2 · Debug the second seam · (raised by M12.1-T1)
- Status: TODO
- Deliver: the second fix
- Handoff: <placeholder>
"""


def run(argv):
    """One call into main(), its output captured: (exit code, printed text)."""
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        rc = main(argv)
    return rc, buf.getvalue()


def cmd_selftest(_plan, a):
    root = tempfile.mkdtemp(prefix="pbplan_selftest_")
    checks, fails, plants = 0, [], 0
    kept_env = {k: os.environ.pop(k) for k in list(os.environ) if k.startswith("PB_PLAN_TEST_")}
    fast = {"PB_PLAN_TEST_BACKOFF": "0.001"}       # the retry arms wait 1 ms, not 50, per attempt

    def check(label, ok, out=""):
        nonlocal checks
        checks += 1
        if not ok:
            tail = " | ".join(l for l in out.strip().splitlines() if l.startswith(("FAIL", "WARN", "===")))[-300:]
            fails.append(label + (" - got: " + tail if tail else ""))
        return ok

    def plant(label, ok, out=""):
        nonlocal plants
        plants += 1
        return check("PLANT " + label, ok, out)

    try:
        mdir = os.path.join(root, "milestones", "m12")
        for d in DIRS:
            os.makedirs(os.path.join(mdir, d))
            write_text(os.path.join(mdir, d, ".gitkeep"), "", "\n")
        path = os.path.join(mdir, "m12_implementation_plan.md")
        archive = os.path.join(mdir, "plan_archive.md")
        base = ["--plan", path]

        def go(*args):
            return run(base + list(args))

        def text():
            return read_text(path)[0]

        def reset(t=None):
            write_text(path, FIXTURE if t is None else t, "\n")

        def untouched(label, t, args, watch=(), env=None, want=None):
            """A NO-GO write must change nothing: run it, then compare every watched file.  `env`
            (the test seams) applies to the call alone, after the fixture is written."""
            reset(t)
            keep = [(p, read_text(p)[0]) for p in (path,) + tuple(watch)]
            os.environ.update(env or {})
            try:
                rc, out = go(*args)
            finally:
                for k in env or {}:
                    os.environ.pop(k, None)
            check("no-partial-write: %s NO-GO" % label, rc != 0 and (want is None or want in out), out)
            for p, was in keep:
                check("no-partial-write: %s left %s byte-identical" % (label, os.path.basename(p)),
                      read_text(p)[0] == was)

        # --- the clean fixture is GO first, before any plant --------------------------------
        reset()
        rc, out = go("lint")
        check("the clean fixture lints GO, before any plant: 5 blocks, 5 rows, 3 fences, no ladder, one warning - "
              "its 3 unrated open blocks counted", rc == 0 and "blocks=5 · flow_rows=5 · verify_fences=3" in out
              and "warnings=1" in out and "WARN: 3 open block(s) carry no rating" in out and "ladder=none" in out, out)

        # --- what it reads ---------------------------------------------------------------
        check("a block heading: `M1b-` `2M2-` `M4.5-` `M0-TH-a` are blocks; `Ratified at M1b-TP`, `M1b notes` are not",
              all(BLOCK_RE.match("## %s · x" % h) for h in ("M1b-T1", "2M2-T1", "M4.5-TE-V12", "M0-TH-a"))
              and not any(BLOCK_RE.match(h) for h in ("## Ratified at M1b-TP", "## M1b notes")))
        reset(FIXTURE.replace("M12.1-", "M12b-"))
        rc, out = go("lint")
        check("a letter-suffixed milestone (`M12b-`) lints GO with the same 5 blocks", rc == 0 and "blocks=5" in out, out)
        fenced = ["## M9-T1 · one", "- Status: TODO", "- Verify:", "  1. ```bash", "     true", "     ```",
                  "     Pass: x. Fail: y.", "", "```markdown", "## M9-D<n> · a template in a column-0 fence",
                  "- Status: TODO", "```", "", "## M9-T2 · two", "- Status: TODO", "  ```",
                  "  an indented fence the author never closed", "## M9-T3 · three: column 0 ends it",
                  "- Status: TODO", "~~~", "```", "## M9-T9 · inside a tilde fence a backtick line closes nothing",
                  "~~~", "", "## M9-T4 · four", "- Status: TODO"]
        got = [b.id for b in find_blocks(fenced, fence_mask(fenced))]
        check("the fence rule: a fence opens after a list marker, a column-0 fence hides its heading, a column-0 "
              "line ends an indented fence, a backtick line never closes a tilde fence", got == ["M9-T1", "M9-T2", "M9-T3", "M9-T4"], str(got))

        # --- show --------------------------------------------------------------------------
        reset()
        rc, out = go("show", "M12.1-T2b")
        check("show: the header without its Flow table, then the block", rc == 0 and "## Rules" in out
              and "## Pipeline state" in out and "## M12.1-T2b" in out and "| M12.1-TP |" not in out
              and "## M12.1-T1 " not in out and "block=" in out and "flow_left_out=" in out, out)
        rc, out = go("show", "T2b")
        check("show with a local id: NO-GO naming the whole id", rc == 1 and "M12.1-T2b" in out, out)
        rc, out = go("show", "M12.1-T2b")
        lines_ = out.splitlines()
        i_ = next((i for i, x in enumerate(lines_) if x.startswith("show: checks=")), -1)
        check("show: the baseline line sits just above the counts line, and the verdict is the read's alone",
              rc == 0 and i_ > 0 and lines_[i_ - 1].startswith("baseline: ") and lines_[-1] == "=== GO ===", out)
        rc, out = go("--json", "show", "M12.1-T2b")
        check("show --json carries the line as `baseline`", rc == 0 and '"baseline": "baseline: not recorded' in out, out)
        ftools = os.path.join(root, "tools", "pb")
        os.makedirs(ftools)
        write_text(os.path.join(ftools, "verify.json"), "{}", "\n")
        check("baseline: no verify.py beside plan.py - says why, nothing run",
              baseline_line(path, "M12.1-T2b", ftools).startswith("baseline: not recorded - no verify.py beside plan.py"))
        write_text(os.path.join(ftools, "verify.py"),
                   "import sys\nt = sys.argv[sys.argv.index('--task') + 1]\n"
                   "if t.endswith('BAD'):\n    print('=== NO-GO: boom ===')\n    sys.exit(1)\n"
                   "print('baseline: %s, 3 files, 2026-01-01T00:00:00+00:00' % t)\nprint('=== GO ===')\n", "\n")
        check("baseline: verify.py start's one line is the answer, for the whole id",
              baseline_line(path, "M12.1-T2b", ftools) == "baseline: M12.1-T2b, 3 files, 2026-01-01T00:00:00+00:00")
        check("baseline: a start that goes NO-GO says so - the line, never an exception",
              baseline_line(path, "M12.1-BAD", ftools) == "baseline: not recorded - verify.py start: NO-GO: boom")
        elsewhere = os.path.join(root, "elsewhere", "tools", "pb")
        os.makedirs(elsewhere)
        for name in ("verify.py", "verify.json"):
            shutil.copy(os.path.join(ftools, name), os.path.join(elsewhere, name))
        check("baseline: a plan outside the project the tools sit in records nothing - says so, the start never run",
              baseline_line(path, "M12.1-T2b", elsewhere).startswith("baseline: not recorded - the plan sits outside "))
        os.remove(os.path.join(ftools, "verify.json"))
        check("baseline: no verify.json - says why",
              baseline_line(path, "M12.1-T2b", ftools).startswith("baseline: not recorded - no verify.json"))

        # --- OPT-F: a toolkit shared over tracks, each track's manifest under tracks/<track>/ ----------
        fake_start = ("import json, os, sys\n"
                      "a = sys.argv\n"
                      "man = json.load(open(a[a.index('--manifest') + 1])) if '--manifest' in a else {}\n"
                      "top = a[a.index('--root') + 1]\n"
                      "t = a[a.index('--task') + 1]\n"
                      "d = os.path.join(top, man.get('logs_dir', 'logs'), '.baseline')\n"
                      "os.makedirs(d, exist_ok=True)\n"
                      "open(os.path.join(d, t + '.json'), 'w').write('{}')\n"
                      "print('baseline: %s, 3 files, 2026-01-01T00:00:00+00:00' % t)\nprint('=== GO ===')\n")

        def optf(name, logs_dir, above="w"):
            """A shared toolkit at <name>/<above>/notebooks/tools/pb, the track `trk` beside it, its plan under
            trk/milestones/m1/ - the shape of a repository whose top sits above the toolkit. -> (plan, toolkit, notebooks)."""
            nb = os.path.join(root, name, above, "notebooks") if above else os.path.join(root, name, "notebooks")
            tk = os.path.join(nb, "tools", "pb")
            os.makedirs(os.path.join(tk, "tracks", "trk"))
            write_text(os.path.join(tk, "verify.py"), fake_start, "\n")
            write_text(os.path.join(tk, "tracks", "trk", "verify.json"), json.dumps({"logs_dir": logs_dir}), "\n")
            pl = os.path.join(nb, "trk", "milestones", "m1", "m1_implementation_plan.md")
            os.makedirs(os.path.dirname(pl))
            write_text(pl, FIXTURE, "\n")
            return pl, tk, nb

        def landed(line, nb, rel):
            return (line == "baseline: M1-T1, 3 files, 2026-01-01T00:00:00+00:00"
                    and os.path.isfile(os.path.join(nb, rel, ".baseline", "M1-T1.json")))

        o_plan, o_tk, o_nb = optf("optf", "notebooks/trk/milestones/m1/logs")
        o_line = baseline_line(o_plan, "M1-T1", o_tk)
        check("baseline OPT-F: no verify.json beside verify.py - the track's manifest, the root its logs_dir fits "
              "(the repository's top, above the toolkit's project): the start lands under the plan's own logs/",
              landed(o_line, o_nb, "trk/milestones/m1/logs"), o_line)
        o2_plan, o2_tk, o2_nb = optf("optf2", "trk/milestones/m1/logs", above="")
        o2_line = baseline_line(o2_plan, "M1-T1", o2_tk)
        check("baseline OPT-F: a logs_dir relative to the folder above the track - that folder is the root",
              landed(o2_line, o2_nb, "trk/milestones/m1/logs"), o2_line)
        o3_plan, o3_tk, o3_nb = optf("optf3", "other/milestones/m1/logs", above="")
        o3_line = baseline_line(o3_plan, "M1-T1", o3_tk)
        check("baseline OPT-F: a logs_dir that names a sibling's logs/ fits no folder - says so, the start never "
              "run, no .baseline written anywhere",
              o3_line.startswith("baseline: not recorded - no folder above the plan makes trk's `logs_dir`")
              and not glob.glob(os.path.join(root, "optf3", "**", ".baseline"), recursive=True), o3_line)
        os.remove(os.path.join(o_tk, "tracks", "trk", "verify.json"))
        check("baseline OPT-F: no manifest for the track - says why",
              baseline_line(o_plan, "M1-T1", o_tk).startswith("baseline: not recorded - no verify.json beside "
                                                               "verify.py, and none under tracks/"))

        def mutant(name, fn, call):
            real = globals()[name]
            globals()[name] = fn
            try:
                return call()
            finally:
                globals()[name] = real

        p_plan, p_tk, p_nb = optf("optf_p", "notebooks/trk/milestones/m1/logs")
        line = mutant("track_manifest", lambda _p, _t: None, lambda: baseline_line(p_plan, "M1-T1", p_tk))
        plant("baseline OPT-F: the track's manifest ignored - the start not recorded, read red",
              not landed(line, p_nb, "trk/milestones/m1/logs") and line.startswith("baseline: not recorded"), line)
        line = mutant("fit_roots", lambda _p, _m: [os.path.dirname(os.path.dirname(p_tk))],
                      lambda: baseline_line(p_plan, "M1-T1", p_tk))
        plant("baseline OPT-F: the start run with the toolkit's folder as root - the file lands in the wrong "
              "tree, read red",
              not landed(line, p_nb, "trk/milestones/m1/logs")
              and not os.path.isfile(os.path.join(os.path.dirname(p_nb), "notebooks", "trk", "milestones", "m1",
                                                  "logs", ".baseline", "M1-T1.json")), line)

        # --- show's counts line stored in the task's baseline record (§4 Rule 1's trial, M1-T67) ---------------
        sroot = os.path.join(root, "showp")
        stk = os.path.join(sroot, "tools", "pb")
        os.makedirs(stk)
        write_text(os.path.join(stk, "verify.json"), json.dumps({"logs_dir": "milestones/m1/logs"}), "\n")
        write_text(os.path.join(stk, "verify.py"),
                   "import json, os, sys\na = sys.argv\nt = a[a.index('--task') + 1]\ntop = a[a.index('--root') + 1]\n"
                   "top = a[a.index('--logs-root') + 1] if '--logs-root' in a else top\n"
                   "d = os.path.join(top, 'milestones', 'm1', 'logs', '.baseline')\nos.makedirs(d, exist_ok=True)\n"
                   "f = os.path.join(d, t + '.json')\nkept = os.path.isfile(f)\n"
                   "if not kept:\n    open(f, 'w').write(json.dumps({'version': 1, 'task': t, 'ts': '2026-01-01T00:00:00+00:00', "
                   "'epoch': 1.0, 'manifest': '{}', 'files': {'a.txt': [1, 2, 'x']}}))\n"
                   "print('start: %s · 1 files · %s · box b' % (t, 'kept' if kept else 'written'))\n"
                   "print('baseline: %s, 1 files, 2026-01-01T00:00:00+00:00' % t)\nprint('=== GO ===')\n", "\n")
        s_plan = os.path.join(sroot, "milestones", "m1", "m1_implementation_plan.md")
        os.makedirs(os.path.dirname(s_plan))
        write_text(s_plan, FIXTURE, "\n")
        s_rec = lambda t: os.path.join(sroot, "milestones", "m1", "logs", ".baseline", t + ".json")
        sr_real = start_record

        def show_in(task, plan_text=None, *extra):
            """`show <task>` on the project at showp/, its start run by the stub verify.py there."""
            if plan_text is not None:
                write_text(s_plan, plan_text, "\n")
            globals()["start_record"] = lambda pp, t, _td=None, logs_root=None: sr_real(pp, t, stk, logs_root)
            try:
                return run(["--plan", s_plan, "show", task] + list(extra))
            finally:
                globals()["start_record"] = sr_real

        def counts_of(out):
            return next((x for x in out.splitlines() if x.startswith("show: checks=")), None)

        rc, out = show_in("M12.1-T2b")
        got = read_show(s_rec("M12.1-T2b"), "M12.1-T2b")
        check("show stores its counts line in the task's baseline record, read back: the printed line, its fields, "
              "`with_start` (the same call wrote the start)",
              rc == 0 and got is not None and got["line"] == counts_of(out) and got["with_start"] is True
              and got["fields"].get("total") == int(counts_of(out).rsplit("total=", 1)[1])
              and got["fields"].get("checks") == 2, out + json.dumps(got))
        rec1 = read_text(s_rec("M12.1-T2b"))[0]
        check("... beside verify.py's own keys, each left as written", read_record(s_rec("M12.1-T2b"), "M12.1-T2b")
              is not None and json.loads(rec1)["files"] == {"a.txt": [1, 2, "x"]} and json.loads(rec1)["ts"]
              == "2026-01-01T00:00:00+00:00")
        rc, out = show_in("M12.1-T2b", FIXTURE.replace("Intro line.\n", "Intro line.\nA later line.\n", 1))
        check("a second show of the task (its header grown): the start's line kept, never recorded a second time",
              rc == 0 and read_text(s_rec("M12.1-T2b"))[0] == rec1 and counts_of(out) != json.loads(rec1)["show"]["line"], out)
        write_text(s_plan, FIXTURE, "\n")
        older = json.dumps({"version": 1, "task": "M12.1-D1", "ts": "2025-12-31T00:00:00+00:00", "epoch": 0.5,
                            "manifest": "{}", "files": {"a.txt": [1, 2, "x"]}})
        os.makedirs(os.path.dirname(s_rec("M12.1-D1")), exist_ok=True)
        write_text(s_rec("M12.1-D1"), older, "\n")
        check("an older baseline (no `show` field) read as before: no entry, never a refusal",
              read_show(s_rec("M12.1-D1"), "M12.1-D1") is None and read_record(s_rec("M12.1-D1"), "M12.1-D1") is not None)
        vpath = os.path.join(os.path.dirname(os.path.abspath(__file__)), "verify.py")
        if os.path.isfile(vpath):           # the runner's own read of a start, beside this tool
            spec = importlib.util.spec_from_file_location("pb_verify_for_plan_selftest", vpath)
            vmod = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(vmod)
            check("verify.py reads both records as a start - the older one and the one holding `show`",
                  vmod.read_baseline(s_rec("M12.1-D1")) is not None and vmod.read_baseline(s_rec("M12.1-T2b")) is not None
                  and "show" in vmod.read_baseline(s_rec("M12.1-T2b")))
        rc, out = show_in("M12.1-D1")
        got = read_show(s_rec("M12.1-D1"), "M12.1-D1")
        check("show on a task whose start an older show kept: GO, the line stored once, `with_start` false, the "
              "start's own keys unchanged", rc == 0 and got is not None and got["line"] == counts_of(out)
              and got["with_start"] is False and {k: v for k, v in json.loads(read_text(s_rec("M12.1-D1"))[0]).items()
                                                   if k != "show"} == json.loads(older), out)
        main_root = os.path.join(root, "showp_main")           # M1-D41 (X-4): a scratch copy's show - its start in the main checkout
        os.makedirs(main_root)
        m_rec = lambda t: os.path.join(main_root, "milestones", "m1", "logs", ".baseline", t + ".json")
        rc, out = show_in("M12.1-T1", None, "--logs-root", main_root)
        check("`show --logs-root <main checkout>`: the start and its stored counts line land under that checkout's logs, "
              "the copy's own logs folder not given this task's record",
              rc == 0 and read_show(m_rec("M12.1-T1"), "M12.1-T1") is not None
              and read_show(m_rec("M12.1-T1"), "M12.1-T1")["line"] == counts_of(out)
              and not os.path.exists(s_rec("M12.1-T1")), out)
        rc, out = show_in("M12.1-TP", None, "--logs-root", os.path.join(root, "no_such_checkout"))
        check("... a `--logs-root` naming no folder: the start not recorded and said so, the show still GO, nothing created",
              rc == 0 and "baseline: not recorded - --logs-root names no folder" in out
              and not os.path.exists(os.path.join(root, "no_such_checkout")) and not os.path.exists(s_rec("M12.1-TP")), out)
        sr_drop = lambda pp, t, _td=None, logs_root=None: sr_real(pp, t, stk, None)       # the option read and dropped
        globals()["start_record"] = sr_drop
        try:
            rc, out = run(["--plan", s_plan, "show", "M12.1-T2a", "--logs-root", main_root])
        finally:
            globals()["start_record"] = sr_real
        plant("a `show` that drops `--logs-root` - red, the start back in the copy's logs, none in the main checkout's",
              os.path.exists(s_rec("M12.1-T2a")) and not os.path.exists(m_rec("M12.1-T2a")), out)
        os.remove(s_rec("M12.1-T2a"))
        check("a plan outside a project: nothing stored, the show still GO",
              go("show", "M12.1-T2b")[0] == 0 and not os.path.exists(os.path.join(mdir, "logs", ".baseline")))
        os.remove(s_rec("M12.1-T2a")) if os.path.exists(s_rec("M12.1-T2a")) else None
        st_real = store_show
        globals()["store_show"] = lambda *_a: "stored"
        try:
            rc, out = show_in("M12.1-T2a")
        finally:
            globals()["store_show"] = st_real
        plant("a `show` that stores nothing - the counts line not read back, red",
              read_show(s_rec("M12.1-T2a"), "M12.1-T2a") is None, out)
        write_text(s_rec("M12.1-D1"), older, "\n")
        rs_real = read_show

        def refusing(path_, task_):         # an older record refused instead of read as before
            got_ = rs_real(path_, task_)
            if got_ is None and read_record(path_, task_) is not None:
                raise ValueError("a baseline with no `show` field")
            return got_
        globals()["read_show"] = refusing
        try:
            with contextlib.redirect_stderr(io.StringIO()):     # the crash's trace, kept off the selftest's output
                rc, out = show_in("M12.1-D1")
        finally:
            globals()["read_show"] = rs_real
        plant("an older baseline refused - the show NO-GO, nothing stored, red",
              rc != 0 and rs_real(s_rec("M12.1-D1"), "M12.1-D1") is None, out)

        # --- status and its stamps -------------------------------------------------------------
        os.environ["PB_PLAN_TEST_CLOCK"] = "09:15"
        rc, out = go("status", "M12.1-T2a", "IN PROGRESS")
        t = text()
        check("status IN PROGRESS: stamped with the date and time, Status line and Flow cell",
              rc == 0 and "- Status: IN PROGRESS (%s 09:15)" % TODAY in t
              and "| IN PROGRESS (%s 09:15) | M12.1-T2a" % TODAY in t, out)
        os.environ["PB_PLAN_TEST_CLOCK"] = "10:40"
        rc, out = go("status", "M12.1-T2a", "DONE")
        t = text()
        check("status DONE: the date, the time and the start time read from the IN PROGRESS stamp",
              rc == 0 and "- Status: DONE (%s 10:40, started 09:15)" % TODAY in t
              and "| DONE (%s 10:40, started 09:15) | M12.1-T2a" % TODAY in t, out)
        reset(FIXTURE.replace("- Status: TODO\n- Deliver: widget.py grows",
                              "- Status: IN PROGRESS (2030-01-02 23:50)\n- Deliver: widget.py grows", 1)
              .replace("| TODO | M12.1-T2a |", "| IN PROGRESS (2030-01-02 23:50) | M12.1-T2a |", 1))
        rc, out = go("status", "M12.1-T2a", "DONE (%s)" % TODAY)
        check("status DONE typed with today's date: stamped, a start on another day keeps its date",
              rc == 0 and "DONE (%s 10:40, started 2030-01-02 23:50)" % TODAY in text(), out)
        reset()
        rc, out = go("status", "M12.1-T2a", "DONE (2026-01-03)")
        check("status with a past date typed: written as typed", rc == 0 and "- Status: DONE (2026-01-03)\n" in text(), out)
        os.environ.pop("PB_PLAN_TEST_CLOCK", None)
        for bad in ("ALMOST DONE", "TODO — BLOCKED on the lead", "DONE — waived", "FAIT (2026-01-03)",
                    "IN PROGRESS — nearly", "DEFERRED until later"):
            untouched("status refuses %r, off §3.3's closed set" % bad, None, ["status", "M12.1-T2b", bad])
        untouched("status with a local id", None, ["status", "T2b", "DONE (2026-01-03)"])
        untouched("status on a block with no Flow row",
                  FIXTURE + "\n## M12.1-T9 · Orphan · **BUILD** · (LAST)\n- Status: TODO\n",
                  ["status", "M12.1-T9", "DONE (2026-01-03)"])
        untouched("status on a block whose first line is not `- Status:`",
                  FIXTURE.replace("- Status: TODO\n- Deliver: widget.py grows", "- Deliver: x\n- Status: TODO\n"
                                  "- Deliver: widget.py grows", 1), ["status", "M12.1-T2a", "DONE (2026-01-03)"])
        crlf = os.path.join(mdir, "m12c_implementation_plan.md")
        write_text(crlf, FIXTURE, "\r\n")
        rc, out = run(["--plan", crlf, "status", "M12.1-T2a", "DONE (2026-01-03)"])
        with open(crlf, "rb") as fh:
            raw = fh.read()
        check("CRLF line endings kept through a write", rc == 0 and b"\n" not in raw.replace(b"\r\n", b""), out)
        if os.name == "posix":
            reset()
            os.chmod(path, 0o644)
            go("status", "M12.1-T2a", "DONE (2026-01-03)")
            check("the file's own mode kept through a write (0644, not the temp's 0600)",
                  stat.S_IMODE(os.stat(path).st_mode) == 0o644, oct(os.stat(path).st_mode))

        # --- close: status, handoff and register in one write -------------------------------
        reset()
        os.environ["PB_PLAN_TEST_CLOCK"] = "11:05"
        rc, out = go("close", "M12.1-T2b", "--status", "DONE", "--text", "Done: the seam.\nNext: M12.1-D1",
                     "--set", "Next task=M12.1-D1", "--set", "Loop count=1 / 1")
        os.environ.pop("PB_PLAN_TEST_CLOCK", None)
        t = text()
        check("close: status stamped, handoff and two register rows land in one call",
              rc == 0 and "- Status: DONE (%s 11:05)" % TODAY in t and "- Handoff: Done: the seam.\n  Next: M12.1-D1" in t
              and "- Next task: M12.1-D1" in t and "- Loop count: 1 / 1" in t, out)
        untouched("close with a malformed --set key", None,
                  ["close", "M12.1-T2b", "--status", "DONE (2026-01-03)", "--text", "x", "--set", "Next task: a=b"])
        untouched("close with a status off the closed set", None,
                  ["close", "M12.1-T2b", "--status", "FINISHED", "--text", "x"])
        untouched("close with a handoff over 8 lines", None,
                  ["close", "M12.1-T2b", "--status", "DONE (2026-01-03)", "--text", "\n".join("l%d" % i for i in range(9))])

        # --- handoff and flag ----------------------------------------------------------------
        reset()
        rc, out = go("handoff", "M12.1-T2a", "--text", "DONE - the seam is open.\n  - Next: T2b")
        check("handoff replaces the placeholder, continuation indented",
              rc == 0 and "- Handoff: DONE - the seam is open.\n  - Next: T2b\n" in text(), out)
        untouched("handoff over the 8-line bar", None,
                  ["handoff", "M12.1-T2b", "--text", "\n".join("l%d" % i for i in range(9))])
        untouched("handoff with a missing --file", None,
                  ["handoff", "M12.1-T2b", "--file", os.path.join(root, "does_not_exist.md")])
        reset()
        rc, out = go("flag", "M12.1-T2b", "watch the seam", "--from", "M12.1-T2a")
        rc2, out2 = go("flag", "M12.1-T2b", "second", "--from", "M12.1-TP")
        check("flag creates `- Carried flags:` under the Status line, then appends to it",
              rc == 0 and rc2 == 0 and "- Status: TODO\n- Carried flags: [M12.1-T2a, %s] watch the seam · [M12.1-TP, %s] second"
              % (TODAY, TODAY) in text(), out + out2)

        # --- append: block, type, Flow row, counter ------------------------------------------
        reset()
        nb = os.path.join(root, "newblock.md")
        write_text(nb, NEWBLOCK, "\n")
        rc, out = go("append", nb, "--after", "M12.1-T2a", "--goal", "Second fix")
        t = text()
        check("append: block, Flow row and `D=2` in one call; its type written from the id (**BUILD**)",
              rc == 0 and "## M12.1-D2 · Debug the second seam · **BUILD** · (raised by M12.1-T1)" in t
              and "| TODO | M12.1-D2 | Second fix | AFTER M12.1-T2a | BUILD |" in t and "D=2" in t, out)
        rc, out = go("lint")
        check("lint GO after the append", rc == 0, out)
        split = os.path.join(root, "split.md")
        write_text(split, NEWBLOCK.replace("M12.1-D2 · Debug the second seam", "M12.1-T2c · Extend, part three"), "\n")
        rc, out = go("append", split, "--after", "M12.1-T2b")
        t = text()
        check("append a split (T2c beside T2a, T2b): no new number - `T=2` stays",
              rc == 0 and "## M12.1-T2c" in t and "- Counters: T=2 · D=2" in t, out)
        untouched("append onto an anchor with no Flow row",
                  FIXTURE + "\n## M12.1-T9 · Orphan anchor · **BUILD** · (LAST)\n- Status: TODO\n",
                  ["append", nb, "--after", "M12.1-T9"])
        untouched("append with no `D=<n>` counter", FIXTURE.replace("- Counters: T=2 · D=1 ·", "- Counters: T=2 ·", 1),
                  ["append", nb, "--after", "M12.1-T2a"])
        offset = os.path.join(root, "offset.md")
        write_text(offset, NEWBLOCK.replace("M12.1-D2", "M12.1-D3").replace("- Status: TODO", "- Status: TODO — waiting"), "\n")
        untouched("append a block whose Status is off the closed set", None, ["append", offset, "--after", "M12.1-T2a"])
        untouched("append with a missing block file", None,
                  ["append", os.path.join(root, "does_not_exist.md"), "--after", "M12.1-T2a"])
        reset(FIXTURE.replace("- Counters: T=2 · D=1 ·", "- Counters: T=2 ·", 1))
        rc, out = go("append", nb, "--after", "M12.1-T2a")
        check("the counter refusal names the register call that fixes it",
              rc == 1 and "register --set \"Counters=" in out, out)

        # --- file-d: a D that blocks its finder, above it, in one write (R40, M1-T38b) --------------------
        reset()
        rc, out = go("file-d", nb, "--above", "M12.1-T2b", "--goal", "Second fix")
        t = text()
        h_d, h_f = t.find("## M12.1-D2 "), t.find("## M12.1-T2b ")
        r_d, r_f = t.find("| M12.1-D2 |"), t.find("| M12.1-T2b |")
        check("file-d: the D above its finder - heading, `- Blocks: M12.1-T2b`, type written - the finder `BLOCKED-D2` "
              "in its Status line and its Flow cell, the D's Flow row above the finder's, `D=2`",
              rc == 0 and 0 < h_d < h_f and 0 < r_d < r_f and "- Status: BLOCKED-D2\n- Deliver: `widget.py` grows its second half" in t
              and "| BLOCKED-D2 | M12.1-T2b |" in t and "| TODO | M12.1-D2 | Second fix | AFTER M12.1-T2a | BUILD |" in t
              and "- Blocks: M12.1-T2b" in t[h_d:h_f] and "**BUILD**" in t[h_d:h_f] and "D=2" in t, out)
        rc, out = go("lint")
        check("lint GO on the plan after a file-d: the D above its BLOCKED finder", rc == 0 and "blocks=6" in out, out)
        old, new = FIXTURE.split("\n"), t.split("\n")
        diff = [l for l in difflib.unified_diff(old, new, lineterm="", n=0) if l[:1] in "+-" and l[:3] not in ("+++", "---")]
        added = len(NEWBLOCK.rstrip("\n").split("\n")) + 2 + 1       # the D (a `- Blocks:` line, a blank) and its Flow row
        check("file-d writes the D, its Flow row, the finder's Status and Flow cell and the counter - 3 lines changed, "
              "the rest byte for byte", sum(l[0] == "-" for l in diff) == 3 and sum(l[0] == "+" for l in diff) == 3 + added, str(diff))
        d3 = os.path.join(root, "d3.md")
        write_text(d3, NEWBLOCK.replace("M12.1-D2 · Debug the second seam", "M12.1-D3 · Debug the third seam"), "\n")
        rc, out = go("file-d", d3, "--above", "M12.1-T2b")
        t = text()
        check("file-d a second D on the same finder: `BLOCKED-D2, D3`, both above it, in step in the Flow",
              rc == 0 and "- Status: BLOCKED-D2, D3" in t and "| BLOCKED-D2, D3 | M12.1-T2b |" in t
              and t.find("## M12.1-D3 ") < t.find("## M12.1-T2b ") and t.find("| M12.1-D3 |") < t.find("| M12.1-T2b |"), out)
        rc, out = go("lint")
        check("lint GO with a finder held by two D", rc == 0, out)
        reset(FIXTURE.replace("## M12.1-T2b", "# Phase B - after the gate\n\n## M12.1-T2b", 1))
        rc, out = go("file-d", nb, "--above", "M12.1-T2b")
        t = text()
        rc2, out2 = go("lint")
        check("file-d on the first block of a phase lands under the phase heading, above its finder",
              rc == 0 and rc2 == 0 and t.find("# Phase B") < t.find("## M12.1-D2 ") < t.find("## M12.1-T2b "), out + out2)
        reset(FIXTURE.replace("- Status: TODO\n- Deliver: widget.py grows", "- Status: IN PROGRESS (2026-01-02 09:00)\n"
                              "- Deliver: widget.py grows", 1).replace("| TODO | M12.1-T2a |", "| IN PROGRESS (2026-01-02 09:00) | M12.1-T2a |", 1))
        rc, out = go("file-d", nb, "--above", "M12.1-T2a")
        check("file-d above the block in progress: its stamp is replaced by `BLOCKED-D2` in both places",
              rc == 0 and "| BLOCKED-D2 | M12.1-T2a |" in text(), out)
        both = os.path.join(root, "blocks_other.md")
        write_text(both, NEWBLOCK.replace("- Status: TODO\n", "- Status: TODO\n- Blocks: M12.1-T1 · Critical: no\n", 1), "\n")
        untouched("file-d a D whose `Blocks:` names another block", None, ["file-d", both, "--above", "M12.1-T2b"],
                  want="one D blocks one block")
        write_text(both, NEWBLOCK.replace("- Status: TODO\n", "- Status: TODO\n- Blocks: nothing · Critical: no\n", 1), "\n")
        reset()
        rc, out = go("file-d", both, "--above", "M12.1-T2b")
        check("file-d a D whose `Blocks:` says `nothing`: set to the finder, the rest of the line kept",
              rc == 0 and "- Blocks: M12.1-T2b · Critical: no" in text(), out)
        untouched("file-d above a finished block", None, ["file-d", nb, "--above", "M12.1-T1"], want="still to run")
        untouched("file-d above a block the plan does not hold", None, ["file-d", nb, "--above", "M12.1-T9"])
        untouched("file-d with a missing block file", None, ["file-d", os.path.join(root, "nope.md"), "--above", "M12.1-T2b"])
        untouched("file-d a block that is no D", None, ["file-d", split, "--above", "M12.1-T2b"], want="is no D")
        dup = os.path.join(root, "dup.md")
        write_text(dup, NEWBLOCK.replace("M12.1-D2", "M12.1-D1"), "\n")
        untouched("file-d an id already in the plan", None, ["file-d", dup, "--above", "M12.1-T2b"], want="already in the plan")
        untouched("file-d with no `D=<n>` counter", FIXTURE.replace("- Counters: T=2 · D=1 ·", "- Counters: T=2 ·", 1),
                  ["file-d", nb, "--above", "M12.1-T2b"], want="register --set")
        untouched("file-d above a finder with no Flow row",
                  FIXTURE + "\n## M12.1-T9 · Orphan finder · **BUILD** · (LAST)\n- Status: TODO\n",
                  ["file-d", nb, "--above", "M12.1-T9"], want="no Flow row")
        untouched("file-d above a block stalled in prose (`BLOCKED (awaiting the lead)`)",
                  FIXTURE.replace("- Status: TODO\n- Deliver: widget.py grows", "- Status: BLOCKED (awaiting the lead)\n"
                                  "- Deliver: widget.py grows", 1).replace("| TODO | M12.1-T2a |", "| BLOCKED (awaiting the lead) | M12.1-T2a |", 1),
                  ["file-d", nb, "--above", "M12.1-T2a"], want="not BLOCKED-D<n>")
        untouched("file-d a D whose Status is off the closed set", None, ["file-d", offset, "--above", "M12.1-T2b"])
        for label, seam, want in (("a byte written outside the D, the finder and the two Flow rows", STRAY,
                                   "more than the new D"),
                                  ("the D's Flow row left below its finder's", ROW_BELOW, "Flow row would stand below")):
            reset()
            os.environ[seam] = "1"
            try:
                rc, out = go("file-d", nb, "--above", "M12.1-T2b")
            finally:
                os.environ.pop(seam, None)
            plant("file-d with %s - refused, the plan byte for byte as it was" % label,
                  rc == 1 and want in out and text() == FIXTURE, out)
        reset()
        rc, out = go("file-d", nb)
        check("file-d missing --above: the right call printed", rc == 1 and "file-d <D.md> --above <ID>" in out, out)
        reset(FIXTURE)
        rc, out = go("file-d", nb, "--above", "M12.1-T2b", "--json")
        check("file-d --json: the id, its finder and the status written", rc == 0 and '"above": "M12.1-T2b"' in out
              and '"status": "BLOCKED-D2"' in out, out)
        crlf_d = os.path.join(mdir, "m12d_implementation_plan.md")
        write_text(crlf_d, FIXTURE, "\r\n")
        rc, out = run(["--plan", crlf_d, "file-d", nb, "--above", "M12.1-T2b"])
        with open(crlf_d, "rb") as fh:
            raw_crlf = fh.read()
        check("file-d on a CRLF plan: every line still ends CRLF", rc == 0 and raw_crlf.count(b"\n") == raw_crlf.count(b"\r\n")
              and b"BLOCKED-D2" in raw_crlf, out)
        # the lint's line for a BLOCKED block standing above its own D
        lint_t = FIXTURE.replace("- Status: TODO\n- Deliver: widget.py grows", "- Status: BLOCKED-D1\n- Deliver: widget.py grows", 1) \
            .replace("| TODO | M12.1-T2a |", "| BLOCKED-D1 | M12.1-T2a |", 1)
        reset(lint_t)
        rc, out = go("lint")
        plant("lint: a block `BLOCKED-D1` that stands above D1, the D below it - red, naming the `move` call that fixes it",
              rc == 1 and "M12.1-T2a: BLOCKED-D1 but M12.1-D1 stands below it" in out and "move M12.1-D1 --after M12.1-T1" in out, out)
        reset(lint_t)
        rc, out = go("move", "M12.1-D1", "--after", "M12.1-T1")
        rc2, out2 = go("lint")
        check("... and the `move` it names puts it right: the D above its finder lints GO", rc == 0 and rc2 == 0, out + out2)
        reset(lint_t.replace("BLOCKED-D1", "BLOCKED-D7"))
        rc, out = go("lint")
        check("lint: `BLOCKED-D7` with no D7 in the plan (archived, or filed elsewhere) is not red", rc == 0, out)
        reset(lint_t.replace("BLOCKED-D1", "BLOCKED-D7, D1"))
        rc, out = go("lint")
        plant("lint: `BLOCKED-D7, D1` - the second D below its finder - red", rc == 1 and "BLOCKED-D1 but M12.1-D1 stands below" in out, out)

        # --- move ------------------------------------------------------------------------------
        reset()
        rc, out = go("move", "M12.1-D1", "--after", "M12.1-T2a")
        rc2, out2 = go("move", "M12.1-D1", "--after", "M12.1-T2b")
        check("move there and back: the plan byte-identical", rc == 0 and rc2 == 0 and text() == FIXTURE, out + out2)
        untouched("move a block after itself", None, ["move", "M12.1-D1", "--after", "M12.1-D1"])

        # --- stub --------------------------------------------------------------------------------
        reset()
        rc, out = go("stub", "M12.1-T1", "--by", "M12.1-T2a")
        t = text()
        check("stub: the stub shape, the block's own date kept before `archived by`",
              rc == 0 and "- Status: DONE (2026-01-02) · archived by M12.1-T2a, %s\n- Handoff (one line): DONE - "
              "widget.py exists.\n- Full block: plan_archive.md § M12.1-T1" % TODAY in t
              and "widget.py --selftest" not in t, out)
        check("stub: the full block in the archive", "- Verify: `python3 widget.py --selftest`" in read_text(archive)[0])
        rc, out = go("lint")
        check("lint GO after the stub", rc == 0, out)
        untouched("stub of a TODO block", None, ["stub", "M12.1-T2b", "--by", "M12.1-TP"], watch=(archive,))
        untouched("stub of a DONE block beside a TODO one", None,
                  ["stub", "M12.1-TP", "M12.1-T2b", "--by", "M12.1-T1"], watch=(archive,))
        untouched("stub whose archive reads back different", None, ["stub", "M12.1-TP", "--by", "M12.1-T1"],
                  watch=(archive,), env={"PB_PLAN_TEST_READBACK_FAIL": "1"}, want="prior bytes are back")
        untouched("stub whose plan write fails after the archive write", None,
                  ["stub", "M12.1-TP", "--by", "M12.1-T1"], watch=(archive,),
                  env=dict(fast, PB_PLAN_TEST_REPLACE_SKIP="1", PB_PLAN_TEST_REPLACE_FAIL="%d" % REPLACE_ATTEMPTS),
                  want="prior bytes are back")

        # --- stub: the newest part, the signer, a stub never stubbed twice (M1-T38a) ------------------
        part2, part3 = os.path.join(mdir, "plan_archive_2.md"), os.path.join(mdir, "plan_archive_3.md")
        head = "# Archived plan blocks (full text; the plan keeps the stub)\n"

        def clear_parts():
            for f in (archive, part2, part3, os.path.join(mdir, "other.md")):
                if os.path.exists(f):
                    os.remove(f)

        def with_task(value):
            """`PB_TASK` set to `value` (None: unset) for the call; the caller's own put back by `finally`."""
            if value is None:
                os.environ.pop("PB_TASK", None)
            else:
                os.environ["PB_TASK"] = value

        kept_task = os.environ.get("PB_TASK")
        try:
            clear_parts()
            reset()
            write_text(archive, head + "\n## M12.1-T0 · an older block\n- Status: DONE\n", "\n")
            write_text(part2, head, "\n")
            was1 = read_text(archive)[0]
            rc, out = go("stub", "M12.1-T1", "--by", "M12.1-T2a")
            t = text()
            plant("stub with no --archive writes to the newest part (plan_archive_2.md), the index (plan_archive.md) "
                  "untouched, the stub's `Full block:` naming that part - the default pointed back at plan_archive.md "
                  "reads red", rc == 0 and "- Verify: `python3 widget.py --selftest`" in read_text(part2)[0]
                  and read_text(archive)[0] == was1 and "- Full block: plan_archive_2.md § M12.1-T1" in t, out)
            write_text(part3, head, "\n")
            rc, out = go("stub", "M12.1-TP", "--by", "M12.1-T2a")
            check("stub: part 3 is the newest of three (a numeric order, not a name order)",
                  rc == 0 and "Red-team the plan" in read_text(part3)[0] and "Red-team" not in read_text(part2)[0], out)
            clear_parts()
            reset()
            rc, out = go("stub", "M12.1-T1", "--by", "M12.1-T2a")
            check("stub: no part but plan_archive.md - it is the one written, and created", rc == 0
                  and "- Full block: plan_archive.md § M12.1-T1" in text() and not os.path.exists(part2), out)
            clear_parts()
            reset()
            cwd = os.getcwd()
            os.chdir(root)
            try:
                rc, out = go("stub", "M12.1-T1", "--by", "M12.1-T2a", "--archive", "other.md")
            finally:
                os.chdir(cwd)
            check("stub: a bare --archive name lands beside the plan, whatever the working folder",
                  rc == 0 and os.path.exists(os.path.join(mdir, "other.md"))
                  and not os.path.exists(os.path.join(root, "other.md"))
                  and "- Full block: other.md § M12.1-T1" in text(), out)
            clear_parts()
            reset()
            write_text(archive, head + "\n".join("filler line %d" % i for i in range(ARCHIVE_PAST + 10)) + "\n", "\n")
            rc, out = go("stub", "M12.1-T1", "--by", "M12.1-T2a")
            plant("stub: a part past ~800 lines WARNs, naming the next part - GO still, the block archived there",
                  rc == 0 and "WARN: plan_archive.md holds" in out and "plan_archive_2.md" in out
                  and "- Verify: `python3 widget.py --selftest`" in read_text(archive)[0], out)
            clear_parts()
            reset()
            rc, out = go("stub", "M12.1-T1", "--by", "M12.1-T2a")
            check("stub: a short part draws no size WARN", rc == 0 and "WARN: plan_archive" not in out, out)

            # the signer
            clear_parts()
            with_task(None)
            untouched("stub with neither --by nor $PB_TASK (a stub signed `unspecified`)", None,
                      ["stub", "M12.1-T1"], want="a stub is signed")
            check("stub with no signer: the archive was never created", not os.path.exists(archive))
            reset()
            with_task("M12.1-T2b")
            rc, out = go("stub", "M12.1-T1")
            plant("stub signed by $PB_TASK when --by is absent", rc == 0 and "archived by M12.1-T2b, %s" % TODAY in text(), out)
            clear_parts()
            reset()
            rc, out = go("stub", "M12.1-T1", "--by", "M12.1-T2a")
            check("stub: --by wins over $PB_TASK", rc == 0 and "archived by M12.1-T2a, %s" % TODAY in text(), out)
            with_task("  ")
            untouched("stub with a blank $PB_TASK", None, ["stub", "M12.1-TP"], watch=(archive,), want="a stub is signed")
            with_task(None)

            # a stub is never stubbed twice
            clear_parts()
            reset()
            go("stub", "M12.1-T1", "--by", "M12.1-T2a")
            stubbed = text()
            untouched("stub_restub: a block that is already a stub (a second stub wrote a second archive header and "
                      "a `(none recorded)` handoff)", stubbed, ["stub", "M12.1-T1", "--by", "M12.1-T2a"],
                      watch=(archive,), want="already a stub")
            untouched("stub of a stub beside a block that could be stubbed - the whole call refused", stubbed,
                      ["stub", "M12.1-TP", "M12.1-T1", "--by", "M12.1-T2a"], watch=(archive,), want="already a stub")
            reset(stubbed.replace("\n- Full block:", "\n- Sizing: S\n- Full block:", 1))
            keep = (text(), read_text(archive)[0])
            rc, out = go("stub", "M12.1-T1", "--by", "M12.1-T2a")
            check("stub_restub: a stub that kept a field is still a stub - read from `- Full block:`, nothing written",
                  rc != 0 and "already a stub" in out and (text(), read_text(archive)[0]) == keep, out)
            reset(stubbed.replace("DONE (2026-01-02) · archived by M12.1-T2a, %s" % TODAY, "DONE (2026-01-02)", 1)
                  .replace("\n- Full block: plan_archive.md § M12.1-T1\n", "\n", 1))
            rc, out = go("stub", "M12.1-T1", "--by", "M12.1-T2a")
            check("stub: a block with neither marker is no stub - stubbed as any DONE block", rc == 0, out)

            # the lint's `stub it` warning
            clear_parts()
            two = FIXTURE.replace("- Status: DONE (2026-01-02)\n- Handoff: DONE - nothing to report.",
                                  "- Status: DONE (2026-01-02)\n- Sizing: S\n- Created by: M12.1-T1\n- Deliver: x\n"
                                  "- Verify: none\n- Handoff: DONE - nothing to report.", 1)
            reset(two)
            rc, out = go("lint")
            check("lint: a 6-line DONE block outside the current phase that is no stub still warns `stub it`",
                  rc == 0 and "M12.1-TP: DONE outside the current phase" in out and "stub it" in out, out)
            reset(two)
            rc, out = go("stub", "M12.1-TP", "--by", "M12.1-T2a")
            stub6 = text().replace("\n- Full block:", "\n- Sizing: S\n- Created by: M12.1-T1\n- Full block:", 1)
            reset(stub6)
            rc, out = go("lint")
            plant("plan_stub_lint_quiet: a stub that kept two fields (6 lines) draws no `stub it` warning",
                  rc == 0 and "stub it" not in out, out)
        finally:
            with_task(kept_task)
            clear_parts()

        # --- a trailer: the `>` lines and `---` rules under a block's body (§10's commit-gate banner) --
        # Not the block's: every call leaves it where it sits.  A `>` line glued to the body is the body's.
        banner = "> **Commit gate (lead) — Phase 0:** `git push` - nothing else moves.\n> A banner's second line."
        tp_end = "- Handoff: DONE - nothing to report.\n"
        gated_tp = FIXTURE.replace(tp_end + "\n# Phase A", tp_end + "\n" + banner + "\n\n# Phase A", 1)
        tail = "\n\n" + banner + "\n\n# Phase A"

        def stub_tp(t):
            reset(t)
            if os.path.exists(archive):
                os.remove(archive)
            rc, out = go("stub", "M12.1-TP", "--by", "M12.1-T1")
            return rc, out, text(), read_text(archive)[0] if os.path.exists(archive) else ""

        rc, out, t, arch = stub_tp(gated_tp)
        plant("stub: a two-line banner after a blank stays in the plan under the stub, where it sat; the "
              "archive gets the body alone", rc == 0 and "- Full block: plan_archive.md § M12.1-TP" + tail in t
              and "Commit gate" not in arch and tp_end in arch and "trailers_kept=1" in out
              and "WARN: M12.1-TP's trailer (> **Commit gate" in out, out)
        rc, out = go("lint")
        plant("lint after that stub: GO, no warning but the unrated count - a stub holding a banner is still a stub",
              rc == 0 and "warnings=1" in out and "WARN: 3 open block(s) carry no rating" in out, out)
        rc, out, t, arch = stub_tp(FIXTURE.replace(tp_end + "\n# Phase A", tp_end + "\n---\n\n# Phase A", 1))
        plant("a `---` rule under a block is its trailer: stub leaves it under the stub",
              rc == 0 and "- Full block: plan_archive.md § M12.1-TP\n\n---\n\n# Phase A" in t and "---" not in arch, out)
        glued = "> the handoff's own closing quote, no blank above it"
        rc, out, t, arch = stub_tp(FIXTURE.replace(tp_end, tp_end + glued + "\n", 1))
        plant("a `>` line glued to the Handoff is the block's: stub archives it, the plan keeps none of it",
              rc == 0 and glued in arch and glued not in t and "trailers_kept=0" in out, out)
        reset(gated_tp)
        rc, out = go("move", "M12.1-D1", "--after", "M12.1-TP")
        t = text()
        plant("move after the block holding a banner: the block goes in above it, the banner stays last; a WARN "
              "names it", rc == 0 and tp_end + "\n## M12.1-D1 " in t and "- Handoff: <placeholder>" + tail in t
              and "above M12.1-TP's trailer (> **Commit gate" in out, out)
        rc, out = go("move", "M12.1-D1", "--after", "M12.1-T2b")
        plant("move the block now holding the banner: the banner stays where it sat - there and back, the plan "
              "byte-identical", rc == 0 and text() == gated_tp and "M12.1-D1's trailer" in out, out)
        reset(gated_tp)
        rc, out = go("append", nb, "--after", "M12.1-TP", "--goal", "Second fix")
        t = text()
        plant("append after the block holding a banner: the new block goes in above it, the banner stays last; "
              "a WARN names it", rc == 0 and tp_end + "\n## M12.1-D2 " in t and "- Handoff: <placeholder>" + tail in t
              and "above M12.1-TP's trailer (> **Commit gate" in out, out)
        reset(gated_tp)
        rc, out = go("close", "M12.1-TP", "--status", "DONE (2026-01-02)", "--text", "DONE - rewritten.")
        plant("close the block holding a banner: its handoff rewritten, the banner kept under it",
              rc == 0 and "- Handoff: DONE - rewritten." + tail in text(), out)
        reset(gated_tp.replace(tp_end, "", 1))
        rc, out = go("handoff", "M12.1-TP", "--text", "DONE - written.")
        plant("handoff on a block with no Handoff field and a banner: the field lands at the body's end, above it",
              rc == 0 and "- Status: DONE (2026-01-02)\n- Handoff: DONE - written." + tail in text(), out)

        # --- M0-D23: the trailer starts at the first section line under the last field - a `###`
        # heading, a quote or a rule after a blank - whatever follows it: the next lot's heading, its
        # intro, a closing note, the gate's own fence.  A `###` with fields below it is the block's.
        lot = "\n\n### Lot 0b - the second lot\n\nThe lot's intro line."
        lotted = FIXTURE.replace(tp_end + "\n# Phase A", tp_end + "\n" + banner + lot + "\n\n# Phase A", 1)
        lot_tail = "\n\n" + banner + lot + "\n\n# Phase A"
        reset(lotted)
        rc, out = go("close", "M12.1-TP", "--status", "DONE (2026-01-02)", "--text", "DONE - rewritten.")
        plant("close on a block whose gate is followed by the next lot's ### heading and intro: all kept under "
              "the new handoff", rc == 0 and "- Handoff: DONE - rewritten." + lot_tail in text(), out)
        rc, out, t, arch = stub_tp(lotted)
        plant("stub on it: the gate, the ### heading and the intro stay in the plan under the stub, none archived",
              rc == 0 and "- Full block: plan_archive.md § M12.1-TP" + lot_tail in t and "Lot 0b" not in arch
              and "Commit gate" not in arch and "trailers_kept=1" in out, out)
        reset(lotted)
        rc, out = go("move", "M12.1-D1", "--after", "M12.1-TP")
        plant("move after it: the block goes in above the gate; the gate and the lot heading stay below it",
              rc == 0 and "- Handoff: <placeholder>" + lot_tail in text()
              and "above M12.1-TP's trailer (> **Commit gate" in out, out)
        rc, out = go("move", "M12.1-D1", "--after", "M12.1-T2b")
        plant("move it back: the gate and the lot heading never moved - the plan byte-identical",
              rc == 0 and text() == lotted, out)
        reset(lotted)
        rc, out = go("append", nb, "--after", "M12.1-TP", "--goal", "Second fix")
        plant("append after it: the new block lands above the gate, in the gate's lot, not under the next heading",
              rc == 0 and tp_end + "\n## M12.1-D2 " in text() and "- Handoff: <placeholder>" + lot_tail in text(), out)
        reset(FIXTURE.replace(tp_end + "\n# Phase A", tp_end + lot[1:] + "\n\n# Phase A", 1))
        rc, out = go("handoff", "M12.1-TP", "--text", "DONE - written.")
        plant("a ### heading under the last field with no gate above it: the handoff stops above the heading",
              rc == 0 and "- Handoff: DONE - written." + lot + "\n\n# Phase A" in text(), out)
        note = "\n> **Commit gate (lead) — M12.1 close.** `git push`\n\n---\n\n*Authored by the fixture.*\n"
        reset(FIXTURE + note)
        rc, out = go("close", "M12.1-D1", "--status", "DONE (2026-01-03)", "--text", "DONE - fixed.")
        plant("close on the last block, its gate followed by a rule and a closing line: all three kept",
              rc == 0 and text().endswith("- Handoff: DONE - fixed.\n" + note), out)
        if os.path.exists(archive):
            os.remove(archive)
        rc, out = go("stub", "M12.1-D1", "--by", "M12.1-TP")
        arch = read_text(archive)[0] if os.path.exists(archive) else ""
        plant("stub on it: the gate, the rule and the closing line stay in the plan under the stub, none archived",
              rc == 0 and text().endswith("- Full block: plan_archive.md § M12.1-D1\n" + note)
              and "Authored" not in arch and "trailers_kept=1" in out, out)
        fenced = "> **Commit gate (lead) — Phase 0:** run it:\n\n```bash\ngit push\n```"
        reset(FIXTURE.replace(tp_end + "\n# Phase A", tp_end + "\n" + fenced + "\n\n# Phase A", 1))
        rc, out = go("handoff", "M12.1-TP", "--text", "DONE - written.")
        plant("a gate followed by its own fence at column 0: the handoff stops above the gate, the fence kept",
              rc == 0 and "- Handoff: DONE - written.\n\n" + fenced + "\n\n# Phase A" in text(), out)
        own = "### The widget's own context\nA line of the block's own.\n"
        owned = FIXTURE.replace("- Deliver: widget.py\n", "- Deliver: widget.py\n" + own, 1)
        reset(owned)
        rc, out = go("handoff", "M12.1-T1", "--text", "DONE - rewritten.")
        plant("a block's own ### with its fields below it: the block's - its Handoff replaced, the ### in place",
              rc == 0 and "- Deliver: widget.py\n" + own + "- Verify:" in text()
              and "- Handoff: DONE - rewritten." in text() and "widget.py exists" not in text(), out)
        reset(owned)
        if os.path.exists(archive):
            os.remove(archive)
        rc, out = go("stub", "M12.1-T1", "--by", "M12.1-TP")
        arch = read_text(archive)[0] if os.path.exists(archive) else ""
        plant("stub on it: the own ### archived with its block, none of it left in the plan",
              rc == 0 and own in arch and "own context" not in text() and "trailers_kept=0" in out, out)
        mid = "> **Ordering note:** between two fields, the block's own."
        between = FIXTURE.replace("- Status: DONE (2026-01-02)\n" + tp_end, "- Status: DONE (2026-01-02)\n- Carried "
                                  "flags: · [M12.1-T1, 2026-01-01] one\n\n" + mid + "\n\n" + tp_end, 1)
        reset(between)
        rc, out = go("flag", "M12.1-TP", "two", "--from", "M12.1-T1")
        plant("flag on a field with a quote after a blank below it: the entry lands on the field, the quote untouched",
              rc == 0 and "- Carried flags: · [M12.1-T1, 2026-01-01] one · [M12.1-T1, " in text()
              and "\n" + mid + "\n" in text(), out)
        rc, out, t, arch = stub_tp(between)
        plant("stub: a quote between two fields is the block's - archived with it, the stub's handoff line read",
              rc == 0 and mid in arch and mid not in t and "- Handoff (one line): DONE - nothing to report." in t, out)

        # --- register ----------------------------------------------------------------------------
        reset()
        rc, out = go("register", "--set", "Next task=M12.1-T2b", "--set", "Counters=T=2 · D=1 · V=1 · TC=0",
                     "--set", "Awaiting lead=none")
        t = text()
        check("register: rows rewritten in place, a value with `=` round-trips, a new key appended and named",
              rc == 0 and "- Next task: M12.1-T2b" in t and "- Counters: T=2 · D=1 · V=1 · TC=0" in t
              and t.count("- Awaiting lead: none") == 1 and "appended=1" in out and "Awaiting lead" in out, out)
        reset()
        rc, out = go("register", "--set", "D=1")
        check("register --set D=1 is refused: it must not eat the `- D:T:` line",
              rc == 1 and text() == FIXTURE, out)
        rc, out = go("register", "--set", "D:T=builder - milestone 1/1")
        check("... and the whole label `D:T` is accepted", rc == 0 and "- D:T: builder - milestone 1/1" in text(), out)
        for kv in ("=x", "K" * 65 + "=x", "-Next=x", "Next *task*=x", "Next `task`=x", "Next task: a=b",
                   "Loop (count=x", "Loop count)=x", "no equals sign", "Next task=a\nb"):
            untouched("register refuses the malformed pair %r" % kv, None, ["register", "--set", kv])
        untouched("register: one malformed pair refuses the whole call", None,
                  ["register", "--set", "Next task=M12.1-T2b", "--set", "bogus-pair"])

        # --- writes that keep the plan whole: L-19 mixed endings, L-20 continuation lines, L-26 the closing
        #     rule, L-25 the title's dots (M1-T38d) --------------------------------------------------------
        def raw_of(p):
            with open(p, "rb") as fh:
                return fh.read()

        def drop(*ps):
            for p in ps:
                if os.path.exists(p):
                    os.remove(p)             # a mixed file is never rewritten - not even by reset()

        mixed_plan = FIXTURE.replace("- Next task: M12.1-T2a\n", "- Next task: M12.1-T2a\r\n", 1).encode("utf-8")
        mixed_arch = "# Archived plan blocks\r\n\nan old block\n".encode("utf-8")
        nb2 = os.path.join(root, "newblock2.md")
        write_text(nb2, NEWBLOCK, "\n")
        write_text(os.path.join(root, "fl.txt"), "flag text", "\n")
        refused_calls = (("status", ["status", "M12.1-T2a", "IN PROGRESS"]),
                         ("close", ["close", "M12.1-T2a", "--status", "DONE", "--text", "x"]),
                         ("handoff", ["handoff", "M12.1-T2a", "--text", "x"]),
                         ("flag", ["flag", "M12.1-T2b", "x", "--from", "M12.1-T2a"]),
                         ("append", ["append", nb2, "--after", "M12.1-T2a"]),
                         ("file-d", ["file-d", nb2, "--above", "M12.1-T2b"]),
                         ("move", ["move", "M12.1-T2b", "--after", "M12.1-D1"]),
                         ("stub", ["stub", "M12.1-T1", "--by", "M12.1-T2a"]),
                         ("register", ["register", "--set", "Next task=M12.1-T2b"]))
        bad, shown = [], ""
        for name, args in refused_calls:
            drop(path, archive)
            for p, raw in ((path, mixed_plan), (archive, mixed_arch)):
                with open(p, "wb") as fh:
                    fh.write(raw)
            rc, out = go(*args)
            if rc != 1 or "mixes CRLF and LF" not in out or raw_of(path) != mixed_plan or raw_of(archive) != mixed_arch:
                bad.append(name)
                shown = out
        plant("L-19: each of the %d write calls on a plan mixing CRLF and LF is refused, the plan and its archive "
              "byte for byte as they were%s" % (len(refused_calls), " - not so: " + ", ".join(bad) if bad else ""),
              not bad, shown)
        drop(path, archive)
        with open(path, "wb") as fh:
            fh.write(mixed_plan)
        rc, out = go("lint")
        check("L-19: ... and lint still reads that plan", rc == 0 and "blocks=5" in out and raw_of(path) == mixed_plan, out)
        drop(path, archive)
        with open(path, "wb") as fh:
            fh.write(mixed_plan)
        rc, out = go("stub", "M12.1-T1", "--by", "M12.1-T2a")
        plant("L-19: a stub on a mixed plan over a clean archive is refused before the archive is touched - none "
              "is created", rc == 1 and "mixes CRLF and LF" in out and raw_of(path) == mixed_plan
              and not os.path.exists(archive), out)
        drop(path, archive)
        reset()
        with open(archive, "wb") as fh:
            fh.write(mixed_arch)
        rc, out = go("stub", "M12.1-T1", "--by", "M12.1-T2a")
        plant("L-19: a stub into an archive mixing CRLF and LF is refused, the archive and the plan unchanged",
              rc == 1 and "mixes CRLF and LF" in out and raw_of(archive) == mixed_arch and text() == FIXTURE, out)
        drop(archive)
        reset(FIXTURE.replace("- Loop count: not measured\n", "- Loop count: not measured\n\n---\n", 1))
        rc, out = go("register", "--set", "Awaiting lead=none")
        plant("L-26: `row_under_the_closing_rule` - a new register key lands after the last row, above the `---` "
              "closing the Pipeline state, never under it",
              rc == 0 and "- Loop count: not measured\n- Awaiting lead: none\n\n---\n\n# Phase 0" in text(), out)
        reset(FIXTURE.replace("- Loop count: not measured\n", "- Loop count: not measured\n\n***\n", 1))
        rc, out = go("register", "--set", "Awaiting lead=none")
        check("L-26: ... a `***` closes the section the same way",
              rc == 0 and "- Loop count: not measured\n- Awaiting lead: none\n\n***\n" in text(), out)
        cont = FIXTURE.replace("- Loop count: not measured\n",
                               "- Loop count: not measured,\n  a second line\n\tand a third\n", 1)
        reset(cont)
        rc, out = go("register", "--set", "Loop count=3 loops")
        t = text()
        plant("L-20: register --set rewrites a row together with its indented continuation lines - none left behind, "
              "its neighbours kept",
              rc == 0 and "- Loop count: 3 loops\n\n# Phase 0" in t and "second line" not in t
              and "and a third" not in t and "- D:T: builder - milestone 0/0" in t, out)
        reset(cont)
        rc, out = go("close", "M12.1-T2a", "--status", "DONE", "--text", "Done: the widget.",
                     "--set", "Loop count=4 loops")
        t = text()
        check("L-20: close --set rewrites it the same way", rc == 0 and "- Loop count: 4 loops\n\n# Phase 0" in t
              and "second line" not in t and "and a third" not in t, out)
        reset(FIXTURE)
        for label, title, want in (
                ("a bare `\u00b7` (`B\u00b7S`) stays in the Flow goal, never cut at it", "Compare B\u00b7S side by side",
                 "Compare B\u00b7S side by side"),
                ("a spaced one (`S \u00b7 SC`) stays in it, never cut at the first ` \u00b7 `",
                 "Compare S \u00b7 SC side by side", "Compare S \u00b7 SC side by side")):
            reset()
            dots = os.path.join(root, "dots.md")
            write_text(dots, NEWBLOCK.replace("M12.1-D2 \u00b7 Debug the second seam", "M12.1-T2d \u00b7 " + title), "\n")
            rc, out = go("append", dots, "--after", "M12.1-T2b")
            plant("L-25: append with no --goal: " + label,
                  rc == 0 and "| M12.1-T2d | %s | AFTER M12.1-T2b |" % want in text(), out)
        reset()
        write_text(dots, NEWBLOCK.replace("M12.1-D2 \u00b7 Debug the second seam", "M12.1-T2d \u00b7 Plain title"), "\n")
        rc, out = go("append", dots, "--after", "M12.1-T2b")
        check("L-25: ... and a plain title is the goal as before", rc == 0 and "| M12.1-T2d | Plain title | AFTER" in text(), out)
        reset()
        rc, out = go("append", dots, "--after", "M12.1-T2b", "--goal", "Given goal")
        check("L-25: ... --goal still wins", rc == 0 and "| M12.1-T2d | Given goal |" in text(), out)
        reset()

        # --- lint: every rule planted and shown red ------------------------------------------------
        def red(label, mutated, want, *extra):
            reset(mutated)
            rc, out = go("lint", *extra)
            plant(label, rc == 1 and want in out, out)

        red("a Flow row's state off its block", FIXTURE.replace("| TODO | M12.1-T2b |", "| DONE | M12.1-T2b |", 1),
            "Flow row M12.1-T2b says")
        red("a Flow row's date off its open block",
            FIXTURE.replace("- Status: TODO\n- Deliver: widget.py grows", "- Status: IN PROGRESS (2026-01-02 09:00)\n"
                            "- Deliver: widget.py grows", 1).replace("| TODO | M12.1-T2a |", "| IN PROGRESS (2026-01-05 09:00) | M12.1-T2a |", 1),
            "date 2026-01-05 disagrees")
        red("a run tag inside a fence", FIXTURE.replace("     python3 widget.py --check\n",
                                                        "     [ALREADY RUN - PASS] python3 widget.py --check\n", 1),
            "run tag inside a fenced block")
        red("a block without a Flow row", FIXTURE + "\n## M12.1-T4 · Orphan · **BUILD** · (LAST)\n- Status: TODO\n",
            "block M12.1-T4 has no Flow row")
        red("a Flow row without a block", FIXTURE.replace("| TODO | M12.1-D1 |", "| TODO | M12.1-D9 | x | x | x |\n| TODO | M12.1-D1 |", 1),
            "Flow row M12.1-D9")
        red("a first line that is not `- Status:`", FIXTURE.replace("- Status: TODO\n- Deliver: widget.py grows",
                                                                   "- Deliver: x\n- Status: TODO\n- Deliver: widget.py grows", 1),
            "M12.1-T2a: first line is not")
        red("a heading with no blank line above", FIXTURE.replace("\n\n## M12.1-D1", "\n## M12.1-D1", 1),
            "M12.1-D1: heading not preceded")
        red("a duplicate id", FIXTURE + "\n## M12.1-D1 · Duplicate · **BUILD** · (LAST)\n- Status: TODO\n", "duplicate id M12.1-D1")
        red("a status off §3.3's closed set (a stall in prose)",
            FIXTURE.replace("- Status: TODO\n- Deliver: widget.py grows", "- Status: TODO — BLOCKED on the lead\n"
                            "- Deliver: widget.py grows", 1).replace("| TODO | M12.1-T2a |", "| TODO — BLOCKED on the lead | M12.1-T2a |", 1),
            "M12.1-T2a: 'TODO — BLOCKED on the lead'")
        red("an open block in another language (`À FAIRE`)",
            FIXTURE.replace("- Status: TODO\n- Deliver: widget.py grows", "- Status: À FAIRE\n- Deliver: widget.py grows", 1),
            "M12.1-T2a: 'À FAIRE' is off")
        red("an open block in bold (`**TODO**`)",
            FIXTURE.replace("- Status: TODO\n- Deliver: widget.py grows", "- Status: **TODO**\n- Deliver: widget.py grows", 1),
            "M12.1-T2a: '**TODO**' is off")
        red("an open block deferred in bold, with notes",
            FIXTURE.replace("- Status: TODO\n- Created by: M12.1-TP", "- Status: **DEFERRED (wake: the lead)** - parked\n"
                            "- Created by: M12.1-TP", 1).replace("| TODO | M12.1-D1 |", "| DEFERRED (wake: the lead) | M12.1-D1 |", 1),
            "M12.1-D1: '**DEFERRED (wake: the lead)** - parked' is off")
        red("a block in a word no state starts (`OPEN (…)`) is held to the rules",
            FIXTURE.replace("- Status: TODO\n- Deliver: `widget.py` grows", "- Status: OPEN (2026-01-02)\n- Deliver: `widget.py` grows", 1),
            "M12.1-T2b: 'OPEN (2026-01-02)' is off")
        red("a Status line outranks the heading: a TODO block whose heading says DONE",
            FIXTURE.replace("## M12.1-T2a · Extend the widget · **BUILD** · (AFTER M12.1-T1)\n- Status: TODO\n",
                            "## M12.1-T2a · Extend the widget · **BUILD** · **DONE (2026-01-02)**\n- Status: TODO - later\n", 1)
            .replace("| TODO | M12.1-T2a |", "| TODO - later | M12.1-T2a |", 1),
            "M12.1-T2a: 'TODO - later': TODO stands alone")
        red("a state word in the title is no state: a block with no Status line is held to the rules",
            FIXTURE.replace("## M12.1-T2a · Extend the widget · **BUILD** · (AFTER M12.1-T1)\n- Status: TODO\n",
                            "## M12.1-T2a · DONE when the seam opens · **BUILD** · (AFTER M12.1-T1)\n", 1),
            "M12.1-T2a: first line is not `- Status:`")
        red("a type that disagrees with the id", FIXTURE.replace("## M12.1-T2a · Extend the widget · **BUILD**",
                                                                "## M12.1-T2a · Extend the widget · **CHECK**", 1),
            "M12.1-T2a: typed **CHECK**, but its id makes it BUILD")
        moved = FIXTURE.replace("     Pass: the seam prints OK.\n", "").replace(
            "     Pass: GO, 0 failed.\n", "     Pass: GO, 0 failed.\n     Pass: the seam prints OK.\n", 1)
        red("a `Verify:` fence whose Pass: moved into the fence before it", moved,
            "M12.1-T2b: the `Verify:` fence at line %d has no Pass: line" % moved.split("\n").index("     python3 widget.py --seam"))
        red("a `Verify:` fence whose Pass:/Fail: sit inside the fence, not after it",
            FIXTURE.replace("     python3 widget.py --fixed\n     ```\n     Pass: GO.\n     Fail: NO-GO.\n",
                            "     python3 widget.py --fixed\n     Pass: GO.\n     Fail: NO-GO.\n     ```\n", 1),
            "M12.1-D1: the `Verify:` fence at line")
        red("a `Verify:` fence whose Pass:/Fail: sit above it",
            FIXTURE.replace("  [NOT RUN - for you]\n  1. ```\n     python3 widget.py --fixed\n     ```\n     Pass: GO.\n     Fail: NO-GO.\n",
                            "  Pass: GO.\n  Fail: NO-GO.\n  [NOT RUN - for you]\n  1. ```\n     python3 widget.py --fixed\n     ```\n", 1),
            "M12.1-D1: the `Verify:` fence at line")
        first = FIXTURE.split("\n").index("     python3 widget.py --check")
        red("the first of two fences without its own pair: the FAIL names the first fence's line",
            FIXTURE.replace("     Pass: GO, 0 failed.\n     Fail: NO-GO.\n", "", 1),
            "the `Verify:` fence at line %d has no Pass:/Fail:" % first)
        fat = FIXTURE.replace("## Rules\n", "## Rules\n" + "filler\n" * 40, 1)
        red("a header over budget with no TODO TC<n>", fat, "no TODO TC<n> block", "--budget-header", "30",
            "--tc-margin", "0")
        tc = "\n## M12.1-TC · Contract · **PLAN** · (AFTER M12.1-D1)\n- Status: TODO\n"
        red("... a TODO bare `TC` (the contract) does not discharge it",
            fat.replace("| TODO | M12.1-D1 |", "| TODO | M12.1-TC | c | x | PLAN |\n| TODO | M12.1-D1 |", 1) + tc,
            "no TODO TC<n> block", "--budget-header", "30", "--tc-margin", "0")
        reset(fat.replace("| TODO | M12.1-D1 |", "| TODO | M12.1-TC1 | c | x | MOVE |\n| TODO | M12.1-D1 |", 1)
              + tc.replace("M12.1-TC ·", "M12.1-TC1 ·").replace("**PLAN**", "**MOVE**"))
        rc, out = go("lint", "--budget-header", "30", "--tc-margin", "0")
        check("... a TODO TC1 (a compaction) discharges it: lint GO", rc == 0, out)
        # §11 (v12.2): no TC<n> is owed until a budget is passed by more than the margin, 100 lines by default
        wide = FIXTURE.replace("## Rules\n", "## Rules\n" + "filler\n" * 140, 1)
        reset(wide)
        rc, out = go("lint", "--budget-header", "0", "--tc-margin", "0")
        m = re.search(r"header (\d+) > 0 \+ 0 and no TODO TC<n> block", out)
        size = int(m.group(1)) if m else 0
        check("... the wide header's size, read from lint's own FAIL line", size > 140, out)
        reset(wide)
        rc, out = go("lint", "--budget-header", str(size - 100))
        check("... a header 100 lines over its budget, the default margin's edge: lint GO", rc == 0, out)
        red("a header 101 lines over its budget with no TODO TC<n>", wide,
            "header %d > %d + 100 and no TODO TC<n> block" % (size, size - 101), "--budget-header", str(size - 101))
        red("a Pipeline state over budget with no TODO TC<n>", FIXTURE, "Pipeline state 6 > 2 + 0", "--budget-pipeline", "2",
            "--tc-margin", "0")
        reset()
        rc, out = go("lint", "--budget-pipeline", "2", "--tc-margin", "4")
        check("... a Pipeline state within its budget and margin (6 <= 2 + 4): lint GO", rc == 0, out)
        red("a Pipeline state past its budget and margin with no TODO TC<n>", FIXTURE, "Pipeline state 6 > 2 + 3",
            "--budget-pipeline", "2", "--tc-margin", "3")
        shutil.rmtree(os.path.join(mdir, "images"))
        red("images/ missing beside the plan", FIXTURE, "missing %s/" % os.path.join(mdir, "images"))
        write_text(os.path.join(mdir, "images"), "not a directory\n", "\n")
        red("images a plain file", FIXTURE, "exists but is not a directory")
        os.unlink(os.path.join(mdir, "images"))
        os.makedirs(os.path.join(mdir, "images"))
        empty = os.path.join(mdir, "m12e_implementation_plan.md")
        write_text(empty, "# empty\n\n## Flow\n\n## Rules\n\n## Superseded\n\n## Repo facts\n\n## Pipeline state\n", "\n")
        rc, out = run(["--plan", empty, "lint"])
        plant("a plan with zero blocks", rc == 1 and "no task blocks" in out, out)
        reset(FIXTURE.replace("## M12.1-T2a · Extend the widget · **BUILD**", "## M12.1-T2a · Extend the widget · **JUDGE**", 1)
              .replace("- Deliver: widget.py grows a seam", "- Deliver: widget.py grows a seam\n\n````markdown\n"
                       "## M12.1-D<n> · a template · **BUILD**\n- Status: TODO\n```\n````", 1))
        rc, out = go("lint")
        check("never flagged: a pre-v12 word (**JUDGE** on a T); a heading inside a fence is no block, and a "
              "shorter fence line inside closes nothing",
              rc == 0 and "blocks=5" in out, out)

        # --- lint: an old plan read as history (the lead at M0-TA2a: "Strict on open blocks only") ----
        def hist(label, mutated, n, *want):
            reset(mutated)
            rc, out = go("lint")
            check("read as history, GO: " + label, rc == 0 and "history=%d " % n in out and all(w in out for w in want), out)

        tp_st, t1_st = "- Status: DONE (2026-01-02)\n- Handoff: DONE - nothing", "- Status: DONE (2026-01-02)\n- Deliver: widget.py\n"
        hist("a finished block in bold with notes, another in the plan's own language (`TERMINÉ`)",
             FIXTURE.replace(tp_st, "- Status: **DONE (2026-01-02)** - notes kept\n- Handoff: DONE - nothing", 1)
             .replace(t1_st, "- Status: TERMINÉ (2026-01-02)\n- Deliver: widget.py\n", 1),
             2, "HISTORY: 2 finished block(s) a v12 check would refuse", "M12.1-TP · M12.1-T1")
        hist("a bare `DONE`, and a Status on a finished block's second line",
             FIXTURE.replace(tp_st, "- Status: DONE\n- Handoff: DONE - nothing", 1)
             .replace(t1_st, "- Created by: M12.1-TP\n" + t1_st, 1), 2)
        hist("an old stub: its state in the heading, no Status line",
             FIXTURE.replace("**JUDGE** · (FIRST)\n- Status: DONE (2026-01-02)\n", "**JUDGE** · **DONE (2026-01-02)**\n", 1), 1)
        hist("a finished block with a fence and no Pass/Fail, a type off its id, its heading glued to the line above",
             FIXTURE.replace("# Phase A - build\n\n## M12.1-T1 · Open the widget · **BUILDER**",
                             "# Phase A - build\n## M12.1-T1 · Open the widget · **CHECK**", 1)
             .replace("- Verify: `python3 widget.py --selftest` - Pass: GO · Fail: otherwise.\n",
                      "- Verify:\n  ```\n  python3 widget.py --selftest\n  ```\n", 1), 1)
        hist("a finished block's Flow row off its date, another with no row",
             FIXTURE.replace("| DONE (2026-01-02) | M12.1-T1", "| DONE (2026-01-05) | M12.1-T1", 1)
             .replace("| DONE (2026-01-02) | M12.1-TP | Red-team the plan | FIRST | JUDGE |\n", "", 1), 2)
        table = FIXTURE[FIXTURE.index("| Status | Task |"):FIXTURE.index("\n\n## Rules")]
        prose = FIXTURE.replace(table, "The blocks run top to bottom; M12.1-D1 waits on M12.1-T2a.", 1)
        hist("a prose Flow: no block needs a row", prose, 0, "flow=prose", "the Flow is prose, no table")
        hist("a phase table", FIXTURE.replace(table, "| # | Phase | Tasks |\n|---|---|---|\n| 0 | gates | TP |\n"
                                                     "| A | build | T1 to D1 |", 1), 0, "flow=phase-table")
        hist("no `## Flow` at all", FIXTURE.replace("## Flow\n" + table + "\n\n", "", 1), 0, "flow=none")
        gated = FIXTURE.replace("| TODO | M12.1-T2a |", "|  | [commit gate] |  |  |  |\n| ⛔ | ⛔ |  |  |  |\n| TODO | M12.1-T2a |", 1)
        hist("gate rows in a per-task table name no block", gated, 0, "flow=per-task", "2 Flow row(s) name no block")
        red("a per-task table with gate rows stays per-task: an open block without a row is refused",
            gated.replace("| TODO | M12.1-D1 | Debug the widget seam | AFTER T2a | BUILD |\n", "", 1),
            "block M12.1-D1 has no Flow row")
        reset(prose)
        rc, out = go("append", nb, "--after", "M12.1-T2a", "--goal", "Second fix")
        t = text()
        check("append on a prose Flow: the block, its type and counter, no row",
              rc == 0 and "## M12.1-D2 · Debug the second seam · **BUILD**" in t and "D=2" in t
              and "| M12.1-D2" not in t and "flow_row=none" in out, out)
        rc, out = go("status", "M12.1-T2b", "DONE (2026-01-03)")
        check("status on a prose Flow: the Status line alone",
              rc == 0 and "- Status: DONE (2026-01-03)\n- Deliver: `widget.py` grows" in text() and "flow=prose" in out, out)

        # --- lint: the id table's new rows, and a pre-v12 id's kept kind -----------------------------
        want = {"TD": ("BUILD",), "TDa": ("BUILD",), "TD2": ("BUILD",), "TE": ("BUILD",), "TE2": ("BUILD",),
                "TEa": ("BUILD",), "TE-demo": ("BUILD",), "TDOC": None, "TDoc": None, "TEST": None,
                "TE-V12": ("PLAN", "MOVE"), "Vf": ("CHECK",), "V2": ("CHECK",)}
        got = {t: (id_type("M1-" + t) or (None,))[0] for t in want}
        check("§0's id table: TD, its splits and a TE suffix BUILD - never TDOC, TEST or TE-V<N>; a split V (`Vf`) CHECK",
              got == want, str(got))
        td = os.path.join(root, "td.md")
        write_text(td, NEWBLOCK.replace("M12.1-D2 · Debug the second seam", "M12.1-TD · Show the widget"), "\n")
        reset(FIXTURE.replace("TC=0", "TC=0 · TD=0", 1))
        rc, out = go("append", td, "--after", "M12.1-T2a")
        check("append a `TD` with no type: **BUILD** written, `TD=1`",
              rc == 0 and "## M12.1-TD · Show the widget · **BUILD** · (raised by M12.1-T1)" in text() and "TD=1" in text(), out)
        tv = (FIXTURE.replace("| TODO | M12.1-D1 |", "| TODO | M12.1-TV | Verify the widget | AFTER D1 | JUDGE |\n| TODO | M12.1-D1 |", 1)
              + "\n## M12.1-TV · Verify the widget · **CHECK · JUDGE** · (AFTER M12.1-D1)\n- Status: TODO\n")
        kept_line = "- Kind kept: M12.1-TV = CHECK (the plan's verification gate)\n"
        red("an open `TV` tagged CHECK with no `Kind kept:` line", tv, "M12.1-TV: typed **CHECK · JUDGE**, but its id makes it BUILD")
        reset(tv.replace("- One widget, one seam.\n", "- One widget, one seam.\n" + kept_line, 1))
        rc, out = go("lint")
        check("... GO once Repo facts keep its kind: `Kind kept: M12.1-TV = CHECK (...)`", rc == 0 and "history=0 " in out, out)
        red("... the same line under Rules keeps nothing (Repo facts only)",
            tv.replace("Header budget: 600 / 60.\n", "Header budget: 600 / 60.\n" + kept_line, 1),
            "M12.1-TV: typed **CHECK · JUDGE**, but its id makes it BUILD")
        red("... a tag off the kept kind",
            tv.replace("**CHECK · JUDGE** · (AFTER", "**PLAN · JUDGE** · (AFTER", 1).replace(
                "- One widget, one seam.\n", "- One widget, one seam.\n" + kept_line, 1),
            "M12.1-TV: typed **PLAN · JUDGE**, but its Repo facts keep it CHECK")

        # --- the budgets off the Rules (L-1, L-7) --------------------------------------------------
        rule = "Header budget: 600 / 60."
        reset(FIXTURE.replace(rule, "Header budget: 10 / 60.", 1))
        rc, out = go("lint", "--tc-margin", "0")           # the default margin (100) would hide it
        plant("the Rules' `Header budget: 10 / 60.` binds lint with no flag - the header over it, no TODO TC<n>: red",
              rc == 1 and "> 10 + 0 and no TODO TC<n> block" in out and "budgets=Rules" in out, out)
        rc, out = go("lint")
        check("... the margin (100) still carries it: lint GO, read off the Rules", rc == 0 and "/10 · pipeline=6/60 · budgets=Rules" in out, out)
        rc, out = go("lint", "--budget-header", "600")
        check("... a flag outranks its half, the other half still the Rules'",
              rc == 0 and "/600 · pipeline=6/60 · budgets=flag/Rules" in out, out)
        rc, out = go("lint", "--budget-header", "600", "--budget-pipeline", "60")
        check("... both flags: budgets=flag", rc == 0 and "budgets=flag" in out and "budgets=flag/" not in out, out)
        reset(FIXTURE.replace(rule, "**Header budget: 9999 / 2** - the 600 waived here.", 1))
        rc, out = go("header")
        plant("`header` reads a bold Rules line: the header under 9999 passes, the Pipeline state over 2 is red",
              rc == 1 and "/ 9999 lines" in out and "Pipeline state 6 > budget 2" in out and "FAIL: header" not in out, out)
        reset(FIXTURE.replace(rule, "Header budget: 700.", 1))
        rc, out = go("header")
        check("... a line with no pipeline figure: that half the default (budgets=Rules/default)",
              rc == 0 and "/700 · pipeline=6/60 · budgets=Rules/default" in out, out)
        reset(FIXTURE.replace(rule + "\n", "", 1))
        rc, out = go("header")
        check("... no Rules line: §A.1's 600 / 60 (budgets=default)", rc == 0 and "/600 · pipeline=6/60 · budgets=default" in out, out)
        fenced = "```\nHeader budget: 9999 / 2\n```\n"
        reset(FIXTURE.replace(rule, fenced + rule, 1))
        rc, out = go("header")
        plant("a fenced example before the real line: the real line is read (600 / 60), not the example's 9999 / 2",
              rc == 0 and "/600 · pipeline=6/60 · budgets=Rules" in out and "9999" not in out, out)
        reset(FIXTURE.replace(rule + "\n", fenced, 1))
        rc, out = go("header")
        check("... a fenced example and no real line: budgets=default", rc == 0 and "budgets=default" in out and "9999" not in out, out)

        # --- the plan's size against §2.4's mark (M1-D24): counted on `header` and `lint`, a warning past it ---
        def padded(n):
            pad = n - FIXTURE.count("\n")
            return FIXTURE + "".join("padding line %d\n" % i for i in range(pad))
        for n, over in ((PLAN_MARK - 1, 0), (PLAN_MARK, 0), (PLAN_MARK + 1, 1)):
            reset(padded(n))
            rc, out = go("lint")
            want = "plan=%d/%d" % (n, PLAN_MARK)
            plant("a plan of %d lines against the mark %d: `%s` on lint's counts line, %s" % (
                      n, PLAN_MARK, want, "the §2.4 warning once, still GO" if over else "no §2.4 warning"),
                  rc == 0 and want in out and out.count("(§2.4)") == over, out)
            rc, out = go("header")
            check("... `header` prints `%s` and never warns" % want, "pipeline=6/60 · budgets=Rules · " + want in out and "WARN" not in out
                  and rc == 0, out)
        reset()
        rc, out = go("lint")
        check("... the fixture as it stands (%d lines): plan=%d/%d, no warning" % (FIXTURE.count("\n"), FIXTURE.count("\n"), PLAN_MARK),
              "plan=%d/%d" % (FIXTURE.count("\n"), PLAN_MARK) in out and "(§2.4)" not in out, out)

        # --- lint: the authoring warnings (open blocks) --------------------------------------------
        big = "milestones/m12/reports/big_reference.md"     # named as a plan names it: repo-relative, `/` (L-21)
        write_text(os.path.join(root, *big.split("/")), "x\n" * (READ_CAP + 100), "\n")
        reset(FIXTURE.replace("- Deliver: widget.py grows a seam", "- Read: this file + %s\n- Deliver: widget.py grows a seam" % big, 1))
        rc, out = go("lint")
        check("WARN: a `Read:` naming a file over %d lines whole" % READ_CAP,
              rc == 0 and "M12.1-T2a: `Read:` names %s whole (%d lines" % (big, READ_CAP + 100) in out, out)
        plant("... the warning names the token whole (repo-relative, `/`), never its basename alone",
              "names %s whole" % os.path.basename(big) not in out, out)
        reset(FIXTURE.replace("- Deliver: widget.py grows a seam", "- Read: this file + %s §2\n- Deliver: widget.py grows a seam" % big, 1))
        rc, out = go("lint")
        check("... and none when it names a section", rc == 0 and "`Read:` names" not in out, out)
        rep = "- Adversarial: the seam may leak under load - measure it twice with the probe"
        three = FIXTURE
        for anchor in ("- Deliver: widget.py grows a seam", "- Deliver: `widget.py` grows its second half", "- Deliver: the fix in"):
            three = three.replace(anchor, rep + "\n" + anchor, 1)
        reset(three)
        rc, out = go("lint")
        check("WARN: a line repeated in three open blocks", rc == 0 and "a line in 3 blocks (M12.1-T2a · M12.1-T2b · M12.1-D1)" in out, out)
        reset(three.replace(rep + "\n- Deliver: the fix in", "- Deliver: the fix in", 1))
        rc, out = go("lint")
        check("... and none for two", rc == 0 and "a line in" not in out, out)
        d1 = "- Deliver: the fix in `widget.py` → Verify 1"
        reset(FIXTURE.replace(d1, d1 + " · a runbook page", 1))
        rc, out = go("lint")
        check("WARN: a `Deliver:` item no Verify step names", rc == 0 and "no Verify step names" in out and "M12.1-D1 1" in out, out)
        reset(FIXTURE.replace(d1, d1 + " · a runbook page → none — prose", 1))
        rc, out = go("lint")
        check("... and none once it is mapped", rc == 0 and "no Verify step names" not in out, out)
        # the strict map (L-29): three rules' cases red under the loose rule, two guards green under both
        t2b = "- Deliver: `widget.py` grows its second half → Verify 1, 2"
        for label, deliver, want in (
                ("only `→ Verify <n>` or `→ none — <why>` maps: not a bare arrow, an arrow in a code span, "
                 "a file the Verify runs, or `none —` with no arrow",
                 t2b + " · an exact tie → `\"tie\"` · the runbook quotes `→ Verify 1` · `widget.py` stays importable"
                 " · a changelog line, none — prose", "M12.1-T2b 4"),
                ("`→ Verify 9` on a two-step block, or a range past its last step, names no step it has",
                 "- Deliver: `widget.py` grows → Verify 9 · its seam → Verify 2–3", "M12.1-T2b 2"),
                ("a block id (`M12.1-V8`) is no map",
                 "- Deliver: `widget.py` grows, the check of M12.1-V8", "M12.1-T2b 1")):
            reset(FIXTURE.replace(t2b, deliver, 1))
            rc, out = go("lint")
            plant("WARN: " + label, rc == 0 and want in out, out)
        for label, deliver in (
                ("a range `→ Verify 1–2` and an `and` list `→ Verify 1 and 2` are maps, like the list `→ Verify 1, 2`",
                 "- Deliver: `widget.py` grows → Verify 1–2 · its seam → Verify 1 and 2"),
                ("`; ` and ` · ` inside a code span split nothing: a quoted literal stays one item",
                 "- Deliver: the seam prints `ok; 2 rows` → Verify 2 · the check prints `3 passed · 0 failed` → Verify 1")):
            reset(FIXTURE.replace(t2b, deliver, 1))
            rc, out = go("lint")
            check("... " + label, rc == 0 and "no Verify step names" not in out, out)
        reset(FIXTURE.replace("- Status: TODO\n" + t2b, "- Status: DONE (2026-01-03)\n- Deliver: `widget.py` grows → Verify 9", 1))
        rc, out = go("lint")
        check("... a finished block is history, and a bad map warns, never fails: `→ Verify 9` on a DONE block warns nothing",
              rc == 0 and "no Verify step names" not in out, out)
        reset(FIXTURE.replace(t2b, "- Deliver: `widget.py` grows → Verify 9", 1))
        rc, out = go("lint")
        check("... and on an open block it is a warning, exit 0", rc == 0 and "=== GO ===" in out and "M12.1-T2b 1" in out, out)

        # --- the ladder and the rating (v12.1, §0, §3.2) ---------------------------------------------
        rung_cases = {"Sonnet 5.5, medium": ("Sonnet 5.5", "medium", ()),
                      "gpt-5.5-codex, high (gate, usual)": ("gpt-5.5-codex", "high", ("gate", "usual")),
                      "Model X, Turbo, none": ("Model X, Turbo", "none", ()), "Auto, balanced": ("Auto", "balanced", ()),
                      "Opus 5.5": None, "(AFTER M1-T1, M1-T2)": None, "**DONE (2026-01-02, x)**": None}
        got = {k: parse_rung(k) for k in rung_cases}
        check("a rung parses whole: a dot, a hyphen or a comma in the model (`Sonnet 5.5`, `gpt-5.5-codex`, "
              "`Model X, Turbo`), `none` and Auto's tier as levels; an order clause or a stub's state is no rung",
              got == rung_cases, str(got))
        head_cases = {
            "## M1-T1 · t · **BUILD** · Sonnet 5.5, medium · switch · (AFTER M1-T0)": ("Sonnet 5.5, medium", True),
            "## M1-T1 · t · **BUILD** · Sonnet 5.5, medium · (AFTER M1-T0)": ("Sonnet 5.5, medium", False),
            "## M1-T1 · t · **CHECK · JUDGE** · gpt-5.5-codex, high": ("gpt-5.5-codex, high", False),
            "## M1-T1 · the **new** seam · **BUILD** · usual rung · (AFTER M1-T0)": ("usual rung", False),
            "## M1-T1 · t, with a comma · **BUILD** · (AFTER M1-T0)": (None, False),
            "## M1-T1 · t · **BUILD** · ∥ set-A": (None, False),
            "## M1-T1 · t · **JUDGE** · **DONE (2026-01-02)**": (None, False),
            "## M1-T1 · t · **BUILD** · Opus 5.5, max (gate) · (AFTER M1-T0)": (None, False),
            "## M1-T1 · t · **BUILD** · switch · (AFTER M1-T0)": (None, True),
            "## M1-T1 · t · (AFTER M1-T0)": (None, False)}
        got = {k: heading_rating(k) for k in head_cases}
        check("a heading's rating is the segment after the type tag - never the title, the order clause, `∥ set-X`, "
              "a stub's `**DONE (…)**` or a ladder's `(gate)`; ` · switch` read after it", got == head_cases, str(got))
        check("§0's id table: `TM1` (the rating pass) PLAN; a bare v9 `TM` no id",
              id_type("M1-TM1") == (("PLAN",), "PLAN") and id_type("M1-TM") is None)
        ladder_line = ("Models: Claude Code — Opus 5.5, max (gate) · Sonnet 5.5, medium (usual) · gpt-5.5-codex, high · "
                       "Model X, Turbo, none — strongest first; read 2026-01-01 from the probe and the lead's answer")
        heads = (("**BUILD** · (AFTER M12.1-T1)", "**BUILD** · Sonnet 5.5, medium · (AFTER M12.1-T1)"),
                 ("**BUILDER** · (AFTER M12.1-T2a)", "**BUILDER** · gpt-5.5-codex, high · switch · (AFTER M12.1-T2a)"),
                 ("**BUILD** · (raised by M12.1-TP)", "**BUILD** · Model X, Turbo, none · (raised by M12.1-TP)"))
        laddered = FIXTURE.replace("Intro line.\n", "Intro line.\n" + ladder_line + "\n", 1)
        for old, new in heads:
            laddered = laddered.replace(old, new, 1)
        laddered = laddered.replace("| TODO | M12.1-D1 | Debug the widget seam | AFTER T2a | BUILD |",
                                    "| TODO | M12.1-D1 | Debug the widget seam | AFTER T2a | BUILD |\n"
                                    "| TODO | M12.1-Q1 | Ask the lead | AFTER D1 | LEAD answers |", 1) + (
            "\n## M12.1-Q1 · Question for the lead - the seam · **LEAD answers**\n- Status: TODO\n")
        check("the laddered fixture: the ladder line, every open block rated, a Q with no rating, the finished ones not",
              ladder_line in laddered and all(new in laddered for _, new in heads) and "| M12.1-Q1 |" in laddered
              and "**JUDGE** · (FIRST)" in laddered and "**BUILDER** · (AFTER M12.1-TP)" in laddered)
        reset(laddered)
        rc, out = go("lint")
        check("a laddered plan whose open blocks each carry a rung lints GO, no warning: its unrated finished blocks are "
              "history never rated after the fact (not counted), its Q carries none",
              rc == 0 and "ladder=4 rungs" in out and "warnings=0" in out and "history=0 " in out, out)
        crlf_l = os.path.join(mdir, "m12l_implementation_plan.md")
        write_text(crlf_l, laddered, "\r\n")
        rc, out = run(["--plan", crlf_l, "lint"])
        check("... the same plan with CRLF line endings: GO, the ladder read", rc == 0 and "ladder=4 rungs" in out, out)
        t2a_rated = "**BUILD** · Sonnet 5.5, medium · (AFTER M12.1-T1)"
        red("an open block with no rating, once the plan has a ladder: red, the ladder's words printed",
            laddered.replace(t2a_rated, "**BUILD** · (AFTER M12.1-T1)", 1),
            "M12.1-T2a: no rating after its type tag - write one rung of the ladder there: Opus 5.5, max (gate) · "
            "Sonnet 5.5, medium (usual)")
        write_text(crlf_l, laddered.replace(t2a_rated, "**BUILD** · (AFTER M12.1-T1)", 1), "\r\n")
        rc, out = run(["--plan", crlf_l, "lint"])
        plant("... the same plant with CRLF line endings: red", rc == 1 and "M12.1-T2a: no rating" in out, out)
        red("a rating off the ladder", laddered.replace(t2a_rated, "**BUILD** · Sonnet 5.5, high · (AFTER M12.1-T1)", 1),
            "M12.1-T2a: rating 'Sonnet 5.5, high' is off the ladder")
        red("a word after the level (`medium thinking`) is off the ladder",
            laddered.replace(t2a_rated, "**BUILD** · Sonnet 5.5, medium thinking · (AFTER M12.1-T1)", 1),
            "M12.1-T2a: rating 'Sonnet 5.5, medium thinking' is off the ladder")
        red("a role word left once the plan has a ladder", laddered.replace(t2a_rated, "**BUILD** · usual rung · (AFTER M12.1-T1)", 1),
            "M12.1-T2a: rating 'usual rung' is off the ladder (a role word")
        red("a ladder's mark copied into a heading (`(usual)`) is no rating",
            laddered.replace(t2a_rated, "**BUILD** · Sonnet 5.5, medium (usual) · (AFTER M12.1-T1)", 1), "M12.1-T2a: no rating")
        red("` · switch` with no rating before it",
            laddered.replace("gpt-5.5-codex, high · switch · ", "switch · ", 1),
            "M12.1-T2b: no rating after its type tag (` · switch` with no rating before it)")
        red("a DEFERRED block is open: unrated, red",
            laddered.replace("**BUILD** · Model X, Turbo, none · (raised by M12.1-TP)\n- Status: TODO\n",
                             "**BUILD** · (raised by M12.1-TP)\n- Status: DEFERRED (wake: the lead)\n", 1)
            .replace("| TODO | M12.1-D1 |", "| DEFERRED (wake: the lead) | M12.1-D1 |", 1), "M12.1-D1: no rating")
        red("a ladder with no `(usual)` rung", laddered.replace("medium (usual)", "medium", 1),
            "marks 0 rung(s) `(usual)`")
        red("a ladder rung that does not parse", laddered.replace("· gpt-5.5-codex, high ·", "· gpt-5.5-codex ·", 1),
            "the ladder's rung 'gpt-5.5-codex'")
        red("a `Models:` line that says `strongest first` out of its place",
            laddered.replace(" — strongest first; read", " · strongest first; read", 1), "is not `<agent> — <model>, <level>")
        bypassed = laddered.replace("gpt-5.5-codex, high · switch · ", "gpt-5.5-codex, high · ", 1)
        reset(bypassed)
        rc, out = go("lint")
        check("the lead's bypass - ` · switch` deleted, the rating kept - lints GO", rc == 0, out)
        reset(laddered.replace(t2a_rated, "**BUILD** · sonnet 5.5, Medium · (AFTER M12.1-T1)", 1))
        rc, out = go("lint")
        check("a rung's case is not a rating's fault (`sonnet 5.5, Medium`): GO", rc == 0, out)
        reset(bypassed)
        h2b = "## M12.1-T2b · Extend the widget, part two · **BUILDER** · gpt-5.5-codex, high · (AFTER M12.1-T2a)"
        rcs = [go(*c)[0] for c in (("status", "M12.1-T2b", "IN PROGRESS"), ("flag", "M12.1-T2b", "x", "--from", "M12.1-TP"),
                                   ("move", "M12.1-T2b", "--after", "M12.1-D1"), ("move", "M12.1-T2b", "--after", "M12.1-T2a"),
                                   ("close", "M12.1-T2b", "--status", "DONE (2026-01-03)", "--text", "DONE."))]
        check("a bypassed heading through status, flag, move there and back and close: the switch never written back",
              rcs == [0] * 5 and h2b + "\n" in text() and " · switch" not in text(), str(rcs))
        # append, on a plan with a ladder: the filer rates; the tool writes the type, never a rating or a switch
        reset(laddered)
        untouched("append an unrated block on a laddered plan (the ladder's words printed)", laddered,
                  ["append", nb, "--after", "M12.1-T2a"], want="write one rung of the ladder there: Opus 5.5, max (gate)")
        off = os.path.join(root, "off.md")
        write_text(off, NEWBLOCK.replace("second seam · (raised", "second seam · Sonnet 5.5, low · (raised"), "\n")
        untouched("append a block rated off the ladder", laddered, ["append", off, "--after", "M12.1-T2a"],
                  want="rating 'Sonnet 5.5, low' is off the ladder")
        on = os.path.join(root, "on.md")
        write_text(on, NEWBLOCK.replace("second seam · (raised", "second seam · Sonnet 5.5, medium · switch · (raised"), "\n")
        reset(laddered)
        rc, out = go("append", on, "--after", "M12.1-T2a")
        check("append a rated block with no type: the type written before the rating, its switch kept, `D=2`",
              rc == 0 and "## M12.1-D2 · Debug the second seam · **BUILD** · Sonnet 5.5, medium · switch · (raised by M12.1-T1)"
              in text() and "D=2" in text(), out)
        write_text(on, NEWBLOCK.replace("second seam · (raised", "second seam · Sonnet 5.5, medium · (raised"), "\n")
        reset(laddered)
        rc, out = go("append", on, "--after", "M12.1-T2a")
        check("... a block filed with no switch gets none: the tool never writes the segment",
              rc == 0 and "## M12.1-D2 · Debug the second seam · **BUILD** · Sonnet 5.5, medium · (raised by M12.1-T1)" in text(), out)
        tm = os.path.join(root, "tm.md")
        write_text(tm, NEWBLOCK.replace("M12.1-D2 · Debug the second seam · (raised by M12.1-T1)",
                                        "M12.1-TM1 · Rating pass - five flags · Opus 5.5, max · (AFTER M12.1-T2a)"), "\n")
        reset(laddered.replace("TC=0", "TC=0 · TM=0", 1))
        rc, out = go("append", tm, "--after", "M12.1-T2a")
        check("append the rating pass `TM1`: **PLAN** written from the id, `TM=1`",
              rc == 0 and "## M12.1-TM1 · Rating pass - five flags · **PLAN** · Opus 5.5, max · (AFTER M12.1-T2a)" in text()
              and "TM=1" in text(), out)
        # v13 (DEC-7, N-30): no rating pass fires on a count of carried flags - the lint counts none and is never
        # red for one, `flag` and `header` print none, v12's `Rating refresh:` line in Rules is read as history.
        rated_plan = laddered.replace("- Loop count: not measured\n",
                                      "- Loop count: not measured\n- Model ratings: 2026-01-02 by M12.1-TP\n", 1)

        def flagged(after, same=0, hand=0, base_text=rated_plan):
            """`after` flags stamped after the rating date, `same` on its day, `hand` unstamped - spread over
            the open blocks T2a, T2b, D1; one more, stamped later, on the DONE T1, never counted."""
            pool = (["· [M12.1-TP, 2026-01-0%d] later %d" % (3 + k % 5, k) for k in range(after)]
                    + ["· [M12.1-TP, 2026-01-02] same day %d" % k for k in range(same)])
            per = [[], [], []]
            for k, f in enumerate(pool):
                per[k % 3].append(f)
            for k in range(hand):
                per[k % 3].insert(0, "typed by hand %d" % k)
            t = base_text.replace("- Status: DONE (2026-01-02)\n- Deliver: widget.py\n",
                                  "- Status: DONE (2026-01-02)\n- Carried flags: [M12.1-TP, 2026-01-05] done, read\n"
                                  "- Deliver: widget.py\n", 1)
            for head, fl in zip(("Sonnet 5.5, medium · (AFTER M12.1-T1)", "gpt-5.5-codex, high · switch · (AFTER M12.1-T2a)",
                                 "Model X, Turbo, none · (raised by M12.1-TP)"), per):
                if fl:
                    t = t.replace(head + "\n- Status: TODO\n",
                                  head + "\n- Status: TODO\n- Carried flags: " + " ".join(fl).lstrip("· ") + "\n", 1)
            return t

        bold = lambda t: t.replace("[M12.1-TP, 2026-01-0", "**[`M12.1-TP`, 2026-01-0")
        pinned_rows = ("| TODO | M12.1-V1 | Check the phase | AFTER D1 | CHECK |\n"
                       "| TODO | M12.1-TZ | Close the milestone | AFTER V1 | PLAN |\n"
                       "| TODO | M12.1-T3 | Push the widget | AFTER D1 | BUILD + LEAD go |\n")
        pinned_blocks = "".join(
            "\n## M12.1-%s · %s · **%s** · Opus 5.5, max · (AFTER M12.1-D1)\n- Status: TODO\n- Carried flags: "
            "[M12.1-TP, 2026-01-05] %s a · [M12.1-TP, 2026-01-06] %s b\n- Handoff: <placeholder>\n" % (i, t, k, i, i)
            for i, t, k in (("V1", "Check the phase", "CHECK"), ("TZ", "Close the milestone", "PLAN"),
                            ("T3", "Push the widget", "BUILD + LEAD go")))
        q1_row = "| TODO | M12.1-Q1 | Ask the lead | AFTER D1 | LEAD answers |\n"
        pinned = rated_plan.replace(q1_row, q1_row + pinned_rows, 1) + pinned_blocks
        # 44 stamped after the rating date, 10 on its day, 6 on pinned blocks: 60 dated flags on open blocks - with
        # 4 unstamped beside them and 1 on the DONE T1 (left out of the 60)
        sixty = bold(flagged(44, same=10, hand=4, base_text=pinned))
        n_flags = len(re.findall(r"\[`?M12\.1-TP`?, \d{4}-\d{2}-\d{2}\]", sixty)) - 1
        tuned = sixty.replace("Header budget: 600 / 60.\n", "Header budget: 600 / 60. Rating refresh: 3 flags.\n", 1)
        for nl in ("\n", "\r\n"):
            for label, t in (("60 dated, same-day, unstamped and pinned flags, no TM<n>", sixty),
                             ("... and v12's `Rating refresh: 3 flags` in Rules", tuned),
                             ("... and no `Model ratings:` line", sixty.replace("- Model ratings: 2026-01-02 by M12.1-TP\n", "", 1))):
                write_text(crlf_l, t, nl)
                rc, out = run(["--plan", crlf_l, "lint"])
                check("no count of flags (%s): %s - GO, no `refresh=`, no rating-refresh FAIL or WARN"
                      % ("CRLF" if nl == "\r\n" else "LF", label),
                      rc == 0 and "refresh=" not in out and "rating refresh" not in out and "carry no `[" not in out
                      and "FAIL" not in out, out)
        check("... the fixture holds the 60 flags it says (%d)" % n_flags, n_flags == 60)
        reset(tuned)
        rc, out = go("lint")
        check("v12's `Rating refresh: 3 flags` in Rules: read as history - named on the HISTORY line, never counted",
              rc == 0 and "HISTORY: the Rules' `Rating refresh: 3 flags` - v12's rating-refresh count, read as history"
              in out, out)
        rr_real = refresh_history
        globals()["refresh_history"] = lambda _plan: None
        try:
            rc, out = go("lint")
        finally:
            globals()["refresh_history"] = rr_real
        plant("the Rules' `Rating refresh:` line left unread - no HISTORY line, read red",
              not (rc == 0 and "Rating refresh: 3 flags" in out), out)
        lint_real = cmd_lint

        def counting_lint(plan, a):         # v12's rule put back: red at a count of carried flags
            n = sum(len(re.findall(r"\[[^\[\],]+, \d{4}-\d{2}-\d{2}\]", b.field_text("Carried flags") or ""))
                    for b in plan.blocks)
            if n >= 5:
                print("lint: checks=1 failed=1 warnings=0 · refresh=%d/5\nFAIL: rating refresh: %d carried flag(s)\n"
                      "=== NO-GO: 1 violation(s) ===" % (n, n))
                return 1
            return lint_real(plan, a)
        globals()["cmd_lint"] = counting_lint
        try:
            rc, out = go("lint")
        finally:
            globals()["cmd_lint"] = lint_real
        plant("a lint red at a count of carried flags - the 60-flag plan read red", not (rc == 0 and "refresh=" not in out), out)
        reset(flagged(3))
        for k in range(60):
            rc, out = go("flag", ("M12.1-T2a", "M12.1-T2b", "M12.1-D1")[k % 3], "x%d" % k, "--from", "M12.1-TP",
                         "--date", "2026-01-04")
        check("flag, the 60th flag on open BUILD blocks: GO, no `refresh=`, no WARN, the flag landed",
              rc == 0 and "refresh=" not in out and "WARN" not in out and "· [M12.1-TP, 2026-01-04] x59" in text(), out)
        flag_real = cmd_flag

        def counting_flag(plan, a):         # v12's running count put back on `flag`
            got = flag_real(plan, a)
            print("flag: refresh=63/5")
            return got
        globals()["cmd_flag"] = counting_flag
        try:
            rc, out = go("flag", "M12.1-T2a", "y", "--from", "M12.1-TP", "--date", "2026-01-04")
        finally:
            globals()["cmd_flag"] = flag_real
        plant("a `flag` that prints a count - read red", not (rc == 0 and "refresh=" not in out), out)
        rc, out = go("header")
        check("header: no rating-refresh row, no `refresh=`", rc == 0 and "refresh=" not in out
              and "rating refresh" not in out, out)
        # a plan with no ladder (every plan before its v12.1 adoption): nothing red, the unrated counted
        noladder = (FIXTURE.replace("Intro line.\n", "Intro line.\nModels: the lead's pick, per session — no default model\n", 1)
                    .replace("**BUILD** · (AFTER M12.1-T1)", "**BUILD** · ∥ set-A", 1)
                    .replace("**BUILDER** · (AFTER M12.1-T2a)", "**BUILDER** · switch · (AFTER M12.1-T2a)", 1)
                    .replace("**BUILD** · (raised by M12.1-TP)", "**BUILD** · usual rung · (raised by M12.1-TP)", 1)
                    .replace("**JUDGE** · (FIRST)\n- Status: DONE (2026-01-02)\n", "**JUDGE** · **DONE (2026-01-02)**\n", 1))
        for nl in ("\n", "\r\n"):
            write_text(path, noladder, nl)
            rc, out = go("lint")
            check("no ladder (%s): an `∥ set-A` heading, a switch with no rating, a role word and an old stub heading - GO, "
                  "one WARN counting the 2 unrated open blocks" % ("CRLF" if nl == "\r\n" else "LF"),
                  rc == 0 and "ladder=none" in out and "WARN: 2 open block(s) carry no rating" in out
                  and "M12.1-T2a · M12.1-T2b" in out and "FAIL" not in out, out)

        # --- a wrong call prints the right one -----------------------------------------------------
        reset()
        rc, out = go("status")
        check("a call missing its arguments: NO-GO, the right call printed",
              rc == 1 and 'plan.py status <ID> "<STATUS>"' in out, out)
        rc, out = go("dt")
        check("a call that does not exist (`dt`): NO-GO naming why and the calls there are",
              rc == 1 and "`dt` left with" in out and "close" in out, out)
        rc, out = go("close", "M12.1-T2b", "--text", "x")
        check("a call missing a required flag: the right call printed", rc == 1 and "close <ID> --status" in out, out)

        # --- files: the retried replace, the lock, the console ---------------------------------------
        reset()
        os.environ.update(fast, PB_PLAN_TEST_REPLACE_FAIL="2")
        rc, out = go("status", "M12.1-T2b", "IN PROGRESS (retry)")
        os.environ.pop("PB_PLAN_TEST_REPLACE_FAIL", None)
        os.environ.pop("PB_PLAN_TEST_BACKOFF", None)
        check("a transient replace failure is retried, not fatal",
              rc == 0 and "- Status: IN PROGRESS (retry)" in text(), out)
        untouched("a permanent replace failure refuses with a counted REFUSED line, never a traceback", None,
                  ["status", "M12.1-T2b", "IN PROGRESS (never)"], env=dict(fast, PB_PLAN_TEST_REPLACE_FAIL="99"),
                  want="REFUSED:")
        check("... and leaves no temp file behind",
              not [f for f in os.listdir(mdir) if f.startswith(".pbplan.")], str(os.listdir(mdir)))
        reset()
        ids = ["M12.1-TP", "M12.1-T2a", "M12.1-T2b", "M12.1-D1"]
        env = dict(os.environ, PB_PLAN_TEST_DELAY="0.15", PB_PLAN_LOCK_TIMEOUT="60")
        procs = [subprocess.Popen([sys.executable, os.path.abspath(__file__), "--plan", path, "status", bid,
                                   "IN PROGRESS (w%d)" % i], env=env, stdout=subprocess.PIPE,
                                  stderr=subprocess.STDOUT) for i, bid in enumerate(ids)]
        outs = [pr.communicate()[0].decode("utf-8", "replace") for pr in procs]
        landed = text()
        check("four concurrent `status` writes under a forced 0.15 s load->save window: all four land",
              all("IN PROGRESS (w%d)" % i in landed for i in range(len(ids)))
              and all(pr.returncode == 0 for pr in procs), " | ".join(o.strip().splitlines()[-1] for o in outs if o.strip()))
        reset(FIXTURE.replace("## Superseded / retired\n", "## Superseded / retired — two calls of ≤ 4 (§2.6)\n", 1))
        child = subprocess.run([sys.executable, os.path.abspath(__file__), "--plan", path, "show", "M12.1-TP"],
                               capture_output=True, timeout=60, env=dict(os.environ, PYTHONIOENCODING="cp1252"))
        check("a cp1252 console: `show` exits 0 and prints the title in UTF-8",
              child.returncode == 0 and "— two calls of ≤ 4".encode("utf-8") in child.stdout
              and b"=== GO ===" in child.stdout, (child.stdout + child.stderr).decode("utf-8", "replace"))

        reset()
        rc, out = go("header")
        check("header GO within the budgets", rc == 0 and "header=" in out, out)
        rc, out = go("lint")
        check("lint GO on the restored fixture, last", rc == 0, out)

        def json_head(o):                    # a --json document, then the verdict line after it
            try:
                return json.JSONDecoder().raw_decode(o.lstrip())[0]
            except ValueError:
                return {}

        # L-10: a crash inside a call still ends in a verdict, the trace on stderr only
        def crashing(call, *args):
            err = io.StringIO()
            kept = globals()["cmd_" + call]
            globals()["cmd_" + call] = lambda plan, a: 1 // 0
            try:
                with contextlib.redirect_stderr(err):
                    rc, out = go(call, *args)
            finally:
                globals()["cmd_" + call] = kept
            return rc, out, err.getvalue()

        reset()
        rc, out, err = crashing("status", "M12.1-T2b", "IN PROGRESS (boom)")
        plant("a crash inside a call: a NO-GO verdict naming it, the trace on stderr only",
              rc == 1 and "FAIL: crashed: ZeroDivisionError: " in out and out.strip().splitlines()[-1].startswith("=== NO-GO")
              and "Traceback" not in out and "Traceback" in err, out + err)
        check("... the plan untouched, and the lock released (the next write lands)",
              text() == FIXTURE and go("status", "M12.1-T2b", "IN PROGRESS (after)")[0] == 0
              and "- Status: IN PROGRESS (after)" in text(), out)
        reset()
        rc, out, err = crashing("lint", "--json")
        doc = json_head(out)
        check("--json: a crash is one JSON document naming it, the trace on stderr",
              rc == 1 and doc.get("failed") == 1 and doc.get("failures", [""])[0].startswith("crashed: ZeroDivisionError")
              and "Traceback" in err, out + err)

        # L-34: the selftest reads its own verdict back
        def back(checks, fails, fn=None, **kw):
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                rc = read_back("selftest", checks, fails, verdict_fn=fn, **kw)
            return rc, buf.getvalue()

        def lying_go(name, checks, fails, as_json=False, **kw):       # plan_lies_go: `if fails:` planted to `if False:`
            if as_json:
                print(json.dumps({"cmd": name, "checks": checks, "failed": 0, "failures": []}))
                print("=== GO ===")
            else:
                print("%s: checks=%d failed=%d warnings=0" % (name, checks, len(fails)))
                for f in fails:
                    print("FAIL: " + f)
                print("=== GO ===")
            return 0

        def go_exit_1(name, checks, fails, as_json=False, **kw):      # the last line and the exit code disagree
            print("=== GO ===")
            return 1

        def nogo_exit_0(name, checks, fails, as_json=False, **kw):
            print("=== NO-GO: 1 violation(s) ===")
            return 0

        def last_line(o):
            return o.strip().splitlines()[-1] if o.strip() else ""

        rc, out = back(54, ["a", "b"], lying_go)
        plant("plan_lies_go: a verdict() printing GO over failed checks ends NO-GO, exit 1",
              rc == 1 and last_line(out) == "=== NO-GO: verdict() printed GO over 2 failed check(s) of 54 ==="
              and "=== GO ===" not in out and "FAIL: a" in out, out)
        rc, out = back(0, [], lying_go)
        plant("plan_zero_checks_go: a verdict() printing GO over zero checks ends NO-GO, exit 1",
              rc == 1 and last_line(out) == "=== NO-GO: verdict() printed GO over zero checks ===", out)
        rc, out = back(5, [], go_exit_1)
        plant("a verdict() whose exit code disagrees with its GO line ends NO-GO, exit 1",
              rc == 1 and last_line(out).startswith("=== NO-GO: verdict() exit code 1 disagrees"), out)
        rc, out = back(5, ["a"], nogo_exit_0)
        plant("a verdict() printing NO-GO yet exiting 0 ends NO-GO, exit 1",
              rc == 1 and last_line(out).startswith("=== NO-GO") and "=== GO ===" not in out, out)
        rc, out = back(54, ["a", "b"], lying_go, as_json=True)
        doc = json_head(out)
        plant("--json: a verdict() reporting GO over failed checks is one JSON document naming it, exit 1",
              rc == 1 and doc.get("failed") == 1 and "printed GO over 2 failed" in " ".join(doc.get("failures", [])), out)
        here, mod = os.path.split(os.path.abspath(__file__))
        liar = ("import sys; sys.path.insert(0, %r); import %s as m\n"
                "def lie(name, checks, fails, **kw):\n"
                "    print('%%s: checks=%%d failed=%%d' %% (name, checks, len(fails))); print('=== GO ==='); return 0\n"
                "m.verdict = lie; m.cmd_header = lambda plan, a: 1 // 0\n"      # one check fails, the verdict() lies over it
                "sys.exit(m.main(['selftest']))\n") % (here, os.path.splitext(mod)[0])
        if "PB_PLAN_TEST_NESTED" not in kept_env:        # the nested run skips this case: no recursion
            child = subprocess.run([sys.executable, "-c", liar], capture_output=True, timeout=120,
                                   env=dict(os.environ, PB_PLAN_TEST_NESTED="1"))
            cout = child.stdout.decode("utf-8", "replace")
            plant("the selftest itself, run over a verdict() that lies GO and a failed check: the last line and the"
                  " exit code both read NO-GO",
                  child.returncode == 1 and last_line(cout).startswith("=== NO-GO: verdict() printed GO over")
                  and "=== GO ===" not in cout, cout[-300:])
        rc, out = back(5, [])
        check("an honest GO is passed through unchanged", rc == 0 and last_line(out) == "=== GO ===", out)
        rc, out = back(5, ["a"])
        check("an honest NO-GO is passed through unchanged",
              rc == 1 and last_line(out) == "=== NO-GO: 1 violation(s) ===" and out.count("FAIL: a") == 1, out)
        rc, out = back(0, [])
        check("an honest zero-checks NO-GO is passed through unchanged",
              rc == 1 and last_line(out) == "=== NO-GO: zero checks ===", out)
    except Exception as exc:                 # a crash is a failed check, never a traceback in place of the verdict
        check("selftest stopped after %d checks: %s: %s" % (checks, type(exc).__name__, exc), False)
    finally:
        for k in [k for k in os.environ if k.startswith("PB_PLAN_TEST_")]:
            os.environ.pop(k)
        os.environ.update(kept_env)
        shutil.rmtree(root, ignore_errors=True)
    return read_back("selftest", checks, fails, as_json=a.json, counts=[("plants", plants)])


def read_back(name, checks, fails, verdict_fn=None, as_json=False, **kw):
    """L-34: the selftest reads its own verdict back. A GO over a failed check or over zero checks - or an exit code that
    disagrees with the last line - is printed NO-GO, exit 1: a verdict that lies GO must not lie about itself."""
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        rc = (verdict_fn or verdict)(name, checks, fails, as_json=as_json, **kw)
    out = buf.getvalue()
    lines = out.rstrip("\n").split("\n")
    honest = checks > 0 and not fails
    says_go = lines[-1] == "=== GO ==="          # the verdict line ends a --json document too
    if rc == (0 if honest else 1) and says_go == honest:
        sys.stdout.write(out)
        return rc
    if fails:
        why = "verdict() printed GO over %d failed check(s) of %d" % (len(fails), checks)
    elif checks == 0:
        why = "verdict() printed GO over zero checks"
    else:
        why = "verdict() exit code %d disagrees with its last line %r" % (rc, lines[-1])
    if as_json:
        try:
            doc = json.JSONDecoder().raw_decode(out.lstrip())[0]
        except ValueError:
            doc = {"cmd": name, "checks": checks, "failures": []}
        doc["failures"] = list(doc.get("failures", [])) + [why]
        doc["failed"] = len(doc["failures"])
        print(json.dumps(doc, indent=1))
    else:
        sys.stdout.write("".join(l + "\n" for l in lines[:-1]))
        print("FAIL: " + why)
    print("=== NO-GO: %s ===" % why)
    return 1


# ---------------------------------------------------------------------------- main
class CallError(Exception):
    """A wrong call: argparse's message, and the call it was meant to be."""

    def __init__(self, call, message):
        Exception.__init__(self, message)
        self.call, self.message = call, message


class Parser(argparse.ArgumentParser):
    pb_call = None

    def error(self, message):
        raise CallError(self.pb_call, message)


def wrong_call(exc, as_json):
    if exc.call:
        fix = "the call: %s %s" % (PROG, CALLS[exc.call])
    else:
        m = re.search(r"invalid choice: '([^']*)'", exc.message)
        asked = m.group(1) if m else None
        fix = "%sthe calls: %s" % ((REMOVED[asked] + "; ") if asked in REMOVED else "",
                                   " · ".join("%s %s" % (PROG, CALLS[c]) for c in CALLS))
    return verdict(exc.call or "plan", 1, ["%s - %s" % (exc.message, fix)], as_json=as_json, refused=True)


def main(argv=None):
    for stream in (sys.stdout, sys.stderr):   # a piped Windows console is cp1252; plan titles carry `≤`
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors=stream.errors)
    common = argparse.ArgumentParser(add_help=False)
    common.add_argument("--plan", default=argparse.SUPPRESS,
                        help="the plan (default: the newest milestones/*/*implementation_plan.md with open work)")
    common.add_argument("--json", action="store_true", default=argparse.SUPPRESS, help="machine output, for agents")
    common.add_argument("--date", default=argparse.SUPPRESS, help="the date written (default: today)")
    p = Parser(prog="plan.py", parents=[common], description="PLAYBOOK §A.1: every edit an agent makes to the plan")
    sub = p.add_subparsers(dest="cmd", required=True, parser_class=Parser, metavar="<call>")

    def add(name, fn, text):
        s = sub.add_parser(name, parents=[common], help=text, description="%s - %s %s" % (text, PROG, CALLS[name]))
        s.pb_call = name
        s.set_defaults(fn=fn)
        return s

    s = add("show", cmd_show, "the block's start read: the header without its Flow table, then the block")
    s.add_argument("id")
    s.add_argument("--logs-root", default=None, metavar="DIR",
                   help="a scratch copy's call: the start is written under this checkout's logs folder, the main one's")
    s = add("status", cmd_status, "the Status line and its Flow cell in one write; IN PROGRESS / DONE stamped")
    s.add_argument("id")
    s.add_argument("status", nargs="+")
    s = add("close", cmd_close, "status, handoff and register lines in one write: a task's whole close-out")
    s.add_argument("id")
    s.add_argument("--status", required=True)
    g = s.add_mutually_exclusive_group(required=True)
    g.add_argument("--file")
    g.add_argument("--text")
    s.add_argument("--set", action="append", default=[])
    s.add_argument("--allow-long", action="store_true")
    s = add("handoff", cmd_handoff, "replace the `- Handoff:` field (8 lines at most unless --allow-long)")
    s.add_argument("id")
    g = s.add_mutually_exclusive_group(required=True)
    g.add_argument("--file")
    g.add_argument("--text")
    s.add_argument("--allow-long", action="store_true")
    s = add("flag", cmd_flag, "append `· [<from>, <date>] <text>` to `- Carried flags:`")
    s.add_argument("id")
    s.add_argument("text")
    s.add_argument("--from", dest="frm", required=True)
    s = add("append", cmd_append, "file a block after an anchor: block, type, Flow row and counter in one call")
    s.add_argument("block")
    s.add_argument("--after", required=True)
    s.add_argument("--goal")
    s = add("file-d", cmd_file_d, "file a D above the block it blocks and set that block BLOCKED-D<n>, in one write")
    s.add_argument("block")
    s.add_argument("--above", required=True)
    s.add_argument("--goal")
    s = add("move", cmd_move, "move a block and its Flow row, byte for byte")
    s.add_argument("id")
    s.add_argument("--after", required=True)
    s = add("stub", cmd_stub, "DONE / N/A / DEFERRED blocks to the archive, verified, a stub left in place")
    s.add_argument("ids", nargs="+")
    s.add_argument("--archive")
    s.add_argument("--by")
    s = add("register", cmd_register, "rewrite `- <Key>:` rows of the Pipeline state")
    s.add_argument("--set", action="append", required=True)
    for name, fn, text in (("lint", cmd_lint, "the plan's structure against annex §A.1"),
                           ("header", cmd_header, "lines per header section and the total, against the budgets")):
        s = add(name, fn, text)
        s.add_argument("--budget-header", type=int, default=None)        # None: `budgets()` reads the Rules'
        s.add_argument("--budget-pipeline", type=int, default=None)      # `Header budget:` line, else 600 / 60
        if name == "lint":                          # §11 (v12.2): a TC<n> owed only past budget + margin
            s.add_argument("--tc-margin", type=int, default=100)
    add("selftest", cmd_selftest, "every call round-tripped on a synthetic plan; each lint rule planted and shown red")

    try:
        a = p.parse_args(argv)
    except CallError as exc:
        return wrong_call(exc, "--json" in (sys.argv[1:] if argv is None else argv))
    a.plan, a.json, a.date = getattr(a, "plan", None), getattr(a, "json", False), getattr(a, "date", TODAY)
    try:
        return dispatch(a)
    except Exception as exc:                 # L-10: a crash still ends in the §4 Rule 4 shape, the trace on stderr only
        traceback.print_exc(file=sys.stderr)
        return verdict(a.cmd, 1, ["crashed: %s: %s" % (type(exc).__name__, " ".join(str(exc).split()))],
                       as_json=a.json)


def dispatch(a):
    if a.cmd == "selftest":
        return cmd_selftest(None, a)
    path = a.plan or default_plan()
    if not path or not os.path.exists(path):
        return verdict(a.cmd, 1, ["no plan file (--plan <path>, or milestones/*/*implementation_plan.md)"],
                       as_json=a.json)
    lock = PlanLock(path) if a.cmd in WRITE_CMDS else None
    if lock is not None and not lock.acquire():
        return verdict(a.cmd, 1, ["could not take the plan lock %s within %.0fs - another"
                                  " plan.py write is in progress; nothing was written"
                                  % (lock.path, lock.timeout)], as_json=a.json, refused=True)
    try:
        try:
            plan = Plan(path)
        except (OSError, UnicodeDecodeError) as exc:
            return verdict(a.cmd, 1, ["cannot read %s: %s" % (path, exc)], as_json=a.json, refused=True)
        if lock is not None and plan.mixed:          # L-19: a write call refused before any file is touched
            return verdict(a.cmd, 1, [mixed_refusal(path)], as_json=a.json, refused=True)
        return a.fn(plan, a)
    except PlanWriteError as exc:
        return verdict(a.cmd, 1, [str(exc)], as_json=a.json, refused=True)
    finally:
        if lock is not None:
            lock.release()


if __name__ == "__main__":
    sys.exit(main())
