import { contentSlide } from './frame.js';

// September index change: bars hang down from a zero line, lengths in true proportion.
const PX_PER_PT = 8.4; // 35 points → 294 px
const indices = [
  ['BIST 30', 'largest 30', '−', '9.8', '%', 9.8, '#14213D'],
  ['BIST 100', 'main index', '−', '16.65', '%', 16.65, '#2F5D8A'],
  ['BIST All-100', 'outside the 100', '≈−', '35', '%', 35, '#B3261E'],
];

const days = [
  ['↓', '16 Sep: −5.54%', 'BIST 100 closes at 13,123; the index circuit breaker halts trading for about 20 minutes', 'down'],
  ['↑', '17 Sep: +2.95%', 'Rebound after the policy announcements; the banking index rises 8.88%', 'up'],
  ['↓', 'September overall', 'BIST 100’s weakest month since 2008; the All-100 had its worst month since its 2009 launch', 'down'],
];

export default function equities({ content }) {
  const cols = indices
    .map(
      ([name, sub, pre, v, post, n, c], i) => `
      <div class="eq-col">
        <p class="eq-name">${name}</p>
        <p class="eq-sub">${sub}</p>
        <div class="eq-well">
          <span class="vbar vbar--down" style="--h:${(n * PX_PER_PT).toFixed(1)}px;--c:${c};--d:${200 + i * 160}ms"></span>
          <p class="eq-val num">${pre}<span data-count>${v}</span>${post}</p>
        </div>
      </div>`,
    )
    .join('');

  const body = `
  <div class="eq">
    <div class="eq-left">
      <p class="chart-title tilt-in">Index change in September 2026 (TL terms)</p>
      <div class="eq-chart">
        ${cols}
      </div>
    </div>
    <div class="eq-right persp">
      ${days
        .map(
          ([icon, head, text, dir]) => `
      <div class="day-card day-card--${dir} fragment flip">
        <span class="icon-dot day-icon">${icon}</span>
        <div><p class="day-head num">${head}</p><p class="day-text">${text}</p></div>
      </div>`,
        )
        .join('')}
    </div>
  </div>`;

  return contentSlide({
    n: 12,
    id: 'equities',
    eyebrow: 'MARKET IMPACT',
    title: 'Equities: smaller stocks took the hardest hit',
    body,
    source: 'Sources: Borsa İstanbul via Haberturk, NTV, CNBC-e; Mahfi Eğilmez (Oct 2026)',
    notes: content[12].notes,
  });
}
