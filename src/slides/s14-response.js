import { contentSlide } from './frame.js';

const cols = [
  ['Stability Committee · 17 Sep', 'Calm expectations', ['Problem “temporary and manageable,” limited to part of the fund market', 'No structural risk to Borsa İstanbul']],
  ['CBRT · 17 Sep', 'Add TL liquidity', ['Larger weekly repo funding (300&nbsp;bn&nbsp;TL auction)', 'Higher interbank borrowing limits', 'Lower collateral haircuts']],
  ['SPK · 17–22 Sep', 'Isolate the problem', ['131 funds closed and liquidated', 'Margin equity ratio 35% → 20%', 'Buy-back value cap suspended', 'Liquidation window 3 → 6 months'], true],
];

export default function response({ content }) {
  const body = `
  <div class="rsp">
    <div class="rsp-cols persp">
      ${cols
        .map(
          ([who, aim, items, hot], i) => `
      <div class="rsp-col fragment flip${hot ? ' rsp-col--hot' : ''}">
        <div class="rsp-top">
          <span class="step-dot${hot ? '' : ' step-dot--navy'}">${i + 1}</span>
          <p class="rsp-who num">${who}</p>
        </div>
        <p class="rsp-aim">${aim}</p>
        <ul class="rsp-list">${items.map((t) => `<li>${t}</li>`).join('')}</ul>
      </div>`,
        )
        .join('')}
    </div>
    <div class="rsp-strip">
      <p class="rsp-card fragment rise"><strong>Monetary policy: </strong>rate held at 37% on 10 Sep; cut to 36% on 22 Oct, the first cut in nine months; held at 36% on 10 Dec</p>
      <p class="rsp-card fragment rise"><strong>Legislation: </strong>Law No. 7596 (27 Oct) set the rules for liquidation and investor payouts</p>
    </div>
  </div>`;

  return contentSlide({
    n: 14,
    id: 'response',
    eyebrow: 'POLICY RESPONSE',
    title: 'Three institutions moved on the same morning',
    body,
    source: 'Sources: Ministry of Treasury and Finance; CBRT press releases 2026-38, 2026-41, 2026-45 and MPC decision (10 Dec 2026); SPK Bulletins 2026/60–63',
    notes: content[14].notes,
  });
}
