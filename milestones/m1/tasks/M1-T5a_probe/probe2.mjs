import { createRequire } from 'node:module';
const { chromium } = createRequire(new URL('../../../../web/smoke.mjs', import.meta.url))('playwright-core');
const base = process.argv[2];
const args = ['--headless=new', '--use-angle=vulkan', '--enable-features=Vulkan', '--disable-vulkan-surface', '--enable-unsafe-webgpu'];
const browser = await chromium.launch({ executablePath: '/usr/bin/google-chrome', headless: true, args, chromiumSandbox: true });
const page = await browser.newPage();
await page.addInitScript(() => {
  window.__maps = []; window.__done = []; window.__submits = 0;
  const map = GPUBuffer.prototype.mapAsync;
  GPUBuffer.prototype.mapAsync = function (...a) { const t = performance.now(), size = this.size; return map.apply(this, a).then((v) => { window.__maps.push([size, performance.now() - t]); return v; }); };
  const submit = GPUQueue.prototype.submit;
  GPUQueue.prototype.submit = function (...a) { window.__submits++; const t = performance.now(); const r = submit.apply(this, a); this.onSubmittedWorkDone().then(() => window.__done.push(performance.now() - t)); return r; };
});
await page.goto(`${base}/?preset=sun&rung=0&slowdown=off`);
await page.waitForFunction(() => document.body.dataset.srState === 'ready', null, { timeout: 60000 });
await page.evaluate(() => { window.__maps = []; window.__done = []; window.__submits = 0; });
await page.waitForTimeout(20000);
const r = await page.evaluate(() => {
  const med = (v) => v.length ? v.sort((a, b) => a - b)[v.length >> 1].toFixed(0) : '-';
  const by = {}; for (const [s, ms] of window.__maps) (by[s] ??= []).push(ms);
  return { step: document.body.dataset.srStep, submits: window.__submits, doneMedianMs: med(window.__done), maps: Object.entries(by).map(([s, v]) => `${s} B x${v.length} median ${med(v)} ms`) };
});
console.log(JSON.stringify(r, null, 1));
await browser.close();
