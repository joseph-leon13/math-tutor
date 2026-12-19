import { Math } from "./MathText.tsx";
import { placeholderConcept as concept } from "./placeholderTutorState.ts";
import styles from "./TutorCards.module.css";

export const ConceptCard = () => (
  <section className={styles.card} aria-label="Concept">
    <div className={styles.cardHeader}>
      <span className={styles.eyebrow}>Concept</span>
      <span className={styles.meta}>Mastery {concept.mastery}%</span>
    </div>
    <h2 className={styles.conceptTitle}>{concept.title}</h2>
    <div className={styles.conceptFormula}>
      <Math tex={concept.formula} />
    </div>
    <p className={styles.conceptBody}>{concept.explanation}</p>
  </section>
);
