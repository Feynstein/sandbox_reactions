import { createRequire } from 'node:module';
const { chromium } = createRequire(new URL('../../../../web/smoke.mjs', import.meta.url))('playwright-core');
const args = ['--headless=new', '--use-angle=vulkan', '--enable-features=Vulkan', '--disable-vulkan-surface', '--enable-unsafe-webgpu'];
const browser = await chromium.launch({ executablePath: '/usr/bin/google-chrome', headless: true, args, chromiumSandbox: true });
const page = await browser.newPage();
await page.goto(`${process.argv[2]}/blank-for-timing`);
console.log(await page.evaluate(async () => {
  const adapter = await navigator.gpu.requestAdapter({ powerPreference: "high-performance" }) ?? await navigator.gpu.requestAdapter(); if (!adapter) return "no adapter";
  const device = await adapter.requestDevice();
  const run = async (bytes) => {
    const src = device.createBuffer({ size: bytes, usage: GPUBufferUsage.COPY_SRC });
    const times = [];
    for (let i = 0; i < 15; i++) {
      const dst = device.createBuffer({ size: bytes, usage: GPUBufferUsage.COPY_DST | GPUBufferUsage.MAP_READ });
      const enc = device.createCommandEncoder();
      enc.copyBufferToBuffer(src, 0, dst, 0, bytes);
      const t = performance.now();
      device.queue.submit([enc.finish()]);
      await dst.mapAsync(GPUMapMode.READ);
      times.push(performance.now() - t);
      dst.destroy();
    }
    return times.sort((a, b) => a - b)[7].toFixed(1);
  };
  return `no app, submit to mapped, median of 15: 16 B ${await run(16)} ms · 7.7 MB ${await run(7713484 & ~3)} ms`;
}));
await browser.close();
