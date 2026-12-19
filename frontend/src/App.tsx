// App shell: header + tutor panel + notebook. Layout follows orientation (2-in-1 rotation).
import { usePortraitOrientation } from "./features/layout/useMediaQuery.ts";
import { NotebookView } from "./features/notebook/components/NotebookView.tsx";
import { Header } from "./features/shell/Header.tsx";
import { useTheme } from "./features/theme/useTheme.ts";
import { TutorPanel } from "./features/tutor/TutorPanel.tsx";
import styles from "./App.module.css";

export const App = () => {
  const { theme, toggleTheme } = useTheme();
  const isPortrait = usePortraitOrientation();

  return (
    <div className={styles.app} data-layout={isPortrait ? "portrait" : "landscape"}>
      <Header isPortrait={isPortrait} theme={theme} onToggleTheme={toggleTheme} />
      <main className={isPortrait ? styles.bodyPortrait : styles.bodyLandscape}>
        <TutorPanel isPortrait={isPortrait} />
        <NotebookView theme={theme} />
      </main>
    </div>
  );
};
