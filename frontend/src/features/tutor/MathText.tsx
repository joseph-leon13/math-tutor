// Renders LaTeX with KaTeX. The backend speaks LaTeX; malformed input degrades to the raw
// source instead of throwing (throwOnError: false), and trust is off so \href/\url etc. are inert.
import katex from "katex";
import { useMemo } from "react";

import "katex/dist/katex.min.css";

interface MathProps {
  tex: string;
  display?: boolean;
}

export const Math = ({ tex, display = false }: MathProps) => {
  const html = useMemo(
    () => katex.renderToString(tex, { displayMode: display, throwOnError: false, trust: false }),
    [tex, display],
  );

  return <span dangerouslySetInnerHTML={{ __html: html }} />;
};

export type RichSegment = { kind: "text"; value: string } | { kind: "math"; value: string };

/** Mixed prose + inline math, e.g. tutor step feedback. */
export const RichText = ({ segments }: { segments: RichSegment[] }) => (
  <>
    {segments.map((segment, index) =>
      segment.kind === "math" ? (
        <Math key={index} tex={segment.value} />
      ) : (
        <span key={index}>{segment.value}</span>
      ),
    )}
  </>
);
