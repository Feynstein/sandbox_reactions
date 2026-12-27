// M1-D10: which GPU objects pile up while the page runs. Every 10 s: steps/s, frames/s, the GPU process's and the renderer's memory and CPU, the JS
// heap, and per create call the objects made and still alive (FinalizationRegistry). --gc <s,s,...> forces a JS garbage collection at those times.
//   node probe_live.mjs <base> [--query <q>] [--seconds <n>] [--gc <s,...>] [--labels] [--patch <name,...>]
// --patch, one candidate switched off in the page: layouts (one bind group layout kept per pipeline and index), groups (one bind group kept per label and
// buffers), destroy (each per-frame uniform destroyed 1 s after it is made), nopresent (the page draws into a
// texture of its own: the canvas is never presented), native (no OffscreenCanvas: the page's
// fix falls back to the canvas itself, as before M1-D10)
import { createRequire } from 'node:module';
import fs from 'node:fs';
import { execSync } from 'node:child_process';
const { chromium } = createRequire(new URL('../../../../web/smoke.mjs', import.meta.url))('playwright-core');
const [base, ...rest] = process.argv.slice(2);
const opt = (k, d) => { const i = rest.indexOf(`--${k}`); return i < 0 ? d : rest[i + 1]; };
const query = opt('query', '?preset=sun&rung=0&slowdown=off'), seconds = Number(opt('seconds', 180));
const gcs = opt('gc', '').split(',').filter(Boolean).map(Number), labels = rest.includes('--labels');
const args = process.env.FLAGS !== undefined ? process.env.FLAGS.split(' ').filter(Boolean) : ['--headless=new', '--use-angle=vulkan', '--enable-features=Vulkan', '--disable-vulkan-surface', '--enable-unsafe-webgpu', '--enable-precise-memory-info'];
const browser = await chromium.launch({ executablePath: '/usr/bin/google-chrome', headless: !process.env.HEADED, args, chromiumSandbox: true });
const page = await browser.newPage();
page.on('pageerror', (e) => console.log(`pageerror: ${e}`));
await page.addInitScript((patches) => {
  if (patches.includes('layouts')) {
    const kept = new WeakMap(), o = GPUComputePipeline.prototype.getBindGroupLayout;
    GPUComputePipeline.prototype.getBindGroupLayout = function (i) {
      let m = kept.get(this); if (!m) kept.set(this, m = {});
      return (m[i] ??= o.call(this, i));
    };
  }
  if (patches.includes('native')) delete window.OffscreenCanvas;
  if (patches.includes('nopresent')) {
    let own = null, conf = null;
    const c = GPUCanvasContext.prototype.configure;
    GPUCanvasContext.prototype.configure = function (d) { conf = d; own = null; return c.call(this, d); };
    GPUCanvasContext.prototype.getCurrentTexture = function () {
      const { width, height } = this.canvas;
      if (!own || own.width !== width || own.height !== height) own = conf.device.createTexture({ size: [width, height], format: conf.format, usage: GPUTextureUsage.RENDER_ATTACHMENT | GPUTextureUsage.TEXTURE_BINDING | GPUTextureUsage.COPY_SRC, viewFormats: conf.viewFormats ?? [] });
      return own;
    };
  }
  if (patches.includes('destroy')) {
    const o = GPUDevice.prototype.createBuffer;
    GPUDevice.prototype.createBuffer = function (d) {
      const b = o.call(this, d);
      if (d.label === 'render.params') setTimeout(() => b.destroy(), 1000);
      return b;
    };
  }
  if (patches.includes('groups')) {
    const kept = {}, ob = GPUDevice.prototype.createBuffer, og = GPUDevice.prototype.createBindGroup;
    GPUDevice.prototype.createBuffer = function (d) {
      if (d.label !== 'render.params') return ob.call(this, d);
      return (kept.params ??= ob.call(this, { ...d }));
    };
    GPUDevice.prototype.createBindGroup = function (d) {
      if (!['render', 'glow.composite'].includes(d.label)) return og.call(this, d);
      return (kept[d.label] ??= og.call(this, d));
    };
    // The kept uniform is mapped once: a later frame's map and unmap answer from a scratch array.
    const r = GPUBuffer.prototype.getMappedRange, u = GPUBuffer.prototype.unmap; let first = true;
    GPUBuffer.prototype.getMappedRange = function (...a) { return this === kept.params && !first ? new ArrayBuffer(this.size) : r.apply(this, a); };
    GPUBuffer.prototype.unmap = function () { if (this === kept.params) { if (!first) return; first = false; } return u.call(this); };
  }
}, opt('patch', '').split(','));
await page.addInitScript(() => {
  const L = window.__l = { made: {}, gone: {} };
  const reg = new FinalizationRegistry((k) => { L.gone[k] = (L.gone[k] ?? 0) + 1; });
  const watch = (proto, name) => {
    const o = proto[name];
    proto[name] = function (...a) {
      const r = o.apply(this, a);
      const k = `${name}:${a[0]?.label ?? ''}`;
      L.made[k] = (L.made[k] ?? 0) + 1;
      if (r) reg.register(r, k);
      return r;
    };
  };
  for (const n of ['createBuffer', 'createBindGroup', 'createBindGroupLayout', 'createTexture', 'createCommandEncoder', 'createSampler']) watch(GPUDevice.prototype, n);
  watch(GPUTexture.prototype, 'createView');
  watch(GPUCommandEncoder.prototype, 'finish');
  watch(GPUCommandEncoder.prototype, 'beginComputePass');
  watch(GPUComputePipeline.prototype, 'getBindGroupLayout');
  watch(GPUCanvasContext.prototype, 'getCurrentTexture');
});
await page.goto(`${base}/${query}`);
await page.waitForFunction(() => ['ready', 'error'].includes(document.body.dataset.srState), null, { timeout: 60000 });
const cdp = await page.context().newCDPSession(page);
const procs = () => {
  const all = execSync('ps -eo pid,ppid,rss,args --no-headers', { maxBuffer: 1e8 }).toString().split('\n').map((l) => l.trim().match(/^(\d+)\s+(\d+)\s+(\d+)\s+(.*)$/)).filter(Boolean);
  const mine = new Set([String(process.pid)]);
  for (let grew = true; grew;) { grew = false; for (const m of all) if (mine.has(m[2]) && !mine.has(m[1])) { mine.add(m[1]); grew = true; } }
  const out = {};
  for (const m of all) {
    const type = m[4].match(/--type=(gpu-process|renderer)/)?.[1];
    if (!type || !mine.has(m[1])) continue;
    const s = fs.readFileSync(`/proc/${m[1]}/stat`, 'utf8').split(') ')[1].split(' ');
    const o = (out[type] ??= { rss: 0, cpu: 0 });
    o.rss += Number(m[3]) / 1024; o.cpu += (Number(s[11]) + Number(s[12])) / 100;
  }
  return out;
};
const read = () => page.evaluate(() => ({ step: Number(document.body.dataset.srStep), fps: document.body.dataset.srFps, heap: performance.memory.usedJSHeapSize / 1048576, made: { ...window.__l.made }, gone: { ...window.__l.gone } }));
console.log('adapter ' + await page.evaluate(async () => { const a = await navigator.gpu.requestAdapter({ powerPreference: 'high-performance' }); return a ? `${a.info?.vendor}/${a.info?.architecture} fallback=${a.info?.isFallbackAdapter ?? a.isFallbackAdapter}` : 'none'; }));
const t0 = Date.now();
let last = await read(), lastP = procs(), lastT = 0;
const byKind = (r) => {
  const k = {};
  for (const [key, n] of Object.entries(r.made)) { const name = labels ? key : key.split(':')[0]; (k[name] ??= [0, 0])[0] += n; k[name][1] += n - (r.gone[key] ?? 0); }
  return Object.entries(k).filter(([, v]) => v[0] > 20).map(([n, v]) => `${n}=${v[1]}/${v[0]}`).join(' ');
};
for (let due = 10; due <= seconds; due += 10) {
  if (gcs.some((g) => g > lastT && g <= due)) { await cdp.send('HeapProfiler.collectGarbage'); await page.waitForTimeout(200); console.log(`t=${due} forced JS garbage collection`); }
  await page.waitForTimeout(Math.max(0, t0 + due * 1000 - Date.now()));
  const r = await read(), p = procs(), t = (Date.now() - t0) / 1000, dt = t - lastT;
  const f = (type) => `${type}_rss=${p[type]?.rss.toFixed(0)} ${type}_cpu=${(100 * ((p[type]?.cpu ?? 0) - (lastP[type]?.cpu ?? 0)) / dt).toFixed(0)}%`;
  console.log(`t=${t.toFixed(0)} step=${r.step} steps_s=${((r.step - last.step) / dt).toFixed(2)} fps=${r.fps} ${f('gpu-process')} ${f('renderer')} heap=${r.heap.toFixed(1)} live/made: ${byKind(r)}`);
  last = r; lastP = p; lastT = t;
}
await browser.close();
