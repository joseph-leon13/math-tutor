export const mlSubject = "Data science & machine learning";
export const neuralSubject = "Neural networks";
export function linkedGuide(url: URL) {
  if (url.hash) return;
  const slug = url.searchParams.get("guide");
  if (slug === "ml") return mlSubject;
  if (slug === "neural") return neuralSubject;
}
