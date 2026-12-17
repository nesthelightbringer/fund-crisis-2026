// Count-ups and motion switches. Rules:
// - The final value is always in the HTML; JS only animates from 0 towards it.
// - Nothing waits on an animation: the next key press always advances.
// - Reduced motion and ?print-pdf show final values with no animation.

export const isPrint = /print-pdf/gi.test(window.location.search);
export const reducedMotion =
  window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
export const motionOff = isPrint || reducedMotion;

if (motionOff) document.documentElement.classList.add('no-motion');

const COUNT_MS = 1300;
const running = new Map();

// Format n with the same thousands separator and decimals as the final text.
function formatLike(n, final) {
  const decimals = (final.split('.')[1] || '').length;
  const fixed = n.toFixed(decimals);
  if (!final.includes(',')) return fixed;
  const [int, dec] = fixed.split('.');
  const withSep = int.replace(/\B(?=(\d{3})+(?!\d))/g, ',');
  return dec ? `${withSep}.${dec}` : withSep;
}

function finish(el) {
  const raf = running.get(el);
  if (raf) cancelAnimationFrame(raf);
  running.delete(el);
  el.textContent = el.dataset.final;
}

function countUp(el) {
  if (!el.dataset.final) el.dataset.final = el.textContent.trim();
  const final = el.dataset.final;
  const target = parseFloat(final.replace(/,/g, ''));
  if (motionOff || !Number.isFinite(target)) return finish(el);

  finish(el);
  const start = performance.now();
  const ms = Number(el.dataset.ms) || COUNT_MS;
  const tick = (now) => {
    const t = Math.min(1, (now - start) / ms);
    const eased = 1 - Math.pow(1 - t, 3);
    if (t < 1) {
      el.textContent = formatLike(target * eased, final);
      running.set(el, requestAnimationFrame(tick));
    } else {
      finish(el);
    }
  };
  el.textContent = formatLike(0, final);
  running.set(el, requestAnimationFrame(tick));
}

const outsideFragments = (root) =>
  [...root.querySelectorAll('[data-count]')].filter((el) => !el.closest('.fragment'));

export function initMotion(deck) {
  if (motionOff) return;

  const enter = (slide) => {
    if (!slide) return;
    outsideFragments(slide).forEach(countUp);
    // Fragments already visible (e.g. navigating backwards) show final values.
    slide.querySelectorAll('.fragment.visible [data-count]').forEach(finish);
  };
  const leave = (slide) => {
    if (!slide) return;
    slide.querySelectorAll('[data-count]').forEach(finish);
  };

  enter(deck.getCurrentSlide());
  deck.on('slidechanged', (e) => {
    leave(e.previousSlide);
    enter(e.currentSlide);
  });
  deck.on('fragmentshown', (e) => {
    const frags = e.fragments || [e.fragment];
    frags.forEach((f) => f.querySelectorAll('[data-count]').forEach(countUp));
  });
}
