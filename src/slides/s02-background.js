import { contentSlide } from './frame.js';

const stats = [
  ['<span data-count>2,886</span>', 'investment funds in Turkey (Sep 2026)'],
  ['≈<span data-count>5.9</span> million', 'fund investors'],
  ['≈<span data-count>11.1</span> tn TL', 'total mutual fund assets, end of August 2026'],
];

const reasons = [
  ['Search for real yield', 'Inflation stayed above 30% (31.5% in Feb 2026), pushing savers toward higher-return products'],
  ['Easy access', 'The TEFAS platform let investors buy funds from many managers through a single channel'],
  ['Deposit-like perception', 'Daily liquidity made money market and hedge funds feel like deposit substitutes'],
];

export default function background({ content }) {
  const body = `
  <div class="stat-row">
    ${stats
      .map(
        ([v, label]) => `
    <div class="stat">
      <div class="stat-value num">${v}</div>
      <div class="stat-label">${label}</div>
    </div>`,
      )
      .join('')}
  </div>
  <ol class="reasons">
    ${reasons
      .map(
        ([h, t], i) => `
    <li class="reason fragment rise">
      <span class="step-dot">${i + 1}</span>
      <div><p class="reason-head">${h}</p><p class="reason-text">${t}</p></div>
    </li>`,
      )
      .join('')}
  </ol>`;

  return contentSlide({
    n: 2,
    id: 'background',
    eyebrow: 'BACKGROUND',
    title: 'Why savers crowded into investment funds',
    body,
    source: 'Sources: Ministry of Trade (16 Sep 2026); Bianet; Trading Economics',
    notes: content[2].notes,
  });
}
