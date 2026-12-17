import { contentSlide } from './frame.js';

const rows = [
  ['Above-corridor returns in a “low-risk” fund', 'TP2 lent at 43% vs a 40% CBRT ceiling; +60% in a year'],
  ['Shares as collateral in a money market fund', 'About a quarter of TP2 was backed by DSTKF shares'],
  ['Counterparties from the manager’s own group', 'Repo with Tera Yatırım; collateral from other Tera companies'],
  ['A few names dominate the portfolio', 'TLY: top five stocks ≈ 75%, two of them Tera group firms'],
  ['Sister funds tied to the same stock', 'TLY’s largest holding = TP2’s largest collateral (DSTKF)'],
];

export default function redflags({ content }) {
  const body = `
  <div class="rf">
    <div class="rf-table">
      <div class="rf-head tilt-in">
        <span>Red flag</span>
        <span>What the fund documents showed</span>
      </div>
      <div class="rf-rows persp">
        ${rows
          .map(
            ([flag, evidence], i) => `
        <div class="rf-row fragment flip">
          <p class="rf-flag"><span class="rf-n num">${i + 1}.</span> ${flag}</p>
          <p class="rf-doc"><span class="hl">${evidence}</span></p>
        </div>`,
          )
          .join('')}
      </div>
    </div>
    <div class="rf-where fragment rise">
      <p><strong>Where to look: </strong>the monthly portfolio report (Portföy Dağılım Raporu) and the Investor Information Form (Yatırımcı Bilgi Formu) on KAP, plus the asset breakdown on TEFAS. The risk score alone is not enough.</p>
    </div>
  </div>`;

  return contentSlide({
    n: 8,
    id: 'redflags',
    eyebrow: 'LESSON FOR INVESTORS',
    title: 'Read the PDF: the red flags were public',
    body,
    source: 'Sources: KAP fund disclosures and portfolio reports (Jul–Aug 2026); CBRT',
    notes: content[8].notes,
  });
}
