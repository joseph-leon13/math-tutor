# Curriculum & Learning Loop Design

How Notebook Tutor decides **what** to study and **how** a study session runs. Companion to
`docs/handoff/HANDOFF.md` (screens, router) and ADRs 0001–0004.

**Goal:** a self-directed path from undergraduate foundations to reading and re-implementing
frontier ML-theory papers — structured like a PhD program, not a flashcard app or a chatbot.

**In plain terms:** a map of skills where each skill unlocks the ones that depend on it once you
have shown mastery twice. Each skill is learned through a short four-part seminar (state it, derive
it, break it with code, defend it). Deterministic code grades everything it can; the local LLM only
writes questions and explanations and reports which rubric points a free-text answer covers.

## 1. Skill graph (prerequisite DAG)

Each node is one atomic concept:

```yaml
id: calc1.chain_rule
tier: 1
subject: calculus
needs: [calc1.derivative_rules, algebra.function_composition]
concept: concepts/calc1/chain_rule.md   # 5-line definition + intuition + one worked example
problems: [templates/calc1/chain_rule.yaml]   # parametric; answer keys verified by SymPy
checks: differentiate                    # verifier kind
defense: defense/calc1/chain_rule.yaml   # oral-defense questions + rubric points
```

The graph is versioned data in the repo (`curriculum/`), validated in CI: acyclic, every `needs`
resolves, every node has a check kind the verifier supports.

```mermaid
flowchart LR
  subgraph T1[Tier 1 — Foundations]
    ALG[Algebra review] --> C1[Calc 1] --> C2[Calc 2] --> C3[Multivariable:<br/>gradients, Jacobians,<br/>Hessians, Lagrange/KKT]
    LA[Linear algebra:<br/>rank, SVD, conditioning,<br/>quadratic forms]
    PR[Probability] --> ST[Statistics:<br/>MLE/MAP, bias–variance,<br/>intervals]
  end
  subgraph T2[Tier 2 — Graduate bridge]
    OPT[Convex & non-convex<br/>optimization]
    INF[Information theory:<br/>entropy, KL, MI]
    SI[Statistical inference:<br/>concentration, conformal/PPI,<br/>causal]
    SP[Stochastic processes<br/>& martingales]
  end
  subgraph T3[Tier 3 — Frontier]
    GT[Game theory &<br/>mechanism design]
    EBM[Energy-based models,<br/>optimal control / MPC]
    RL[Representation learning<br/>& anti-collapse]
    BAN[Bandits & RL<br/>regret bounds]
  end
  C3 --> OPT
  LA --> OPT
  ST --> SI
  PR --> INF
  PR --> SP
  OPT --> GT
  OPT --> EBM
  INF --> RL
  SP --> BAN
  SI --> BAN
```

**Mastery gate:** a node unlocks its dependents when `mastery ≥ 0.8` in **two separate spaced
sessions**. Mastery is computed by code from graded events (below), never set by the LLM.

**Placement:** the first session is an adaptive diagnostic — a few problems per Tier-1 node,
escalating until misses. Clearly-known nodes are marked mastered so the user starts at their real
frontier, not at the beginning.

**Sources:** structure and coverage follow openly licensed texts — OpenStax *College Algebra*,
*Calculus Vol. 1–3*, *Introductory Statistics*; Hefferon *Linear Algebra*; Beezer *A First Course
in Linear Algebra*; Boyd & Vandenberghe *Convex Optimization* (free PDF) for Tier 2. Concept pages
are short rewrites, not copies.

## 2. The seminar loop (per node)

