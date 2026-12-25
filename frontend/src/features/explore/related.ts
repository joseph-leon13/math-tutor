import { library } from "../guides/library";
const words = (v: string) => v.toLowerCase().match(/[\p{L}\p{N}]+/gu) ?? [];
const ignore = new Set(
  "the and that into from this with when what does where each have then for how are you your one can which will use".split(
    " ",
  ),
);
export function related(search: string) {
  const keys = [...new Set(words(search).filter((w) => !ignore.has(w)))].slice(0, 25);
  if (!keys.length) return [];
  function score(s: string) {
    const parts = new Set(words(s));
    return keys.filter((k) => parts.has(k)).length;
  }
  return library
    .flatMap((guide) =>
      guide.chapters.map((chapter) => {
        const terms = chapter.terms
          .map(([name, definition]) => ({
            name,
            definition,
            value: score(name) * 4 + score(definition),
          }))
          .sort((a, b) => b.value - a.value);
        const best = terms[0];
        const value = (best?.value ?? 0) + score(chapter.title) * 3 + score(chapter.text);
        const excerpt = best?.value ? best.name + " — " + best.definition : chapter.text;
        return { guide: guide.subject, chapter, excerpt, value };
      }),
    )
    .filter((m) => m.value > 0)
    .sort((a, b) => b.value - a.value)
    .slice(0, 6);
}
