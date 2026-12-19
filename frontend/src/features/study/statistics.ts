export function sampleSummary(last: number) {
  const sample = [2, 3, 4, 5, last];
  const mean = sample.reduce((a, b) => a + b, 0) / sample.length;
  const variance = sample.reduce((a, b) => a + (b - mean) ** 2, 0) / (sample.length - 1);
  return { sample, mean, median: 4, variance, sd: Math.sqrt(variance) };
}
export function fittedLine(last: number) {
  const ys = [2, 4, 6, 8, last];
  const mean = ys.reduce((a, b) => a + b, 0) / ys.length;
  const xy = ys.reduce((a, y, i) => a + (i - 2) * (y - mean), 0);
  const yy = ys.reduce((a, y) => a + (y - mean) ** 2, 0);
  const slope = xy / 10;
  const intercept = mean - 2 * slope;
  return {
    ys,
    slope,
    intercept,
    r: xy / Math.sqrt(10 * yy),
    residual: last - intercept - 4 * slope,
  };
}
