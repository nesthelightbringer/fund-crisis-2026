// Build-time loader for verified quantitative outputs in analysis/data/processed/.
// Primary chart and table series are read directly from the processed CSV/JSON files.
import fs from 'node:fs';
import path from 'node:path';

function readJson(dir, name) {
  const raw = fs.readFileSync(path.join(dir, name), 'utf8').replace(/\b(NaN|-?Infinity)\b/g, 'null');
  return JSON.parse(raw);
}

function readCsv(dir, name) {
  const raw = fs.readFileSync(path.join(dir, name), 'utf8').replace(/^\uFEFF/, '').trim();
  const lines = raw.split(/\r?\n/);
  const parseLine = (line) => {
    const out = [];
    let cur = '';
    let inQuotes = false;
    for (let i = 0; i < line.length; i++) {
      const ch = line[i];
      if (ch === '"') {
        if (inQuotes && line[i + 1] === '"') {
          cur += '"';
          i++;
        } else {
          inQuotes = !inQuotes;
        }
      } else if (ch === ',' && !inQuotes) {
        out.push(cur);
        cur = '';
      } else {
        cur += ch;
      }
    }
    out.push(cur);
    return out;
  };
  const header = parseLine(lines[0]);
  return lines.slice(1).filter(Boolean).map((line) => {
    const vals = parseLine(line);
    const obj = {};
    header.forEach((h, i) => {
      obj[h] = vals[i] ?? '';
    });
    return obj;
  });
}

const FUND_MANAGERS = {
  TP2: 'Tera',
  PRY: 'Pusula',
  PNU: 'Pusula',
  HKJ: 'Hedef',
  KSA: 'Hedef',
};

const M7_TOOL_LABELS = [
  ['B0', 'No tool (T+2 baseline)'],
  ['ST2', '2% fixed swing pricing'],
  ['G5', '5% daily redemption gate'],
  ['İ5', '5-day notice period'],
  ['İ20', '20-day notice period'],
  ['E1 hisse', 'SPK Guide limits (ex-ante)'],
];

