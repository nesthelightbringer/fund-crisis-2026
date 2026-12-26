import { defineConfig } from 'vite';
import { viteSingleFile } from 'vite-plugin-singlefile';
import { fileURLToPath } from 'node:url';
import fs from 'node:fs';
import { loadResearchData } from './src/research/load-data.js';
import { renderResearchPage } from './src/research/render.js';

const here = (p) => fileURLToPath(new URL(p, import.meta.url));
const REPO_ROOT = here('./');

const SITE = 'https://nesthelightbringer.github.io/fund-crisis-2026/';
const DECK_TITLE = 'Turkey’s September 2026 Investment Fund Crisis';
const DECK_DESC = 'How a liquidity shock in 131 funds spread to equities, deposits and economic policy. Turkish Economy course presentation.';
const RESEARCH_TITLE = 'Research Dossier: Turkey’s September 2026 Investment Fund Crisis';
const RESEARCH_DESC = 'Seven quantitative studies of Turkey’s September 2026 investment fund crisis using public filings, market prices and TEFAS data.';

// Social/SEO tags for the web version only (the offline class file must not reference external URLs).
function socialMeta() {
  return {
    name: 'social-meta',
    transformIndexHtml: (_html, ctx) => {
      const isResearch = (ctx.path || '').startsWith('/research');
      const url = isResearch ? `${SITE}research/` : SITE;
      const title = isResearch ? RESEARCH_TITLE : DECK_TITLE;
      const desc = isResearch ? RESEARCH_DESC : DECK_DESC;
      const prop = [
        ['og:type', isResearch ? 'article' : 'website'],
        ['og:title', title],
        ['og:description', desc],
        ['og:url', url],
        ['og:image', `${SITE}og-image.png`],
        ['og:image:width', '1200'],
        ['og:image:height', '630'],
        ['og:image:alt', title],
      ];
      const name = [
        ['twitter:card', 'summary_large_image'],
        ['twitter:title', title],
        ['twitter:description', desc],
        ['twitter:image', `${SITE}og-image.png`],
      ];
      return [
        { tag: 'link', attrs: { rel: 'canonical', href: url }, injectTo: 'head' },
        ...prop.map(([property, content]) => ({ tag: 'meta', attrs: { property, content }, injectTo: 'head' })),
        ...name.map(([n, content]) => ({ tag: 'meta', attrs: { name: n, content }, injectTo: 'head' })),
      ];
    },
  };
}

// Build-time research page renderer + virtual Module 7 dataset (reads analysis/data/processed/* directly).
function researchDossierPlugin() {
  const VIRTUAL_ID = 'virtual:research-m7';
  const RESOLVED_ID = '\0' + VIRTUAL_ID;
  let cached = null;
  const getData = () => {
    if (!cached) cached = loadResearchData(REPO_ROOT);
    return cached;
  };
  return {
    name: 'research-dossier',
    buildStart() {
      cached = null;
    },
    resolveId(id) {
      if (id === VIRTUAL_ID) return RESOLVED_ID;
      return null;
    },
    load(id) {
      if (id === RESOLVED_ID) {
        return `export default ${JSON.stringify(getData().m7)};`;
      }
      return null;
    },
    transformIndexHtml(html, ctx) {
      if (!(ctx.path || '').startsWith('/research')) return html;
      return html.replace('<!--RESEARCH_CONTENT-->', renderResearchPage(getData()));
    },
  };
}

// Two builds from one codebase:
//   --mode public → the web version (GitHub Pages: slide deck + /research/ dossier). '@class-only' resolves to an empty stub.
//   --mode class  → offline single HTML file for the live lecture; adds local-only material (not in this repository).
export default defineConfig(({ mode }) => {
  const isClass = mode === 'class';
  const privateEntry = here('./private/class-only.js');

  if (isClass && !fs.existsSync(privateEntry)) {
    throw new Error('Class mode needs local-only files that are not in this repository. Use npm run dev / npm run build:public.');
  }

  return {
    base: './',
    publicDir: isClass ? false : 'public',
    resolve: {
      alias: {
        '@class-only': isClass ? privateEntry : here('./src/class-only.stub.js'),
      },
    },
    define: {
      __BUILD__: JSON.stringify(isClass ? 'class' : 'public'),
    },
    plugins: isClass ? [viteSingleFile()] : [researchDossierPlugin(), socialMeta()],
    build: {
      outDir: isClass ? 'dist-class' : 'dist-public',
      emptyOutDir: true,
      assetsInlineLimit: isClass ? 100_000_000 : 4096,
      ...(isClass
        ? {}
        : {
            rolldownOptions: {
              input: {
                main: here('./index.html'),
                research: here('./research/index.html'),
              },
            },
          }),
    },
  };
});
