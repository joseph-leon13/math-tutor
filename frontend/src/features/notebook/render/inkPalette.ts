// Resolves ink color keys to the active theme's CSS variable values (tokens.css is the single
// source of colors). Re-read whenever the theme changes.
import type { InkColorKey } from "../model/types.ts";

export type InkPalette = Record<InkColorKey, string>;

export const INK_COLOR_VARIABLES: Record<InkColorKey, string> = {
  ink: "--ink",
  text: "--text",
  warn: "--warn",
};

export const readInkPalette = (): InkPalette => {
  const styles = getComputedStyle(document.documentElement);
  const read = (key: InkColorKey) => styles.getPropertyValue(INK_COLOR_VARIABLES[key]).trim();

  return { ink: read("ink"), text: read("text"), warn: read("warn") };
};

/** Surface colors used when exporting an ink crop for recognition (always dark ink on white). */
export const EXPORT_PALETTE: InkPalette = { ink: "#000000", text: "#000000", warn: "#000000" };
