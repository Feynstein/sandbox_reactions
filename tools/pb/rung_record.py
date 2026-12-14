#!/usr/bin/env python3
"""rung_record.py — each DONE block's rung, claim run and cost, by class and rung (PLAYBOOK annex §A.9).

report · now · selftest.
Python 3.9+, standard library only (plan.py beside it for ids, types and block headings), read-only: it writes
nothing and runs no git. `report [--plan <plan>] [--since <YYYY-MM-DD>] [--sessions <dir>…] [--blocks] [--json]`
reads, per DONE block of the plan and its archives: its type (§0's id table, `Kind kept:` read) and `E`; its
sessions in Claude Code's own files (a launch prompt "do task <id>" with the plan opened, or "execute M<N>-<id>"
— else the requests inside its Status's start–end stamps); its claim run in <logs_dir>/loop_times.jsonl (the first
`claim` record; with none, the first `changed` or `all` record, else the first run of any mode, flagged — a block a campaign's `redarm` record charges a GREEN plant, `"charged": {plant: task}`, a miss whatever it read, item 10); its rung, the model and level most of the
main-loop requests ran on in the session holding that claim run (its first session when no claim record or no session
holds the claim's time, flagged; `mixed` when another rung ran >=10% there), a later session on another rung marking
the block `escalated` — its cost and the claim's verdict stay with the first rung's class; its cost, each session's last
`cost-state` `totalCostUSD`, a session naming several blocks split by each block's requests' tokens at that session's
own per-model rates, a session with no cost line priced from its own tokens at the rate the folder's other sessions
paid for that model, else at list prices (`priced from tokens`); and the D blocks whose `Caused by:` line names it.
Then per class (type and E) and rung: blocks, first-try rate, cost per DONE block, and against `(usual)` the verdict
§0's rule (4) reads. A block with no session file readable keeps the rung of its handoff and a null cost, named on the
counts line, apart from the sessions with no cost line. With no `--sessions`, a project that moved is found: the folders
under the agent's projects folder whose slug ends with the project folder's own name are read for the sessions whose launch
prompt names a block of the plan (and the plan's path tail where it carries one), a session another plan also claims counting
for neither. Ends in a counts line naming each folder read and `=== GO ===` (a DONE block with a session file readable) or
`=== NO-GO: <reason> ===`; exit 0 / 1. Usage: docs/agent/rung_record.md.
`now` prints one line, `model=<id> level=<level> plugin=<installed|missing|unknown>`, the running request's model
and level read first, then whether the switch plugin is installed for this folder; when missing, a second line,
`install: <command>`, this machine's install line (PowerShell on Windows), from `$CLAUDE_CODE_EXECPATH`.
Sub-agents (L-21): a session's sub-agent transcripts (`<session id>/subagents/agent-<agent>.jsonl`) are read as sessions
of their own, `<session id>/agent-<agent>`. A block a sub-agent's launch prompt names takes its rung and cost from that
transcript, the spawning session's main loop left out of it; a sub-agent naming no block joins none, by stamps or otherwise.
`now` reads the transcript whose own `rung_record.py now` call is still running - a sub-agent's shell carries its parent's
session id - waiting up to NOW_WAIT for that record while the session has an unfinished sub-agent; none → the main loop, as
before; two on different rungs → NO-GO.
"""
import argparse
import collections
import contextlib
import datetime
import glob
import io
import json
import ntpath
import os
import posixpath
import re
import shutil
import sys
import tempfile
import threading
import time

import plan as P

MODEL_RE = re.compile(r"^claude-([a-z]+)-(\d+)-(\d+)(?:-\d{8})?$")
UNITS = (1.0, 0.1, 1.25, 5.0)          # input, cache read, cache write, output: the price ratios; the cost sets the scale
DO_RE = re.compile(r"\bdo task ([A-Za-z][A-Za-z0-9.-]*[A-Za-z0-9])")
BARE_RE = re.compile(r"\bdo task\b(?!\s+[A-Za-z])")    # a `do task` naming nothing: it ends the block before it
EXEC_RE = re.compile(r"\bexecute (M[\d.]+[a-z]?-[A-Za-z][A-Za-z0-9.-]*[A-Za-z0-9])")
OPENED_RE = re.compile(r"milestones/(m[\d.]+[a-z]?)/")
OPENED_FILE_RE = re.compile(r"The user opened the file (\S+) in the IDE")
TAIL_RE = re.compile(r"milestones/(m[\d.]+[a-z]?)/([\w.-]+_implementation_plan\.md)")
CAUSE_RE = re.compile(r"\bM[\d.]+[a-z]?-[A-Za-z][A-Za-z0-9.-]*[A-Za-z0-9]")
CAUSE_END_RE = re.compile(r"\(|;| — ")                  # where a `Caused by:` line's leading clause ends
UNKNOWN_CAUSE_RE = re.compile(r"[*\s]*unknown\b", re.I)    # a line opening `unknown` names no block, whatever its words mention
QUOTE_RE = re.compile(r"\bmodel=([A-Za-z0-9-]+)\s+level=(low|medium|high|xhigh|max)\b")   # §B.3's quote in a handoff
FULL_BLOCK_RE = re.compile(r"^- Full block: (\S+) § (\S+)", re.M)                        # an archived stub's pointer
DATE_RE = re.compile(r"\d{4}-\d{2}-\d{2}")
DONE_RE = re.compile(r"DONE\b[^0-9]*(\d{4}-\d{2}-\d{2}) (\d{2}:\d{2})(?:, started (\d{2}:\d{2}))?")
RUNG_RE = re.compile(r"\b(Opus|Sonnet|Haiku|Fable) (\d+(?:\.\d+)?)\b[^\n]{0,40}?\b(low|medium|high|xhigh|max)\b")
LADDER_RE = re.compile(r"^[-*\s]*\**Models:\**\s*(.*?)\s+—\s+strongest first")
MARK_RE = re.compile(r"^(.+?, \w+)(?: \((gate|usual|gate, usual)\))?$")
NOW_RE = re.compile(r"rung_record\.py[\"']?\s+now\b")    # the check's call, in a Bash tool call's command
NOW_WAIT = 3.0      # s `now` waits for its own call's record while the session has an unfinished sub-agent (it lands ~0.1 s late)
CLAIM_SLACK = datetime.timedelta(minutes=2)    # a claim run is recorded when it ends: just after the session's last request
BASIS = ("cost-state", "priced from tokens", "priced from list prices")   # best to worst
# First-party prices, USD per million tokens, read 2026-11-29 from the pricing page (platform.claude.com/docs/en/about-claude/pricing)
# and the models overview, the four current models' pages checked beside it (tasks/M1-T39d.md §1): (input, 5m cache write, cache read, output).
# A model's weights are its own cells over its input cell (`units`): Fable 5.2 and 5.1 read the cache at 0.025x, Opus 5.5 and Sonnet 5.5
# at 0.05x, the rest at 0.1x. The cost line sets the scale; these set the shares. A model absent here weighs as UNITS.
PRICES = {"claude-fable-5-2": (8.0, 10.0, 0.20, 40.0), "claude-fable-5-1": (10.0, 12.5, 0.25, 50.0), "claude-fable-5": (10.0, 12.5, 1.0, 50.0),
          "claude-opus-5-5": (4.0, 5.0, 0.20, 20.0), "claude-opus-5": (5.0, 6.25, 0.50, 25.0), "claude-opus-4-8": (5.0, 6.25, 0.50, 25.0),
          "claude-opus-4-7": (5.0, 6.25, 0.50, 25.0), "claude-opus-4-6": (5.0, 6.25, 0.50, 25.0), "claude-opus-4-5": (5.0, 6.25, 0.50, 25.0),
          "claude-sonnet-5-5": (2.0, 2.5, 0.10, 10.0), "claude-sonnet-5": (2.0, 2.5, 0.20, 10.0),
          "claude-sonnet-4-6": (3.0, 3.75, 0.30, 15.0), "claude-sonnet-4-5": (3.0, 3.75, 0.30, 15.0),
          "claude-haiku-5-5": (0.10, 0.125, 0.01, 0.50), "claude-haiku-4-5": (1.0, 1.25, 0.10, 5.0)}
# Haiku 5.5 prices a prompt over 100,000 tokens higher; the page says "prompts": counted here as input + cache read + cache write (a reading).
LONG_PROMPT = {"claude-haiku-5-5": (100000, (0.50, 0.625, 0.05, 2.50))}
MIN_CLASS = 10                         # §0 rule (4): a class moves on >=10 blocks
MIXED = 0.10
PLUGIN, MARKET = "pb-switch", "pb"      # switch.mjs's PLUGIN and MARKET; `switch.mjs build` writes <client folder>/pb-switch-src


# ---------------------------------------------------------------- the session files
def rung_name(model, effort):
    """`claude-sonnet-5-5` + `high` -> `Sonnet 5.5, high`; a dated id loses its date."""
    m = MODEL_RE.match(model or "")
    return "%s, %s" % ("%s %s.%s" % (m.group(1).title(), m.group(2), m.group(3)) if m else model or "?", effort or "none")


def config_dir():
    return os.environ.get("CLAUDE_CONFIG_DIR") or os.path.expanduser("~/.claude")


def session_dirs(extra, cwd=None):
    """The folders Claude Code keeps sessions in for the working folder and each parent up to three, or `extra`."""
    if extra:
        return [d for d in extra if os.path.isdir(d)]
    base = os.path.join(config_dir(), "projects")
    out, here = [], os.path.abspath(cwd or os.getcwd())
    for _ in range(4):
        d = os.path.join(base, re.sub(r"[^A-Za-z0-9-]", "-", here))
        if os.path.isdir(d) and d not in out:
            out.append(d)
        here = os.path.dirname(here)
    return out


def project_root(plan):
    """The folder a plan `<root>/milestones/<m>/<file>` belongs to."""
    p = os.path.abspath(plan).replace(os.sep, "/")
    t = plan_tail(plan)
    return os.path.normpath(p[:p.rfind(t) - 1]) if t else os.path.dirname(os.path.dirname(os.path.dirname(p)))


def plan_tail(plan):
    """`milestones/<m>/<file>` of a plan's path, or None."""
    found = TAIL_RE.findall(os.path.abspath(plan).replace(os.sep, "/"))
    return "milestones/%s/%s" % found[-1] if found else None


def moved_dirs(plan, chain):
    """The other folders under the agent's projects folder whose slug ends with this project folder's own name: where Claude
    Code filed the sessions of the project's earlier folders. Candidates only — `claims` decides which sessions are the plan's."""
    name = re.sub(r"[^A-Za-z0-9-]", "-", os.path.basename(project_root(plan)))
    base = os.path.join(config_dir(), "projects")
    if not name.strip("-") or not os.path.isdir(base):
        return []
    return [os.path.join(base, d) for d in sorted(os.listdir(base))
            if d.endswith("-" + name) and os.path.join(base, d) not in chain and os.path.isdir(os.path.join(base, d))]


def other_plan_claims(s, bid, plan, tail):
    """Whether a plan other than `plan` still on disk holds block `bid` and the session points at it: the folder its records
    name (a checkout of the same name elsewhere) or the plan file opened in its launch prompt."""
    files = []
    if s["cwd"]:
        cwd = s["cwd"].replace(os.sep, "/")
        files.append(os.path.join(cwd.split("/milestones/")[0], tail))
    for kind, x in s["events"]:
        if kind == "prompt":
            files += [m.group(1) for t in x for m in OPENED_FILE_RE.finditer(t)]
    for f in files:
        if os.path.isfile(f) and not os.path.samefile(f, plan):
            with contextlib.suppress(OSError):
                if re.search(r"^## %s\b" % re.escape(bid), P.read_text(f)[0], re.M):
                    return True
    return False


def claims(s, plan, tail, ids, own):
    """(claimed, claimed also by another plan): a session is the plan's when a launch prompt names one of its blocks and the
    plan path that prompt or its opened file carries, if any, is the plan's own tail."""
    for kind, x in s["events"]:
        if kind != "prompt":
            continue
        bid = named(x, own)
        tails = {"milestones/%s/%s" % m.groups() for t in x for m in TAIL_RE.finditer(t.replace(os.sep, "/"))}
        if bid in ids and (not tails or tail in tails):
            return True, other_plan_claims(s, bid, plan, tail)
    return False, False


def local(ts):
    try:
        t = datetime.datetime.fromisoformat(ts.replace("Z", "+00:00"))
    except (AttributeError, ValueError):
        return None
    return t.astimezone().replace(tzinfo=None) if t.tzinfo else t


def counted_once(seen, mid):
    """One API message spans several records, each repeating its usage: it counts once."""
    if mid in seen:
        return False
    seen.add(mid)
    return True


def is_main(q):
    return not q["side"]


def _model_key(model):
    return re.sub(r"-\d{8}$", "", model or "")


def units(model):
    """(input, cache read, cache write, output) weights of a model: its price cells over its input cell; UNITS for a model the table lacks."""
    p = PRICES.get(_model_key(model))
    return UNITS if not p else (1.0, p[2] / p[0], p[1] / p[0], p[3] / p[0])


def weight(q):
    return sum(u * n for u, n in zip(units(q["model"]), q["u"]))


def subagent_files(path):
    """The transcripts of the sub-agents a session spawned: `<folder>/<session id>/subagents/agent-<agent>.jsonl` (L-21)."""
    return sorted(glob.glob(os.path.join(glob.escape(path[:-len(".jsonl")]), "subagents", "agent-*.jsonl")))


def session_files(d):
    """[(file, parent session id or None)]: each session file of a folder, then the transcripts of the sub-agents it spawned."""
    out = []
    for f in sorted(glob.glob(os.path.join(glob.escape(d), "*.jsonl"))):
        out += [(f, None)] + [(x, os.path.basename(f)[:-6]) for x in subagent_files(f)]
    return out


def own_record(r, parent, agent):
    """A record of the transcript's own loop: a session's main loop (not a sidechain); in a sub-agent's transcript
    (`parent` set), its agent's own records - all of them sidechains to the parent."""
    return r.get("agentId") in (None, agent) if parent else not r.get("isSidechain")


def read_session(path, parent=None):
    """{id, dir, cwd: the folder its first record names, parent, events: [("prompt", [text]) | ("req", {...})] in file order,
    cost: the last cost-state record or None}. A sub-agent's transcript (`parent`: the session that spawned it) is read as a
    session of its own: id `<parent>/agent-<agent>`, the parent's folder, its own records its main loop (L-21)."""
    name = os.path.basename(path)[:-6]
    agent = name[len("agent-"):] if parent else None
    s, seen = {"id": "%s/%s" % (parent, name) if parent else name, "parent": parent, "cwd": None, "events": [], "cost": None,
               "dir": os.path.dirname(os.path.dirname(os.path.dirname(path))) if parent else os.path.dirname(path)}, set()
    with open(path, encoding="utf-8", errors="replace") as f:
        for line in f:
            try:
                r = json.loads(line)
            except ValueError:
                continue
            if not isinstance(r, dict):
                continue
            t, m = r.get("type"), r.get("message")
            m = m if isinstance(m, dict) else {}
            if s["cwd"] is None and isinstance(r.get("cwd"), str):
                s["cwd"] = r["cwd"]
            if t == "cost-state":
                s["cost"] = r
            elif t == "assistant" and m.get("id") and counted_once(seen, m["id"]):
                u = m.get("usage") or {}
                s["events"].append(("req", {
                    "model": m.get("model"), "effort": r.get("effort"), "side": not own_record(r, parent, agent),
                    "ts": local(r.get("timestamp")),
                    "u": tuple(u.get(k) or 0 for k in ("input_tokens", "cache_read_input_tokens",
                                                       "cache_creation_input_tokens", "output_tokens"))}))
            elif t == "user" and not r.get("isMeta") and own_record(r, parent, agent):
                c = m.get("content")
                items = [c] if isinstance(c, str) else [x.get("text", "") for x in c or []
                                                         if isinstance(x, dict) and x.get("type") == "text"]
                s["events"].append(("prompt", items))
    return s


def find_session(dirs, sid):
    """The session file `$CLAUDE_CODE_SESSION_ID` names in any folder, else the newest file of the folders; None when there is none."""
    files = [os.path.join(d, n) for d in dirs for n in os.listdir(d) if n.endswith(".jsonl")]
    if sid:
        for f in files:
            if os.path.basename(f) == sid + ".jsonl":
                return f
    return max(files, key=os.path.getmtime) if files else None


