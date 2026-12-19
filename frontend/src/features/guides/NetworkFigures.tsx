import { useState } from "react";
import { sigmoid } from "./simulations";
import styles from "./Guides.module.css";

export function Pixels() {
  const [ink, paint] = useState([1, 0, 1, 0]);
  return (
    <>
      <strong>Tap a square to add or remove ink</strong>
      <div className={styles.pixels}>
        {ink.map((v, i) => (
          <button
            key={i}
            aria-label={"Pixel " + (i + 1)}
            aria-pressed={!!v}
            onClick={() => paint(ink.map((x, j) => (i === j ? 1 - x : x)))}
          >
            {v}
          </button>
        ))}
      </div>
      <output>
        x = ({ink.join(", ")}) · Left contrast ={" "}
        {ink.reduce((s, x, i) => s + x * (i % 2 ? -0.5 : 0.5), 0)}
      </output>
    </>
  );
}
export function Dense() {
  const [row, select] = useState(0);
  const [x, set] = useState(0.5);
  const weights = [
    [0.5, -0.2],
    [0.1, 0.4],
  ];
  const y = (i: number) => 60 + 100 * i;
  const z = (i: number) => Number((weights[i]![0]! + weights[i]![1]! * x).toFixed(3));
  return (
    <>
      <strong>Follow a row of the matrix</strong>
      <svg
        viewBox="0 0 440 200"
        role="img"
        aria-label="Two inputs connected to both hidden units. Bold connections show the selected matrix row."
      >
        <text x="58" y="17">
          Inputs
        </text>
        <text x="375" y="17">
          Scores
        </text>
        {[1 - row, row].map((i) =>
          weights[i]!.map((w, j) => (
            <g key={i + "-" + j}>
              <line
                x1="60"
                x2="380"
                y1={y(j)}
                y2={y(i)}
                stroke={row === i ? "var(--accent)" : "var(--line2)"}
                strokeWidth={row === i ? 3 : 1}
              />
              {row === i && (
                <g transform={"translate(140 " + (y(j) * 0.75 + y(i) * 0.25) + ")"}>
                  <rect x="-24" y="-11" width="48" height="22" rx="6" fill="var(--surface)" />
                  <text y="5">{w}</text>
                </g>
              )}
            </g>
          )),
        )}
        {[0, 1].map((i) => (
          <g key={i}>
            <circle cx="60" cy={y(i)} r="31" fill="var(--surface)" />
            <text x="60" y={y(i) + 4}>
              {i ? x : 1}
            </text>
            <circle
              cx="380"
              cy={y(i)}
              r="32"
              stroke={i === row ? "var(--accent)" : "var(--line2)"}
              fill="var(--surface)"
            />
            <text x="380" y={y(i) + 4}>
              {z(i)}
            </text>
          </g>
        ))}
      </svg>
      <div>
        {[0, 1].map((i) => (
          <button key={i} aria-pressed={i === row} onClick={() => select(i)}>
            Row {i + 1} · {weights[i]!.join(", ")}
          </button>
        ))}
      </div>
      <label>
        Second input = {x}
        <input
          type="range"
          min="0"
          max="1"
          step=".05"
          value={x}
          onChange={(e) => set(e.target.valueAsNumber)}
        />
      </label>
      <output>
        Score {row + 1} = {weights[row]![0]} × 1 + ({weights[row]![1]}) × {x} + 0 = {z(row)}
      </output>
    </>
  );
}
export function Curves({ loss }: { loss: boolean }) {
  const [v, set] = useState(loss ? 0.622 : 1);
  const min = loss ? 0.01 : -5,
    max = loss ? 1 : 5;
  const x = (a: number) => 45 + (380 * (a - min)) / (max - min);
  const y = (a: number) => 170 - (145 * a) / 5;
  const series = loss
    ? [
        { label: "Half squared error", fn: (p: number) => (1 - p) ** 2 / 2 },
        { label: "Log loss", fn: (p: number) => -Math.log(p) },
      ]
    : [
        { label: "Sigmoid", fn: sigmoid },
        { label: "ReLU", fn: (z: number) => Math.max(0, z) },
      ];
  return (
    <>
      <strong>
        {loss ? "Compare penalties for target 1" : "Compare outputs at the same raw score"}
      </strong>
      <svg viewBox="0 0 460 200" role="img" aria-label={series.map((s) => s.label).join(" and ")}>
        {[0, 1, 3, 5].map((i) => (
          <g key={i}>
            <text x="24" y={y(i) + 4}>
              {i}
            </text>
            <path d={"M45 " + y(i) + "h380"} stroke="var(--line2)" />
          </g>
        ))}
        {[min, loss ? 0.5 : 0, max].map((a) => (
          <text key={a} x={x(a)} y="192">
            {a}
          </text>
        ))}
        <line x1={x(v)} x2={x(v)} y1="20" y2="170" stroke="var(--muted)" strokeDasharray="4 4" />
        {series.map(({ fn, label }, i) => (
          <g key={label}>
            <polyline
              stroke={i ? "var(--ok)" : "var(--accent)"}
              points={Array.from({ length: 401 }, (_, j) => {
                const t = min + ((max - min) * j) / 400;
                return x(t) + "," + y(fn(t));
              }).join(" ")}
            />
            <circle cx={x(v)} cy={y(fn(v))} r="5" fill={i ? "var(--ok)" : "var(--accent)"} />
          </g>
        ))}
      </svg>
      <label>
        {loss ? "Predicted probability p" : "Raw score z"} = {v}
        <input
          type="range"
          min={min}
          max={max}
          step={loss ? 0.001 : 0.1}
          value={v}
          onChange={(e) => set(e.target.valueAsNumber)}
        />
      </label>
      <output>
        Blue · {series[0]!.label} = {series[0]!.fn(v).toFixed(5)}
        <br />
        Green · {series[1]!.label} = {series[1]!.fn(v).toFixed(5)}
        {!loss && (
          <>
            <br />
            Sigmoid slope = {(sigmoid(v) * (1 - sigmoid(v))).toFixed(5)}
          </>
        )}
      </output>
    </>
  );
}
