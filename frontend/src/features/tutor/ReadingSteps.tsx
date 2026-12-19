// "Reading your page" step list, rendered from local placeholder state.
import { CheckIcon } from "../icons/Icons.tsx";
import { RichText } from "./MathText.tsx";
import { placeholderSteps } from "./placeholderTutorState.ts";
import styles from "./ReadingSteps.module.css";

export const ReadingSteps = () => (
  <section className={styles.wrapper} aria-label="Reading your page">
    <div className={styles.header}>
      <h2 className={styles.eyebrow}>Reading your page</h2>
      <span className={styles.live}>Live</span>
    </div>
    <ol className={styles.list}>
      {placeholderSteps.map((step) => (
        <li key={step.id} className={styles.step} data-status={step.status}>
          <span className={styles.marker} aria-hidden="true">
            {step.status === "done" ? (
              <CheckIcon size={14} strokeWidth={3} />
            ) : (
              <span className={styles.markerDot} />
            )}
          </span>
          <div className={styles.stepText}>
            <span className={styles.stepTitle}>{step.title}</span>
            <span className={styles.stepBody}>
              <RichText segments={step.body} />
            </span>
          </div>
        </li>
      ))}
    </ol>
  </section>
);
