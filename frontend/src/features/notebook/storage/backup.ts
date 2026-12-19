import { createId } from "../../../lib/createId.ts";
import { openNotebookDb, type StoredPage, type StoredNotebookMeta } from "./notebookDb.ts";
import type { Stroke, StrokePoint } from "../model/types.ts";

type Archive = {
  version: 1;
  notebooks: StoredNotebookMeta[];
  pages: StoredPage[];
  notes: [string, string][];
};
const id = (value: unknown) => typeof value === "string" && /^[a-zA-Z0-9_.-]{1,120}$/.test(value);
const note = (key: string) =>
  /^(?:ink-checks-[\w.-]+|cell-[a-f0-9-]{36}|[a-f0-9-]{36}-(claim|defense[12])|seminar-\d{4}-\d{2}(-(custom|code|passed|tests|paper-code))?)$/.test(
    key,
  );
function validNote(key: string, value: string) {
  if (!note(key) || typeof value !== "string") return false;
  if (key.startsWith("ink-checks-")) {
    const marks = JSON.parse(value);
    return (
      marks &&
      typeof marks === "object" &&
      !Array.isArray(marks) &&
      Object.values(marks).every((v) =>
        ["correct", "incorrect", "unparseable", "inconclusive"].includes(String(v)),
      )
    );
  }
  if (/^seminar-\d{4}-\d{2}$/.test(key)) {
    const fields = JSON.parse(value);
    return (
      Array.isArray(fields) && fields.length === 6 && fields.every((v) => typeof v === "string")
    );
  }
  return true;
}
function validPoint(p: StrokePoint) {
  return [p.x, p.y, p.pressure, p.t].every(Number.isFinite) && p.pressure >= 0 && p.pressure <= 1;
}
function validStroke(s: Stroke) {
  return (
    id(s.id) &&
    ["pen", "highlighter"].includes(s.tool) &&
    ["text", "ink", "warn"].includes(s.color) &&
    Number.isFinite(s.width) &&
    s.width > 0 &&
    s.width <= 100 &&
    Array.isArray(s.points) &&
    s.points.length > 0 &&
    s.points.every(validPoint)
  );
}
export function decodeArchive(json: string): Archive {
  const a = JSON.parse(json) as Archive;
  const invalid = () => {
    throw Error("Invalid or incomplete notebook backup.");
  };
  if (
    a?.version !== 1 ||
    !Array.isArray(a.pages) ||
    !Array.isArray(a.notebooks) ||
    !Array.isArray(a.notes)
  )
    invalid();
  const pages = new Set<string>();
  const books = new Set<string>();
  for (const p of a.pages) {
    if (
      !id(p.id) ||
      pages.has(p.id) ||
      !Number.isFinite(p.createdAt) ||
      !Array.isArray(p.strokes) ||
      !p.strokes.every(validStroke) ||
      new Set(p.strokes.map((s) => s.id)).size !== p.strokes.length
    )
      invalid();
    pages.add(p.id);
  }
  for (const book of a.notebooks) {
    if (
      !id(book.id) ||
      books.has(book.id) ||
      !Number.isFinite(book.updatedAt) ||
      !Array.isArray(book.pageIds) ||
      !book.pageIds.every((key) => pages.delete(key)) ||
      !Number.isInteger(book.currentIndex) ||
      book.currentIndex < 0 ||
      book.currentIndex >= book.pageIds.length
    )
      invalid();
    books.add(book.id);
  }
  if (
    pages.size ||
    !a.notes.every((pair) => Array.isArray(pair) && pair.length === 2 && validNote(...pair))
  )
    invalid();
  // A pass belongs to the exact code and tests. Local drafts win on restore,
  // so importing a flag could certify a different experiment.
  a.notes = a.notes.filter(([key]) => !key.endsWith("-passed"));
  return a;
}
export async function exportInk() {
  const db = await openNotebookDb();
  try {
    const tx = db.transaction(["notebooks", "pages"]);
    const [notebooks, pages] = await Promise.all([
      tx.objectStore("notebooks").getAll(),
      tx.objectStore("pages").getAll(),
    ]);
    const notes = Object.keys(localStorage)
      .filter((key) => note(key) && !key.endsWith("-passed"))
      .map((key) => [key, localStorage.getItem(key)]);
    const json = JSON.stringify({ version: 1, notebooks, pages, notes });
    decodeArchive(json);
    return json;
  } finally {
    db.close();
  }
}

export async function restoreInk(json: string) {
  if (!navigator.locks) throw Error("Use localhost or HTTPS to restore your notebook safely.");
  const archive = decodeArchive(json);
  return navigator.locks.request("notebook-tutor-restore", { ifAvailable: true }, async (lock) => {
    if (!lock) throw Error("Close other notebook editors before restoring.");
    const db = await openNotebookDb();
    let added = 0;
    try {
      const tx = db.transaction(["notebooks", "pages"], "readwrite");
      const books = tx.objectStore("notebooks"),
        pages = tx.objectStore("pages");
      const byId = new Map(archive.pages.map((p) => [p.id, p]));
      const writes: Promise<unknown>[] = [];
      for (const book of archive.notebooks) {
        const current = await books.get(book.id);
        const destination = current ?? { ...book, pageIds: [] as string[] };
        const known = new Set(
          (await Promise.all(destination.pageIds.map((key) => pages.get(key)))).map((page) =>
            JSON.stringify(page?.strokes),
          ),
        );
        for (const key of book.pageIds) {
          const page = byId.get(key)!;
          if (current && known.has(JSON.stringify(page.strokes))) continue;
          const copy = { ...page, id: createId() };
          destination.pageIds.push(copy.id);
          writes.push(pages.add(copy));
          added++;
        }
        writes.push(books.put(destination));
      }
      await Promise.all([...writes, tx.done]);
    } finally {
      db.close();
    }
    try {
      for (const [key, value] of archive.notes)
        if (localStorage.getItem(key) === null) localStorage.setItem(key, value);
    } catch {
      throw Error("Ink restored. Some notes could not be saved. Free space and retry.");
    }
    return added;
  });
}
