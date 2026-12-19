// Header pill showing which model backend is serving ("Spark · 42 ms").
import { ChevronDownIcon } from "../icons/Icons.tsx";
import styles from "./ComputePill.module.css";
import { describeHealth } from "./describeHealth.ts";
import type { HealthResult } from "./healthClient.ts";

export const ComputePill = ({
  health,
  onOpen,
}: {
  health: HealthResult | null;
  onOpen: () => void;
}) => {
  const view = describeHealth(health);

  return (
    <button
      type="button"
      onClick={onOpen}
      className={styles.pill}
      aria-haspopup="dialog"
      aria-label={`Compute: ${view.label}${view.detail}`}
      data-tone={view.tone}
    >
      <span className={styles.dot} />
      <span className={styles.label}>{view.label}</span>
      {view.detail && <span className={styles.detail}>{view.detail}</span>}
      <ChevronDownIcon size={14} />
    </button>
  );
};
