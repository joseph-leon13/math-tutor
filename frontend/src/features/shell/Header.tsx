import { useEffect, useState } from "react";
import { ComputePill } from "../health/ComputePill.tsx";
import type { HealthResult } from "../health/healthClient.ts";
import { MoonIcon, SunIcon } from "../icons/Icons.tsx";
import styles from "./Header.module.css";
import type { Theme } from "../theme/useTheme.ts";

function Timer({ start }: { start: number }) {
  const [now, setNow] = useState(() => Date.now());
  useEffect(() => {
    const id = setInterval(() => setNow(Date.now()), 1000);
    return () => clearInterval(id);
  }, []);
  const elapsed = Math.max(0, Math.floor((now - start) / 1000));
  return (
    <div className={styles.timer}>
      <div className={styles.track}>
        <div className={styles.fill} style={{ width: Math.min(100, elapsed / 18) + "%" }} />
      </div>
      <span className={styles.time}>
        {Math.floor(elapsed / 60)}:{String(elapsed % 60).padStart(2, "0")} / 30:00
      </span>
    </div>
  );
}
interface Props {
  health: HealthResult | null;
  theme: Theme;
  onToggleTheme: () => void;
  onOpen: () => void;
  title?: string;
  onEnd?: () => void;
  start?: number;
  children?: React.ReactNode;
}
export function Header({
  health,
  theme,
  onToggleTheme,
  onOpen,
  title,
  onEnd,
  start,
  children,
}: Props) {
  return (
    <header className={styles.header}>
      <div className={styles.brand}>
        <div className={styles.logo}>∂</div>
        <span className={styles.brandName}>Notebook Tutor</span>
      </div>
      {children}
      {title && <span className={styles.current}>{title}</span>}
      <div className={styles.timerSlot}>{start && <Timer start={start} />}</div>
      <ComputePill health={health} onOpen={onOpen} />
      <button className={styles.iconButton} onClick={onToggleTheme} aria-label="Toggle theme">
        {theme === "dark" ? <SunIcon /> : <MoonIcon />}
      </button>
      {onEnd && (
        <button className={styles.endButton} onClick={onEnd}>
          End session
        </button>
      )}
    </header>
  );
}
