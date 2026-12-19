// Header pill showing which model backend is serving ("Spark · 42 ms").
import { ChevronDownIcon } from "../icons/Icons.tsx";
import styles from "./ComputePill.module.css";
import { describeHealth } from "./describeHealth.ts";
import { useHealth } from "./useHealth.ts";

export const ComputePill = () => {
  const view = describeHealth(useHealth());

  return (
    <div
      className={styles.pill}
      role="status"
      aria-label={`Compute: ${view.label}${view.detail}`}
      data-tone={view.tone}
    >
      <span className={styles.dot} />
      <span className={styles.label}>{view.label}</span>
      {view.detail && <span className={styles.detail}>{view.detail}</span>}
      <ChevronDownIcon size={14} />
    </div>
  );
};
