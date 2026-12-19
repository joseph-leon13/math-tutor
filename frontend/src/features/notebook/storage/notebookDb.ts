// IndexedDB persistence (idb). Invariant: ink is persisted client-side first, so a backend
// failover or page reload never loses strokes. Pages and notebook metadata are written in a
// single transaction so a reload never sees metadata pointing at an unsaved page.
import { openDB, type DBSchema, type IDBPDatabase } from "idb";

import type { Stroke } from "../model/types.ts";

export interface StoredPage {
  id: string;
  createdAt: number;
  strokes: Stroke[];
}

export interface StoredNotebookMeta {
  id: string;
  pageIds: string[];
  currentIndex: number;
  updatedAt: number;
}

interface NotebookDbSchema extends DBSchema {
  notebooks: { key: string; value: StoredNotebookMeta };
  pages: { key: string; value: StoredPage };
}

export interface LoadedNotebook {
  id: string;
  pages: StoredPage[];
  currentIndex: number;
}

const DB_NAME = "notebook-tutor";
const DB_VERSION = 1;

export const openNotebookDb = (): Promise<IDBPDatabase<NotebookDbSchema>> =>
  openDB<NotebookDbSchema>(DB_NAME, DB_VERSION, {
    upgrade: (db) => {
      db.createObjectStore("notebooks", { keyPath: "id" });
      db.createObjectStore("pages", { keyPath: "id" });
    },
  });

/** Returns null when no notebook has been saved yet (first run). */
export const loadNotebook = async (
  db: IDBPDatabase<NotebookDbSchema>,
  notebookId: string,
): Promise<LoadedNotebook | null> => {
  const meta = await db.get("notebooks", notebookId);
  if (!meta) return null;

  const stored = await Promise.all(meta.pageIds.map((pageId) => db.get("pages", pageId)));
  const pages = stored.filter((page): page is StoredPage => page !== undefined);
  if (pages.length === 0) return null;

  return { id: meta.id, pages, currentIndex: meta.currentIndex };
};

export const saveNotebookChanges = async (
  db: IDBPDatabase<NotebookDbSchema>,
  meta: StoredNotebookMeta,
  changedPages: StoredPage[],
): Promise<void> => {
  const tx = db.transaction(["notebooks", "pages"], "readwrite");
  await Promise.all([
    ...changedPages.map((page) => tx.objectStore("pages").put(page)),
    tx.objectStore("notebooks").put(meta),
    tx.done,
  ]);
};
