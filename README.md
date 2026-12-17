# Turkey’s September 2026 Investment Fund Crisis

An animated research deck on how a liquidity shock in 131 Turkish investment funds spread to equities,
deposits and economic policy. Built for a university Turkish Economy course (December 2026).

**Live deck:** https://nesthelightbringer.github.io/fund-crisis-2026/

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
| Concentration | TLY’s top five holdings were 74.9% of the fund; under the new Fund Guide, positions above 5% of a portfolio may total at most 20% |
| Valuation | DSTKF: IPO at 46.98 TL, valued at ≈2,320 TL (≈49×); P/B ≈57× vs 1.4× sector median; P/E ≈395× vs 4.7× |
| Money market risk | TP2 lent via repo at 43%, above the CBRT’s 40% overnight lending ceiling (policy rate 37%); one-year return +60.4% |
| Market impact | September 2026: BIST 30 −9.8%, BIST 100 −16.65%, BIST All-100 ≈−35% |

≈ marks estimates. DSTKF price, market value and multiples are derived from TLY’s 31 Aug 2026 portfolio
valuation and assume 333.3 m shares.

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

## Roadmap

A Python notebook that reproduces the deck’s figures:
- DSTKF multiples vs sector peers
- TP2 vs other money market funds
- concentration metrics (top-5 share, HHI)

## Disclaimer

Educational project. Not investment advice. Legal proceedings related to these events are ongoing; the
deck explains economic mechanisms only and does not assess any person’s conduct.

## License

Code: MIT (see `LICENSE`). Presentation text and figure selection © 2026 Enes Ersoy; quote with attribution.
Third-party libraries and fonts: see `THIRD_PARTY_NOTICES.md`.
