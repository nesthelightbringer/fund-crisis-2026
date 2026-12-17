import { contentSlide } from './frame.js';

const phases = [
  {
    key: 'before',
    label: 'BEFORE: WARNINGS',
    items: [
      ['Dec 2025', 'SPK forms a working group on abnormal price moves in low-float stocks'],
      ['23 Jun 2026', 'MSCI flags possible coordinated trading through fund holdings; information-flow score cut to “−”'],
      ['7 Jul', 'S&amp;P Dow Jones Indices puts Turkey on its watchlist: Special Measures / Frontier'],
      ['Jul', 'SPK free-float framework; tighter TEFAS rules take effect on 20 Jul'],
      ['28 Aug', 'New Fund Guide caps concentration and related-party deals'],
    ],
  },
  {
    key: 'during',
    label: 'DURING: THE CRASH',
    items: [
      ['9 Sep', 'Tera announces talks to take over the struggling Pusula group'],
      ['15 Sep', 'Pusula Portföy reports missed redemption payments'],
      ['16 Sep', 'Tera’s TP2 and THF default; BIST 100 −5.54%, circuit breaker trips'],
      ['17 Sep', 'Stability Committee, CBRT liquidity, SPK closes 131 funds'],
    ],
  },
  {
    key: 'after',
    label: 'AFTER: RESPONSE AND OUTLOOK',
    items: [
      ['2 Oct', 'S&amp;P Global Ratings: response “swift and convincing”; rating unaffected'],
      ['15 Oct', 'MSCI freezes Turkey index changes; downgrade risk by mid-2027'],
      ['22 Oct', 'CBRT cuts the policy rate from 37% to 36%'],
      ['27 Oct', 'Law No. 7596: liquidation and payout framework'],
      ['27 Nov', '≈199.6&nbsp;bn TL paid to ≈445,000 investors (122 of 131 funds)'],
      ['Jun 2027', 'MSCI reassessment: possible consultation on Frontier status', 'open'],
    ],
  },
];

export default function timeline({ content }) {
  const body = `
  <div class="tl">
    ${phases
      .map(
        (p) => `
    <div class="tl-col tl-col--${p.key} fragment rise">
      <p class="tl-phase">${p.label}</p>
      <ol class="tl-list">
        ${p.items
          .map(
            ([date, text, flag], j) => `
        <li class="tl-item${flag ? ' tl-item--' + flag : ''}" style="--i:${j}">
          <span class="tl-dot" aria-hidden="true"></span>
          <p class="tl-date num">${date}</p>
          <p class="tl-text">${text}</p>
        </li>`,
          )
          .join('')}
      </ol>
    </div>`,
      )
      .join('')}
  </div>`;

  return contentSlide({
    n: 3,
    id: 'timeline',
    eyebrow: 'TIMELINE',
    title: 'Warnings, crash, aftermath: late 2025 to mid-2027',
    body,
    source:
      'Sources: MSCI (23 Jun, 15 Oct 2026); S&amp;P DJI (7 Jul 2026); S&amp;P Global Ratings (Oct 2026); SPK; KAP; CBRT; Law No. 7596; Fund Coordination Board (27 Nov 2026)',
    notes: content[3].notes,
  });
}
