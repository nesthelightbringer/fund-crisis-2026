import { contentSlide } from './frame.js';

const lessons = [
  ['Liquidity mismatch is the core risk.', ' Daily redemptions backed by illiquid assets invite a run, as the UK’s Woodford fund showed in 2019.'],
  ['Valuation can be self-referential.', ' In thinly traded stocks, “market price” may mostly reflect the fund’s own buying.'],
  ['Timing of regulation matters.', ' Limits work best before risk builds up; tightening an already concentrated market can itself start the unwind.'],
  ['High inflation pushes savers up the risk curve.', ' The search for real returns made complex funds feel like safe savings products.'],
  ['Contagion was contained, but trust is the asset.', ' Banks and the lira held; transparency in liquidation is what rebuilds confidence.'],
];

export default function lessonsSlide({ content }) {
  const body = `
  <ol class="les">
    ${lessons
      .map(
        ([lead, rest], i) => `
    <li class="les-row fragment rise${i === 4 ? ' les-row--last' : ''}">
      <span class="les-n num">${i + 1}</span>
      <p class="les-text"><strong>${lead}</strong>${rest}</p>
    </li>`,
      )
      .join('')}
  </ol>`;

  return contentSlide({
    n: 15,
    id: 'lessons',
    eyebrow: 'TAKEAWAYS',
    title: 'Lessons for Turkey’s financial architecture',
    body,
    source: 'Sources: author’s synthesis; Mahfi Eğilmez (Oct 2026); SPK',
    notes: content[15].notes,
  });
}
