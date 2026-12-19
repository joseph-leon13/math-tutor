import "fake-indexeddb/auto";

import { describe, expect, it } from "vitest";

import { makeStroke } from "../model/strokeFixtures.ts";
import { loadNotebook, openNotebookDb, saveNotebookChanges } from "./notebookDb.ts";

describe("notebookDb", () => {
  it("returns null before anything is saved", async () => {
    const db = await openNotebookDb();
    expect(await loadNotebook(db, "empty")).toBeNull();
    db.close();
  });

  it("round-trips pages and the current page index", async () => {
    const db = await openNotebookDb();
    const pages = [
      {
        id: "p1",
        createdAt: 1,
        strokes: [
          makeStroke("a", [
            [1, 2],
            [3, 4],
          ]),
        ],
      },
      { id: "p2", createdAt: 2, strokes: [] },
    ];
    await saveNotebookChanges(
      db,
      { id: "nb", pageIds: ["p1", "p2"], currentIndex: 1, updatedAt: 5 },
      pages,
    );

    const loaded = await loadNotebook(db, "nb");
    expect(loaded?.currentIndex).toBe(1);
    expect(loaded?.pages).toEqual(pages);
    db.close();
  });

  it("skips pages whose record is missing instead of failing", async () => {
    const db = await openNotebookDb();
    await saveNotebookChanges(
      db,
      { id: "partial", pageIds: ["p1", "ghost"], currentIndex: 0, updatedAt: 1 },
      [{ id: "p1", createdAt: 1, strokes: [] }],
    );

    const loaded = await loadNotebook(db, "partial");
    expect(loaded?.pages.map((page) => page.id)).toEqual(["p1"]);
    db.close();
  });
});
