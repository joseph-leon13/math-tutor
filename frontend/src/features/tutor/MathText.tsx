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

  return <span data-tex={tex} dangerouslySetInnerHTML={{ __html: html }} />;
};
