// Ask input at the bottom of the tutor panel (no-op until the Phase 2 /ask endpoint).
import { useState, type FormEvent } from "react";

import { ArrowRightIcon, MicIcon } from "../icons/Icons.tsx";
import styles from "./AskBar.module.css";

export const AskBar = () => {
  const [question, setQuestion] = useState("");

  const handleSubmit = (event: FormEvent) => {
    event.preventDefault();
    console.info("[tutor] ask not wired yet (Phase 2):", question);
    setQuestion("");
  };

  return (
    <form className={styles.form} onSubmit={handleSubmit}>
      <label htmlFor="ask-input" className="visuallyHidden">
        Ask the tutor
      </label>
      <input
        id="ask-input"
        type="text"
        className={styles.input}
        placeholder="Ask, or lasso ink on the page and tap Ask"
        value={question}
        onChange={(event) => setQuestion(event.target.value)}
      />
      <button type="button" className={styles.micButton} aria-label="Speak to the tutor">
        <MicIcon size={18} />
      </button>
      <button type="submit" className={styles.sendButton} aria-label="Send">
        <ArrowRightIcon size={18} />
      </button>
    </form>
  );
};
