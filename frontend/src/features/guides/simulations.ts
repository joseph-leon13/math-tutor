export const sigmoid = (z: number) => 1 / (1 + Math.exp(-z));
export const initial = { w1: 0.5, b1: 0, w2: 0.8, b2: 0 };
export function trace(weights: typeof initial, rate: number) {
  const { w1, b1, w2, b2 } = weights;
  const h = sigmoid(w1 + b1),
    p = sigmoid(w2 * h + b2);
  const d2 = (p - 1) * p * (1 - p),
    d1 = d2 * w2 * h * (1 - h);
  return {
    h,
    p,
    loss: (1 - p) ** 2 / 2,
    d1,
    d2,
    next: { w1: w1 - rate * d1, b1: b1 - rate * d1, w2: w2 - rate * d2 * h, b2: b2 - rate * d2 },
  };
}
export function confusion(threshold: number) {
  const rows = [
    [0.9, 1],
    [0.8, 0],
    [0.7, 1],
    [0.6, 1],
    [0.4, 0],
    [0.3, 1],
    [0.2, 0],
    [0.1, 0],
  ] as const;
  const tp = rows.filter(([p, y]) => p >= threshold && y).length;
  const fp = rows.filter(([p, y]) => p >= threshold && !y).length;
  return { tp, fp, fn: 4 - tp, tn: 4 - fp, rows };
}
