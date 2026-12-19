import { expect, it } from "vitest";
import { decodeArchive } from "./backup.ts";
const stroke = {
  id: "stroke",
  tool: "pen",
  color: "ink",
  width: 3,
  points: [{ x: 1, y: 2, t: 10, pressure: 0.35 }],
};
const page = { id: "page", createdAt: 1, strokes: [stroke] };
const book = { id: "default", pageIds: [page.id], currentIndex: 0, updatedAt: 1 };
const snapshot = {
  version: 1,
  notebooks: [book],
  pages: [page],
  notes: [["ink-checks-scratch", "{}"]],
};
it("validates saved strokes including pressure", () =>
  expect(decodeArchive(JSON.stringify(snapshot))).toEqual(snapshot));
it.each([
  { version: 2 },
  { pages: [] },
  { notebooks: [book, book] },
  { notebooks: [{ ...book, currentIndex: 1 }] },
  { pages: [{ ...page, strokes: [stroke, stroke] }] },
  { pages: [{ ...page, strokes: [{ ...stroke, points: [] }] }] },
  { notes: [["unrelated", "value"]] },
  { notes: [["seminar-2026-12", "bad json"]] },
])("rejects unsafe or incomplete ink archives", (patch) =>
  expect(() => decodeArchive(JSON.stringify({ ...snapshot, ...patch }))).toThrow(),
);

it("never transfers a pass to another seminar draft", () => {
  const notes = [
    ["seminar-2026-12-code", "print(1)"],
    ["seminar-2026-12-passed", "yes"],
  ];
  expect(decodeArchive(JSON.stringify({ ...snapshot, notes })).notes).toEqual(notes.slice(0, 1));
});
