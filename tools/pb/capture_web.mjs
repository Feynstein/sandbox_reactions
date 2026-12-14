#!/usr/bin/env node
/* capture_web.mjs - deterministic captures for web stacks (PLAYBOOK annex §A.5).
 *
 *   node tools/pb/capture_web.mjs --routes tools/pb/routes.json --base <url> [--base <name>=<url> ...] --out <dir>
 *        [--viewports 1280x800,390x844] [--fail-on-overflow] [--only <route>[/<state>],...]
 *        [--langs <code>,...] [--timeout-ms 20000] [--lanes <1-8>] [--browser <exe>] [--channel <name>]
 *        [--playwright <dir>] [--task <ID>] [--json]
 *   node tools/pb/capture_web.mjs --routes ... --boot-seed --task <ID> --out <dir>    this run owns the stack
 *   node tools/pb/capture_web.mjs browsers [--playwright <dir>]           which browser a capture would launch
 *   node tools/pb/capture_web.mjs selftest [--live] [--verbose] [--json]
 *
 * The ONE Node file in tools/pb (§A.0): node builtins, and the Playwright the project already has -
 * resolved from the manifest's "playwright" folder (default: the project root), never installed.
 * Per route x state x language x viewport: navigate, wait for the network to go quiet and the ready selector,
 * run the actions, full-page PNG to `<id>[__<state>][__<lang>]__<w>x<h>.png`, measure overflow,
 * then `captions.json` for review_page.py (§A.4): a list of {id, file, route, path, state, lang,
 * viewport, overflow, overflow_doc, overflow_px, overflow_at, caption} - the TV adds flag and note.
 * Every command prints one counts line, failures only when non-zero, then `=== GO ===` /
 * `=== NO-GO: <reason> ===` (exit 0 / 1); `--json` for agents. A capture whose stderr is no terminal (an agent's
 * call, a log) is never silent (m1_contrat.md §14.3, item 4): on stderr, whole lines, `progress: shot <stem> <ok|FAIL>
 * <duration> · <done>/<total> shots · elapsed <duration> · ETA ~<duration>` as each shot ends and `progress: still
 * running <shot | phase> · elapsed <duration> · ETA ~<duration>` after 30 s with no line, stopped before the counts
 * line; there the stdout line per shot gives way (the start line stays). On a terminal, or with --json, as before.
 *
 * Over §A.5, declared:
 * - routes.json is §A.5's LIST, or an object carrying it as "routes" beside the project's values:
 *   base, viewports, locale, timezone, lang_key, langs, playwright, boot. A route with no "states"
 *   captures one unnamed state; with states, exactly those. Ids - route, state, language - match
 *   [A-Za-z0-9][A-Za-z0-9.-]*: no "_", so a stem cut on "__" gives its parts back. An unknown key is
 *   refused (a misspelt key is a value silently dropped); a key starting with "_" is a note.
 * - `--base` repeats: `<url>` is the default, `<name>=<url>` a named stack a route picks with its
 *   `"base": "<name>"`; every base a planned shot uses is probed before anything is written. `{w}` in a
 *   route's path and in the text of an action is the viewport's width, each viewport walking its own
 *   story. `{"shot": {"id", "caption", "frame": "viewport"}}` mid-story captures the page where the story
 *   stands, named `<state>-<id>` in the stem and the caption's state: a story (route x state x language x
 *   viewport) with shots is walked in one page and captures only at them. `capture_web.py` (§A.11) reads
 *   the same three the same way.
 * - Overflow is measured at EVERY viewport, two ways: §A.5's document metric (documentElement's or
 *   body's scrollWidth past innerWidth), and each live element's right edge - outside aria-hidden,
 *   inert and visibility:hidden, a non-zero box, not inside a container that scrolls sideways - more
 *   than 1 px past the viewport. A screen rendered inside a container that clips sideways (the way
 *   react-native-web renders every screen) never scrolls, so the document metric alone cannot fire
 *   there. A capture overflows when either does; its caption carries both, the worst element's px
 *   and its selector.
 * - A route is NO-GO when its response is >= 400, when the ready selector never appears, when an
 *   action throws, or when the page renders BLANK; the network never going quiet is a NOTE (§A.5 puts
 *   the NO-GO on ready). A `--base` that does not answer is refused before anything is written.
 * - The network wait: Playwright's `networkidle` holds every shot a fixed 500 ms past the last request;
 *   the tool counts the requests in flight instead (armed before the navigation, clamped at 0) and
 *   moves on once none has been in flight for QUIET_MS (100 ms). The first ready wait, on a page
 *   loaded and quiet, is capped at READY_MS (5 s): a ready selector that never appears is named then.
 * - The screenshot: a browser's `Unable to capture screenshot` (Chromium's first capture in a fresh
 *   browser can find no frame to copy; under load, any capture) is taken again once on the same page,
 *   noted and counted (`retried`); any other error, or the same one twice, fails the shot.
 * - `--lanes <n>` (a whole number from 1 to 8, default 1): walks up to n of the (viewport x language)
 *   groups at once, each in its own context with its shots in order; captions.json and the failures
 *   read in the plan's order at any n, every wait and deadline unchanged. Only the time moves.
 * - `--only` captures the named routes (each with every state) and route/state rows; every name
 *   must be declared. `--langs` (else the manifest's "langs") captures each language: "lang_key"
 *   names the localStorage key set before the page's first script; languages without it are refused.
 * - `--boot-seed`: this run owns the stack. The manifest's "boot" names its base and the project's
 *   start and stop commands (launch.py's, §A.3, as a rule: seeding is the launcher's business). The
 *   base is probed first - one that already answers is NOT RUN, with nothing started - then start,
 *   capture, and stop in every case; a stack still answering after the stop is a failure.
 * - Nothing is ever deleted: a stale PNG in --out is named in a NOTE. Writes are atomic, the replace
 *   retried while another process still holds the file; printed paths are relative under the
 *   project root and start with ~ under the home folder.
 */
import { createRequire } from 'node:module';
import { fileURLToPath, pathToFileURL } from 'node:url';
import { spawn } from 'node:child_process';
import fs from 'node:fs';
import http from 'node:http';
import net from 'node:net';
import os from 'node:os';
import path from 'node:path';

const SELF = fileURLToPath(import.meta.url);
const HERE = path.dirname(SELF);
const ROOT = path.resolve(HERE, '..', '..');
const ID_RE = /^[A-Za-z0-9][A-Za-z0-9.-]*$/;          // no `_`: every part of a stem survives a cut on `__`
const VP_RE = /^(\d{2,5})x(\d{2,5})$/;
const ACTIONS = ['click', 'fill', 'press', 'wait', 'waitMs', 'shot'];   // `shot`: a capture mid-story
const TOP_KEYS = ['routes', 'base', 'viewports', 'locale', 'timezone', 'lang_key', 'langs', 'playwright', 'boot'];
const ROUTE_KEYS = ['id', 'path', 'ready', 'actions', 'states', 'viewports', 'caption', 'base'];   // `base`: a named --base
const SHOT_KEYS = ['id', 'caption', 'frame'];
const STATE_KEYS = ['id', 'ready', 'actions', 'caption'];
const BOOT_KEYS = ['base', 'start', 'stop', 'deadline_s'];
const DEFAULTS = { viewports: '1280x800,390x844', locale: 'en-US', timezone: 'UTC', timeoutMs: 20000, deadlineS: 120 };
const PW_PACKAGES = ['playwright', '@playwright/test', 'playwright-core'];
const FREEZE = '*,*::before,*::after{animation:none!important;transition:none!important;' +
               'caret-color:transparent!important;scroll-behavior:auto!important}';
const NO_BROWSER = "Playwright browser absent - the install is the lead's";
const NOT_RUN = 'NOT RUN (a stack this run did not start)';
const QUIET_MS = 100;                            // no request in flight this long: the page is quiet enough to shoot
const READY_MS = 5000;                           // the first ready wait, on a page already loaded and quiet
const NO_FRAME = /Unable to capture screenshot/; // the one screenshot error taken again, once
const TUNE = { rename: fs.renameSync, tries: 6, delayMs: 50, pollMs: 100, graceMs: 10000, quietMs: QUIET_MS };   // the selftest's seams
const PROGRESS = { clock: () => performance.now() / 1000, pollMs: 1000, everyS: 30, stream: null };   // a piped run's clock, looks, silence, stream (null: stderr): the selftest's seams

const VALUE_FLAGS = ['routes', 'base', 'out', 'viewports', 'only', 'langs', 'task', 'timeout-ms', 'lanes', 'browser', 'channel', 'playwright'];
const BOOL_FLAGS = ['json', 'fail-on-overflow', 'boot-seed', 'live', 'verbose', 'help'];
const COMMANDS = ['capture', 'browsers', 'selftest'];
const USAGE = [
  'usage: node tools/pb/capture_web.mjs --routes tools/pb/routes.json --base <url> [--base <name>=<url> ...] --out <dir>',
  '         [--viewports 1280x800,390x844] [--fail-on-overflow] [--only <route>[/<state>],...] [--langs <code>,...]',
  '         [--timeout-ms 20000] [--lanes <1-8>] [--browser <exe>] [--channel <name>] [--playwright <dir>] [--task <ID>] [--json]',
  '       node tools/pb/capture_web.mjs --routes ... --boot-seed --task <ID> --out <dir>   (the manifest\'s "boot")',
  '       node tools/pb/capture_web.mjs browsers [--routes <file>] [--playwright <dir>] [--browser <exe>] [--json]',
  '       node tools/pb/capture_web.mjs selftest [--live] [--verbose] [--playwright <dir>] [--json]',
].join('\n');

class Refuse extends Error {}

// ------------------------------------------------------------------ output, files, arguments

/** A printed path: relative under the project root, `~` under the home folder. */
function shown(text) {
  let s = String(text);
  const esc = (p) => p.replace(/[.*+?^${}()|[\]\\]/g, '\\$&');
  for (const [from, to] of [[ROOT, ''], [os.homedir(), '~']]) {
    if (!from || from === path.parse(from).root) continue;
    s = s.replace(new RegExp(`(?<![\\w./\\\\-])${esc(from)}(?:[\\\\/]|(?=$|[\\s"'\`:,;)\\]]))`, 'g'),
      (m) => (/[\\/]$/.test(m) ? (to ? `${to}${path.sep}` : '') : to || '.'));
  }
  return s;
}

function verdict(a, cmd, counts, fails = [], notes = [], reason = null) {
  const ok = !fails.length && !reason;
  const why = reason || (fails.length ? `${fails.length} failure(s)` : '');
  if (a.json) {
    console.log(shown(JSON.stringify({ cmd, counts, failures: fails, notes, verdict: ok ? 'GO' : 'NO-GO', reason: why })));
  } else {
    for (const n of notes) console.log(shown(`NOTE ${n}`));
    console.log(`${cmd}: ${Object.entries(counts).map(([k, v]) => `${k}=${v}`).join(' · ')}`);
    for (const f of fails) console.log(shown(`FAIL ${f}`));
    console.log(ok ? '=== GO ===' : shown(`=== NO-GO: ${why} ===`));
  }
  return ok ? 0 : 1;
}

function sleepMs(ms) { Atomics.wait(new Int32Array(new SharedArrayBuffer(4)), 0, 0, ms); }

/** A duration a person reads (m1_contrat.md §14.3, item 3): `<s> s` under a minute (`2.39 s` under ten, `45 s` from ten),
 *  `<m> min` from a minute (rounded half up), `<h> h <mm> min` from an hour - verify.py's `duration_text`. */
function durationText(secs) {
  const s = Math.max(0, Number(secs) || 0);
  if (s < 59.5) return s < 9.995 ? `${s.toFixed(2)} s` : `${Math.round(s)} s`;
  const m = Math.floor(s / 60 + 0.5);
  return m < 60 ? `${m} min` : `${Math.floor(m / 60)} h ${String(m % 60).padStart(2, '0')} min`;
}

/**
 * A capture whose stderr is no terminal is never silent (m1_contrat.md §14.3, item 4): whole plain lines on stderr,
 * never a carriage return - `progress: shot <stem> <ok|FAIL> <duration> · <done>/<total> shots · elapsed <duration> ·
 * ETA ~<duration>` as each shot ends, and `progress: still running <what> · elapsed <duration> · ETA ~<duration>` when
 * nothing was printed for PROGRESS.everyS, <what> the oldest shot in flight (`+n` the others), else the run's phase.
 * The ETA is always a number (item 5): the mean wall time per ended shot x the shots left; before any ended, the time
 * spent so far x the shots left / lanes. `main` stops it before the counts line - nothing is written after `stop`.
 * On a terminal, or with --json, QUIET stands in: no line, and the stdout line per shot as before.
 */
class Progress {
  constructor(stream, clock = PROGRESS.clock) {
    this.stream = stream;
    this.clock = clock;
    this.piped = true;
    this.on = true;
    this.timer = null;
    this.t0 = this.last = clock();
    this.total = 0;
    this.done = 0;
    this.lanes = 1;
    this.running = new Map();                    // stem -> when it began, oldest first
    this.phase = 'capture';
  }

  say(text) {
    if (!this.on) return false;
    try { this.stream.write(`progress: ${text}\n`); } catch { /* a closed stream: the capture goes on */ }
    this.last = this.clock();
    return true;
  }

  tail() {
    const e = this.clock() - this.t0;
    const left = this.total - this.done;
    const eta = this.done ? (e / this.done) * left : (e * left) / this.lanes;
    return `elapsed ${durationText(e)} · ETA ~${durationText(eta)}`;
  }

  start(total, lanes) {
    this.total = total;
    this.lanes = lanes;
    this.timer = setInterval(() => this.beat(), PROGRESS.pollMs);
    if (this.timer.unref) this.timer.unref();
    return this;
  }

  begin(stem) { this.running.set(stem, this.clock()); }

  end(stem, ok) {
    const t = this.running.get(stem);
    this.running.delete(stem);
    this.done += 1;
    const took = t === undefined ? 0 : this.clock() - t;   // a story's shots after a failure never began
    return this.say(`shot ${stem} ${ok ? 'ok' : 'FAIL'} ${durationText(took)} · ${this.done}/${this.total} shots · ${this.tail()}`);
  }

  doing() {
    const k = [...this.running.keys()];
    return k.length ? k[0] + (k.length > 1 ? ` +${k.length - 1}` : '') : this.phase;
  }

  /** One look: the heartbeat when nothing was printed for PROGRESS.everyS -> true if it printed. */
  beat() {
    if (!this.on || this.clock() - this.last < PROGRESS.everyS) return false;
    return this.say(`still running ${this.doing()} · ${this.tail()}`);
  }

  stop() {
    this.on = false;
    if (this.timer) clearInterval(this.timer);
    this.timer = null;
  }
}

const QUIET = Object.freeze({ piped: false, on: false, start() { return this; }, begin() {}, end() { return false; }, beat() { return false; }, stop() {}, set phase(_v) {} });

/** The capture's progress: a Progress on stderr when stderr is no terminal and --json is not given, else QUIET. */
function progressFor(a, stream = PROGRESS.stream || process.stderr) {
  return a.json || stream.isTTY ? QUIET : new Progress(stream);
}

/** Temp file, then replace - retried while another process still holds the target; the temp is ours to remove. */
function writeAtomic(file, data) {
  const tmp = `${file}.tmp${process.pid}`;
  fs.writeFileSync(tmp, data);
  for (let n = 1, wait = TUNE.delayMs; ; n++, wait *= 2) {
    try {
      TUNE.rename(tmp, file);
      return;
    } catch (e) {
      if (n >= TUNE.tries || !['EPERM', 'EACCES', 'EBUSY'].includes(e.code)) {
        try { fs.unlinkSync(tmp); } catch { /* already gone */ }
        throw e;
      }
      sleepMs(wait);
    }
  }
}

function readJson(file, what) {
  let text;
  try {
    text = fs.readFileSync(file, 'utf8');
  } catch (e) {
    throw new Refuse(`${what} ${shown(file)}: ${e.code || e.message}`);
  }
  if (text.charCodeAt(0) === 0xfeff) text = text.slice(1);
  try {
    return JSON.parse(text);
  } catch (e) {
    throw new Refuse(`${what} ${shown(file)}: ${e.message}`);
  }
}

function camel(k) { return k.replace(/-([a-z])/g, (_m, c) => c.toUpperCase()); }

