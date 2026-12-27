#!/usr/bin/env node
/* web/smoke.mjs - the web smoke (G-WEB; m0_contrat.md §5.4, §6.2.3). Project code, M0-T15.
 *
 *   node web/smoke.mjs <ready|no-webgpu|preset|calibration|life-start> [--base http://127.0.0.1:47840] [--timeout-s 30]
 *
 * Launches the box's installed Chrome through playwright-core, headless, with §6.2.3's flags (never `--no-sandbox`):
 *   linux-pc   /usr/bin/google-chrome   --headless=new --use-angle=vulkan --enable-features=Vulkan
 *                                       --disable-vulkan-surface --enable-unsafe-webgpu
 *   win-laptop C:\Program Files\Google\Chrome\Application\chrome.exe   --headless=new --enable-unsafe-webgpu
 * playwright-core appends `--no-sandbox` unless `chromiumSandbox` is on, so the launch turns it on and every case reads
 * the launched Chrome's command line back from chrome://version: `sandbox: on` in the log, or NO-GO naming `--no-sandbox`
 * (M0-D17). SR_CHROME overrides the executable. The page is served by `launch.py start web` (tools/pb/launch.json), never by this file.
 * Cases (the `web` scope's, tests/web/check.sh):
 *   ready      `/` sets document.body.dataset.srState to "ready" within 30 s (srError, "error" or "no-webgpu" ends it early);
 *              srAdapter is printed as `SR-ADAPTER <description>`, and a software adapter is named in a NOTE (it reaches
 *              "ready" without proving the GPU path).
 *   preset     `/?preset=sun&steps=200` reaches "ready" within 30 s and the dropped star is drawn (M0-T94; M0-D144): the
 *              100 x 100 px at the world's centre (srWorld, the app's own report of the world's place) hold opaque pixels more
 *              than 2 levels off bg.space #05070D on a channel (egui-wgpu's dither moves an empty world by 1) while the
 *              world's two corners read bg.space (±1, opaque), so a read that sees nothing of the frame cannot pass. The page is 1760 x 940 (the desktop's window) so the 800 x 800 world lies whole on the canvas; a corner off the image is a NO-GO naming it (M0-D219). The pixels come from the canvas's own image (`toDataURL`): a Chrome
 *              screenshot reads none of the WebGPU canvas under §6.2.3's flags (M0-D144 measured it all transparent).
 *   no-webgpu  `/?no-webgpu=1` sets srState "no-webgpu", shows the three web.no_webgpu_* texts exactly as
 *              crates/sr-app/src/strings.rs holds them (G-STR keeps that file equal to §4.1) and never fetches the wasm.
 *   calibration `/?calibration=stale` (§3.5's test hook, M0-D207) sets srState "error" within 30 s, srError and the page's
 *              line exactly `error.calibration` as strings.rs holds it, never `error.no_adapter`, and srErrorDetail the engine's
 *              `SR-ERROR calibration …` line: a calibration the engine refuses is shown as itself (§4.8). The hook makes
 *              the embedded calibration's world 1x1, so the case holds on a fresh calibration as on a stale one.
 *   life-start `/?preset=sun&rung=0&slowdown=off` (m1_contrat.md §3.1, §3.2; G-LIFE) reaches srStage "main_sequence" within
 *              120 s of the page's "ready"; srStep, read twice 5 s apart, has risen; srTime has 3 decimals, srFps is a whole
 *              number and srEnding is empty. Then `/?slowdown=on` sets srState "error", srError naming the parameter.
 * The way back to Tykun Games (m1_contrat.md §4.3; G-HOME) rides in `preset` and `no-webgpu`, whose pages are served under
 * /sandbox-reactions/v1/ as the site serves them (Playwright answers those paths from the server's root, and `/` itself with a
 * stub): the address is read, never a page's load. `preset`: over the dropped star the bar's button (srHome) opens the dialog,
 * «Cancel» (srStay) keeps the star, «Leave» (srLeave) lands on `/`; a second, empty world lands there with no dialog.
 * `no-webgpu`: the page's plain link lands on `/`.
 * Ends in `=== GO ===` (exit 0) or `=== NO-GO: <reason> ===` (exit 1).
 */
