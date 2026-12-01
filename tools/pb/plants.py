#!/usr/bin/env python3
"""plants.py - a project's planted bugs by id, each one text replaced once or refused (PLAYBOOK annex §A.12).

  python3 tools/pb/plants.py <id> [--table <file>] [--json]   plant that bug in the folder it runs in - a scratch copy
  python3 tools/pb/plants.py list [--table <file>] [--json]   every plant: its scope, its file, how often its text occurs
                                                              there (x1: it applies), its bug
  python3 tools/pb/plants.py selftest                         the helper's own checks and plants, in a temp folder

The table is the project's own file, `tools/pb/plants.json` from the folder the call runs in (`--table` names another),
never the annex's: {"plants": {"<id>": {"scope": "<the scope that must see it>", "file": "<path from the root>",
"old": "<the text replaced, once>", "new": "<its replacement>", "bug": "<what the scope must see, in words>"}}}.
A scope's plant calls it as a function plant (§A.2): {"id": "<id>", "patch": "{python} tools/pb/plants.py <id>",
"targets": ["<the file>", "tools/pb/plants.json"]}. A plant replaces its `old` once, the file's own line endings kept,
the write atomic. Its text absent or repeated, or its file unreadable: the call prints `<scope> · plant <id> · stale -
<why> - refused, never armed: re-cut it on the code as it reads now` (verify.py's words) and ends NO-GO with no byte
changed - in a red arm an ERROR, never a red. A folder holding `.git` is refused: a plant lands in a scratch copy only.
A table the helper cannot read (a key twice, a key it does not know, a path outside the tree, a plant that plants
nothing, no plant at all) is a wrong call, named. Standard library only; one counts line, then `=== GO ===` or
`=== NO-GO: <reason> ===` (exit 0 / 1). Usage: docs/agent/testing.md (« Red arm »).
"""
import contextlib
import hashlib
import io
import json
import os
import re
import stat
import sys
import tempfile
import time
from pathlib import Path

TABLE = "tools/pb/plants.json"
KEYS = ("scope", "file", "old", "new", "bug")
COMMANDS = ("list", "selftest")
ID_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9_.-]*$")
STALE = "stale - {why} - refused, never armed: re-cut it on the code as it reads now"   # verify.py's STALE (N-12)
ANCHOR = "its anchor - the text of {file} it replaces - occurs {n} times in the file, not once"
USAGE = "usage: plants.py <id> | list | selftest [--table <file>] [--json]"


class Refused(Exception):
    """A call or a table the helper cannot take: the first thing wrong, named."""


# ---------------------------------------------------------------- the rules, one function each
def once(n):
    """The one rule of a plant: its text occurs exactly once in its file."""
    return n == 1


def holds_git(root):
    return (Path(root) / ".git").exists()


def outside(path):
    """True when a table's path leaves the tree: absolute, a drive, or a `..` part."""
    parts = path.replace("\\", "/").split("/")
    return path.startswith(("/", "\\")) or ".." in parts or bool(re.match(r"^[A-Za-z]:", path))


def eol_of(text):
    return "\r\n" if "\r\n" in text else "\n"


def unique_keys(where):
    """json's object hook: a key written twice is refused, never the last one silently kept."""
    def hook(pairs):
        seen = {}
        for k, v in pairs:
            if k in seen:
                raise Refused(f"{where}: the key {k!r} twice")
            seen[k] = v
        return seen
    return hook


