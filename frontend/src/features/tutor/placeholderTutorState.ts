// Static tutor content for Phase 1 (matches the handoff screens). Replaced by /api/v1 session
// state in Phase 2; the shapes below are what the cards render, not a backend contract.
import type { RichSegment } from "./MathText.tsx";

export interface ReadingStep {
  id: string;
  title: string;
  status: "done" | "active";
  body: RichSegment[];
}

export const placeholderConcept = {
  title: "Product rule, with a chain inside",
  mastery: 64,
  formula: String.raw`(fg)' = f'g + fg'`,
  explanation:
    "Each factor takes a turn being differentiated while the other holds still. If a factor is itself a composition, its derivative needs the chain rule.",
};

export const placeholderProblem = {
  index: 3,
  total: 6,
  prompt: "Differentiate, then factor your answer as far as it goes:",
  promptShort: "Differentiate, then factor:",
  formula: String.raw`f(x) = x^2 \cdot e^{3x}`,
  hintsUsed: 0,
  hintsAllowed: 3,
};

export const placeholderSteps: ReadingStep[] = [
  {
    id: "step-1",
    title: "Step 1 · Product rule set up",
    status: "done",
    body: [
      { kind: "text", value: "You split it into " },
      { kind: "math", value: String.raw`2x \cdot e^{3x}` },
      { kind: "text", value: " plus " },
      { kind: "math", value: String.raw`x^2 \cdot (e^{3x})'` },
      { kind: "text", value: ". Right structure." },
    ],
  },
  {
    id: "step-2",
    title: "Step 2 · Chain rule on the exponential",
    status: "done",
    body: [{ kind: "text", value: "The 3 came down. Checked symbolically." }],
  },
  {
    id: "step-3",
    title: "Step 3 · Factoring…",
    status: "active",
    body: [{ kind: "text", value: "I'll wait until you lift the pen. What do both terms share?" }],
  },
];
