// Notebook state + persistence wiring: loads the last notebook from IndexedDB on start, exposes
// page actions, and keeps saving in the background.
import { useCallback, useEffect, useReducer, useState } from "react";

import { createId } from "../../../lib/createId.ts";
import type { PageCommand } from "../model/history.ts";
import {
  DEFAULT_NOTEBOOK_ID,
  createInitialNotebook,
  notebookReducer,
  restoreNotebook,
} from "../model/notebookReducer.ts";
import { loadNotebook, openNotebookDb } from "../storage/notebookDb.ts";
import { usePersistence } from "../storage/usePersistence.ts";

type NotebookDb = Awaited<ReturnType<typeof openNotebookDb>>;

export const useNotebook = () => {
  const [state, dispatch] = useReducer(notebookReducer, undefined, () =>
    createInitialNotebook(createId(), Date.now()),
  );
  const [isLoaded, setIsLoaded] = useState(false);
  const [db, setDb] = useState<NotebookDb | null>(null);
  const [storageUnavailable, setStorageUnavailable] = useState(false);
  const { saveFailed } = usePersistence(state, db);

  useEffect(() => {
    let cancelled = false;
    let opened: NotebookDb | null = null;

    const load = async () => {
      try {
        opened = await openNotebookDb();
        const loaded = await loadNotebook(opened, DEFAULT_NOTEBOOK_ID);
        if (cancelled) {
          opened.close();
          return;
        }

        if (loaded) {
          dispatch({
            type: "replace",
            state: restoreNotebook(loaded.id, loaded.pages, loaded.currentIndex),
          });
        }
        setDb(opened);
      } catch (error) {
        console.error("[notebook] IndexedDB unavailable; ink will not be saved", error);
        if (!cancelled) setStorageUnavailable(true);
      } finally {
        if (!cancelled) setIsLoaded(true);
      }
    };
    void load();

    return () => {
      cancelled = true;
      // If the open is still in flight, load() closes the handle itself once it settles.
      opened?.close();
    };
  }, []);

  const commit = useCallback((command: PageCommand) => dispatch({ type: "commit", command }), []);
  const undo = useCallback(() => dispatch({ type: "undo" }), []);
  const redo = useCallback(() => dispatch({ type: "redo" }), []);
  const goToPage = useCallback((index: number) => dispatch({ type: "goToPage", index }), []);
  const newPage = useCallback(
    () => dispatch({ type: "newPage", id: createId(), createdAt: Date.now() }),
    [],
  );

  const currentPage = state.pages[state.currentIndex];

  return {
    isLoaded,
    page: currentPage,
    pageIndex: state.currentIndex,
    pageCount: state.pages.length,
    canUndo: (currentPage?.undoStack.length ?? 0) > 0,
    canRedo: (currentPage?.redoStack.length ?? 0) > 0,
    isInkUnsaved: storageUnavailable || saveFailed,
    commit,
    undo,
    redo,
    goToPage,
    newPage,
  };
};
