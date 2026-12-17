// Scans every file git would commit (tracked + untracked, not ignored). Run before every commit.
import { execSync } from 'node:child_process';
import fs from 'node:fs';
import { findLeaks, hasRules, selfTest } from './sensitive.mjs';

const files = execSync('git ls-files --cached --others --exclude-standard -z', { encoding: 'utf8' }).split('\0').filter(Boolean);
const FORBIDDEN_PATH = /^(private|reference|pdf|research_notes|reports|dist[^/]*)\/|^(CLAUDE|HANDOFF|START_PROMPT)\.md$|\.(pdf|zip|pptx)$|(^|\/)\.env/i;
const BINARY = /\.(woff2?|png|jpe?g|gif|ico|webp)$/i;
const bad = [];
for (const f of files) {
  if (FORBIDDEN_PATH.test(f)) { bad.push(`${f}: must not be committed`); continue; }
  if (!fs.existsSync(f) || BINARY.test(f)) continue;
  const text = fs.readFileSync(f, 'utf8');
  if (f !== 'package-lock.json' && /\b[0-9a-f]{64}\b/i.test(text)) bad.push(`${f}: 64-hex string (rules belong outside the repo)`);
  const leaks = findLeaks(text);
  if (leaks.length) bad.push(`${f}: ${leaks.join(', ')}`);
}
const st = selfTest();
bad.push(...st.problems.map((p) => `self-test: ${p}`));
console.log(hasRules ? 'content rules: loaded' : 'content rules: not available, structural checks only');
if (bad.length) { console.error('✗ repo check FAILED, do not commit:\n  ' + bad.join('\n  ')); process.exit(1); }
console.log(`✓ repo check passed (${files.length} files scanned)`);
