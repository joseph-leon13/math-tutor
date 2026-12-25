import { Math as Formula } from "../tutor/MathText";
import css from "./MathProse.module.css";

// Prefer explicit math. For undelimited replies only recognize small arithmetic
// expressions, powers and function calls. Do not try to parse arbitrary prose as TeX.
const leaf = String.raw`(?:\d+(?:\.\d+)?|[a-zA-Z])`;
const group = String.raw`\(\s*-?${leaf}(?:\s*[-+×*/−]\s*${leaf})*\s*\)`;
const call = String.raw`[a-zA-Z]'{0,2}(?:${group}|\([a-zA-Z]${group}\))`;
const atom = String.raw`(?:${call}|${group}|${leaf})(?:\^-?\d+|²|³)?`;
const bare = new RegExp(
  String.raw`(?<![\w\\])${atom}(?:[ \t]*[=+−×*/^-][ \t]*-?${atom})*(?!\w)`,
  "gu",
);
const delimited =
  /(\\\[[\s\S]*?\\\]|\\\([\s\S]*?\\\)|\$\$[\s\S]*?\$\$|\$(?!\s)[^$\n]+?(?<!\s)\$(?!\d))/g;

type Part = { kind: "text" | "inline" | "display"; value: string };
export function parseMath(text: string) {
  const parts: Part[] = [];
  const add = (kind: Part["kind"], value: string) => {
    if (value) parts.push({ kind, value });
  };
  for (const [i, segment] of text.split(delimited).entries()) {
    if (i % 2) {
      const display = segment.startsWith("\\[") || segment.startsWith("$$");
      const cut = !display && segment.startsWith("$") ? 1 : 2;
      add(display ? "display" : "inline", segment.slice(cut, -cut).trim());
      continue;
    }
    let offset = 0;
    for (const match of segment.matchAll(bare)) {
      const token = match[0];
      if (!/[=+×*/^²³−()]|^-?\d+\s*-\s*\d+/.test(token)) continue;
      if (token.startsWith("(") && token.endsWith(")") && !/[=+×*/^²³−]/.test(token)) continue;
      add("text", segment.slice(offset, match.index));
      const tex = token
        .replace(/[×*] */g, "\\times ")
        .replaceAll("−", "-")
        .replaceAll("²", "^2")
        .replaceAll("³", "^3")
        .replace(/\^(-?\d+)/g, "^{$1}");
      add(segment.trim() === token && token.includes("=") ? "display" : "inline", tex);
      offset = match.index + token.length;
    }
    add("text", segment.slice(offset));
  }
  return parts;
}

export function MathProse({ text }: { text: string }) {
  return (
    <>
      {parseMath(text).map(({ kind, value }, i) =>
        kind === "text" ? value : <Formula key={i} tex={value} display={kind === "display"} />,
      )}
    </>
  );
}

export function Explanation({ text }: { text: string }) {
  const blocks = text.trim().split(/(\\\[[\s\S]*?\\\]|\$\$[\s\S]*?\$\$)/g);
  return (
    <div className={css.explanation}>
      {blocks.flatMap((block, i) => {
        if (i % 2)
          return [
            <div key={i} className={css.equation}>
              <Formula display tex={block.slice(2, -2).trim()} />
            </div>,
          ];
        return block.split(/\n+/).map((raw, j) => {
          const line = raw.trim().replace(/^\*\*(.+)\*\*$/, "$1");
          if (!line) return null;
          const heading = line.match(/^(?:Step\s+)?(\d{1,2})[.):]\s+(.+)$/i);
          const key = i + "-" + j;
          if (heading)
            return (
              <div className={css.heading} key={key}>
                <span>{heading[1]}</span>
                <strong>
                  <MathProse text={heading[2]!} />
                </strong>
              </div>
            );
          const single = parseMath(line);
          if (single.length === 1 && single[0]?.kind !== "text")
            return (
              <div key={key} className={css.equation}>
                <Formula display tex={single[0]!.value} />
              </div>
            );
          return (
            <p key={key}>
              <MathProse text={line} />
            </p>
          );
        });
      })}
    </div>
  );
}
