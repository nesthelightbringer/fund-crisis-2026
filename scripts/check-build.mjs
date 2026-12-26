// Post-build checks. Usage: node scripts/check-build.mjs class|public
import fs from 'node:fs';
import path from 'node:path';
import { findLeaks, hasRules } from './sensitive.mjs';

const mode = process.argv[2];
const dir = mode === 'class' ? 'dist-class' : 'dist-public';
const errors = [];
const walk = (d) =>
  fs.readdirSync(d, { withFileTypes: true }).flatMap((e) => (e.isDirectory() ? walk(path.join(d, e.name)) : [path.join(d, e.name)]));
const files = walk(dir);
const textFiles = files.filter((f) => /\.(html|js|css|json|txt|md|svg|map)$/.test(f));

const FORBIDDEN = ['private/', 'class-only', 'SLIDES_CONTENT.full', 'leak-rules', 'reference/', 'data-slide='];
if (mode === 'public') {
  for (const f of files) if (/private|class-only|\.full\./i.test(path.relative(dir, f))) errors.push(`unexpected file ${f}`);
  for (const f of textFiles) {
    const t = fs.readFileSync(f, 'utf8');
    for (const s of FORBIDDEN) if (t.includes(s)) errors.push(`structural: "${s}" in ${f}`);
    const leaks = findLeaks(t);
    if (leaks.length) errors.push(`LEAK in ${f}: ${leaks.join(', ')}`);
  }
  const og = path.join(dir, 'og-image.png');
  if (!fs.existsSync(og)) errors.push('og-image.png missing (run npm run og-image)');
  else { const b = fs.readFileSync(og); if (b.readUInt32BE(16) !== 1200 || b.readUInt32BE(20) !== 630) errors.push('og-image.png must be 1200×630'); }
  const html = fs.readFileSync(path.join(dir, 'index.html'), 'utf8');
  for (const p of ['og:title', 'og:image', 'twitter:card', 'rel="canonical"']) if (!html.includes(p)) errors.push(`index.html missing ${p}`);
  const researchPath = path.join(dir, 'research', 'index.html');
  if (!fs.existsSync(researchPath)) errors.push('research/index.html missing');
  else {
    const rHtml = fs.readFileSync(researchPath, 'utf8');
    if (rHtml.includes('<!--RESEARCH_CONTENT-->')) errors.push('research/index.html placeholder was not replaced');
    if (/\b(NaN|undefined)\b/.test(rHtml)) errors.push('research/index.html contains NaN or undefined');
    if (!rHtml.includes('rel="canonical"') || !rHtml.includes('/research/')) errors.push('research/index.html missing research canonical URL');
  }
  console.log(hasRules ? 'content rules: loaded' : 'content rules: not available here, structural checks only');
}

if (mode === 'class') {
  if (files.length !== 1 || !files[0].endsWith('index.html')) {
    errors.push(`class build should be one index.html, got: ${files.join(', ')}`);
  }
  const html = fs.readFileSync(path.join(dir, 'index.html'), 'utf8');
  if (!hasRules) errors.push('class check needs the local leak rules (private/leak-rules.json)');
  else if (!findLeaks(html).length) errors.push('class build is missing its class-only content');
  if (/url\((?!["']?data:)[^)]*\.woff2/.test(html)) errors.push('class build references an external font file');
  if (/<(script|link)[^>]+(src|href)=["'](?!data:)[^"']+/i.test(html)) errors.push('class build references an external script or stylesheet');
  if (/https?:\/\/fonts\.(googleapis|gstatic)/.test(html)) errors.push('class build references Google Fonts');
  console.log(`class build: ${(fs.statSync(path.join(dir, 'index.html')).size / 1024 / 1024).toFixed(2)} MB single file`);
}

for (const f of textFiles.filter((f) => f.endsWith('.js') || f.endsWith('.html'))) {
  if (/\bimport\(/.test(fs.readFileSync(f, 'utf8'))) console.warn(`warning: dynamic import() found in ${f}`);
}

if (errors.length) {
  console.error(`\n✗ ${mode} build check FAILED\n  ` + errors.join('\n  '));
  process.exit(1);
}
console.log(`✓ ${mode} build check passed (${files.length} files)`);
