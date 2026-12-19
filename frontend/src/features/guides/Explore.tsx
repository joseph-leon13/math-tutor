import { Dense, Pixels, Curves } from "./NetworkFigures";
import { useState } from "react";
import type { Visual } from "./types";
import { initial, sigmoid, trace, confusion } from "./simulations";
import styles from "./Guides.module.css";
import ui from "../study/Study.module.css";
const n = (v: number) => Number(v.toFixed(5));
function Network() {
  const [weights, setWeights] = useState(initial);
  const [stage, setStage] = useState(0);
  const [count, setCount] = useState(0);
  const { w1, w2, b1, b2 } = weights;
  const { p, h, loss, d1, d2, next } = trace(weights, 0.5);
  const reset = (values: typeof weights) => {
    setWeights(values);
    setCount(0);
    setStage(0);
  };
  const back = stage === 3;
  const phases = ["Initialize", "Forward pass", "Loss", "Backpropagation", "Gradient descent"];
  return (
    <>
      <strong>Train one example · Pass {count + 1}</strong>
      <div className={ui.row}>
        <button onClick={() => reset(initial)}>Reset to example</button>
        <button
          onClick={() =>
            reset({ ...initial, w1: Math.random() * 2 - 1, w2: Math.random() * 2 - 1 })
          }
        >
          Restart with random weights
        </button>
      </div>
      <svg
        viewBox="0 0 480 142"
        role="img"
        aria-label="Input, hidden sigmoid and output sigmoid with two weights and biases"
      >
        {[75, 275].map((x) => (
          <g
            key={x}
            transform={
              back ? "translate(" + (x + 130) + " 73) scale(-1 1)" : "translate(" + x + " 73)"
            }
          >
            <path
              d="M0 0H130L120 -6 M130 0L120 6"
              stroke={back ? "var(--warn)" : "var(--accent)"}
              fill="none"
              strokeWidth="2"
            />
          </g>
        ))}
        {["Input", "Hidden", "Output"].map((label, i) => (
          <g key={label} transform={"translate(" + (40 + i * 200) + " 73)"}>
            <circle r="35" fill="var(--surface)" stroke="var(--accent-line)" />
            <text y="-49">{label}</text>
            <text y="5">{i === 0 ? 1 : stage === 0 ? "?" : (i === 1 ? h : p).toFixed(4)}</text>
            {i > 0 && (
              <>
                <text x="-100" y="-12">
                  w{i} = {n(i === 1 ? w1 : w2)}
                </text>
                <text y="60" x={i === 2 ? -18 : 0}>
                  b{i} = {n(i === 1 ? b1 : b2)}
                </text>
              </>
            )}
          </g>
        ))}
      </svg>
      <small>
        {stage + 1} / 5 · {count && stage === 0 ? "Reuse updated weights" : phases[stage]}
      </small>
      <output>
        {stage === 0 &&
          (count
            ? "The parameters from the previous update are now stored."
            : "We set both biases to zero. Restart to draw each weight uniformly between −1 and 1. This range is a teaching choice.")}
        {stage === 1 && (
          <>
            h = σ({n(w1)} × 1 + ({n(b1)})) ≈ {n(h)}
            <br />p = σ({n(w2)} × {n(h)} + ({n(b2)})) ≈ {n(p)}
          </>
        )}
        {stage === 2 && (
          <>
            Target = 1. Half squared error = ½ × ({n(p)} − 1)² ≈ {n(loss)}
          </>
        )}
        {back && (
          <>
            δ₂ = ({n(p)} − 1) × {n(p * (1 - p))} ≈ {n(d2)}
            <br />
            δ₁ = {n(d2)} × {n(w2)} × {n(h * (1 - h))} ≈ {n(d1)}
            <br />
            Weight gradients are δ₁ × 1 ≈ {n(d1)} and δ₂ × h ≈ {n(d2 * h)}. Bias gradients are δ₁
            and δ₂.
          </>
        )}
        {stage === 4 && (
          <>
            Subtract 0.5 times each gradient. Preview the new values before saving.
            <br />
            {Object.entries(next).map(([key, v]) => (
              <span key={key}>
                {key} = {n(weights[key as keyof typeof weights])} − 0.5 × (
                {n(2 * (weights[key as keyof typeof weights] - v))}) ≈ {n(v)}
                <br />
              </span>
            ))}
            Loss on this example goes from {n(loss)} to {n(trace(next, 0.5).loss)}.
          </>
        )}
      </output>
      <div className={ui.row}>
        <button disabled={!stage} onClick={() => setStage(stage - 1)}>
          Back
        </button>
        <button
          className={ui.primary}
          onClick={() => {
            if (stage === 4) {
              setCount(count + 1);
              setWeights(next);
              setStage(0);
            } else setStage(stage + 1);
          }}
        >
          {stage === 4 ? "Apply update →" : phases[stage + 1] + " →"}
        </button>
      </div>
    </>
  );
}
const configs = {
  bias: ["Bias b", -3, 3, 0.25, -1],
  secant: ["Gap h", 0.01, 1, 0.01, 1],
  vectors: ["Angle in degrees", 0, 180, 1, 53],
  descent: ["Learning rate α", 0, 1.25, 0.05, 0.25],
  clusters: ["Last point", 9, 24, 1, 20],
  tree: ["Split at count", 0, 3, 1, 2],
  threshold: ["Flag at or above", 0.1, 0.9, 0.1, 0.5],
} as const;
function Chart({ kind }: { kind: keyof typeof configs }) {
  const [label, min, max, step, start] = configs[kind];
  const [v, set] = useState<number>(start);
  const [w, weight] = useState(0.5);
  const path = (fn: (x: number) => number) =>
    Array.from({ length: 161 }, (_, i) => 40 + i * 2.5 + "," + fn(i / 160)).join(" ");
  const c = confusion(v);
  const theta = (v * Math.PI) / 180;
  const group = [0, 1, 3, 4].filter((x) => x <= v).length;
  const points = [1, 2, 8, 9, v];
  const center = (17 + v) / 3;
  const costs = Array.from({ length: 7 }, (_, i) => 4 * (1 - 2 * v) ** (2 * i));
  const peak = Math.max(...costs);
  return (
    <>
      {kind === "threshold" ? (
        <>
          <p>Scores in descending order. A ✓ marks a flag. S means spam and L means legitimate.</p>
          <div className={ui.row}>
            {c.rows.map(([p, y]) => (
              <strong key={p}>
                {p} {y ? "S" : "L"}
                {p >= v ? " ✓" : ""}
              </strong>
            ))}
          </div>
          <table>
            <thead>
              <tr>
                <th>Decision</th>
                <th>Spam</th>
                <th>Legitimate</th>
              </tr>
            </thead>
            <tbody>
              <tr>
                <td>Flag</td>
                <td>TP {c.tp}</td>
                <td>FP {c.fp}</td>
              </tr>
              <tr>
                <td>Pass</td>
                <td>FN {c.fn}</td>
                <td>TN {c.tn}</td>
              </tr>
            </tbody>
          </table>
          <output>
            Precision {n(c.tp / (c.tp + c.fp))} · Recall {c.tp / 4}
          </output>
        </>
      ) : (
        <svg viewBox="0 0 480 200" role="img" aria-label={label + " illustration"}>
          {kind === "bias" && (
            <>
              <path d="M40 20V170H440M240 20V170M40 95H440" stroke="var(--line2)" fill="none" />
              {[0, 0.5, 1].map((p) => (
                <text key={p} x="20" y={175 - 150 * p}>
                  {p}
                </text>
              ))}
              {[-8, -4, 0, 4, 8].map((x) => (
                <text key={x} x={240 + 25 * x} y="192">
                  {x}
                </text>
              ))}
              <polyline
                points={path((t) => 170 - 150 * sigmoid(w * (16 * t - 8)))}
                stroke="var(--muted)"
                strokeDasharray="5 5"
              />
              <polyline points={path((t) => 170 - 150 * sigmoid(w * (16 * t - 8) + v))} />
              <circle cx={240 - (25 * v) / w} cy="95" r="5" />
              <circle cx="340" cy={170 - 150 * sigmoid(4 * w + v)} r="5" fill="var(--ok)" />
            </>
          )}
          {kind === "secant" && (
            <>
              <polyline points={path((t) => 185 - 10 * (4 * t) ** 2)} />
              <path d="M190 185L440 35" stroke="var(--ok)" strokeDasharray="5 4" />
              <polyline
                points={"210," + (95 + 1.3 * 10 * (6 + v)) + " 440," + (95 - 10 * (6 + v))}
                stroke="var(--warn)"
              />
              <circle cx={340} cy={95} r="5" />
              <circle cx={340 + 100 * v} cy={185 - 10 * (3 + v) ** 2} r="5" />
              <text x="90" y="40">
                y = x²
              </text>
              <text x="333" y="71">
                (3, 9)
              </text>
            </>
          )}
          {kind === "vectors" && (
            <>
              <path d="M60 175H420M240 10V188" stroke="var(--line2)" />
              <path
                d="M240 175H381L370 169M381 175L370 181"
                stroke="var(--ok)"
                strokeWidth="3"
                fill="none"
              />
              <path
                transform={"rotate(" + -v + " 240 175)"}
                d="M240 175H395L385 169M395 175L385 181"
                fill="none"
                stroke="var(--accent)"
                strokeWidth="3"
              />
              <text x="240" y="195">
                0
              </text>
              <text x="414" y="195">
                query
              </text>
            </>
          )}
          {kind === "tree" && (
            <>
              <path d="M240 50L120 122M240 50L360 122" stroke="var(--line2)" strokeWidth="2" />
              <text x="240" y="35">
                Is count ≤ {v}?
              </text>
              {[true, false].map((left, i) => {
                const rows = [0, 1, 3, 4].filter((x) => x <= v === left);
                return (
                  <g key={i} transform={"translate(" + (120 + i * 240) + " 140)"}>
                    <text>
                      {left ? "Yes" : "No"} · counts {rows.join(", ")}
                    </text>
                    <text y="27">
                      {rows.filter((x) => x > 2).length} spam / {rows.length} total
                    </text>
                  </g>
                );
              })}
            </>
          )}
          {kind === "clusters" && (
            <>
              <path d="M40 100H448" stroke="var(--muted)" />
              {points.map((p, i) => (
                <g key={i}>
                  <circle cx={40 + 16 * p} cy={i === 4 ? 118 : 100} r="6" />
                  <text x={40 + 16 * p} y={i === 4 ? 142 : 84}>
                    {p}
                  </text>
                </g>
              ))}
              {[1.5, center].map((m) => (
                <path
                  key={m}
                  d={"M" + (40 + 16 * m) + " 40v110"}
                  stroke="var(--ok)"
                  strokeDasharray="4 3"
                />
              ))}
            </>
          )}
          {kind === "descent" && (
            <>
              <text x="240" y="17">
                Cost · scale 0 to {n(peak)}
              </text>
              <polyline
                points={costs.map((j, i) => 40 + i * 66 + "," + (164 - (130 * j) / peak)).join(" ")}
              />
              {costs.map((j, i) => (
                <g key={i}>
                  <text x={40 + i * 66} y="190">
                    {i}
                  </text>
                  <circle cx={40 + i * 66} cy={164 - (130 * j) / peak} r="4" />
                </g>
              ))}
            </>
          )}
        </svg>
      )}
      <label>
        {label} = {v}
        <input
          type="range"
          min={min}
          max={max}
          step={step}
          value={v}
          onChange={(e) => set(e.target.valueAsNumber)}
        />
      </label>
      {kind === "bias" && (
        <>
          <label>
            Weight w = {w}
            <input
              type="range"
              min=".5"
              max="2"
              step=".25"
              value={w}
              onChange={(e) => weight(e.target.valueAsNumber)}
            />
          </label>
          <output>
            Horizontal axis · input x. Vertical axis · probability. Dashed curve uses zero bias.
            Blue midpoint x = −b/w = {n(-v / w)}. At x = 4 the green point is σ({4 * w + v}) ≈{" "}
            {n(sigmoid(4 * w + v))}.
          </output>
        </>
      )}
      {kind === "secant" && (
        <output>
          Orange secant slope = 6 + {v} = {n(6 + v)}. The dashed tangent at x = 3 has slope 6.
          Reduce h to bring the two points together.
        </output>
      )}
      {kind === "vectors" && (
        <output>
          Cosine similarity ≈ {n(Math.cos(theta))}. Rotate the blue document vector relative to the
          green query.
        </output>
      )}
      {kind === "tree" && (
        <output>
          Left leaf has {group} of 4 rows. Look for a split with only one class on each side.
        </output>
      )}
      {kind === "clusters" && (
        <output>
          Dashed lines mark the means for the same two groups after one update. Right mean = (8 + 9
          + {v}) / 3 ≈ {n(center)}.
        </output>
      )}
      {kind === "descent" && (
        <output>
          After six updates the cost changes from 4 to {n(costs[6]!)}. The vertical scale adjusts to
          the largest cost shown.
        </output>
      )}
    </>
  );
}
export function Explore({ kind }: { kind: Visual }) {
  return (
    <section className={styles.explore}>
      <small>Try it yourself</small>
      {kind === "pixels" ? (
        <Pixels />
      ) : kind === "dense" ? (
        <Dense />
      ) : kind === "activation" || kind === "loss" ? (
        <Curves loss={kind === "loss"} />
      ) : kind === "network" ? (
        <Network />
      ) : (
        <Chart kind={kind} />
      )}
    </section>
  );
}
