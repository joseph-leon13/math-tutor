import type { Problem, Step } from "../study/api.ts";
export const scratchProblem = {
  kind: "differentiate",
  expression: String.raw`x^2 \cdot e^{3x}`,
  variable: "x",
};
import { exportStrokesPng } from "../notebook/render/exportCrop.ts";
import type { Stroke } from "../notebook/model/types.ts";

async function post(
  path: "ink" | "ink/alternatives" | "check",
  body: object,
  signal: AbortSignal,
  problem: Problem = scratchProblem,
) {
  const response = await fetch("/api/v1/" + path, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ problem, ...body }),
    signal,
  });
  if (!response.ok) throw new Error(path + " failed (" + response.status + ")");
  return response.json();
}

export async function readLine(
  line: Stroke[],
  signal: AbortSignal,
  problem?: Problem,
  alternate = false,
) {
  const png = await exportStrokesPng(line);
  if (!png) throw new Error("Empty crop");
  const image = await new Promise<string>((resolve, reject) => {
    const reader = new FileReader();
    reader.onload = () => resolve(String(reader.result).split(",")[1] ?? "");
    reader.onerror = () => reject(reader.error);
    reader.readAsDataURL(png);
  });
  signal.throwIfAborted();
  const {
    normalized_latex: latex,
    flags,
    backend_id: host,
    needs_confirmation: risk,
    confidence,
  } = await post(alternate ? "ink/alternatives" : "ink", { image_base64: image }, signal, problem);
  if (
    typeof latex !== "string" ||
    !latex.trim() ||
    !Array.isArray(flags) ||
    typeof host !== "string" ||
    typeof risk !== "boolean" ||
    !(confidence === null || (typeof confidence === "number" && confidence >= 0 && confidence <= 1))
  )
    throw new Error("Invalid OCR response");
  return {
    latex: latex as string,
    flags: flags as string[],
    host,
    confidence: confidence as number | null,
  };
}

export async function checkConfirmed(latex: string, signal: AbortSignal) {
  if (!latex.trim() || latex.length > 500) throw new Error("Invalid step length");
  const response = await post("check", { steps_latex: [latex] }, signal);
  const step = response?.steps?.[0];
  if (
    !["correct", "incorrect", "inconclusive", "unparseable"].includes(step?.verdict) ||
    typeof step.detail !== "string"
  )
    throw new Error("Invalid check response");
  return step as Step;
}
export function describeStep(step: Step) {
  return (
    step.verdict.charAt(0).toUpperCase() +
    step.verdict.slice(1) +
    (step.detail ? " · " + step.detail : "")
  );
}
