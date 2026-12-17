import { contentSlide } from './frame.js';

// Loop stage is 700×490 px. Numbered nodes sit on a circle; text cards sit in the four corners,
// so every arc between nodes stays visible. Clockwise: 1 top-left → 2 top-right → 3 bottom-right → 4 bottom-left.
const CX = 350;
const CY = 245;
const R = 150;
const GAP = 14; // degrees kept clear around each node
const ANGLES = [225, 315, 405, 495];

const xy = (deg) => {
  const a = (deg * Math.PI) / 180;
  return [CX + R * Math.cos(a), CY + R * Math.sin(a)];
};
const pt = (deg) => xy(deg).map((v) => v.toFixed(1)).join(' ');
const arc = (from, to) => `M ${pt(from + GAP)} A ${R} ${R} 0 0 1 ${pt(to - GAP)}`;

const steps = [
  'Funds gather most of the free float of a small, thinly traded stock',
  'Trades between related funds and accounts set ever-higher prices',
  'Fund value and returns jump on paper, while the cash inside stays the same',
  'High returns pull in new cash; early holders can exit with it',
];

export default function mechanism({ content }) {
  // Key presses: 1 · 2 (+arc) · 3 (+arc) · 4 (+arc, closing arc, sentence) · TLY panel.
  const arcs = ANGLES.map((a, i) => {
    const d = arc(a, ANGLES[(i + 1) % 4] + (i === 3 ? 360 : 0));
    // Stroke and arrowhead are separate paths so the head appears only when the line arrives.
    return `
        <g class="loop-seg fragment" data-fragment-index="${i === 3 ? 3 : i + 1}">
          <path class="loop-arc" d="${d}" pathLength="1"/>
          <path class="loop-tip" d="${d}" marker-end="url(#loop-head)"/>
        </g>`;
  }).join('');

  const nodes = steps
    .map((t, i) => {
      const [x, y] = xy(ANGLES[i]);
      return `
      <div class="loop-step loop-step--${i + 1} fragment rise" data-fragment-index="${i}">
        <span class="step-dot loop-node" style="left:${x.toFixed(1)}px;top:${y.toFixed(1)}px">${i + 1}</span>
        <p class="loop-card">${t}</p>
      </div>`;
    })
    .join('');

  const body = `
  <div class="mech">
    <div class="loop">
      <svg class="loop-svg" viewBox="0 0 700 490" aria-hidden="true">
        <defs>
          <marker id="loop-head" viewBox="0 0 10 10" refX="6" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
            <path d="M0 0 L10 5 L0 10 z" fill="#B3261E"/>
          </marker>
        </defs>
        <circle class="loop-track" cx="${CX}" cy="${CY}" r="${R}"/>
        ${arcs}
      </svg>
      ${nodes}
      <p class="loop-repeat fragment rise" data-fragment-index="3">…and the cycle repeats, as long as new money keeps arriving and nobody needs to sell.</p>
    </div>

    <aside class="mech-panel panel-dark fragment rise" data-fragment-index="4">
      <div class="mech-big num"><span data-count data-ms="1500">4,233</span>%</div>
      <p class="mech-lead">Example: Tera Portföy’s first hedge fund <span class="nowrap">(<span class="badge badge--hedge">TLY</span>)</span>, reported 2025 return</p>
      <div class="mech-bars" aria-hidden="true">
        <div class="mech-bar-row"><span class="mech-bar-label">TLY</span><span class="mech-bar-track"><span class="mech-bar mech-bar--tly"></span></span><span class="mech-bar-val">4,233%</span></div>
        <div class="mech-bar-row"><span class="mech-bar-label">BIST 100</span><span class="mech-bar-track"><span class="mech-bar mech-bar--bist"></span></span><span class="mech-bar-val">14.6%</span></div>
      </div>
      <p class="mech-rest">versus 14.6% for the BIST 100. Its assets grew from 889 million to 35.3 billion TL, and its investors from 11 to 43,228.</p>
    </aside>
  </div>`;

  return contentSlide({
    n: 4,
    id: 'mechanism',
    eyebrow: 'HOW THE FUNDS WORKED',
    title: 'A self-reinforcing valuation loop',
    body,
    source:
      'Sources: SPK statement (18 Sep 2026); Bianet; explainer video “Fonlar Tüm Türkiye’yi Nasıl Dolandırdı?”. Allegations are under judicial investigation.',
    notes: content[4].notes,
  });
}
