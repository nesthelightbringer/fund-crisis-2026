import Reveal from 'reveal.js';
import RevealNotes from 'reveal.js/plugin/notes/notes.esm.js';
import 'reveal.js/dist/reveal.css';
import './styles/fonts.css';
import './styles/theme.css';
import './styles/slides.css';

import { buildDeck } from './slides/index.js';
import { initMotion, isPrint, motionOff } from './lib/motion.js';
import { init3d, registerScene } from './lib/scene3d.js';
import { coverScene } from './scenes/cover.js';
import { dstkfScene } from './scenes/dstkf.js';
import { buildTower } from './lib/tower.js';

document.documentElement.dataset.build = __BUILD__;
document.querySelector('.reveal .slides').innerHTML = buildDeck();
buildTower(document.querySelector('.reveal .slides'));
// Slide 16 tower is hidden in flat / reduced-motion / print: don't leave it as a dead key press.
if (motionOff || new URLSearchParams(window.location.search).has('flat')) {
  document.querySelector('.tower')?.classList.remove('fragment', 'custom');
}

registerScene('cover', coverScene);
registerScene('dstkf', dstkfScene);

const deck = new Reveal({
  width: 1280,
  height: 720,
  margin: 0.03,
  minScale: 0.2,
  maxScale: 2.5,
  center: false,
  hash: true,
  controls: __BUILD__ === 'public', // arrows only on the web version; the class deck is driven by keyboard/clicker
  controlsLayout: 'edges',          // left/right edges: keeps the bottom-right free for the slide number
  controlsTutorial: false,
  progress: true,
  slideNumber: 'c/t',
  totalTime: 900, // speaker view pacing: 15 minutes
  transition: 'fade',
  transitionSpeed: 'fast',
  backgroundTransition: 'none',
  pdfSeparateFragments: false,
  pdfMaxPagesPerSlide: 1,
  plugins: [RevealNotes],
});

// Wait for the embedded fonts so count-ups and layout never jump.
const fontsReady = document.fonts ? document.fonts.ready : Promise.resolve();
fontsReady.then(() =>
  deck.initialize().then(() => {
    if (!isPrint) {
      initMotion(deck);
      init3d(deck);
    }
    window.deck = deck;
  }),
);
