import { contentSlide } from './frame.js';

// Log scale for the valuation multiples: 1× to 1,000× (three decades).
const logW = (v) => `${((Math.log10(v) / 3) * 100).toFixed(2)}%`;

const logBars = (dstkf, sector) => `
  <span class="logviz" aria-hidden="true">
    <span class="hbar hbar--thin" style="--w:${logW(dstkf)};--c:#B3261E;--d:250ms"></span>
    <span class="hbar hbar--thin" style="--w:${logW(sector)};--c:#5B6472;--d:400ms"></span>
  </span>`;

export default function dstkf({ content }) {
  // IPO price vs portfolio valuation as two columns: heights in the true 46.98 : 2,320 ratio.
  const tall = 118;
  const short = (tall * 46.98) / 2320;

  const body = `
  <div class="dst">
    <div class="dst-left">
      <div class="dst-hero panel-dark tilt-in">
        <div class="dst-mult num">≈<span data-count>49</span>×</div>
        <p class="dst-hero-text"><strong>the IPO price. </strong>Listed in February 2025 at 46.98&nbsp;TL; valued at about 2,320&nbsp;TL a share in TLY’s portfolio on 4 September 2026.</p>
        <div class="dst-cols" aria-hidden="true">
          <div class="dst-col"><span class="vbar" style="--h:${short.toFixed(1)}px;--c:#C9D3E3"></span><span class="dst-col-val num">46.98</span></div>
          <div class="dst-col"><span class="vbar" style="--h:${tall}px;--c:#F2A65A"></span><span class="dst-col-val num">≈2,320</span></div>
        </div>
        <div class="three-host three-host--dst" data-scene="dstkf" aria-hidden="true">
          <span class="t3-label num">46.98</span><span class="t3-label num">≈2,320</span>
        </div>
      </div>

      <div class="dst-table-wrap fragment rise">
        <table class="dst-table">
          <thead>
            <tr><th>Implied valuation (4 Sep 2026)</th><th>DSTKF</th><th>Sector median*</th><th class="logviz-head"><span>1×</span><span>10×</span><span>100×</span><span>1,000×</span></th></tr>
          </thead>
          <tbody>
            <tr><td>Market value</td><td class="num hot">≈773 bn TL</td><td class="num">–</td><td></td></tr>
            <tr><td>Price / book value</td><td class="num hot">≈52×</td><td class="num">1.4×</td><td>${logBars(52, 1.4)}</td></tr>
            <tr><td>Price / earnings (12 months to Jun 2026)</td><td class="num hot">≈158×</td><td class="num">4.7×</td><td>${logBars(158, 4.7)}</td></tr>
            <tr><td>Share of free float held by TLY</td><td class="num hot">≈32%</td><td class="num">–</td><td></td></tr>
          </tbody>
        </table>
        <p class="logviz-note" aria-hidden="true"><span class="key key--red"></span>DSTKF <span class="key key--gray"></span>sector median · log scale</p>
      </div>
    </div>

    <aside class="dst-panel panel-dark fragment rise">
      <p class="dst-panel-title">Fundamentals fell behind</p>
      <p class="dst-panel-sub">Company report: 9M 2026 vs the 2026 forecast behind the IPO price</p>
      <div class="gauge">
        <p><strong>Net profit: </strong>35% of forecast</p>
        <span class="gauge-track"><span class="gauge-fill" style="--w:35%"></span></span>
      </div>
      <div class="gauge">
        <p><strong>Factoring receivables: </strong>53% of forecast</p>
        <span class="gauge-track"><span class="gauge-fill" style="--w:53%"></span></span>
      </div>
      <div class="gauge gauge--over">
        <p><strong>Non-performing receivables: </strong>3.8&nbsp;bn&nbsp;TL vs 86&nbsp;m&nbsp;TL forecast (≈45×)</p>
        <span class="gauge-track"><span class="gauge-fill" style="--w:100%"></span><span class="gauge-mark" style="--w:${((86 / 3800) * 100).toFixed(2)}%"></span></span>
      </div>
      <p class="dst-panel-note">IPO projections used Tera Yatırım’s estimates: the group whose funds later held the stock.</p>
    </aside>
  </div>`;

  return contentSlide({
    n: 6,
    id: 'dstkf',
    eyebrow: 'INSIDE THE FUNDS · TLY’S LARGEST HOLDING',
    title: 'Destek Faktoring: price versus fundamentals',
    body,
    source:
      'Sources: Destek Faktoring, IPO Assumptions Realisation Report No. 8 (KAP, 23 Nov 2026); financial report, 30 Jun 2026 (KAP); TLY portfolio report, 4 Sep 2026 (KAP). *Domestic peers in the IPO report. Market value assumes 333.3 m shares.',
    notes: content[6].notes,
  });
}