/** §A.5's flag interface, strictly: an unknown option or a value flag with no value is refused, never guessed. */
function parseArgs(argv) {
  const a = { _: [], bases: [] };                // --base repeats: <url>, or <name>=<url>
  for (let i = 0; i < argv.length; i++) {
    const t = argv[i];
    if (t === '-h') { a.help = true; continue; }
    if (!t.startsWith('--')) { a._.push(t); continue; }
    const eq = t.indexOf('=');
    const k = eq > 0 ? t.slice(2, eq) : t.slice(2);
    if (BOOL_FLAGS.includes(k)) {
      if (eq > 0) throw new Refuse(`--${k} takes no value`);
      a[camel(k)] = true;
    } else if (VALUE_FLAGS.includes(k)) {
      const v = eq > 0 ? t.slice(eq + 1) : argv[++i];
      if (v === undefined || v === '' || (eq < 0 && v.startsWith('--'))) throw new Refuse(`--${k} needs a value`);
      a[camel(k)] = v;
      if (k === 'base') a.bases.push(v);
    } else {
      throw new Refuse(`unknown option --${k} (known: --${[...VALUE_FLAGS, ...BOOL_FLAGS].join(' --')})`);
    }
  }
  if (a._.length > 1) throw new Refuse(`one command at a time, got: ${a._.join(' ')}`);
  a.cmd = a._[0] || 'capture';
  if (!COMMANDS.includes(a.cmd)) throw new Refuse(`unknown command ${JSON.stringify(a.cmd)} (${COMMANDS.join(' | ')})`);
  return a;
}

// ------------------------------------------------------------------ the manifest, and the plan

function parseViewports(spec) {
  const out = [];
  const list = Array.isArray(spec) ? spec : String(spec).split(',');
  for (const raw of list.map((s) => String(s).trim()).filter(Boolean)) {
    const m = VP_RE.exec(raw);
    if (!m) throw new Refuse(`viewport ${JSON.stringify(raw)}: expected <w>x<h>`);
    out.push({ w: Number(m[1]), h: Number(m[2]), label: `${m[1]}x${m[2]}` });
  }
  if (!out.length) throw new Refuse('no viewport declared');
  return out;
}

function parseLangs(spec, where) {
  const list = Array.isArray(spec) ? spec : String(spec).split(',').map((s) => s.trim()).filter(Boolean);
  if (!list.length) throw new Refuse(`${where} names no language`);
  for (const l of list) {
    if (typeof l !== 'string' || !ID_RE.test(l)) throw new Refuse(`${where}: language ${JSON.stringify(l)} must match ${ID_RE}`);
  }
  if (new Set(list).size !== list.length) throw new Refuse(`${where}: a language named twice`);
  return list;
}

function knownKeys(where, obj, keys) {
  const bad = Object.keys(obj).filter((k) => !keys.includes(k) && !k.startsWith('_'));
  if (bad.length) {
    throw new Refuse(`${where}: unknown key ${bad.join(', ')} (known: ${keys.join(', ')}) - a misspelt key would be a value silently dropped`);
  }
}

function checkUrl(where, v) {
  let u = null;
  try { u = new URL(v); } catch { /* refused below */ }
  if (typeof v !== 'string' || !u || !['http:', 'https:'].includes(u.protocol)) {
    throw new Refuse(`${where} ${JSON.stringify(v)}: expected an http(s) URL`);
  }
  return u;
}

/** A command: a list of strings, or {"posix": [...], "nt": [...]} - the one for this box. */
function argvOf(spec, where) {
  const v = spec && typeof spec === 'object' && !Array.isArray(spec) ? spec[process.platform === 'win32' ? 'nt' : 'posix'] : spec;
  if (!Array.isArray(v) || !v.length || !v.every((x) => typeof x === 'string' && x)) {
    throw new Refuse(`${where}: a command is a non-empty list of strings, or {"posix": [...], "nt": [...]} (this box: ${process.platform === 'win32' ? 'nt' : 'posix'})`);
  }
  return v;
}

function checkActions(where, actions) {
  if (actions === undefined) return [];
  if (!Array.isArray(actions)) throw new Refuse(`${where}: actions must be a list`);
  for (const act of actions) {
    if (!act || typeof act !== 'object' || Array.isArray(act)) throw new Refuse(`${where}: an action is an object`);
    const keys = Object.keys(act);
    const bad = keys.filter((k) => !ACTIONS.includes(k));
    if (bad.length) throw new Refuse(`${where}: unknown action ${bad.join(', ')} (known: ${ACTIONS.join(', ')})`);
    if (keys.length !== 1) throw new Refuse(`${where}: one action per object, got ${keys.length}`);
    if ('fill' in act && !(Array.isArray(act.fill) && act.fill.length === 2)) throw new Refuse(`${where}: fill takes [selector, text]`);
    if ('shot' in act) {
      const sh = act.shot;
      if (!sh || typeof sh !== 'object' || Array.isArray(sh) || !ID_RE.test(String(sh.id || ''))) {
        throw new Refuse(`${where}: shot takes an object with an "id" matching ${ID_RE} (it joins the stem)`);
      }
      knownKeys(`${where}: shot`, sh, SHOT_KEYS);
      if (sh.caption !== undefined && typeof sh.caption !== 'string') throw new Refuse(`${where}: shot caption is a text`);
      if (sh.frame !== undefined && !['page', 'viewport'].includes(sh.frame)) throw new Refuse(`${where}: shot frame is "page" (the default) or "viewport"`);
    }
  }
  return actions;
}

function loadManifest(file) {
  const raw = readJson(file, 'routes');
  const doc = Array.isArray(raw) ? { routes: raw } : raw;
  const where = `routes ${shown(file)}`;
  if (!doc || typeof doc !== 'object' || !Array.isArray(doc.routes)) {
    throw new Refuse(`${where}: expected a list of routes, or an object carrying "routes"`);
  }
  knownKeys(where, doc, TOP_KEYS);
  for (const k of ['locale', 'timezone', 'lang_key', 'playwright']) {
    if (doc[k] !== undefined && (typeof doc[k] !== 'string' || !doc[k].trim())) throw new Refuse(`${where}: "${k}" is a non-empty string`);
  }
  if (doc.base !== undefined) checkUrl(`${where}: "base"`, doc.base);
  if (doc.langs !== undefined) {
    parseLangs(doc.langs, `${where}: "langs"`);
    if (!doc.lang_key) throw new Refuse(`${where}: "langs" are declared but no "lang_key" names the localStorage key to set them with`);
  }
  if (doc.boot !== undefined) {
    const b = doc.boot;
    if (!b || typeof b !== 'object' || Array.isArray(b)) throw new Refuse(`${where}: "boot" is an object {base, start, stop}`);
    knownKeys(`${where}: "boot"`, b, BOOT_KEYS);
    checkUrl(`${where}: "boot.base"`, b.base);
    argvOf(b.start, `${where}: "boot.start"`);
    argvOf(b.stop, `${where}: "boot.stop"`);
    if (b.deadline_s !== undefined && !(typeof b.deadline_s === 'number' && b.deadline_s > 0)) {
      throw new Refuse(`${where}: "boot.deadline_s" is a number of seconds`);
    }
  }
  const seen = new Set();
  for (const r of doc.routes) {
    if (!r || typeof r !== 'object' || Array.isArray(r)) throw new Refuse(`${where}: a route is an object`);
    if (!ID_RE.test(String(r.id || ''))) throw new Refuse(`route id ${JSON.stringify(r.id)}: ${ID_RE} (the PNG stem is cut on "__")`);
    if (seen.has(r.id)) throw new Refuse(`two routes share the id ${JSON.stringify(r.id)}`);
    seen.add(r.id);
    knownKeys(`route ${r.id}`, r, ROUTE_KEYS);
    if (typeof r.path !== 'string' || !r.path.startsWith('/')) throw new Refuse(`route ${r.id}: path must be a string starting with "/"`);
    if (r.ready !== undefined && typeof r.ready !== 'string') throw new Refuse(`route ${r.id}: ready is a selector`);
    if (r.base !== undefined && !ID_RE.test(String(r.base))) throw new Refuse(`route ${r.id}: base names a --base <name>=<url> and matches ${ID_RE}`);
    if (r.caption !== undefined && typeof r.caption !== 'string') throw new Refuse(`route ${r.id}: caption is a text`);
    checkActions(`route ${r.id}`, r.actions);
    if (r.viewports !== undefined) parseViewports(r.viewports);
    if (r.states !== undefined) {
      if (!Array.isArray(r.states) || !r.states.length) throw new Refuse(`route ${r.id}: states is a non-empty list`);
      const sseen = new Set();
      for (const s of r.states) {
        if (!s || typeof s !== 'object' || Array.isArray(s)) throw new Refuse(`route ${r.id}: a state is an object`);
        if (!ID_RE.test(String(s.id || ''))) throw new Refuse(`route ${r.id}: state id ${JSON.stringify(s.id)} must match ${ID_RE}`);
        if (sseen.has(s.id)) throw new Refuse(`route ${r.id}: two states share the id ${JSON.stringify(s.id)}`);
        sseen.add(s.id);
        knownKeys(`route ${r.id} state ${s.id}`, s, STATE_KEYS);
        if (s.ready !== undefined && typeof s.ready !== 'string') throw new Refuse(`route ${r.id} state ${s.id}: ready is a selector`);
        if (s.caption !== undefined && typeof s.caption !== 'string') throw new Refuse(`route ${r.id} state ${s.id}: caption is a text`);
        checkActions(`route ${r.id} state ${s.id}`, s.actions);
      }
    }
  }
  if (doc.viewports !== undefined) parseViewports(doc.viewports);
  return doc;
}

/** `--only <route>[/<state>],...` -> the names kept, or null for all; every name must be declared. */
function onlyCells(doc, raw) {
  if (raw === undefined || raw === null) return null;
  const known = new Set();
  for (const r of doc.routes) {
    known.add(r.id);
    for (const s of r.states || []) known.add(`${r.id}/${s.id}`);
  }
  const picked = new Set();
  for (const tok of String(raw).split(',').map((s) => s.trim())) {
    if (!tok || !known.has(tok)) throw new Refuse(`--only ${JSON.stringify(tok)}: no such route or route/state in the manifest - nothing captured`);
    picked.add(tok);
  }
  return picked;
}

/** The languages to capture: --langs, else the manifest's; [''] when none (a stem with no language). */
function pickLangs(doc, flag) {
  const where = flag !== undefined ? '--langs' : '"langs"';
  const spec = flag !== undefined ? flag : doc.langs;
  if (spec === undefined) return [''];
  const langs = parseLangs(spec, where);
  if (!doc.lang_key) throw new Refuse(`${where}: languages are declared but the manifest names no "lang_key" to set them with`);
  return langs;
}

function langScript(key, lang) {
  return `try { localStorage.setItem(${JSON.stringify(key)}, ${JSON.stringify(lang)}); } catch (e) {}`;
}

/** `{w}` is the viewport's width, in a path and in the text of an action: each viewport walks its own story. */
function subW(v, w) {
  if (typeof v === 'string') return v.split('{w}').join(String(w));
  if (Array.isArray(v)) return v.map((x) => subW(x, w));
  if (v && typeof v === 'object') return Object.fromEntries(Object.entries(v).map(([k, x]) => [k, subW(x, w)]));
  return v;
}

/** route x state x language x viewport, in manifest order - one shot per PNG. A story (one such cell) with `shot`
 *  actions has one shot at each, named `<state>-<id>` in the stem and the caption's state, and none at its end. */
function plan(doc, viewports, langs = [''], only = null) {
  const shots = [];
  for (const r of doc.routes) {
    const vps = r.viewports ? parseViewports(r.viewports) : viewports;
    const states = r.states && r.states.length ? r.states : [{ id: '' }];
    for (const s of states) {
      if (only && !only.has(r.id) && !only.has(`${r.id}/${s.id}`)) continue;
      for (const lang of langs) {
        for (const vp of vps) {
          const actions = subW([...(r.actions || []), ...(s.actions || [])], vp.w);
          const marks = actions.filter((x) => 'shot' in x).map((x) => x.shot);
          for (const mark of marks.length ? marks : [null]) {
            const part = [s.id, mark && mark.id].filter(Boolean).join('-');
            const stem = [r.id, part, lang, vp.label].filter(Boolean).join('__');
            shots.push({
              route: r.id, path: subW(r.path, vp.w), state: part, lang, vp, stem, file: `${stem}.png`, base: r.base ?? null,
              story: [r.id, s.id, lang, vp.label].join(' '), frame: (mark && mark.frame) || null,
              ready: s.ready || r.ready || 'body', actions,
              caption: (mark && mark.caption) || s.caption || r.caption || '',
            });
          }
        }
      }
    }
  }
  if (!shots.length) throw new Refuse('the manifest declares no route');
  const names = shots.map((x) => x.stem);
  const twice = [...new Set(names.filter((n, i) => names.indexOf(n) !== i))].sort();
  if (twice.length) throw new Refuse(`two captures share a stem: ${twice.slice(0, 3).join(', ')}`);
  return shots;
}

/** One captions.json entry, as review_page.py reads it; the TV adds `flag` and `note`. */
function captionOf(shot, m) {
  return {
    id: shot.stem, file: shot.file, route: shot.route, path: shot.path,
    state: [shot.state, shot.lang].filter(Boolean).join(' · '), lang: shot.lang, viewport: shot.vp.label,
    overflow: !!(m.document || m.px > 0), overflow_doc: !!m.document, overflow_px: m.px, overflow_at: m.at,
    caption: shot.caption,
  };
}

function tally(shots, caps, fails, failOnOverflow) {
  const over = caps.filter((c) => c.overflow).length;
  const counts = { declared: shots.length, captured: caps.length, failed: fails.length, overflow: over };
  let reason = null;
  if (!shots.length) reason = 'no route declared';
  else if (!caps.length) reason = 'zero captures';
  else if (caps.length < shots.length) reason = `${shots.length - caps.length} of ${shots.length} shot(s) not captured`;
  else if (failOnOverflow && over) reason = `${over} capture(s) overflow at their viewport`;
  return { counts, reason };
}

// ------------------------------------------------------------------ what the page is asked (run in the page)
// Both stand alone - no reference outside their own text - because the page gets them as source.

function measureOverflow(win, doc) {
  const vw = win.innerWidth;
  const de = doc.documentElement;
  const body = doc.body;
  const docW = Math.max(de ? de.scrollWidth : 0, body ? body.scrollWidth : 0);
  const hidden = (el) => {
    for (let n = el; n && n.nodeType === 1; n = n.parentElement) {
      if (n.getAttribute('aria-hidden') === 'true' || n.hasAttribute('inert')) return true;
    }
    return win.getComputedStyle(el).visibility === 'hidden';
  };
  const insideSidewaysScroller = (el) => {
    for (let n = el.parentElement; n && n !== body && n !== de; n = n.parentElement) {
      const ox = win.getComputedStyle(n).overflowX;
      if ((ox === 'auto' || ox === 'scroll') && n.scrollWidth > n.clientWidth) return true;
    }
    return false;
  };
  let px = 0;
  let at = '';
  for (const el of body ? body.querySelectorAll('*') : []) {
    const r = el.getBoundingClientRect();
    if (!(r.width > 0 && r.height > 0)) continue;
    const past = r.right - vw;
    if (past <= 1 || past <= px || hidden(el) || insideSidewaysScroller(el)) continue;
    px = past;
    const cls = typeof el.className === 'string' ? el.className.trim().split(/\s+/).filter(Boolean).slice(0, 2) : [];
    at = el.tagName.toLowerCase() + (el.id ? `#${el.id}` : '') + cls.map((c) => `.${c}`).join('');
  }
  return { document: docW > vw, px: Math.round(px), at };
}

function aliveProbe(win, doc) {
  const b = doc.body;
  return !!b && b.childElementCount > 0
    && ((b.innerText || '').trim().length > 0 || !!b.querySelector('img,svg,canvas,input,button,video'));
}

const OVERFLOW_JS = `(${measureOverflow})(window, document)`;
const ALIVE_JS = `(${aliveProbe})(window, document)`;

// ------------------------------------------------------------------ the browser, never installed

function loadPlaywright(dir) {
  const req = createRequire(pathToFileURL(path.join(dir, 'package.json')));
  for (const name of PW_PACKAGES) {
    try {
      const pw = req(name);
      if (pw && pw.chromium) return { pw, from: dir, name };
    } catch { /* the next name */ }
  }
  return { pw: null, from: dir, name: null };
}

