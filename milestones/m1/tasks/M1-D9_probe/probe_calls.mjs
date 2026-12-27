// M1-D9: what one app frame costs in Chrome - per submit: passes, dispatches (direct, indirect), finish/submit wall, the time to done and to mapped,
// and the CPU seconds of Chrome's GPU process and renderer over the window. node probe_calls.mjs <base> [query] [seconds] [extra chrome flags...]
import { createRequire } from 'node:module';
import fs from 'node:fs';
import { execSync } from 'node:child_process';
const { chromium } = createRequire(new URL('../../../../web/smoke.mjs', import.meta.url))('playwright-core');
const [base, query = '?preset=sun&rung=0&slowdown=off', secs = '20', ...extra] = process.argv.slice(2);
const args = ['--headless=new', '--use-angle=vulkan', '--enable-features=Vulkan', '--disable-vulkan-surface', '--enable-unsafe-webgpu', ...extra];
const browser = await chromium.launch({ executablePath: '/usr/bin/google-chrome', headless: true, args, chromiumSandbox: true });
const page = await browser.newPage();
page.on('console', (m) => { if (m.type() !== 'info' && m.type() !== 'log') console.log(`console.${m.type()}: ${m.text().slice(0, 200)}`); });
await page.addInitScript(() => {
  const P = window.__p = { frames: [], raf: 0, on: false, cur: null };
  const fresh = () => ({ passes: 0, direct: 0, indirect: 0, pipelines: 0, binds: 0, copies: 0 });
  P.cur = fresh();
  const wrap = (proto, name, f) => { const o = proto[name]; proto[name] = function (...a) { f(); return o.apply(this, a); }; };
  wrap(GPUCommandEncoder.prototype, 'beginComputePass', () => P.cur.passes++);
  wrap(GPUComputePassEncoder.prototype, 'dispatchWorkgroups', () => P.cur.direct++);
  wrap(GPUComputePassEncoder.prototype, 'dispatchWorkgroupsIndirect', () => P.cur.indirect++);
  wrap(GPUComputePassEncoder.prototype, 'setPipeline', () => P.cur.pipelines++);
  wrap(GPUComputePassEncoder.prototype, 'setBindGroup', () => P.cur.binds++);
  wrap(GPUCommandEncoder.prototype, 'copyBufferToBuffer', () => P.cur.copies++);
  const finish = GPUCommandEncoder.prototype.finish;
  GPUCommandEncoder.prototype.finish = function (...a) { const t = performance.now(); const r = finish.apply(this, a); P.cur.finishMs = performance.now() - t; return r; };
  const submit = GPUQueue.prototype.submit;
  GPUQueue.prototype.submit = function (...a) {
    const c = P.cur; P.cur = fresh();
    const t = performance.now(); const r = submit.apply(this, a);
    c.t = t; c.submitMs = performance.now() - t;
    if (P.on) { P.frames.push(c); this.onSubmittedWorkDone().then(() => { c.doneMs = performance.now() - t; }); }
    return r;
  };
  const map = GPUBuffer.prototype.mapAsync;
  GPUBuffer.prototype.mapAsync = function (...a) { const t = performance.now(), size = this.size; return map.apply(this, a).then((v) => { if (P.on) (P.maps ??= []).push([size, performance.now() - t]); return v; }); };
  const raf = window.requestAnimationFrame;
  window.requestAnimationFrame = function (f) { return raf.call(window, (t) => { P.raf++; const s = performance.now(); f(t); P.busy = (P.busy ?? 0) + performance.now() - s; }); };
});
await page.goto(`${base}/${query}`);
await page.waitForFunction(() => ['ready', 'error'].includes(document.body.dataset.srState), null, { timeout: 60000 });
const cpu = () => {
  const out = {};
  for (const line of execSync('ps -eo pid,args --no-headers', { maxBuffer: 1e8 }).toString().split('\n')) {
    const m = line.trim().match(/^(\d+)\s+.*--type=(gpu-process|renderer)/);
    if (!m || !line.includes(browser.version().split('.')[0]) && !line.includes('chrome')) continue;
    try { const s = fs.readFileSync(`/proc/${m[1]}/stat`, 'utf8').split(') ')[1].split(' '); out[m[2] + ':' + m[1]] = (Number(s[11]) + Number(s[12])) / 100; } catch {}
  }
  return out;
};
await page.waitForTimeout(3000);
const step0 = Number(await page.evaluate(() => { const p = window.__p; p.on = true; p.raf = 0; p.busy = 0; p.maps = []; return document.body.dataset.srStep; }));
const c0 = cpu(), t0 = Date.now();
await page.waitForTimeout(Number(secs) * 1000);
const c1 = cpu(), wall = (Date.now() - t0) / 1000;
const r = await page.evaluate(() => { const p = window.__p; p.on = false; return { step: Number(document.body.dataset.srStep), raf: p.raf, busy: p.busy, frames: p.frames, maps: p.maps, dataset: { ...document.body.dataset } }; });
const med = (v) => { v = v.filter((x) => x !== undefined).sort((a, b) => a - b); return v.length ? Number(v[v.length >> 1].toFixed(1)) : null; };
const big = r.frames.filter((f) => f.direct + f.indirect > 20), small = r.frames.filter((f) => f.direct + f.indirect <= 20);
const sum = (fs) => ({ n: fs.length, passes: med(fs.map((f) => f.passes)), direct: med(fs.map((f) => f.direct)), indirect: med(fs.map((f) => f.indirect)), binds: med(fs.map((f) => f.binds)),
  finishMs: med(fs.map((f) => f.finishMs)), submitMs: med(fs.map((f) => f.submitMs)), doneMs: med(fs.map((f) => f.doneMs)) });
const by = {}; for (const [s, ms] of r.maps) (by[s] ??= []).push(ms);
console.log(JSON.stringify({ wall, stepsPerS: +((r.step - step0) / wall).toFixed(2), step: r.step, time: r.dataset.srTime, stage: r.dataset.srStage, rafPerS: +(r.raf / wall).toFixed(1), jsBusyMsPerS: +(r.busy / wall).toFixed(0),
  stepFrames: sum(big), otherSubmits: sum(small), indirectRange: big.length ? [Math.min(...big.map((f) => f.indirect)), Math.max(...big.map((f) => f.indirect))] : null,
  maps: Object.entries(by).map(([s, v]) => `${s} B x${v.length} median ${med(v)} ms`),
  cpuS: Object.fromEntries(Object.entries(c1).map(([k, v]) => [k, +(v - (c0[k] ?? 0)).toFixed(2)]).filter(([, v]) => v > 0.1)) }, null, 1));
await browser.close();
