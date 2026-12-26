import { contentSlide } from './frame.js';

const rules = [
  ['Stake in a company whose free float is below 25%', 'At most 8% of its circulating shares'],
  ['Companies with a higher free float', 'Cap steps down to 6%, 4% and 2%', 'stairs'],
  ['Positions each above 5% of the portfolio', 'Together at most 20% of the portfolio'],
  ['BIST 30 shares held by these funds', 'Not counted in the limits above'],
  ['Related parties, valuation, money market funds', 'Stricter rules and disclosure'],
];

const why = [
  'Portfolios were concentrated in illiquid stocks whose prices largely reflected the funds’ own buying.',
  'Complying with the limits, or paying redemptions, meant selling into thin markets and pushing those prices down.',
  'When some funds could not pay on time, investors rushed to exit and the pressure spread.',
];

// The 8 → 6 → 4 → 2 caps as a small descending staircase (heights in true proportion).
const stairs = `<span class="stairs" aria-hidden="true">${[8, 6, 4, 2]
  .map((v, i) => `<span class="stair" style="--h:${v * 4.5}px;--d:${300 + i * 110}ms"></span>`)
  .join('')}</span>`;

export default function trigger({ content }) {
  const body = `
  <div class="trg">
    <div class="trg-table tilt-in">
      <div class="trg-head"><span>New rule for hedge (serbest) funds</span><span>Limit</span></div>
      ${rules
        .map(
          ([rule, limit, extra], i) => `
      <div class="trg-row tilt-in" style="--d:${120 + i * 90}ms">
        <p class="trg-rule">${rule}</p>
        <p class="trg-limit">${limit}${extra ? stairs : ''}</p>
      </div>`,
        )
        .join('')}
    </div>

    <aside class="trg-panel panel-dark">
      <p class="trg-panel-title">Why it broke the model</p>
      <ol class="chain">
        ${why
          .map(
            (t, i) => `
        <li class="chain-step fragment rise">
          <span class="chain-n num">${i + 1}</span>
          <p>${t}</p>
        </li>`,
          )
          .join('')}
      </ol>
    </aside>
  </div>`;

  return contentSlide({
    n: 9,
    id: 'trigger',
    eyebrow: 'WHY NOW',
    title: 'The trigger: the 28 August Fund Guide',
    body,
    source: 'Sources: SPK Board Decision 52/1589 (28 Aug 2026); Bianet; Fintables; Bloomberg HT',
    notes: content[9].notes,
  });
}