| Phase | User does | Graded by | Mastery weight |
|---|---|---|---|
| 1. First-principles claim | Reads the concept card; writes a one-sentence claim in their own words | LLM reports which rubric points the claim covers (structured booleans); code scores | low |
| 2. Ink derivation | Works problems / a derivation in the pen notebook | **SymPy verifier** per step (ADR 0003) | **high** |
| 3. Code falsification | Runs a 15–20 line NumPy/SciPy experiment in an in-notebook code cell | **Assertions** shipped with the node (deterministic); the LLM proposes an adversarial edge case and asks for an explanation | medium |
| 4. Oral defense | Answers 2 conceptual questions ("what breaks if convexity is dropped?") | Rubric-point extraction by LLM → code scores; user can override | low–medium |

Hints follow the 3-rung ladder (nudge → relevant rule → worked step); each rung used lowers credit.

## 3. Scheduling

- **FSRS** spaced repetition per node. A failed phase-2 or phase-4 check shortens the interval;
  clean passes lengthen it. Due reviews appear on the home screen.
- **Remediation:** repeated misses traced to a prerequisite (e.g. fraction algebra under the chain
  rule) insert a short review of that node, then return.
- **Mini-qualifying exams** every 4–6 weeks: the scheduler (code) picks 3 nodes not touched
  recently; no hints; pen + code only.

## 4. Seminar tab (PhD layer)

Unlocks as Tier-2 nodes are mastered.

- **Paper deconstruction:** load an arXiv excerpt; the app hides results/proofs and asks for the
  core theorem, its assumptions, and one likely failure mode before revealing the paper's answer.
  The user self-assesses against the revealed answer; LLM feedback is advisory and awards no
  mastery on its own.
- **Toy re-implementation milestone** (monthly): implement the paper's core 30–50-line algorithm in
  a code cell and compare empirical behavior against the paper's claim, checked by assertions.

## 5. Grading boundary (the invariant)

```mermaid
flowchart LR
  ink[Ink / text / code] --> perc[Perception<br/>OCR → LaTeX · LLM → rubric booleans]
  perc --> gate{{Schema-validated<br/>structured data}}
  gate --> det[Deterministic graders<br/>SymPy verifier · code assertions · rubric scorer]
  det --> mast[Mastery + FSRS<br/>code only]
  det --> llm[LLM writes the Socratic message<br/>for a verdict it did not decide]
```

The LLM never decides correctness, mastery, unlocks, or scheduling (ADR 0003, ADR 0004).

## 6. Compute

All inference is local (ADR 0002): the desktop RTX 5070 handles fast per-step work (hints,
Socratic messages, OCR); the DGX Spark handles long-context work (paper deconstruction, exam and
problem generation). No cloud fallback.

## 7. Verifier coverage needed per tier

| Area | Status | Needed |
|---|---|---|
| Algebra, Calc 1–2 | supported | — |
| Multivariable calc | partial | partial derivatives, gradients/Jacobians/Hessians, multiple integrals |
| Linear algebra | **missing** | `\begin{bmatrix}` in the reader; rank, det, inverse, eigen/SVD, RREF checks |
| Probability & statistics | **missing** | probability/expectation checks (`sympy.stats`), numeric answers with stated rounding |
| Differential equations | missing | ODE solution checks (substitute and verify) |
| Trig equations | missing | problem-level `interval` (e.g. `[0, 2\pi)`) so solution sets are finite |
| Rule misuse with equivalent result | out of verifier scope | e.g. `\ln x + \ln 2 = \ln 4 → \ln(x+2) = \ln 4` is equivalence-correct; the tutor layer compares the step against the expected transformation and asks about it |
| Tier 2–3 | via code cells | mostly code-assertion and rubric graded |

## 8. Build order

1. Phase 3 — ink → LaTeX (`/ink`), "Ink read as" bar.
2. Phase 4 — tutor panel + seminar phases 1, 2, 4 for Tier-1 Algebra and Calc 1 nodes.
3. Phase 5 — curriculum DAG + placement + FSRS + mastery map + drill picker.
4. Code cells (Pyodide) + phase 3 of the seminar loop.
5. Verifier extensions: matrices → linear algebra; `sympy.stats` → probability/statistics.
6. Seminar tab + mini-quals.
7. Settings › Compute wired to the router.
