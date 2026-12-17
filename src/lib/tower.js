// Fills the closing tower (slide 16) with a small card per slide, taken from the slides themselves,
// so it always matches the build (15 cards public, 16 class).
import { escapeHtml } from '../content/parse.js';

const PER_TURN = 10;
const RISE = 22; // px per card

export function buildTower(root) {
  const spin = root.querySelector('.tower-spin');
  if (!spin) return;
  const slides = [...root.querySelectorAll(':scope > section')];
  const n = slides.length;
  spin.innerHTML = slides
    .map((s, i) => {
      const eyebrow = s.querySelector('.eyebrow')?.textContent.trim() || '';
      const title = s.querySelector('.title, .cover-title')?.textContent.trim() || '';
      const dark = s.classList.contains('is-dark');
      const a = (i * 360) / PER_TURN;
      const y = ((n - 1) / 2 - i) * RISE;
      return `<div class="tower-card${dark ? ' tower-card--dark' : ''}" style="--a:${a}deg;--y:${y}px;--i:${i}">
        <p class="tower-eyebrow">${escapeHtml(eyebrow)}</p><p class="tower-title">${escapeHtml(title)}</p></div>`;
    })
    .join('');
}