def pick_now(reqs):
    """The running request: the file's last main-loop one. A request's record is already written when its Bash runs."""
    main = [q for q in reqs if is_main(q)]
    return main[-1] if main else None


def level_of(req, env_level):
    """The level the request ran on is the record's own; `$CLAUDE_EFFORT` is only shown beside it."""
    return req["effort"]


def no_model(why):
    return {"model": None, "level": None, "rung": None, "why": why}


def finished(path):
    """Whether a sub-agent's `agent-<agent>.meta.json` says it finished (an unreadable one: not finished)."""
    with contextlib.suppress(OSError, ValueError, AttributeError):
        with open(path[:-len(".jsonl")] + ".meta.json", encoding="utf-8") as f:
            return json.load(f).get("finished") is True
    return False


def now_pending(path, parent=None):
    """Whether the transcript's own loop holds a `rung_record.py now` Bash call whose result has not come: the call running."""
    agent, calls, answered = os.path.basename(path)[len("agent-"):-6] if parent else None, set(), set()
    with open(path, encoding="utf-8", errors="replace") as f:
        for line in f:
            try:
                r = json.loads(line)
            except ValueError:
                continue
            m = r.get("message") if isinstance(r, dict) else None
            if not isinstance(m, dict) or not isinstance(m.get("content"), list) or not own_record(r, parent, agent):
                continue
            for c in m["content"]:
                if not isinstance(c, dict):
                    continue
                if r.get("type") == "assistant" and c.get("type") == "tool_use" and NOW_RE.search(str((c.get("input") or {}).get("command", ""))):
                    calls.add(c.get("id"))
                elif r.get("type") == "user" and c.get("type") == "tool_result":
                    answered.add(c.get("tool_use_id"))
    return bool(calls - answered)


def now_callers(path):
    """[(file, parent)] whose `now` call is running: the session file's main loop and each unfinished sub-agent it spawned.
    The caller is named by its own call, never by a time: a sub-agent's shell carries its parent's session id (L-21)."""
    sid = os.path.basename(path)[:-6]
    return [(f, p) for f, p in [(path, None)] + [(x, sid) for x in subagent_files(path) if not finished(x)] if now_pending(f, p)]


def now_state(dirs, sid, env_level):
    path = find_session(dirs, sid)
    if not path:
        return no_model("no session file under %s" % (", ".join(dirs) or "the working folder's Claude Code folders"))
    callers, until = now_callers(path), time.monotonic() + NOW_WAIT
    while not callers and time.monotonic() < until and any(not finished(x) for x in subagent_files(path)):
        time.sleep(0.1)                         # the running call's record is written just after the call starts
        callers = now_callers(path)
    if not any(p for _, p in callers):         # no sub-agent's call running: the session's main loop, as before
        callers = [(path, None)]
    got = []
    for f, p in callers:
        req = pick_now([q for k, q in read_session(f, p)["events"] if k == "req"])
        if not req or not req["model"]:
            return no_model("no %s request in %s" % ("sub-agent" if p else "main-loop", os.path.basename(f)))
        got.append((req["model"], level_of(req, env_level)))
    if len(set(got)) > 1:
        return no_model("%d `now` calls running at once on different rungs (%s)" % (
            len(got), ", ".join("%s: %s" % (os.path.basename(f), rung_name(*g)) for (f, _), g in zip(callers, got))))
    model, lvl = got[0]
    return {"model": model, "level": lvl, "rung": rung_name(model, lvl), "why": None}


def milestone_prefix(folder):
    """`m1` -> `M1`, `m1b` -> `M1b`: §A.1 spells a milestone with its `m` raised and its letter kept."""
    return "M" + folder[1:]


def named(texts, own):
    """The block id a launch prompt names, in either form: `do task T47` takes its milestone from the plan opened in the same
    prompt and names no block without one ('', as a bare `do task` names none: the prompt ends the block before it);
    None when the prompt names nothing."""
    pre, found = None, None
    for t in texts:
        o = OPENED_RE.search(t) if t.lstrip().startswith("<ide_opened_file>") else None
        if o:
            pre = milestone_prefix(o.group(1))
    for t in texts:
        if t.lstrip().startswith("<"):
            continue
        m = EXEC_RE.search(t)
        if m:
            found = m.group(1)
        else:
            m = DO_RE.search(t)
            if m:
                found = m.group(1) if re.match(r"M[\d.]+[a-z]?-", m.group(1)) else ("%s-%s" % (pre, m.group(1)) if pre else "")
            elif BARE_RE.search(t):
                found = ""
    return found


def attribute(sessions, own):
    """{session id: (session, {block id: [request]} named by a launch prompt, [request] before any)}."""
    out = {}
    for s in sessions:
        cur, groups, free = None, {}, []
        for kind, x in s["events"]:
            if kind == "prompt":
                n = named(x, own)
                cur = cur if n is None else n
            elif cur:
                groups.setdefault(cur, []).append(x)
            else:
                free.append(x)
        out[s["id"]] = (s, groups, free)
    return out


# ---------------------------------------------------------------- cost
def session_cost(s):
    c = s["cost"] or {}
    t = c.get("totalCostUSD")
    return float(t) if isinstance(t, (int, float)) else None


def split_cost(total, raw, denom):
    """{block: usd}: the session's cost by each block's share of the requests' priced tokens."""
    if len(raw) == 1 and denom is None:
        return {b: total for b in raw}
    return {b: total * v / (denom if denom else sum(raw.values()) or 1) for b, v in raw.items()}


def list_rate(model, prompt=0):
    """USD per weight unit at first-party list prices; None for a model the table does not hold. `prompt`: the request's prompt tokens,
    for a model that prices a long prompt higher (LONG_PROMPT)."""
    key = _model_key(model)
    p = PRICES.get(key)
    if p and key in LONG_PROMPT and prompt > LONG_PROMPT[key][0]:
        p = LONG_PROMPT[key][1]
    return p[0] / 1e6 if p else None


def folder_rates(sessions):
    """{folder: {model: USD per weight unit}} from each folder's sessions that hold a cost line: the `modelUsage` cost over
    that model's weighted tokens (a model the usage record leaves out, or prices at 0, gives no rate)."""
    cost, wt = collections.defaultdict(float), collections.defaultdict(float)
    for s in sessions:
        if session_cost(s) is None:
            continue
        usage, per = (s["cost"] or {}).get("modelUsage") or {}, collections.Counter()
        for k, q in s["events"]:
            if k == "req":
                per[q["model"]] += weight(q)
        for m, w in per.items():
            c = (usage.get(m) or {}).get("costUSD") or 0
            if c > 0 and w > 0:
                cost[(s["dir"], m)] += c
                wt[(s["dir"], m)] += w
    out = {}
    for (d, m), c in cost.items():
        out.setdefault(d, {})[m] = c / wt[(d, m)]
    return out


def token_cost(reqs, rates):
    """(usd, basis) for requests of a session with no cost line: its own tokens at the folder's rate for each model, else
    at list prices; (None, None) when a model has neither."""
    usd, basis = 0.0, 1
    for q in reqs:
        r = rates.get(q["model"])
        if r is None:
            r, basis = list_rate(q["model"], sum(q["u"][:3])), 2
            if r is None:
                return None, None
        usd += weight(q) * r
    return usd, BASIS[basis]


def block_costs(s, groups, whole_session=True, rates=None):
    """{block: (usd or None, basis)} for one session's `groups` {block: [request]}; the session's own per-model rates price
    the tokens (modelUsage cost over the model's tokens), the total is the client's own `totalCostUSD`. A session with no
    cost line is priced from its tokens (`token_cost`) — exclusively: a total and a price never add."""
    total = session_cost(s)
    if total is None:
        return {b: token_cost(qs, rates or {}) for b, qs in groups.items()}
    every = [x for k, x in s["events"] if k == "req"]
    per_model = collections.Counter()
    for q in every:
        per_model[q["model"]] += weight(q)
    usage = (s["cost"] or {}).get("modelUsage") or {}
    rate = {m: (usage.get(m) or {}).get("costUSD", 0) / w if w else 0 for m, w in per_model.items()}
    raw = {b: sum(weight(q) * (rate.get(q["model"]) or 1) for q in qs) for b, qs in groups.items()}
    denom = None if whole_session else sum(weight(q) * (rate.get(q["model"]) or 1) for q in every)
    return {b: (v, BASIS[0]) for b, v in split_cost(total, raw, denom).items()}


# ---------------------------------------------------------------- the plan and the loop records
def read_blocks(plan_path):
    """{id: {heading, state, status, text}} over the plan and its archives; the plan's own status wins."""
    files = [plan_path] + sorted(glob.glob(os.path.join(os.path.dirname(plan_path) or ".", "*archive*.md")))
    out = {}
    for f in files:
        lines = P.read_text(f)[0].split("\n")
        for b in P.find_blocks(lines, P.fence_mask(lines)):
            e = out.setdefault(b.id, {"heading": b.heading, "state": None, "status": "", "text": ""})
            if f == plan_path or not e["state"]:
                e["heading"], e["state"], e["status"] = b.heading, b.state, b.status_text or ""
            e["text"] += "\n".join(b.body) + "\n"
    return out


def block_type(bid, kept, heading):
    if bid in kept:
        return kept[bid]
    t = P.id_type(bid)
    if t:
        return t[0][0] if t[0] else None
    tag = P.type_tag(heading)
    return next((w for w in P.TYPES if tag and w in tag.group(1)), None)


def claim_of(recs):
    """(the claim run, whether it is a fallback): the first `claim` record (a v13 task's `--claim`, M1-D21); a block with
    none (a v12.3 plan, a V) the first `changed` or `all` record; else the first of any mode, flagged. A red while a
    scope iterates is never the claim: the text says it never ends a try."""
    for modes in (("claim",), ("changed", "all")):
        for r in recs:
            if r.get("mode") in modes:
                return r, False
    return (recs[0], True) if recs else (None, False)


def read_loops(plan_path):
    by = collections.defaultdict(list)
    with contextlib.suppress(OSError):
        with open(os.path.join(os.path.dirname(plan_path) or ".", "logs", "loop_times.jsonl"), encoding="utf-8") as f:
            for line in f:
                try:
                    r = json.loads(line)
                except ValueError:
                    continue
                if isinstance(r, dict) and isinstance(r.get("task"), str):
                    by[r["task"]].append(r)
    return by


def charged_tasks(plan_path):
    """The ids a campaign's record charges a GREEN plant (item 10, §14.5 (6)): a `redarm` record's scope entry
    `"charged": {"<plant>": "<task>"}` names the task whose claim left that plant `arm owed` - one id however many plants
    it is charged, the exact id only (another milestone's record charges its own prefix's blocks, never this plan's)."""
    out = set()
    with contextlib.suppress(OSError):
        with open(os.path.join(os.path.dirname(plan_path) or ".", "logs", "loop_times.jsonl"), encoding="utf-8") as f:
            for line in f:
                try:
                    r = json.loads(line)
                except ValueError:
                    continue
                scopes = r.get("scopes") if isinstance(r, dict) and r.get("mode") == "redarm" else None
                for e in scopes.values() if isinstance(scopes, dict) else ():
                    ch = e.get("charged") if isinstance(e, dict) else None
                    if isinstance(ch, dict):
                        out.update(t for t in ch.values() if isinstance(t, str))
    return out


def trace_targets(b, own):
    """The ids a D block's `Caused by:` line names — the block whose work it repairs: those of the clause the line opens with
    (before a `(`, a `;` or a ` — `). A line opening `unknown` names none, whatever its explanation mentions; the order clause,
    `(raised by …)`, a Flow row and `Raised/Filed/Fired by:` name the finder, never the cause; no line names none."""
    out = set()
    for ln in b["text"].split("\n"):
        m = re.match(r"- Caused by:(.*)", ln)
        if m and not UNKNOWN_CAUSE_RE.match(m.group(1)):
            out.update(CAUSE_RE.findall(CAUSE_END_RE.split(m.group(1), 1)[0]))
    return out


def handoff_chunks(text):
    """The `- Handoff…` fields of a block's text, each with its continuation lines (up to the next `- ` field or blank line)."""
    out, cur = [], None
    for ln in text.split("\n"):
        if ln.startswith("- Handoff"):
            cur = [ln]
            out.append(cur)
        elif cur is not None and ln.strip() and not ln.startswith("- "):
            cur.append(ln)
        else:
            cur = None
    return ["\n".join(c) for c in out]


def archived_block(text, plan_dir):
    """The text of the block a stub's `- Full block: <file> § <id>` names, in that file beside the plan; '' when none."""
    m = FULL_BLOCK_RE.search(text)
    if not m:
        return ""
    try:
        lines = P.read_text(os.path.join(plan_dir, m.group(1)))[0].split("\n")
        return "\n".join("\n".join(b.body) for b in P.find_blocks(lines, P.fence_mask(lines)) if b.id == m.group(2))
    except (OSError, ValueError):
        return ""


def quoted_rung(chunks):
    """The rung of the first `model=<id> level=<level>` quoted in the handoff chunks, else None."""
    for c in chunks:
        m = QUOTE_RE.search(c)
        if m:
            return rung_name(m.group(1), m.group(2))
    return None


def handoff_rung(b, plan_dir):
    """The rung a block's handoff names, for a block with no session readable: the quoted `model=<id> level=<level>` on any line
    of the field (§B.3), then the same in the block an archived stub points at, then the prose of the field's first lines
    (`ran on Sonnet 5.5, high`); None when it names none."""
    own = handoff_chunks(b["text"])
    both = own + handoff_chunks(archived_block(b["text"], plan_dir))
    q = quoted_rung(both)
    if q:
        return q
    h = RUNG_RE.search("\n".join(l for l in b["text"].split("\n") if l.startswith("- Handoff")))
    return "%s %s, %s" % h.groups() if h else None


def ladder_of(plan_path):
    """([rung strongest first], usual) from the header's `Models:` line - the first one above the first block, outside a
    fence, as plan.py reads it, however far down the header it sits; ([], None) when it holds no ladder."""
    lines = P.read_text(plan_path)[0].split("\n")
    mask = P.fence_mask(lines)
    for i in range(P.header_end(lines, P.find_blocks(lines, mask))):
        m = None if mask[i] else LADDER_RE.match(lines[i])
        if m:
            rungs, usual = [], None
            for piece in m.group(1).split(" — ")[-1].split(" · "):
                k = MARK_RE.match(piece.strip())
                if k:
                    rungs.append(k.group(1))
                    usual = k.group(1) if k.group(2) and "usual" in k.group(2) else usual
            return rungs, usual
    return [], None


# ---------------------------------------------------------------- the record
def main_rung(reqs):
    """(the rung most of the main-loop requests ran on or None, whether another rung ran >=10%)."""
    main = collections.Counter(rung_name(q["model"], q["effort"]) for q in reqs if is_main(q))
    top = main.most_common(1)
    return (top[0][0], any(n / sum(main.values()) >= MIXED for r, n in main.items() if r != top[0][0])) if top else (None, False)


def rung_of(parts, rec):
    """(rung, mixed, why, later): the block's rung is the main-loop rung of the session holding its claim run — the claim's
    time inside that session's requests; else its first session, `why` saying so — and `later` the other rungs of its later
    sessions (an escalation: its cost and the claim's verdict stay with the first rung's class)."""
    when, i, why = local(rec.get("ts")) if rec else None, 0, "first session: no claim record"
    if rec:
        why = "first session: claim time in no session"
        for n, p in enumerate(parts):
            ts = [q["ts"] for q in p["reqs"] if q["ts"]]
            if when and ts and min(ts) <= when <= max(ts) + CLAIM_SLACK:
                i, why = n, "session of the claim run"
                break
    rung, mixed = main_rung(parts[i]["reqs"])
    later = []
    for p in parts[i + 1:]:
        r = main_rung(p["reqs"])[0]
        if r and r != rung and r not in later:
            later.append(r)
    return rung, mixed, why, later


def own_parts(parts):
    """A block a sub-agent ran (its launch prompt names the block) is read from that sub-agent's transcript: the main loop of
    the session that spawned it - an orchestrator's dispatch and plan edits - is not the block's, though a prompt there names
    it. Another session naming the block stays (L-21)."""
    parents = {p["parent"] for p in parts if p["parent"]}
    return [p for p in parts if p["sid"] not in parents]


