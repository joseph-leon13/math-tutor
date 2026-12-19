// A cancelled frame must release the slot too. StrictMode replays effect setup
// after cleanup on the same component, including its refs.
export function createPaintScheduler() {
  let pending: number | null = null;
  function request(paint: () => void) {
    if (pending !== null) return;
    pending = requestAnimationFrame(() => {
      pending = null;
      paint();
    });
  }
  function cancel() {
    if (pending !== null) cancelAnimationFrame(pending);
    pending = null;
  }
  return { request, cancel };
}
