export type Visual =
  | "pixels"
  | "dense"
  | "activation"
  | "loss"
  | "secant"
  | "vectors"
  | "bias"
  | "tree"
  | "network"
  | "threshold"
  | "descent"
  | "clusters";
export type Pair = [string, string];
export type Chapter = {
  title: string;
  text: string;
  terms: Pair[];
  steps: Pair[];
  why: Pair;
  check: Pair;
  pages?: string;
  skill?: string;
  visual?: Visual;
  code?: string;
};
export type Guide = { subject: string; intro: string; chapters: Chapter[] };
