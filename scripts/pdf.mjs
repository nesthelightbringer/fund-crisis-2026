// Exports the class deck to PDF through Reveal's ?print-pdf mode (the backup for presentation day).
//   node scripts/pdf.mjs [class|public] [url]   → pdf/Fund_Crisis_2026_<mode>.pdf (PDFs are git-ignored)
// Print mode turns all motion and 3D off, so every page shows the final state of its slide.
import puppeteer from 'puppeteer-core';
import fs from 'node:fs';
import path from 'node:path';
import { pathToFileURL } from 'node:url';

const mode = process.argv[2] || 'class';
const base =
  process.argv[3] || (mode === 'class' ? pathToFileURL(path.resolve('dist-class/index.html')).href : 'http://localhost:4173/');
const url = `${base.replace(/[?#].*$/, '')}?print-pdf`;
const out = path.resolve('pdf', `Fund_Crisis_2026_${mode}.pdf`);
fs.mkdirSync(path.dirname(out), { recursive: true });

const browserPath = [
  'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe',
  'C:/Program Files/Google/Chrome/Application/chrome.exe',
  '/usr/bin/google-chrome',
].find((p) => fs.existsSync(p));

const errors = [];
const browser = await puppeteer.launch({ executablePath: browserPath, headless: true });
const page = await browser.newPage();
page.on('console', (m) => m.type() === 'error' && errors.push(m.text()));
page.on('pageerror', (e) => errors.push(e.message));
await page.goto(url, { waitUntil: 'load' });
await page.waitForFunction(() => window.deck && window.deck.isReady() && document.querySelector('.pdf-page'), { timeout: 20000 });
await new Promise((r) => setTimeout(r, 800));

const info = await page.evaluate(() => ({
  pages: document.querySelectorAll('.pdf-page').length,
  has3d: document.documentElement.classList.contains('has-3d'),
  canvases: document.querySelectorAll('canvas').length,
}));
await page.pdf({ path: out, width: '1280px', height: '720px', printBackground: true, preferCSSPageSize: true });
await browser.close();

const expected = mode === 'class' ? 16 : 15;
const problems = [...errors.map((e) => `console error: ${e}`)];
if (info.pages !== expected) problems.push(`${info.pages} pages, expected ${expected}`);
if (info.has3d || info.canvases) problems.push('3D is active in print mode');
if (problems.length) {
  console.error(`✗ PDF problems:\n  ${problems.join('\n  ')}`);
  process.exit(1);
}
console.log(`✓ PDF: ${info.pages} pages → ${out} (${(fs.statSync(out).size / 1024 / 1024).toFixed(1)} MB)`);
