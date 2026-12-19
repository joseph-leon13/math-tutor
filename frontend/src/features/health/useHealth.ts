// Polls /api/v1/health every 5 s (pauses while the tab is hidden).
import { useEffect, useState } from "react";

import { fetchHealth, type HealthResult } from "./healthClient.ts";

const POLL_INTERVAL_MS = 5000;
const REQUEST_TIMEOUT_MS = 4000;

export const useHealth = (): HealthResult | null => {
  const [result, setResult] = useState<HealthResult | null>(null);

  useEffect(() => {
    let cancelled = false;

    const poll = async () => {
      if (document.visibilityState === "hidden") return;

      const result = await fetchHealth(AbortSignal.timeout(REQUEST_TIMEOUT_MS));
      if (!cancelled) setResult(result);
    };
    void poll();
    const timer = window.setInterval(() => void poll(), POLL_INTERVAL_MS);

    return () => {
      cancelled = true;
      window.clearInterval(timer);
    };
  }, []);

  return result;
};
