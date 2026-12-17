// Browser check of a built deck (local only, needs Edge or Chrome installed).
//   node scripts/verify.mjs class            → opens dist-class/index.html from file:// (like the USB stick)
//   node scripts/verify.mjs public <url>     → e.g. http://localhost:4173/ after `npm run preview:public`
// Checks: every on-slide line of each built slide appears verbatim, speaker notes match the content file,
// nothing overflows the 1280×720 frame, no console errors, and (class) the speaker view opens with notes.
// Writes one screenshot per slide (final state) to the folder given by SHOTS_DIR, if set.
import puppeteer from 'puppeteer-core';
import fs from 'node:fs';
import path from 'node:path';
import { pathToFileURL } from 'node:url';
import { parseContent } from '../src/content/parse.js';

const mode = process.argv[2] || 'class';
const baseUrl =
  process.argv[3] || (mode === 'class' ? pathToFileURL(path.resolve('dist-class/index.html')).href : 'http://localhost:4173/');
// FLAT=1 opens the deck with ?flat (the 2D fallback with every 3D effect off).
const flat = process.env.FLAT === '1';
const url = flat ? baseUrl.replace(/(\?[^#]*)?(#.*)?$/, '?flat') : baseUrl;
const tag = `${mode}${flat ? '-flat' : ''}`;
const mdPath = mode === 'class' && fs.existsSync('private/SLIDES_CONTENT.full.md') ? 'private/SLIDES_CONTENT.full.md' : 'docs/SLIDES_CONTENT.md';
const content = parseContent(fs.readFileSync(mdPath, 'utf8'));
const keys = Object.keys(content).map(Number).sort((a, b) => a - b);
const shotsDir = process.env.SHOTS_DIR;
if (shotsDir) fs.mkdirSync(shotsDir, { recursive: true });

const browserPath = (process.env.BROWSER === 'chrome' ? ['C:/Program Files/Google/Chrome/Application/chrome.exe'] : []).concat([
  'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe',
  'C:/Program Files/Google/Chrome/Application/chrome.exe',
  '/usr/bin/google-chrome',
]).find((p) => fs.existsSync(p));

const ws = (s) => s.replace(/\s+/g, ' ').trim();
const problems = [];
const browser = await puppeteer.launch({ executablePath: browserPath, headless: true });
const page = await browser.newPage();
await page.setViewport({ width: 1280, height: 720 });
page.on('console', (m) => m.type() === 'error' && problems.push(`console error: ${m.text()}`));
page.on('pageerror', (e) => problems.push(`page error: ${e.message}`));

await page.goto(url, { waitUntil: 'load' });
await page.waitForFunction(() => window.deck && window.deck.isReady(), { timeout: 15000 });

const total = await page.evaluate(() => window.deck.getTotalSlides());
const has3d = await page.evaluate(() => document.documentElement.classList.contains('has-3d'));
console.log(`3D layer: ${has3d ? 'on (WebGL)' : 'off (2D fallback)'}`);
if (flat && has3d) problems.push('?flat did not switch 3D off');
const expected = mode === 'class' ? 16 : 15;
if (total !== expected) problems.push(`slide count ${total}, expected ${expected}`);
if (keys.length !== expected) problems.push(`content file has ${keys.length} slides, expected ${expected}`);

for (let i = 0; i < total; i++) {
  const info = await page.evaluate(async (i) => {
    const d = window.deck;
    d.slide(i, 0, 999); // last fragment = final state
    await new Promise((r) => setTimeout(r, 1900)); // let count-ups and bars finish for the screenshot
    const s = d.getCurrentSlide();
    const clone = s.cloneNode(true);
    clone.querySelectorAll('aside.notes, .tower, .three-host').forEach((n) => n.remove());
    const sr = s.getBoundingClientRect();
    const scale = sr.width / 1280;
    const overflow = [...s.querySelectorAll('*:not(aside):not(aside *)')]
      .filter((el) => !el.closest('svg') || el.tagName === 'svg')
      // 3D layers (WebGL canvas, the CSS tower) are decoration and may reach past the frame on purpose.
      .filter((el) => !el.closest('.three-host, .tower'))
      .map((el) => [el, el.getBoundingClientRect()])
      .filter(([, r]) => r.width && r.height && (r.right > sr.right + 2 || r.bottom > sr.top + 720 * scale + 2 || r.left < sr.left - 2))
      .map(([el]) => el.className || el.tagName);
    // Text that is clipped inside its own box.
    const clipped = [...s.querySelectorAll('p, li, h1, h2, div')]
      .filter((el) => el.scrollHeight > el.clientHeight + 2 && getComputedStyle(el).overflow !== 'visible')
      .map((el) => el.className);
    const notes = [...s.querySelectorAll('aside.notes p')].map((p) => p.textContent).join('\n\n');
    return {
      id: s.dataset.id,
      placeholder: s.classList.contains('placeholder'),
      text: clone.textContent,
      notes,
      overflow,
      clipped,
    };
  }, i);

  const n = keys[i];
  const c = content[n];
  const label = `slide ${i + 1} (${info.id})`;
  if (!c) problems.push(`${label}: not in ${mdPath}`);
  if (c && ws(info.notes) !== ws(c.notes)) problems.push(`${label}: speaker notes differ from content file`);
  if (c && !info.placeholder) {
    const text = ws(info.text);
    const lines = c.lines.flatMap((l) => (l.startsWith('|') ? l.split('|').map((x) => x.trim()) : [l]))
      .filter((l) => l && !/^-+$/.test(l))
      .filter((l, idx, arr) => !(idx === arr.length - 1 && /^\d+$/.test(l))); // trailing slide number
    for (const l of lines) if (!text.includes(ws(l))) problems.push(`${label}: missing text "${l}"`);
  }
  if (info.overflow.length) problems.push(`${label}: outside frame → ${[...new Set(info.overflow)].join(', ')}`);
  if (info.clipped.length) problems.push(`${label}: clipped text → ${info.clipped.join(', ')}`);
  if (shotsDir) await page.screenshot({ path: path.join(shotsDir, `${tag}-${String(i + 1).padStart(2, '0')}.png`) });
  console.log(`${label}${info.placeholder ? ' [placeholder]' : ''} ok-checked`);
}

// Speaker view (S key): opens a popup that must show the current slide's notes.
if (mode === 'class') {
  await page.evaluate(() => window.deck.slide(3, 0, 0));
  const popupPromise = new Promise((resolve) => browser.once('targetcreated', (t) => resolve(t)));
  await page.keyboard.press('s');
  const target = await Promise.race([popupPromise, new Promise((r) => setTimeout(() => r(null), 5000))]);
  if (!target) problems.push('speaker view: no popup opened');
  else {
    const sv = await target.page();
    try {
      await sv.waitForFunction(
        () => (document.querySelector('.speaker-controls-notes')?.textContent || '').includes('Krizin kalbindeki'),
        { timeout: 10000 },
      );
      const frames = await sv.evaluate(() => [...document.querySelectorAll('iframe')].map((f) => f.src.replace(/^.*index\.html/, 'index.html')));
      console.log('speaker view: notes visible; iframes →', frames.join(' | '));
      if (!frames.every((f) => /receiver/.test(f))) problems.push('speaker view: iframe without receiver flag (3D would run there)');
      const iframe3d = await sv
        .evaluate(() => [...document.querySelectorAll('iframe')].some((f) => f.contentDocument?.documentElement.classList.contains('has-3d')))
        .catch(() => false);
      if (iframe3d) problems.push('speaker view: 3D is running inside a preview iframe');
      if (shotsDir) {
        await sv.setViewport({ width: 1100, height: 700 });
        await new Promise((r) => setTimeout(r, 1500));
        await sv.screenshot({ path: path.join(shotsDir, `${tag}-speaker-view.png`) });
      }
    } catch {
      problems.push('speaker view: notes for slide 4 did not appear');
    }
  }
}

await browser.close();
if (problems.length) {
  console.error(`\n✗ ${problems.length} problem(s):\n  ` + problems.join('\n  '));
  process.exit(1);
}
console.log(`\n✓ ${mode}: ${total} slides verified${flat ? ' (flat)' : ''}`);
