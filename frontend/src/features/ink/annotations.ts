import { useState } from "react";
import type { Stroke } from "../notebook/model/types.ts";
import type { Step } from "../study/api.ts";

export type Mark = { line: Stroke[]; verdict: Step["verdict"] };
export type Annotations = Record<string, Step["verdict"]>;

// Coordinates change only on translation. Every other edit replaces an ID.
export function lineKey(line: Stroke[]) {
  return JSON.stringify(line.map((s) => [s.id, s.points[0]?.x, s.points[0]?.y]));
}

export function useAnnotations(id = "scratch") {
  const key = "ink-checks-" + id;
  const [marks, setMarks] = useState<Annotations>(() => {
    try {
      const stored = JSON.parse(localStorage.getItem(key) ?? "{}");
      return Object.fromEntries(
        Object.entries(stored).filter(([, v]) =>
          ["correct", "incorrect", "inconclusive", "unparseable"].includes(String(v)),
        ),
      ) as Annotations;
    } catch (error) {
      console.warn("Could not load margin marks", error);
      return {};
    }
  });
  const addMark = ({ line, verdict }: Mark) => {
    const updated = { ...marks, [lineKey(line)]: verdict };
    setMarks(updated);
    try {
      localStorage.setItem(key, JSON.stringify(updated));
    } catch (error) {
      console.warn("Could not persist margin marks", error);
    }
  };
  return { marks, addMark };
}
