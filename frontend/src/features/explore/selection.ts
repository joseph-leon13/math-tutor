export type Passage = {
  selection: string;
  topic: string;
  context: string;
  anchor: Element;
  rect: DOMRect;
  formula: boolean;
};

const excluded = "button,input,textarea,select,canvas,[contenteditable=true],[inert]";
function element(node: Node | null) {
  return node instanceof Element ? node : node?.parentElement;
}
function clean(text: string) {
  return text.replace(/\s+/g, " ").trim();
}
function plain(fragment: ParentNode) {
  fragment
    .querySelectorAll("[data-tex]")
    .forEach((node) => node.replaceWith(" \\(" + node.getAttribute("data-tex") + "\\) "));
  fragment.querySelectorAll(excluded).forEach((node) => node.remove());
  fragment.querySelectorAll("dt,dd,p,li,br,div").forEach((node) => node.after(" "));
  return clean(fragment.textContent ?? "");
}
function contextFor(anchor: Element) {
  const row = anchor.closest("li");
  const block =
    row ?? anchor.closest("dl>div,p,pre,output,td,summary,blockquote,[role=status]") ?? anchor;
  const read = (el: Element) => plain(el.cloneNode(true) as Element);
  const local = read(block);
  const previous = row?.previousElementSibling;
  const scope = anchor.closest("details,article,[data-topic]");
  const intro = scope?.querySelector("[data-lesson-intro]");
  const firstSteps = intro ? Array.from(scope?.querySelectorAll("ol li") ?? []).slice(0, 3) : [];
  const snippets = [
    local,
    previous ? read(previous) : "",
    intro ? read(intro) : "",
    ...firstSteps.map(read),
  ];
  return [...new Set(snippets.filter(Boolean))].join("\n").slice(0, 2500);
}
function passage(anchor: Element, rect: DOMRect, text: string, formula: boolean): Passage | null {
  if (!anchor.closest("main") || anchor.closest(excluded) || !text) return null;
  const scope = anchor.closest("[data-topic],article,section") ?? anchor.closest("main");
  const topic =
    anchor.closest("[data-topic]")?.getAttribute("data-topic") ??
    scope?.querySelector("h1,h2")?.textContent ??
    document.querySelector("main h1")?.textContent ??
    "Notebook Tutor";
  return {
    selection: text,
    anchor,
    rect,
    formula,
    topic: clean(topic).slice(0, 250),
    context: contextFor(anchor),
  };
}
export function formulaPassage(target: Element) {
  const node = target.closest("[data-tex]");
  return node
    ? passage(node, node.getBoundingClientRect(), node.getAttribute("data-tex") ?? "", true)
    : null;
}
export function selectedPassage() {
  const selection = window.getSelection();
  if (!selection?.rangeCount || selection.isCollapsed) return null;
  const range = selection.getRangeAt(0).cloneRange();
  const start = element(range.startContainer),
    end = element(range.endContainer);
  if (
    !start ||
    !end ||
    !start.closest("main") ||
    start.closest("main") !== end.closest("main") ||
    end.closest(excluded)
  )
    return null;
  const first = start.closest("[data-tex]"),
    last = end.closest("[data-tex]");
  if (first && first === last) return formulaPassage(first);
  if (first) range.setStartBefore(first);
  if (last) range.setEndAfter(last);
  return passage(start, range.getBoundingClientRect(), plain(range.cloneContents()), false);
}
