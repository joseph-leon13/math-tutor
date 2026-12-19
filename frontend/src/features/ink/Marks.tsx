import { useMemo } from "react";
import { strokesBounds } from "../notebook/model/geometry.ts";
import { PAGE_HEIGHT, type Stroke } from "../notebook/model/types.ts";
import { lineKey, type Annotations } from "./annotations.ts";
import { readingGroups } from "./lines.ts";

export function Marks({
  marks,
  strokes,
  whole = false,
}: {
  whole?: boolean;
  marks: Annotations;
  strokes: Stroke[];
}) {
  // Only annotate the exact snapshot that was confirmed. New ink or a move
  // can change the meaning of a line, even if every stroke ID survives.
  const visible = useMemo(() => {
    if (!Object.keys(marks).length) return [];
    return readingGroups(strokes, whole).flatMap((line) => {
      const verdict = marks[lineKey(line)];
      const box = verdict && strokesBounds(line, 8);
      return box ? [{ box, verdict }] : [];
    });
  }, [marks, strokes, whole]);
  return (
    <svg
      width="100%"
      height={PAGE_HEIGHT}
      aria-hidden
      style={{
        pointerEvents: "none",
        position: "absolute",
        left: 0,
        top: "var(--page-offset,0px)",
      }}
    >
      {visible.map(({ box, verdict }, i) => {
        const y = (box.minY + box.maxY) / 2;
        const correct = verdict === "correct";
        return (
          <g key={i} color={correct ? "var(--ok)" : "var(--warn)"}>
            <circle cx={28} cy={y} r={13} fill="currentColor" />
            <text textAnchor="middle" x={28} y={y + 5} fontWeight={700} fill="var(--paper)">
              {correct ? "✓" : verdict === "incorrect" ? "!" : "?"}
            </text>
            {verdict === "incorrect" && (
              <rect
                x={box.minX}
                y={box.minY}
                rx={24}
                width={box.maxX - box.minX}
                height={box.maxY - box.minY}
                stroke="currentColor"
                strokeWidth={2}
                fill="none"
              />
            )}
          </g>
        );
      })}
    </svg>
  );
}
