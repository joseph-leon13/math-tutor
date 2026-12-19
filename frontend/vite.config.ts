import react from "@vitejs/plugin-react";
import { defineConfig } from "vitest/config";

const backendTarget = "http://127.0.0.1:8000";

// base "./" keeps asset URLs relative so the backend can serve dist/ at "/".
export default defineConfig({
  base: "./",
  // KaTeX + React + perfect-freehand land at ~520 kB; fine for a local-only app.
  build: { chunkSizeWarningLimit: 700 },
  plugins: [react()],
  server: {
    port: 5173,
    strictPort: true,
    proxy: { "/api": backendTarget },
  },
  preview: {
    port: 4173,
    proxy: { "/api": backendTarget },
  },
  test: {
    environment: "node",
    include: ["src/**/*.test.ts"],
  },
});
