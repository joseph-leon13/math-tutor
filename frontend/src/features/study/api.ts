export type Mode = "practice" | "review" | "placement" | "exam";
export type Phase = "claim" | "defense1" | "defense2" | "code";
export type Problem = { kind: string; expression: string; variable: string };
export type Step = {
  is_final: boolean;
  latex: string;
  verdict: "correct" | "incorrect" | "unparseable" | "inconclusive";
  detail: string;
  pending_derivative: boolean;
  counterexample?: {
    point: Record<string, number>;
    expected: number;
    got: number;
    finite_difference: number | null;
  } | null;
};
export type Skill = {
  id: string;
  title: string;
  tier: number;
  subject: string;
  needs: string[];
  mastery: number;
  mastered: boolean;
  unlocked: boolean;
  due_at: string | null;
};
export type Study = {
  skills: Skill[];
  weekly_minutes: number;
  review_ids: string[];
  placement_id: string | null;
  course_placements: Record<string, string | null>;
  statistics_placement_id: string | null;
  exam_ids: string[];
  seminar_unlocked: boolean;
  recent: { id: string; skill_id: string; started_at: string }[];
};
export type Question = { question: string; points: string[] };
export type Cell = { starter: string; tests: string };
export type Session = {
  id: string;
  skill_id: string;
  mode: Mode;
  difficulty: number;
  started_at: string;
  title: string;
  concept: string;
  example: string;
  prompt: string;
  problem: Problem;
  claim: Question;
  defense: Question[];
  code: Cell;
  hints: string[];
  hint_level: number;
  steps: Step[];
  remediation_id: string | null;
  phases: Partial<Record<Phase, number>>;
};
export type Assignment = { skill_id: string; mode: Mode; difficulty: number };
export const assessment = (s: Session) => s.mode === "placement" || s.mode === "exam";
export const percent = (value: number) => Math.round(value * 100) + "%";
export const failure = (error: unknown) =>
  error instanceof Error ? error.message : "Unexpected response";

export async function api<T>(path: string, body?: object, signal?: AbortSignal): Promise<T> {
  const response = await fetch("/api/v1/" + path, {
    method: body ? "POST" : "GET",
    headers: { "Content-Type": "application/json" },
    body: body ? JSON.stringify(body) : undefined,
    signal,
  });
  if (!response.ok) {
    const issue = await response.json().catch(() => null);
    throw new Error(
      issue?.error?.message ?? "Could not reach " + path + " (" + response.status + ")",
    );
  }
  return response.status === 204 ? (undefined as T) : response.json();
}
