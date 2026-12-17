// Optional 3D layer. The 2D deck is always complete on its own; 3D is drawn on top only when
// every check passes. Any failure (no WebGL, lost context, print, reduced motion, speaker-view
// copies, ?flat, or the D key) leaves or returns the deck to plain 2D.
import { WebGLRenderer } from 'three';
import { motionOff } from './motion.js';

const params = new URLSearchParams(window.location.search);
const isSpeakerCopy = /receiver/i.test(window.location.search); // notes plugin iframes

const factories = {};
export function registerScene(id, factory) {
  factories[id] = factory;
}

let deckRef = null;
let renderer = null;
let enabled = false;
let active = null; // { id, sc, host }
let raf = 0;
const built = new Map();

function setEnabled(on) {
  enabled = on;
  document.documentElement.classList.toggle('has-3d', on);
}

function stop() {
  cancelAnimationFrame(raf);
  raf = 0;
  if (active) {
    active.sc.leave?.();
    active = null;
  }
}

function activate(slide) {
  stop();
  if (!enabled || !renderer || !slide || deckRef.isOverview()) return;
  const host = slide.querySelector('.three-host');
  if (!host || !factories[host.dataset.scene]) return;

  const id = host.dataset.scene;
  let sc = built.get(id);
  if (!sc) {
    sc = factories[id](host);
    built.set(id, sc);
  }
  host.appendChild(renderer.domElement);
  // offsetWidth/Height are layout sizes, unaffected by Reveal's scale transform.
  const w = host.offsetWidth;
  const h = host.offsetHeight;
  renderer.setSize(w, h, false);
  renderer.domElement.style.width = `${w}px`;
  renderer.domElement.style.height = `${h}px`;
  sc.resize(w, h);
  sc.enter(performance.now());
  active = { id, sc, host };

  const loop = (now) => {
    sc.update(now);
    renderer.render(sc.scene, sc.camera);
    raf = requestAnimationFrame(loop);
  };
  raf = requestAnimationFrame(loop);
}

function disable() {
  stop();
  setEnabled(false);
}

export function init3d(deck) {
  deckRef = deck;
  if (motionOff || isSpeakerCopy) return;
  const root = document.documentElement;
  if (params.has('flat')) {
    root.classList.add('flat');
    return;
  }

  // Presentation-day kill switch: D turns every 3D effect (WebGL and CSS) off and on instantly.
  deck.addKeyBinding({ keyCode: 68, key: 'D', description: 'Toggle 3D effects' }, () => {
    const flat = root.classList.toggle('flat');
    if (flat) disable();
    else if (renderer) {
      setEnabled(true);
      activate(deck.getCurrentSlide());
    }
  });

  try {
    renderer = new WebGLRenderer({ antialias: true, alpha: true, powerPreference: 'high-performance' });
  } catch {
    renderer = null;
    return; // no WebGL: stay 2D
  }
  if (!renderer.getContext()) {
    renderer = null;
    return;
  }
  renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 1.5));
  renderer.domElement.className = 'three-canvas';
  renderer.domElement.setAttribute('aria-hidden', 'true');
  renderer.domElement.addEventListener('webglcontextlost', (e) => {
    e.preventDefault();
    disable();
    renderer = null; // context is gone for good: D must not switch 3D back on (it would hide the 2D towers)
  });

  setEnabled(true);
  deck.on('slidechanged', (e) => activate(e.currentSlide));
  deck.on('overviewshown', stop);
  deck.on('overviewhidden', () => activate(deck.getCurrentSlide()));

  activate(deck.getCurrentSlide());
}

// Small deterministic RNG so the scene looks the same every time.
export function rng(seed) {
  let a = seed >>> 0;
  return () => {
    a = (a + 0x6d2b79f5) >>> 0;
    let t = a;
    t = Math.imul(t ^ (t >>> 15), t | 1);
    t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

export const easeOut = (t) => 1 - Math.pow(1 - Math.min(Math.max(t, 0), 1), 3);
export const easeIn = (t) => Math.pow(Math.min(Math.max(t, 0), 1), 2);
