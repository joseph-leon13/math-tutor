// Active problem card. Hint / Show next step / Skip are inert until the Phase 2 tutor API.
import { BulbIcon } from "../icons/Icons.tsx";
import { Math } from "./MathText.tsx";
import { placeholderProblem as problem } from "./placeholderTutorState.ts";
import styles from "./TutorCards.module.css";

export const ProblemCard = ({ compact }: { compact: boolean }) => (
  <section className={`${styles.card} ${styles.problemCard}`} aria-label="Current problem">
    <div className={styles.cardHeader}>
      <span className={`${styles.eyebrow} ${styles.eyebrowAccent}`}>
        Problem {problem.index} of {problem.total}
      </span>
      <span className={styles.meta}>{compact ? "Write below ↓" : "Write on the right →"}</span>
    </div>
    <p className={styles.problemPrompt}>{compact ? problem.promptShort : problem.prompt}</p>
    <div className={styles.problemFormula}>
      <Math tex={problem.formula} />
    </div>
    <div className={styles.actionRow}>
      <button type="button" className={styles.secondaryButton}>
        <BulbIcon size={16} />
        {compact
          ? `Hint · ${problem.hintsUsed}/${problem.hintsAllowed}`
          : `Hint · ${problem.hintsUsed} of ${problem.hintsAllowed} used`}
      </button>
      <button type="button" className={styles.secondaryButton}>
        {compact ? "Next step" : "Show next step"}
      </button>
      <button type="button" className={styles.ghostButton}>
        Skip
      </button>
    </div>
  </section>
);
