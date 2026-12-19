export type Cadence = "auto" | "manual";

const KEY = "notebook-tutor-ink-cadence";

export const getCadence = (): Cadence => {
  try {
    return localStorage.getItem(KEY) === "manual" ? "manual" : "auto";
  } catch (error) {
    console.warn("[compute] Could not read ink cadence", error);
    return "auto";
  }
};

export const saveCadence = (cadence: Cadence) => localStorage.setItem(KEY, cadence);
