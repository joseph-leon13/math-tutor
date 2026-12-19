// Tutor column (landscape) / collapsible top drawer (portrait). Static content for Phase 1.
import { useState } from "react";

import { ChevronDownIcon, ChevronUpIcon } from "../icons/Icons.tsx";
import { AskBar } from "./AskBar.tsx";
import { ConceptCard } from "./ConceptCard.tsx";
import { ProblemCard } from "./ProblemCard.tsx";
import { ReadingSteps } from "./ReadingSteps.tsx";
import styles from "./TutorPanel.module.css";

type TutorMode = "Guide" | "Quiz" | "Explain";
const MODES: TutorMode[] = ["Guide", "Quiz", "Explain"];

export const TutorPanel = ({ isPortrait }: { isPortrait: boolean }) => {
  const [mode, setMode] = useState<TutorMode>("Guide");
  const [isDrawerOpen, setIsDrawerOpen] = useState(true);
  const isBodyVisible = !isPortrait || isDrawerOpen;

  const header = (
    <div className={styles.header}>
      <div className={styles.identity}>
        <div className={styles.avatar} aria-hidden="true">
          T
        </div>
        <div className={styles.identityText}>
          <span className={styles.name}>Tutor</span>
          <span className={styles.tagline}>Socratic · no spoilers</span>
        </div>
      </div>
      <div className={styles.headerControls}>
        <div role="group" aria-label="Tutor mode" className={styles.segmented}>
          {MODES.map((entry) => (
            <button
              key={entry}
              type="button"
              className={styles.segment}
              aria-pressed={mode === entry}
              onClick={() => setMode(entry)}
            >
              {entry}
            </button>
          ))}
        </div>
        {isPortrait && (
          <button
            type="button"
            className={styles.collapseButton}
            aria-expanded={isDrawerOpen}
            aria-controls="tutor-body"
            aria-label={isDrawerOpen ? "Collapse tutor" : "Expand tutor"}
            onClick={() => setIsDrawerOpen((open) => !open)}
          >
            {isDrawerOpen ? <ChevronUpIcon /> : <ChevronDownIcon />}
          </button>
        )}
      </div>
    </div>
  );

  if (isPortrait) {
    return (
      <section aria-label="Tutor" className={styles.drawer}>
        {header}
        {isBodyVisible && (
          <div id="tutor-body" className={styles.drawerBody}>
            <div className={styles.drawerCards}>
              <ProblemCard compact />
              <ConceptCard />
            </div>
            <ReadingSteps />
            <AskBar />
          </div>
        )}
        <button
          type="button"
          className={styles.handle}
          aria-label={isDrawerOpen ? "Collapse tutor" : "Expand tutor"}
          onClick={() => setIsDrawerOpen((open) => !open)}
        >
          <span className={styles.handleBar} />
        </button>
      </section>
    );
  }

  return (
    <section aria-label="Tutor" className={styles.panel}>
      {header}
      <div className={styles.panelBody}>
        <ConceptCard />
        <ProblemCard compact={false} />
        <ReadingSteps />
      </div>
      <AskBar />
    </section>
  );
};
