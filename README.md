# Turkey’s September 2026 Investment Fund Crisis

An animated research deck on how a liquidity shock in 131 Turkish investment funds spread to equities,
deposits and economic policy. Built for a university Turkish Economy course (December 2026).

**Live deck:** https://nesthelightbringer.github.io/fund-crisis-2026/  
**Research dossier:** https://nesthelightbringer.github.io/fund-crisis-2026/research/

![Cover of the deck](public/og-image.png)

## Summary

In mid-September 2026, missed redemption payments at one fund manager and defaults at another were followed
by the closure of 131 funds. The deck traces the mechanism: a self-reinforcing valuation loop in thinly traded
stocks, concentrated hedge fund portfolios, money market funds earning above-ceiling repo rates against those
same stocks, and the 28 August Fund Guide as the trigger. It then covers the market impact, index-provider
warnings and the policy response.

## Key findings

| Theme | Finding |
|---|---|
| Scale | 2,886 investment funds, ≈5.9 million investors, ≈11.1 tn TL in fund assets (end-Aug 2026) |
| Feedback loop | One hedge fund (TLY) reported a 4,233% return for 2025, versus 14.6% for the BIST 100 |
| Concentration | TLY’s top five holdings were 74.9% of the fund. The new Fund Guide caps positions above 5% at 20% in total but does not count BIST 30 shares. Without DSTKF, then in the BIST 30, the other four were 49.5% |
| Valuation | DSTKF: IPO at 46.98 TL, valued at ≈2,320 TL (≈49×); P/B ≈52× vs 1.4× sector median; P/E ≈158× vs 4.7× |
| Money market risk | TP2 lent via repo at 43%, above the CBRT’s 40% overnight lending ceiling (policy rate 37%); one-year return +60.4% |
| Market impact | September 2026: BIST 30 −9.8%, BIST 100 −16.65%, BIST All-100 ≈−35% |

≈ marks estimates. DSTKF price, market value and multiples are derived from TLY’s 4 Sep 2026 portfolio
valuation and assume 333.3 m shares.

## Research

The deck explains what happened. The [research dossier](https://nesthelightbringer.github.io/fund-crisis-2026/research/)
and the seven studies in [`analysis/`](analysis/) test parts of that story with public data. Code and
processed outputs are in the repository; the raw market archives and copyrighted filings are not. The
technical notes are in Turkish.

| Study | Result |
|---|---|
| [1. Fund screen](analysis/README.md) | Using data up to 1 September, a simple score ranked the seven managers’ money market funds above most others (AUC 0.80, 95% interval 0.51 to 0.98). One yield rule did better: 0.86 |
| [2. Liquidity](analysis/MODULE2.md) | At 20% of daily volume, TLY needed 206 trading days to sell its largest position. Its net cash was 1.9% of the fund |
| [3. Contagion](analysis/MODULE3.md) | DSTKF shares backed 64.4 bn TL of reverse repo at five funds from three managers. Only 28% of the closed funds’ equity holdings are visible |
| [4. Price behaviour](analysis/MODULE4.md) | DSTKF rose about 20-fold against the index, but the test cannot tell this from a steady drift. OZATD passes in daily data and fails in weekly data |
| [5. Event study](analysis/MODULE5.md) | Stocks held heavily by these funds fell much more than similar stocks. About 85% of the gap opened from 17 September, the day the funds were closed |
| [6. Valuation](analysis/MODULE6.md) | With a constant return on equity, 2,320 TL a share needed a 2028 profit of 1.0 to 2.8 times that of the whole factoring sector |
| [7. Policy tools](analysis/MODULE7.md) | In a simulated 10% redemption with no price lock, swing pricing, gates and notice periods barely changed the loss. The Guide’s limits cut it from 7.7 to 1.7 bn TL |

These are measurements and simulations, not findings of misconduct. Each note lists its limits.

## Corrections

- 26 December 2026: slides 5 and 9 now state that the Fund Guide’s limits do not count BIST 30 shares.

## Sources

Official sources first: SPK (Capital Markets Board) fund guide and bulletins, CBRT press releases,
Financial Stability Committee, Law No. 7596 (Official Gazette), KAP disclosures, MSCI and S&P DJI
announcements. The full list is on the deck’s final slide. Source documents are linked, not stored here.

## How it is built

- **Vite 8 + Reveal.js 5.** Speaker notes (Turkish) in Reveal’s speaker view: press `S`.
- **Charts** are hand-built HTML/CSS/SVG (no chart library), so they print cleanly to PDF.
- **3D layer (three.js)** in three places, each with a 2D fallback. Press `D` to toggle, or open with `?flat`. It respects `prefers-reduced-motion`.
- **Content-driven.** Every on-slide line and note comes from [`docs/SLIDES_CONTENT.md`](docs/SLIDES_CONTENT.md). A headless-browser check confirms that every line renders verbatim and that nothing overflows the 1280×720 frame.
- **Self-hosted fonts:** Inter, Source Serif 4, JetBrains Mono. No CDN.

## Run locally

```bash
npm install
npm run dev            # http://localhost:5173
npm run build:public   # → dist-public/
npm run preview:public # http://localhost:4173
```

## Disclaimer

Educational project. Not investment advice. Legal proceedings related to these events are ongoing; the
deck explains economic mechanisms only and does not assess any person’s conduct.

## License

Code: MIT (see `LICENSE`). Presentation text and figure selection © 2026 Enes Ersoy; quote with attribution.
Third-party libraries and fonts: see `THIRD_PARTY_NOTICES.md`.
