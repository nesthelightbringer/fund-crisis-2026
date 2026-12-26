import { notesAside, escapeHtml } from '../content/parse.js';

// Reference list. Optional extra lines (ctx.extraRefs, empty by default) are inserted after the named entry.
const BASE = [
  ['SPK', 'Fund Guide 52/1589; bulletins 2026/60–63; press release (18 Sep)'],
  ['CBRT', 'press releases 2026-38, 2026-41, 2026-45; MPC decision (10 Dec 2026)'],
  ['Treasury', 'Financial Stability Committee (17 Sep)'],
  ['Law No. 7596', 'Official Gazette (27 Oct 2026)'],
  ['KAP', 'fund defaults, repo deals, portfolio reports'],
  ['Destek Faktoring', 'IPO realisation report No. 8'],
  ['Mahfi Eğilmez', '“Fon Krizi” (Oct 2026)'],
  ['Bianet', 'fund crisis in 10 questions (Sep 2026)'],
  ['Fintables, Fonoloji, FVT, fon.org.tr', 'fund portfolio data'],
  ['YatırımX', 'TLY 31 Jul 2026 report analysis'],
  ['Market data', 'Haberturk, NTV, CNBC-e, Bloomberg HT'],
  ['Milliyet, Dünya, Ekonomi Gazetesi', 'manager sizes, FX deposits, timeline'],
  ['Evrensel', 'fund sizes from reports (17 Sep)'],
  ['Kure Ansiklopedi', 'crisis timeline'],
  ['MSCI', 'classification review (Jun); index freeze (15 Oct 2026)'],
  ['S&P DJI / S&P Global Ratings', 'watchlist (7 Jul); rating comments (Oct)'],
  ['YouTube', '“Fonlar Tüm Türkiye’yi Nasıl Dolandırdı?” explainer'],
];

export default function references({ content, extraRefs = [] }) {
  const refs = [...BASE];
  for (const r of extraRefs) {
    const at = refs.findIndex(([name]) => name === r.after);
    refs.splice(at < 0 ? refs.length : at + 1, 0, [r.name, r.text]);
  }

  return `
<section class="slide is-dark refs" data-id="references" data-background-color="#14213D">
  <header class="sl-head">
    <p class="eyebrow">REFERENCES</p>
    <h2 class="title">Sources</h2>
    ${__BUILD__ === 'public' ? '<p class="refs-more"><a href="./research/">Read the research behind this deck</a></p>' : ''}
  </header>
  <div class="sl-body">
    <ul class="ref-list">
      ${refs
        .map(
          ([name, text], i) =>
            `<li class="ref tilt-in" style="--d:${Math.min(i * 35, 600)}ms"><strong>${escapeHtml(name)} — </strong>${escapeHtml(text)}</li>`,
        )
        .join('')}
    </ul>
    <!-- Closing shot: the whole deck as a rising tower. Cards are filled in from the slides at runtime. -->
    <div class="tower fragment custom" aria-hidden="true"><div class="tower-spin"></div></div>
  </div>
  ${notesAside(content[16].notes)}
</section>`;
}
