import { Math as Formula } from "../tutor/MathText";
import { Explore } from "./Explore";
import { library } from "./library";
import type { Chapter } from "./types";
import styles from "./Guides.module.css";
export function Worked({ chapter }: { chapter: Chapter }) {
  return (
    <>
      {chapter.pages && (
        <p>
          Read alongside <em>Make Your Own Neural Network</em> · PDF pp. {chapter.pages}
        </p>
      )}
      <p data-lesson-intro="" className={styles.lead}>
        {chapter.text}
      </p>
      <h2>Language of this chapter</h2>
      <dl>
        {chapter.terms.map(([term, meaning]) => (
          <div key={term}>
            <dt>{term}</dt>
            <dd>{meaning}</dd>
          </div>
        ))}
      </dl>
      <h2>Work through the numbers</h2>
      <ol>
        {chapter.steps.map(([tex, explain], i) => (
          <li key={i}>
            <div className={styles.formula}>
              <Formula tex={tex} display />
            </div>
            <p>{explain}</p>
          </li>
        ))}
      </ol>
      <details>
        <summary>{chapter.why[0]}</summary>
        <p>{chapter.why[1]}</p>
      </details>
      {chapter.visual && <Explore kind={chapter.visual} />}
      {chapter.visual === "activation" && (
        <details>
          <summary>What does a learned bias change?</summary>
          <p>
            Set the weight to 1. A bias of −2 means the input must rise to 2 to make the score zero.
            Now try changing the weight. The dashed curve shows the same weight with zero bias.
          </p>
          <Explore kind="bias" />
        </details>
      )}
      {chapter.code && (
        <details>
          <summary>See the Python training loop</summary>
          <pre>{chapter.code}</pre>
        </details>
      )}
      <div className={styles.check}>
        <small>Check your understanding</small>
        <p>{chapter.check[0]}</p>
        <details>
          <summary>Show the reasoning</summary>
          <p>{chapter.check[1]}</p>
        </details>
      </div>
    </>
  );
}
export default function CourseWalkthrough({ id }: { id: string }) {
  const guide = library.find((g) => g.chapters.some((c) => c.skill === id));
  if (!guide) return null;
  const i = guide.chapters.findIndex((c) => c.skill === id);
  const chapter = guide.chapters[i]!;
  const start = guide.chapters.slice(0, i).findLastIndex((c) => c.skill) + 1;
  const extra = guide.chapters.slice(i + 1).some((c) => c.skill) ? [] : guide.chapters.slice(i + 1);
  const supplement = (c: Chapter) => (
    <details key={c.title}>
      <summary>{c.title}</summary>
      <Worked chapter={c} />
    </details>
  );
  return (
    <section className={styles.walkthrough}>
      {guide.chapters.slice(start, i).map(supplement)}
      <h2>{chapter.title}</h2>
      <Worked chapter={chapter} />
      {extra.map(supplement)}
    </section>
  );
}
