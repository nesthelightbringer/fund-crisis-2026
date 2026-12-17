import { contentSlide } from './frame.js';

const managers = [
  ['Tera', 531, 5, true],
  ['Pusula', 95, 12, true],
  ['Atlas', 68, 16],
  ['Pardus', 66, 42],
  ['Hedef', 54, 28],
  ['Bulls', 10, 15],
  ['A1 Capital', 2, 9],
];

const steps = [
  ['9 Sep · Pusula under strain', 'Tera announces talks to take over the struggling Pusula group'],
  ['15 Sep · Pusula defaults', 'Pusula Portföy reports missed redemption payments on KAP', true],
  ['16 Sep · Tera follows', 'Tera’s money market (<span class="badge badge--mmf">TP2</span>) and equity (<span class="badge badge--stock">THF</span>) funds default; circuit breaker trips', true],
  ['17 Sep · All seven managers', 'SPK closes their funds on TEFAS and orders liquidation'],
];

export default function contagion({ content }) {
  const max = 531; // Tera's bar takes 72% of the track, leaving room for its label
  const bars = managers
    .map(
      ([name, v, funds, hot], i) => `
      <div class="mg-row${hot ? ' mg-row--hot' : ''}">
        <span class="mg-name">${name}</span>
        <span class="mg-track">
          <span class="hbar" style="--w:${((v / max) * 72).toFixed(3)}%;--c:${hot ? '#B3261E' : '#14213D'};--d:${150 + i * 80}ms"></span>
          <span class="mg-val"><span class="num">${v}</span> · ${funds} funds</span>
        </span>
      </div>`,
    )
    .join('');

  // Four dominoes, one per step. Each key press tips the next one over.
  const dominoes = steps
    .map(
      (_, i) =>
        // 'custom' keeps Reveal from hiding it: the domino is always visible and only tips over.
        `<span class="fragment custom domino domino--${i + 1}" data-fragment-index="${i}"><span class="domino-face num">${i + 1}</span></span>`,
    )
    .join('');

  const body = `
  <div class="ctg">
    <div class="ctg-left">
      <p class="chart-title tilt-in">Assets of the seven managers whose funds were closed (bn TL, as reported 18 Sep)</p>
      <div class="mg-rows">${bars}</div>
      <p class="ctg-note fragment rise" data-fragment-index="4">Tera was about 5.6 times Pusula’s size. A larger asset base and continuing inflows likely let it keep paying for about a week after Pusula’s trouble surfaced.</p>
    </div>

    <div class="ctg-right">
      <div class="domino-row" aria-hidden="true">
        ${dominoes}
      </div>
      <ol class="ctg-steps">
        ${steps
          .map(
            ([head, text, hot], i) => `
        <li class="ctg-step fragment rise${hot ? ' ctg-step--hot' : ''}" data-fragment-index="${i}">
          <span class="step-dot${hot ? '' : ' step-dot--navy'}">${i + 1}</span>
          <div><p class="ctg-head">${head}</p><p class="ctg-text">${text}</p></div>
        </li>`,
          )
          .join('')}
      </ol>
    </div>
  </div>`;

  return contentSlide({
    n: 10,
    id: 'contagion',
    eyebrow: 'CONTAGION',
    title: 'The domino: from Pusula to Tera',
    body,
    source:
      'Sources: KAP disclosures (15–16 Sep 2026); Milliyet (18 Sep 2026: 127 funds, 827 bn TL; list later revised to 131 funds); Ekonomi Gazetesi',
    notes: content[10].notes,
  });
}
