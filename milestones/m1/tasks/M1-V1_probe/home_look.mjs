// M1-V1: looks at §4.3's button in the box's headless Chrome, at three window widths, and tries what no check grades:
// painted gas (no preset) asks before leaving; a cleared world leaves at once.
//   node milestones/m1/tasks/M1-V1_probe/home_look.mjs <base url> <folder for the pictures> <1760x960|1280x800|1024x768|painted|cleared>
// One part a call, so the parts run side by side.
import { createRequire } from 'node:module';
import fs from 'node:fs';
import path from 'node:path';
const { chromium } = createRequire(path.resolve('web/smoke.mjs'))('playwright-core');
const [base, out, part] = process.argv.slice(2);
const browser = await chromium.launch({ executablePath: '/usr/bin/google-chrome', headless: true, chromiumSandbox: true,
  args: ['--headless=new', '--use-angle=vulkan', '--enable-features=Vulkan', '--enable-unsafe-webgpu'] });
const data = (p, k) => p.evaluate((k) => document.body.dataset[k] ?? null, k);
const wait = (p, k) => p.waitForFunction((k) => document.body.dataset[k], k, { timeout: 20000, polling: 100 });
const press = async (p, x, y) => { await p.mouse.move(x, y); await p.waitForTimeout(100); await p.mouse.down(); await p.waitForTimeout(100); await p.mouse.up(); await p.waitForTimeout(400); };
const mid = async (p, k) => { await wait(p, k); await p.waitForTimeout(300); const [x, y, w, h] = (await data(p, k)).split(' ').map(Number); return [x + w / 2, y + h / 2]; };
const open = async (w, h, query) => {
  const p = await browser.newPage({ viewport: { width: w, height: h } });
  await p.route((u) => u.href === `${base}/`, (r) => r.fulfill({ contentType: 'text/html', body: '<title>the main page</title>' }));
  await p.goto(`${base}/index.html${query}`, { waitUntil: 'domcontentloaded' });
  const early = await p.evaluate(() => new Promise((done) => { const t = setInterval(() => { const d = document.body.dataset;
    if (d.srHome || d.srState === 'ready' || d.srState === 'error') { clearInterval(t); done(`first seen: srHome=${d.srHome ?? '-'} srState=${d.srState}`); } }, 1); }));
  await p.waitForFunction(() => ['ready', 'error'].includes(document.body.dataset.srState), null, { timeout: 30000, polling: 50 });
  return [p, early];
};
const pic = async (p, name) => { // the canvas's own image: a hidden Chrome's screenshot can be blank
  const url = await p.evaluate(() => document.getElementById('sr-canvas').toDataURL('image/png'));
  fs.writeFileSync(path.join(out, name), Buffer.from(url.split(',')[1], 'base64'));
};
try {
  for (const [w, h] of /^\d+x\d+$/.test(part) ? [part.split('x').map(Number)] : []) {
    const [p, early] = await open(w, h, '?preset=sun&steps=200');
    await p.waitForTimeout(2500);
    await pic(p, `home-${w}.png`);
    await press(p, ...(await mid(p, 'srHome')));
    await wait(p, 'srLeave'); await p.waitForTimeout(400);
    await pic(p, `home-${w}-dialog.png`);
    console.log(`${w}x${h}: ${early} · srHome ${await data(p, 'srHome')} · srWorld ${await data(p, 'srWorld')} · srLeave ${await data(p, 'srLeave')} · srStay ${await data(p, 'srStay')}`);
    await p.close();
  }
  if (part === 'painted' || part === 'cleared') {
    const [q] = await open(1760, 960, part === 'cleared' ? '?preset=sun&steps=200' : '');
    await q.waitForTimeout(1500);
    if (part === 'painted') {
      const [x, y, w, h] = (await data(q, 'srWorld')).split(' ').map(Number);
      await q.mouse.move(x + w / 2, y + h / 2); await q.mouse.down();
      for (let i = 1; i <= 10; i++) { await q.mouse.move(x + w / 2 + 6 * i, y + h / 2); await q.waitForTimeout(40); }
      await q.mouse.up(); await q.waitForTimeout(800);
    } else { // the Clear dialog reports no place: its yes is found by eye on clear-dialog.png, given as x,y
      await q.keyboard.press('Delete'); await q.waitForTimeout(800);
      await pic(q, 'clear-dialog.png');
      const at = process.argv[5]?.split(',').map(Number);
      if (!at) { console.log('cleared: picture taken, no place given'); throw new Error('give the yes button as x,y'); }
      await press(q, ...at); await pic(q, 'cleared.png');
    }
    await press(q, ...(await mid(q, 'srHome'))); await q.waitForTimeout(800);
    console.log(`${part}, then the button: ${q.url() === `${base}/` ? 'left at once' : (await data(q, 'srLeave')) ? 'asks' : 'neither asks nor leaves'} · at ${q.url()}`);
  }
} catch (e) { console.log(`probe stopped: ${e.message}`); process.exitCode = 1; } finally { await browser.close(); }
