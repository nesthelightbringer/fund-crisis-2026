import { contentSlide } from './frame.js';

// One scale for every row (0–92% of the fund), so the stacked "top five" bar is comparable
// with the single holdings and with the 20% Guide limit.
const SCALE = 92;
const w = (v) => `${((v / SCALE) * 100).toFixed(3)}%`;

const holdings = [
  // [ticker, rest of label, value, colour, Tera group firm?]
  ['DSTKF', 'Destek Faktoring', 25.3, '#B3261E', false],
  ['OZATD', 'Özata Denizcilik', 20.2, '#C8473D', false],
  ['TEHOL', 'Tera group', 14.4, '#8E1E18', true],
  ['TRHOL', 'Tera group', 8.5, '#A0302A', true],
  ['PEKGY', 'Peker GYO', 6.4, '#D9705F', false],
];

const flags = [
  ['!', '87% in shares', 'Almost no cash buffer: reverse repo 2.7%, deposits 0.5% (17 Sep)'],
  ['!', 'Borrowed through repo', 'Repo at −7.6% of fund value: leverage on top of illiquid stocks'],
  ['!', 'Lending to its own group', 'In July, ≈14% of the fund was reverse repo with Tera Yatırım at 43%'],
  ['i', 'VİOP: marginal', 'Futures margin only 0.18% of the fund; the leverage came from repo'],
];

export default function tly({ content }) {
  const rows = holdings
    .map(
      ([t, name, v, c, group], i) => `
      <div class="hold-row">
        <span class="hold-label"><span class="badge badge--stock">${t}</span> · ${name}</span>
        <span class="hold-track">
          <span class="hbar${group ? ' hbar--hatch' : ''}" style="--w:${w(v)};--c:${c};--d:${150 + i * 90}ms"></span>
          <span class="hold-val num"><span data-count>${v}</span>%</span>
        </span>
      </div>`,
    )
    .join('');

  // Stacked bar: the same five holdings laid end to end. Segments share the bar in proportion
  // to their weights; the bar's total length is the reported 74.9%.
  const sum = holdings.reduce((s, h) => s + h[2], 0);
  const segments = holdings
    .map(
      ([, , v, c, group], i) =>
        `<span class="hbar hold-seg${group ? ' hbar--hatch' : ''}" style="--w:${((v / sum) * 100).toFixed(3)}%;--c:${c};--d:${200 + i * 120}ms"></span>`,
    )
    .join('');

  const body = `
  <div class="tly">
    <div class="tly-chart tilt-in">
      <p class="chart-title">Largest holdings, % of fund (KAP report, week of 31 Aug 2026)</p>
      <div class="hold-rows">${rows}</div>
      <div class="hold-agg fragment rise">
        <div class="hold-row hold-row--agg">
          <span class="hold-label"><strong>Top five together</strong></span>
          <span class="hold-track">
            <span class="hold-stack" style="width:${w(74.9)}">${segments}</span>
            <span class="hold-val num"><span data-count>74.9</span>%</span>
            <span class="limit-line" style="left:${w(20)}" aria-hidden="true"></span>
          </span>
        </div>
        <div class="hold-row hold-row--limit">
          <span class="hold-label"><strong>New Guide limit</strong></span>
          <span class="hold-track">
            <span class="hbar hbar--flush" style="--w:${w(20)};--c:#5B6472;--d:150ms"></span>
            <span class="hold-val num">20%</span>
            <span class="limit-line" style="left:${w(20)}" aria-hidden="true"></span>
          </span>
        </div>
      </div>
    </div>

    <div class="tly-flags persp">
      ${flags
        .map(
          ([icon, head, text]) => `
      <div class="flag-card fragment flip">
        <span class="icon-dot${icon === 'i' ? ' icon-dot--info' : ''}">${icon}</span>
        <div><p class="flag-head">${head}</p><p class="flag-text">${text}</p></div>
      </div>`,
        )
        .join('')}
    </div>
  </div>`;

  return contentSlide({
    n: 5,
    id: 'tly',
    eyebrow: 'INSIDE THE FUNDS · TLY',
    title: 'Tera’s flagship hedge fund: five stocks, little cash',
    body,
    source:
      'Sources: KAP portfolio reports via Fintables, FVT and Fonoloji; YatırımX analysis of the 31 Jul 2026 report. Risk value 7 of 7.',
    notes: content[5].notes,
  });
}