# ---------------------------------------------------------------- the table and the plant's file
def load(root, table):
    """{id: row} from the project's table, in its order - or Refused naming the first thing wrong."""
    where = f"the table {table}"
    try:
        raw = (Path(root) / table).read_bytes().decode("utf-8-sig")
    except (OSError, UnicodeDecodeError) as exc:
        raise Refused(f"{where} cannot be read ({type(exc).__name__})") from None
    try:
        doc = json.loads(raw, object_pairs_hook=unique_keys(where))
    except ValueError as exc:
        raise Refused(f"{where} is not JSON: {exc}") from None
    if not isinstance(doc, dict) or list(doc) != ["plants"] or not isinstance(doc["plants"], dict):
        raise Refused(f'{where}: one key, "plants", an object of plants by id')
    if not doc["plants"]:
        raise Refused(f"{where} holds no plant: a helper that cannot plant")
    for pid, row in doc["plants"].items():
        at = f"{where}, plant {pid}"
        if not ID_RE.match(pid) or pid in COMMANDS:
            raise Refused(f"{at}: an id is letters, digits, `_`, `.` and `-`, never `list` or `selftest`")
        if not isinstance(row, dict):
            raise Refused(f"{at}: not an object")
        extra, missing = sorted(set(row) - set(KEYS)), [k for k in KEYS if k not in row]
        if extra or missing:
            raise Refused(f"{at}: " + (f"the key {extra[0]!r} is none of {', '.join(KEYS)}" if extra
                                       else f"no {missing[0]!r}"))
        bad = [k for k in KEYS if not isinstance(row[k], str) or (k != "new" and not row[k])]
        if bad:
            raise Refused(f"{at}: {bad[0]} is not " + ("a string" if bad[0] == "new" else "a non-empty string"))
        if row["old"].replace("\r\n", "\n") == row["new"].replace("\r\n", "\n"):
            raise Refused(f"{at}: its new text is its old one - it plants nothing")
        if outside(row["file"]):
            raise Refused(f"{at}: {row['file']}: a path outside the tree")
    return doc["plants"]


def as_eol(text, eol):
    return text.replace("\r\n", "\n").replace("\n", eol)


def read_plant(root, row):
    """((the file's text, its line ending, how often the plant's text occurs in it), None) or (None, why not)."""
    try:
        text = (Path(root) / row["file"]).read_bytes().decode("utf-8")
    except (OSError, UnicodeDecodeError) as exc:
        return None, f"{row['file']} cannot be read ({type(exc).__name__})"
    eol = eol_of(text)
    return (text, eol, text.count(as_eol(row["old"], eol))), None


def stale_why(row, found, why):
    """Why the plant cannot plant on the file as it reads now, or None."""
    if why or once(found[2]):
        return why
    return ANCHOR.format(file=row["file"], n=found[2])


def put(path, data):
    """Write whole or not at all: a temp file beside, then replace (retried while another process holds it)."""
    fd, tmp = tempfile.mkstemp(prefix=path.name + ".", suffix=".part", dir=str(path.parent))
    try:
        with os.fdopen(fd, "wb") as fh:
            fh.write(data)
        os.chmod(tmp, stat.S_IMODE(os.stat(path).st_mode))
        for attempt in range(20):
            try:
                os.replace(tmp, path)
                break
            except PermissionError:
                if attempt == 19:
                    raise
                time.sleep(0.1)
    finally:
        if os.path.exists(tmp):
            os.unlink(tmp)                                     # its own temp file, never the tree's


# ---------------------------------------------------------------- the calls
def verdict(as_json, lines, counts, reason=None):
    if as_json:
        print(json.dumps({"lines": lines, "counts": counts, "verdict": "GO" if reason is None else f"NO-GO: {reason}"}))
    else:
        print("\n".join(lines + [" · ".join(f"{k}: {v}" for k, v in counts.items())]))
        print("=== GO ===" if reason is None else f"=== NO-GO: {reason} ===")
    return 0 if reason is None else 1


def cmd_list(root, rows, as_json):
    lines, stale = [], []
    for pid, row in rows.items():
        found, why = read_plant(root, row)
        lines.append(f"{row['scope']} · plant {pid} · {row['file']} x{'?' if found is None else found[2]} · {row['bug']}")
        why = stale_why(row, found, why)
        if why:
            stale.append(f"{row['scope']} · plant {pid} · " + STALE.format(why=why))
    counts = {"plants": len(rows), "apply here": len(rows) - len(stale), "stale": len(stale)}
    return verdict(as_json, lines + stale, counts, f"{len(stale)} stale plant(s) - re-cut on the code" if stale else None)


