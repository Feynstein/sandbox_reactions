// M1-D9: a blank page in the smoke's Chrome: N identical dispatches in one submit, sized directly or indirectly. node probe_indirect.mjs <base> [N]
import { createRequire } from 'node:module';
const { chromium } = createRequire(new URL('../../../../web/smoke.mjs', import.meta.url))('playwright-core');
const N = Number(process.argv[3] ?? 1000);
const args = ['--headless=new', '--use-angle=vulkan', '--enable-features=Vulkan', '--disable-vulkan-surface', '--enable-unsafe-webgpu'];
const browser = await chromium.launch({ executablePath: '/usr/bin/google-chrome', headless: true, args, chromiumSandbox: true });
const page = await browser.newPage();
await page.goto(`${process.argv[2]}/blank-for-timing`);
console.log(await page.evaluate(async (N) => {
  const adapter = await navigator.gpu.requestAdapter({ powerPreference: 'high-performance' }) ?? await navigator.gpu.requestAdapter();
  if (!adapter) return 'no adapter';
  const device = await adapter.requestDevice();
  const S = GPUBufferUsage.STORAGE, bufs = Array.from({ length: 8 }, () => device.createBuffer({ size: 65536, usage: S }));
  const code = bufs.map((_, i) => `@group(0) @binding(${i}) var<storage, read_write> b${i}: array<u32>;`).join('\n') +
    `\n@compute @workgroup_size(64) fn main(@builtin(global_invocation_id) g: vec3u) { b0[g.x] += ${bufs.map((_, i) => `b${i}[g.x]`).join(' + ')}; }`;
  const pipeline = device.createComputePipeline({ layout: 'auto', compute: { module: device.createShaderModule({ code }), entryPoint: 'main' } });
  const group = device.createBindGroup({ layout: pipeline.getBindGroupLayout(0), entries: bufs.map((buffer, binding) => ({ binding, resource: { buffer } })) });
  const ind = device.createBuffer({ size: 12 * 256, usage: GPUBufferUsage.INDIRECT | S | GPUBufferUsage.COPY_DST });
  device.queue.writeBuffer(ind, 0, new Uint32Array(768).fill(1));
  const run = async (n, record) => {
    const times = [];
    for (let i = 0; i < 9; i++) {
      const enc = device.createCommandEncoder(), pass = enc.beginComputePass();
      for (let k = 0; k < n; k++) { pass.setPipeline(pipeline); pass.setBindGroup(0, group); record(pass, k); }
      pass.end();
      const t = performance.now(); device.queue.submit([enc.finish()]); await device.queue.onSubmittedWorkDone(); times.push(performance.now() - t);
    }
    return times.sort((a, b) => a - b)[4].toFixed(1);
  };
  const out = [`adapter ${adapter.info.vendor} ${adapter.info.architecture}, fallback ${adapter.info.isFallbackAdapter}`];
  for (const n of [N / 4, N / 2, N]) out.push(`${n} dispatches, median of 9 submit-to-done: direct ${await run(n, (p) => p.dispatchWorkgroups(1))} ms · indirect, one offset ${await run(n, (p) => p.dispatchWorkgroupsIndirect(ind, 0))} ms · indirect, 256 offsets ${await run(n, (p, k) => p.dispatchWorkgroupsIndirect(ind, 12 * (k % 256)))} ms`);
  return out.join('\n');
}, N));
await browser.close();