import { createRequire } from 'node:module';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const HERE = path.dirname(fileURLToPath(import.meta.url));
const ROOT = path.resolve(HERE, '..');
const CASES = ['ready', 'no-webgpu', 'preset', 'calibration', 'life-start'];
const LIFE_S = 120; // G-LIFE's budget, from "ready" to the first light
const SUB = '/sandbox-reactions/v1/'; // where the site serves a build of the game (G-HOME)

const args = process.argv.slice(2);
const flag = (name, dflt) => { const i = args.indexOf(name); return i >= 0 && args[i + 1] ? args[i + 1] : dflt; };
const kase = args.find((a, i) => !a.startsWith('--') && !(i > 0 && args[i - 1].startsWith('--')));
const base = flag('--base', 'http://127.0.0.1:47840').replace(/\/$/, '');
const timeoutMs = Number(flag('--timeout-s', '30')) * 1000;

// The verdict stays one line (verify.py reads it): a multi-line reason (playwright's call log) prints its tail first, as log lines.
const nogo = (why) => {
  const [head, ...rest] = String(why).split(/\r?\n/);
  for (const line of rest) if (line.trim()) console.log(line);
  console.log(`=== NO-GO: ${head.trim()} ===`);
  process.exit(1);
};
if (!CASES.includes(kase)) nogo(`usage: node web/smoke.mjs <${CASES.join('|')}> [--base <url>] [--timeout-s <n>]`);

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

// The texts come from the string table G-STR holds equal to §4.1.
function stringText(key) {
  const src = fs.readFileSync(path.join(ROOT, 'crates', 'sr-app', 'src', 'strings.rs'), 'utf8');
  const m = src.match(new RegExp(`\\("${key.replace('.', '\\.')}",\\s*"([^"]*)"\\)`));
  if (!m) nogo(`crates/sr-app/src/strings.rs has no ${key}`);
  return m[1];
}
function noWebgpuTexts() {
  return { title: stringText('web.no_webgpu_title'), body: stringText('web.no_webgpu_body'), browsers: stringText('web.no_webgpu_browsers') };
}

// G-HOME: the server has the game at its root and no site, so the page is served under SUB from here, and `/` is a stub.
async function serveAsTheSite(page) {
  await page.route((u) => u.pathname.startsWith(SUB), async (route) => {
    const u = new URL(route.request().url());
    const answer = await route.fetch({ url: `${base}/${u.pathname.slice(SUB.length)}${u.search}` });
    await route.fulfill({ response: answer });
  });
  await page.route((u) => u.href === `${base}/`, (route) => route.fulfill({ contentType: 'text/html', body: '<!doctype html><title>the main page</title>' }));
}
async function landsHome(page, how) {
  try {
    await page.waitForURL((u) => u.href === `${base}/`, { timeout: timeoutMs, waitUntil: 'commit' });
  } catch (e) {
    throw new Error(`${how}: the address is ${page.url()}, not ${base}/`);
  }
  console.log(`SR-HOME ${how}: ${page.url()}`);
}
// A button on the canvas, where the app says it is drawn (m1_contrat.md §3.1): pressed and released a frame or more apart.
async function pressDrawn(page, key) {
  try {
    await page.waitForFunction((k) => document.body.dataset[k], key, { timeout: timeoutMs, polling: 100 });
  } catch (e) {
    throw new Error(`the page never said where ${key} is (at ${page.url()})`);
  }
  await page.waitForTimeout(300); // a dialog's first frame only measures it
  const [x, y, w, h] = (await page.evaluate((k) => document.body.dataset[k], key)).split(' ').map(Number);
  await page.mouse.move(x + w / 2, y + h / 2);
  await page.waitForTimeout(100);
  await page.mouse.down();
  await page.waitForTimeout(100);
  await page.mouse.up();
}

