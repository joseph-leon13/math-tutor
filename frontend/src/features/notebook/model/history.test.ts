import { describe, expect, it } from "vitest";

import { makeStroke } from "./strokeFixtures.ts";
import { MAX_UNDO_DEPTH, commitCommand, createPage, redoPage, undoPage } from "./history.ts";

const emptyPage = () => createPage("p1", 0);

describe("page history", () => {
  it("undoes and redoes an add", () => {
    const stroke = makeStroke("a", [
      [0, 0],
      [1, 1],
    ]);
    const added = commitCommand(emptyPage(), { type: "add", stroke });
    expect(added.strokes).toEqual([stroke]);

    const undone = undoPage(added);
    expect(undone.strokes).toEqual([]);
    expect(redoPage(undone).strokes).toEqual([stroke]);
  });

  it("restores erased strokes at their original positions", () => {
    const [a, b, c] = [
      makeStroke("a", [[0, 0]]),
      makeStroke("b", [[1, 1]]),
      makeStroke("c", [[2, 2]]),
    ] as const;
    let page = emptyPage();
    for (const stroke of [a, b, c]) page = commitCommand(page, { type: "add", stroke });

    page = commitCommand(page, {
      type: "remove",
      removed: [
        { stroke: a, index: 0 },
        { stroke: c, index: 2 },
      ],
    });
    expect(page.strokes.map((s) => s.id)).toEqual(["b"]);

    expect(undoPage(page).strokes.map((s) => s.id)).toEqual(["a", "b", "c"]);
  });

  it("moves and reverts moved strokes", () => {
    const stroke = makeStroke("a", [[5, 5]]);
    let page = commitCommand(emptyPage(), { type: "add", stroke });
    page = commitCommand(page, { type: "move", ids: ["a"], dx: 10, dy: 20 });
    expect(page.strokes[0]?.points[0]).toMatchObject({ x: 15, y: 25 });

    const undone = undoPage(page);
    expect(undone.strokes[0]?.points[0]?.x).toBeCloseTo(5);
    expect(undone.strokes[0]?.points[0]?.y).toBeCloseTo(5);
  });

  it("clears redo when a new command is committed", () => {
    const first = makeStroke("a", [[0, 0]]);
    const second = makeStroke("b", [[1, 1]]);
    let page = commitCommand(emptyPage(), { type: "add", stroke: first });
    page = undoPage(page);
    expect(page.redoStack).toHaveLength(1);

    page = commitCommand(page, { type: "add", stroke: second });
    expect(page.redoStack).toHaveLength(0);
  });

  it("is a no-op to undo or redo with empty stacks", () => {
    const page = emptyPage();
    expect(undoPage(page)).toBe(page);
    expect(redoPage(page)).toBe(page);
  });

  it("caps undo depth", () => {
    let page = emptyPage();
    for (let i = 0; i < MAX_UNDO_DEPTH + 5; i++) {
      page = commitCommand(page, { type: "add", stroke: makeStroke(`s${i}`, [[i, i]]) });
    }
    expect(page.undoStack).toHaveLength(MAX_UNDO_DEPTH);
  });
});
