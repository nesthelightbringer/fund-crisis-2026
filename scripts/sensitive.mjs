// Content-leak scanner. Rules are kept outside the repository: private/leak-rules.json or the
// LEAK_RULES_JSON environment variable. Without rules, callers run structural checks only.
// Reports rule ids only, never the matched text, so CI logs stay clean.
import crypto from 'node:crypto';
import fs from 'node:fs';
import path from 'node:path';
import { pathToFileURL } from 'node:url';

const RULES_FILE = path.resolve('private/leak-rules.json');

function loadRules() {
  const env = (process.env.LEAK_RULES_JSON || '').trim();
  const raw = env || (fs.existsSync(RULES_FILE) ? fs.readFileSync(RULES_FILE, 'utf8') : '');
  if (!raw) return null;
  const r = JSON.parse(raw);
  const ok = r.version === 1 &&
    Array.isArray(r.nameTokenHashes) && r.nameTokenHashes.every((h) => /^[0-9a-f]{64}$/.test(h)) &&
    Array.isArray(r.markers) && r.markers.every((m) => m.id && m.text && ['exact', 'folded'].includes(m.match));
  if (!ok) throw new Error('leak rules: invalid format');
  return r;
}

export const rules = loadRules();
export const hasRules = rules !== null;

const ENT = { amp: '&', lt: '<', gt: '>', quot: '"', apos: "'", nbsp: '\u00a0', rsquo: '’', lsquo: '‘', rdquo: '”', ldquo: '“', ndash: '–', mdash: '—' };
const cp = (n, m) => (n >= 0 && n <= 0x10ffff ? String.fromCodePoint(n) : m);

// Undo the escapes a minifier or an HTML/URL encoder could use to hide a match.
export function decode(text) {
  return String(text)
    .replace(/\\u\{([0-9a-fA-F]+)\}/g, (m, h) => cp(parseInt(h, 16), m))
    .replace(/\\u([0-9a-fA-F]{4})/g, (m, h) => cp(parseInt(h, 16), m))
    .replace(/\\x([0-9a-fA-F]{2})/g, (m, h) => cp(parseInt(h, 16), m))
    .replace(/&#x([0-9a-fA-F]+);?/g, (m, h) => cp(parseInt(h, 16), m))
    .replace(/&#(\d+);?/g, (m, d) => cp(Number(d), m))
    .replace(/&([a-z]+);/gi, (m, n) => ENT[n.toLowerCase()] ?? m)
    .replace(/(?:%[0-9a-fA-F]{2})+/g, (m) => { try { return decodeURIComponent(m); } catch { return m; } })
    .normalize('NFC');
}

// Case- and diacritic-insensitive form (Turkish dotless ı → i).
export function fold(text) {
  return text.normalize('NFKD').replace(/\p{M}+/gu, '').replace(/ı/g, 'i').toLowerCase().replace(/\s+/g, ' ');
}

const sha = (s) => crypto.createHash('sha256').update(s.normalize('NFC')).digest('hex');
const forms = (t) => new Set([t.toLowerCase(), t.toLocaleLowerCase('tr-TR'), fold(t)]);

export function findLeaks(rawText) {
  if (!rules) return [];
  const text = decode(rawText);
  const folded = fold(text);
  const hits = new Set();
  for (const m of rules.markers) {
    if (m.match === 'exact' ? text.includes(m.text) : folded.includes(fold(m.text))) hits.add(`rule ${m.id}`);
  }
  const [min, max] = rules.tokenLength || [2, 40];
  const hashes = new Set(rules.nameTokenHashes);
  for (const t of new Set(text.match(/\p{L}+/gu) || [])) {
    if (t.length < min || t.length > max) continue;
    if ([...forms(t)].some((f) => hashes.has(sha(f)))) { hits.add('rule name-token'); break; }
  }
  return [...hits];
}

const bytesPct = (s) => [...new TextEncoder().encode(s)].map((b) => '%' + b.toString(16).padStart(2, '0')).join('');

// Proves the rules still work: no hits on the public content, every rule fires on the local material,
// and encoded variants are caught. Returns problems as rule ids only.
export function selfTest() {
  if (!rules) return { skipped: true, problems: [] };
  const problems = [];
  const pub = findLeaks(fs.readFileSync('docs/SLIDES_CONTENT.md', 'utf8'));
  if (pub.length) problems.push(`public content file triggers ${pub.join(', ')}`);
  const local = ['private/SLIDES_CONTENT.full.md', 'private/class-only.js']
    .filter((f) => fs.existsSync(f)).map((f) => fs.readFileSync(f, 'utf8')).join('\n');
  if (local) {
    const got = new Set(findLeaks(local));
    for (const m of rules.markers) if (!got.has(`rule ${m.id}`)) problems.push(`rule ${m.id} does not fire on local material`);
    if (!got.has('rule name-token')) problems.push('rule name-token does not fire on local material');
    for (const m of rules.markers) {
      const v = [
        [...m.text].map((c) => `\\u${c.charCodeAt(0).toString(16).padStart(4, '0')}`).join(''),
        [...m.text].map((c) => `&#${c.codePointAt(0)};`).join(''),
        bytesPct(m.text),
      ];
      if (m.match === 'folded') v.push(m.text.toUpperCase(), fold(m.text));
      if (v.some((x) => !findLeaks(x).includes(`rule ${m.id}`))) problems.push(`rule ${m.id} misses an encoded variant`);
    }
  }
  return { skipped: false, problems };
}

// CLI: --self-test | --add-folded-hashes <file>
if (process.argv[1] && import.meta.url === pathToFileURL(path.resolve(process.argv[1])).href) {
  const [, , cmd, file] = process.argv;
  if (!rules) { console.log('content rules: not available'); process.exit(cmd ? 1 : 0); }
  if (cmd === '--self-test') {
    const { problems } = selfTest();
    if (problems.length) { console.error('✗ self-test:\n  ' + problems.join('\n  ')); process.exit(1); }
    console.log(`✓ self-test passed (${rules.markers.length} markers + name tokens)`);
  } else if (cmd === '--add-folded-hashes') {
    if (!fs.existsSync(RULES_FILE)) throw new Error('needs private/leak-rules.json');
    const set = new Set(rules.nameTokenHashes);
    const before = set.size;
    for (const t of new Set(decode(fs.readFileSync(file, 'utf8')).match(/\p{L}+/gu) || [])) {
      if ([...forms(t)].some((f) => set.has(sha(f)))) for (const f of forms(t)) set.add(sha(f));
    }
    rules.nameTokenHashes = [...set].sort();
    fs.writeFileSync(RULES_FILE, JSON.stringify(rules, null, 2) + '\n');
    console.log(`hashes: ${before} → ${set.size}`);
  }
}