def stamped(s):
    """Whether a session's requests no prompt names may join a block by its Status's stamps: a main loop's only - a sub-agent
    whose launch prompt names no block is never matched to one by time (L-21)."""
    return not s["parent"]


def build(plan_path, since, sess_dirs, stats=None, moved=()):
    """`sess_dirs` are read whole; `moved` (a moved project's earlier folders) only for the sessions `claims` gives this plan,
    one that another plan also claims counting for neither (`stats["twice"]`); `stats["folders"]` the folders read."""
    blocks = read_blocks(plan_path)
    own = next((i.split("-", 1)[0] for i in blocks), "M0")
    kept = {m.group(1): m.group(2) for m in P.KIND_KEPT_RE.finditer(P.read_text(plan_path)[0])}
    sessions, folders, twice = [], list(sess_dirs), []
    for d in sess_dirs:
        for f, parent in session_files(d):
            with contextlib.suppress(OSError):
                sessions.append(read_session(f, parent))
    tail, have = plan_tail(plan_path), {s["id"] for s in sessions}
    for d in moved:
        for f, parent in session_files(d):
            with contextlib.suppress(OSError):
                s = read_session(f, parent)
                mine, other = claims(s, plan_path, tail, set(blocks), own) if tail and s["id"] not in have else (False, False)
                if mine and other:
                    twice.append(s["id"])
                elif mine:
                    sessions.append(s)
                    have.add(s["id"])
                    if d not in folders:
                        folders.append(d)
    if stats is not None:
        stats["folders"], stats["twice"] = folders, twice
    att = attribute(sessions, own)
    rates = folder_rates(sessions)
    priced = {sid: block_costs(s, groups, rates=rates.get(s["dir"], {})) for sid, (s, groups, free) in att.items()}
    loops, charged = read_loops(plan_path), charged_tasks(plan_path)
    ids = [i for i, b in blocks.items() if b["state"] == "DONE" and (not since or (DATE_RE.search(b["status"]) or [""])[0] >= since)
           and block_type(i, kept, b["heading"])]
    rows = {}
    for bid in ids:
        b, ds = blocks[bid], DONE_RE.search(blocks[bid]["status"])
        parts, via = [], "prompt"
        for sid, (s, groups, free) in att.items():
            if bid in groups:
                parts.append(dict(zip(("usd", "basis"), priced[sid][bid]), sid=sid, parent=s["parent"], reqs=groups[bid]))
        parts = own_parts(parts)
        if not parts and ds:
            end = datetime.datetime.strptime(ds.group(1) + " " + ds.group(2), "%Y-%m-%d %H:%M")
            start = datetime.datetime.strptime(ds.group(1) + " " + (ds.group(3) or "00:00"), "%Y-%m-%d %H:%M") \
                if ds.group(3) else end - datetime.timedelta(minutes=15)
            for sid, (s, groups, free) in att.items():
                win = [q for q in free if stamped(s) and q["ts"] and start <= q["ts"] <= end + datetime.timedelta(minutes=1)]
                if win:
                    parts.append(dict(zip(("usd", "basis"), block_costs(s, {bid: win}, whole_session=False,
                                                                        rates=rates.get(s["dir"], {}))[bid]), sid=sid, reqs=win))
                    via = "stamps"
        parts.sort(key=lambda p: min((q["ts"] for q in p["reqs"] if q["ts"]), default=datetime.datetime.max))
        rec, fallback = claim_of(loops.get(bid, []))
        rung, mixed, why, later = rung_of(parts, rec) if parts else (None, False, "no session", [])
        rung = rung or handoff_rung(b, os.path.dirname(plan_path)) or "unknown"
        cost = None if any(p["usd"] is None for p in parts) else sum(p["usd"] for p in parts)
        e = bool(re.search(r"^- Sizing: E\b", b["text"], re.M))
        rows[bid] = {"id": bid, "type": block_type(bid, kept, b["heading"]), "e": e, "rung": rung, "mixed": mixed,
                     "rung_basis": why, "escalated": later,
                     "claim": (rec.get("verdict") if rec else None), "charged": bid in charged, "claim_mode": rec.get("mode") if rec else None,
                     "claim_fallback": fallback, "cost_usd": (round(cost, 4) if parts and cost is not None else None),
                     "cost_basis": max((p["basis"] for p in parts if p["basis"]), key=BASIS.index, default=None),
                     "client_usd": sum(p["usd"] for p in parts if p["basis"] == BASIS[0]),
                     "sessions": [p["sid"] for p in parts], "via": via if parts else "handoff", "traced_d": []}
    unjoined = []
    for did, b in blocks.items():
        if did in rows and re.match(r"D\d|DBG", P.id_tail(did)):
            joined = False
            for t in trace_targets(b, own):
                if t in rows and did != t:
                    rows[t]["traced_d"].append(did)
                    joined = True
            if not joined:
                unjoined.append(did)
    for r in rows.values():
        extra = [rows[d]["cost_usd"] for d in r["traced_d"]]
        r["total_usd"] = None if r["cost_usd"] is None else round(r["cost_usd"] + sum(c or 0 for c in extra), 4)
    if stats is not None:
        stats["d_unjoined"] = unjoined
    return list(rows.values())


def classes_of(rows, rungs, usual):
    grp = collections.defaultdict(list)
    for r in rows:
        grp[(r["type"] + ("·E" if r["e"] else ""), r["rung"])].append(r)
    mean = lambda v: round(sum(v) / len(v), 4) if v else None
    out = []
    for (cls, rung), rs in sorted(grp.items()):
        tries = [x["claim"] == "GO" and not x.get("charged") for x in rs if x["claim"] or x.get("charged")]   # item 10: a charged block missed
        out.append({"class": cls, "rung": rung, "n": len(rs), "first_try": round(sum(tries) / len(tries), 3) if tries else None,
                    "tries": "%d/%d" % (sum(tries), len(tries)) if tries else "n/a", "cost_per_done": mean([x["total_usd"] for x in rs if x["total_usd"] is not None])})
    usual_build = mean([x["total_usd"] for x in rows if x["type"] == "BUILD" and x["rung"] == usual and x["total_usd"] is not None])
    for c in out:
        c["verdict"] = verdict_of(c, out, rungs, usual, usual_build)
    return out


def verdict_of(c, out, rungs, usual, usual_build):
    """§0 rule (4)'s reading for one class: `cheaper on <rung>`, `costs more on <rung>`, `n<10`, else why not."""
    if not usual:
        return "no (usual) rung in the header"
    if c["rung"] == usual:
        return "usual"
    if c["rung"] not in rungs or rungs.index(c["rung"]) < rungs.index(usual):
        return "above (usual)" if c["rung"] in rungs else "off the ladder"
    if c["n"] < MIN_CLASS:
        return "n<10"
    twin = next((o for o in out if o["class"] == c["class"] and o["rung"] == usual and o["n"] >= MIN_CLASS), None)
    base, vs = (twin["cost_per_done"], "same class on (usual)") if twin else (usual_build, "(usual) BUILD blocks, all classes")
    if base is None or c["cost_per_done"] is None:
        return "list prices (no cost read)"
    return "%s on %s · vs %s" % ("costs more" if c["cost_per_done"] > base else "cheaper", c["rung"], vs)


# ---------------------------------------------------------------- the calls
def cmd_report(a):
    plan = a.plan or next(iter(sorted(glob.glob("milestones/*/*_implementation_plan.md"), key=os.path.getmtime, reverse=True)), None)
    if not plan or not os.path.isfile(plan):
        return finish(a, "report: 0 blocks", None, "no plan found (--plan <file>)")
    dirs = session_dirs(a.sessions)
    stats = {}
    rows = build(plan, a.since, dirs, stats, [] if a.sessions else moved_dirs(plan, dirs))
    rungs, usual = ladder_of(plan)
    cls = classes_of(rows, rungs, usual)
    bare = [r for r in rows if not r["sessions"]]
    priced = lambda basis: [r for r in rows if r["cost_basis"] == basis]
    counts = ("report: %d DONE blocks · %d class/rung rows · %d session folder(s) (%s)%s · %d block(s) with no session file readable"
              "%s · %d block(s) priced from tokens (a session file with no cost line) · %d priced from list prices · "
              "%d D block(s) naming no cause in the record · $%.2f read from the sessions' own cost" % (
                  len(rows), len(cls), len(stats["folders"]), ", ".join(os.path.basename(d) for d in stats["folders"]) or "none",
                  " · %d session(s) two plans claim, counted for neither (%s)" % (len(stats["twice"]), ", ".join(stats["twice"]))
                  if stats["twice"] else "", len(bare), " (rung from the handoff, cost null)" if bare else "",
                  len(priced(BASIS[1])), len(priced(BASIS[2])), len(stats["d_unjoined"]), sum(r["client_usd"] for r in rows)))
    lines = ["%s on %s: %d block(s) · first-try %s · %s per DONE block · %s" % (
        c["class"], c["rung"], c["n"], c["tries"], "$%.2f" % c["cost_per_done"] if c["cost_per_done"] is not None else "n/a",
        c["verdict"]) for c in cls]
    if a.blocks:
        lines += ["%s %s%s%s: %s · claim %s%s · %s%s · D %s" % (
            r["id"], r["rung"], " (mixed)" if r["mixed"] else "", " (escalated to %s)" % ", ".join(r["escalated"]) if r["escalated"] else "",
            r["via"], r["claim"], (" (%s)" % r["claim_mode"] if r["claim_fallback"] else "") + (" · charged a GREEN plant" if r["charged"] else ""),
            "$%.2f" % r["cost_usd"] if r["cost_usd"] is not None else "no cost",
            " (%s)" % r["cost_basis"] if r["cost_basis"] not in (None, BASIS[0]) else "",
            ",".join(r["traced_d"]) or "-") for r in rows]
    return finish(a, counts, {"blocks": rows, "classes": cls, "d_unjoined": stats["d_unjoined"], "folders": stats["folders"],
                              "claimed_twice": stats["twice"]}, report_nogo(rows), lines)


def report_nogo(rows):
    """The reason a report is NO-GO, else None: no DONE block, or none with a session file readable (a cost of null for all)."""
    if not rows:
        return "no DONE block read"
    if not any(r["sessions"] for r in rows):
        return "%d DONE blocks, none with a session file readable — pass --sessions <dir>" % len(rows)
    return None


def finish(a, counts, data, nogo, lines=()):
    if a.json:
        print(json.dumps({"cmd": "report", "counts": counts, "verdict": "NO-GO" if nogo else "GO", "data": data or {}}, indent=1))
    else:
        print(counts)
        for ln in lines:
            print(ln)
        print("=== NO-GO: %s ===" % nogo if nogo else "=== GO ===")
    return 1 if nogo else 0


# ---------------------------------------------------------------- the switch plugin: installed here?
def windows():
    return os.name == "nt"


def same_path(a, b, nt):
    m = ntpath if nt else posixpath
    return m.normcase(m.normpath(a)) == m.normcase(m.normpath(b))


def scope_here(entry, root, nt):
    """An install counts here when user-scoped, or project- or local-scoped to this very folder."""
    if entry.get("scope") == "user":
        return True
    p = entry.get("projectPath")
    return isinstance(p, str) and bool(p) and same_path(p, root, nt)


def triple(s):
    """`12.2.1` -> (12, 2, 1); anything else None."""
    m = re.fullmatch(r"(\d+)\.(\d+)\.(\d+)", s) if isinstance(s, str) else None
    return tuple(int(x) for x in m.groups()) if m else None


def beside_version(tdir):
    """The VERSION of the switch.mjs beside this tool, as a triple; None when the file is not there or holds none."""
    try:
        with open(os.path.join(tdir, "switch.mjs"), encoding="utf-8") as f:
            m = re.search(r"^const VERSION = '([^']*)'", f.read(), re.M)
    except OSError:
        return None
    return triple(m.group(1)) if m else None


def hook_current(entry, tdir):
    """Whether an install's hook module (`<installPath>/hooks/switch.mjs`) is the switch.mjs in `tdir`, byte for byte once
    CRLF line endings are read as LF (a Windows copy of the same hook; a CR before a LF is the only byte set aside, a stray
    CR still differs); None when the record names no `installPath`. An unreadable hook raises OSError."""
    p = entry.get("installPath")
    if not isinstance(p, str) or not p:
        return None
    with open(os.path.join(p, "hooks", "switch.mjs"), "rb") as f, open(os.path.join(tdir, "switch.mjs"), "rb") as g:
        return f.read().replace(b"\r\n", b"\n") == g.read().replace(b"\r\n", b"\n")


def plugin_state(cfg, root, nt, want=None, tdir=None):
    """`installed` · `stale` (the newest install that counts here is older than `want`, the VERSION of the switch.mjs
    beside the tool; or, at that very version, its hook differs from that switch.mjs, byte for byte, CRLF read as LF: a rebuild at the
    same version, a `RUNGS` re-add; a newer one is installed, versions compared, not bytes) · `missing` (no record, or no
    install that counts here) · `unknown` (the record unreadable, a counting install with no readable version when `want`
    is set, or its hook unreadable at its `installPath`). With no `tdir`, versions only."""
    path = os.path.join(cfg, "plugins", "installed_plugins.json")
    if not os.path.exists(path):
        return "missing"
    try:
        with open(path, encoding="utf-8") as f:
            entries = json.load(f)["plugins"].get("%s@%s" % (PLUGIN, MARKET), [])
        if not isinstance(entries, list):
            return "unknown"
        here = [e for e in entries if scope_here(e, root, nt)]
        if not here:
            return "missing"
        if want is None:
            return "installed"
        have = [(v, e) for v, e in ((triple(e.get("version")), e) for e in here) if v]
        if not have:
            return "unknown"
        top = max(v for v, _ in have)
        if top != want:
            return "installed" if top > want else "stale"
        if tdir is None:
            return "installed"
        return "installed" if any(hook_current(e, tdir) is not False for v, e in have if v == top) else "stale"
    except (OSError, ValueError, KeyError, TypeError, AttributeError):
        return "unknown"


def client_path():
    """The running client (`$CLAUDE_CODE_EXECPATH`), else `claude` — never a `claude` looked up on the PATH, which can be an older one."""
    return os.environ.get("CLAUDE_CODE_EXECPATH") or "claude"


def quoted(s, nt):
    """One double-quoted argument: PowerShell escapes ` " $ with a backtick, a POSIX shell \\ " $ ` with a backslash."""
    return '"%s"' % (re.sub(r'([`"$])', r"`\1", s) if nt else re.sub(r'([\\"$`])', r"\\\1", s))


def install_line(client, switch, folder, nt, stale=False):
    """This machine's install line: the build first (`node <switch.mjs> build --out <folder>`), then the client's two
    plugin calls - one PowerShell line on Windows, one POSIX shell line elsewhere. The last call is `plugin install`
    for `missing`; for `stale` it is `plugin update`, because the client answers `install` on an id already installed
    with "already installed" and leaves the recorded version old (Claude Code 2.1.289)."""
    c, s, d, pid = quoted(client, nt), quoted(switch, nt), quoted(folder, nt), "%s@%s" % (PLUGIN, MARKET)
    last = "plugin %s %s --scope user" % ("update" if stale else "install", pid)
    if nt:
        return "node %s build --out %s; & %s plugin marketplace add %s; & %s %s" % (s, d, c, d, c, last)
    return "node %s build --out %s && %s plugin marketplace add %s && %s %s" % (s, d, c, d, c, last)


def plugin_report(root, nt, tdir=None):
    """(state, install line or None); a crash reads `unknown`, so the model and level line always prints. The install
    line (on `missing` and `stale`) builds from the switch.mjs beside this tool into the client's own folder - never
    inside a checkout."""
    m = ntpath if nt else posixpath
    tdir = tdir or os.path.dirname(os.path.abspath(__file__))
    try:
        state = plugin_state(config_dir(), root, nt, beside_version(tdir), tdir)
    except Exception:                       # never let the plugin read hide the model and level
        return "unknown", None
    if state not in ("missing", "stale"):
        return state, None
    return state, install_line(client_path(), m.join(tdir, "switch.mjs"), m.join(config_dir(), PLUGIN + "-src"), nt, state == "stale")


