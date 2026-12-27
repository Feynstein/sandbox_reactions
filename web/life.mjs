#!/usr/bin/env node
/* web/life.mjs - plays a preset's life in the browser and reads it (m1_contrat.md §3.3, G-LIFE). Project code, M1-T5b.
 *
 *   node web/life.mjs --preset <sun|massive|giant> [--minutes <n>, 60] [--base <url>, http://127.0.0.1:47840] [--log <file>]
 *
 * Opens `/?preset=<p>&rung=0&slowdown=off` in the box's Chrome with web/smoke.mjs's launch (M0 §6.2.3: headless, never
 * `--no-sandbox`; SR_CHROME overrides the executable) on a server already up (`launch.py start web`): this file starts and
 * stops none. It prints Chrome's version, both adapters and whether Chrome holds the page visible, then every 5 s one line
 * read from the page's own attributes (§3.1), on screen and in --log (rewritten by each run). It stops at the first of: an
 * ending, --minutes from the page's "ready", srState "error", srStep not rising for 60 s.
 * Ends in `ending <id> after <wall time>` and `=== GO ===` (exit 0) only when an ending was read, else in
 * `=== NO-GO: <reason> ===` (exit 1).
 */
import { createRequire } from 'node:module';
import fs from 'node:fs';
import path from 'node:path';

const PRESETS = ['sun', 'massive', 'giant'];
const READY_S = 60;   // from the page's load to srState "ready" and its first srStep
const LINE_S = 5;     // one life line
const STAND_S = 60;   // srStep not rising for this long ends the run
const ANSWER_S = 10;  // a page that answers no read in this long gives none this turn
const USAGE = `usage: node web/life.mjs --preset <${PRESETS.join('|')}> [--minutes <n>] [--base <url>] [--log <file>]`;

let log = null;
const say = (line) => {
  console.log(line);
  if (log) fs.appendFileSync(log, `${line}\n`);
};
// The verdict stays one line: a multi-line reason (playwright's call log) prints its tail first, as log lines.
const nogo = (why) => {
  const [head, ...rest] = String(why).split(/\r?\n/);
  for (const line of rest) if (line.trim()) say(line);
  say(`=== NO-GO: ${head.trim()} ===`);
  process.exit(1);
};

const opts = { preset: null, minutes: '60', base: 'http://127.0.0.1:47840', log: null };
const args = process.argv.slice(2);
for (let i = 0; i < args.length; i += 2) {
  const key = args[i].replace(/^--/, '');
  if (!args[i].startsWith('--') || !Object.hasOwn(opts, key) || args[i + 1] === undefined) nogo(USAGE);
  opts[key] = args[i + 1];
}
const minutes = Number(opts.minutes);
if (!PRESETS.includes(opts.preset) || !(minutes > 0)) nogo(USAGE);
if (opts.log) {
  fs.mkdirSync(path.dirname(path.resolve(opts.log)), { recursive: true });
  fs.writeFileSync(opts.log, '');
  log = opts.log;
}

let chromium;
try {
  ({ chromium } = createRequire(import.meta.url)('playwright-core'));
} catch (e) {
  nogo('playwright-core is not installed (npm ci in web/)');
}

const win = process.platform === 'win32';
const chrome = process.env.SR_CHROME || (win ? 'C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe' : '/usr/bin/google-chrome');
if (!fs.existsSync(chrome)) nogo(`Chrome not found at ${chrome} (contract §6.2.3)`);
const chromeArgs = win
  ? ['--headless=new', '--enable-unsafe-webgpu']
  : ['--headless=new', '--use-angle=vulkan', '--enable-features=Vulkan', '--disable-vulkan-surface', '--enable-unsafe-webgpu'];

const wall = (s) => {
  if (s < 60) return `${Math.round(s)} s`;
  const m = Math.round(s / 60);
  return m < 60 ? `${m} min` : `${Math.floor(m / 60)} h ${String(m % 60).padStart(2, '0')} min`;
};
const yesNo = (v) => (v ? 'yes' : 'no');
const within = (promise, ms) => {
  let timer;
  return Promise.race([promise, new Promise((done) => { timer = setTimeout(done, ms, null); })]).finally(() => clearTimeout(timer));
};

