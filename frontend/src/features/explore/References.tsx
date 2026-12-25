import { useState, useMemo } from "react";
import { related } from "./related";
import { Math as Formula } from "../tutor/MathText";
export default function References({ initial }: { initial: string }) {
  const [search, set] = useState(initial);
  const matches = useMemo(() => related(search), [search]);
  return (
    <>
      <input
        type="search"
        aria-label="Search local guides"
        placeholder="Search all guides and definitions"
        value={search}
        onChange={(e) => set(e.target.value)}
      />
      {!matches.length && <p>Try a term such as “bias” or “chain rule”.</p>}
      {matches.map(({ guide, chapter, excerpt }) => (
        <details key={guide + chapter.title}>
          <summary>
            {guide} · {chapter.title}
          </summary>
          <p>{excerpt}</p>
          {excerpt !== chapter.text && <p>{chapter.text}</p>}
          {chapter.steps.map(([tex, explanation], i) => (
            <div key={i}>
              <Formula tex={tex} display />
              <p>{explanation}</p>
            </div>
          ))}
        </details>
      ))}
    </>
  );
}
