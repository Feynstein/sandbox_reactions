// M1-D9: a Chrome trace of the app's page, the GPU process's time by event. node probe_trace.mjs <base> <out.json> [query]
import { createRequire } from 'node:module';
import fs from 'node:fs';
const { chromium } = createRequire(new URL('../../../../web/smoke.mjs', import.meta.url))('playwright-core');
const args = ['--headless=new', '--use-angle=vulkan', '--enable-features=Vulkan', '--disable-vulkan-surface', '--enable-unsafe-webgpu'];
const browser = await chromium.launch({ executablePath: '/usr/bin/google-chrome', headless: true, args, chromiumSandbox: true });
const page = await browser.newPage();
await page.goto(`${process.argv[2]}/${process.argv[4] ?? '?preset=sun&rung=0&slowdown=off'}`);
await page.waitForFunction(() => document.body.dataset.srState === 'ready', null, { timeout: 60000 });
await page.waitForTimeout(4000);
await browser.startTracing(page, { path: process.argv[3], categories: ['gpu', 'gpu.dawn', 'disabled-by-default-gpu.dawn', 'disabled-by-default-gpu.service', 'toplevel', 'viz'] });
await page.waitForTimeout(5000);
await browser.stopTracing();
await browser.close();
const ev = JSON.parse(fs.readFileSync(process.argv[3])).traceEvents;
const names = {}; for (const e of ev) if (e.name === 'process_name' || e.name === 'thread_name') names[e.name === 'process_name' ? e.pid : `${e.pid}/${e.tid}`] = e.args.name;
const total = {};
for (const e of ev) if (e.ph === 'X') { const k = `${names[e.pid]} | ${names[`${e.pid}/${e.tid}`]} | ${e.cat} | ${e.name}`; (total[k] ??= [0, 0, 0]); total[k][0] += e.dur / 1000; total[k][1]++; total[k][2] += (e.tdur ?? 0) / 1000; }
for (const [k, v] of Object.entries(total).sort((a, b) => b[1][0] - a[1][0]).slice(0, 28)) console.log(`${v[0].toFixed(0)} ms wall, ${v[2].toFixed(0)} ms cpu, x${v[1]}  ${k}`);
