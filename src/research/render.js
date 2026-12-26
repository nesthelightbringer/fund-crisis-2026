// Pure HTML and SVG renderer for /research/.
// No chart library, no em dashes. Primary datasets come from load-data.js; narrative notes cite module reports.

function esc(s) {
  return String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');
}

// Half-up rounding to match MODULE4.md p-values (e.g. 0.0265 -> 0.027, 0.0135 -> 0.014).
function fmtP(p) {
  if (p < 0.001) return '<0.001';
  if (p < 0.005) return (Math.round(p * 10000 + 1e-9) / 10000).toFixed(4);
  return (Math.round(p * 1000 + 1e-9) / 1000).toFixed(3);
}

function renderM5Svg(m5) {
  const W = 960;
  const H = 318;
  const pad = { top: 28, right: 232, bottom: 54, left: 56 };
  const pw = W - pad.left - pad.right;
  const ph = H - pad.top - pad.bottom;

  // Non-uniform x spacing reflects real trading-day counts: 0, 7, 11, 13, 33 sessions.
  const sessions = [0, 7, 11, 13, 33];
  const x = (s) => pad.left + (s / 33) * pw;
  const yMin = -150;
  const yMax = 15;
  const y = (v) => pad.top + ((yMax - v) / (yMax - yMin)) * ph;

  const poly = (field) => m5.points.map((pt, i) => `${x(sessions[i]).toFixed(1)},${y(pt[field]).toFixed(1)}`).join(' ');

  const gapPoly = [
    ...m5.points.map((pt, i) => `${x(sessions[i]).toFixed(1)},${y(pt.control).toFixed(1)}`),
    ...m5.points
      .slice()
      .reverse()
      .map((pt, idx) => {
        const i = m5.points.length - 1 - idx;
        return `${x(sessions[i]).toFixed(1)},${y(pt.treated).toFixed(1)}`;
      }),
  ].join(' ');

  const yTicks = [0, -50, -100, -140];
  const xClosure = x(13);

  const endT = m5.points[4].treated;
  const endC = m5.points[4].control;
  const endB = m5.points[4].bank;
  const preGap = m5.points[3].gap;

  return `
<svg class="chart-svg m5-svg" viewBox="0 0 ${W} ${H}" role="img" aria-labelledby="m5-svg-title m5-svg-desc">
  <title id="m5-svg-title">Cumulative log returns across four crisis phases, 28 August to 14 October 2026</title>
  <desc id="m5-svg-desc">Treated stocks fell ${Math.abs(endT)} log points versus ${Math.abs(endC)} for matched controls (a gap of ${m5.gapAbs} log points, of which ${Math.abs(preGap)} opened before 17 September). Banks finished at ${endB}.</desc>
  ${yTicks
    .map(
      (v) => `
    <line x1="${pad.left}" x2="${W - pad.right}" y1="${y(v).toFixed(1)}" y2="${y(v).toFixed(1)}" stroke="${v === 0 ? '#9c9282' : '#ddd4c4'}" stroke-width="${v === 0 ? 1.2 : 1}" />
    <text x="${pad.left - 10}" y="${(y(v) + 4).toFixed(1)}" text-anchor="end" class="svg-axis">${v}</text>`,
    )
    .join('')}
  <polygon points="${gapPoly}" fill="#b3261e" fill-opacity="0.11" />
  <line x1="${xClosure.toFixed(1)}" x2="${xClosure.toFixed(1)}" y1="${pad.top}" y2="${H - pad.bottom}" stroke="#14213d" stroke-width="1.5" stroke-dasharray="4 4" />
  <text x="${(xClosure + 10).toFixed(1)}" y="${y(-116).toFixed(1)}" class="svg-annot-strong">17 Sep: 131 funds closed</text>
  <text x="${(xClosure + 10).toFixed(1)}" y="${y(-131).toFixed(1)}" class="svg-annot">Gap on 16 Sep: ${preGap} log pts</text>

  <polyline fill="none" stroke="#1f7a4d" stroke-width="2" points="${poly('bank')}" />
  <polyline fill="none" stroke="#545d6c" stroke-width="2.2" points="${poly('control')}" />
  <polyline fill="none" stroke="#b3261e" stroke-width="3" points="${poly('treated')}" />

  ${m5.points
    .map((pt, i) => {
      const showLabel = i !== 2;
      const subLabel =
        i === 1 ? 'Fund Guide' : i === 3 ? 'Defaults' : i === 4 ? 'End of window' : '';
      return `
    <circle cx="${x(sessions[i]).toFixed(1)}" cy="${y(pt.treated).toFixed(1)}" r="3.5" fill="#b3261e" />
    <circle cx="${x(sessions[i]).toFixed(1)}" cy="${y(pt.control).toFixed(1)}" r="3" fill="#545d6c" />
    <circle cx="${x(sessions[i]).toFixed(1)}" cy="${y(pt.bank).toFixed(1)}" r="2.8" fill="#1f7a4d" />
    ${showLabel ? `<text x="${x(sessions[i]).toFixed(1)}" y="${H - pad.bottom + 20}" text-anchor="middle" class="svg-axis">${esc(pt.short)}</text>` : ''}
    ${showLabel && subLabel ? `<text x="${x(sessions[i]).toFixed(1)}" y="${H - pad.bottom + 37}" text-anchor="middle" class="svg-sub">${esc(subLabel)}</text>` : ''}`;
    })
    .join('')}

  <text x="${W - pad.right + 14}" y="${(y(endB) + 4).toFixed(1)}" class="svg-lbl-green">Banks (${endB})</text>
  <text x="${W - pad.right + 14}" y="${(y(endC) + 4).toFixed(1)}" class="svg-lbl-muted">Matched controls (${endC})</text>
  <text x="${W - pad.right + 14}" y="${(y(endT) + 4).toFixed(1)}" class="svg-lbl-red">Treated stocks (${endT})</text>
  <text x="${pad.left}" y="${pad.top - 10}" class="svg-sub">Cumulative log return (points, 28 Aug = 0)</text>
</svg>`;
}

