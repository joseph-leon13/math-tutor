// Saves changed pages to IndexedDB, immediately after each change (every pen lift commits a
// command), and flushes immediately when the tab is hidden or unloading.
import { useEffect, useRef, useState } from "react";

import type { NotebookState } from "../model/notebookReducer.ts";
import { openNotebookDb, saveNotebookChanges, type StoredNotebookMeta } from "./notebookDb.ts";

type NotebookDb = Awaited<ReturnType<typeof openNotebookDb>>;

export const usePersistence = (state: NotebookState, db: NotebookDb | null) => {
  const [savedState, setSavedState] = useState<NotebookState>();
  const writes = useRef(Promise.resolve());
  const [saveFailed, setSaveFailed] = useState(false);
  const latestStateRef = useRef(state);
  const savedStrokesRef = useRef(new Map<string, unknown>());
  const savedMetaKeyRef = useRef("");
  const flushRef = useRef<() => Promise<void>>(async () => {});

  useEffect(() => {
    latestStateRef.current = state;
    if (!db) return;

    const persist = async () => {
      const current = latestStateRef.current;
      const changedPages = current.pages.filter(
        (page) => savedStrokesRef.current.get(page.id) !== page.strokes,
      );
      const metaKey = JSON.stringify([current.pages.map((page) => page.id), current.currentIndex]);
      if (changedPages.length === 0 && metaKey === savedMetaKeyRef.current) {
        setSavedState(current);
        setSaveFailed(false);
        return;
      }

      const meta: StoredNotebookMeta = {
        id: current.id,
        pageIds: current.pages.map((page) => page.id),
        currentIndex: current.currentIndex,
        updatedAt: Date.now(),
      };
      try {
        await saveNotebookChanges(
          db,
          meta,
          changedPages.map(({ id, createdAt, strokes }) => ({ id, createdAt, strokes })),
        );
        for (const page of changedPages) savedStrokesRef.current.set(page.id, page.strokes);
        savedMetaKeyRef.current = metaKey;
        setSavedState(current);
        setSaveFailed(false);
      } catch (error) {
        console.error("[notebook] failed to save ink to IndexedDB", error);
        setSaveFailed(true);
      }
    };
    // Compare with the last completed transaction, even after a rapid undo or page flip.
    const flush = () => {
      writes.current = writes.current.then(persist);
      return writes.current;
    };
    flushRef.current = flush;

    void flush();
  }, [state, db]);

  useEffect(() => {
    const flushNow = () => void flushRef.current();
    const flushWhenHidden = () => {
      if (document.visibilityState === "hidden") flushNow();
    };
    window.addEventListener("pagehide", flushNow);
    document.addEventListener("visibilitychange", flushWhenHidden);

    return () => {
      window.removeEventListener("pagehide", flushNow);
      document.removeEventListener("visibilitychange", flushWhenHidden);
    };
  }, []);

  return { saveFailed, savedState, retry: () => void flushRef.current() };
};