def cmd_plant(root, rows, pid, as_json):
    row = rows[pid]
    found, why = read_plant(root, row)
    why = stale_why(row, found, why)
    if why:
        return verdict(as_json, [f"{row['scope']} · plant {pid} · " + STALE.format(why=why)],
                       {"plants": 1, "planted": 0, "stale": 1}, "a stale plant - nothing changed")
    text, eol, _n = found
    put(Path(root) / row["file"], text.replace(as_eol(row["old"], eol), as_eol(row["new"], eol), 1).encode("utf-8"))
    return verdict(as_json, [f"planted {pid}: {row['file']} - {row['bug']}"], {"plants": 1, "planted": 1, "stale": 0})


def main(argv, root=None):
    root, args, table, as_json = Path(root or os.getcwd()), [], TABLE, False
    it = iter(argv)
    try:
        for a in it:
            if a == "--json":
                as_json = True
            elif a == "--table":
                table = next(it, None)
                if not table or table.startswith("-"):
                    raise Refused("--table takes a file")
            elif a.startswith("-") or args:
                raise Refused(f"{a}: not a call of this tool")
            else:
                args.append(a)
        if not args:
            raise Refused("no call")
    except Refused as exc:
        return verdict(as_json, [f"plants.py: {exc}", USAGE], {"plants": 0}, "a wrong call")
    if args == ["selftest"]:
        return selftest()
    if args != ["list"] and holds_git(root):
        return verdict(as_json, ["plants.py: this folder holds .git - a plant lands in a scratch copy only "
                                 "(verify.py --redarm)"], {"plants": 0}, "refused in the repository - nothing changed")
    try:
        rows = load(root, table)
    except Refused as exc:
        return verdict(as_json, [f"plants.py: {exc}"], {"plants": 0}, "a wrong table - nothing changed")
    if args == ["list"]:
        return cmd_list(root, rows, as_json)
    if args[0] not in rows:
        return verdict(as_json, [f"plants.py: no plant {args[0]} in {table} - ids: {', '.join(rows)}", USAGE],
                       {"plants": 0}, "a wrong call - nothing changed")
    return cmd_plant(root, rows, args[0], as_json)


# ---------------------------------------------------------------- selftest (red-armed)
EXPECT = "{scope} · plant {pid} · stale - {why} - refused, never armed: re-cut it on the code as it reads now"
FILES = {"src/a.txt": b"alpha\nbeta\ngamma\n", "src/b.txt": b"one\r\ntwo\r\nthree\r\n", "src/r.txt": b"x = 1\nx = 1\n"}
GOOD = {"applies": {"scope": "unit", "file": "src/a.txt", "old": "beta", "new": "BETA", "bug": "beta shouted"},
        "crlf": {"scope": "unit", "file": "src/b.txt", "old": "one\ntwo\n", "new": "one\nTWO\n", "bug": "two shouted"}}
STALE_ROWS = {"repeated": {"scope": "lint", "file": "src/r.txt", "old": "x = 1", "new": "x = 2", "bug": "x moved"},
              "absent": {"scope": "lint", "file": "src/a.txt", "old": "delta", "new": "DELTA", "bug": "delta shouted"},
              "missing": {"scope": "lint", "file": "src/none.txt", "old": "q", "new": "r", "bug": "q moved"}}
WHY = {"repeated": "its anchor - the text of src/r.txt it replaces - occurs 2 times in the file, not once",
       "absent": "its anchor - the text of src/a.txt it replaces - occurs 0 times in the file, not once",
       "missing": "src/none.txt cannot be read (FileNotFoundError)"}
