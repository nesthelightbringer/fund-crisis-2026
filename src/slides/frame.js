import { escapeHtml, notesAside } from '../content/parse.js';

// Standard content slide: eyebrow, serif title, body, source line, Turkish notes.
// eyebrow/title/source/body are HTML strings copied verbatim from docs/SLIDES_CONTENT.md.
export function contentSlide({ n, id, eyebrow, title, body, source, notes, className = '' }) {
  return `
<section class="slide ${className}" data-id="${id}">
  <header class="sl-head">
    <p class="eyebrow">${eyebrow}</p>
    <h2 class="title">${title}</h2>
  </header>
  <div class="sl-body">${body}</div>
  ${source ? `<footer class="sl-source">${source}</footer>` : ''}
  ${notesAside(notes)}
</section>`;
}

// Temporary stand-in for slides not built yet: real eyebrow, title, source and notes from the content file.
export function placeholderSlide(n, content) {
  const c = content[n];
  if (!c) return '';
  const source = c.lines.find((l) => l.startsWith('Sources'));
  return contentSlide({
    n,
    id: `wip-${n}`,
    className: 'placeholder',
    eyebrow: escapeHtml(c.lines[0]),
    title: escapeHtml(c.lines[1]),
    body: `<p>slide ${n} · in progress</p>`,
    source: source ? escapeHtml(source) : '',
    notes: c.notes,
  });
}