export function loadResearchData(repoRoot) {
  const dir = path.join(repoRoot, 'analysis', 'data', 'processed');

  // Module 5: Event study cumulative phase path
  const m5Json = readJson(dir, 'module5_results.json');
  const ev = m5Json.evreler;
  const phaseKeys = [
    { key: 'duzenleme', label: '31 Aug to 8 Sep', short: '8 Sep', event: 'Fund Guide' },
    { key: 'devir_gorusmesi', label: '9 to 14 Sep', short: '14 Sep', event: 'Takeover talks' },
    { key: 'temerrut', label: '15 to 16 Sep', short: '16 Sep', event: 'Defaults' },
    { key: 'tasfiye', label: '17 Sep to 14 Oct', short: '14 Oct', event: 'Closures' },
  ];
  let cumT = 0;
  let cumC = 0;
  let cumB = 0;
  const m5Points = [{ short: '28 Aug', label: '28 Aug (pre-event)', treated: 0, control: 0, bank: 0, gap: 0 }];
  for (const p of phaseKeys) {
    cumT += ev.tedavi[p.key] * 100;
    cumC += ev.eslesen_kontrol[p.key] * 100;
    cumB += ev.banka[p.key] * 100;
    m5Points.push({
      short: p.short,
      label: p.label,
      event: p.event,
      treated: Number(cumT.toFixed(1)),
      control: Number(cumC.toFixed(1)),
      bank: Number(cumB.toFixed(1)),
      gap: Number((cumT - cumC).toFixed(1)),
    });
  }
  const gapAbs = Math.abs(m5Json.ana.portfoy.b * 100);
  const gapPreAbs = Math.abs(m5Points[3].gap);
  const m5 = {
    points: m5Points,
    beta: Number(m5Json.ana.kesit.b.toFixed(2)),
    betaP: m5Json.ana.kesit.p,
    gapAbs: Number(gapAbs.toFixed(1)),
    gapP: m5Json.ana.portfoy.p,
    gapPreClosure: m5Points[3].gap,
    postClosureSharePct: Math.round(((gapAbs - gapPreAbs) / gapAbs) * 100),
    treatedMedianPct: Math.abs(Math.round((Math.exp(ev.tedavi.medyan_toplam) - 1) * 100)),
    allControlMedianPct: Math.abs(Math.round((Math.exp(ev.kontrol.medyan_toplam) - 1) * 100)),
    matchedControlMedianPct: Math.abs(Math.round((Math.exp(ev.eslesen_kontrol.medyan_toplam) - 1) * 100)),
    treatedLockPct: Number((m5Json.kilit.tedavi.kilit_orani * 100).toFixed(1)),
    controlLockPct: Number((m5Json.kilit.kontrol.kilit_orani * 100).toFixed(1)),
    nStocks: m5Json.ana.kesit.N,
    nTreated: m5Json.ana.kesit.tedavi,
    sessions: m5Json.ana.kesit.H,
  };

  // Module 1: Ex-ante TEFAS screen (PPF founder-level AUCs)
  const m1Json = readJson(dir, 'module1_results.json');
  const m1 = {
    nFunds: m1Json.universes.A.N,
    nClosedFunds: m1Json.universes.A.P,
    nFounders: m1Json.primary.A.n_founders,
    nClosedFounders: m1Json.primary.A.n_positive_founders,
    pPerm: m1Json.primary.A.p_perm,
    items: [
      {
        label: 'Yield above CBRT ceiling alone',
        auc: Number(m1Json.baselines.A.yalniz_F1.auc_founder.toFixed(3)),
        ci: null,
        highlight: true,
      },
      {
        label: 'Four-family composite score',
        auc: Number(m1Json.primary.A.auc_founder.toFixed(3)),
        ci: [
          Number(m1Json.primary.A.ci95[0].toFixed(2)),
          Number(m1Json.primary.A.ci95[1].toFixed(2)),
        ],
        highlight: false,
      },
      {
        label: 'Fund size (AUM) alone',
        auc: Number(m1Json.baselines.A.yalniz_aum.auc_founder.toFixed(3)),
        ci: null,
        highlight: false,
      },
    ],
  };

  // Module 2: TLY liquidity mismatch (31 July 2026)
  const m2Json = readJson(dir, 'module2_results.json');
  const m2DtlCsv = readCsv(dir, 'module2_dtl_ana_31tem.csv');
  const m2BalCsv = readCsv(dir, 'module2_balance.csv');
  const tlyBal = m2BalCsv.find((r) => r.fon === 'TLY' && r.tarih === '2026-07-31');
  const navTl = m2Json.ana_31tem.fon_toplam_degeri;
  const reverseRepoTl = Number(tlyBal.b_ters_repo);
  const repoDebtTl = Math.abs(Number(tlyBal.b_repo));
  const netNoReverseRepoPct = Number(((m2Json.ana_31tem.net_tampon - reverseRepoTl / navTl) * 100).toFixed(1));

  const targetOrder = ['OZATD', 'TRHOL', 'TEHOL', 'PEKGY', 'DSTKF'];
  const m2Bars = targetOrder.map((ticker) => {
    const row = m2DtlCsv.find((r) => r.kod === ticker);
    return {
      ticker,
      dtl20: Math.round(Number(row.dtl_20)),
      dtl20Exact: Number(Number(row.dtl_20).toFixed(1)),
      valueBn: Number((Number(row.deger) / 1e9).toFixed(1)),
      floatSharePct: Number((Number(row.dolasim_payi) * 100).toFixed(0)),
    };
  });
  const m2 = {
    navBn: Number((navTl / 1e9).toFixed(1)),
    equityPct: Number((m2Json.ana_31tem.hisse_orani * 100).toFixed(1)),
    repoDebtBn: Number((repoDebtTl / 1e9).toFixed(2)),
    reverseRepoBn: Number((reverseRepoTl / 1e9).toFixed(1)),
    bars: m2Bars,
    buffers: [
      {
        label: 'Gross liquid assets',
        pct: Number((m2Json.ana_31tem.brut_tampon * 100).toFixed(1)),
        note: 'Reverse repo, deposits and cash before repo borrowing',
      },
      {
        label: 'Net cash buffer',
        pct: Number((m2Json.ana_31tem.net_tampon * 100).toFixed(1)),
        note: `After subtracting ${(repoDebtTl / 1e9).toFixed(2)} bn TL in repo debt`,
      },
      {
        label: 'If reverse repo defaults',
        pct: netNoReverseRepoPct,
        note: `${(reverseRepoTl / 1e9).toFixed(1)} bn TL reverse repo backed by own group real-estate fund`,
      },
    ],
  };

  // Module 3: DSTKF collateral network (31 July 2026)
  const m3ColCsv = readCsv(dir, 'module3_collateral.csv')
    .filter((r) => r.tarih === '2026-07-31' && r.teminat === 'DSTKF')
    .map((r) => ({
      fund: r.fon,
      manager: FUND_MANAGERS[r.fon] || 'Other',
      valueBn: Number((Number(r.deger) / 1e9).toFixed(1)),
      rawValue: Number(r.deger),
      sharesM: Number((Number(r.teminat_adet) / 1e6).toFixed(2)),
      ratePct: Number(Number(r.ort_faiz).toFixed(1)),
      fundSharePct: Number((Number(r.fon_payi) * 100).toFixed(1)),
    }))
    .sort((a, b) => b.rawValue - a.rawValue);
  const m3TotalBn = Number((m3ColCsv.reduce((s, x) => s + x.rawValue, 0) / 1e9).toFixed(1));
  const m3SharesM = Number(m3ColCsv.reduce((s, x) => s + x.sharesM, 0).toFixed(1));
  const m3 = {
    totalBn: m3TotalBn,
    sharesM: m3SharesM,
    funds: m3ColCsv,
  };

  // Module 6: DSTKF reverse valuation (S2 and S3 3x4 grids)
  const m6Json = readJson(dir, 'module6_results.json');
  const m6Repro = readJson(dir, 'module6_reproduction.json');
  const paths = [
    { key: 'dusuk', label: 'Lower CoE (33% to 18%)' },
    { key: 'rapor', label: 'IPO report CoE (38% to 22%)' },
    { key: 'piyasa', label: 'Market CoE (43% to 27%)' },
  ];
  const gs = [0.02, 0.05, 0.08, 0.11];
  const buildMatrix = (solKey) => {
    const list = m6Json.izgara[solKey];
    let aboveOne = 0;
    const rows = paths.map((p) => {
      const cells = gs.map((g) => {
        const hit = list.find((r) => r.patika === p.key && Math.abs(r.g - g) < 1e-6);
        const ratio = Number(hit.oran_b.toFixed(2));
        if (ratio >= 1) aboveOne++;
        return {
          gPct: Math.round(g * 100),
          ratio,
          profitBn: Number((hit.gereken_kar / 1e6).toFixed(0)),
          driverPct: Number((hit.x * 100).toFixed(0)),
          aboveOne: ratio >= 1,
        };
      });
      return { pathLabel: p.label, cells };
    });
    return { rows, aboveOne, total: 12 };
  };
  const m6 = {
    ipoPrice: Number(m6Repro.uctan_uca_fiyat.toFixed(2)),
    sep4Price: m6Json.girdiler.fiyat['2026-09-04'],
    nov9Price: m6Json.girdiler.fiyat['2026-11-09'],
    reportModelPrice: Number(m6Json.S4.pay_basina_tl_g_yuzde2.toFixed(0)),
    trailingProfitBn: Number((m6Json.girdiler.son12 / 1e6).toFixed(1)),
    sectorProfitBn: Number((m6Json.girdiler.sek12 / 1e6).toFixed(1)),
    sectorGrowthPct: Number((m6Json.girdiler.sek_buyume * 100).toFixed(1)),
    s2: buildMatrix('S2'),
    s3: buildMatrix('S3'),
  };

  // Module 4: Bubble tests (PSY / S10 gates A-D)
  const m4Json = readJson(dir, 'module4_results.json');
  const verdictEn = {
    DSTKF: { locked: 'Strong rise; cannot distinguish from steady drift', note: '' },
    OZATD: { locked: 'Explosive, separates from controls', note: 'Fails in weekly data' },
    TEHOL: { locked: 'Strong rise; cannot distinguish from 10% price limits', note: '' },
    TRHOL: { locked: 'Explosive behaviour not shown', note: '' },
    PEKGY: { locked: 'Explosive, separates from controls', note: 'Fragile in sensitivity tests' },
  };
  const m4Order = ['DSTKF', 'OZATD', 'TEHOL', 'TRHOL', 'PEKGY'];
  const m4 = {
    universeAbcPct: Number((m4Json.kontrol.evren_ortak.ABC * 100).toFixed(0)),
    universeN: m4Json.kontrol.evren_ortak.n,
    rows: m4Order.map((ticker) => {
      const h = m4Json.hisseler[ticker];
      const isPrimary = h.rol === 'birincil';
      const pA = isPrimary ? h.S10.pA_holm : h.S10.pA;
      return {
        ticker,
        role: isPrimary ? 'Primary' : 'Comparison',
        relGain: Number(m4Json.betim[ticker].kat_goreli.toFixed(0)),
        pA,
        passA: pA < 0.05,
        pB: h.S10.pB,
        passB: h.S10.pB < 0.05,
        pC: h.S10.pC,
        passC: h.S10.pC < 0.05,
        passD: Boolean(h.D.gecti),
        verdict: verdictEn[ticker].locked,
        verdictNote: verdictEn[ticker].note,
      };
    }),
  };

  // Module 7: Policy counterfactuals (6 interactive states: x0 in [0.1, 0.25] x L in [0, 3, 5])
  const m7Grid = readCsv(dir, 'module7_grid.csv').filter(
    (r) => r.Y === '1.0' && r.alfa === '0.2' && ['0.1', '0.25'].includes(r.x0) && ['0', '3', '5'].includes(r.L),
  );
  const m7States = {};
  for (const x0 of ['0.1', '0.25']) {
    for (const L of ['0', '3', '5']) {
      const key = `${x0}_${L}`;
      const baseRow = m7Grid.find((r) => r.x0 === x0 && r.L === L && r.arac === 'B0' && r.kilit_kapsami === '12 hisse');
      const baseAllRow = m7Grid.find((r) => r.x0 === x0 && r.L === L && r.arac === 'B0' && r.kilit_kapsami === 'bütün');
      const baseZm = Number(baseRow.ZM_mlr);
      const baseAllZm = Number(baseAllRow.ZM_mlr);

      const tools = M7_TOOL_LABELS.map(([code, label]) => {
        const row = m7Grid.find((r) => r.x0 === x0 && r.L === L && r.arac === code && r.kilit_kapsami === '12 hisse');
        const allRow =
          code === 'E1 hisse' && L !== '0'
            ? m7Grid.find((r) => r.x0 === x0 && r.L === L && r.arac === code && r.kilit_kapsami === 'bütün')
            : null;
        return {
          code,
          label,
          adv: Number((Number(row.A) * 100).toFixed(1)),
          lossIndex: Math.round((Number(row.ZM_mlr) / baseZm) * 100),
          lossBn: Number(Number(row.ZM_mlr).toFixed(2)),
          unpaidPct: Math.round(Number(row.eksik) * 100),
          days: Math.round(Number(row.gun)),
          allLockedAdv: allRow ? Number((Number(allRow.A) * 100).toFixed(1)) : null,
          allLockedLossIndex: allRow ? Math.round((Number(allRow.ZM_mlr) / baseAllZm) * 100) : null,
          allLockedUnpaidPct: allRow ? Math.round(Number(allRow.eksik) * 100) : null,
        };
      });
      m7States[key] = {
        x0Pct: Math.round(Number(x0) * 100),
        lockDays: Number(L),
        baseLossBn: Number(baseZm.toFixed(2)),
        tools,
      };
    }
  }

  return { m5, m1, m2, m3, m6, m4, m7: { states: m7States, defaultKey: '0.1_5' } };
}
