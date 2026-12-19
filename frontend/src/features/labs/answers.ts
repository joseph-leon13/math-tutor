// The editor visits each SVD factor row by row. The API expects [U | Σ | Vᵀ].
export function answerRows(entries: string[], rows: number, columns: number, factors: number) {
  const width = columns / factors;
  if (!Number.isInteger(width) || entries.length !== rows * columns)
    throw new Error("Unexpected answer dimensions.");
  return Array.from({ length: rows }, (_, row) =>
    Array.from({ length: factors }, (_, factor) => {
      const start = (factor * rows + row) * width;
      return entries.slice(start, start + width);
    }).flat(),
  );
}