function renderM5MobileTable(m5) {
  const rows = m5.points
    .slice(1)
    .map(
      (pt) => `
      <tr>
        <th scope="row">${esc(pt.label)}<span class="m5-mob-ev">${esc(pt.event)}</span></th>
        <td class="num is-red">${pt.treated.toFixed(1)}</td>
        <td class="num">${pt.control.toFixed(1)}</td>
        <td class="num is-green">${pt.bank > 0 ? '+' : ''}${pt.bank.toFixed(1)}</td>
      </tr>`,
    )
    .join('');
  return `
<div class="m5-mob-wrap">
  <div class="table-scroll" tabindex="0" aria-label="Cumulative log returns across four phases">
    <table class="data-table">
      <thead>
        <tr>
          <th scope="col">Phase (cumulative)</th>
          <th scope="col" class="num">Treated</th>
          <th scope="col" class="num">Matched</th>
          <th scope="col" class="num">Banks</th>
        </tr>
      </thead>
      <tbody>${rows}</tbody>
    </table>
  </div>
</div>`;
}

function renderM1Svg(m1) {
  const W = 476;
  const H = 192;
  const pad = { top: 24, right: 64, bottom: 34, left: 204 };
  const pw = W - pad.left - pad.right;
  const xMin = 0.4;
  const xMax = 1.0;
  const x = (v) => pad.left + ((v - xMin) / (xMax - xMin)) * pw;
  const rowY = [48, 96, 144];
  const ticks = [0.5, 0.7, 0.8, 0.9, 1.0];

  return `
<svg class="chart-svg" viewBox="0 0 ${W} ${H}" role="img" aria-labelledby="m1-svg-title m1-svg-desc">
  <title id="m1-svg-title">Founder-level AUC across 51 money market fund managers</title>
  <desc id="m1-svg-desc">Yield above CBRT ceiling scores 0.857, the four-family composite score 0.797 (95% CI 0.51 to 0.98), and fund size alone 0.607 against a 0.50 random baseline.</desc>
  ${ticks
    .map(
      (t) => `
    <line x1="${x(t).toFixed(1)}" x2="${x(t).toFixed(1)}" y1="${pad.top}" y2="${H - pad.bottom}" stroke="${t === 0.5 ? '#545d6c' : '#ddd4c4'}" stroke-dasharray="${t === 0.5 ? '3 3' : ''}" stroke-width="1" />
    <text x="${x(t).toFixed(1)}" y="${H - 12}" text-anchor="middle" class="svg-axis">${t.toFixed(1)}</text>`,
    )
    .join('')}
  <text x="${x(0.5).toFixed(1)}" y="${pad.top - 7}" text-anchor="middle" class="svg-sub">Chance (0.5)</text>
  ${m1.items
    .map((item, i) => {
      const cy = rowY[i];
      const cx = x(item.auc);
      const fill = item.highlight ? '#b3261e' : '#14213d';
      const ciLine = item.ci
        ? `<line x1="${x(item.ci[0]).toFixed(1)}" x2="${x(item.ci[1]).toFixed(1)}" y1="${cy}" y2="${cy}" stroke="#14213d" stroke-width="2" />
           <line x1="${x(item.ci[0]).toFixed(1)}" x2="${x(item.ci[0]).toFixed(1)}" y1="${cy - 5}" y2="${cy + 5}" stroke="#14213d" stroke-width="1.5" />
           <line x1="${x(item.ci[1]).toFixed(1)}" x2="${x(item.ci[1]).toFixed(1)}" y1="${cy - 5}" y2="${cy + 5}" stroke="#14213d" stroke-width="1.5" />`
        : '';
      return `
      <text x="${pad.left - 12}" y="${cy + 4}" text-anchor="end" class="svg-row-lbl">${esc(item.label)}</text>
      <line x1="${pad.left}" x2="${W - pad.right}" y1="${cy}" y2="${cy}" stroke="#e7dfd0" stroke-width="1" />
      ${ciLine}
      <circle cx="${cx.toFixed(1)}" cy="${cy}" r="${item.highlight ? 6 : 5}" fill="${fill}" />
      <text x="${(item.ci ? x(item.ci[1]) + 8 : cx + 10).toFixed(1)}" y="${cy + 4}" class="${item.highlight ? 'svg-lbl-red' : 'svg-annot-strong'}">${item.auc.toFixed(3)}</text>`;
    })
    .join('')}
</svg>`;
}

function renderM2BarsSvg(m2) {
  const W = 576;
  const H = 224;
  const pad = { top: 14, right: 152, bottom: 28, left: 64 };
  const pw = W - pad.left - pad.right;
  const maxDtl = 220;
  const rowH = 36;
  const x = (v) => pad.left + (v / maxDtl) * pw;

  return `
<svg class="chart-svg m2-svg" viewBox="0 0 ${W} ${H}" role="img" aria-labelledby="m2-svg-title m2-svg-desc">
  <title id="m2-svg-title">Trading days required for TLY to liquidate top five equity holdings at 20% of daily volume</title>
  <desc id="m2-svg-desc">OZATD requires 206 trading days, TRHOL 76, TEHOL 65, PEKGY 53, and DSTKF 37 trading days as of 31 July 2026.</desc>
  ${[0, 50, 100, 150, 200]
    .map(
      (t) => `
    <line x1="${x(t).toFixed(1)}" x2="${x(t).toFixed(1)}" y1="${pad.top}" y2="${H - pad.bottom}" stroke="#ddd4c4" stroke-width="1" />
    <text x="${x(t).toFixed(1)}" y="${H - 8}" text-anchor="middle" class="svg-axis">${t}d</text>`,
    )
    .join('')}
  ${m2.bars
    .map((b, i) => {
      const y = pad.top + i * rowH + 6;
      const bw = Math.max(4, x(b.dtl20) - pad.left);
      const fill = i === 0 ? '#b3261e' : '#14213d';
      return `
      <text x="${pad.left - 10}" y="${y + 15}" text-anchor="end" class="svg-ticker">${esc(b.ticker)}</text>
      <rect x="${pad.left}" y="${y}" width="${bw.toFixed(1)}" height="20" fill="${fill}" />
      <text x="${(pad.left + bw + 8).toFixed(1)}" y="${y + 15}" class="${i === 0 ? 'svg-lbl-red' : 'svg-annot-strong'}">${b.dtl20} days (${b.valueBn} bn)</text>`;
    })
    .join('')}
</svg>`;
}