function browserCandidates(a, pw) {
  const out = [];
  const push = (exe, label) => { if (exe && fs.existsSync(exe)) out.push({ executablePath: exe, label }); };
  push(a.browser, `--browser ${a.browser}`);
  push(process.env.PB_CAPTURE_BROWSER, 'PB_CAPTURE_BROWSER');
  if (a.channel) out.push({ channel: a.channel, label: `--channel ${a.channel}` });
  try { push(pw.chromium.executablePath(), 'playwright pinned chromium'); } catch { /* not downloaded */ }
  const home = os.homedir();
  const cache = process.env.PLAYWRIGHT_BROWSERS_PATH || (process.platform === 'win32'
    ? path.join(home, 'AppData', 'Local', 'ms-playwright')
    : process.platform === 'darwin' ? path.join(home, 'Library', 'Caches', 'ms-playwright')
      : path.join(home, '.cache', 'ms-playwright'));
  let dirs = [];
  try { dirs = fs.readdirSync(cache).filter((d) => d.startsWith('chromium')); } catch { /* no cache */ }
  const rev = (d) => Number((/-(\d+)$/.exec(d) || [0, 0])[1]);
  for (const d of dirs.sort((x, y) => rev(y) - rev(x))) {
    for (const rel of ['chrome-linux64/chrome', 'chrome-linux/chrome', 'chrome-win/chrome.exe',
      'chrome-headless-shell-linux64/chrome-headless-shell', 'chrome-linux/headless_shell',
      'chrome-mac/Chromium.app/Contents/MacOS/Chromium']) {
      push(path.join(cache, d, rel), `ms-playwright/${d}`);
    }
  }
  if (!a.channel) for (const ch of ['chrome', 'chromium', 'msedge']) out.push({ channel: ch, label: `channel ${ch}` });
  return out;
}

async function openBrowser(a, pw) {
  const tried = [];
  for (const c of browserCandidates(a, pw)) {
    try {
      const browser = await pw.chromium.launch({ headless: true, ...(c.channel ? { channel: c.channel } : { executablePath: c.executablePath }) });
      return { browser, how: c.label };
    } catch (e) { tried.push(`${c.label}: ${String(e.message || e).split('\n')[0]}`); }
  }
  throw new Refuse(`${NO_BROWSER} (tried ${tried.length}: ${tried.slice(0, 3).join(' | ')})`);
}

// ------------------------------------------------------------------ the stack: someone else's, or this run's

/** Does anything accept a connection at the URL's host and port? A probe only - nothing is sent. */
function answering(base, ms = 1000) {
  const u = new URL(base);
  const port = Number(u.port) || (u.protocol === 'https:' ? 443 : 80);
  const host = u.hostname.replace(/^\[(.*)\]$/, '$1');
  return new Promise((ok) => {
    const s = net.connect({ host, port, autoSelectFamily: true });
    const done = (v) => { s.destroy(); ok(v); };
    s.setTimeout(ms, () => done(false));
    s.once('connect', () => done(true));
    s.once('error', () => done(false));
  });
}

/** The --base values as a Map {name -> url}: `<url>` is the default (key null), `<name>=<url>` a named one a route picks
 *  with its "base". A second default, a name twice, a name off the id rule or a value that is no URL is refused. */
function resolveBases(raws) {
  const out = new Map();
  for (const raw of raws) {
    const at = raw.indexOf('=');
    let name = at < 0 ? null : raw.slice(0, at);
    let url = at < 0 || name.includes('://') ? raw : raw.slice(at + 1);
    if (name !== null && name.includes('://')) name = null;
    else if (name !== null && !ID_RE.test(name)) throw new Refuse(`--base ${JSON.stringify(raw)}: a name matches ${ID_RE}`);
    if (out.has(name)) throw new Refuse(`--base: ${name === null ? 'a second unnamed one - name it <name>=<url>' : `the name ${name} twice`}`);
    checkUrl(name === null ? '--base' : `--base ${name}`, url);
    out.set(name, url);
  }
  return out;
}

/** Wait until the base answers (want = true) or goes quiet (false); false when the time runs out first. */
async function settle(base, want, ms) {
  const end = Date.now() + ms;
  for (;;) {
    if ((await answering(base, Math.min(1000, ms))) === want) return true;
    if (Date.now() >= end) return false;
    await new Promise((ok) => setTimeout(ok, TUNE.pollMs));
  }
}

function runCmd(argv, env, ms) {
  return new Promise((done) => {
    let out = '';
    let kid;
    let settled = false;
    const finish = (r) => { if (!settled) { settled = true; done(r); } };
    try {
      kid = spawn(argv[0], argv.slice(1), { cwd: ROOT, env, stdio: ['ignore', 'pipe', 'pipe'], windowsHide: true });
    } catch (e) {
      finish({ status: null, why: `could not start (${e.code || e.message})`, tail: '' });
      return;
    }
    const keep = (b) => { out = (out + b).slice(-2000); };
    kid.stdout.on('data', keep);
    kid.stderr.on('data', keep);
    const timer = setTimeout(() => kid.kill(), ms);
    kid.on('error', (e) => { clearTimeout(timer); finish({ status: null, why: `could not start (${e.code || e.message})`, tail: '' }); });
    // `exit`, not `close`: a launcher's detached children may hold its pipes open for as long as they run
    kid.on('exit', (code, sig) => {
      clearTimeout(timer);
      kid.stdout.destroy();
      kid.stderr.destroy();
      finish({ status: code, why: code === null ? `was stopped (${sig}) after ${ms / 1000} s` : `exited ${code}`,
        tail: out.trim().split('\n').slice(-3).join(' | ') });
    });
  });
}

/** --boot-seed: start the manifest's stack, run fn against it, stop it in every case, prove it quiet. */
async function ownedStack(boot, task, fn, prog = QUIET) {
  const env = { ...process.env, PB_TASK: task };
  const ms = (boot.deadline_s || DEFAULTS.deadlineS) * 1000;
  const start = argvOf(boot.start, '"boot.start"');
  const stop = argvOf(boot.stop, '"boot.stop"');
  const fails = [];
  let crash = null;
  try {
    prog.phase = 'the stack\'s start';
    const s = await runCmd(start, env, ms);
    if (s.status !== 0) fails.push(`--boot-seed: the start command ${s.why} - nothing captured${s.tail ? `: ${s.tail}` : ''}`);
    else if (!(await settle(boot.base, true, ms))) fails.push(`--boot-seed: ${boot.base} never answered after the start command (${ms / 1000} s)`);
    else await fn();
  } catch (e) { crash = e; }
  prog.phase = 'the stack\'s stop';
  const t = await runCmd(stop, env, ms);        // every case: a start that failed may have left half a stack
  if (t.status !== 0) fails.push(`--boot-seed: the stop command ${t.why}${t.tail ? `: ${t.tail}` : ''}`);
  if (!(await settle(boot.base, false, TUNE.graceMs))) fails.push(`a stack this run started still answers after the stop command: ${boot.base}`);
  const notes = [`stack: started and stopped by this run (start: ${start.join(' ')} · stop: ${stop.join(' ')})`];
  if (crash instanceof Refuse) throw new Refuse([crash.message, ...fails].join(' · '));
  if (crash) throw crash;
  return { fails, notes };
}

// ------------------------------------------------------------------ the capture

/**
 * The requests in flight on a page, counted from its `request` / `requestfinished` / `requestfailed` events;
 * armed before the navigation, so a request made on the way to `load` is counted. The counter is clamped at 0:
 * an answer to a request seen before the watch began cannot take it below and hide a later one.
 */
function watchNetwork(page) {
  let inflight = 0;
  let last = Date.now();
  const on = () => { inflight += 1; last = Date.now(); };
  const off = () => { inflight = Math.max(0, inflight - 1); last = Date.now(); };
  page.on('request', on);
  page.on('requestfinished', off);
  page.on('requestfailed', off);
  return {
    /** true once no request has been in flight for quietMs; false when timeout runs out first. */
    async settled(quietMs, timeout) {
      const end = Date.now() + timeout;
      for (;;) {
        const idle = inflight === 0 ? Date.now() - last : 0;
        if (inflight === 0 && idle >= quietMs) return true;
        const left = end - Date.now();
        if (left <= 0) return false;
        await new Promise((ok) => setTimeout(ok, Math.max(1, Math.min(left, inflight === 0 ? quietMs - idle : 10))));
      }
    },
    stop() {
      page.off('request', on);
      page.off('requestfinished', off);
      page.off('requestfailed', off);
    },
  };
}

/** The full-page PNG (the viewport's, for a shot that asks); `Unable to capture screenshot` alone is taken again,
 *  once, on the same page, noted and counted. */
async function screenshot(page, stem, notes, retried, full = true) {
  const take = () => page.screenshot({ fullPage: full, animations: 'disabled' });
  try {
    return await take();
  } catch (e) {
    if (!NO_FRAME.test(String(e.message || e))) throw e;
    retried.push(stem);
    notes.push(`${stem}: the browser could not capture the screenshot (Unable to capture screenshot) - taken again once`);
    return take();
  }
}

/** One capture of the page as it stands: freeze, the blank test, overflow, the PNG (the viewport's alone for
 *  `"frame": "viewport"`, a modal being fixed to it), its caption. */
async function snap(page, shot, outDir, r) {
  await page.addStyleTag({ content: FREEZE });
  if (!(await page.evaluate(ALIVE_JS))) throw new Error('the page rendered BLANK (ready matched, nothing drawn)');
  const m = await page.evaluate(OVERFLOW_JS);
  writeAtomic(path.join(outDir, shot.file), await screenshot(page, shot.stem, r.notes, r.retried, shot.frame !== 'viewport'));
  r.caps.push(captionOf(shot, m));
}

/** One story - the shots of a route x state x language x viewport - in one page: navigate, settle, the ready selector,
 *  then its actions in order, a `shot` snapping where the page stands and the story's one shot with none at its end.
 *  A failure is a line in r.fails naming the first shot not taken, never a half-written PNG. */
async function shoot(ctx, story, base, outDir, timeout, r, prog = QUIET) {
  const first = story[0];
  const left = [...story];
  prog.begin(first.stem);
  const page = await ctx.newPage();
  const net = watchNetwork(page);
  try {
    const url = new URL(first.path, base).toString();
    const resp = await page.goto(url, { waitUntil: 'load', timeout });
    if (resp && resp.status() >= 400) throw new Error(`HTTP ${resp.status()} at ${url}`);
    if (!(await net.settled(TUNE.quietMs, timeout))) r.notes.push(`${first.stem}: the network never went quiet - captured after load`);
    await page.waitForSelector(first.ready, { timeout: Math.min(timeout, READY_MS), state: 'attached' });
    for (const act of first.actions) {
      if ('shot' in act) {
        await snap(page, left[0], outDir, r);
        prog.end(left.shift().stem, true);
        if (left.length) prog.begin(left[0].stem);
      }
      else if ('click' in act) await page.click(act.click, { timeout });
      else if ('fill' in act) await page.fill(act.fill[0], act.fill[1], { timeout });
      else if ('press' in act) await page.press(Array.isArray(act.press) ? act.press[0] : 'body', Array.isArray(act.press) ? act.press[1] : act.press, { timeout });
      else if ('wait' in act) await page.waitForSelector(act.wait, { timeout });
      else if ('waitMs' in act) await page.waitForTimeout(act.waitMs);
    }
    if (left.length) { await snap(page, left[0], outDir, r); prog.end(left.shift().stem, true); }
  } catch (e) {
    r.fails.push(`${(left[0] || first).stem} at ${first.path}: ${String(e.message || e).split('\n')[0]}`);
    for (const s of left) prog.end(s.stem, false);
  } finally {
    net.stop();
    await page.close().catch(() => {});
  }
}

async function capture(a, doc, shots, outDir, bases, browser, log = () => {}, prog = QUIET) {
  fs.mkdirSync(outDir, { recursive: true });
  const caps = [];
  const fails = [];
  const notes = [];
  const retried = [];
  const stories = new Map();                     // a story's shots, in plan order
  for (const s of shots) {
    if (!stories.has(s.story)) stories.set(s.story, []);
    stories.get(s.story).push(s);
  }
  const groups = new Map();                      // one context per viewport x language
  for (const st of stories.values()) {
    const k = `${st[0].vp.label} ${st[0].lang}`;
    if (!groups.has(k)) groups.set(k, []);
    groups.get(k).push(st);
  }
  // Up to `lanes` groups at once, each in its own context, its shots in order; every group keeps its own
  // lists, joined in the groups' order afterwards, so the failures and notes read the same at any number of lanes.
  const list = [...groups.values()];
  const mine = list.map(() => ({ caps: [], fails: [], notes: [], retried: [] }));
  let next = 0;
  const lane = async () => {
    while (next < list.length) {
      const at = next++;
      const group = list[at];
      const { vp, lang } = group[0][0];
      const r = mine[at];
      const ctx = await browser.newContext({
        viewport: { width: vp.w, height: vp.h }, deviceScaleFactor: 1, reducedMotion: 'reduce',
        locale: doc.locale || DEFAULTS.locale, timezoneId: doc.timezone || DEFAULTS.timezone,
      });
      try {
        if (lang) await ctx.addInitScript(langScript(doc.lang_key, lang));
        for (const story of group) {
          await shoot(ctx, story, bases.get(story[0].base), outDir, a.timeoutMs, r, prog);
          if (!prog.piped) for (const shot of story) log(`  ${r.caps.some((c) => c.id === shot.stem) ? 'ok  ' : 'FAIL'} ${shot.stem}`);
        }
      } finally { await ctx.close().catch(() => {}); }
    }
  };
  await Promise.all(Array.from({ length: Math.min(a.lanes || 1, list.length) }, lane));
  for (const r of mine) {
    caps.push(...r.caps);
    fails.push(...r.fails);
    notes.push(...r.notes);
    retried.push(...r.retried);
  }
  const order = new Map(shots.map((s, i) => [s.stem, i]));
  caps.sort((x, y) => order.get(x.id) - order.get(y.id));
  writeAtomic(path.join(outDir, 'captions.json'), `${JSON.stringify(caps, null, 1)}\n`);
  const named = new Set(caps.map((c) => c.file));
  const stale = fs.readdirSync(outDir).filter((f) => /\.png$/i.test(f) && !named.has(f));
  if (stale.length) {
    notes.push(`${stale.length} PNG(s) in ${outDir} are not this run's and were left untouched (review_page.py refuses an image no entry names - use a fresh --out): ${stale.slice(0, 5).join(', ')}`);
  }
  return { caps, fails, notes, retried };
}