const url = `${opts.base.replace(/\/$/, '')}/?preset=${opts.preset}&rung=0&slowdown=off`;
let browser;
let ending = null;
let verdict;
try {
  browser = await chromium.launch({ executablePath: chrome, headless: true, args: chromeArgs, chromiumSandbox: true });
  say(`web life ${opts.preset}: ${chrome} (${browser.version()}) on ${process.platform}, flags ${chromeArgs.join(' ')}, ${url}`);
  const page = await browser.newPage();
  let problems = 0;
  const problem = (text) => { if (++problems <= 10) say(`page: ${text.split('\n')[0].slice(0, 200)}`); };
  page.on('pageerror', (e) => problem(`pageerror: ${e}`));
  page.on('console', (m) => { if (m.type() === 'error') problem(`console.error: ${m.text()}`); });
  const resp = await page.goto(url, { waitUntil: 'domcontentloaded', timeout: READY_S * 1000 });
  if (!resp || !resp.ok()) throw new Error(`GET ${url} answered ${resp ? resp.status() : 'nothing'}`);

  const read = () => page.evaluate(() => {
    const d = document.body.dataset;
    return { state: d.srState ?? '(unset)', error: d.srError ?? d.srErrorDetail ?? null, adapter: d.srAdapter ?? null,
             step: d.srStep, time: d.srTime, fps: d.srFps, stage: d.srStage ?? '', ending: d.srEnding ?? '',
             visible: document.visibilityState === 'visible' };
  });
  const failed = (r) => r.error ?? `srState "${r.state}"`;
  try {
    await page.waitForFunction(() => {
      const d = document.body.dataset;
      return d.srState === 'error' || d.srState === 'no-webgpu' || (d.srState === 'ready' && d.srStep !== undefined);
    }, null, { timeout: READY_S * 1000, polling: 100 });
  } catch (e) {
    throw new Error(`srState is "${(await read()).state}" after ${READY_S} s; never "ready" with a step`);
  }
  const first = await read();
  if (first.state !== 'ready') throw new Error(failed(first));
  const ready = Date.now();

  if (first.adapter) say(`SR-ADAPTER ${first.adapter}`);
  // wgpu on the web reads little of the adapter (Chrome hides it), so Chrome's own answer is recorded too.
  const a = await page.evaluate(async () => {
    try {
      const got = await navigator.gpu.requestAdapter({ powerPreference: 'high-performance' });
      if (!got) return null;
      const i = got.info ?? {};
      return { fallback: !!got.isFallbackAdapter, vendor: i.vendor ?? '', architecture: i.architecture ?? '', device: i.device ?? '', description: i.description ?? '' };
    } catch (e) { return null; }
  });
  say(a ? `SR-CHROME-ADAPTER vendor=${a.vendor} architecture=${a.architecture} device=${a.device} description=${a.description} fallback=${a.fallback}`
        : 'SR-CHROME-ADAPTER none');
  say(`visible ${yesNo(first.visible)}`);

  let last = first;
  let roseAt = 0;
  let due = LINE_S;
  for (;;) {
    await page.waitForTimeout(500);
    const r = await within(read(), ANSWER_S * 1000);
    const t = (Date.now() - ready) / 1000;
    if (r) {
      if (Number(r.step) > Number(last.step)) roseAt = t;
      last = r;
    }
    let done = true;
    if (r?.ending) ending = r.ending;
    else if (r?.state === 'error') verdict = failed(r);
    else if (t - roseAt >= STAND_S) verdict = `the step stands at ${last.step}`;
    else if (t >= minutes * 60) verdict = `no ending in ${minutes} min`;
    else done = false;
    if (r && (done || t >= due)) {
      say(`life ${t.toFixed(1)} step=${r.step} time=${r.time} fps=${r.fps} stage=${r.stage} ending=${r.ending || '-'} visible=${yesNo(r.visible)}`);
      while (due <= t) due += LINE_S;
    }
    if (ending) say(`ending ${ending} after ${wall(t)}`);
    if (done) break;
  }
} catch (e) {
  verdict = e.message || String(e);
} finally {
  await browser?.close();
}
if (verdict || !ending) nogo(verdict ?? 'no ending was read');
say('=== GO ===');
