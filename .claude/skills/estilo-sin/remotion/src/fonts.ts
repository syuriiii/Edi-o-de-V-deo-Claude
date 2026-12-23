import { loadFont } from "@remotion/fonts";
import { staticFile } from "remotion";
const f = (family: string, file: string, weight: string) =>
  loadFont({ family, url: staticFile(`fonts/${file}`), weight, style: "normal" });
// Medido na referência (fontmatch.py): títulos = Bebas Neue (IoU 0.915), linha pequena = Inter 600 (IoU 0.79)
export const fontsReady = Promise.all([
  f("Bebas Neue", "BebasNeue-400.ttf", "400"),
  f("Inter", "Inter-600.ttf", "600"),
  f("Inter", "Inter-700.ttf", "700"),
]);
