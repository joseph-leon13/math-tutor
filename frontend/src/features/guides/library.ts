import { neural } from "./neural";
import { math } from "./math";
import { advanced } from "./advanced";
import { ml } from "./ml";
export const library = [...math, ml, neural, ...advanced];
export const entries = library
  .flatMap((guide) =>
    guide.chapters.flatMap((chapter) =>
      chapter.terms.map(([term, definition]) => ({ guide, chapter, term, definition })),
    ),
  )
  .sort((a, b) => a.term.localeCompare(b.term));
export function lookup(query: string) {
  const key = query.toLowerCase().trim();
  const matches = entries.filter(({ term, definition, chapter, guide }) =>
    [term, definition, chapter.title, guide.subject].some((s) => s.toLowerCase().includes(key)),
  );
  return matches.sort(
    (a, b) =>
      Number(b.term.toLowerCase().includes(key)) - Number(a.term.toLowerCase().includes(key)),
  );
}
