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

export const useNotebook = (notebookId: string = DEFAULT_NOTEBOOK_ID) => {
  const [state, dispatch] = useReducer(notebookReducer, undefined, () => ({
    ...createInitialNotebook(createId(), Date.now()),
    id: notebookId,
  }));
  const [isLoaded, setIsLoaded] = useState(false);
  const [db, setDb] = useState<NotebookDb | null>(null);
  const [storageUnavailable, setStorageUnavailable] = useState(false);
  const { saveFailed, savedState, retry } = usePersistence(state, db);

  const [locked, setLocked] = useState(false);
  const [attempt, setAttempt] = useState(0);
  useEffect(() => {
    let cancelled = false;
    let opened: NotebookDb | null = null;

    const load = async () => {
      try {
        opened = await openNotebookDb();
        const loaded = await loadNotebook(opened, notebookId);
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
        setStorageUnavailable(false);
        setDb(opened);
      } catch (error) {
        console.error("[notebook] IndexedDB unavailable; ink will not be saved", error);
        if (!cancelled) setStorageUnavailable(true);
      } finally {
        if (!cancelled) setIsLoaded(true);
      }
    };
    let release!: () => void;
    const closed = new Promise<void>((resolve) => {
      release = resolve;
    });
    if (!navigator.locks) {
      queueMicrotask(() => {
        if (!cancelled) setStorageUnavailable(true);
      });
      return () => {
        cancelled = true;
      };
    }
    queueMicrotask(() => {
      if (cancelled) return;
      void navigator.locks
        .request("notebook-tutor-restore", { mode: "shared" }, () =>
          cancelled
            ? undefined
            : navigator.locks.request(
                "notebook-tutor:" + notebookId,
                { ifAvailable: true },
                async (lock) => {
                  if (cancelled) return;
                  if (!lock) {
                    setLocked(true);
                    return;
                  }
                  setLocked(false);
                  await load();
                  await closed;
                },
              ),
        )
        .catch((error) => {
          console.error("Could not lock notebook", error);
          if (!cancelled) setStorageUnavailable(true);
        });
    });
    return () => {
      cancelled = true;
      release();
      // If the open is still in flight, load() closes the handle itself once it settles.
      opened?.close();
    };
  }, [notebookId, attempt]);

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
    storageUnavailable,
    locked,
    reopen: () => setAttempt((n) => n + 1),
    retry,
    page: currentPage,
    isSaved: state === savedState && !saveFailed,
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