ROW = {"scope": "unit", "file": "src/a.txt", "old": "beta", "new": "BETA", "bug": "b"}
BAD_TABLES = [   # (what is wrong, the table's text, a word its refusal names)
    ("an id twice", '{"plants": {"p": %s, "p": %s}}' % (json.dumps(ROW), json.dumps(ROW)), "'p' twice"),
    ("a key it does not know", json.dumps({"plants": {"p": {**ROW, "olds": "x"}}}), "'olds'"),
    ("a key missing", json.dumps({"plants": {"p": {k: v for k, v in ROW.items() if k != "bug"}}}), "no 'bug'"),
    ("a path outside the tree", json.dumps({"plants": {"p": {**ROW, "file": "../escape.txt"}}}), "outside the tree"),
    ("a plant that plants nothing", json.dumps({"plants": {"p": {**ROW, "new": "beta"}}}), "plants nothing"),
    ("an empty old text", json.dumps({"plants": {"p": {**ROW, "old": ""}}}), "old is not"),
    ("no plant", '{"plants": {}}', "holds no plant"),
    ("not JSON", '{"plants": ', "is not JSON"),
    ("an id that is a command", json.dumps({"plants": {"list": ROW}}), "never `list`"),
]
MUTANTS = {   # a bug of the helper's own: each must turn one check red
    "once_any": ("once", lambda n: n >= 1),
    "once_absent": ("once", lambda n: n <= 1),
    "git_blind": ("holds_git", lambda root: False),
    "outside_ok": ("outside", lambda path: False),
    "eol_lost": ("eol_of", lambda text: "\n"),
    "dups_taken": ("unique_keys", lambda where: dict),
    "stale_words": ("STALE", "stale - {why} - refused: re-cut it"),
    "reader_rewrites": ("read_plant", None),                 # wraps the real reader: it rewrites the file LF first
}


def snapshot(top):
    """{path: sha256} of every file under `top` - a refused call that moved a byte, or left one, is seen."""
    out = {}
    for d, _dirs, names in os.walk(top):
        for n in names:
            p = os.path.join(d, n)
            with open(p, "rb") as fh:
                out[os.path.relpath(p, top)] = hashlib.sha256(fh.read()).hexdigest()
    return out


def suite(tmp, words):
    """[(check, ok)] over a fresh fixture: the calls a scope makes, and every refusal."""
    checks, proj = [], os.path.join(tmp, "proj")

    def check(name, ok):
        checks.append((name, bool(ok)))

    def lay(table):
        for p in list(Path(tmp).rglob("*"))[::-1]:
            (p.rmdir if p.is_dir() and not p.is_symlink() else p.unlink)()
        for rel, data in {**FILES, TABLE: table.encode("utf-8")}.items():
            os.makedirs(os.path.dirname(os.path.join(proj, rel)), exist_ok=True)
            with open(os.path.join(proj, rel), "wb") as fh:
                fh.write(data)
        with open(os.path.join(tmp, "escape.txt"), "wb") as fh:
            fh.write(b"beta\n")

    def run(*argv):
        out = io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(io.StringIO()):
            try:
                rc = main(list(argv), root=proj)
            except Exception as exc:                          # a mutant may crash the call: a red, not the selftest's end
                print(f"crashed: {type(exc).__name__}: {exc}")
                rc = 2
        text = out.getvalue()
        checks.append((f"the verdict agrees with the exit: {' '.join(argv)}",
                       "--json" in argv or rc in (0, 1) and text.rstrip().endswith("=== GO ===") == (rc == 0)))
        return rc, text

    def refused(name, argv, word):
        before = snapshot(tmp)
        rc, out = run(*argv)
        check(f"{name} → NO-GO, {word!r} named, no byte moved", rc == 1 and word in out and snapshot(tmp) == before)

    def read(rel):
        with open(os.path.join(proj, rel), "rb") as fh:
            return fh.read()

    good, full = json.dumps({"plants": GOOD}), json.dumps({"plants": {**GOOD, **STALE_ROWS}})
    lay(good)
    before = snapshot(tmp)
    rc, out = run("list")
    check("list, every plant applies → GO", rc == 0 and "plants: 2 · apply here: 2 · stale: 0" in out and
          "unit · plant applies · src/a.txt x1 · beta shouted" in out and "unit · plant crlf · src/b.txt x1" in out)
    check("list writes nothing", snapshot(tmp) == before)
    rc, out = run("applies")
    check("a plant applied → GO, its text replaced once, the rest of the tree as it was",
          rc == 0 and "planted applies: src/a.txt - beta shouted" in out and read("src/a.txt") == b"alpha\nBETA\ngamma\n"
          and {k: v for k, v in snapshot(tmp).items() if k != os.path.join("proj", "src", "a.txt")} ==
          {k: v for k, v in before.items() if k != os.path.join("proj", "src", "a.txt")})
    rc, out = run("crlf")
    check("a two-line plant in a CRLF file → GO, the file's CRLF kept", rc == 0 and
          read("src/b.txt") == b"one\r\nTWO\r\nthree\r\n")
    rc, out = run("applies", "--json")
    with contextlib.suppress(ValueError):
        out = json.loads(out)
    check("the plant again, its text gone (--json) → NO-GO: a plant applies once",
          rc == 1 and isinstance(out, dict) and out.get("counts", {}).get("stale") == 1)
    lay(full)
    rc, out = run("list")
    check("list with three stale plants → NO-GO, each named in the runner's words", rc == 1 and
          "plants: 5 · apply here: 2 · stale: 3" in out and "lint · plant repeated · src/r.txt x2" in out and
          "lint · plant missing · src/none.txt x?" in out and
          all(words.format(scope="lint", pid=p, why=w) in out for p, w in WHY.items()))
    for pid in ("repeated", "absent", "missing"):
        refused(f"a plant {pid}", [pid], words.format(scope="lint", pid=pid, why=WHY[pid]))
    check("a missing file is not created", not os.path.exists(os.path.join(proj, "src", "none.txt")))
    os.mkdir(os.path.join(proj, ".git"))
    refused("a plant in a folder holding .git", ["applies"], "refused in the repository")
    os.rmdir(os.path.join(proj, ".git"))
    refused("an id the table lacks", ["nosuch"], "no plant nosuch")
    refused("a call with no id", [], "a wrong call")
    os.remove(os.path.join(proj, TABLE))
    refused("no table", ["applies"], "cannot be read (FileNotFoundError)")
    for name, text, word in BAD_TABLES:
        lay(text)
        refused(f"a table with {name}", ["p"] if '"p"' in text else ["list"], word)
    lay(good)
    beside = Path(__file__).with_name("verify.py")
    if beside.is_file():
        m = re.search(r'^STALE = "(.*?)"', beside.read_text(encoding="utf-8"), re.M)
        check("the refusal's words are verify.py's, beside it", m is not None and m.group(1) == STALE)
    else:
        checks.append(("the refusal's words against verify.py's: NOT RUN (no verify.py beside)", None))
    return checks