const browser = await chromium.launch({ executablePath: chrome, headless: true, args: chromeArgs, chromiumSandbox: true });
let verdict;
try {
  const version = browser.version();
  console.log(`web smoke ${kase}: ${chrome} (${version}) on ${process.platform}, flags ${chromeArgs.join(' ')}, ${base}`);
  // §6.2.3 leaves `--no-sandbox` out: the smoke proves WebGPU in the browser a player runs, so Chrome's own command line decides.
  const probe = await browser.newPage();
  await probe.goto('chrome://version');
  const cmdline = await probe.evaluate(() => document.querySelector('#command_line')?.textContent ?? null);
  await probe.close();
  if (cmdline === null) throw new Error('chrome://version shows no #command_line: the sandbox state cannot be read');
  const sandboxOff = /(^|\s)--no-sandbox(\s|$)/.test(cmdline);
  console.log(`sandbox: ${sandboxOff ? 'OFF (--no-sandbox in' : 'on (--no-sandbox absent from'} Chrome's command line)`);
  if (sandboxOff) throw new Error('Chrome runs with --no-sandbox, which contract §6.2.3 leaves out (playwright-core adds it unless chromiumSandbox is on)');
  // The preset case's page is the desktop's window (1760 x 940, §4.2): the 800 x 800 world at z = 1 lies whole on the canvas
  // between the bars, so the two corner samples read the world's own corners (M0-D219; at 1280 x 720 it overflows by 148 px).
  const page = await browser.newPage(kase === 'preset' ? { viewport: { width: 1760, height: 940 } } : {});
  const fetched = [];
  const problems = [];
  page.on('request', (r) => fetched.push(new URL(r.url()).pathname));
  page.on('pageerror', (e) => problems.push(`pageerror: ${String(e).split('\n')[0]}`));
  page.on('console', (m) => { if (m.type() === 'error' || m.type() === 'warning') problems.push(`console.${m.type()}: ${m.text().split('\n')[0].slice(0, 200)}`); });
  page.on('requestfailed', (r) => problems.push(`requestfailed: ${new URL(r.url()).pathname} ${r.failure()?.errorText ?? ''}`));
  page.on('response', (r) => { if (r.status() >= 400) problems.push(`HTTP ${r.status()}: ${new URL(r.url()).pathname}`); });
  const states = kase === 'no-webgpu' ? ['no-webgpu', 'ready', 'error'] : kase === 'calibration' ? ['error', 'ready', 'no-webgpu'] : ['ready', 'error', 'no-webgpu'];
  if (kase === 'preset' || kase === 'no-webgpu') await serveAsTheSite(page);
  const url = { ready: `${base}/`, preset: `${base}${SUB}?preset=sun&steps=200`, 'no-webgpu': `${base}${SUB}?no-webgpu=1`, calibration: `${base}/?calibration=stale`,
                'life-start': `${base}/?preset=sun&rung=0&slowdown=off` }[kase];
  const resp = await page.goto(url, { waitUntil: 'domcontentloaded', timeout: timeoutMs });
  if (!resp || !resp.ok()) throw new Error(`GET ${url} answered ${resp ? resp.status() : 'nothing'}`);
  const started = Date.now();
  let state;
  try {
    await page.waitForFunction((s) => s.includes(document.body.dataset.srState), states, { timeout: timeoutMs, polling: 100 });
    state = await page.evaluate(() => document.body.dataset.srState);
  } catch (e) {
    state = await page.evaluate(() => document.body.dataset.srState ?? '(unset)');
    throw new Error(`srState is "${state}" after ${timeoutMs / 1000} s; never ${states[0]}${problems.length ? ' - ' + problems.join(' | ') : ''}`);
  }
  const took = ((Date.now() - started) / 1000).toFixed(1);
  const info = await page.evaluate(() => ({
    adapter: document.body.dataset.srAdapter ?? null, error: document.body.dataset.srError ?? document.body.dataset.srErrorDetail ?? null,
  }));
  if (info.adapter) console.log(`SR-ADAPTER ${info.adapter}`);
  // wgpu on the web reads little of the adapter (Chrome hides it), so Chrome's own answer is recorded too.
  const chromeAdapter = await page.evaluate(async () => {
    try {
      const a = await navigator.gpu.requestAdapter({ powerPreference: 'high-performance' });
      if (!a) return null;
      const i = a.info ?? {};
      return { fallback: !!a.isFallbackAdapter, vendor: i.vendor ?? '', architecture: i.architecture ?? '', device: i.device ?? '', description: i.description ?? '' };
    } catch (e) { return null; }
  });
  if (chromeAdapter) {
    console.log(`SR-CHROME-ADAPTER vendor=${chromeAdapter.vendor} architecture=${chromeAdapter.architecture} device=${chromeAdapter.device} description=${chromeAdapter.description} fallback=${chromeAdapter.fallback}`);
  }

  if (kase === 'calibration') {
    // §4.8 [M0-D207]: the refusal is the page's own text, the engine's line beside it; the error's console.error is expected.
    const want = stringText('error.calibration');
    const adapterText = stringText('error.no_adapter');
    const got = await page.evaluate(() => ({
      error: document.body.dataset.srError ?? null, detail: document.body.dataset.srErrorDetail ?? null,
      line: document.getElementById('sr-loading')?.textContent ?? null, lineHidden: document.getElementById('sr-loading')?.hidden ?? null,
    }));
    console.log(`calibration: srState "${state}" after ${took} s; srError ${JSON.stringify(got.error)}; srErrorDetail ${JSON.stringify(got.detail)}`);
    const bad = [];
    if (state !== 'error') bad.push(`srState "${state}", not "error"`);
    if (got.error === adapterText) bad.push('srError is error.no_adapter: the refused calibration reads as a missing graphics card');
    else if (got.error !== want) bad.push(`srError ${JSON.stringify(got.error)} is not error.calibration`);
    if (got.line !== want || got.lineHidden) bad.push(`the page's line ${JSON.stringify(got.line)}${got.lineHidden ? ' (hidden)' : ''} is not error.calibration, shown`);
    if (!got.detail || !got.detail.startsWith('SR-ERROR calibration')) bad.push(`srErrorDetail ${JSON.stringify(got.detail)} is not the engine's SR-ERROR calibration line`);
    if (bad.length) throw new Error(bad.join('; '));
  } else if (kase !== 'no-webgpu') {
    if (state !== 'ready') throw new Error(`srState "${state}"${info.error ? ` (${info.error})` : ''} - not "ready"${problems.length ? '; ' + problems.join(' | ') : ''}`);
    if (!info.adapter) throw new Error('srState "ready" but srAdapter is not set');
    const named = `${info.adapter} ${chromeAdapter ? Object.values(chromeAdapter).join(' ') : ''}`;
    if (!chromeAdapter || chromeAdapter.fallback || /swiftshader|llvmpipe|software|basic render|warp/i.test(named)) {
      console.log(`NOTE the adapter reads as software or unknown (${named.trim()}): "ready" does not prove the GPU path`);
    }
    console.log(`${kase}: srState "ready" after ${took} s`);
    if (kase === 'life-start') {
      // G-LIFE (m1_contrat.md §3.1): the Sun-like preset at Max lights, and the page says so.
      const read = () => page.evaluate(() => {
        const d = document.body.dataset;
        return { state: d.srState, step: d.srStep, time: d.srTime, fps: d.srFps, stage: d.srStage, ending: d.srEnding };
      });
      const said = (a) => `step=${a.step} time=${a.time} fps=${a.fps} stage=${a.stage} ending=${a.ending === '' ? '-' : a.ending}`;
      const dropped = Date.now();
      try {
        await page.waitForFunction(() => document.body.dataset.srStage === 'main_sequence' || document.body.dataset.srState === 'error',
                                   null, { timeout: LIFE_S * 1000, polling: 500 });
      } catch (e) {
        throw new Error(`srStage never read main_sequence in ${LIFE_S} s: ${said(await read())}`);
      }
      const first = await read();
      console.log(`SR-LIFE ${((Date.now() - dropped) / 1000).toFixed(1)} s after "ready": ${said(first)}`);
      await page.waitForTimeout(5000);
      const second = await read();
      console.log(`SR-LIFE 5 s on: ${said(second)}`);
      const bad = [];
      if (second.state !== 'ready') bad.push(`srState "${second.state}", not "ready"`);
      if (first.stage !== 'main_sequence') bad.push(`srStage "${first.stage}", not main_sequence`);
      if (![first.step, second.step].every((v) => /^\d+$/.test(v ?? ''))) bad.push(`srStep "${first.step}" then "${second.step}": not whole numbers`);
      else if (Number(second.step) <= Number(first.step)) bad.push(`srStep did not rise in 5 s (${first.step}, then ${second.step})`);
      if (!/^\d+\.\d{3}$/.test(second.time ?? '')) bad.push(`srTime "${second.time}" is not a time with 3 decimals`);
      if (!/^\d+$/.test(second.fps ?? '')) bad.push(`srFps "${second.fps}" is not a whole number`);
      if (second.ending !== '') bad.push(`srEnding "${second.ending}" on the main sequence, not empty`);
      if (bad.length) throw new Error(bad.join('; '));
      // §3.2: any other value of the parameter is an error that names it. The star's page goes first: one device at a time.
      await page.close();
      const other = await browser.newPage();
      await other.goto(`${base}/?slowdown=on`, { waitUntil: 'domcontentloaded', timeout: timeoutMs });
      await other.waitForFunction(() => ['error', 'ready'].includes(document.body.dataset.srState), null, { timeout: timeoutMs, polling: 100 });
      const got = await other.evaluate(() => ({ state: document.body.dataset.srState, error: document.body.dataset.srError ?? '' }));
      console.log(`slowdown=on: srState "${got.state}"; srError ${JSON.stringify(got.error)}`);
      if (got.state !== 'error' || !got.error.includes('slowdown=on')) throw new Error(`?slowdown=on is not an error naming the parameter: srState "${got.state}", srError ${JSON.stringify(got.error)}`);
    }
    if (kase === 'preset') {
      // The 200 steps run after "ready": read the canvas's own image (toDataURL, decoded in the page) at the world's centre
      // until a pixel there is drawn off bg.space, up to the case's timeout. The world's corners must read bg.space exactly:
      // they prove the read sees the app's frame (an unread canvas is transparent black, which differs from bg.space too).
      const sample = () => page.evaluate(async () => {
        const world = (document.body.dataset.srWorld ?? '').split(' ').map(Number);
        if (world.length !== 4 || world.some((v) => !Number.isFinite(v))) return { error: `srWorld is "${document.body.dataset.srWorld ?? '(unset)'}"` };
        const canvas = document.getElementById('sr-canvas');
        const r = canvas.getBoundingClientRect();
        const [sx, sy] = [canvas.width / r.width, canvas.height / r.height];
        const bmp = await createImageBitmap(await (await fetch(canvas.toDataURL('image/png'))).blob());
        const cv = new OffscreenCanvas(bmp.width, bmp.height);
        const ctx = cv.getContext('2d');
        ctx.drawImage(bmp, 0, 0);
        const [x, y, w, h] = world;
        const at = (px, py) => Array.from(ctx.getImageData(Math.floor(px * sx), Math.floor(py * sy), 1, 1).data);
        // egui-wgpu dithers what it draws: an empty world reads bg.space give or take 1 level a channel (M0-D144 measured ≤ 1).
        const off = (p) => Math.max(Math.abs(p[0] - 0x05), Math.abs(p[1] - 0x07), Math.abs(p[2] - 0x0d));
        const bg = (p) => p[3] === 0xff && off(p) <= 1;
        // A corner off the canvas's image reads transparent black from getImageData, not a blind canvas: refuse it by name (M0-D219).
        const [wx0, wy0, wx1, wy1] = [x + 2, y + 2, x + w - 3, y + h - 3];
        if ([wx0, wx1].some((v) => v < 0 || v * sx >= bmp.width) || [wy0, wy1].some((v) => v < 0 || v * sy >= bmp.height)) {
          return { error: `the world ${world.join(' ')} (CSS px) does not lie whole on the ${bmp.width}x${bmp.height} canvas image: a corner sample would fall off it` };
        }
        const corners = [at(wx0, wy0), at(wx1, wy1)];
        const cx = Math.round((x + w / 2) * sx - 50), cy = Math.round((y + h / 2) * sy - 50);
        if (cx < 0 || cy < 0 || cx + 100 > bmp.width || cy + 100 > bmp.height) return { error: `the world's centre clip (${cx}, ${cy}) falls off the ${bmp.width}x${bmp.height} image` };
        const d = ctx.getImageData(cx, cy, 100, 100).data;
        let drawn = 0;
        for (let i = 0; i < d.length; i += 4) {
          if (d[i + 3] === 0xff && off(d.subarray(i, i + 4)) > 2) drawn++;
        }
        return { world: world.join(' '), image: `${bmp.width}x${bmp.height}`, cx, cy, drawn, cornersBg: corners.filter(bg).length,
                 corners: corners.map((p) => p.map((v) => v.toString(16).padStart(2, '0')).join('')).join(' ') };
      });
      const until = Date.now() + timeoutMs;
      let px = await sample();
      while (!px.error && px.drawn === 0 && Date.now() < until) { await page.waitForTimeout(500); px = await sample(); }
      if (px.error) throw new Error(px.error);
      console.log(`SR-PIXELS world ${px.world} (CSS px), canvas image ${px.image}: ${px.drawn} of the 100x100 at the world's centre (${px.cx}, ${px.cy}) drawn off bg.space #05070D (more than 2 levels); world corners ${px.corners} (${px.cornersBg}/2 bg.space, ±1)`);
      if (px.cornersBg !== 2) throw new Error(`the world's corners read ${px.corners}, not bg.space: the canvas's image is not the app's frame`);
      if (px.drawn === 0) throw new Error('no pixel of the 100 x 100 at the world\'s centre is drawn off bg.space: the preset\'s star is not on the canvas');
      // G-HOME: over the star the button asks; Cancel keeps it; «Leave» lands on `/`.
      await pressDrawn(page, 'srHome');
      await pressDrawn(page, 'srStay');
      await page.waitForFunction(() => !document.body.dataset.srStay, null, { timeout: timeoutMs, polling: 100 });
      await page.waitForTimeout(500);
      const kept = await sample();
      if (page.url() !== url || kept.error || kept.drawn === 0) {
        throw new Error(`Cancel did not keep the star: at ${page.url()}, ${kept.error ?? `${kept.drawn} pixels drawn at the world's centre`}`);
      }
      console.log(`SR-HOME Cancel: still at ${page.url()}, the star drawn (${kept.drawn} pixels)`);
      await pressDrawn(page, 'srHome');
      await pressDrawn(page, 'srLeave');
      await landsHome(page, '«Leave» over a star');
      // An empty world holds nothing to lose: the button leaves at once.
      await page.close();
      const empty = await browser.newPage();
      await serveAsTheSite(empty);
      await empty.goto(`${base}${SUB}`, { waitUntil: 'domcontentloaded', timeout: timeoutMs });
      await empty.waitForFunction(() => ['ready', 'error'].includes(document.body.dataset.srState), null, { timeout: timeoutMs, polling: 100 });
      await empty.waitForTimeout(1000); // some frames read back: the world is known empty, not merely unread
      await pressDrawn(empty, 'srHome');
      await landsHome(empty, 'an empty world, no dialog');
    }
  } else {
    if (state !== 'no-webgpu') throw new Error(`srState "${state}", not "no-webgpu"`);
    const want = noWebgpuTexts();
    const got = await page.evaluate(() => {
      const box = document.getElementById('sr-no-webgpu');
      const visible = !!box && !box.hidden && box.getBoundingClientRect().height > 0;
      return { visible, h1: [...box.querySelectorAll('h1')].map((n) => n.textContent), p: [...box.querySelectorAll('p')].map((n) => n.textContent),
               canvas: !!document.getElementById('sr-canvas'), loadingHidden: document.getElementById('sr-loading').hidden };
    });
    const bad = [];
    if (!got.visible) bad.push('the no-WebGPU page is not shown');
    if (got.h1.length !== 1 || got.h1[0] !== want.title) bad.push(`heading ${JSON.stringify(got.h1)} is not web.no_webgpu_title`);
    if (got.p.length !== 2 || got.p[0] !== want.body) bad.push(`first paragraph ${JSON.stringify(got.p[0])} is not web.no_webgpu_body`);
    if (got.p.length !== 2 || got.p[1] !== want.browsers) bad.push(`second paragraph ${JSON.stringify(got.p[1])} is not web.no_webgpu_browsers`);
    if (!got.loadingHidden) bad.push('the loading line is still shown');
    const loaded = fetched.filter((p) => /\.wasm$|sandbox-reactions\.js$/.test(p));
    if (loaded.length) bad.push(`the wasm side was fetched: ${loaded.join(', ')}`);
    if (bad.length) throw new Error(bad.join('; '));
    console.log(`no-webgpu: srState "no-webgpu" after ${took} s, the three web.no_webgpu_* texts exact, no wasm fetched`);
    const link = await page.evaluate(() => document.getElementById('sr-home')?.textContent ?? null);
    if (link !== stringText('web.all_games')) throw new Error(`the page's way back reads ${JSON.stringify(link)}, not web.all_games`);
    await page.click('#sr-home', { timeout: timeoutMs });
    await landsHome(page, 'the link without WebGPU');
  }
  verdict = null;
} catch (e) {
  verdict = e.message || String(e);
} finally {
  await browser.close();
}
if (verdict) nogo(`${kase}: ${verdict}`);
console.log('=== GO ===');
