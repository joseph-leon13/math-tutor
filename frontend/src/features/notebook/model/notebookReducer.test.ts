import { describe, expect, it } from "vitest";

import { makeStroke } from "./strokeFixtures.ts";
import { createInitialNotebook, notebookReducer, restoreNotebook } from "./notebookReducer.ts";

describe("notebookReducer", () => {
  it("keeps history per page", () => {
    let state = createInitialNotebook("p1", 0);
    state = notebookReducer(state, {
      type: "commit",
      command: { type: "add", stroke: makeStroke("a", [[0, 0]]) },
    });
    state = notebookReducer(state, { type: "newPage", id: "p2", createdAt: 1 });
    expect(state.currentIndex).toBe(1);

    // Undo on the new page must not touch page 1's stroke.
    const afterUndo = notebookReducer(state, { type: "undo" });
    expect(afterUndo).toBe(state);
    expect(state.pages[0]?.strokes).toHaveLength(1);

    state = notebookReducer(state, { type: "goToPage", index: 0 });
    state = notebookReducer(state, { type: "undo" });
    expect(state.pages[0]?.strokes).toHaveLength(0);
    state = notebookReducer(state, { type: "redo" });
    expect(state.pages[0]?.strokes).toHaveLength(1);
  });

  it("clamps page navigation", () => {
    const state = createInitialNotebook("p1", 0);
    expect(notebookReducer(state, { type: "goToPage", index: 9 })).toBe(state);
    expect(notebookReducer(state, { type: "goToPage", index: -3 })).toBe(state);
  });

  it("restores persisted pages with clamped index and empty history", () => {
    const state = restoreNotebook(
      "default",
      [{ id: "p1", createdAt: 0, strokes: [makeStroke("a", [[0, 0]])] }],
      7,
    );
    expect(state.currentIndex).toBe(0);
    expect(state.pages[0]?.undoStack).toEqual([]);
  });
});