function renderM2MobileList(m2) {
  const maxDtl = m2.bars[0].dtl20;
  return `
<ul class="m2-mob-list" aria-label="Days to liquidate TLY top five holdings">
  ${m2.bars
    .map(
      (b, i) => `
    <li class="m2-mob-item">
      <div class="m2-mob-top">
        <strong class="num">${esc(b.ticker)}</strong>
        <span class="num${i === 0 ? ' is-red' : ''}"><strong>${b.dtl20} days</strong> (${b.valueBn} bn TL)</span>
      </div>
      <div class="m3-mob-bar-bg" aria-hidden="true">
        <span class="m2-mob-bar${i === 0 ? ' m2-mob-bar--top' : ''}" style="width:${((b.dtl20 / maxDtl) * 100).toFixed(1)}%"></span>
      </div>
    </li>`,
    )
    .join('')}
</ul>`;
}

function renderM3FlowSvg(m3) {
  const W = 820;
  const H = 296;
  const leftX = 16;
  const leftW = 222;
  const rightX = 500;
  const rightW = 304;
  const topY = 18;
  const usableH = 260;
  const gap = 8;
  const minBoxH = 28;
  const totalRaw = m3.funds.reduce((s, f) => s + f.rawValue, 0);
  const availH = usableH - gap * (m3.funds.length - 1);
  const extraH = Math.max(0, availH - minBoxH * m3.funds.length);

  let srcCursor = topY;
  let dstCursor = topY;
  const bands = [];
  const rightNodes = [];

  for (const f of m3.funds) {
    const share = f.rawValue / totalRaw;
    const srcH = Math.max(4, share * usableH);
    const dstH = minBoxH + share * extraH;
    const y1Top = srcCursor;
    const y1Bot = srcCursor + srcH;
    const y2Top = dstCursor;
    const y2Bot = dstCursor + dstH;
    const midX = (leftX + leftW + rightX) / 2;
    const stroke = f.manager === 'Tera' ? '#b3261e' : f.manager === 'Pusula' ? '#2f5d8a' : '#9a5209';

    bands.push(
      `<path d="M ${leftX + leftW} ${y1Top.toFixed(1)} C ${midX} ${y1Top.toFixed(1)}, ${midX} ${y2Top.toFixed(1)}, ${rightX} ${y2Top.toFixed(1)} L ${rightX} ${y2Bot.toFixed(1)} C ${midX} ${y2Bot.toFixed(1)}, ${midX} ${y1Bot.toFixed(1)}, ${leftX + leftW} ${y1Bot.toFixed(1)} Z" fill="${stroke}" fill-opacity="0.22" />`,
    );
    rightNodes.push(`
      <rect x="${rightX}" y="${y2Top.toFixed(1)}" width="${rightW}" height="${dstH.toFixed(1)}" fill="#ece4d4" stroke="#d3c8b4" stroke-width="1" />
      <rect x="${rightX}" y="${y2Top.toFixed(1)}" width="5" height="${dstH.toFixed(1)}" fill="${stroke}" />
      <text x="${rightX + 14}" y="${(y2Top + dstH / 2 + 4).toFixed(1)}" class="svg-ticker">${esc(f.fund)}</text>
      <text x="${rightX + 58}" y="${(y2Top + dstH / 2 + 4).toFixed(1)}" class="svg-row-lbl">${esc(f.manager)}</text>
      <text x="${rightX + rightW - 12}" y="${(y2Top + dstH / 2 + 4).toFixed(1)}" text-anchor="end" class="svg-annot-strong">${f.valueBn.toFixed(1)} bn TL</text>`);
    srcCursor += srcH;
    dstCursor += dstH + gap;
  }

  return `
<svg class="chart-svg m3-flow-svg" viewBox="0 0 ${W} ${H}" role="img" aria-labelledby="m3-svg-title m3-svg-desc">
  <title id="m3-svg-title">DSTKF equity collateral backing 64.4 bn TL of reverse repos across five funds and three managers</title>
  <desc id="m3-svg-desc">On 31 July 2026, DSTKF shares backed 44.8 bn TL at TP2 (Tera), 11.2 bn TL at PRY and 6.8 bn TL at PNU (Pusula), and 1.0 bn TL at HKJ and 0.6 bn TL at KSA (Hedef).</desc>
  <rect x="${leftX}" y="${topY}" width="${leftW}" height="${usableH}" fill="#14213d" />
  <text x="${leftX + 18}" y="${topY + 52}" class="svg-dark-kicker">COLLATERAL ASSET</text>
  <text x="${leftX + 18}" y="${topY + 90}" class="svg-dark-title">DSTKF shares</text>
  <text x="${leftX + 18}" y="${topY + 124}" class="svg-dark-big">${m3.totalBn.toFixed(1)} bn TL</text>
  <text x="${leftX + 18}" y="${topY + 154}" class="svg-dark-sub">${m3.sharesM}m shares pledged</text>
  <text x="${leftX + 18}" y="${topY + 176}" class="svg-dark-sub">31 Jul 2026 KAP filings</text>
  ${bands.join('')}
  ${rightNodes.join('')}
</svg>`;
}