def cmd_now(a):
    env = os.environ.get("CLAUDE_EFFORT") or ""
    s = now_state(session_dirs(a.sessions), os.environ.get("CLAUDE_CODE_SESSION_ID"), env)   # the model and level first
    nogo = s["model"] is None
    plugin, install = plugin_report(os.getcwd(), windows())
    if a.json:
        print(json.dumps({"cmd": "now", "model": s["model"], "level": s["level"], "rung": s["rung"], "env_level": env,
                          "plugin": plugin, "install": install}))
    elif nogo:
        print("model unknown (%s)\n=== NO-GO: no model read ===" % s["why"])
    else:
        print("model=%s level=%s plugin=%s" % (s["model"], s["level"] or "none", plugin))   # one short line, read in the chat
        if install:
            print("install: " + install)       # on `missing` and `stale` only
    return 1 if nogo else 0


# ---------------------------------------------------------------- selftest
FIXTURE_PLAN = """# M9 - fixture plan
Models: Claude Code — Opus 5.5, high (usual) · Sonnet 5.5, high · Sonnet 5.5, medium — strongest first; read 2026-10-05 from the probe

## M9-T1 · The first task · **BUILD** · Sonnet 5.5, high
- Status: DONE (2026-10-05 10:30)
- Handoff: ran on Sonnet 5.5, high.

## M9-D1 · A bug found while on the first task, caused by the third · **BUILD** · Opus 5.5, high · (raised by T1)
- Status: DONE (2026-10-05 10:40)
- Caused by: M9-T3 whose work it repairs

## M9-D2 · A second bug, caused by the first task · **BUILD** · Opus 5.5, high · (AFTER M9-D1)
- Status: DONE (2026-10-05 10:41)
- Filed by: M9-T1's reviewer
- Caused by: M9-T1

## M9-D3 · A bug whose cause is not measured · **BUILD** · Opus 5.5, high · (raised by T2)
- Status: DONE (2026-10-05 10:42)
- Caused by: unknown

## M9-D4 · A bug whose cause is outside the record · **BUILD** · Opus 5.5, high
- Status: DONE (2026-10-05 10:43)
- Caused by: M9-T99

## M9-T2 · Two blocks, one session · **BUILD** · Sonnet 5.5, high
- Status: DONE (2026-10-05 11:00)

## M9-T3 · The second of the pair · **BUILD** · Sonnet 5.5, high
- Status: DONE (2026-10-05 11:10)

## M9-T4 · No session file · **BUILD** · Sonnet 5.5, medium
- Status: DONE (2026-10-05 12:00)
- Handoff: Ran on Sonnet 5.5 (fast), medium, another box.

## M9-T5 · Found by its stamps · **BUILD** · Sonnet 5.5, medium
- Status: DONE (2026-10-05 13:20, started 13:00)

## M9-T6 · Escalated · **BUILD** · Sonnet 5.5, high
- Status: DONE (2026-10-05 15:30)

## M9-T7 · A session with no cost line · **BUILD** · Sonnet 5.5, high
- Status: DONE (2026-10-05 16:10)
"""


def _wr(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)