/** The capture command, up to its verdict: {counts, reason, fails, notes}; a refusal throws, having written nothing. */
async function runCapture(a, log = () => {}, prog = QUIET) {
  const doc = loadManifest(a.routes ? path.resolve(a.routes) : path.join(HERE, 'routes.json'));
  if (a.bootSeed && a.bases.length) throw new Refuse('--base and --boot-seed name two different stacks - pass one (--boot-seed starts and stops its own)');
  if (!a.out) throw new Refuse('--out <dir> is required');
  const task = a.task || process.env.PB_TASK || '';
  if (a.bootSeed && !doc.boot) throw new Refuse('--boot-seed: the manifest declares no "boot" {base, start, stop}');
  if (a.bootSeed && !task) throw new Refuse('--boot-seed needs --task <ID> (or $PB_TASK): the launcher keys its logs by task');
  const bases = resolveBases(a.bases);
  if (a.bootSeed) { bases.clear(); bases.set(null, doc.boot.base); }
  else if (!bases.has(null) && doc.base) bases.set(null, doc.base);
  const timeoutMs = a.timeoutMs === undefined ? DEFAULTS.timeoutMs : Number(a.timeoutMs);
  if (!(Number.isInteger(timeoutMs) && timeoutMs > 0)) throw new Refuse(`--timeout-ms ${JSON.stringify(a.timeoutMs)}: a whole number of milliseconds`);
  const lanesRaw = String(a.lanes === undefined ? 1 : a.lanes);
  const lanes = Number(lanesRaw);
  if (!(/^\d+$/.test(lanesRaw) && lanes >= 1 && lanes <= 8)) throw new Refuse(`--lanes ${JSON.stringify(a.lanes)}: a whole number from 1 to 8`);
  const viewports = parseViewports(a.viewports || doc.viewports || DEFAULTS.viewports);
  const shots = plan(doc, viewports, pickLangs(doc, a.langs), onlyCells(doc, a.only));
  const key = (n) => (n === null ? 'None' : n);   // the order the Python driver reads them in
  const used = [...new Set(shots.map((x) => x.base))].sort((x, y) => (key(x) < key(y) ? -1 : key(x) > key(y) ? 1 : 0));
  if (used.includes(null) && !bases.has(null)) throw new Refuse('--base <url> is required (or a "base" in the manifest, or --boot-seed)');
  if (a.bootSeed && !(used.length === 1 && used[0] === null)) {
    throw new Refuse(`--boot-seed starts one stack: a route names the base ${used.filter((n) => n !== null).join(', ')}`);
  }
  const lost = used.filter((n) => !bases.has(n));
  if (lost.length) throw new Refuse(`a route names the base ${lost.join(', ')} and no --base <name>=<url> gives it`);
  for (const n of used) {
    const up = await answering(bases.get(n));
    if (a.bootSeed && up) throw new Refuse(`--boot-seed: ${NOT_RUN} - ${bases.get(n)} already answers; not reused, not stopped, nothing started`);
    if (!a.bootSeed && !up) throw new Refuse(`--base ${bases.get(n)}: not answering - nothing started, nothing written`);
  }
  const { pw, from } = loadPlaywright(a.playwright ? path.resolve(a.playwright) : path.resolve(ROOT, doc.playwright || '.'));
  if (!pw) throw new Refuse(`Playwright is not on disk (${PW_PACKAGES.join(', ')}, resolved from ${shown(from)}) - the install is the lead's`);
  log(`capture ${shots.length} shot(s) at ${[...bases.values()].join(' ')}${task ? ` · ${task}` : ''}`);
  prog.start(shots.length, lanes);
  prog.phase = 'the browser\'s launch';
  const { browser, how } = await openBrowser(a, pw);
  const notes = [`browser: ${how}`];
  const fails = [];
  let caps = [];
  let retried = 0;
  const run = async () => {
    prog.phase = 'capture';
    const r = await capture({ ...a, timeoutMs, lanes }, doc, shots, path.resolve(a.out), bases, browser, log, prog);
    caps = r.caps;
    retried = r.retried.length;
    fails.push(...r.fails);
    notes.push(...r.notes);
  };
  try {
    if (a.bootSeed) {
      const s = await ownedStack(doc.boot, task, run, prog);
      fails.push(...s.fails);
      notes.push(...s.notes);
    } else {
      await run();
    }
  } finally {
    await browser.close().catch(() => {});
  }
  const { counts, reason } = tally(shots, caps, fails, a.failOnOverflow);
  return { counts: { ...counts, retried }, reason, fails, notes };   // `retried` last: the four counts before it read as before
}

function cmdBrowsers(a) {
  const file = a.routes ? path.resolve(a.routes) : path.join(HERE, 'routes.json');
  const doc = a.routes || fs.existsSync(file) ? loadManifest(file) : {};
  const { pw, from } = loadPlaywright(a.playwright ? path.resolve(a.playwright) : path.resolve(ROOT, doc.playwright || '.'));
  const candidates = pw ? browserCandidates(a, pw) : [];
  const notes = [`playwright: ${pw ? 'found' : 'none'}, resolved from ${from}`,
    ...candidates.map((c) => c.label + (c.executablePath ? ` -> ${c.executablePath}` : ' (probed by launching)'))];
  return verdict(a, 'browsers', { playwright: pw ? 1 : 0, candidates: candidates.length }, [], notes, pw && candidates.length ? null : NO_BROWSER);
}

// ------------------------------------------------------------------ selftest, red-armed
// Offline by default: node builtins, and a synthetic Playwright written into the selftest's own temp
// folder, so every path of this file's own code runs - the manifest, the plan, the flags, the capture
// loop, the owned stack, the overflow probe, the captions - with no browser. `--live` runs the same
// fixtures in a real browser, through the project's Playwright (--playwright <dir>, else the root).

const PAGES = {
  '/ok': '<!doctype html><title>ok</title><body><div id="app"><h1>Hello</h1>'
    + '<button id="more" onclick="document.getElementById(\'panel\').hidden=false">more</button>'
    + '<p id="panel" hidden>open - a much longer text, so that the capture changes</p><p id="lang"></p></div>'
    + '<script>try { document.getElementById("lang").textContent = "language: " + (localStorage.getItem("pb.lang") || "none") } catch (e) {}</script></body>',
  '/wide': '<!doctype html><title>wide</title><body style="margin:0"><div id="app" style="width:900px">wide</div></body>',
  '/clipped': '<!doctype html><title>clipped</title><body style="margin:0"><div id="app" style="width:100vw;height:100vh;overflow:hidden">'
    + '<p id="long" style="white-space:nowrap;width:2000px;margin:0">a line that runs far past its column, clipped by it</p></div></body>',
  '/stacked': '<!doctype html><title>stacked</title><body style="margin:0"><div id="app" style="width:100vw;overflow:hidden">'
    + '<div id="behind" aria-hidden="true" style="width:3000px"><span>a screen stacked behind the one shown</span></div>'
    + '<div id="row" style="width:100vw;overflow-x:auto"><div id="cards" style="width:2400px">cards that scroll sideways</div></div>'
    + '<p id="front">the screen shown</p></div></body>',
  '/blank': '<!doctype html><title>blank</title><body></body>',
  '/u/1280': '<!doctype html><title>u</title><body><div id="app"><input id="name-1280"></div></body>',
  '/u/390': '<!doctype html><title>u</title><body><div id="app"><input id="name-390"></div></body>',
};

/** The synthetic Playwright's view of the same pages: the nodes present, and the boxes the probe measures. */
const FAKE_PAGES = {
  '/ok': { ids: ['app', 'more', 'lang'], reveals: { '#more': ['panel'] }, text: 'Hello', docW: 'vw', els: [{ id: 'app', width: 'vw', height: 300 }] },
  '/wide': { ids: ['app'], text: 'wide', docW: 'content', els: [{ id: 'app', width: 900 }] },
  '/clipped': { ids: ['app', 'long'], text: 'a line', docW: 'vw',
    els: [{ id: 'app', width: 'vw', height: 800, overflowX: 'hidden' }, { id: 'long', tag: 'p', parent: 0, width: 2000 }] },
  '/stacked': { ids: ['app', 'behind', 'row', 'cards', 'front'], text: 'the screen shown', docW: 'vw', els: [
    { id: 'app', width: 'vw', height: 400, overflowX: 'hidden' },
    { id: 'behind', parent: 0, width: 3000, aria: true },
    { tag: 'span', parent: 1, width: 3000 },
    { id: 'row', parent: 0, width: 'vw', height: 40, overflowX: 'auto', scrollWidth: 2400 },
    { id: 'cards', parent: 3, width: 2400, height: 40 },
    { id: 'front', tag: 'p', parent: 0, width: 'vw' }] },
  '/blank': { ids: [], blank: true, docW: 'vw', els: [] },
  '/u/1280': { ids: ['app', 'name-1280'], text: 'user', docW: 'vw', els: [{ id: 'app', width: 'vw', height: 300 }] },
  '/u/390': { ids: ['app', 'name-390'], text: 'user', docW: 'vw', els: [{ id: 'app', width: 'vw', height: 300 }] },
};
const FAKE_404 = { ids: ['app'], text: '404 - nothing here', docW: 'vw', els: [{ id: 'app', width: 'vw' }] };

/** A window and a document with just what the two probes read. Stands alone: the synthetic Playwright carries its text. */
function fakeDom(spec, vw) {
  const px = (v) => (v === 'vw' ? vw : v);
  const body = { nodeType: 1, tagName: 'BODY', id: '', className: '', parentElement: null, attrs: {}, style: {},
    childElementCount: spec.blank ? 0 : Math.max(1, (spec.els || []).length), innerText: spec.text || '' };
  const els = (spec.els || []).map((e) => {
    const w = px(e.width);
    return {
      nodeType: 1, tagName: (e.tag || 'div').toUpperCase(), id: e.id || '', className: e.cls || '', parentElement: null,
      attrs: Object.assign({}, e.aria ? { 'aria-hidden': 'true' } : {}, e.inert ? { inert: '' } : {}),
      style: { visibility: e.visibility || 'visible', overflowX: e.overflowX || 'visible' },
      scrollWidth: px(e.scrollWidth === undefined ? e.width : e.scrollWidth), clientWidth: w,
      rect: { left: e.left || 0, right: (e.left || 0) + w, width: w, height: e.height === undefined ? 20 : e.height },
    };
  });
  (spec.els || []).forEach((e, i) => { els[i].parentElement = e.parent === undefined ? body : els[e.parent]; });
  for (const n of [body, ...els]) {
    n.getAttribute = (k) => (k in n.attrs ? n.attrs[k] : null);
    n.hasAttribute = (k) => k in n.attrs;
    n.getBoundingClientRect = () => n.rect || { left: 0, right: vw, width: vw, height: 0 };
  }
  body.querySelectorAll = () => els;
  body.querySelector = () => (spec.media ? {} : null);
  const width = spec.docW === 'content' ? Math.max(vw, ...els.map((n) => n.rect.right)) : vw;
  body.scrollWidth = width;
  const win = { innerWidth: vw, getComputedStyle: (n) => ({ visibility: 'visible', overflowX: 'visible', ...n.style }) };
  return { win, doc: { documentElement: { scrollWidth: width }, body } };
}

/** The synthetic Playwright (CommonJS, written as node_modules/playwright): real HTTP to the fixture, a fake page. */
function stubModule(module, require, dir, fakeDom) {
  const http = require('http');
  const fs = require('fs');
  const path = require('path');
  const FIX = JSON.parse(fs.readFileSync(path.join(dir, 'fixture.json'), 'utf8'));
  const PNG = Buffer.from('89504e470d0a1a0a', 'hex');
  const pause = (ms) => new Promise((ok) => setTimeout(ok, ms));
  const get = (url) => new Promise((ok, no) => {
    const q = http.get(url, (res) => { res.resume(); res.on('end', () => ok(res)); });
    q.on('error', (e) => no(new Error(`page.goto: net::ERR_CONNECTION_REFUSED at ${url} (${e.code})`)));
  });
  // ?pb_shot=noframe,closed: the errors this page's screenshots throw, one per call, in order ·
  // ?pb_slow=<w>: the navigation takes 60 ms more in a context <w> px wide (groups that end out of order)
  const SHOT_ERR = { noframe: 'page.screenshot: Protocol error (Page.captureScreenshot): Unable to capture screenshot',
    closed: 'page.screenshot: Target page, context or browser has been closed' };
  const live = { open: 0 };
  const page = (ctx) => {
    const st = { spec: null, url: null, seen: new Set(), actions: [], css: 0, ls: {}, server: '', shots: 0, ons: {} };
    const need = async (sel, o) => {
      if (st.seen.has(sel)) return;
      const t = (o && o.timeout) || 0;
      await pause(Math.min(t, 30));
      throw new Error(`Timeout ${t}ms exceeded waiting for locator('${sel}')`);
    };
    return {
      async goto(url) {
        const res = await get(url);
        st.url = new URL(url);
        if (st.url.searchParams.get('pb_slow') === String(ctx.opts.viewport.width)) await pause(60);
        st.server = String(res.headers['x-pb-server'] || '');
        st.spec = FIX.pages[st.url.pathname] || FIX.notFound;
        st.seen = new Set(['body', ...st.spec.ids.map((i) => `#${i}`)]);
        st.ls = {};
        for (const s of ctx.init) new Function('localStorage', s)({ setItem: (k, v) => { st.ls[k] = String(v); } });
        return { status: () => res.statusCode };
      },
      on(ev, fn) { (st.ons[ev] = st.ons[ev] || new Set()).add(fn); },
      off(ev, fn) { (st.ons[ev] || new Set()).delete(fn); },
      async waitForSelector(sel, o) { await need(sel, o); },
      async click(sel, o) {
        await need(sel, o);
        st.actions.push(`click ${sel}`);
        for (const i of (st.spec.reveals || {})[sel] || []) st.seen.add(`#${i}`);
      },
      async fill(sel, text, o) { await need(sel, o); st.actions.push(`fill ${sel}=${text}`); },
      async press(sel, key, o) { await need(sel, o); st.actions.push(`press ${sel}:${key}`); },
      async waitForTimeout(ms) { await pause(Math.min(ms, 10)); },
      async addStyleTag() { st.css += 1; },
      async evaluate(expr) {
        const { win, doc } = fakeDom(st.spec, ctx.opts.viewport.width);
        return new Function('window', 'document', `return (${expr});`)(win, doc);
      },
      async screenshot(o) {
        const err = (st.url.searchParams.get('pb_shot') || '').split(',')[st.shots++];
        if (err) throw new Error(SHOT_ERR[err]);
        return Buffer.concat([PNG, Buffer.from(JSON.stringify({ path: st.url.pathname, viewport: ctx.opts.viewport,
          locale: ctx.opts.locale, timezone: ctx.opts.timezoneId, ls: st.ls, actions: st.actions, css: st.css,
          server: st.server, fullPage: !!(o && o.fullPage), open: live.open, listening: Object.values(st.ons).reduce((n, s) => n + s.size, 0) }))]);
      },
      async close() {},
    };
  };
  const browser = (how) => ({
    how,
    async newContext(opts) {
      const ctx = { opts, init: [] };
      live.open += 1;
      let closed = false;
      return { async addInitScript(s) { ctx.init.push(String(s)); }, async newPage() { return page(ctx); },
        async close() { if (!closed) { closed = true; live.open -= 1; } } };
    },
    async close() {},
  });
  module.exports = {
    chromium: {
      executablePath: () => FIX.exe,
      async launch(o) {
        if ((FIX.refuse || []).includes(o.executablePath || o.channel)) throw new Error('browserType.launch: Failed to launch');
        return browser(o);
      },
    },
  };
}

/** The fixture's answer: its page, or a 404 that RENDERS (a single-page shell or a proxy error page does). */
function answer(pages, tag, req, res) {
  const body = pages[req.url.split('?')[0]];
  res.writeHead(body === undefined ? 404 : 200, { 'content-type': 'text/html; charset=utf-8', 'x-pb-server': tag });
  res.end(body === undefined ? '<!doctype html><body><div id="app">404 - nothing here</div></body>' : body);
}

/** A stack for the owned-stack arms (serve.cjs): the fixture on a given port; it ends by itself after 60 s. */
function serveMain(require, process, answer) {
  const http = require('http');
  const fs = require('fs');
  const [port, tag, pagesFile] = process.argv.slice(2);
  const pages = JSON.parse(fs.readFileSync(pagesFile, 'utf8'));
  http.createServer((req, res) => answer(pages, tag, req, res)).listen(Number(port), '127.0.0.1');
  setTimeout(() => process.exit(0), 60000);
}

/** A launcher for the owned-stack arms (launch.cjs <verb> <port> <state>): start | start-fail | stop | stop-noop. */
function launcherMain(require, process, dir) {
  const { spawn } = require('child_process');
  const fs = require('fs');
  const path = require('path');
  const [verb, port, stateFile] = process.argv.slice(2);
  const st = fs.existsSync(stateFile) ? JSON.parse(fs.readFileSync(stateFile, 'utf8')) : { calls: [], pids: [], port: Number(port) };
  st.calls.push(`${verb}:${process.env.PB_TASK || ''}`);
  let code = 0;
  if (verb === 'start' || verb === 'start-fail') {
    const kid = spawn(process.execPath, [path.join(dir, 'serve.cjs'), port, 'owned', path.join(dir, 'pages.json')],
      { detached: true, stdio: 'ignore', windowsHide: true });
    kid.unref();
    st.pids.push(kid.pid);
    if (verb === 'start-fail') code = 3;
  } else if (verb === 'stop') {
    for (const pid of st.pids) { try { process.kill(pid); } catch (e) { /* gone */ } }
  }                                              // stop-noop stops nothing: the plant
  fs.writeFileSync(stateFile, JSON.stringify(st));
  if (code) process.stderr.write('half the stack started, then the launcher failed\n');
  process.exit(code);
}

function serveFixture(tag) {
  const srv = http.createServer((req, res) => answer(PAGES, tag, req, res));
  return new Promise((ok, no) => {
    srv.once('error', no);
    srv.listen(0, '127.0.0.1', () => ok({ srv, base: `http://127.0.0.1:${srv.address().port}` }));
  });
}