function renderM6Matrix(title, subtitle, mat) {
  return `
<div class="m6-panel">
  <h3 class="m6-subhead">${esc(title)}</h3>
  <p class="m6-desc">${esc(subtitle)} <strong>${mat.aboveOne} of ${mat.total}</strong> cells exceed 1.0x the entire factoring sector.</p>
  <div class="table-scroll" tabindex="0" aria-label="${esc(title)} scenario table">
    <table class="data-table m6-table">
      <thead>
        <tr>
          <th scope="col">Cost of equity path</th>
          <th scope="col" class="num">g = 2%</th>
          <th scope="col" class="num">g = 5%</th>
          <th scope="col" class="num">g = 8%</th>
          <th scope="col" class="num">g = 11%</th>
        </tr>
      </thead>
      <tbody>
        ${mat.rows
          .map(
            (r) => `
          <tr>
            <th scope="row">${esc(r.pathLabel)}</th>
            ${r.cells
              .map(
                (c) => `<td class="num${c.aboveOne ? ' cell-hot' : ''}">${c.ratio.toFixed(2)}x</td>`,
              )
              .join('')}
          </tr>`,
          )
          .join('')}
      </tbody>
    </table>
  </div>
</div>`;
}

export function renderM7BarsHtml(state) {
  const MAX_ADV = 60;
  const pct = (v) => `${Math.min(100, Math.max(0, (v / MAX_ADV) * 100)).toFixed(2)}%`;

  return state.tools
    .map((t) => {
      const isGuide = t.code === 'E1 hisse';
      const hasAllLocked = isGuide && t.allLockedAdv !== null;
      const barFillClass = t.code === 'B0' ? 'm7-bar--base' : isGuide ? 'm7-bar--guide' : 'm7-bar--tool';
      const secondMarker = hasAllLocked
        ? `<span class="m7-marker-line" style="left:${pct(t.adv)};width:${Math.max(0, ((t.allLockedAdv - t.adv) / MAX_ADV) * 100).toFixed(2)}%" aria-hidden="true"></span>
           <span class="m7-marker-dot" style="left:${pct(t.allLockedAdv)}" title="If all stocks lock: ${t.allLockedAdv.toFixed(1)} pts" aria-hidden="true"></span>`
        : '';
      const advText = hasAllLocked
        ? `${t.adv.toFixed(1)} <span class="m7-alt">(all: ${t.allLockedAdv.toFixed(1)})</span>`
        : `${t.adv.toFixed(1)} pts`;
      const lossText = hasAllLocked ? `${t.lossIndex} (${t.allLockedLossIndex})` : `${t.lossIndex}`;
      const unpaidText = hasAllLocked ? `${t.unpaidPct}% (${t.allLockedUnpaidPct}%)` : `${t.unpaidPct}%`;
      return `
      <div class="m7-row${t.code === 'B0' ? ' m7-row--base' : ''}">
        <div class="m7-name">${esc(t.label)}</div>
        <div class="m7-track-wrap">
          <div class="m7-track" aria-hidden="true">
            <span class="m7-bar ${barFillClass}" style="width:${pct(t.adv)}"></span>
            ${secondMarker}
          </div>
          <span class="m7-adv num">${advText}</span>
        </div>
        <div class="m7-loss num">${lossText}</div>
        <div class="m7-unpaid num">${unpaidText}</div>
      </div>`;
    })
    .join('');
}

function renderM7FallbackTable(m7) {
  const keys = ['0.1_0', '0.1_3', '0.1_5', '0.25_0', '0.25_3', '0.25_5'];
  const rows = [];
  for (const k of keys) {
    const st = m7.states[k];
    for (const t of st.tools) {
      const hasAll = t.allLockedAdv !== null;
      const advStr = hasAll ? `${t.adv.toFixed(1)} / ${t.allLockedAdv.toFixed(1)}` : t.adv.toFixed(1);
      const lossStr = hasAll ? `${t.lossIndex} / ${t.allLockedLossIndex}` : `${t.lossIndex}`;
      const unpaidStr = hasAll ? `${t.unpaidPct}% / ${t.allLockedUnpaidPct}%` : `${t.unpaidPct}%`;
      rows.push(`
        <tr>
          <td class="num">${st.x0Pct}%</td>
          <td class="num">${st.lockDays}d</td>
          <th scope="row">${esc(t.label)}</th>
          <td class="num">${advStr}</td>
          <td class="num">${lossStr}</td>
          <td class="num">${unpaidStr}</td>
        </tr>`);
    }
  }
  return `
  <details class="m7-details">
    <summary>View all six scenarios as a table</summary>
    <div class="table-scroll" tabindex="0" aria-label="All six Module 7 simulation scenarios">
      <table class="data-table data-table--dark">
        <thead>
          <tr>
            <th scope="col" class="num">Redemption</th>
            <th scope="col" class="num">Lock</th>
            <th scope="col">Tool</th>
            <th scope="col" class="num">First-mover advantage (pts)</th>
            <th scope="col" class="num">Loss index (No tool = 100)</th>
            <th scope="col" class="num">Unpaid on due date</th>
          </tr>
        </thead>
        <tbody>${rows.join('')}</tbody>
      </table>
    </div>
  </details>`;
}

