import { contentSlide } from './frame.js';

// Two parallel timelines split by the crash: everything above the line came before it.
const item = (date, text, hot, same) => `
        <div class="wd-item">
          <span class="wd-date num${hot ? ' wd-date--hot' : ''}${same ? ' wd-date--same' : ''}">${date}</span>
          <p class="wd-text">${text}</p>
        </div>`;

export default function watchdogs({ content }) {
  const body = `
  <div class="wd">
    <div class="wd-grid">
      <div class="wd-headcell tilt-in">
        <p class="wd-name">MSCI</p>
        <p class="wd-sub">Index provider: decides Emerging vs Frontier status</p>
      </div>
      <div class="wd-headcell tilt-in" style="--d:120ms">
        <p class="wd-name">S&amp;P</p>
        <p class="wd-sub">Two separate arms: index provider and credit rating agency</p>
      </div>

      <div class="wd-cell fragment rise" data-fragment-index="0">
        ${item('23 Jun', 'Flags “possible coordinated trading through fund holdings” in smaller listed companies; information-flow score cut from + to −')}
        ${item('23 Jun', 'Warns of a formal consultation on Turkey’s status without credible progress by the November 2026 review', false, true)}
      </div>
      <div class="wd-cell fragment rise" data-fragment-index="2">
        ${item('7 Jul', 'S&amp;P Dow Jones Indices: Turkey on the 2026/27 watchlist, Emerging → Special Measures / Frontier', true)}
      </div>

      <div class="wd-crash tilt-in" style="--d:200ms" aria-hidden="true"><span class="wd-crash-label num">16 Sep</span></div>

      <div class="wd-cell fragment rise" data-fragment-index="1">
        ${item('15 Oct', 'Freezes Turkey index changes: no new additions or weight increases. Downgrade consultation possible if no progress by June 2027', true)}
      </div>
      <div class="wd-cell fragment rise" data-fragment-index="3">
        ${item('2 Oct', 'S&amp;P Global Ratings: policy response “swift and convincing”; no pressure on the BB− (stable) rating')}
        ${item('Oct', 'No financial contagion; risk lies in how unresolved liquidations and compensation are handled')}
      </div>
    </div>

    <div class="wd-why fragment rise" data-fragment-index="4">
      <p><strong>Why it matters: </strong>Emerging-market index funds and mandates manage trillions of dollars and must sell a market that drops to Frontier. Status is easier to lose than to regain: Greece needed 13 years to win back Developed status.</p>
    </div>
  </div>`;

  return contentSlide({
    n: 13,
    id: 'watchdogs',
    eyebrow: 'GLOBAL WATCHDOGS',
    title: 'MSCI and S&amp;P: the alarm rang before the crash',
    body,
    source:
      'Sources: MSCI press releases (Jun and 15 Oct 2026); S&amp;P DJI Country Classification Watchlist (7 Jul 2026); S&amp;P Global Ratings via AA, Daily Sabah, Türkiye Today (Oct 2026)',
    notes: content[13].notes,
  });
}
