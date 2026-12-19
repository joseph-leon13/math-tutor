// Subscribes to a CSS media query (used for portrait/landscape layout switching).
import { useSyncExternalStore } from "react";

export const useMediaQuery = (query: string): boolean =>
  useSyncExternalStore(
    (onChange) => {
      const list = window.matchMedia(query);
      list.addEventListener("change", onChange);

      return () => list.removeEventListener("change", onChange);
    },
    () => window.matchMedia(query).matches,
  );

export const usePortraitOrientation = (): boolean => useMediaQuery("(orientation: portrait)");
