// M1-D10: one kind of per-frame WebGPU work on a bare page (no app), 60 times a second: does the GPU process's memory and CPU grow?
//   node probe_bare.mjs <base> <variant> [seconds]     (the base only gives a secure origin; its app is never loaded)
import { createRequire } from 'node:module';
import fs from 'node:fs';
import { execSync } from 'node:child_process';
const { chromium } = createRequire(new URL('../../../../web/smoke.mjs', import.meta.url))('playwright-core');
const [base, variant, secs = '90'] = process.argv.slice(2);
const args = process.env.FLAGS !== undefined ? process.env.FLAGS.split(' ').filter(Boolean) : ['--headless=new', '--use-angle=vulkan', '--enable-features=Vulkan', '--disable-vulkan-surface', '--enable-unsafe-webgpu'];
const browser = await chromium.launch({ executablePath: '/usr/bin/google-chrome', headless: !process.env.HEADED, args, chromiumSandbox: true });
const page = await browser.newPage();
page.on('pageerror', (e) => console.log(`pageerror: ${e}`));
await page.route('**/bare.html', (r) => r.fulfill({ contentType: 'text/html', body: '<canvas id=c width=1280 height=800></canvas>' }));
await page.goto(`${base}/bare.html`);
await page.evaluate(async (variant) => {
  const has = (k) => variant.split('+').includes(k);
  let adapter = null;
  for (let i = 0; i < 20 && !adapter; i++) { adapter = await navigator.gpu.requestAdapter({ powerPreference: 'high-performance' }); if (!adapter) await new Promise((r) => setTimeout(r, 500)); }
  window.ad = `${adapter?.info?.vendor}/${adapter?.info?.architecture}/fallback=${adapter?.info?.isFallbackAdapter ?? adapter?.isFallbackAdapter}`;
  const dev = await adapter.requestDevice();
  dev.addEventListener('uncapturederror', (e) => { window.err ??= e.error.message; });
  const el = has('bitmap') ? new OffscreenCanvas(1280, 800) : has('offdom') ? Object.assign(document.createElement('canvas'), { width: 1280, height: 800 }) : document.getElementById('c');
  const show = has('bitmap') ? document.getElementById('c').getContext('bitmaprenderer') : null;
  const ctx = el.getContext('webgpu');
  const conf = { device: dev, format: 'bgra8unorm', ...(has('premul') ? { alphaMode: 'premultiplied' } : {}), ...(has('storage') ? { usage: 0x10 | 0x08 | 0x04 } : {}) };
  if (has('small')) { ctx.canvas.width = 64; ctx.canvas.height = 64; }
  ctx.configure(conf);
  const U = GPUBufferUsage;
  const big = dev.createBuffer({ size: 1 << 22, usage: U.STORAGE | U.COPY_DST | U.COPY_SRC });
  const uni = dev.createBuffer({ size: 256, usage: U.UNIFORM | U.COPY_DST });
  const mod = dev.createShaderModule({ code: '@group(0) @binding(0) var<storage, read_write> b: array<u32>; @compute @workgroup_size(8) fn m(@builtin(global_invocation_id) i: vec3u) { b[i.x] += 1u; }' });
  const pipe = dev.createComputePipeline({ layout: 'auto', compute: { module: mod, entryPoint: 'm' } });
  const group = dev.createBindGroup({ layout: pipe.getBindGroupLayout(0), entries: [{ binding: 0, resource: { buffer: big } }] });
  window.n = 0;
  const data = new Uint8Array(65536);
  const slots = [];
  const tick = () => {
    window.n++;
    const enc = dev.createCommandEncoder();
    if (has('dom')) document.body.style.background = `rgb(${window.n % 255},0,0)`;
    if (has('c2d')) { const k = (window.k2 ??= Object.assign(document.body.appendChild(document.createElement('canvas')), { width: 640, height: 400 }).getContext('2d')); k.fillStyle = `rgb(${window.n % 255},0,0)`; k.fillRect(0, 0, 640, 400); }
    let tex = null;
    if (has('canvas') && !(has('half') && window.n % 2)) tex = ctx.getCurrentTexture();
    if (tex && !has('noview')) { const p = enc.beginRenderPass({ colorAttachments: [{ view: tex.createView(), loadOp: 'clear', storeOp: 'store', clearValue: [0, 0, 0, 1] }] }); p.end(); }
    if (has('compute')) { const p = enc.beginComputePass(); p.setPipeline(pipe); p.setBindGroup(0, group); p.dispatchWorkgroups(1); p.end(); }
    if (has('write')) dev.queue.writeBuffer(big, 0, data);
    if (has('mapped')) { const b = dev.createBuffer({ size: 16, usage: U.UNIFORM, mappedAtCreation: true }); b.getMappedRange(); b.unmap(); }
    if (has('scope')) { dev.pushErrorScope('validation'); dev.popErrorScope(); }
    if (has('copy')) enc.copyBufferToBuffer(big, 0, uni, 0, 256);
    dev.queue.submit([enc.finish()]);
    if (show) show.transferFromImageBitmap(el.transferToImageBitmap());
    if (tex && has('destroy')) tex.destroy();
    if (tex && has('reconf') && window.n % 60 === 0) ctx.configure(conf);
    if (has('done')) dev.queue.onSubmittedWorkDone();
    requestAnimationFrame(tick);
  };
  requestAnimationFrame(tick);
}, variant);
const gpu = () => {
  const all = execSync('ps -eo pid,ppid,rss,args --no-headers', { maxBuffer: 1e8 }).toString().split('\n').map((l) => l.trim().match(/^(\d+)\s+(\d+)\s+(\d+)\s+(.*)$/)).filter(Boolean);
  const mine = new Set([String(process.pid)]);
  for (let grew = true; grew;) { grew = false; for (const m of all) if (mine.has(m[2]) && !mine.has(m[1])) { mine.add(m[1]); grew = true; } }
  const m = all.find((x) => mine.has(x[1]) && x[4].includes('--type=gpu-process'));
  const s = fs.readFileSync(`/proc/${m[1]}/stat`, 'utf8').split(') ')[1].split(' ');
  return { rss: Number(m[3]) / 1024, cpu: (Number(s[11]) + Number(s[12])) / 100 };
};
const out = []; let a = gpu(), n0 = 0;
for (let t = 15; t <= Number(secs); t += 15) {
  await page.waitForTimeout(15000);
  const b = gpu(), n = await page.evaluate(() => window.n);
  out.push(`${t}s ${b.rss.toFixed(0)}MiB ${((b.cpu - a.cpu) / 15 * 100).toFixed(0)}% ${((n - n0) / 15).toFixed(0)}fps`); a = b; n0 = n;
}
console.log(`bare ${process.env.HEADED ? 'HEADED ' : ''}${variant}${process.env.FLAGS !== undefined ? ` [${process.env.FLAGS}]` : ''}: ${out.join(' | ')} adapter=${await page.evaluate(() => window.ad)} err=${await page.evaluate(() => window.err ?? 'none')}`);
await browser.close();
