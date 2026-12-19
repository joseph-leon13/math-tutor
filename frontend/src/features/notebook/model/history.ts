// Undo/redo command stack for one page. Pure: every function returns new state.
import { translateStroke } from "./strokeOps.ts";
import type { Stroke } from "./types.ts";

export type PageCommand =
  | { type: "add"; stroke: Stroke }
  | { type: "remove"; removed: { stroke: Stroke; index: number }[] }
  | { type: "move"; ids: string[]; dx: number; dy: number };

export interface PageState {
  id: string;
  createdAt: number;
  strokes: Stroke[];
  undoStack: PageCommand[];
  redoStack: PageCommand[];
}

export const MAX_UNDO_DEPTH = 200;

const applyCommand = (strokes: Stroke[], command: PageCommand): Stroke[] => {
  switch (command.type) {
    case "add":
      return [...strokes, command.stroke];
    case "remove": {
      const removedIds = new Set(command.removed.map((entry) => entry.stroke.id));

      return strokes.filter((stroke) => !removedIds.has(stroke.id));
    }
    case "move": {
      const movedIds = new Set(command.ids);

      return strokes.map((stroke) =>
        movedIds.has(stroke.id) ? translateStroke(stroke, command.dx, command.dy) : stroke,
      );
    }
  }
};

const revertCommand = (strokes: Stroke[], command: PageCommand): Stroke[] => {
  switch (command.type) {
    case "add":
      return strokes.filter((stroke) => stroke.id !== command.stroke.id);
    case "remove": {
      // Re-insert in ascending original index so every stroke lands back where it was.
      const restored = [...strokes];
      const ascending = [...command.removed].sort((a, b) => a.index - b.index);
      for (const entry of ascending) restored.splice(entry.index, 0, entry.stroke);

      return restored;
    }
    case "move":
      return applyCommand(strokes, {
        type: "move",
        ids: command.ids,
        dx: -command.dx,
        dy: -command.dy,
      });
  }
};

export const createPage = (id: string, createdAt: number): PageState => ({
  id,
  createdAt,
  strokes: [],
  undoStack: [],
  redoStack: [],
});

/** Apply a new user command: pushes onto undo and clears redo. */
export const commitCommand = (page: PageState, command: PageCommand): PageState => ({
  ...page,
  strokes: applyCommand(page.strokes, command),
  undoStack: [...page.undoStack, command].slice(-MAX_UNDO_DEPTH),
  redoStack: [],
});

export const undoPage = (page: PageState): PageState => {
  const command = page.undoStack[page.undoStack.length - 1];
  if (!command) return page;

  return {
    ...page,
    strokes: revertCommand(page.strokes, command),
    undoStack: page.undoStack.slice(0, -1),
    redoStack: [...page.redoStack, command],
  };
};

export const redoPage = (page: PageState): PageState => {
  const command = page.redoStack[page.redoStack.length - 1];
  if (!command) return page;

  return {
    ...page,
    strokes: applyCommand(page.strokes, command),
    undoStack: [...page.undoStack, command],
    redoStack: page.redoStack.slice(0, -1),
  };
};