def _session(path, sid, events, total, usage, cwd=None):
    """events: ("p", text) | ("r", message id, model, effort, side, (in, cr, cc, out), local time, records[, a Bash call's
    (tool id, command)]) | ("t", tool id): that call's result."""
    out = []
    for e in events:
        if e[0] == "p":
            out.append({"type": "user", "message": {"content": [{"type": "text", "text": t} for t in e[1:]]}})
        elif e[0] == "t":
            out.append({"type": "user", "message": {"content": [{"type": "tool_result", "tool_use_id": e[1], "content": "ok"}]}})
        else:
            _, mid, model, effort, side, u, when, n = e[:8]
            ts = when.astimezone(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
            call = [{"type": "tool_use", "id": e[8][0], "name": "Bash", "input": {"command": e[8][1]}}] if len(e) > 8 else []
            for _i in range(n):
                out.append({"type": "assistant", "isSidechain": side, "effort": effort, "timestamp": ts, "message": {
                    "id": mid, "model": model, "content": call, "usage": {"input_tokens": u[0], "cache_read_input_tokens": u[1],
                                                         "cache_creation_input_tokens": u[2], "output_tokens": u[3]}}})
    if cwd:
        out = [dict(r, cwd=cwd) for r in out]
    if total is not None:
        out.append({"type": "cost-state", "totalCostUSD": total, "modelUsage": usage})
    _wr(path, "\n".join(json.dumps(r) for r in out) + "\n")


def _fixture(tmp):
    """A plan, its loop records and six sessions; returns (plan path, session folder)."""
    mdir, sdir = os.path.join(tmp, "milestones", "m9"), os.path.join(tmp, "sessions")
    plan = os.path.join(mdir, "m9_implementation_plan.md")
    at = lambda h, m: datetime.datetime(2026, 10, 5, h, m).astimezone().isoformat()
    _wr(plan, FIXTURE_PLAN)
    _wr(os.path.join(mdir, "logs", "loop_times.jsonl"), "\n".join(json.dumps(r) for r in (
        {"ts": "t1", "task": "M9-T1", "mode": "scope", "verdict": "NO-GO"},
        {"ts": at(10, 0), "task": "M9-T1", "mode": "changed", "verdict": "GO", "base": "M9-T1's start " + at(9, 0),
         "touched": {"added": ["a.py"], "modified": [], "deleted": []}, "seconds": 3.0, "loop_seconds": 1.5},
        {"ts": "t3", "task": "M9-T2", "mode": "all", "verdict": "NO-GO"},
        {"ts": "t4", "task": "M9-T3", "mode": "changed", "verdict": "GO"},
        {"ts": at(14, 10), "task": "M9-T6", "mode": "changed", "verdict": "NO-GO"},
        {"ts": at(15, 20), "task": "M9-T6", "mode": "changed", "verdict": "GO"},
        {"ts": at(16, 1), "task": "M9-T7", "mode": "changed", "verdict": "GO"})) + "\n")
    day = datetime.datetime(2026, 10, 5, 10, 0)
    opened = "<ide_opened_file>The user opened the file /x/milestones/m9/m9_implementation_plan.md in the IDE.</ide_opened_file>"
    sonnet, opus = "claude-sonnet-5-5", "claude-opus-5-5"
    use = lambda **k: {m: {"costUSD": c} for m, c in k.items()}
    _session(os.path.join(sdir, "s1.jsonl"), "s1", [
        ("p", opened, "read this and do task T1"),
        ("r", "m1", sonnet, "high", False, (2, 1000, 100, 200), day, 3),
        ("r", "m2", sonnet, "high", False, (2, 1000, 100, 200), day, 1),
        ("r", "m3", opus, "high", True, (2, 1000, 100, 200), day, 1)], 0.50, use(**{sonnet: 0.49, "claude-haiku-4-5-20251001": 0.01}))
    _session(os.path.join(sdir, "s2.jsonl"), "s2", [
        ("p", opened, "read this and do task D1"), ("r", "m4", opus, "high", False, (2, 500, 50, 100), day, 1)], 0.20, use(**{opus: 0.20}))
    _session(os.path.join(sdir, "s3.jsonl"), "s3", [
        ("p", opened, "read this and do task D2"), ("r", "m5", opus, "high", False, (2, 500, 50, 100), day, 1)], 0.10, use(**{opus: 0.10}))
    _session(os.path.join(sdir, "s4.jsonl"), "s4", [
        ("p", "Read milestones/m9/m9_implementation_plan.md and execute M9-T2"),
        ("r", "m6", sonnet, "high", False, (0, 0, 0, 300), day, 1),
        ("p", opened, "read this and do task T3"),
        ("r", "m7", sonnet, "high", False, (0, 0, 0, 100), day, 1)], 1.00, use(**{sonnet: 1.00}))
    _session(os.path.join(sdir, "s5.jsonl"), "s5", [
        ("p", "something unrelated"), ("r", "m8", sonnet, "medium", False, (0, 0, 0, 100),
                                       datetime.datetime(2026, 10, 5, 13, 10), 1)], 0.30, use(**{sonnet: 0.30}))
    t = lambda h, m: datetime.datetime(2026, 10, 5, h, m)
    _session(os.path.join(sdir, "s6.jsonl"), "s6", [
        ("p", opened, "read this and do task T6"),
        ("r", "m9", sonnet, "high", False, (0, 0, 0, 200), t(14, 0), 1),
        ("r", "m10", sonnet, "high", False, (0, 0, 0, 200), t(14, 20), 1)], 0.60, use(**{sonnet: 0.60}))
    _session(os.path.join(sdir, "s7.jsonl"), "s7", [
        ("p", opened, "read this and do task T6"),
        ("r", "m11", opus, "high", False, (0, 0, 0, 100), t(15, 0), 1),
        ("r", "m12", opus, "high", False, (0, 0, 0, 100), t(15, 10), 1),
        ("r", "m13", opus, "high", False, (0, 0, 0, 100), t(15, 20), 1)], 1.80, use(**{opus: 1.80}))
    _session(os.path.join(sdir, "s8.jsonl"), "s8", [
        ("p", opened, "read this and do task T7")] + [
        ("r", "m%d" % (14 + i), sonnet, "high", False, (0, 0, 0, 100), t(16, 0), 1) for i in range(5)], None, None)
    return plan, sdir


HANDOFF_PLAN = """# M9b - fixture plan, a letter-suffixed milestone
Models: Claude Code — Opus 5.5, high (usual) · Sonnet 5.5, high · Sonnet 5.5, medium — strongest first; read 2026-10-05 from the probe

## M9b-T1 · Read from its session · **BUILD** · Sonnet 5.5, high
- Status: DONE (2026-10-05 10:30)
- Handoff: ran on Sonnet 5.5, high.

## M9b-T2 · Prompt without its plan opened · **BUILD** · Sonnet 5.5, high
- Status: DONE (2026-10-05 11:30)
- Handoff: ran on Sonnet 5.5, medium on the other box.

## M9b-T3 · A quote on a continuation line beats the prose · **BUILD** · Sonnet 5.5, high
- Status: DONE (2026-10-05 12:30)
- Handoff: heading says Sonnet 5.5, high. Ran on the lead's picker,
  model=claude-opus-5-5 level=xhigh (rung_record now), on the box.
- Next: M9b-T4

## M9b-T4 · An archived stub · **BUILD** · Sonnet 5.5, high
- Status: DONE (2026-10-05 13:30) · archived by M9b-TC, 2026-10-06
- Handoff (one line): Exists: a.py.
- Full block: parked.md § M9b-T4

## M9b-D1 · Caused by: unknown, its words naming blocks · **BUILD** · Opus 5.5, high
- Status: DONE (2026-10-05 14:00)
- Caused by: unknown (M9b-T1 touched it, M9b-T2 did too)

## M9b-D2 · Two ids in the leading clause · **BUILD** · Opus 5.5, high
- Status: DONE (2026-10-05 14:10)
- Caused by: M9b-T2 first, M9b-T3 in passing

## M9b-D3 · Ids after the leading clause · **BUILD** · Opus 5.5, high
- Status: DONE (2026-10-05 14:20)
- Caused by: M9b-T1 (not M9b-T2); M9b-T3 raised it — M9b-T4 too
"""

PARKED = """## M9b-T4 · An archived stub · **BUILD** · Sonnet 5.5, high
- Status: DONE (2026-10-05 13:30)
- Handoff: Ran on model=claude-fable-5-2 level=high, on the box. Exists: a.py.
"""


CHARGES = (   # item 10's fixtures: a V's campaign records - T1 charged two GREEN plants, another milestone's M8-T3 one
    {"ts": "c1", "task": "M9-T7", "mode": "redarm", "verdict": "NO-GO", "scopes": {
        "s_a": {"plants": {"p1": "GREEN", "p2": "GREEN"}, "charged": {"p1": "M9-T1", "p2": "M9-T1"}}, "s_b": {"plants": {"p3": "RED"}}}},
    {"ts": "c2", "task": "M8-T9", "mode": "redarm", "verdict": "NO-GO", "scopes": {"s_a": {"charged": {"p1": "M8-T3"}}}},
    {"ts": "c3", "task": "M9-T3", "mode": "claim", "verdict": "GO", "scopes": {"s_a": {"charged": {"p1": "M9-T2"}}}})


def _charged_rows(tmp, plan, sdir, tag="ch"):
    """The fixture plan's rows with CHARGES appended to its loop records (the plan copied under `tmp/<tag>`)."""
    mdir = os.path.join(tmp, tag, "milestones", "m9")
    with open(os.path.join(os.path.dirname(plan), "logs", "loop_times.jsonl"), encoding="utf-8") as f:
        old = f.read()
    _wr(os.path.join(mdir, "m9_implementation_plan.md"), P.read_text(plan)[0])
    _wr(os.path.join(mdir, "logs", "loop_times.jsonl"), old + "\n".join(json.dumps(r) for r in CHARGES) + "\n")
    return {r["id"]: r for r in build(os.path.join(mdir, "m9_implementation_plan.md"), None, [sdir])}


def _charge_ignored(plan_path):
    return set()


def _tail_charged(plan_path, real=charged_tasks):
    """The bug: a charge matched by the id's tail - another milestone's M8-T3 read against this plan's M9-T3."""
    return {"M9-" + t.split("-", 1)[1] for t in real(plan_path)}


def _charge_per_plant(rows, rungs, usual, real=classes_of):
    """The bug: a charge a miss each time - a block charged twice counted as two misses."""
    return real([dict(r) for r in rows] + [dict(r, claim="NO-GO") for r in rows if r.get("charged")], rungs, usual)


def _handoff_fixture(tmp):
    """A letter-suffixed plan, its parked archive and three sessions; returns (plan path, session folder)."""
    mdir, sdir = os.path.join(tmp, "milestones", "m9b"), os.path.join(tmp, "sessions")
    plan = os.path.join(mdir, "m9b_implementation_plan.md")
    _wr(plan, HANDOFF_PLAN)
    _wr(os.path.join(mdir, "parked.md"), PARKED)
    day = datetime.datetime(2026, 10, 5, 10, 0)
    opened = "<ide_opened_file>The user opened the file /x/milestones/m9b/m9b_implementation_plan.md in the IDE.</ide_opened_file>"
    opus = "claude-opus-5-5"
    _session(os.path.join(sdir, "a.jsonl"), "a", [
        ("p", opened, "do task T1"), ("r", "a1", opus, "xhigh", False, (0, 0, 0, 100), day, 1),
        ("p", "do task"), ("r", "a2", opus, "xhigh", False, (0, 0, 0, 100), day, 1)], 0.2, {opus: {"costUSD": 0.2}})
    _session(os.path.join(sdir, "b.jsonl"), "b", [
        ("p", "do task T2"), ("r", "b1", opus, "xhigh", False, (0, 0, 0, 100), day, 1)], 0.1, {opus: {"costUSD": 0.1}})
    return plan, sdir


def _rows(plan, sdir):
    return {r["id"]: r for r in build(plan, None, [sdir])}


def _cost_from_tokens(s):
    return sum(weight(x) for k, x in s["events"] if k == "req") * 1e-6


def _finder_marks(b, own):
    """The old reading: the order clause, `(raised by …)` and `Filed by:` lines — the block that found a D, not its cause."""
    out = set()
    for ln in [b["heading"]] + [l for l in b["text"].split("\n") if re.match(r"- (?:Raised|Filed|Fired) by", l)]:
        for m in re.finditer(r"(?:(?:raised|filed|fired) by:?\**\s*`?|\(AFTER )([A-Za-z][A-Za-z0-9.-]*[A-Za-z0-9])", ln, re.I):
            out.add(m.group(1) if re.match(r"M[\d.]+[a-z]?-", m.group(1)) else "%s-%s" % (own, m.group(1)))
    return out


def _most_requests_rung(parts, rec):
    """The old reading: the rung most of the block's main-loop requests ran on, over all its sessions."""
    rung, mixed = main_rung([q for p in parts for q in p["reqs"]])
    return rung, mixed, "all sessions", []


def _no_price(reqs, rates):
    return None, None


def _scoped_first(recs):
    return (recs[0], False) if recs else (None, False)


def _claim_blind(recs):
    """The reading before M1-D21: the first `changed` or `all` record, else the first of any mode - a v13 task's `claim`
    record never read as its claim."""
    for r in recs:
        if r.get("mode") in ("changed", "all"):
            return r, False
    return (recs[0], True) if recs else (None, False)


V13_TRIES = (   # (name, a block's records, the claim's verdict, its mode, whether a fallback) - M1-D21's fixtures
    ("a v13 task: its scope red, then green, then `--claim` GO - first try",
     [{"mode": "scope", "verdict": "NO-GO"}, {"mode": "scope", "verdict": "GO"}, {"mode": "claim", "verdict": "GO"}],
     "GO", "claim", False),
    ("a v13 task whose first `--claim` is NO-GO - not first try, a later GO claim or loop read after it",
     [{"mode": "scope", "verdict": "GO"}, {"mode": "claim", "verdict": "NO-GO"}, {"mode": "all", "verdict": "GO"},
      {"mode": "claim", "verdict": "GO"}], "NO-GO", "claim", False),
    ("a block with no `claim` record (a v12.3 plan): the first `changed`, as before",
     [{"mode": "scope", "verdict": "NO-GO"}, {"mode": "changed", "verdict": "GO"}], "GO", "changed", False),
    ("a V with no `claim` record: the first `all`, as before",
     [{"mode": "redarm", "verdict": "GO"}, {"mode": "all", "verdict": "NO-GO"}], "NO-GO", "all", False),
    ("a block with scoped runs only: the first of any mode, flagged, as before",
     [{"mode": "scope", "verdict": "NO-GO"}, {"mode": "scope", "verdict": "GO"}], "NO-GO", "scope", True))


def _v13_tries_ok():
    return all((lambda c: c[0] is not None and (c[0]["verdict"], c[0]["mode"], c[1]) == (v, m, fb))(claim_of(recs))
               for _n, recs, v, m, fb in V13_TRIES)


def _windowed_ladder(plan_path):
    """The bug M0-D37 repaired: the ladder read from the first 60 lines of the plan only."""
    for ln in P.read_text(plan_path)[0].split("\n")[:60]:
        m = LADDER_RE.match(ln)
        if m:
            rungs, usual = [], None
            for piece in m.group(1).split(" — ")[-1].split(" · "):
                k = MARK_RE.match(piece.strip())
                if k:
                    rungs.append(k.group(1))
                    usual = k.group(1) if k.group(2) and "usual" in k.group(2) else usual
            return rungs, usual
    return [], None


def _deep_ladder_plan(tmp):
    """A plan whose ladder sits on line 81 of its header, after a fenced `Models:` line that is no ladder."""
    fenced = "```\nModels: Claude Code — Haiku 4.5, low (usual) — strongest first; read 2026-10-05 from a sample\n```\n"
    head = "# M9 - deep fixture\n" + fenced + "".join("Header line %d.\n" % i for i in range(75))
    path = os.path.join(tmp, "deep", "m9_implementation_plan.md")
    _wr(path, head + FIXTURE_PLAN.split("\n", 1)[1])
    return path


def _whole_to_each(total, raw, denom):
    return {b: total for b in raw}


def _now_fixture(tmp):
    """Two session files: `snow` (the one `$CLAUDE_CODE_SESSION_ID` names) and a newer decoy; returns the folder."""
    sdir, day = os.path.join(tmp, "nowsessions"), datetime.datetime(2026, 10, 5, 9, 0)
    _session(os.path.join(sdir, "snow.jsonl"), "snow", [
        ("p", "do task T1"),
        ("r", "n1", "claude-sonnet-5-5", "high", False, (0, 0, 0, 1), day, 1),
        ("r", "n2", "claude-opus-5-5", "xhigh", False, (0, 0, 0, 1), day, 2),
        ("r", "n3", "claude-haiku-4-5-20251001", None, True, (0, 0, 0, 1), day, 1)], 0.1, {})
    _session(os.path.join(sdir, "decoy.jsonl"), "decoy", [
        ("p", "other"), ("r", "d1", "claude-sonnet-5-5", "low", False, (0, 0, 0, 1), day, 1)], 0.1, {})
    os.utime(os.path.join(sdir, "snow.jsonl"), (1, 1))
    return sdir


FIXTURE_ORCH = """# M9 - an orchestrated fixture
Models: Claude Code — Opus 5.5, xhigh · Opus 5.5, high (usual) · Sonnet 5.5, high · Sonnet 5.5, medium — strongest first; read 2026-11-03 from the probe

## M9-T8 · Run in an orchestrator's sub-agent · **BUILD** · Sonnet 5.5, high
- Status: DONE (2026-11-03 10:30, started 10:00)

## M9-T9 · Its parallel twin, in another sub-agent · **BUILD** · Sonnet 5.5, medium
- Status: DONE (2026-11-03 10:30, started 10:00)

## M9-T10 · No sub-agent names it · **BUILD** · Sonnet 5.5, high
- Status: DONE (2026-11-03 11:30, started 11:00)

## M9-T11 · The orchestrator's own prompt names it too · **BUILD** · Sonnet 5.5, high
- Status: DONE (2026-11-03 12:30, started 12:00)
"""
NOW_CALL = "sleep 2; python3 tools/pb/rung_record.py now"


def _agent(sdir, parent, agent, events, fin=False):
    """A sub-agent's transcript under session `parent` (`<sdir>/<parent>/subagents/agent-<agent>.jsonl`): every record a
    sidechain carrying its `agentId`, no cost line; its `.meta.json` the dispatch, `finished` when `fin`. Returns its path."""
    path = os.path.join(sdir, parent, "subagents", "agent-%s.jsonl" % agent)
    _session(path, agent, events, None, None)
    with open(path, encoding="utf-8") as f:
        recs = [dict(json.loads(ln), isSidechain=True, agentId=agent) for ln in f if ln.strip()]
    _wr(path, "\n".join(json.dumps(r) for r in recs) + "\n")
    meta = {"agentType": "general-purpose", "description": "Execute a block", "model": "sonnet", "effort": "high"}
    _wr(path[:-6] + ".meta.json", json.dumps(dict(meta, finished=True) if fin else meta))
    return path


def _orch_fixture(tmp):
    """An orchestrator's sessions: `orch` (a prompt naming no block) spawned T8's and T9's sub-agents, in parallel, and a
    helper naming no block inside T10's stamps; `orch2`'s prompt names T11, which its sub-agent ran. Returns (plan, folder)."""
    root = os.path.join(tmp, "orch")
    plan, sdir = os.path.join(root, "milestones", "m9", "m9_implementation_plan.md"), os.path.join(root, "sessions")
    t = lambda h, m: datetime.datetime(2026, 11, 3, h, m)
    _wr(plan, FIXTURE_ORCH)
    _wr(os.path.join(root, "milestones", "m9", "logs", "loop_times.jsonl"), json.dumps(
        {"ts": t(10, 20).astimezone().isoformat(), "task": "M9-T8", "mode": "changed", "verdict": "GO"}) + "\n")
    opus, sonnet, launch = "claude-opus-5-5", "claude-sonnet-5-5", "Read milestones/m9/m9_implementation_plan.md and execute %s yourself"
    _session(os.path.join(sdir, "orch.jsonl"), "orch", [("p", "you are an orchestrator: run the batch")] + [
        ("r", "o%d" % i, opus, "xhigh", False, (0, 0, 0, 100), t(*hm), 1) for i, hm in enumerate([(10, 5), (10, 28), (11, 5), (11, 20)])],
        None, None)
    _agent(sdir, "orch", "a8", [("p", launch % "M9-T8"), ("r", "a8a", sonnet, "high", False, (0, 0, 0, 1000), t(10, 2), 1),
                                ("r", "a8b", sonnet, "high", False, (0, 0, 0, 1000), t(10, 20), 1)], fin=True)
    _agent(sdir, "orch", "a9", [("p", launch % "M9-T9"), ("r", "a9a", sonnet, "medium", False, (0, 0, 0, 1000), t(10, 3), 1),
                                ("r", "a9b", sonnet, "medium", False, (0, 0, 0, 1000), t(10, 25), 1)], fin=True)
    _agent(sdir, "orch", "help", [("p", "Find where the parser lives"),
                                  ("r", "h1", "claude-haiku-4-5", "low", False, (0, 0, 0, 100), t(11, 1), 1)], fin=True)
    _session(os.path.join(sdir, "orch2.jsonl"), "orch2", [("p", "you are an orchestrator: execute M9-T11")] + [
        ("r", "p%d" % i, opus, "xhigh", False, (0, 0, 0, 100), t(12, m), 1) for i, m in enumerate([1, 25])], None, None)
    _agent(sdir, "orch2", "b11", [("p", launch % "M9-T11"), ("r", "b1", sonnet, "high", False, (0, 0, 0, 1000), t(12, 5), 1),
                                  ("r", "b2", sonnet, "high", False, (0, 0, 0, 1000), t(12, 20), 1)], fin=True)
    return plan, sdir


def _orch_now_fixture(tmp):
    """`now` under an orchestrator: session `live` (main loop Opus 5.5, xhigh) whose sub-agent `live` (Sonnet 5.5, high) runs
    `now`; `busy`, written last, ran it before (answered); `gone`, finished, left one unanswered. `quiet`: no sub-agent's
    call running. `both`: the main loop's call and a sub-agent's at once, on two rungs. Returns the folder."""
    sdir, day = os.path.join(tmp, "orchnow"), datetime.datetime(2026, 11, 3, 9, 0)
    opus, sonnet = "claude-opus-5-5", "claude-sonnet-5-5"
    main = lambda name, *extra: _session(os.path.join(sdir, name + ".jsonl"), name, [
        ("p", "you are an orchestrator"), ("r", name + "1", opus, "xhigh", False, (0, 0, 0, 1), day, 2)] + list(extra), None, None)
    main("live")
    live = _agent(sdir, "live", "live", [("p", "execute M9-T8"), ("r", "l1", sonnet, "high", False, (0, 0, 0, 1), day, 1, ("u1", "ls")),
                                         ("t", "u1"), ("r", "l2", sonnet, "high", False, (0, 0, 0, 1), day, 1, ("u2", NOW_CALL))])
    busy = _agent(sdir, "live", "busy", [("p", "execute M9-T9"), ("r", "k1", sonnet, "medium", False, (0, 0, 0, 1), day, 1, ("u3", NOW_CALL)),
                                         ("t", "u3"), ("r", "k2", sonnet, "medium", False, (0, 0, 0, 1), day, 1)])
    _agent(sdir, "live", "gone", [("p", "execute M9-T10"), ("r", "g1", "claude-haiku-4-5", "low", False, (0, 0, 0, 1), day, 1,
                                                            ("u4", NOW_CALL))], fin=True)
    os.utime(live, (1e9, 1e9))
    os.utime(busy, (2e9, 2e9))
    main("quiet")
    _agent(sdir, "quiet", "q", [("p", "execute M9-T8"), ("r", "q1", sonnet, "high", False, (0, 0, 0, 1), day, 1, ("u5", NOW_CALL)), ("t", "u5")],
           fin=True)
    main("both", ("r", "both2", opus, "xhigh", False, (0, 0, 0, 1), day, 1, ("u6", NOW_CALL)))
    _agent(sdir, "both", "x", [("p", "execute M9-T8"), ("r", "x1", sonnet, "high", False, (0, 0, 0, 1), day, 1, ("u7", NOW_CALL))])
    return sdir


def _no_subagents(path):
    return []


def _newest_sub(path):
    """The time reading: the unfinished sub-agent whose transcript was written last is the caller."""
    subs = [x for x in subagent_files(path) if not finished(x)]
    return [(max(subs, key=os.path.getmtime), os.path.basename(path)[:-6])] if subs else []


@contextlib.contextmanager
def _env(keys):
    """The environment with `keys` set (None: unset), restored after."""
    saved = {k: os.environ.get(k) for k in keys}
    for k, v in keys.items():
        os.environ.pop(k, None)
        if v is not None:
            os.environ[k] = v
    try:
        yield
    finally:
        for k, v in saved.items():
            os.environ.pop(k, None)
            if v is not None:
                os.environ[k] = v


def _pin(nt):
    """The platform a `now` case runs as: `windows()` answers `nt`, whatever host the selftest runs on (L-1 to L-10)."""
    return nt


def _now_run(argv, sid, env, cfg, exe=None, nt=False):
    """`main(argv)` with `$CLAUDE_CODE_SESSION_ID`, `$CLAUDE_EFFORT`, `$CLAUDE_CONFIG_DIR` and `$CLAUDE_CODE_EXECPATH`
    set (None: unset) and `windows()` pinned to `nt` (restored in a `finally`); returns (rc, stdout)."""
    buf = io.StringIO()
    saved, pinned = windows, _pin(nt)
    globals()["windows"] = lambda: pinned
    try:
        with _env({"CLAUDE_CODE_SESSION_ID": sid, "CLAUDE_EFFORT": env, "CLAUDE_CONFIG_DIR": cfg, "CLAUDE_CODE_EXECPATH": exe}):
            with contextlib.redirect_stdout(buf):
                rc = main(argv)
    finally:
        globals()["windows"] = saved
    return rc, buf.getvalue()


def _expected_line(exe, tdir, cfg, nt, verb="install"):
    """The install line `now` must print on the platform pinned, built here and not by the tool: joined as that platform
    joins (`posixpath` or `ntpath`) and escaped as its shell does (PowerShell's backtick, a POSIX shell's backslash)."""
    j, sep = (ntpath.join, "; & ") if nt else (posixpath.join, " && ")
    esc = (lambda x: re.sub(r'([`"$])', r"`\1", x)) if nt else (lambda x: re.sub(r'([\\"$`])', r"\\\1", x))
    q = lambda x: '"%s"' % esc(x)
    src = q(j(cfg, PLUGIN + "-src"))
    return "install: node %s build --out %s%s%s plugin marketplace add %s%s%s plugin %s %s@%s --scope user" % (
        q(j(tdir, "switch.mjs")), src, sep, q(exe), src, sep, q(exe), verb, PLUGIN, MARKET)


LINUX_EXE = "/home/u/.vscode/extensions/anthropic.claude-code-2.1.289-linux-x64/resources/native-binary/claude"
WIN_EXE = r"C:\Users\Jane Doe\.vscode\extensions\anthropic.claude-code-2.1.289-win32-x64\resources\native-binary\claude.exe"
WIN_ROOT = r"C:\Users\Jane Doe\projects\app"
WIN_TOOLS = WIN_ROOT + r"\tools\pb"
WIN_CFG = r"C:\Users\Jane Doe\.claude"


def _hook_bytes(entry, tdir, norm):
    with open(os.path.join(entry["installPath"], "hooks", "switch.mjs"), "rb") as f, open(os.path.join(tdir, "switch.mjs"), "rb") as g:
        return norm(f.read()) == norm(g.read())


def _raw_hook_current(entry, tdir):
    return _hook_bytes(entry, tdir, lambda b: b)


def _any_cr_hook_current(entry, tdir):
    return _hook_bytes(entry, tdir, lambda b: b.replace(b"\r", b""))


def _plugin_cfgs(tmp):
    """Config folders, one per install record: user (the switch.mjs beside the tool's version, its hook that file) · none ·
    another project's scope · this folder's · malformed · wrong shape · user, older than that version · user, newer · user,
    no version · user, that version over an older hook (a rebuild at the same version) · user, that version, no hook ·
    user, that version, its hook the same file with CRLF line endings · user, that version, its hook with one stray CR."""
    here = os.getcwd()
    rec = lambda *es: json.dumps({"version": 2, "plugins": {"%s@%s" % (PLUGIN, MARKET): list(es)}})
    cur = ".".join(str(n) for n in beside_version(_tools()))
    with open(os.path.join(_tools(), "switch.mjs"), encoding="utf-8", newline="") as f:
        src = f.read()
    cache = lambda name, text: _wr(os.path.join(tmp, "cache_" + name, "hooks", "switch.mjs"), text) or os.path.join(tmp, "cache_" + name)
    built, older = cache("built", src), cache("older", src.replace("const RUNGS = {", "const RUNGS = {  // before the re-add", 1))
    lf = src.replace("\r\n", "\n")
    crlf, stray = cache("crlf", lf.replace("\n", "\r\n")), cache("stray", lf.replace("const VERSION", "\rconst VERSION", 1))
    out = {}
    for name, text in [("user", rec({"scope": "user", "installPath": built, "version": cur})), ("none", None),
                       ("other", rec({"scope": "project", "projectPath": "/elsewhere/app", "version": cur})),
                       ("here", rec({"scope": "local", "projectPath": here + "/", "version": cur})),
                       ("old", rec({"scope": "user", "version": "0.0.1"})), ("new", rec({"scope": "user", "version": "99.0.0"})),
                       ("noversion", rec({"scope": "user"})),
                       ("rebuilt", rec({"scope": "user", "installPath": older, "version": cur})),
                       ("gone", rec({"scope": "user", "installPath": os.path.join(tmp, "cache_gone"), "version": cur})),
                       ("crlf", rec({"scope": "user", "installPath": crlf, "version": cur})),
                       ("stray", rec({"scope": "user", "installPath": stray, "version": cur})),
                       ("bad", '{"version": 2, "plugins": {'), ("shape", '{"plugins": ["pb-switch@pb"]}')]:
        out[name] = os.path.join(tmp, "cfg_" + name)
        os.makedirs(os.path.join(out[name], "plugins"))
        if text is not None:
            _wr(os.path.join(out[name], "plugins", "installed_plugins.json"), text)
    return out


def slug(path):
    return re.sub(r"[^A-Za-z0-9-]", "-", path)


def _moved_fixture(tmp):
    """A project `new/myproj` that moved from `old/myproj`, and a checkout of the same name, `other/myproj`, with its own plan.
    The earlier sessions sit under the old folder's slug; one block (T4) was done after the move, in the new folder's. The
    checkout's sessions sit under its own slug: one names T4 of its plan (a session two plans claim), one names T4 and another
    plan file (m8) of no plan on disk.
    Returns (config folder, the new project folder, its plan)."""
    cfg, new, other = (os.path.join(tmp, x) for x in ("cfg_moved", "new/myproj", "other/myproj"))
    plan, _ = _fixture(new)
    old = os.path.join(cfg, "projects", slug(os.path.join(tmp, "old/myproj")))
    os.makedirs(old)
    for f in glob.glob(os.path.join(new, "sessions", "*.jsonl")):
        shutil.move(f, old)
    day = datetime.datetime(2026, 10, 6, 9, 0)
    opened = lambda root: "<ide_opened_file>The user opened the file %s/milestones/m9/m9_implementation_plan.md in the IDE.</ide_opened_file>" % root
    sonnet = "claude-sonnet-5-5"
    use = {sonnet: {"costUSD": 0.4}}
    _session(os.path.join(cfg, "projects", slug(new), "n1.jsonl"), "n1", [
        ("p", opened(new), "do task T4"), ("r", "k1", sonnet, "high", False, (0, 0, 0, 100), day, 1)], 0.4, use)
    _wr(os.path.join(other, "milestones", "m9", "m9_implementation_plan.md"), FIXTURE_PLAN)
    side = os.path.join(cfg, "projects", slug(other))
    _session(os.path.join(side, "o1.jsonl"), "o1", [("p", opened(other), "do task T4"),
             ("r", "k2", sonnet, "high", False, (0, 0, 0, 100), day, 1)], 0.4, use, cwd=other)
    _session(os.path.join(side, "o3.jsonl"), "o3", [("p", opened("/gone/myproj").replace("m9_implementation", "m8_implementation"), "do task T4"),
             ("r", "k3", sonnet, "high", False, (0, 0, 0, 100), day, 1)], 0.4, use)
    return cfg, new, plan


def _report_in(root, cfg, argv):
    """`report` run from `root` with the agent's folder at `cfg`: (rc, the counts line, the output)."""
    buf, here = io.StringIO(), os.getcwd()
    os.chdir(root)
    try:
        with _env({"CLAUDE_CONFIG_DIR": cfg}), contextlib.redirect_stdout(buf):
            rc = main(["report"] + argv)
    finally:
        os.chdir(here)
    return rc, buf.getvalue().split("\n")[0], buf.getvalue()


def _current_folder_only(plan, chain):
    return []


def _go_regardless(rows):
    return None if rows else "no DONE block read"


def _id_only_claims(s, plan, tail, ids, own):
    for kind, x in s["events"]:
        bid = named(x, own) if kind == "prompt" else None
        if bid in ids:
            return True, other_plan_claims(s, bid, plan, tail)
    return False, False


def _no_other_plan(s, bid, plan, tail):
    return False


def _no_quote(chunks):
    return None


def _no_stub(text, plan_dir):
    return ""


def _all_ids(b, own):
    return {i for ln in b["text"].split("\n") if ln.startswith("- Caused by:") for i in CAUSE_RE.findall(ln)}


def _upper_prefix(folder):
    return folder.upper()


def _named_own_default(texts, own):
    pre, found = own, None
    for t in texts:
        o = OPENED_RE.search(t) if t.lstrip().startswith("<ide_opened_file>") else None
        if o:
            pre = milestone_prefix(o.group(1))
    for t in texts:
        if t.lstrip().startswith("<"):
            continue
        m = EXEC_RE.search(t) or DO_RE.search(t)
        if m:
            found = m.group(1) if re.match(r"M[\d.]+[a-z]?-", m.group(1)) else "%s-%s" % (pre, m.group(1))
    return found


def _bare_names_nothing(texts, own):
    pre, found = None, None
    for t in texts:
        o = OPENED_RE.search(t) if t.lstrip().startswith("<ide_opened_file>") else None
        if o:
            pre = milestone_prefix(o.group(1))
    for t in texts:
        m = None if t.lstrip().startswith("<") else EXEC_RE.search(t) or DO_RE.search(t)
        if m:
            found = m.group(1) if re.match(r"M[\d.]+[a-z]?-", m.group(1)) else ("%s-%s" % (pre, m.group(1)) if pre else "")
    return found


def _tools():
    return os.path.dirname(os.path.abspath(__file__))


def _unquoted(client, switch, folder, nt, stale=False):
    return "node %s build --out %s && %s plugin marketplace add %s && %s plugin install %s@%s --scope user" % (
        switch, folder, client, folder, client, PLUGIN, MARKET)


def _no_build(client, switch, folder, nt, stale=False):
    c, d = quoted(client, nt), quoted(folder, nt)
    return "%s plugin marketplace add %s && %s plugin install %s@%s --scope user" % (c, d, c, PLUGIN, MARKET)


def _folder_in_checkout(client, switch, folder, nt, stale=False, f=install_line):
    return f(client, switch, posixpath.join(os.getcwd(), ".claude", PLUGIN), nt, stale)


def _stale_install(client, switch, folder, nt, stale=False, f=install_line):
    return f(client, switch, folder, nt, False)


def _path_claude():
    return os.environ.get("CLAUDE_CODE_EXECPATH") or "/usr/local/bin/claude"


def _last_of_all(reqs):
    return reqs[-1] if reqs else None


def _first_main(reqs):
    return next((q for q in reqs if is_main(q)), None)


def _level_from_env(req, env_level):
    return env_level or req["effort"]


def _guessed_model(why):
    return {"model": "claude-opus-5-5", "level": "high", "rung": "Opus 5.5, high", "why": None}


# The pricing page's model table, as read 2026-11-29 (the cells the selftest holds PRICES against: input · 5m write · 1h write · cache read · output),
# and its footnotes' cache-read ratios: "0.025x the base input price" on Fable 5.2 and 5.1, "0.05x" on Opus 5.5 and Sonnet 5.5, 0.1x on the rest.
PRICE_PAGE = """
| Claude Fable 5.2 | $8 / MTok | $10 / MTok | $16 / MTok | $0.20 / MTok | $40 / MTok |
| Claude Fable 5.1 | $10 / MTok | $12.50 / MTok | $20 / MTok | $0.25 / MTok | $50 / MTok |
| Claude Fable 5 | $10 / MTok | $12.50 / MTok | $20 / MTok | $1 / MTok | $50 / MTok |
| Claude Opus 5.5 | $4 / MTok | $5 / MTok | $8 / MTok | $0.20 / MTok | $20 / MTok |
| Claude Opus 5 | $5 / MTok | $6.25 / MTok | $10 / MTok | $0.50 / MTok | $25 / MTok |
| Claude Opus 4.8 | $5 / MTok | $6.25 / MTok | $10 / MTok | $0.50 / MTok | $25 / MTok |
| Claude Opus 4.7 | $5 / MTok | $6.25 / MTok | $10 / MTok | $0.50 / MTok | $25 / MTok |
| Claude Opus 4.6 | $5 / MTok | $6.25 / MTok | $10 / MTok | $0.50 / MTok | $25 / MTok |
| Claude Opus 4.5 | $5 / MTok | $6.25 / MTok | $10 / MTok | $0.50 / MTok | $25 / MTok |
| Claude Sonnet 5.5 | $2 / MTok | $2.50 / MTok | $4 / MTok | $0.10 / MTok | $10 / MTok |
| Claude Sonnet 5 | $2 / MTok | $2.50 / MTok | $4 / MTok | $0.20 / MTok | $10 / MTok |
| Claude Sonnet 4.6 | $3 / MTok | $3.75 / MTok | $6 / MTok | $0.30 / MTok | $15 / MTok |
| Claude Sonnet 4.5 | $3 / MTok | $3.75 / MTok | $6 / MTok | $0.30 / MTok | $15 / MTok |
| Claude Haiku 5.5 (for prompts up to 100,000 tokens) | $0.10 / MTok | $0.125 / MTok | $0.20 / MTok | $0.01 / MTok | $0.50 / MTok |
| Claude Haiku 5.5 (for prompts over 100,000 tokens) | $0.50 / MTok | $0.625 / MTok | $1 / MTok | $0.05 / MTok | $2.50 / MTok |
| Claude Haiku 4.5 | $1 / MTok | $1.25 / MTok | $2 / MTok | $0.10 / MTok | $5 / MTok |
"""
READ_RATIO = {"claude-fable-5-2": 0.025, "claude-fable-5-1": 0.025, "claude-opus-5-5": 0.05, "claude-sonnet-5-5": 0.05}
PAGE_ROW_RE = re.compile(r"^\| Claude (\w+) (\d+(?:\.\d+)?)(?: \(for prompts (up to|over) [\d,]+ tokens\))? \|(.*)\|$", re.M)
CELLS = ("input", "5m cache write", "cache read", "output")


def check_prices(page, prices=None, long_prompt=None):
    """(cells, checked, wrong): every price cell of the table (and of each long-prompt tier), each page row's cells compared with the
    table's. A cell no page row reaches is a cell not checked; a cell that differs from its row is wrong, named."""
    prices = PRICES if prices is None else prices
    long_prompt = LONG_PROMPT if long_prompt is None else long_prompt
    held = {(m, 0): c for m, c in prices.items()}
    held.update({(m, 1): t[1] for m, t in long_prompt.items()})
    seen, wrong = set(), []
    for fam, ver, tier, rest in PAGE_ROW_RE.findall(page):
        key = ("claude-%s-%s" % (fam.lower(), ver.replace(".", "-")), 1 if tier == "over" else 0)
        vals = [float(x) for x in re.findall(r"\$([\d.]+) / MTok", rest)]
        if key not in held or len(vals) != 5:
            continue
        for i, v in zip(range(4), (vals[0], vals[1], vals[3], vals[4])):
            seen.add((key, i))
            if abs(held[key][i] - v) > 1e-9:
                wrong.append("%s%s %s: table %s, page %s" % (key[0], " (long prompt)" if key[1] else "", CELLS[i], held[key][i], v))
    return 4 * len(held), len(seen), wrong


def cache_read_weight_ok():
    """Every model's cache-read weight is its page ratio, and a cache read always weighs something."""
    return all(abs(weight({"model": m, "u": (0, 1000000, 0, 0)}) - READ_RATIO.get(m, 0.1) * 1000000) < 1e-6 for m in PRICES)


def cmd_selftest(a):
    checks, plants = [], []

    def check(name, ok):
        checks.append((name, bool(ok)))

    def plant(name, fn, bug, probe):
        saved = globals()[fn]
        globals()[fn] = bug
        try:
            ok = probe()
        finally:
            globals()[fn] = saved
        plants.append((name, not ok))
        check("plant red: " + name, not ok)

    tmp = tempfile.mkdtemp(prefix="rung_record_")
    _prices_line = "prices: ? cells, ? checked"
    try:
        plan, sdir = _fixture(tmp)
        rows = _rows(plan, sdir)
        t1, t2, t3, t6, t7 = rows["M9-T1"], rows["M9-T2"], rows["M9-T3"], rows["M9-T6"], rows["M9-T7"]
        check("clean: eleven blocks read, the type from the id table",
              set(rows) == {"M9-T1", "M9-D1", "M9-D2", "M9-D3", "M9-D4", "M9-T2", "M9-T3", "M9-T4", "M9-T5", "M9-T6", "M9-T7"}
              and all(r["type"] == "BUILD" for r in rows.values()))
        check("clean: the rung is the main loop's, in the ladder's words, not mixed", t1["rung"] == "Sonnet 5.5, high" and not t1["mixed"])
        check("clean: one message with three records counts once (3 messages, one a sidechain's)",
              sum(1 for k, x in read_session(os.path.join(sdir, "s1.jsonl"))["events"] if k == "req") == 3)
        check("clean: the claim is the first changed run, GO; a scoped NO-GO before it is no claim",
              t1["claim"] == "GO" and t1["claim_mode"] == "changed" and not t1["claim_fallback"])
        for name, recs, v, m, fb in V13_TRIES:          # M1-D21: a v13 task's claim run is its first `claim` record
            got = claim_of(recs)
            check("claim run: " + name, got[0] is not None and (got[0]["verdict"], got[0]["mode"], got[1]) == (v, m, fb))
        check("claim run: the first-try rate reads the claim - scope red then green then claim GO is a try; a first "
              "claim NO-GO is a miss",
              classes_of([{"type": "BUILD", "e": False, "rung": "Sonnet 5.5, high", "total_usd": None,
                           "claim": claim_of(V13_TRIES[i][1])[0]["verdict"]} for i in (0, 1)],
                         ["Opus 5.5, high", "Sonnet 5.5, high"], "Opus 5.5, high")[0]["tries"] == "1/2")
        check("clean: a block's cost is its session's totalCostUSD", t1["cost_usd"] == 0.5)
        stats = {}
        build(plan, None, [sdir], stats)
        check("clean: a D joins the block its `Caused by:` line names — D2 on T1, D1 on T3, though D1 was raised by T1 and D2 follows D1",
              t1["traced_d"] == ["M9-D2"] and t3["traced_d"] == ["M9-D1"] and not t2["traced_d"])
        check("clean: a D naming `unknown` or a block outside the record joins none, and is counted (D3, D4)",
              stats["d_unjoined"] == ["M9-D3", "M9-D4"])
        check("clean: the joined D's cost joins the block's total (T1 0.5 + D2 0.1, T3 0.25 + D1 0.2)",
              t1["total_usd"] == 0.6 and t3["total_usd"] == 0.45)
        check("clean: two blocks in one session split by tokens (300 vs 100 output tokens)",
              t2["cost_usd"] == 0.75 and t3["cost_usd"] == 0.25)
        check("clean: an escalated block keeps the first session's rung, the claim's verdict and both sessions' cost, marked escalated",
              t6["rung"] == "Sonnet 5.5, high" and t6["escalated"] == ["Opus 5.5, high"] and t6["claim"] == "NO-GO"
              and t6["rung_basis"] == "session of the claim run" and t6["cost_usd"] == 2.4 and not t1["escalated"])
        check("clean: a claim whose time falls in no session, or with no claim record → the first session's rung, flagged",
              t2["rung_basis"] == "first session: claim time in no session" and t2["rung"] == "Sonnet 5.5, high"
              and rows["M9-D1"]["rung_basis"] == "first session: no claim record")
        check("clean: a session with no cost line is priced from its tokens at the folder's rate for the model, named",
              t7["cost_basis"] == "priced from tokens" and t7["cost_usd"] == round(2500 * 2.39 / 6854, 4) and t7["rung"] == "Sonnet 5.5, high"
              and t7["sessions"] == ["s8"] and t7["claim"] == "GO" and t1["cost_basis"] == "cost-state")
        check("clean: no rate in the folder → list prices, named; a model with no price → null",
              token_cost([{"model": "claude-sonnet-5-5", "u": (0, 0, 0, 100)}], {}) == (0.001, "priced from list prices")
              and token_cost([{"model": "claude-haiku-5-5", "u": (0, 0, 0, 1000000)}], {}) == (0.5, "priced from list prices")
              and token_cost([{"model": "claude-fable-5-2", "u": (0, 0, 0, 1000000)}], {}) == (40.0, "priced from list prices")
              and token_cost([{"model": "claude-x-9", "u": (1, 0, 0, 0)}], {}) == (None, None))
        check("clean: a block with no session keeps the rung of its handoff, cost null",
              rows["M9-T4"]["cost_usd"] is None and rows["M9-T4"]["rung"] == "Sonnet 5.5, medium" and rows["M9-T4"]["via"] == "handoff")
        check("clean: a block found by its stamps, cost the window's share of the session",
              rows["M9-T5"]["via"] == "stamps" and rows["M9-T5"]["sessions"] == ["s5"] and rows["M9-T5"]["cost_usd"] == 0.3
              and rows["M9-T5"]["rung"] == "Sonnet 5.5, medium")
        check("clean: the first-try rate counts a NO-GO claim as a miss",
              next(c for c in classes_of(list(rows.values()), ["Opus 5.5, high", "Sonnet 5.5, high", "Sonnet 5.5, medium"], "Opus 5.5, high")
                   if c["rung"] == "Sonnet 5.5, high")["tries"] == "3/5")
        lad9 = ["Opus 5.5, high", "Sonnet 5.5, high", "Sonnet 5.5, medium"]
        tries9 = lambda rs: next(c for c in classes_of(list(rs.values()), lad9, lad9[0]) if c["rung"] == "Sonnet 5.5, high")["tries"]
        crows = _charged_rows(tmp, plan, sdir)
        check("charge: a block a campaign's record charges a GREEN plant reads a miss, its claim GO - T1 (the first-try rate 2/5 against 3/5)",
              crows["M9-T1"]["charged"] and crows["M9-T1"]["claim"] == "GO" and tries9(crows) == "2/5" and tries9(rows) == "3/5")
        check("charge: a block charged two GREEN plants is one miss, not two - T1's two plants, 2/5 and not 1/5",
              tries9(crows) == "2/5" and sum(r["charged"] for r in crows.values()) == 1)
        check("charge: a record of another milestone charging a block of the same tail (M8-T3) is read against no block here, "
              "nor a `claim` record's `charged` field (T2)",
              not crows["M9-T3"]["charged"] and not crows["M9-T2"]["charged"])
        check("charge: an uncharged block unchanged - the fixture's rows without the records read as before",
              not any(r["charged"] for r in rows.values()) and tries9(rows) == "3/5")
        check("clean: mixed when another rung ran >=10% of the main-loop requests",
              build_mixed(sdir) is True)
        lad = ["Opus 5.5, high", "Sonnet 5.5, high", "Sonnet 5.5, medium"]
        mk = lambda rung, n, cost, cls="BUILD": {"class": cls, "rung": rung, "n": n, "cost_per_done": cost}
        vs = [mk("Opus 5.5, high", 12, 1.0), mk("Sonnet 5.5, high", 12, 0.8), mk("Sonnet 5.5, medium", 12, 1.4), mk("Sonnet 5.5, medium", 9, 0.1, "BUILD·E")]
        got = [verdict_of(c, vs, lad, lad[0], 1.0).split(" · ")[0] for c in vs]
        check("verdicts: usual · cheaper · costs more · n<10", got == ["usual", "cheaper on Sonnet 5.5, high", "costs more on Sonnet 5.5, medium", "n<10"])
        check("verdicts: no (usual) rung → named, nothing guessed", verdict_of(vs[1], vs, [], None, None).startswith("no (usual)"))
        r = []
        for _ in range(2):
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                rc = main(["report", "--plan", plan, "--sessions", sdir, "--json"])
            r.append((rc, buf.getvalue()))
        check("report --json: GO, data.blocks and data.classes, the same twice",
              r[0][0] == 0 and r[0] == r[1] and {"blocks", "classes"} <= set(json.loads(r[0][1])["data"]))
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            rc = main(["report", "--plan", os.path.join(tmp, "none.md")])
        check("report: no plan → NO-GO, exit 1", rc == 1 and "=== NO-GO:" in buf.getvalue())
        plant("one API message counted twice", "counted_once", lambda seen, mid: True,
              lambda: sum(1 for k, x in read_session(os.path.join(sdir, "s1.jsonl"))["events"] if k == "req") == 3)
        deep = _deep_ladder_plan(tmp)
        check("ladder: one on line 81 of the header, past a fenced `Models:` line, reads whole, its (usual) named",
              ladder_of(deep) == (["Opus 5.5, high", "Sonnet 5.5, high", "Sonnet 5.5, medium"], "Opus 5.5, high"))
        plant("a ladder read from the first 60 lines of the plan only", "ladder_of", _windowed_ladder, lambda: ladder_of(deep)[1] == "Opus 5.5, high")
        plant("a campaign's charge ignored (item 10: a GREEN plant's task read as a first try)", "charged_tasks", _charge_ignored,
              lambda: _charged_rows(tmp, plan, sdir, "p1")["M9-T1"]["charged"])
        plant("a charge matched by the id's tail - another milestone's block of the same tail charged here", "charged_tasks", _tail_charged,
              lambda: not _charged_rows(tmp, plan, sdir, "p2")["M9-T3"]["charged"])
        plant("a block charged two GREEN plants counted as two misses", "classes_of", _charge_per_plant,
              lambda: tries9(_charged_rows(tmp, plan, sdir, "p3")) == "2/5")
        plant("a sidechain's tokens on the main block", "is_main", lambda q: True, lambda: not _rows(plan, sdir)["M9-T1"]["mixed"])
        plant("a scoped first run read as the claim", "claim_of", _scoped_first, lambda: _rows(plan, sdir)["M9-T1"]["claim"] == "GO")
        plant("the first record of any mode taken as a v13 task's claim (M1-D21)", "claim_of", _scoped_first, _v13_tries_ok)
        plant("a v13 task's `claim` record never read as its claim - its first `changed` or `all` taken (M1-D21)",
              "claim_of", _claim_blind, _v13_tries_ok)
        plant("a D joined to the block its order clause names (the finder's mark)", "trace_targets", _finder_marks,
              lambda: _rows(plan, sdir)["M9-T1"]["traced_d"] == ["M9-D2"] and _rows(plan, sdir)["M9-T3"]["traced_d"] == ["M9-D1"])
        plant("an escalated block counted on the rung most of its requests ran on", "rung_of", _most_requests_rung,
              lambda: _rows(plan, sdir)["M9-T6"]["rung"] == "Sonnet 5.5, high")
        plant("a session with no cost line nulling its block", "token_cost", _no_price,
              lambda: _rows(plan, sdir)["M9-T7"]["cost_usd"] is not None)
        plant("a two-block session charged whole to one block", "split_cost", _whole_to_each,
              lambda: _rows(plan, sdir)["M9-T2"]["cost_usd"] == 0.75)
        plant("a cost read from tokens where totalCostUSD exists", "session_cost", _cost_from_tokens,
              lambda: _rows(plan, sdir)["M9-T1"]["cost_usd"] == 0.5)
        hplan, hsdir = _handoff_fixture(os.path.join(tmp, "h"))
        hrows = lambda: _rows(hplan, hsdir)
        hr = hrows()
        asess = attribute([read_session(os.path.join(hsdir, "a.jsonl"))], "M9b")["a"]
        check("handoff: a block no session reads keeps the rung its handoff quotes — a continuation line's `model=<id> level=<level>` beats the prose before it",
              hr["M9b-T3"]["rung"] == "Opus 5.5, xhigh" and hr["M9b-T3"]["via"] == "handoff")
        check("handoff: an archived stub's block is followed (`Full block: parked.md § M9b-T4`), its quote read where the stub has none",
              hr["M9b-T4"]["rung"] == "Fable 5.2, high")
        check("handoff: no quote, no pointer → the prose, as before", hr["M9b-T2"]["rung"] == "Sonnet 5.5, medium")
        plant("a handoff's quoted model= level= ignored", "quoted_rung", _no_quote, lambda: hrows()["M9b-T3"]["rung"] == "Opus 5.5, xhigh")
        plant("a stub's archived block never followed", "archived_block", _no_stub, lambda: hrows()["M9b-T4"]["rung"] == "Fable 5.2, high")
        hs = {}
        build(hplan, None, [hsdir], hs)
        check("join: a D joins the ids of the clause its `Caused by:` line opens with; `unknown (… <id> …)` joins none, and is counted",
              hr["M9b-T1"]["traced_d"] == ["M9b-D3"] and hr["M9b-T2"]["traced_d"] == ["M9b-D2"] and hr["M9b-T3"]["traced_d"] == ["M9b-D2"]
              and not hr["M9b-T4"]["traced_d"] and hs["d_unjoined"] == ["M9b-D1"])
        plant("a D joined to a block its unknown (…) line only mentions", "trace_targets", _all_ids,
              lambda: hrows()["M9b-T1"]["traced_d"] == ["M9b-D3"])
        check("prompt: `do task T1` with its letter-suffixed plan opened names M9b-T1 (§A.1's spelling), the requests of a later bare `do task` prompt are no block's",
              set(asess[1]) == {"M9b-T1"} and len(asess[1]["M9b-T1"]) == 1 and len(asess[2]) == 1)
        check("prompt: `do task T2` with no plan opened in the prompt names no block (it reads from its handoff, not its session)",
              hr["M9b-T2"]["sessions"] == [] and hr["M9b-T2"]["via"] == "handoff")
        plant("the opened plan's milestone upper-cased (M9B-T1)", "milestone_prefix", _upper_prefix,
              lambda: hrows()["M9b-T1"]["sessions"] == ["a"])
        plant("the reporting plan's prefix as the default for a `do task <id>` with no plan opened", "named", _named_own_default,
              lambda: hrows()["M9b-T2"]["sessions"] == [])
        plant("a bare do task prompt not ending the block before it", "named", _bare_names_nothing,
              lambda: len(attribute([read_session(os.path.join(hsdir, "a.jsonl"))], "M9b")["a"][1]["M9b-T1"]) == 1)
        mcfg, mroot, mplan = _moved_fixture(tmp)
        moved = lambda: _report_in(mroot, mcfg, ["--plan", mplan, "--blocks"])
        mrc, mcounts, mout = moved()
        both = "(%s, %s)" % (slug(mroot), slug(os.path.join(tmp, "old/myproj")))
        check("moved: a project's earlier sessions sit under its old folder's slug: found, no folder named by hand, both folders on the counts line",
              mrc == 0 and "M9-T1 Sonnet 5.5, high" in mout and "M9-T1 Sonnet 5.5, high (mixed)" not in mout and "$0.50" in mout and both in mcounts)
        check("moved: a block done after the move reads from the new folder (T4 $0.40), though the checkout's session names it too",
              "M9-T4 Sonnet 5.5, high: prompt" in mout and "$0.40" in mout)
        check("moved: a session two plans claim counts for neither, named; one carrying another plan file's tail is no one's (T4 stays $0.40)",
              "1 session(s) two plans claim, counted for neither (o1)" in mcounts and slug(os.path.join(tmp, "other/myproj")) not in mcounts
              and "$0.80" not in mout)
        plant("a moved project read from the current folder only", "moved_dirs", _current_folder_only,
              lambda: "$0.50" in moved()[2])
        plant("a session two plans claim kept by this one", "other_plan_claims", _no_other_plan,
              lambda: "counted for neither" in moved()[1])
        plant("a session claimed by the block id alone, the plan file ignored", "claims", _id_only_claims, lambda: "$0.80" not in moved()[2])
        lcfg = os.path.join(tmp, "cfg_lone")
        os.makedirs(os.path.join(lcfg, "projects"))
        lplan, _ = _fixture(os.path.join(tmp, "lone/myproj"))
        lone = lambda: _report_in(os.path.join(tmp, "lone/myproj"), lcfg, ["--plan", lplan])
        lrc, lcounts, lout = lone()
        check("report: DONE blocks, none with a session file readable → NO-GO naming --sessions, exit 1; one that prices some keeps GO",
              lrc == 1 and "NO-GO: 11 DONE blocks, none with a session file readable — pass --sessions <dir> ===" in lout and mrc == 0
              and "block(s) with no session file readable" in mcounts)
        plant("a report that prices no DONE block reading GO", "report_nogo", _go_regardless, lambda: lone()[0] == 1)
        ndir, cfg = _now_fixture(tmp), _plugin_cfgs(tmp)
        nowrun = lambda sid="snow", env="low": _now_run(["now", "--sessions", ndir, "--json"], sid, env, cfg["user"])
        rc, out = nowrun()
        d = json.loads(out)
        check("now: the last main-loop request, the model and the record's level (not $CLAUDE_EFFORT=low), one message of two records once",
              rc == 0 and d == {"cmd": "now", "model": "claude-opus-5-5", "level": "xhigh", "rung": "Opus 5.5, xhigh", "env_level": "low",
                                "plugin": "installed", "install": None})
        rc, out = _now_run(["now", "--sessions", ndir, "--json"], None, "high", cfg["user"])
        check("now: no session id → the newest file of the folders", rc == 0 and json.loads(out)["level"] == "low")
        rc, out = _now_run(["now", "--sessions", os.path.join(tmp, "empty")], "snow", "high", cfg["user"])
        check("now: no session file → `model unknown (<why>)`, NO-GO, exit 1, no model printed",
              rc == 1 and out.startswith("model unknown (") and "=== NO-GO: no model read ===" in out and "claude-" not in out)
        lines = lambda c, exe=LINUX_EXE, nt=False: _now_run(["now", "--sessions", ndir], "snow", None, cfg[c], exe, nt)[1].splitlines()
        head = "model=claude-opus-5-5 level=xhigh plugin="
        posix = lambda c, exe=LINUX_EXE, verb="install", nt=False: _expected_line(exe, _tools(), cfg[c], nt, verb)
        installed = lambda: lines("user") == [head + "installed"]
        check("now: installed → one line, the model, the record's level and plugin=installed, no install line", installed())
        check("now: installed under local scope for this folder → installed", lines("here") == [head + "installed"])
        missing = lambda: lines("none") == [head + "missing", posix("none")]
        check("now: missing → the POSIX line, the platform pinned: the build of the switch.mjs beside the tool first, then the client's two calls, quoted", missing())
        other = lambda: lines("other") == [head + "missing", posix("other")]
        check("now: installed under another project's scope only → missing here", other())
        stale = lambda: lines("old") == [head + "stale", posix("old", verb="update")]
        check("now: an install older than the switch.mjs beside the tool → plugin=stale and the install line whose last call is `plugin update` (`install` on an installed id leaves the old version recorded)", stale())
        # the same four checks with windows() pinned True: whatever the host, `now` prints PowerShell's line (L-1 to L-10)
        missing_nt = lambda: lines("none", nt=True) == [head + "missing", posix("none", nt=True)]
        check("now: missing, the platform pinned to Windows → the PowerShell line, joined with ntpath and escaped with backticks", missing_nt())
        other_nt = lambda: lines("other", nt=True) == [head + "missing", posix("other", nt=True)]
        check("now: installed under another project's scope only, pinned to Windows → missing here", other_nt())
        stale_nt = lambda: lines("old", nt=True) == [head + "stale", posix("old", verb="update", nt=True)]
        check("now: stale, pinned to Windows → the PowerShell line, its last call `plugin update`", stale_nt())
        rebuilt = lambda: lines("rebuilt") == [head + "stale", posix("rebuilt", verb="update")]
        check("now: a rebuilt switch.mjs over an older installed hook at the same version → plugin=stale and the `plugin update` line (bytes compared when versions tie)", rebuilt())
        check("now: a counting install whose hook does not read at its installPath → unknown, no install line", lines("gone") == [head + "unknown"])
        check("now: a hook byte-equal to the switch.mjs beside the tool, at its version → installed, never stale", installed())
        crlf = lambda: lines("crlf") == [head + "installed"]
        check("now: a hook that differs from the switch.mjs beside the tool only by CRLF line endings, at its version → installed, no install line (M3-D7)", crlf())
        stray = lambda: lines("stray") == [head + "stale", posix("stray", verb="update")]
        check("now: a hook that differs by one real byte, a CR not before a LF, at the same version → still stale, the `plugin update` line", stray())
        newer = lambda: lines("new") == [head + "installed"]
        check("now: an install newer than the switch.mjs beside the tool is installed (versions compared, not bytes)", newer())
        check("now: a counting install with no readable version → unknown, no install line", lines("noversion") == [head + "unknown"])
        win = ('node "%s\\switch.mjs" build --out "%s\\pb-switch-src"; & "%s" plugin marketplace add "%s\\pb-switch-src"; '
               '& "%s" plugin install pb-switch@pb --scope user') % (WIN_TOOLS, WIN_CFG, WIN_EXE, WIN_CFG, WIN_EXE)
        def windows_line():
            with _env({"CLAUDE_CONFIG_DIR": WIN_CFG, "CLAUDE_CODE_EXECPATH": WIN_EXE}):
                return plugin_report(WIN_ROOT, True, WIN_TOOLS) == ("missing", win)
        check("now: missing on Windows → one PowerShell line, the build first, the spaced paths quoted", windows_line())
        win_up = win.replace("plugin install", "plugin update")
        def windows_stale():
            with _env({"CLAUDE_CONFIG_DIR": WIN_CFG, "CLAUDE_CODE_EXECPATH": WIN_EXE}):
                return install_line(WIN_EXE, WIN_TOOLS + "\\switch.mjs", WIN_CFG + "\\pb-switch-src", True, True) == win_up
        check("now: stale on Windows → the same PowerShell line, its last call `plugin update`", windows_stale())
        bare = lambda: lines("none", None) == [head + "missing", posix("none", "claude")]
        check("now: no $CLAUDE_CODE_EXECPATH → `claude`, never a path looked up", bare())
        bare_nt = lambda: lines("none", None, True) == [head + "missing", posix("none", "claude", nt=True)]
        check("now: no $CLAUDE_CODE_EXECPATH, pinned to Windows → `claude`, never a path looked up", bare_nt())
        unknown = lambda: lines("bad") == [head + "unknown"] and lines("shape") == [head + "unknown"]
        check("now: a malformed record or one of the wrong shape → plugin=unknown, no install line", unknown())
        saved = plugin_state
        globals()["plugin_state"] = lambda c, r, nt, want=None, tdir=None: 1 / 0
        try:
            check("now: a crash in the plugin read → plugin=unknown, the model and level still printed", lines("user") == [head + "unknown"])
        finally:
            globals()["plugin_state"] = saved
        plant("an install that counts here read as missing", "scope_here", lambda e, r, nt: False, installed)
        plant("the install line's paths unquoted", "install_line", _unquoted, missing)
        plant("a stale line that ends in `plugin install`", "install_line", _stale_install, stale)
        plant("a stale PowerShell line that ends in `plugin install`", "install_line", _stale_install, windows_stale)
        plant("an install line without its build", "install_line", _no_build, missing)
        plant("an install line whose folder is inside the checkout", "install_line", _folder_in_checkout, missing)
        plant("a stale copy read as installed", "plugin_state",
              lambda c, r, nt, want=None, tdir=None, f=plugin_state: f(c, r, nt, None, tdir), stale)
        plant("a same-version rebuild read as installed (versions only)", "hook_current", lambda e, tdir: True, rebuilt)
        plant("a hook byte-equal to the built one read as stale", "hook_current", lambda e, tdir: False, installed)
        plant("a CRLF copy of the hook read as stale (raw bytes compared)", "hook_current", _raw_hook_current, crlf)
        plant("a stray CR set aside with the CRLFs (every CR dropped)", "hook_current", _any_cr_hook_current, stray)
        plant("a newer install read as stale (bytes, not versions)", "plugin_state",
              lambda c, r, nt, want=None, tdir=None, f=plugin_state: "stale" if f(c, r, nt) == "installed" and "99.0.0" in open(os.path.join(c, "plugins", "installed_plugins.json")).read() else f(c, r, nt, want, tdir), newer)
        plant("another project's install counted here", "scope_here", lambda e, r, nt: e.get("scope") in ("user", "project", "local"), other)
        plant("the POSIX line on Windows", "install_line", lambda c, s, d, nt, stale=False, f=install_line: f(c, s, d, False, stale), windows_line)
        plant("the POSIX checks pinned to the wrong platform", "_pin", lambda nt: not nt, missing)
        plant("the Windows checks pinned to the wrong platform", "_pin", lambda nt: not nt, missing_nt)
        plant("the PATH's claude named when $CLAUDE_CODE_EXECPATH is unset", "client_path", _path_claude, bare)
        plant("an unreadable record read as missing", "plugin_state",
              lambda c, r, nt, want=None, tdir=None, f=plugin_state: "missing" if f(c, r, nt, want, tdir) == "unknown" else f(c, r, nt, want, tdir), unknown)
        plant("a sidechain's record read as the running request", "pick_now", _last_of_all,
              lambda: json.loads(nowrun()[1])["model"] == "claude-opus-5-5")
        plant("the file's first main-loop record read instead of its last", "pick_now", _first_main,
              lambda: json.loads(nowrun()[1])["model"] == "claude-opus-5-5")
        plant("a level read from $CLAUDE_EFFORT where the record's differs", "level_of", _level_from_env,
              lambda: json.loads(nowrun()[1])["level"] == "xhigh")
        plant("no session file printed as a model", "no_model", _guessed_model,
              lambda: _now_run(["now", "--sessions", os.path.join(tmp, "empty")], "snow", "high", cfg["user"])[0] == 1)
        # L-21: a block run in an orchestrator's sub-agent reads from that sub-agent's transcript, matched by the task id
        # its launch prompt names; `now` from the sub-agent whose own call is running. No match: the main-loop read, as before.
        oplan, odir = _orch_fixture(tmp)
        orows = lambda: {r["id"]: r for r in build(oplan, None, [odir])}
        o = orows()
        t8_ok = lambda r: (r["M9-T8"]["rung"] == "Sonnet 5.5, high" and r["M9-T8"]["sessions"] == ["orch/agent-a8"]
                           and r["M9-T8"]["via"] == "prompt" and r["M9-T8"]["rung_basis"] == "session of the claim run")
        check("sub-agent: a block its launch prompt names reads from its transcript - the rung, the claim's session, under the parent's id",
              t8_ok(o))
        check("sub-agent: its cost from its own tokens (2 x 1000 output at Sonnet's list price), never the orchestrator's",
              o["M9-T8"]["cost_usd"] == 0.02 and o["M9-T8"]["cost_basis"] == "priced from list prices")
        check("sub-agent: a parallel twin reads from its own transcript, by its task id, not by the time it ran",
              o["M9-T9"]["rung"] == "Sonnet 5.5, medium" and o["M9-T9"]["sessions"] == ["orch/agent-a9"])
        t10_ok = lambda r: r["M9-T10"]["rung"] == "Opus 5.5, xhigh" and r["M9-T10"]["sessions"] == ["orch"] and r["M9-T10"]["via"] == "stamps"
        check("sub-agent: a block no sub-agent names keeps the main-loop read by its stamps; a helper naming no block joins nothing",
              t10_ok(o))
        t11_ok = lambda r: r["M9-T11"]["rung"] == "Sonnet 5.5, high" and r["M9-T11"]["sessions"] == ["orch2/agent-b11"]
        check("sub-agent: the orchestrator's prompt naming the block too leaves its main loop out of the block", t11_ok(o))
        plant("a sub-agent's block read from the orchestrator's main loop (its transcript not read)", "subagent_files",
              _no_subagents, lambda: t8_ok(orows()))
        plant("the orchestrator's main loop kept beside its sub-agent's", "own_parts", lambda parts: parts, lambda: t11_ok(orows()))
        plant("a sub-agent naming no block matched to one by time", "stamped", lambda s: True, lambda: t10_ok(orows()))
        onow, wait = _orch_now_fixture(tmp), NOW_WAIT
        globals()["NOW_WAIT"] = 1.0             # the selftest's own wait: a call 0.3 s late is inside it, a miss costs 1 s
        orun = lambda sid: _now_run(["now", "--sessions", onow, "--json"], sid, "low", cfg["user"])
        sub_ok = lambda: (lambda rc, out: rc == 0 and json.loads(out)["model"] == "claude-sonnet-5-5"
                          and json.loads(out)["level"] == "high")(*orun("live"))
        check("now in a sub-agent: the sub-agent whose `now` call is running - its model and level, not the orchestrator's",
              sub_ok())
        rc, out = orun("quiet")
        check("now, no sub-agent's call running: the session's main loop, as before",
              rc == 0 and json.loads(out)["model"] == "claude-opus-5-5" and json.loads(out)["level"] == "xhigh")
        rc, out = _now_run(["now", "--sessions", onow], "both", "low", cfg["user"])
        check("now: two calls running at once on two rungs -> `model unknown`, NO-GO, never a pick",
              rc == 1 and out.startswith("model unknown (2 `now` calls running at once") and "=== NO-GO: no model read ===" in out)
        plant("a sub-agent's `now` read from the orchestrator's main loop", "now_callers", _no_subagents, sub_ok)
        plant("the sub-agent written last read as the caller (time, not its call)", "now_callers", _newest_sub, sub_ok)
        plant("a finished sub-agent's unanswered call read as running", "finished", lambda path: False, sub_ok)
        sonnet5 = "claude-sonnet-5-5"
        late = _agent(onow, "quiet", "late", [("p", "execute M9-T9"), ("r", "z1", sonnet5, "medium", False, (0, 0, 0, 1),
                                                                       datetime.datetime(2026, 11, 3, 9, 0), 1)])
        def late_ok():
            with open(late, encoding="utf-8") as f:
                body = f.read()
            _wr(late, body)
            rec = {"type": "assistant", "isSidechain": True, "agentId": "late", "effort": "medium", "timestamp": "2026-11-03T14:00:00Z",
                   "message": {"id": "z2", "model": sonnet5, "content": [{"type": "tool_use", "id": "u8", "name": "Bash",
                                                                         "input": {"command": NOW_CALL}}], "usage": {}}}
            timer = threading.Timer(0.3, lambda: _wr(late, body + json.dumps(rec) + "\n"))
            timer.start()
            try:
                rc, out = orun("quiet")
            finally:
                timer.join()
                _wr(late, body)
            return rc == 0 and json.loads(out)["level"] == "medium"
        check("now: the running call's record written 0.3 s after `now` starts is waited for (an unfinished sub-agent in the session)",
              late_ok())
        plant("`now` reading before its own call's record lands", "NOW_WAIT", 0.0, late_ok)
        check("now: the wait ends, the main loop read, when no call shows (`quiet` again, its sub-agents unfinished)",
              json.loads(orun("quiet")[1])["level"] == "xhigh")
        globals()["NOW_WAIT"] = wait
        cells, checked, wrong = check_prices(PRICE_PAGE)
        check("prices: every cell of the table is on a page row and equals it (%d cells, %d checked)" % (cells, checked),
              cells == checked and not wrong)
        for w in wrong:
            check("prices: " + w, False)
        check("prices: a model with a row the page does not hold is counted as unchecked cells, never passed",
              check_prices(PRICE_PAGE, dict(PRICES, **{"claude-opus-9-9": (1.0, 1.25, 0.1, 5.0)}))[:2] == (cells + 4, checked))
        check("prices: the cache-read weight of each model is its page ratio (0.025 / 0.05 / 0.1), a read never weighing 0", cache_read_weight_ok())
        check("prices: Haiku 5.5's long-prompt tier keeps the weights of its short one (list-priced figures differ by the rate only)",
              all(abs(a / LONG_PROMPT[m][1][0] - b / PRICES[m][0]) < 1e-9 for m in LONG_PROMPT
                  for a, b in zip(LONG_PROMPT[m][1], PRICES[m])))
        check("prices: a dated id weighs as its model, a model the table lacks as UNITS",
              units("claude-opus-5-5-20260301") == units("claude-opus-5-5") and units("claude-x-1-1") == UNITS)
        check("prices: a list-priced prompt over 100k tokens on Haiku 5.5 costs five times the short one, the cache read at its own 0.1x",
              abs(token_cost([{"model": "claude-haiku-5-5", "u": (200000, 0, 0, 0)}], {})[0] - 0.1) < 1e-9
              and abs(token_cost([{"model": "claude-haiku-5-5", "u": (100000, 0, 0, 0)}], {})[0] - 0.01) < 1e-9
              and abs(token_cost([{"model": "claude-opus-5-5", "u": (0, 1000000, 0, 0)}], {})[0] - 0.2) < 1e-9)
        plant("a cache-read weight zeroed", "units", lambda model: (1.0, 0.0, 1.25, 5.0), cache_read_weight_ok)
        plant("a price cell edited (Opus 5.5's output)", "PRICES", dict(PRICES, **{"claude-opus-5-5": (4.0, 5.0, 0.20, 25.0)}),
              lambda: not check_prices(PRICE_PAGE)[2])
        plant("a long-prompt tier ignored", "list_rate", lambda model, prompt=0: PRICES[_model_key(model)][0] / 1e6,
              lambda: abs(token_cost([{"model": "claude-haiku-5-5", "u": (200000, 0, 0, 0)}], {})[0] - 0.1) < 1e-9)
        _prices_line = "prices: %d cells, %d checked" % (cells, checked)
    except Exception as e:                      # a crash is a failed check, never a traceback in place of the verdict
        check("selftest stopped after %d checks: %s: %s" % (len(checks), type(e).__name__, e), False)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    failed = [n for n, ok in checks if not ok]
    if a.json:
        print(json.dumps({"cmd": "selftest", "checks": len(checks), "failed": failed, "plants_red": sum(1 for _, r in plants if r),
                          "prices": _prices_line}))
    else:
        print("selftest: checks=%d passed=%d failed=%d · plants red %d/%d" % (
            len(checks), len(checks) - len(failed), len(failed), sum(1 for _, r in plants if r), len(plants)))
        print(_prices_line)
        for n in failed:
            print("FAIL: " + n)
    bad = not checks or failed
    if not a.json:
        print("=== NO-GO: %s ===" % ("zero checks ran" if not checks else "%d check(s) failed" % len(failed)) if bad else "=== GO ===")
    return 1 if bad else 0


def build_mixed(sdir):
    """A session whose main loop ran 3 requests on one rung and 1 on another reads `mixed`."""
    day = datetime.datetime(2026, 10, 5, 9, 0)
    p = os.path.join(os.path.dirname(sdir), "mixed")
    opened = "<ide_opened_file>The user opened the file /x/milestones/m9/m9_implementation_plan.md in the IDE.</ide_opened_file>"
    ev = [("p", opened, "do task T1")] + [("r", "x%d" % i, "claude-sonnet-5-5", "high" if i else "medium", False, (0, 0, 0, 1), day, 1)
                                    for i in range(4)]
    _session(os.path.join(p, "m.jsonl"), "m", ev, 0.1, {})
    plan = os.path.join(os.path.dirname(sdir), "milestones", "m9", "m9_implementation_plan.md")
    rows = build(plan, None, [p])
    return bool(rows) and rows[0]["mixed"]


# ---------------------------------------------------------------- CLI
def main(argv=None):
    ap = argparse.ArgumentParser(prog="rung_record.py", description="Each DONE block's rung, claim run and cost, by class "
                                 "and rung. Guide: docs/agent/rung_record.md")
    sub = ap.add_subparsers(dest="cmd", required=True, metavar="<command>")
    sp = sub.add_parser("report", help="the record: per block, per class and rung, the rule (4) verdict")
    sp.add_argument("--plan", help="default: the newest milestones/*/*_implementation_plan.md")
    sp.add_argument("--since", metavar="YYYY-MM-DD", help="only blocks DONE on or after this date")
    sp.add_argument("--sessions", nargs="+", metavar="dir", help="default: the folders the working folder and each parent up to three map to, and a moved project's earlier ones")
    sp.add_argument("--blocks", action="store_true", help="also one line per block")
    sp.add_argument("--json", action="store_true", help="machine output, for agents")
    sp = sub.add_parser("now", help="the model and level of the running request, read from this session's file")
    sp.add_argument("--sessions", nargs="+", metavar="dir", help="default: the folders the working folder and each parent up to three map to")
    sp.add_argument("--json", action="store_true", help="machine output, for agents")
    sp = sub.add_parser("selftest", help="red-armed selftest on a temp fixture")
    sp.add_argument("--json", action="store_true", help="machine output, for agents")
    a = ap.parse_args(argv)
    return {"report": cmd_report, "now": cmd_now, "selftest": cmd_selftest}[a.cmd](a)


if __name__ == "__main__":
    for stream in (sys.stdout, sys.stderr):      # a cp437 or ASCII console must not crash on a `·` or a `—`
        with contextlib.suppress(AttributeError, ValueError, OSError, io.UnsupportedOperation):
            stream.reconfigure(encoding="utf-8", errors="backslashreplace")
    try:
        sys.exit(main())
    except Exception as e:                  # a crash is a NO-GO with its cause, never a bare traceback
        print("=== NO-GO: rung_record.py stopped: %s: %s ===" % (type(e).__name__, e))
        sys.exit(1)
