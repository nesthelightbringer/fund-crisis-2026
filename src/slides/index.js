import contentMd from '../../docs/SLIDES_CONTENT.md?raw';
import classOnly from '@class-only';
import { parseContent } from '../content/parse.js';

import cover from './s01-cover.js';
import background from './s02-background.js';
import timeline from './s03-timeline.js';
import mechanism from './s04-mechanism.js';
import tly from './s05-tly.js';
import dstkf from './s06-dstkf.js';
import tp2 from './s07-tp2.js';
import redflags from './s08-redflags.js';
import trigger from './s09-trigger.js';
import contagion from './s10-contagion.js';
import equities from './s12-equities.js';
import watchdogs from './s13-watchdogs.js';
import response from './s14-response.js';
import lessons from './s15-lessons.js';
import references from './s16-references.js';

export function buildDeck() {
  const content = parseContent(contentMd);
  // Optional local-only note variants (empty by default).
  for (const [n, notes] of Object.entries(classOnly.notesOverrides || {})) {
    if (content[n]) content[n].notes = notes;
  }
  const ctx = { content, extraRefs: classOnly.extraRefs };
  // Deck order. classOnly.slide is null unless the local-only module provides one.
  const order = [cover, background, timeline, mechanism, tly, dstkf, tp2, redflags, trigger, contagion,
    classOnly.slide, equities, watchdogs, response, lessons, references];
  return order.filter(Boolean).map((make) => make(ctx)).join('\n');
}
