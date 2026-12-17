// Social preview image: node scripts/og-image.mjs [url] → public/og-image.png (1200×630).
// Run against `npm run preview:public`. Captures the cover with the 3D layer on and no on-screen controls.
import puppeteer from 'puppeteer-core';
import fs from 'node:fs';
import path from 'node:path';

const url = (process.argv[2] || 'http://localhost:4173/').replace(/#.*$/, '');
const out = path.resolve('public/og-image.png');
fs.mkdirSync(path.dirname(out), { recursive: true });
const browserPath = [
  'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe',
  'C:/Program Files/Google/Chrome/Application/chrome.exe',
  '/usr/bin/google-chrome',
].find((p) => fs.existsSync(p));

const browser = await puppeteer.launch({ executablePath: browserPath, headless: true });
const page = await browser.newPage();
await page.setViewport({ width: 1200, height: 630, deviceScaleFactor: 1 });
await page.goto(`${url}#/`, { waitUntil: 'load' });
await page.waitForFunction(() => window.deck && window.deck.isReady(), { timeout: 15000 });
const s = await page.evaluate(async () => {
  window.deck.configure({ controls: false, progress: false, slideNumber: false });
  window.deck.slide(0, 0, 0);
  await new Promise((r) => setTimeout(r, 4000)); // count-up and falling blocks settle
  return { has3d: document.documentElement.classList.contains('has-3d'), total: window.deck.getTotalSlides() };
});
if (s.total !== 15) throw new Error(`expected the 15-slide web version, got ${s.total}`);
if (!s.has3d && process.env.ALLOW_2D !== '1') throw new Error('3D layer is off; set ALLOW_2D=1 to accept the 2D cover');
await page.screenshot({ path: out, type: 'png' });
await browser.close();
console.log(`✓ ${out}`);
