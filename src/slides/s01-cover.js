import { notesAside } from '../content/parse.js';

export default function cover({ content }) {
  return `
<section class="slide is-dark cover" data-id="cover" data-background-color="#14213D">
  <div class="three-host three-host--cover" data-scene="cover" aria-hidden="true"></div>
  <div class="cover-shade" aria-hidden="true"></div>
  <div class="cover-131 num" aria-hidden="false"><span data-count data-ms="1600">131</span><span class="cursor" aria-hidden="true"></span></div>
  <div class="cover-text">
    <div class="cover-rule"></div>
    <p class="eyebrow cover-eyebrow">TURKISH ECONOMY · COURSE PRESENTATION</p>
    <h1 class="cover-title">Turkey’s September 2026 Investment Fund Crisis</h1>
    <p class="cover-sub">How a liquidity shock in 131 funds spread to equities, deposits and economic policy</p>
    <p class="cover-author">Enes Ersoy · December 2026</p>
  </div>
  ${notesAside(content[1].notes)}
</section>`;
}
