import { contentSlide } from './frame.js';

// Rate ladder on a zero baseline (0–45%), so the gaps are shown honestly.
const SCALE = 45;
const w = (v) => `${((v / SCALE) * 100).toFixed(3)}%`;

const rates = [
  ['CBRT policy rate', 37, '#5B6472'],
  ['CBRT overnight lending (ceiling)', 40, '#14213D'],
  ['TP2 repo with Tera Yatırım', 43, '#B3261E'],
];

export default function tp2({ content }) {
  // PRY: 188 m → 110.7 bn TL drawn as squares whose AREAS keep the true ratio.
  const big = 104;
  const small = big * Math.sqrt(188 / 110700);

  const body = `
  <div class="tp2">
    <div class="tp2-left">
      <p class="tp2-intro tilt-in">On 31 Aug, <strong>62.6%</strong> of <span class="badge badge--mmf">TP2</span> (≈128&nbsp;bn&nbsp;TL) was reverse repo. About <strong>50.6&nbsp;bn&nbsp;TL, a quarter of the fund, was backed by Destek Faktoring (DSTKF) shares</strong>: the largest holding of its sister fund <span class="badge badge--hedge">TLY</span>.</p>

      <p class="chart-title tilt-in" style="--d:120ms">The interest rate behind the extra return</p>
      <div class="ladder">
        ${rates
          .map(
            ([label, v, c], i) => `
        <div class="ladder-row fragment rise${i === 2 ? ' ladder-row--hot' : ''}" data-fragment-index="${i}">
          <span class="ladder-label">${label}</span>
          <span class="ladder-track">
            <span class="hbar${i === 1 ? ' hbar--flush' : ''}" style="--w:${w(v)};--c:${c};--d:80ms"></span>
            <span class="limit-line limit-line--ceiling" style="left:${w(40)}" aria-hidden="true"></span>
          </span>
          <span class="ladder-val num">${v}%</span>
        </div>`,
          )
          .join('')}
      </div>

      <p class="tp2-quote fragment rise" data-fragment-index="2">Lending above the central bank’s own ceiling is a credit risk premium, not skill. The collateral was a stock in which its sister fund held ≈32% of the free float.</p>
    </div>

    <div class="tp2-right persp">
      <div class="tp2-card fragment flip" data-fragment-index="3">
        <p class="tp2-card-label">TP2 before the default</p>
        <p class="tp2-big num">+<span data-count>60.4</span>%</p>
        <p class="tp2-card-text">one-year return; 224&nbsp;bn&nbsp;TL from 167,000 investors; defaulted on 16 Sep</p>
      </div>
      <div class="tp2-card tp2-card--pry fragment flip" data-fragment-index="4">
        <p class="tp2-card-label">Pusula’s money market fund (<span class="badge badge--mmf">PRY</span>), net assets</p>
        <div class="pry">
          <div class="pry-squares" aria-hidden="true">
            <span class="pry-sq pry-sq--small" style="--s:${small.toFixed(1)}px"></span>
            <span class="pry-sq pry-sq--big" style="--s:${big}px"></span>
          </div>
          <div>
            <p class="pry-val num">188 m → 110.7 bn TL</p>
            <p class="tp2-card-text">end-2024 to August 2026</p>
          </div>
        </div>
      </div>
    </div>
  </div>`;

  return contentSlide({
    n: 7,
    id: 'tp2',
    eyebrow: 'INSIDE THE FUNDS · TP2',
    title: 'Why a “risk 2” money market fund paid more',
    body,
    source:
      'Sources: KAP portfolio report (31 Aug 2026) via fon.org.tr and Fonoloji; KAP repo disclosure (8 Jul 2026); CBRT; Evrensel (17 Sep 2026)',
    notes: content[7].notes,
  });
}
