// App header: logo, breadcrumb, drill timer (placeholder), compute pill, theme toggle, End session.
import { ComputePill } from "../health/ComputePill.tsx";
import { MoonIcon, SunIcon } from "../icons/Icons.tsx";
import type { Theme } from "../theme/useTheme.ts";
import styles from "./Header.module.css";

interface HeaderProps {
  isPortrait: boolean;
  theme: Theme;
  onToggleTheme: () => void;
}

export const Header = ({ isPortrait, theme, onToggleTheme }: HeaderProps) => (
  <header className={styles.header}>
    <div className={styles.brand}>
      <div className={styles.logo} aria-hidden="true">
        ∂
      </div>
      {!isPortrait && <span className={styles.brandName}>Notebook Tutor</span>}
    </div>

    <nav aria-label="Breadcrumb" className={styles.breadcrumb}>
      <span>{isPortrait ? "Calc 1" : "Calculus 1"}</span>
      <span aria-hidden="true">›</span>
      {!isPortrait && (
        <>
          <span>Derivatives</span>
          <span aria-hidden="true">›</span>
        </>
      )}
      <span className={styles.current} aria-current="page">
        Product + chain rule
      </span>
    </nav>

    <div className={styles.timerSlot}>
      <div className={styles.timer} aria-label="Drill timer (placeholder)">
        {!isPortrait && (
          <span className={styles.timerTitle}>Drill block 3 · Calculus instinct</span>
        )}
        <div className={styles.track}>
          <div className={styles.fill} />
        </div>
        <span className={styles.time}>{isPortrait ? "17:24" : "17:24 / 30:00"}</span>
      </div>
    </div>

    <ComputePill />
    <button
      type="button"
      className={styles.iconButton}
      aria-label={theme === "dark" ? "Switch to light theme" : "Switch to dark theme"}
      onClick={onToggleTheme}
    >
      {theme === "dark" ? <SunIcon /> : <MoonIcon />}
    </button>
    <button type="button" className={styles.endButton}>
      {isPortrait ? "End" : "End session"}
    </button>
  </header>
);