def selftest():
    start, real, red, failed_plants = time.time(), None, 0, []
    g = globals()
    with tempfile.TemporaryDirectory(prefix="plants_selftest_") as tmp:
        real = suite(tmp, EXPECT)
        for name, (attr, mutant) in MUTANTS.items():
            saved = g[attr]
            if attr == "read_plant":
                def mutant(root, row, _real=saved):
                    p = Path(root) / row["file"]
                    with contextlib.suppress(OSError):
                        p.write_bytes(p.read_bytes().replace(b"\r\n", b"\n"))
                    return _real(root, row)
            g[attr] = mutant
            try:
                caught = [n for n, ok in suite(tmp, EXPECT) if ok is False]
            finally:
                g[attr] = saved
            red += bool(caught)
            if not caught:
                failed_plants.append(name)
    bad, skipped = [n for n, ok in real if ok is False], [n for n, ok in real if ok is None]
    lines = [f"FAIL {n}" for n in bad] + [f"PLANT {n} stayed GREEN: no check saw it" for n in failed_plants] + skipped
    lines.append(f"checks: {len(real) - len(skipped)} · failed: {len(bad)} · not run: {len(skipped)} · "
                 f"plants: {len(MUTANTS)} · red: {red} · {time.time() - start:.2f} s")
    reason = ("zero checks" if not real else f"{len(bad)} check(s) failed" if bad else
              f"{len(failed_plants)} plant(s) not red" if failed_plants else None)
    print("\n".join(lines))
    print("=== GO ===" if reason is None else f"=== NO-GO: {reason} ===")
    return 0 if reason is None else 1


if __name__ == "__main__":
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")
    sys.exit(main(sys.argv[1:]))
