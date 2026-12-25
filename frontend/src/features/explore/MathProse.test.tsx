import { expect, it } from "vitest";
import { renderToStaticMarkup } from "react-dom/server";
import { Explanation, parseMath } from "./MathProse";

it("recognizes a plain-text composition answer without swallowing prose", () => {
  const text = "Use g(x) = x + 1 and f(u) = u^2. Then f(g(2)) = f(3) = 3^2 = 9. Multiply 3 * 3.";
  expect(
    parseMath(text)
      .filter((p) => p.kind !== "text")
      .map((p) => p.value),
  ).toEqual(["g(x) = x + 1", "f(u) = u^{2}", "f(g(2)) = f(3) = 3^{2} = 9", "3 \\times 3"]);
});
it("typesets each line and keeps explicit math intact", () => {
  const text =
    "1. Substitute $x$ into \\(g(x)\\)\n\\[g(2)=2+1\\]\n2. Square the result\n$$3^2=3\\times 3=9$$";
  const markup = renderToStaticMarkup(<Explanation text={text} />);
  expect(markup.match(/class="katex-display"/g)).toHaveLength(2);
  expect(markup.match(/data-tex=/g)).toHaveLength(4);
  expect(markup).not.toContain("katex-error");
  expect(markup).not.toContain("$$");
});
it("leaves regular prose, decimals and HTML safe", () => {
  const markup = renderToStaticMarkup(
    <Explanation text={"Try 1.25 in the step-by-step example. <img src=x>"} />,
  );
  expect(markup).not.toContain("<img");
  expect(markup).toContain("1.25 in the step-by-step example");
});
