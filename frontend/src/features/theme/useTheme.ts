// Light/dark theme: data-theme on <html>, default from prefers-color-scheme, persisted choice.
import { useCallback, useState } from "react";

export type Theme = "light" | "dark";

const STORAGE_KEY = "notebook-tutor-theme";

const readCurrentTheme = (): Theme =>
  document.documentElement.getAttribute("data-theme") === "dark" ? "dark" : "light";

export const useTheme = () => {
  // index.html already set data-theme before first paint; start from what it chose.
  const [theme, setTheme] = useState<Theme>(readCurrentTheme);

  const toggleTheme = useCallback(() => {
    const next: Theme = readCurrentTheme() === "dark" ? "light" : "dark";
    // Apply synchronously so canvas children re-reading CSS variables see the new palette.
    document.documentElement.setAttribute("data-theme", next);
    try {
      localStorage.setItem(STORAGE_KEY, next);
    } catch (error) {
      console.warn("[theme] could not persist theme choice", error);
    }
    setTheme(next);
  }, []);

  return { theme, toggleTheme };
};
