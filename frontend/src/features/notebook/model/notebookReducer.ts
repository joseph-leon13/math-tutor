// Notebook state machine: pages, current page, per-page command history.
import {
  commitCommand,
  createPage,
  redoPage,
  undoPage,
  type PageCommand,
  type PageState,
} from "./history.ts";
import type { Stroke } from "./types.ts";

export interface NotebookState {
  id: string;
  pages: PageState[];
  currentIndex: number;
}

export type NotebookAction =
  | { type: "commit"; command: PageCommand }
  | { type: "undo" }
  | { type: "redo" }
  | { type: "goToPage"; index: number }
  | { type: "newPage"; id: string; createdAt: number }
  | { type: "replace"; state: NotebookState };

export const DEFAULT_NOTEBOOK_ID = "default";

export const createInitialNotebook = (pageId: string, now: number): NotebookState => ({
  id: DEFAULT_NOTEBOOK_ID,
  pages: [createPage(pageId, now)],
  currentIndex: 0,
});

/** Build a notebook from persisted pages (history starts empty after a reload). */
export const restoreNotebook = (
  id: string,
  pages: { id: string; createdAt: number; strokes: Stroke[] }[],
  currentIndex: number,
): NotebookState => ({
  id,
  pages: pages.map((page) => ({ ...page, undoStack: [], redoStack: [] })),
  currentIndex: Math.min(Math.max(currentIndex, 0), Math.max(pages.length - 1, 0)),
});

const updateCurrentPage = (
  state: NotebookState,
  update: (page: PageState) => PageState,
): NotebookState => {
  const current = state.pages[state.currentIndex];
  if (!current) return state;

  const updated = update(current);
  if (updated === current) return state;

  return {
    ...state,
    pages: state.pages.map((page, index) => (index === state.currentIndex ? updated : page)),
  };
};

export const notebookReducer = (state: NotebookState, action: NotebookAction): NotebookState => {
  switch (action.type) {
    case "commit":
      return updateCurrentPage(state, (page) => commitCommand(page, action.command));
    case "undo":
      return updateCurrentPage(state, undoPage);
    case "redo":
      return updateCurrentPage(state, redoPage);
    case "goToPage": {
      const index = Math.min(Math.max(action.index, 0), state.pages.length - 1);

      return index === state.currentIndex ? state : { ...state, currentIndex: index };
    }
    case "newPage":
      return {
        ...state,
        pages: [...state.pages, createPage(action.id, action.createdAt)],
        currentIndex: state.pages.length,
      };
    case "replace":
      return action.state;
  }
};
