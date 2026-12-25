import React from "react";
import { AbsoluteFill } from "remotion";
import { HeroStack, Row } from "./components/HeroStack";
import { color } from "./tokens";
const w = (s: string, at = 0) => s.split(" ").map((x) => ({ w: x, at }));
export const CALIB: Record<string, { rows: Row[]; theme: "dark" | "light" }> = {
  individual: { theme: "dark", rows: [{ kind: "small", words: w("reunião") }, { kind: "hero", words: w("individual"), sweep: false }, { kind: "small", words: w("com cada cliente!") }] },
  destaca: { theme: "light", rows: [{ kind: "small", words: w("Você se") }, { kind: "hero", words: w("destaca") }, { kind: "small", words: w("automaticamente.") }] },
  foto: { theme: "dark", rows: [{ kind: "small", words: w("Se a sua") }, { kind: "hero", words: w("foto"), sweep: false }, { kind: "small", words: w("profissional") }] },
  diretamente: { theme: "dark", rows: [{ kind: "small", words: w("vai falar") }, { kind: "hero", words: w("diretamente"), sweep: false }, { kind: "small", words: w("com você.") }] },
};
export const Calibrate: React.FC<{ name: string; debug?: boolean }> = ({ name, debug }) => {
  const c = CALIB[name];
  return <AbsoluteFill style={{ background: color[c.theme].bg }}><HeroStack rows={c.rows} theme={c.theme} debug={debug} /></AbsoluteFill>;
};
