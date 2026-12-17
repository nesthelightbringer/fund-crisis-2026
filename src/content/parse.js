// Parses docs/SLIDES_CONTENT.md into { [slideNumber]: { lines, notes } }.
// The markdown is the source of truth; speaker notes are taken from it verbatim.
export function parseContent(md) {
  const out = {};
  const parts = md.split(/<!-- Slide number: (\d+) -->/);
  for (let i = 1; i < parts.length; i += 2) {
    const n = Number(parts[i]);
    const body = parts[i + 1];
    const [slidePart, notesPart = ''] = body.split(/^### Notes:\s*$/m);
    const lines = slidePart
      .split('\n')
      .map((l) => l.trim())
      .filter(Boolean);
    out[n] = { lines, notes: notesPart.trim() };
  }
  return out;
}

export function escapeHtml(s) {
  return String(s)
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;');
}

export function notesAside(text) {
  if (!text) return '';
  return `<aside class="notes">${text
    .split(/\n\s*\n/)
    .map((p) => `<p>${escapeHtml(p.trim())}</p>`)
    .join('')}</aside>`;
}