export function renderResearchPage(data) {
  const { m5, m1, m2, m3, m6, m4, m7 } = data;
  const defState = m7.states[m7.defaultKey];

  const m3MobileList = m3.funds
    .map(
      (f) => `
      <li class="m3-mob-item">
        <div class="m3-mob-top">
          <span class="m3-mob-fund"><strong class="num">${esc(f.fund)}</strong> (${esc(f.manager)})</span>
          <span class="num"><strong>${f.valueBn.toFixed(1)} bn TL</strong></span>
        </div>
        <div class="m3-mob-bar-bg" aria-hidden="true">
          <span class="m3-mob-bar m3-mob-bar--${f.manager.toLowerCase()}" style="width:${((f.valueBn / m3.funds[0].valueBn) * 100).toFixed(1)}%"></span>
        </div>
        <p class="m3-mob-meta">${f.sharesM}m shares, ${f.ratePct}% avg repo rate, ${f.fundSharePct}% of fund</p>
      </li>`,
    )
    .join('');

  return `
<a class="skip-link" href="#main-content">Skip to main content</a>

<header class="site-header">
  <div class="wrap header-inner">
    <a class="brand-link" href="../">Fund Crisis 2026</a>
    <nav class="top-nav" aria-label="Primary navigation">
      <a href="#event-study">Market drop</a>
      <a href="#liquidity">Liquidity</a>
      <a href="#valuation">Valuation</a>
      <a href="#policy">Policy tools</a>
      <a href="#limits">Limits</a>
      <a class="nav-deck" href="../">Slide deck</a>
    </nav>
  </div>
</header>

<main id="main-content">
  <section class="masthead">
    <div class="wrap masthead-grid">
      <div>
        <p class="kicker"><span class="kicker-sq" aria-hidden="true"></span>Quantitative Research Dossier</p>
        <h1>What the fund data showed, before and after 17 September</h1>
        <p class="lead">Seven studies of the funds behind Turkey’s September 2026 crisis. They use public filings, prices and fund data. Each section gives the result, the data behind it and what it cannot show.</p>
      </div>
      <dl class="meta-list">
        <div><dt>Author</dt><dd>Enes Ersoy, December 2026</dd></div>
        <div><dt>Scope</dt><dd>131 closed funds across 7 managers, 2,886 TEFAS funds, BIST daily panel</dd></div>
        <div><dt>Companion</dt><dd><a href="../">Animated slide deck</a> and <a href="https://github.com/nesthelightbringer/fund-crisis-2026/tree/main/analysis">source code on GitHub</a></dd></div>
      </dl>
    </div>
  </section>

  <!-- 1. Module 5: Full-width opening chart -->
  <section id="event-study" class="sec sec-open">
    <div class="wrap">
      <p class="kicker"><span class="kicker-sq" aria-hidden="true"></span>Module 5 · Event study</p>
      <h2>Most of the fall came after the closures</h2>
      <p class="sec-lead">Across ${m5.sessions} trading sessions from 28 August to 14 October (${m5.nStocks} stocks), the ${m5.nTreated} non-core stocks with heavy visible holdings from the closed funds fell ${m5.gapAbs} log points more than matched controls (median drop ${m5.treatedMedianPct}% versus ${m5.allControlMedianPct}% across all controls and ${m5.matchedControlMedianPct}% across matched controls). Roughly ${m5.postClosureSharePct}% of that gap opened from 17 September onward, after the funds were closed. Before 17 September, the gap was ${m5.gapPreClosure} log points.</p>

      <figure class="fig-wide">
        ${renderM5Svg(m5)}
        ${renderM5MobileTable(m5)}
        <figcaption>Cumulative equal-weighted log returns across four phases (31 Aug to 8 Sep, 9 to 14 Sep, 15 to 16 Sep, 17 Sep to 14 Oct). Matched controls are paired on pre-crisis size, free float, volume, past return and volatility. Banks are a 9-stock descriptive basket. Source: <a href="https://github.com/nesthelightbringer/fund-crisis-2026/blob/main/analysis/MODULE5.md">MODULE5.md (in Turkish)</a>.</figcaption>
      </figure>

      <div class="prose-pair">
        <p>In the cross-section, a 10 percentage point increase in visible fund ownership corresponds to a ${Math.abs(m5.beta * 10).toFixed(1)} log point deeper drop (beta ${m5.beta}, placebo p = ${m5.betaP.toFixed(3)}). Floor-locked stock-days reached ${m5.treatedLockPct}% in treated stocks versus ${m5.controlLockPct}% in all controls.</p>
        <p class="caveat"><strong>Limit:</strong> These stocks had also risen faster before the crisis. We cannot separate fund selling from a reversal. Removing Tera and Bulls stocks together leaves only five treated names (p = 0.14).</p>
      </div>
    </div>
  </section>

  <!-- 2. Module 1: Narrow text + compact dot plot -->
  <section id="screen" class="sec sec-tinted">
    <div class="wrap split-narrow">
      <div class="prose-col">
        <p class="kicker"><span class="kicker-sq" aria-hidden="true"></span>Module 1 · Ex-ante screen</p>
        <h2>A single yield rule beat our score</h2>
        <p>Using only public TEFAS and central bank data up to 1 September 2026 (${m1.nFunds} money market funds across ${m1.nFounders} managers), a pre-specified four-family score ranked the ${m1.nClosedFounders} subsequently closed managers above most peers (founder-level AUC ${m1.items[1].auc.toFixed(2)}, permutation p = ${m1.pPerm.toFixed(3)}).</p>
        <p>A simpler check worked better. Ranking managers solely by how far their money market yields sat above the central bank’s overnight lending ceiling produced an AUC of ${m1.items[0].auc.toFixed(3)}. Ranking by fund size alone reached ${m1.items[2].auc.toFixed(3)}.</p>
        <p class="caveat"><strong>Limit:</strong> Features were chosen after the crisis. One crisis, seven managers. The wide confidence interval (${m1.items[1].ci[0]} to ${m1.items[1].ci[1]}) reflects how few positive managers exist. Source: <a href="https://github.com/nesthelightbringer/fund-crisis-2026/blob/main/analysis/README.md">analysis/README.md (in Turkish)</a>.</p>
      </div>
      <figure class="fig-compact">
        ${renderM1Svg(m1)}
        <figcaption>Founder-level ROC-AUC on money market funds as of 1 September 2026. Whiskers show the 95% manager-cluster bootstrap interval for the composite score.</figcaption>
      </figure>
    </div>
  </section>

  <!-- 3. Module 2: Asymmetric two-column -->
  <section id="liquidity" class="sec">
    <div class="wrap split-asym">
      <div>
        <p class="kicker"><span class="kicker-sq" aria-hidden="true"></span>Module 2 · Liquidity mismatch</p>
        <h2>206 trading days to sell one position</h2>
        <p class="sec-lead">On 31 July 2026, Tera’s flagship hedge fund TLY held ${m2.navBn} bn TL in assets (${m2.equityPct}% in equities) while offering daily redemptions. At 20% of 20-day average daily volume, selling its largest single stock (OZATD, 76.1 bn TL) would take ${m2.bars[0].dtl20} trading days.</p>
        <figure class="fig-inline">
          ${renderM2BarsSvg(m2)}
          ${renderM2MobileList(m2)}
          <figcaption>Days to liquidate TLY’s five largest equity positions at 20% daily volume participation (31 Jul 2026 KAP filing). Source: <a href="https://github.com/nesthelightbringer/fund-crisis-2026/blob/main/analysis/MODULE2.md">MODULE2.md (in Turkish)</a>.</figcaption>
        </figure>
      </div>

      <aside class="buffer-box" aria-label="TLY cash buffer sensitivity">
        <h3>The cash buffer depended on one repo</h3>
        <p class="buffer-intro">On paper, TLY held ${m2.buffers[0].pct}% in liquid assets. Most of that was offset by borrowing or lent inside the group.</p>
        <dl class="buffer-list">
          ${m2.buffers
            .map(
              (b) => `
            <div class="buffer-row">
              <dt>${esc(b.label)}</dt>
              <dd class="num${b.pct < 0 ? ' is-red' : ''}">${b.pct > 0 ? '+' : ''}${b.pct.toFixed(1)}%</dd>
              <p class="buffer-note">${esc(b.note)}</p>
            </div>`,
            )
            .join('')}
        </dl>
        <p class="caveat"><strong>Limit:</strong> Volume includes the funds’ own trades, so the true liquidation time is probably higher. Square-root impact alone explains only part of the realized falls (88% to 89% across TLY’s top holdings in Module 2; 97% in DSTKF by 9 November in Module 6); fund closures, buyer disappearance, investigations and loss of confidence all contributed.</p>
      </aside>
    </div>
  </section>

  <!-- 4. Module 3: Horizontal flow diagram / mobile list -->
  <section id="contagion" class="sec sec-tinted">
    <div class="wrap">
      <p class="kicker"><span class="kicker-sq" aria-hidden="true"></span>Module 3 · Contagion network</p>
      <h2>One stock backed loans at three managers</h2>
      <p class="sec-lead">Visible overlapping equity stakes carried little direct loss across managers in a 10% outflow simulation. The structural link ran through collateral. On 31 July 2026, five funds across Tera, Pusula and Hedef held ${m3.totalBn.toFixed(1)} bn TL in reverse repos backed by ${m3.sharesM} million DSTKF shares.</p>

      <figure class="fig-wide">
        ${renderM3FlowSvg(m3)}
        <ul class="m3-mob-list" aria-label="DSTKF collateral reverse repo exposure by fund">
          ${m3MobileList}
        </ul>
        <figcaption>Reverse repo principal backed by DSTKF shares as of 31 July 2026. Source: <a href="https://github.com/nesthelightbringer/fund-crisis-2026/blob/main/analysis/MODULE3.md">MODULE3.md (in Turkish)</a>.</figcaption>
      </figure>

      <div class="prose-pair">
        <p>Across all visible collateralized lending (not just DSTKF), counterparty-default stress bounds span 14.3 to 90.7 bn TL depending on recovery on unlisted real-estate and corporate collateral; 85.3 bn TL of the upper bound falls on Tera funds themselves (bounds, not point estimates). Two links also appeared in July filings: TLY’s ${m2.repoDebtBn} bn TL repo liability matches TP2’s receivable security by security, and KAP disclosures for four Tera funds holding roughly 70 bn TL in real-estate fund collateral (TRYTALP00036) name Tera Yatırım on the same dates and 43% rate without stating amounts or collateral.</p>
        <p class="caveat"><strong>Limit:</strong> Only 28% of the closed funds’ equity holdings are visible; none of Pusula’s equity holdings appear in public filings (the qualified-investor exemption text was verified for one fund, PCS, and is not generalised to unopened filings). Portfolio reports do not name the repo counterparty directly, so both the TP2 to TLY link and the Tera Yatırım match are inferred.</p>
      </div>
    </div>
  </section>

  <!-- 5. Module 6: Dense numeric tables -->
  <section id="valuation" class="sec">
    <div class="wrap">
      <p class="kicker"><span class="kicker-sq" aria-hidden="true"></span>Module 6 · Reverse valuation</p>
      <h2>What 2,320 TL a share required</h2>
      <p class="sec-lead">Destek Faktoring listed in February 2025 at ${m6.ipoPrice} TL. Rebuilding the IPO report’s valuation table (combining residual income, peer multiples and the 20% IPO discount; foreign peer medians could not be independently reproduced) recovers ${m6.ipoPrice} TL, while running the report’s profit forecasts in the textbook residual-income model yields ${m6.reportModelPrice} TL a share (actual close on 9 November: ${m6.nov9Price} TL). Solving that textbook residual-income model in reverse for ${m6.sep4Price.toLocaleString('en-US')} TL on 4 September shows the profit required relative to Turkey’s entire factoring sector (${m6.sectorProfitBn} bn TL trailing 12-month profit vs ${m6.trailingProfitBn} bn TL for DSTKF).</p>

      <div class="m6-grid">
        ${renderM6Matrix(
          'Path S2: Constant ROE to 2028',
          'Required 2028 profit divided by projected factoring sector profit.',
          m6.s2,
        )}
        ${renderM6Matrix(
          'Path S3: Ten-year profit growth to 2036',
          'Required 2036 profit divided by projected factoring sector profit.',
          m6.s3,
        )}
      </div>

      <p class="caveat sec-caveat"><strong>Limit:</strong> Profit is consolidated (42% of H1 2026 consolidated profit came from the group’s investment bank); the comparison is the factoring sector alone. Adding development and investment banks brings every 2028 cell below 1.0x. If the factoring sector keeps its 2025 growth rate of ${m6.sectorGrowthPct}% a year, the S2 median falls to 0.98x. Source: <a href="https://github.com/nesthelightbringer/fund-crisis-2026/blob/main/analysis/MODULE6.md">MODULE6.md (in Turkish)</a>.</p>
    </div>
  </section>

  <!-- 6. Module 4: Pure typography table -->
  <section id="bubble" class="sec sec-tinted">
    <div class="wrap">
      <p class="kicker"><span class="kicker-sq" aria-hidden="true"></span>Module 4 · Price behaviour</p>
      <h2>Fast growth is not proof of a bubble</h2>
      <p class="sec-lead">Recursive unit-root tests (PSY / BSADF, 10-session sustained threshold) were run on index-adjusted log prices up to 31 August 2026. Because BIST’s daily 10% price limit inflates false positives, a stock only receives the explosive label if it passes three null hypotheses: wild bootstrap (A), a 10% limit-capped GARCH null (B), and a constant-drift null (C). Across the ${m4.universeN}-stock universe, ${m4.universeAbcPct}% pass all three.</p>

      <div class="table-scroll" tabindex="0" aria-label="Bubble test gate results for five stocks">
        <table class="data-table m4-table">
          <thead>
            <tr>
              <th scope="col">Stock</th>
              <th scope="col">Role</th>
              <th scope="col" class="num">Index-adj. gain</th>
              <th scope="col" class="num">Gate A (wild)</th>
              <th scope="col" class="num">Gate B (limit)</th>
              <th scope="col" class="num">Gate C (drift)</th>
              <th scope="col">Gate D (controls)</th>
              <th scope="col">Verdict under locked rule</th>
            </tr>
          </thead>
          <tbody>
            ${m4.rows
              .map(
                (r) => `
              <tr>
                <th scope="row" class="num">${esc(r.ticker)}</th>
                <td>${esc(r.role)}</td>
                <td class="num">${r.relGain}x</td>
                <td class="num${r.passA ? '' : ' p-fail'}">${fmtP(r.pA)}</td>
                <td class="num${r.passB ? '' : ' p-fail'}">${fmtP(r.pB)}</td>
                <td class="num${r.passC ? '' : ' p-fail'}">${fmtP(r.pC)}</td>
                <td>${r.passD ? 'Top 5%' : 'No'}</td>
                <td><strong>${esc(r.verdict)}</strong>${r.verdictNote ? `<span class="m4-note">${esc(r.verdictNote)}</span>` : ''}</td>
              </tr>`,
              )
              .join('')}
          </tbody>
        </table>
      </div>

      <p class="caveat sec-caveat"><strong>Limit:</strong> OZATD passes in daily data and fails in weekly data; its signal starts (6 May 2026) inside a 15-session ceiling-lock streak (27 April to 18 May), with confirmation on 20 May. DSTKF failing Gate C (p = 0.086) does not mean it was fairly valued; it means price trajectory alone cannot reject steady exponential drift. Source: <a href="https://github.com/nesthelightbringer/fund-crisis-2026/blob/main/analysis/MODULE4.md">MODULE4.md (in Turkish)</a>.</p>
    </div>
  </section>

  <!-- 7. Module 7: Single full-width deep-navy interactive band -->
  <section id="policy" class="sec sec-navy">
    <div class="wrap">
      <p class="kicker kicker--dark"><span class="kicker-sq" aria-hidden="true"></span>Module 7 · Policy simulation (exploratory)</p>
      <h2>Most tools move the loss. Limits shrink it.</h2>
      <p class="sec-lead sec-lead--dark">Counterfactual simulation on TLY’s 31 July 2026 portfolio (Y = 1, 20% daily volume participation). When prices are not locked, swing pricing and notice periods redistribute who pays for market impact without reducing forced-sale losses. When floor locks freeze prices for 3 to 5 days, realistic swing caps fail because official NAV is stale; delaying the pricing date works, and ex-ante concentration limits shrink total loss.</p>

      <div class="m7-controls" data-m7-root>
        <fieldset class="m7-group">
          <legend>Redemption wave</legend>
          <div class="m7-radios">
            <label class="m7-radio"><input type="radio" name="m7-x0" value="0.1" checked /><span>10% of fund</span></label>
            <label class="m7-radio"><input type="radio" name="m7-x0" value="0.25" /><span>25% of fund</span></label>
          </div>
        </fieldset>

        <fieldset class="m7-group">
          <legend>Floor lock duration</legend>
          <div class="m7-radios">
            <label class="m7-radio"><input type="radio" name="m7-L" value="0" /><span>0 days (no lock)</span></label>
            <label class="m7-radio"><input type="radio" name="m7-L" value="3" /><span>3 days</span></label>
            <label class="m7-radio"><input type="radio" name="m7-L" value="5" checked /><span>5 days</span></label>
          </div>
        </fieldset>
      </div>

      <p class="m7-status" id="m7-status" aria-live="polite">Showing 10% redemption with 5-day floor lock. Baseline forced-sale loss = ${defState.baseLossBn.toFixed(2)} bn TL (index = 100). Scale fixed at 0 to 60 NAV points.</p>

      <div class="m7-board">
        <div class="m7-head">
          <span>Policy tool</span>
          <span>First-mover advantage (fixed 0 to 60 NAV pts)</span>
          <span class="num">Loss index</span>
          <span class="num">Unpaid T+2</span>
        </div>
        <div id="m7-rows" class="m7-rows">
          ${renderM7BarsHtml(defState)}
        </div>
        <p class="m7-legend">On the Guide limits row during a lock, the bar and first number show the result when only TLY’s 12 originally illiquid stocks lock; the amber dot and parenthetical values show the result if all stocks lock (loss index is indexed to the same-lock baseline = 100). At a post-hoc 20-day lock, baseline advantage reaches 245 to 295 points.</p>
      </div>

      ${renderM7FallbackTable(m7)}

      <p class="caveat caveat--dark sec-caveat"><strong>Limit:</strong> A simulation, not an estimate of avoidable losses. If the gross cash buffer (14.6%) or the 31 August portfolio (12.3%) is used, a 10% redemption needs no forced sale. In TP2, the issue under accrual accounting is hidden collateral impairment (4% to 27% in scenario T3), which swing pricing does not detect and cannot turn into cash. Source: <a href="https://github.com/nesthelightbringer/fund-crisis-2026/blob/main/analysis/MODULE7.md">MODULE7.md (in Turkish)</a>.</p>
    </div>
  </section>

  <!-- 8. Closing: Plain prose limits & full index -->
  <section id="limits" class="sec sec-close">
    <div class="wrap close-grid">
      <div>
        <p class="kicker"><span class="kicker-sq" aria-hidden="true"></span>Method &amp; boundaries</p>
        <h2>What these studies cannot show</h2>
        <p>Every study above is descriptive or counterfactual. None establishes legal misconduct or proves causality. Five boundaries run across the whole project:</p>
        <ul class="limit-list">
          <li><strong>Incomplete portfolio visibility:</strong> Public KAP filings cover 60% of the closed funds by asset size in July 2026, but only 28% of their equity holdings. None of Pusula’s equity holdings appear in public filings (the qualified-investor exemption text was verified for one fund, PCS, and is not generalised to unopened filings).</li>
          <li><strong>Hindsight in design:</strong> Data cutoffs match each study’s information set (1 September inclusive in Module 1, 31 August in Module 4, 4 September in Module 6). Modules 1, 2, 3, 5 and 7 run post-cutoff corruption checks; Module 4 runs a partial check, and Module 6 checks filing publication dates. Feature and stock choices, however, were made after the crisis.</li>
          <li><strong>One episode, seven managers:</strong> Statistical power across seven managers is inherently limited; out-of-sample false-alarm rates in future markets cannot be estimated from a single event.</li>
          <li><strong>Pre-crisis price run-up:</strong> Stocks held heavily by these funds rose far faster before September than their peers. Post-closure losses mix forced liquidation with mean reversion.</li>
          <li><strong>Simulation parameters:</strong> Policy counterfactuals in Module 7 depend on assumed volume participation, permanent price impact, lock length and buffer definitions.</li>
        </ul>
      </div>

      <aside class="index-box" aria-label="Full technical notes and code links">
        <h3>Technical notes and code</h3>
        <p class="index-intro">All scripts run on Python 3.14 with pandas, numpy, pyarrow and pypdf. Processed outputs sit in <code>analysis/data/processed/</code>; raw market archives and copyrighted PDFs are excluded.</p>
        <ol class="doc-list">
          <li><a href="https://github.com/nesthelightbringer/fund-crisis-2026/blob/main/analysis/README.md">Module 1: Ex-ante TEFAS screen</a> <span>(in Turkish)</span></li>
          <li><a href="https://github.com/nesthelightbringer/fund-crisis-2026/blob/main/analysis/MODULE2.md">Module 2: TLY liquidity mismatch</a> <span>(in Turkish)</span></li>
          <li><a href="https://github.com/nesthelightbringer/fund-crisis-2026/blob/main/analysis/MODULE3.md">Module 3: Contagion and collateral network</a> <span>(in Turkish)</span></li>
          <li><a href="https://github.com/nesthelightbringer/fund-crisis-2026/blob/main/analysis/MODULE4.md">Module 4: Explosive price tests</a> <span>(in Turkish)</span></li>
          <li><a href="https://github.com/nesthelightbringer/fund-crisis-2026/blob/main/analysis/MODULE5.md">Module 5: Event study and DiD</a> <span>(in Turkish)</span></li>
          <li><a href="https://github.com/nesthelightbringer/fund-crisis-2026/blob/main/analysis/MODULE6.md">Module 6: DSTKF reverse valuation</a> <span>(in Turkish)</span></li>
          <li><a href="https://github.com/nesthelightbringer/fund-crisis-2026/blob/main/analysis/MODULE7.md">Module 7: FSB 2023 policy simulation</a> <span>(in Turkish)</span></li>
        </ol>
        <p class="index-back"><a href="../">Open the animated slide deck</a></p>
      </aside>
    </div>
  </section>
</main>

<footer class="site-footer">
  <div class="wrap footer-inner">
    <p>Educational research project. Not investment advice. Legal proceedings related to these events are ongoing; these notes examine financial mechanisms only.</p>
    <p class="footer-links">
      <a href="../">Slide deck</a>
      <a href="https://github.com/nesthelightbringer/fund-crisis-2026">GitHub repository</a>
      <span>© 2026 Enes Ersoy</span>
    </p>
  </div>
</footer>
`;
}
