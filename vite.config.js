import { defineConfig } from 'vite';
import { viteSingleFile } from 'vite-plugin-singlefile';
import { fileURLToPath } from 'node:url';
import fs from 'node:fs';

const here = (p) => fileURLToPath(new URL(p, import.meta.url));

const SITE = 'https://nesthelightbringer.github.io/fund-crisis-2026/';
const TITLE = 'Turkey’s September 2026 Investment Fund Crisis';
const DESC = 'How a liquidity shock in 131 funds spread to equities, deposits and economic policy. Turkish Economy course presentation.';

// Social/SEO tags for the web version only (the offline class file must not reference external URLs).
function socialMeta() {
  const prop = [
    ['og:type', 'website'],
    ['og:title', TITLE],
    ['og:description', DESC],
    ['og:url', SITE],
    ['og:image', `${SITE}og-image.png`],
    ['og:image:width', '1200'],
    ['og:image:height', '630'],
    ['og:image:alt', TITLE],
  ];
  const name = [
    ['twitter:card', 'summary_large_image'],
    ['twitter:title', TITLE],
    ['twitter:description', DESC],
    ['twitter:image', `${SITE}og-image.png`],
  ];
  return {
    name: 'social-meta',
    transformIndexHtml: () => [
      { tag: 'link', attrs: { rel: 'canonical', href: SITE }, injectTo: 'head' },
      ...prop.map(([property, content]) => ({ tag: 'meta', attrs: { property, content }, injectTo: 'head' })),
      ...name.map(([n, content]) => ({ tag: 'meta', attrs: { name: n, content }, injectTo: 'head' })),
    ],
  };
}

// Two builds from one codebase:
//   --mode public → the web version (GitHub Pages). '@class-only' resolves to an empty stub.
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
    plugins: isClass ? [viteSingleFile()] : [socialMeta()],
    build: {
      outDir: isClass ? 'dist-class' : 'dist-public',
      emptyOutDir: true,
      assetsInlineLimit: isClass ? 100_000_000 : 4096,
    },
  };
});