function freePort() {
  return new Promise((ok, no) => {
    const s = net.createServer();
    s.once('error', no);
    s.listen(0, '127.0.0.1', () => { const { port } = s.address(); s.close(() => ok(port)); });
  });
}

function childRun(args, env, cwd) {
  return new Promise((done) => {
    const k = spawn(process.execPath, [SELF, ...args], { cwd, env: { ...process.env, ...env }, windowsHide: true });
    let out = '';
    let so = '';                                 // stdout alone: two pipes read together keep no order between them
    k.stdout.on('data', (b) => { out += b; so += b; });
    k.stderr.on('data', (b) => { out += b; });
    k.on('close', (code) => done({ code, out, so }));
  });
}

/** The tool as a child, its stdout and stderr one file - `2>&1 > log`, in the order written: {code, out}. */
function childFile(args, file, cwd) {
  return new Promise((done) => {
    const fd = fs.openSync(file, 'w');
    const k = spawn(process.execPath, [SELF, ...args], { cwd, stdio: ['ignore', fd, fd], windowsHide: true });
    fs.closeSync(fd);
    k.on('close', (code) => done({ code, out: fs.readFileSync(file, 'utf8') }));
  });
}

async function selftest(a) {
  const t0 = Date.now();
  const checks = [];
  const fails = [];
  const notes = [];
  let plants = 0;
  const check = (label, cond, detail = '') => {
    checks.push(label);
    if (label.startsWith('PLANT ')) plants += 1;
    if (!cond) fails.push(`${label}${detail ? ` :: ${String(typeof detail === 'string' ? detail : JSON.stringify(detail)).slice(0, 400)}` : ''}`);
    if (a.verbose && !a.json) console.log(`  ${cond ? 'ok  ' : 'FAIL'} ${label}`);
  };
  const tmp = fs.mkdtempSync(path.join(os.tmpdir(), 'pb-capture-selftest-'));
  const stackFiles = [];
  const saved = { ...TUNE };
  const savedProgress = { ...PROGRESS };
  const savedEnv = { PB_TASK: process.env.PB_TASK, PB_CAPTURE_BROWSER: process.env.PB_CAPTURE_BROWSER };
  let seq = 0;
  const put = (name, obj) => {
    const p = path.join(tmp, name);
    fs.writeFileSync(p, typeof obj === 'string' ? obj : JSON.stringify(obj));
    return p;
  };
  const refusal = (fn) => { try { fn(); return null; } catch (e) { return e instanceof Refuse ? e.message : `wrong error: ${e}`; } };
  const refuses = (label, obj, want) => {
    const msg = refusal(() => loadManifest(put(`r${seq++}.json`, obj)));
    check(`PLANT ${label}: refused`, !!msg && !msg.startsWith('wrong error') && (!want || msg.includes(want)), msg || 'accepted');
  };
  const refusalOf = async (fn) => { try { await fn(); return null; } catch (e) { return e instanceof Refuse ? e.message : `wrong error: ${e && e.stack}`; } };
  const pngInfo = (dir, file) => {
    const b = fs.readFileSync(path.join(dir, file));
    return b.subarray(0, 8).toString('hex') === '89504e470d0a1a0a' ? JSON.parse(b.subarray(8).toString('utf8')) : null;
  };
  let srv = null;
  let holder = null;
  let second = null;
  try {
    TUNE.delayMs = 1;
    TUNE.pollMs = 25;
    TUNE.graceMs = 3000;
    TUNE.quietMs = 5;                            // the synthetic pages make no request; the live tier gets QUIET_MS back
    delete process.env.PB_CAPTURE_BROWSER;

    // 1 · the manifest and the plan: §A.5's shapes, the stem, the caption review_page.py reads
    const vps = parseViewports('1280x800,390x844');
    const ok = { id: 'home', path: '/', ready: '#app' };
    const one = loadManifest(put('a5.json', [{ ...ok, actions: [{ click: '#menu' }, { fill: ['#q', 'text'] }], states: [{ id: 'empty', actions: [{ wait: '#app' }] }] }]));
    check('the §A.5 example manifest loads', one.routes.length === 1 && one.routes[0].states.length === 1);
    check('route x state x viewport expands', plan(one, vps).length === 2);
    const two = plan(loadManifest(put('two.json', [ok, { id: 'board', path: '/board', states: [{ id: 'empty' }, { id: 'full' }] }])), parseViewports('390x844'));
    const stems = two.map((s) => s.stem).join(',');
    check('a route with no states captures one unnamed state; with states, exactly those', two.length === 3, stems);
    check('the stem is <id>[__<state>]__<w>x<h>', stems === 'home__390x844,board__empty__390x844,board__full__390x844', stems);
    const cap = captionOf(two[1], { document: false, px: 0, at: '' });
    check("a caption is review_page.py's entry: route = the route id, path = the path, no flag and no note",
      Object.keys(cap).join(',') === 'id,file,route,path,state,lang,viewport,overflow,overflow_doc,overflow_px,overflow_at,caption'
      && cap.route === 'board' && cap.path === '/board' && cap.state === 'empty' && cap.file === 'board__empty__390x844.png'
      && cap.overflow === false, cap);
    const caps = two.map((s) => captionOf(s, { document: false, px: 0, at: '' }));
    check('captured = declared, 0 failed -> GO', !tally(two, caps, [], false).reason);
    check('a missing capture -> NO-GO', /not captured/.test(tally(two, caps.slice(1), [], false).reason || ''));
    check('a failure -> NO-GO even with every PNG on disk', tally(two, caps, ['boom'], false).counts.failed === 1);
    const over = two.map((s) => captionOf(s, { document: false, px: 5, at: 'p' }));
    check('overflow alone is a count; --fail-on-overflow makes it the verdict',
      !tally(two, over, [], false).reason && /overflow/.test(tally(two, over, [], true).reason || ''));
    const bom = refusal(() => { if (loadManifest(put('bom.json', `\ufeff${JSON.stringify([ok])}`)).routes.length !== 1) throw new Refuse('no route read'); });
    check('a manifest saved with a byte-order mark reads the same', bom === null, bom);
    check('a key starting with "_" is a note, not a refusal', loadManifest(put('note.json', { _note: 'why', routes: [{ ...ok, _why: 'x' }] })).routes.length === 1);
    refuses('route with no id', [{ path: '/' }]);
    refuses('route with no path', [{ id: 'home' }]);
    refuses('two routes share an id', [ok, { ...ok, path: '/x' }]);
    refuses('state id carrying an underscore', [{ ...ok, states: [{ id: 'a_b' }] }]);
    refuses('route id carrying a double underscore', [{ ...ok, id: 'a__b' }]);
    refuses('unknown action key', [{ ...ok, actions: [{ tap: '#x' }] }]);
    refuses('malformed viewport', [{ ...ok, viewports: '1280' }]);
    refuses('a manifest that is neither a list nor an object carrying routes', { routes: 'home' });
    refuses('a misspelt top-level key (viewport for viewports)', { viewport: '390x844', routes: [ok] }, 'viewport');
    refuses('a misspelt route key (stats for states)', [{ ...ok, stats: [{ id: 'a' }] }], 'stats');
    refuses('languages with no lang_key', { langs: ['en'], routes: [ok] }, 'lang_key');
    refuses('a language breaking the id rule', { lang_key: 'k', langs: ['en_GB'], routes: [ok] }, 'en_GB');
    refuses('a boot with no stop command', { boot: { base: 'http://127.0.0.1:9', start: ['x'] }, routes: [ok] }, 'boot.stop');
    refuses('a boot whose base is no URL', { boot: { base: '127.0.0.1:9', start: ['x'], stop: ['y'] }, routes: [ok] }, 'boot.base');
    const shipped = path.join(HERE, 'routes.json');
    if (fs.existsSync(shipped)) {
      let r;
      try { r = plan(loadManifest(shipped), vps); } catch (e) { r = e.message; }
      check("the project's routes.json beside the tool loads and plans", Array.isArray(r) && r.length > 0, r);
    } else {
      notes.push(`no ${shown(shipped)} beside the tool: nothing of the project's to validate`);
    }

    // 2 · --only and --langs, on the plan
    const m = loadManifest(put('only.json', { lang_key: 'pb.lang', langs: ['en', 'fr'], routes: [ok, { id: 'board', path: '/board', states: [{ id: 'empty' }, { id: 'full' }] }] }));
    const v1 = parseViewports('390x844');
    const ids = (only, langs) => plan(m, v1, pickLangs(m, langs), onlyCells(m, only)).map((s) => s.stem).join(',');
    check('--only <route> keeps every state of it', ids('board', 'en') === 'board__empty__en__390x844,board__full__en__390x844', ids('board', 'en'));
    check('--only <route>/<state> keeps that one row, in manifest order beside a stateless route',
      ids('board/full,home', 'en') === 'home__en__390x844,board__full__en__390x844', ids('board/full,home', 'en'));
    check('PLANT --only with a typo beside a real name: refused, naming the typo', /"bord"/.test(refusal(() => ids('home,bord', 'en')) || ''), refusal(() => ids('home,bord', 'en')));
    check('PLANT --only naming a state the route does not declare: refused', /board\/nope/.test(refusal(() => ids('board/nope', 'en')) || ''));
    check("the manifest's langs: one capture per language, the language between state and viewport",
      ids(undefined, undefined) === 'home__en__390x844,home__fr__390x844,board__empty__en__390x844,board__empty__fr__390x844,board__full__en__390x844,board__full__fr__390x844',
      ids(undefined, undefined));
    check("--langs overrides the manifest's", ids('home', 'fr') === 'home__fr__390x844', ids('home', 'fr'));
    check('PLANT --langs on a manifest with no lang_key: refused', /lang_key/.test(refusal(() => pickLangs(loadManifest(put('nolk.json', [ok])), 'fr')) || ''));
    check('PLANT --langs naming no language: refused', /no language/.test(refusal(() => pickLangs(m, ',')) || ''));
    const store = {};
    new Function('localStorage', langScript('pb.lang', 'fr'))({ setItem: (k, v) => { store[k] = v; } });
    check('the language script sets lang_key to the language', store['pb.lang'] === 'fr', store);
    const lc = captionOf(plan(m, v1, ['en'], onlyCells(m, 'board/empty'))[0], { document: false, px: 0, at: '' });
    check("a language's caption: state reads <state> · <lang>, lang its own key", lc.state === 'empty · en' && lc.lang === 'en', lc);

    // 3 · the overflow probe, on a synthetic page: §A.5's document metric, and the element metric beside it
    const probe = (spec, vw) => { const { win, doc } = fakeDom(spec, vw); return new Function('window', 'document', `return ${OVERFLOW_JS};`)(win, doc); };
    const w390 = probe(FAKE_PAGES['/wide'], 390);
    const w1280 = probe(FAKE_PAGES['/wide'], 1280);
    check('a document wider than the viewport: flagged by both metrics; at a viewport it fits, by neither',
      w390.document === true && w390.px === 510 && w390.at === 'div#app' && w1280.document === false && w1280.px === 0, { w390, w1280 });
    const clip = probe(FAKE_PAGES['/clipped'], 1280);
    check('PLANT a clipping container with a wider child: §A.5\'s document metric misses it, the element one flags it (720 px, p#long)',
      clip.document === false && clip.px === 720 && clip.at === 'p#long', clip);
    const stack = probe(FAKE_PAGES['/stacked'], 1280);
    check('an aria-hidden stacked screen and a row that scrolls sideways are not overflow', stack.document === false && stack.px === 0, stack);
    const edge = (e) => probe({ docW: 'vw', els: [{ id: 'app', width: 'vw', overflowX: 'hidden' }, { id: 'x', parent: 0, ...e }] }, 1000).px;
    const edges = { onePx: edge({ width: 1001 }), twoPx: edge({ width: 1002 }), flat: edge({ width: 3000, height: 0 }),
      invisible: edge({ width: 3000, visibility: 'hidden' }), inert: edge({ width: 3000, inert: true }), shifted: edge({ width: 500, left: 800 }) };
    check('1 px past is not counted, 2 px is; a zero box, visibility:hidden and inert are not; a box pushed right is',
      edges.onePx === 0 && edges.twoPx === 2 && edges.flat === 0 && edges.invisible === 0 && edges.inert === 0 && edges.shifted === 300, edges);
    const alive = (spec) => new Function('window', 'document', `return ${ALIVE_JS};`)(...Object.values(fakeDom(spec, 800)));
    check('the blank probe: a body with nothing drawn is blank, a page with text is not', alive(FAKE_PAGES['/blank']) === false && alive(FAKE_PAGES['/ok']) === true);

    // 4 · §A.0: the retried replace, printed paths
    const target = path.join(tmp, 'atomic.txt');
    const readOr = (f) => { try { return fs.readFileSync(f, 'utf8'); } catch { return null; } };
    let n = 0;
    TUNE.rename = (x, y) => { n += 1; if (n < 3) { const e = new Error('held'); e.code = 'EBUSY'; throw e; } saved.rename(x, y); };
    try { writeAtomic(target, 'one\n'); } catch (e) { n = -n; }
    check('a replace refused while another process holds the file is retried, then lands', readOr(target) === 'one\n' && n === 3, `${n} tries`);
    n = 0;
    TUNE.rename = () => { n += 1; const e = new Error('held'); e.code = 'EPERM'; throw e; };
    let threw = false;
    try { writeAtomic(target, 'two\n'); } catch { threw = true; }
    TUNE.rename = saved.rename;
    check('PLANT a replace that never lands: bounded, the old file kept, the temp removed',
      threw && n === saved.tries && readOr(target) === 'one\n' && !fs.readdirSync(tmp).some((f) => f.startsWith('atomic.txt.tmp')), `${n} tries`);
    const inRoot = shown(path.join(ROOT, 'out', 'x.png'));
    const sibling = `${ROOT}x${path.sep}y`;
    check('printed paths: relative under the project root; a folder that only starts like the root is not cut',
      inRoot === path.join('out', 'x.png') && shown(ROOT) === '.' && !shown(sibling).startsWith(`x${path.sep}`), { inRoot, sibling: shown(sibling) });
    const home = os.homedir();
    if (home && home !== path.parse(home).root && !ROOT.startsWith(home + path.sep) && ROOT !== home) {
      check('printed paths: ~ under the home folder', shown(path.join(home, 'elsewhere')) === `~${path.sep}elsewhere`, shown(path.join(home, 'elsewhere')));
    } else if (home && home !== path.parse(home).root) {
      check('printed paths: ~ under the home folder, outside the root', shown(`${home}${path.sep}zz-outside`).startsWith('~'), shown(`${home}${path.sep}zz-outside`));
    }

    // 5 · the Playwright the project has, found from the manifest; the browser candidates
    const pwDir = path.join(tmp, 'pw');
    const pwMod = path.join(pwDir, 'node_modules', 'playwright');
    fs.mkdirSync(pwMod, { recursive: true });
    const exe = put('fake-browser', '');
    const other = put('other-browser', '');
    fs.writeFileSync(path.join(pwMod, 'package.json'), '{"name": "playwright", "main": "index.js"}\n');
    fs.writeFileSync(path.join(pwMod, 'fixture.json'), JSON.stringify({ exe, pages: FAKE_PAGES, notFound: FAKE_404 }));
    fs.writeFileSync(path.join(pwMod, 'index.js'), `'use strict';\nconst fakeDom = ${fakeDom};\n(${stubModule})(module, require, __dirname, fakeDom);\n`);
    const found = loadPlaywright(pwDir);
    check("Playwright is resolved from the manifest's folder, never a fixed one", found.name === 'playwright' && !!found.pw, found.name);
    check('PLANT a folder with no Playwright under it: none found', loadPlaywright(path.join(tmp, 'nowhere')).pw === null);
    const first = (env) => {
      if (env) process.env.PB_CAPTURE_BROWSER = env; else delete process.env.PB_CAPTURE_BROWSER;
      const c = browserCandidates({}, found.pw)[0];
      delete process.env.PB_CAPTURE_BROWSER;
      return c;
    };
    check('the first browser tried: PB_CAPTURE_BROWSER when set, else the pinned one',
      first(other).label === 'PB_CAPTURE_BROWSER' && first(other).executablePath === other && first(null).label === 'playwright pinned chromium', [first(other), first(null)]);

    // 5b · the network watch, on a fake page that emits the request events a real Playwright page does
    const emitter = () => {
      const h = {};
      return { on: (ev, fn) => { (h[ev] = h[ev] || new Set()).add(fn); }, off: (ev, fn) => { (h[ev] = h[ev] || new Set()).delete(fn); },
        emit: (ev) => { for (const fn of h[ev] || []) fn(); }, count: () => Object.values(h).reduce((k, s) => k + s.size, 0) };
    };
    const quiet = async (setup, quietMs, timeout) => {
      const pg = emitter();
      const net = watchNetwork(pg);
      const t1 = Date.now();
      setup(pg);
      const ok = await net.settled(quietMs, timeout);
      const end = Date.now();
      net.stop();
      return { ok, ms: end - t1, left: pg.count(), end };
    };
    const w0 = await quiet(() => {}, 40, 1000);
    check('the network watch: no request at all settles after the quiet period, listeners removed', w0.ok && w0.ms >= 35 && w0.ms < 500 && w0.left === 0, w0);
    const w1 = await quiet((pg) => { pg.emit('request'); setTimeout(() => pg.emit('requestfinished'), 120); }, 40, 2000);
    check('PLANT a request in flight holds the settle until it finishes, then the quiet period runs on', w1.ok && w1.ms >= 155, w1);
    const w2 = await quiet((pg) => { pg.emit('request'); pg.emit('request'); setTimeout(() => pg.emit('requestfinished'), 30); setTimeout(() => pg.emit('requestfailed'), 90); }, 20, 2000);
    check('PLANT two requests, one finished and one failed: settled only after both', w2.ok && w2.ms >= 105, w2);
    const w3 = await quiet((pg) => { pg.emit('request'); }, 20, 150);
    check('PLANT a request that never ends: not settled at the cap, the caller notes it', !w3.ok && w3.ms >= 145 && w3.ms < 600, w3);
    let done = null;                             // the later request's end, read just before it is emitted: the settle is timed from it
    const w4 = await quiet((pg) => { pg.emit('requestfinished'); pg.emit('requestfinished'); setTimeout(() => { pg.emit('request'); setTimeout(() => { done = Date.now(); pg.emit('requestfinished'); }, 40); }, 10); }, 20, 2000);
    check('PLANT the in-flight counter is clamped at 0: answers seen before the watch cannot hide a later request',
      w4.ok && done !== null && w4.end - done >= 20, { ...w4, done });

    // 6 · the capture, end to end, through the synthetic Playwright
    const fixture = await serveFixture('selftest');
    srv = fixture.srv;
    const { base } = fixture;
    const man = (routes, extra = {}) => put(`m${seq++}.json`, { playwright: pwDir, ...extra, routes });
    const cap6 = (file, extra = {}) => runCapture({ routes: file, bases: [base], timeoutMs: 400, ...extra });
    const okRoute = { id: 'ok', path: '/ok', ready: '#app', states: [{ id: 'base' }, { id: 'open', actions: [{ click: '#more' }, { wait: '#panel' }] }] };
    const out1 = path.join(tmp, 'shots');
    const r1 = await cap6(man([okRoute], { lang_key: 'pb.lang', langs: ['en', 'fr'], locale: 'en-GB', timezone: 'Etc/GMT-3' }), { out: out1 });
    const c1 = JSON.parse(fs.readFileSync(path.join(out1, 'captions.json'), 'utf8'));
    const i1 = Object.fromEntries(c1.map((c) => [c.id, pngInfo(out1, c.file)]));
    check('captured = declared = 8 (2 states x 2 languages x 2 viewports), GO', !r1.reason && !r1.fails.length && r1.counts.captured === 8, r1);
    check("captions.json lists every capture, in the plan's order",
      c1.map((c) => c.id).join(',') === plan(loadManifest(man([okRoute], { lang_key: 'pb.lang', langs: ['en', 'fr'] })), vps, ['en', 'fr']).map((s) => s.stem).join(','), c1.map((c) => c.id));
    check('each language reached its own page, set before its first script',
      c1.every((c) => i1[c.id] && i1[c.id].ls['pb.lang'] === c.lang), c1.map((c) => [c.id, i1[c.id] && i1[c.id].ls]));
    check("the manifest's locale and timezone reach the browser, never a value of the code's",
      Object.values(i1).every((x) => x.locale === 'en-GB' && x.timezone === 'Etc/GMT-3'), Object.values(i1)[0]);
    check("a state's actions ran on its own captures only",
      i1['ok__open__en__390x844'].actions.join() === 'click #more' && i1['ok__base__en__390x844'].actions.length === 0, [i1['ok__open__en__390x844'], i1['ok__base__en__390x844']]);
    check('every shot: its viewport, full page, animations frozen, from the stack at --base',
      c1.every((c) => i1[c.id].viewport.width === Number(c.viewport.split('x')[0]) && i1[c.id].fullPage && i1[c.id].css === 1 && i1[c.id].server === 'selftest'), Object.values(i1)[0]);
    check('the network watch is armed on every page the capture opens (its three listeners there at the shot), and the counts carry retried=0',
      c1.every((c) => i1[c.id].listening === 3) && r1.counts.retried === 0, Object.values(i1).map((x) => x.listening));
    const out2 = path.join(tmp, 'defaults');
    await cap6(man([{ id: 'ok', path: '/ok', ready: '#app' }]), { out: out2, viewports: '390x844' });
    const i2 = pngInfo(out2, 'ok__390x844.png');
    check('no locale or timezone in the manifest: en-US and UTC, the same on every box', i2 && i2.locale === 'en-US' && i2.timezone === 'UTC', i2);
    const out3 = path.join(tmp, 'overflow');
    const oroutes = [{ id: 'wide', path: '/wide', ready: '#app' }, { id: 'clipped', path: '/clipped', ready: '#long' }, { id: 'stacked', path: '/stacked', ready: '#front' }];
    const r3 = await cap6(man(oroutes), { out: out3 });
    const c3 = Object.fromEntries(JSON.parse(fs.readFileSync(path.join(out3, 'captions.json'), 'utf8')).map((c) => [c.id, c]));
    check('overflow reaches the captions: the document at 390 (wide), an element at both widths (clipped), nothing where it fits',
      c3['wide__390x844'].overflow && c3['wide__390x844'].overflow_doc && !c3['wide__1280x800'].overflow
      && c3['clipped__1280x800'].overflow && !c3['clipped__1280x800'].overflow_doc && c3['clipped__1280x800'].overflow_px === 720
      && c3['clipped__1280x800'].overflow_at === 'p#long' && !c3['stacked__1280x800'].overflow && !c3['stacked__390x844'].overflow, c3);
    check('overflow counted (3), and GO without --fail-on-overflow', !r3.reason && r3.counts.overflow === 3, r3.counts);
    const r3b = await cap6(man([oroutes[1]]), { out: path.join(tmp, 'overflow-b'), failOnOverflow: true });
    check('PLANT the clipped screen with --fail-on-overflow: NO-GO on the element metric alone', /overflow/.test(r3b.reason || ''), r3b);
    const dead = await cap6(man([{ id: 'dead', path: '/dead', ready: '#app' }]), { out: path.join(tmp, 'dead'), viewports: '390x844' });
    check('PLANT a dead path that RENDERS a 404 page: NO-GO on the status alone', dead.counts.captured === 0 && /HTTP 404/.test(dead.fails.join(' ')), dead);
    const blank = await cap6(man([{ id: 'blank', path: '/blank', ready: 'body' }]), { out: path.join(tmp, 'blank'), viewports: '390x844' });
    check('PLANT a page that renders BLANK: NO-GO (ready matched, nothing drawn)', blank.counts.captured === 0 && /BLANK/.test(blank.fails.join(' ')), blank);
    const never = await cap6(man([{ id: 'nope', path: '/ok', ready: '#nothing-here' }]), { out: path.join(tmp, 'never'), viewports: '390x844' });
    check('PLANT a ready selector that never appears: NO-GO', never.counts.captured === 0 && !!never.reason && /nothing-here/.test(never.fails.join(' ')), never);
    const act = await cap6(man([{ id: 'act', path: '/ok', ready: '#app', actions: [{ click: '#missing' }] }]), { out: path.join(tmp, 'act'), viewports: '390x844' });
    check('PLANT an action on a node that is not there: NO-GO naming it', act.counts.captured === 0 && /#missing/.test(act.fails.join(' ')), act);
    const r4 = await cap6(man([{ id: 'ok', path: '/ok', ready: '#app' }]), { out: out1, viewports: '390x844' });
    check('PLANT a stale PNG is NAMED and never deleted', r4.notes.some((x) => /not this run's/.test(x)) && fs.existsSync(path.join(out1, 'ok__open__fr__1280x800.png')), r4.notes);
    const r5 = await cap6(man([okRoute], { lang_key: 'pb.lang', langs: ['en', 'fr'] }), { out: path.join(tmp, 'only'), only: 'ok/open', langs: 'fr', viewports: '390x844' });
    check('--only and --langs through the capture: one shot, the one named', !r5.reason && r5.counts.declared === 1
      && fs.readdirSync(path.join(tmp, 'only')).filter((f) => f.endsWith('.png')).join() === 'ok__open__fr__390x844.png', r5);
    // the screenshot taken again: `Unable to capture screenshot` alone, once, on the same page
    const shotRun = (errs) => cap6(man([{ id: 'shot', path: `/ok?pb_shot=${errs}`, ready: '#app' }]), { out: path.join(tmp, `shot-${errs}`), viewports: '390x844' });
    const nf1 = await shotRun('noframe');
    check("a first screenshot with no frame to copy (Unable to capture screenshot): taken again once, captured, counted and noted",
      !nf1.reason && nf1.counts.captured === 1 && nf1.counts.retried === 1 && nf1.notes.some((x) => /^shot__390x844: .*taken again once/.test(x)), nf1);
    const nf2 = await shotRun('noframe,noframe');
    check('PLANT no frame twice: NO-GO, the second failure is the shot\'s, never taken a third time',
      nf2.counts.captured === 0 && nf2.counts.retried === 1 && !!nf2.reason && /shot__390x844 at \/ok.*Unable to capture screenshot/.test(nf2.fails.join(' ')), nf2);
    const nf3 = await shotRun('closed');
    check('PLANT another screenshot error: NO-GO at once, not taken again', nf3.counts.captured === 0 && nf3.counts.retried === 0 && /has been closed/.test(nf3.fails.join(' ')), nf3);
    // --lanes: only the time moves - the 1280 px groups end last at four lanes, their failures still read in plan order
    const lroutes = [okRoute, { id: 'nope', path: '/ok?pb_slow=1280', ready: '#nothing-here' }, { id: 'ok2', path: '/ok?pb_shot=noframe', ready: '#app' }];
    const lman = man(lroutes, { lang_key: 'pb.lang', langs: ['en', 'fr'] });
    const l1 = await cap6(lman, { out: path.join(tmp, 'lanes1'), lanes: 1 });
    const l4 = await cap6(lman, { out: path.join(tmp, 'lanes4'), lanes: 4 });
    const lcap = (d) => fs.readFileSync(path.join(tmp, d, 'captions.json'), 'utf8');
    const lj1 = JSON.parse(lcap('lanes1'));
    const lj4 = JSON.parse(lcap('lanes4'));
    const keyDiff = lj1.length !== lj4.length ? `length ${lj1.length} != ${lj4.length}`
      : lj1.flatMap((x, i) => [...new Set([...Object.keys(x), ...Object.keys(lj4[i])])].filter((k) => JSON.stringify(x[k]) !== JSON.stringify(lj4[i][k])).map((k) => `${i}.${k}`))[0] || '';
    check('--lanes 4 against --lanes 1: captions.json equal key for key, the same failures and notes in the same order, the same counts',
      !keyDiff && lcap('lanes1') === lcap('lanes4') && l1.fails.length === 4 && l1.fails.join('|') === l4.fails.join('|')
      && l1.notes.join('|') === l4.notes.join('|') && JSON.stringify(l1.counts) === JSON.stringify(l4.counts)
      && l1.counts.captured === 12 && l1.counts.retried === 4, { keyDiff, f1: l1.fails, f4: l4.fails, c1: l1.counts, c4: l4.counts });
    const peak = (d) => Math.max(...JSON.parse(lcap(d)).map((c) => pngInfo(path.join(tmp, d), c.file).open));
    check('PLANT --lanes 4 really walks groups at once (contexts open together), --lanes 1 never', peak('lanes4') > 1 && peak('lanes1') === 1, { p1: peak('lanes1'), p4: peak('lanes4') });
    check('PLANT a bad ready selector in four groups at four lanes: every failure still reported, NO-GO',
      l4.fails.length === 4 && !!l4.reason && l4.fails.every((f) => /nothing-here/.test(f)), l4);
    const lbad = [];
    for (const v of ['0', 'x', '9', '1.5', '']) lbad.push(await refusalOf(() => runCapture({ routes: lman, bases: [base], out: path.join(tmp, 'unwritten'), lanes: v })));
    check('PLANT --lanes 0, x, 9, 1.5 and empty: each refused, naming the flag, nothing written',
      lbad.every((r) => /--lanes/.test(r || '')) && !fs.existsSync(path.join(tmp, 'unwritten')), lbad);
    const lflag = refusal(() => parseArgs(['--lanes']));
    check('PLANT --lanes with no value: refused by the parse', /--lanes needs a value/.test(lflag || ''), lflag);
    const deadBase = `http://127.0.0.1:${await freePort()}`;
    const nb = await refusalOf(() => runCapture({ routes: man([ok]), bases: [deadBase], out: path.join(tmp, 'unwritten') }));
    check('PLANT a --base that does not answer: refused, and --out never created', /not answering/.test(nb || '') && !fs.existsSync(path.join(tmp, 'unwritten')), nb);
    const nopw = await refusalOf(() => runCapture({ routes: put(`m${seq++}.json`, { playwright: path.join(tmp, 'nowhere'), routes: [ok] }), bases: [base], out: path.join(tmp, 'unwritten') }));
    check('PLANT no Playwright where the manifest points: refused, naming the folder, nothing written',
      /Playwright is not on disk/.test(nopw || '') && /nowhere/.test(nopw || '') && !fs.existsSync(path.join(tmp, 'unwritten')), nopw);

    // 6b · what `capture_web.py` (§A.11) also reads: --base repeated and named, {w}, mid-story shots
    second = await serveFixture('second');
    const ids6 = (doc, vp = '390x844') => plan(loadManifest(put(`p${seq++}.json`, doc)), parseViewports(vp)).map((x) => x.stem).join();
    const tour = { id: 'tour', path: '/ok', ready: '#app', states: [{ id: 'menu', caption: 'the menu', actions: [
      { click: '#more' }, { shot: { id: 'open', caption: 'menu open' } }, { fill: ['#app', 'x'] }, { shot: { id: 'typed', frame: 'viewport' } }] }] };
    const planned = plan(loadManifest(put('tour.json', [tour])), parseViewports('390x844'));
    check('a story with two `shot`s plans two captures, <route>__<state>-<id>__<viewport>, one story, the shot in the state field',
      planned.map((x) => x.stem).join() === 'tour__menu-open__390x844,tour__menu-typed__390x844' && new Set(planned.map((x) => x.story)).size === 1
      && planned.map((x) => x.state).join() === 'menu-open,menu-typed', planned.map((x) => x.stem));
    check('a state with no shot has its one capture at the end of its story, named as before; a shot of a stateless route is <id>',
      ids6([{ ...ok, states: [{ id: 'a', actions: [{ click: '#x' }] }] }]) === 'home__a__390x844'
      && ids6([{ ...ok, actions: [{ shot: { id: 's' } }] }]) === 'home__s__390x844');
    check("a shot's caption, else the state's, else the route's",
      planned.map((x) => x.caption).join('|') === 'menu open|the menu' && captionOf(planned[0], { document: false, px: 0, at: '' }).state === 'menu-open');
    const wp = plan(loadManifest(put('w.json', [{ id: 'me', path: '/u/{w}', actions: [{ fill: ['#name-{w}', 'x-{w}'] }, { shot: { id: 's', caption: 'at {w}' } }] }])), parseViewports('1280x800,390x844'));
    check('`{w}` is the viewport\'s width in the path, in every string of an action and in a shot\'s caption, per viewport, at plan time',
      wp.map((x) => x.path).join() === '/u/1280,/u/390' && JSON.stringify(wp[1].actions[0]) === '{"fill":["#name-390","x-390"]}' && wp[1].caption === 'at 390', wp);
    refuses('a shot with no id', [{ ...ok, actions: [{ shot: {} }] }], 'shot takes an object');
    refuses('a shot that is not an object', [{ ...ok, actions: [{ shot: 'a' }] }], 'shot takes an object');
    refuses('a shot id carrying an underscore', [{ ...ok, actions: [{ shot: { id: 'a_b' } }] }], 'shot takes an object');
    refuses('a misspelt shot key (frm for frame)', [{ ...ok, actions: [{ shot: { id: 'a', frm: 'viewport' } }] }], 'frm');
    refuses('a shot frame that is neither page nor viewport', [{ ...ok, actions: [{ shot: { id: 'a', frame: 'full' } }] }], 'shot frame');
    refuses('a shot caption that is no text', [{ ...ok, actions: [{ shot: { id: 'a', caption: 3 } }] }], 'shot caption');
    refuses('a route base off the id rule', [{ ...ok, base: 'a_b' }], 'base names');
    const twice = refusal(() => ids6([{ ...ok, actions: [{ shot: { id: 'a' } }, { shot: { id: 'a' } }] }]));
    const clash = refusal(() => ids6([{ ...ok, states: [{ id: 'm', actions: [{ shot: { id: 'a' } }] }, { id: 'm-a' }] }]));
    check('PLANT two captures with one stem (a shot named twice, a state named like a state-shot): refused at plan time, naming it',
      /share a stem: home__a__390x844/.test(twice || '') && /share a stem: home__m-a__390x844/.test(clash || ''), [twice, clash]);
    const pa = parseArgs(['--base', 'http://a.test', '--base=adm=http://b.test']);
    check('--base repeats: every value kept, in order, none dropped', pa.bases.join() === 'http://a.test,adm=http://b.test', pa.bases);
    const rb = resolveBases(['http://127.0.0.1:1/x?a=b', 'adm=http://127.0.0.1:2']);
    check('`<url>` is the default, `<name>=<url>` a named one; an `=` inside a URL\'s query is no name', rb.get(null) === 'http://127.0.0.1:1/x?a=b' && rb.get('adm') === 'http://127.0.0.1:2', [...rb]);
    for (const [what, list, want] of [['a second unnamed one', ['http://a.test', 'http://b.test'], 'second unnamed'], ['a name twice', ['x=http://a.test', 'x=http://b.test'], 'name x twice'],
      ['a name off the id rule', ['a_b=http://a.test'], 'a name matches'], ['a value that is no URL', ['adm=nope'], 'http(s) URL'], ['a default that is no URL', ['127.0.0.1:9'], 'http(s) URL']]) {
      const msg = refusal(() => resolveBases(list));
      check(`PLANT --base ${what}: refused by name`, !!msg && !msg.startsWith('wrong error') && msg.includes(want), msg || 'accepted');
    }
    const dir6 = path.join(tmp, 'story');
    const r6 = await cap6(man([tour]), { out: dir6, viewports: '390x844' });
    const c6 = JSON.parse(fs.readFileSync(path.join(dir6, 'captions.json'), 'utf8'));
    const i6 = c6.map((c) => pngInfo(dir6, c.file));
    check('a story with two `shot`s: one PNG at each, none at its end, both from one page', !r6.reason && r6.counts.captured === 2 && c6.length === 2
      && fs.readdirSync(dir6).filter((f) => f.endsWith('.png')).join() === 'tour__menu-open__390x844.png,tour__menu-typed__390x844.png', r6);
    check('each shot was taken where the story stood (1 action done, then 2), the viewport\'s alone for "frame": "viewport"; the shot in the caption\'s state',
      i6[0].actions.join() === 'click #more' && i6[1].actions.join() === 'click #more,fill #app=x' && i6[0].fullPage === true && i6[1].fullPage === false
      && c6.map((c) => `${c.state}/${c.caption}`).join() === 'menu-open/menu open,menu-typed/the menu', [i6, c6]);
    const cutR = await cap6(man([{ id: 'cut', path: '/ok', ready: '#app', actions: [{ shot: { id: 'a' } }, { click: '#missing' }, { shot: { id: 'b' } }] }]), { out: path.join(tmp, 'cut'), viewports: '390x844' });
    check('PLANT a story that fails after its first shot: that PNG stays, the next shot is the failure, 1 of 2',
      cutR.counts.captured === 1 && cutR.counts.failed === 1 && /^cut__b__390x844 at \/ok: .*#missing/.test(cutR.fails[0] || '')
      && fs.existsSync(path.join(tmp, 'cut', 'cut__a__390x844.png')) && !fs.existsSync(path.join(tmp, 'cut', 'cut__b__390x844.png')), cutR);
    const blankR = await cap6(man([{ id: 'bl', path: '/blank', ready: 'body', actions: [{ shot: { id: 'a' } }, { shot: { id: 'b' } }] }]), { out: path.join(tmp, 'blankshots'), viewports: '390x844' });
    check('PLANT a shot taken on a BLANK page: the failure names that shot, not the next one', /^bl__a__390x844 at \/blank: .*BLANK/.test(blankR.fails[0] || '') && blankR.counts.captured === 0, blankR);
    const wr = await cap6(man([{ id: 'me', path: '/u/{w}', ready: '#app', actions: [{ fill: ['#name-{w}', 'x'] }] }]), { out: path.join(tmp, 'wide-w') });
    const wc = JSON.parse(fs.readFileSync(path.join(tmp, 'wide-w', 'captions.json'), 'utf8'));
    check('`{w}` reaches the page: each viewport asks for its own path and fills its own node', !wr.reason && wc.map((c) => c.path).join() === '/u/1280,/u/390'
      && wc.every((c) => pngInfo(path.join(tmp, 'wide-w'), c.file).actions.join() === `fill #name-${c.viewport.split('x')[0]}=x`), wr);
    const wrong = await cap6(man([{ id: 'me', path: '/u/{width}', ready: '#app' }]), { out: path.join(tmp, 'wide-wrong'), viewports: '390x844' });
    check('PLANT a token that is not `{w}` is left as written: the path is asked for as it stands and fails', wrong.counts.captured === 0 && /HTTP 404/.test(wrong.fails.join(' ')), wrong);
    const named = [{ id: 'home', path: '/ok', ready: '#app' }, { id: 'admin', path: '/ok', ready: '#app', base: 'adm' }];
    const nd = path.join(tmp, 'named');
    const rn = await cap6(man(named), { out: nd, viewports: '390x844', bases: [base, `adm=${second.base}`] });
    check('`--base` repeated and named: a route picks its stack by name, the others the unnamed one', !rn.reason && rn.counts.captured === 2
      && pngInfo(nd, 'home__390x844.png').server === 'selftest' && pngInfo(nd, 'admin__390x844.png').server === 'second', rn);
    const rm = await cap6(man([named[0]], { base: `${second.base}/` }), { out: path.join(tmp, 'doc-base'), viewports: '390x844', bases: [] });
    check('the manifest\'s "base" is the default when no unnamed --base is given', pngInfo(path.join(tmp, 'doc-base'), 'home__390x844.png').server === 'second', rm);
    const unused = await cap6(man([named[0]]), { out: path.join(tmp, 'unused'), viewports: '390x844', bases: [base, `adm=http://127.0.0.1:${await freePort()}`] });
    check('a named base no planned shot uses is not probed: GO', !unused.reason && unused.counts.captured === 1, unused);
    const deadAdm = `adm=http://127.0.0.1:${await freePort()}`;
    const gone = await refusalOf(() => cap6(man(named), { out: path.join(tmp, 'unwritten'), bases: [base, deadAdm] }));
    check('PLANT a named base that does not answer: refused naming it, nothing written', /not answering/.test(gone || '') && /--base http:\/\/127\.0\.0\.1:/.test(gone || '') && !fs.existsSync(path.join(tmp, 'unwritten')), gone);
    const none = await refusalOf(() => cap6(man(named), { out: path.join(tmp, 'unwritten') }));
    check('PLANT a route naming a base no --base gives: refused naming it, nothing written', /route names the base adm and no --base <name>=<url> gives it/.test(none || '') && !fs.existsSync(path.join(tmp, 'unwritten')), none);
    const nodef = await refusalOf(() => cap6(man([named[0]]), { out: path.join(tmp, 'unwritten'), bases: [`adm=${second.base}`] }));
    check('PLANT only a named base given and a route on the default: refused, --base <url> required', /--base <url> is required/.test(nodef || ''), nodef);

    // 6c · a piped run is never silent (m1_contrat.md §14.3, item 4): a line per shot, a heartbeat, nothing after the stop
    const rec = () => ({ lines: [], write(s) { this.lines.push(s); } });
    const clk = { now: 0 };
    const hs = rec();
    const hp = new Progress(hs, () => clk.now);
    hp.total = 4;
    hp.lanes = 2;
    clk.now = 29.9;
    const quiet0 = hp.beat();
    clk.now = 31;
    const beat1 = hp.beat();
    hp.begin('a__390x844');
    hp.begin('b__390x844');
    clk.now = 40;
    hp.end('a__390x844', true);
    clk.now = 69.9;
    const quiet1 = hp.beat();
    hp.begin('c__390x844');
    clk.now = 71;
    hp.beat();
    hp.end('b__390x844', false);
    check('on a held clock: no heartbeat before 30 s of silence, one after; a line per shot that ends, ok or FAIL, its time, the count, elapsed and a numeric ETA',
      !quiet0 && beat1 && !quiet1 && hs.lines.join('') === [
        'progress: still running capture · elapsed 31 s · ETA ~1 min\n',             // nothing ended: 31 s x 4 left / 2 lanes
        'progress: shot a__390x844 ok 9.00 s · 1/4 shots · elapsed 40 s · ETA ~2 min\n',  // 40 s per shot x 3 left
        'progress: still running b__390x844 +1 · elapsed 1 min · ETA ~4 min\n',      // the oldest in flight, +1 the other; 71 s x 3 left
        'progress: shot b__390x844 FAIL 40 s · 2/4 shots · elapsed 1 min · ETA ~1 min\n',
      ].join(''), hs.lines);
    hp.stop();
    clk.now = 500;
    const after = [hp.beat(), hp.end('c__390x844', true), hp.say('x')];
    check('PLANT a line after the stop: none is written - the heartbeat, a shot, a bare line', after.every((x) => x === false) && hs.lines.length === 4, hs.lines.slice(4));
    PROGRESS.clock = () => performance.now();    // a millisecond read as a second: 30 s of silence in 30 ms
    PROGRESS.pollMs = 5;
    const loud = (lines, stems) => stems.every((s) => lines.filter((l) => l.startsWith(`progress: shot ${s} ok `)).length === 1)
      && lines.some((l) => /^progress: still running slow__390x844 · elapsed \d[^·]* · ETA ~\d/.test(l))
      && lines.every((l) => /^progress: [^\r\n]+\n$/.test(l));
    const pipedRun = async (P, id) => {
      const s = rec();
      const said = [];
      const pr = new P(s);
      const r = await runCapture({ routes: man([{ id: 'slow', path: '/ok?pb_slow=390', ready: '#app' }]), bases: [base], timeoutMs: 400, out: path.join(tmp, id) }, (x) => said.push(x), pr);
      pr.stop();
      const n = s.lines.length;
      await new Promise((ok) => setTimeout(ok, 80));
      return { r, lines: s.lines, said, after: s.lines.length - n };
    };
    const pr1 = await pipedRun(Progress, 'piped');
    check('a piped capture: a line as each shot ends and a heartbeat naming the shot in flight, whole lines; the stdout line per shot gives way, the start line stays',
      !pr1.r.reason && loud(pr1.lines, ['slow__1280x800', 'slow__390x844']) && pr1.said.length === 1 && /^capture 2 shot\(s\) at /.test(pr1.said[0]), [pr1.lines, pr1.said]);
    check('the heartbeat stops with the run: no line 80 ms (80 s on its clock) after the stop', pr1.after === 0, pr1.after);
    const pr2 = await pipedRun(class extends Progress { say() { return false; } }, 'piped-mute');
    check('PLANT the run silent again (every progress line dropped): read silent', !loud(pr2.lines, ['slow__1280x800', 'slow__390x844']) && pr2.said.length === 1, pr2.lines);
    const pr3 = await pipedRun(class extends Progress { stop() {} }, 'piped-outlives');
    check('PLANT a heartbeat that outlives the capture (stop does nothing): a line after the stop, read', pr3.after > 0, pr3.after);
    const mainRun = async (id) => {             // main itself, its stdout and its progress in one list, in order
      const all = { lines: [], write(s) { this.lines.push(s); } };
      const log0 = console.log;
      PROGRESS.stream = all;
      console.log = (...x) => all.write(`${x.join(' ')}\n`);
      let code;
      try {
        code = await main(['--routes', man([{ id: 'slow', path: '/ok?pb_slow=390', ready: '#app' }]), '--base', base, '--out', path.join(tmp, id), '--timeout-ms', '400']);
        await new Promise((ok) => setTimeout(ok, 80));
      } finally {
        console.log = log0;
        PROGRESS.stream = null;
      }
      return { code, lines: all.lines };
    };
    const mr = await mainRun('piped-main');
    const mc = mr.lines.findIndex((l) => l.startsWith('capture: declared=2'));
    check('main stops the progress before the counts line: lines per shot and a heartbeat before it, the verdict last, nothing after it 80 ms on',
      mr.code === 0 && mc > 0 && loud(mr.lines.slice(0, mc).filter((l) => l.startsWith('progress')), ['slow__1280x800', 'slow__390x844'])
      && mr.lines.slice(mc).every((l) => !l.startsWith('progress: ')) && mr.lines[mr.lines.length - 1] === '=== GO ===\n', mr.lines);
    Object.assign(PROGRESS, savedProgress);

    // 7 · --boot-seed: the stack this run owns, through a synthetic launcher
    put('pages.json', PAGES);
    put('serve.cjs', `'use strict';\nconst answer = ${answer};\n(${serveMain})(require, process, answer);\n`);
    const launcher = put('launch.cjs', `'use strict';\n(${launcherMain})(require, process, __dirname);\n`);
    const port = await freePort();
    const bootBase = `http://127.0.0.1:${port}`;
    const boot = (startVerb, stopVerb, at = bootBase) => {
      const st = path.join(tmp, `stack${seq}.json`);
      stackFiles.push(st);
      const p = at.split(':').pop();
      const file = put(`b${seq++}.json`, { playwright: pwDir, boot: { base: at, deadline_s: 5,
        start: [process.execPath, launcher, startVerb, p, st], stop: [process.execPath, launcher, stopVerb, p, st] }, routes: [{ id: 'ok', path: '/ok', ready: '#app' }] });
      return { file, st, calls: () => (fs.existsSync(st) ? JSON.parse(fs.readFileSync(st, 'utf8')).calls : []) };
    };
    const own = (b, extra = {}) => runCapture({ routes: b.file, bases: [], bootSeed: true, task: 'SELFTEST', out: path.join(tmp, `own${seq++}`), viewports: '390x844', timeoutMs: 400, ...extra });
    const b1 = boot('start', 'stop');
    const o1 = await own(b1);
    const o1dir = path.join(tmp, `own${seq - 1}`);
    check('--boot-seed: start, capture against the stack it started, stop - GO', !o1.reason && !o1.fails.length && o1.counts.captured === 1, o1);
    check('the capture came from the owned stack', (pngInfo(o1dir, 'ok__390x844.png') || {}).server === 'owned', pngInfo(o1dir, 'ok__390x844.png'));
    check('start then stop, once each, both keyed by the task', b1.calls().join() === 'start:SELFTEST,stop:SELFTEST', b1.calls());
    check('the stack is quiet after the stop, and the run says it owned it',
      !(await answering(bootBase)) && o1.notes.some((x) => /started and stopped by this run/.test(x)), o1.notes);
    ({ srv: holder } = await serveFixture('holder'));
    const held = `http://127.0.0.1:${holder.address().port}`;
    const b2 = boot('start', 'stop', held);
    const o2 = await refusalOf(() => own(b2, { out: path.join(tmp, 'unwritten') }));
    check("PLANT the stack's base already answers: NOT RUN, the launcher never called, nothing written",
      (o2 || '').includes('NOT RUN (a stack this run did not start)') && b2.calls().length === 0 && !fs.existsSync(path.join(tmp, 'unwritten')), o2);
    check('the holder still answers after the refusal', await answering(held));
    const b3 = boot('start-fail', 'stop');
    const o3 = await own(b3);
    check('PLANT a start that fails after starting half the stack: NO-GO naming it, and the half stopped',
      !!o3.reason && /start command exited 3/.test(o3.fails.join(' ')) && b3.calls().join() === 'start-fail:SELFTEST,stop:SELFTEST' && !(await answering(bootBase)), o3);
    const b4 = boot('start', 'stop-noop');
    TUNE.graceMs = 300;
    const o4 = await own(b4);
    TUNE.graceMs = 3000;
    check('PLANT a stop that leaves the stack running: NO-GO, still answering after the stop', /still answers after the stop/.test(o4.fails.join(' ')), o4);
    for (const pid of JSON.parse(fs.readFileSync(b4.st, 'utf8')).pids) { try { process.kill(pid); } catch { /* gone */ } }
    await settle(bootBase, false, 3000);
    const b5 = boot('start', 'stop');
    const blocker = put('a-file', '');
    const o5 = await refusalOf(() => own(b5, { out: path.join(blocker, 'below-a-file') }));
    check('PLANT a capture that crashes mid-run: the stack it started is still stopped',
      !!o5 && b5.calls().join() === 'start:SELFTEST,stop:SELFTEST' && !(await answering(bootBase)), [o5, b5.calls()]);
    delete process.env.PB_TASK;
    const o6 = await refusalOf(() => own(boot('start', 'stop'), { task: undefined }));
    if (savedEnv.PB_TASK !== undefined) process.env.PB_TASK = savedEnv.PB_TASK;
    check('PLANT --boot-seed with no --task and no $PB_TASK: refused', /needs --task/.test(o6 || ''), o6);
    const o7 = await refusalOf(() => own(boot('start', 'stop'), { bases: [base] }));
    check('PLANT --boot-seed beside --base: refused', /two different stacks/.test(o7 || ''), o7);
    const b8 = boot('start', 'stop');
    const m8 = JSON.parse(fs.readFileSync(b8.file, 'utf8'));
    m8.routes[0].base = 'adm';
    const o8 = await refusalOf(() => own({ ...b8, file: put(`b${seq++}.json`, m8) }, { out: path.join(tmp, 'unwritten') }));
    check('PLANT a route naming a base under --boot-seed: refused (one stack), the launcher never called, nothing written',
      /--boot-seed starts one stack: a route names the base adm/.test(o8 || '') && b8.calls().length === 0 && !fs.existsSync(path.join(tmp, 'unwritten')), o8);

    // 8 · the command line: §A.5's flag interface, run as a child
    const cliMan = man([{ id: 'ok', path: '/ok', ready: '#app' }, { id: 'wide', path: '/wide', ready: '#app' }]);
    const cliOut = path.join(tmp, 'cli');
    const [c1r, c2r, c3r, c4r, c5r, c6r, c7r] = await Promise.all([
      childRun(['--routes', cliMan, '--base', base, '--out', cliOut, '--viewports', '1280x800,390x844'], {}, tmp),
      childRun(['--routes', cliMan, '--base', base, '--out', path.join(tmp, 'cli2'), '--viewports', '390x844', '--fail-on-overflow'], {}, tmp),
      childRun(['--routes', cliMan, '--base', base, '--out', path.join(tmp, 'cli3'), '--viewport', '390x844'], {}, tmp),
      childRun(['--routes', cliMan, '--base', base, '--out'], {}, tmp),
      childRun(['--routes', cliMan, '--base', base], {}, tmp),
      childRun(['-h'], {}, tmp),
      childRun(['--routes', cliMan, '--base', base, '--out', path.join(tmp, 'cli7'), '--only', 'ok', '--json'], {}, tmp),
    ]);
    const last = (r) => r.so.trim().split('\n').pop();
    check("§A.5's literal call: --routes --base --out --viewports -> GO, captions.json beside the PNGs; the four counts first as before, retried last",
      c1r.code === 0 && last(c1r) === '=== GO ===' && /^capture: declared=4 · captured=4 · failed=0 · overflow=1 · retried=0$/m.test(c1r.out)
      && JSON.parse(fs.readFileSync(path.join(cliOut, 'captions.json'), 'utf8')).length === 4, c1r.out);
    check('--fail-on-overflow on the command line: exit 1, NO-GO', c2r.code === 1 && /NO-GO: 1 capture\(s\) overflow/.test(last(c2r)), c2r.out);
    check('PLANT an unknown option (--viewport): exit 1, refused by name, nothing written',
      c3r.code === 1 && /unknown option --viewport /.test(c3r.out) && !fs.existsSync(path.join(tmp, 'cli3')), c3r.out);
    check('PLANT a value flag with no value (--out last): exit 1, refused', c4r.code === 1 && /--out needs a value/.test(c4r.out), c4r.out);
    check('PLANT no --out: exit 1, refused naming it', c5r.code === 1 && /--out <dir> is required/.test(c5r.out), c5r.out);
    check('-h: the usage, exit 0', c6r.code === 0 && ['--routes', '--base', '--out', '--viewports', '--fail-on-overflow', '--boot-seed', '--only', '--langs'].every((f) => c6r.out.includes(f)), c6r.out);
    let j = null;
    try { j = JSON.parse(c7r.out.trim()); } catch { /* checked below */ }
    check('--json: one JSON object, its verdict and counts - no progress line on either stream', c7r.code === 0 && j && j.verdict === 'GO' && j.counts.captured === 2, c7r.out);
    const pf = await childFile(['--routes', cliMan, '--base', base, '--out', path.join(tmp, 'cli8'), '--viewports', '1280x800,390x844'], path.join(tmp, 'cli8.log'), tmp);
    const pl = pf.out.split('\n').filter(Boolean);
    const shotAt = pl.map((l, i) => (/^progress: shot \S+ ok \d[^·]* · \d\/4 shots · elapsed \d[^·]* · ETA ~\d/.test(l) ? i : -1)).filter((i) => i >= 0);
    const countsAt = pl.findIndex((l) => l.startsWith('capture: declared=4'));
    check('the command line piped, both streams in one file: the start line, a progress line per shot, no stdout line per shot, the counts line and the verdict last',
      pf.code === 0 && /^capture 4 shot\(s\) at /.test(pl[0]) && shotAt.length === 4 && countsAt > Math.max(...shotAt)
      && !pl.some((l) => /^ {2}(ok {2}|FAIL) /.test(l)) && pl[pl.length - 1] === '=== GO ===' && !pf.out.includes('\r')
      && pl.slice(countsAt).every((l) => !l.startsWith('progress: ')), pf.out);

    // 9 · the consumer, when it sits beside this file: review_page.py reads the capture set as written
    const consumer = path.join(HERE, 'review_page.py');
    const py = process.env.PB_PYTHON || (process.platform === 'win32' ? 'python' : 'python3');
    const build = () => runCmd([py, consumer, 'build', '--images', cliOut, '--report', path.join(tmp, 'review1.md')], process.env, 60000);
    const rp0 = fs.existsSync(consumer) ? await build() : null;
    if (!rp0 || rp0.status === null) {
      notes.push(`consumer check NOT RUN (${rp0 ? `${py} ${rp0.why}` : `no ${shown(consumer)} beside the tool`})`);
    } else {
      check('review_page.py reads every capture, and shows none until the TV flags one',
        rp0.status === 1 && /captures 4 · flagged 0/.test(rp0.tail) && /nothing flagged/.test(rp0.tail), rp0.tail);
      const cj = path.join(cliOut, 'captions.json');
      const list = JSON.parse(fs.readFileSync(cj, 'utf8'));
      list.find((x) => x.id === 'wide__390x844').flag = true;
      list.find((x) => x.id === 'wide__390x844').note = 'wider than the phone';
      fs.writeFileSync(cj, JSON.stringify(list));
      const rp1 = await build();
      check('review_page.py builds its page once the TV flags a capture with its note', rp1.status === 0 && /flagged 1/.test(rp1.tail), rp1.tail);
    }

    TUNE.quietMs = saved.quietMs;
    if (a.live) await liveTier(a, tmp, check, { base, put, launcher, freePort, stackFiles, notes });
    else notes.push("live tier NOT RUN (--live: a real browser, through the project's Playwright)");
  } catch (e) {
    fails.push(`the selftest itself crashed: ${e && e.stack ? e.stack.split('\n').slice(0, 3).join(' | ') : e}`);
  } finally {
    Object.assign(TUNE, saved);
    Object.assign(PROGRESS, savedProgress);
    for (const [k, v] of Object.entries(savedEnv)) { if (v === undefined) delete process.env[k]; else process.env[k] = v; }
    for (const f of stackFiles) {
      let st = null;
      try { st = JSON.parse(fs.readFileSync(f, 'utf8')); } catch { continue; }
      if (await answering(`http://127.0.0.1:${st.port}`)) for (const pid of st.pids) { try { process.kill(pid); } catch { /* gone */ } }
    }
    for (const s of [srv, holder, second && second.srv]) if (s) await new Promise((done) => s.close(done));
    fs.rmSync(tmp, { recursive: true, force: true });
  }
  const counts = { checks: checks.length, failed: fails.length, plants, live: a.live ? 1 : 0, seconds: ((Date.now() - t0) / 1000).toFixed(2) };
  return verdict(a, 'selftest', counts, fails, notes);
}

/** --live: the same fixtures in a real browser, through the project's Playwright. */
async function liveTier(a, tmp, check, t) {
  const pwDir = a.playwright ? path.resolve(a.playwright) : ROOT;
  const { pw } = loadPlaywright(pwDir);
  check('live: the project\'s Playwright is on disk', !!pw, shown(pwDir));
  if (!pw) return;
  let n = 0;
  const man = (routes, extra = {}) => t.put(`live${n++}.json`, { playwright: pwDir, ...extra, routes });
  // One folder per capture, so no capture reads another's captions.json: the seven are independent and run
  // together; the checks read each one's own folder afterwards, in order.
  const outOf = (id) => path.join(tmp, `live-${id}`);
  const run = (id, routes, extra = {}, mextra = {}) => runCapture({ routes: man(routes, mextra), bases: [t.base], out: outOf(id), browser: a.browser, channel: a.channel, ...extra });
  const png = (id, f) => { const b = fs.readFileSync(path.join(outOf(id), f)); return b.subarray(0, 8).toString('hex') === '89504e470d0a1a0a' ? b : null; };
  const captions = (id) => JSON.parse(fs.readFileSync(path.join(outOf(id), 'captions.json'), 'utf8'));
  const okRoute = { id: 'ok', path: '/ok', ready: '#app', states: [{ id: 'base' }, { id: 'open', actions: [{ click: '#more' }, { wait: '#panel' }] }] };
  const port = await t.freePort();
  const st = path.join(tmp, 'live-stack.json');
  t.stackFiles.push(st);
  const bootFile = t.put('live-boot.json', { playwright: pwDir, boot: { base: `http://127.0.0.1:${port}`, deadline_s: 10,
    start: [process.execPath, t.launcher, 'start', String(port), st], stop: [process.execPath, t.launcher, 'stop', String(port), st] },
  routes: [{ id: 'ok', path: '/ok', ready: '#app' }] });
  const ids = ['ok', 'three', 'over', 'dead', 'blank', 'nope', 'own'];
  const all = await Promise.all([
    run('ok', [okRoute], { viewports: '390x844' }, { lang_key: 'pb.lang', langs: ['en', 'fr'] }),
    run('three', [{ id: 'wide', path: '/wide', ready: '#app' }, { id: 'clipped', path: '/clipped', ready: '#long' }, { id: 'stacked', path: '/stacked', ready: '#front' }]),
    run('over', [{ id: 'clipped', path: '/clipped', ready: '#long' }], { failOnOverflow: true }),
    run('dead', [{ id: 'dead', path: '/dead', ready: '#app' }], { timeoutMs: 3000, viewports: '390x844' }),
    run('blank', [{ id: 'blank', path: '/blank', ready: 'body' }], { timeoutMs: 3000, viewports: '390x844' }),
    run('nope', [{ id: 'nope', path: '/ok', ready: '#nothing-here' }], { timeoutMs: 3000, viewports: '390x844' }),
    runCapture({ routes: bootFile, bases: [], bootSeed: true, task: 'SELFTEST', out: outOf('own'), viewports: '390x844', browser: a.browser, channel: a.channel }),
  ]);
  const [r, , over, dead, blank, never, b] = all;
  const retried = all.reduce((k, x) => k + (x.counts.retried || 0), 0);
  if (retried) t.notes.push(`live: ${retried} screenshot(s) taken again once after Unable to capture screenshot`);
  const foreign = ids.flatMap((id) => {
    if (!fs.existsSync(path.join(outOf(id), 'captions.json'))) return [`${id}: no captions.json`];
    const named = new Set(captions(id).map((x) => x.file));
    return fs.readdirSync(outOf(id)).filter((f) => f.endsWith('.png') && !named.has(f)).map((f) => `${id}/${f}`);
  });
  check('PLANT live: the seven captures run together, each folder holding only the PNGs its own captions.json names', !foreign.length, foreign);
  const caps = captions('ok');
  check('live: 4 real PNGs (2 states x 2 languages) and captions.json matches the folder',
    !r.reason && r.counts.captured === 4 && caps.length === 4 && caps.every((x) => png('ok', x.file)), r);
  check("live: the state's actions really ran (its PNG differs from the base state's)",
    !png('ok', 'ok__base__en__390x844.png').equals(png('ok', 'ok__open__en__390x844.png')));
  check('live: the language reached the page (the two languages\' PNGs differ)',
    !png('ok', 'ok__base__en__390x844.png').equals(png('ok', 'ok__base__fr__390x844.png')));
  const c = Object.fromEntries(captions('three').map((x) => [x.id, x]));
  check('live: the document metric - wide overflows at 390, not at 1280', c['wide__390x844'].overflow_doc === true && c['wide__1280x800'].overflow === false, c);
  check('PLANT live: a clipping container with a wider child - the document metric misses it, the element one flags it',
    c['clipped__1280x800'].overflow_doc === false && c['clipped__1280x800'].overflow_px > 600 && c['clipped__1280x800'].overflow_at === 'p#long', c['clipped__1280x800']);
  check('live: an aria-hidden stacked screen and a row that scrolls sideways are not overflow',
    c['stacked__1280x800'].overflow === false && c['stacked__390x844'].overflow === false, [c['stacked__1280x800'], c['stacked__390x844']]);
  check('live: --fail-on-overflow turns it NO-GO', /overflow/.test(over.reason || ''), over);
  check('PLANT live: a dead path that RENDERS a 404 page: NO-GO on the status alone', dead.counts.captured === 0 && /HTTP 404/.test(dead.fails.join(' ')), dead.fails);
  check('PLANT live: a page that renders BLANK: NO-GO', blank.counts.captured === 0 && /BLANK/.test(blank.fails.join(' ')), blank.fails);
  check('PLANT live: a ready selector that never appears: NO-GO', never.counts.captured === 0 && !!never.reason, never.fails);
  check('live: --boot-seed starts the stack, captures it in a real browser, stops it', !b.reason && b.counts.captured === 1
    && !(await answering(`http://127.0.0.1:${port}`)), b);
}

// ------------------------------------------------------------------ main

async function main(argv) {
  let a;
  try {
    a = parseArgs(argv);
  } catch (e) {
    if (!(e instanceof Refuse)) throw e;
    return verdict({ json: argv.includes('--json') }, 'capture', { declared: 0, captured: 0, failed: 0 }, [], [], `${e.message} - see -h`);
  }
  if (a.help) {
    console.log(USAGE);
    return 0;
  }
  try {
    if (a.cmd === 'selftest') return await selftest(a);
    if (a.cmd === 'browsers') return cmdBrowsers(a);
    const prog = progressFor(a);
    let r;
    try {
      r = await runCapture(a, a.json ? () => {} : (s) => console.log(shown(s)), prog);
    } finally {
      prog.stop();                               // before the counts line: no progress line after it, a crash included
    }
    return verdict(a, 'capture', r.counts, r.fails, r.notes, r.reason);
  } catch (e) {
    if (e instanceof Refuse) return verdict(a, a.cmd, { declared: 0, captured: 0, failed: 0 }, [], [], e.message);
    process.stderr.write(`${e && e.stack ? e.stack : e}\n`);
    return verdict(a, a.cmd, { declared: 0, captured: 0, failed: 0 }, [], [], `crashed: ${String((e && e.message) || e).split('\n')[0]}`);
  }
}

process.exitCode = await main(process.argv.slice(2));
