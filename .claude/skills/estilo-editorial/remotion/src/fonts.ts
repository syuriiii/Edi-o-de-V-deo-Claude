import { loadFont } from "@remotion/fonts";
import { staticFile } from "remotion";
const f = (family: string, file: string, weight: string, style = "normal") =>
  loadFont({ family, url: staticFile(`fonts/${file}`), weight, style });
export const fontsReady = Promise.all([
  f("Playfair Display", "PlayfairDisplay-800i.ttf", "800", "italic"),
  f("Playfair Display", "PlayfairDisplay-900i.ttf", "900", "italic"),
  f("Radio Canada Big", "RadioCanadaBig-500.ttf", "500"),
  f("Radio Canada Big", "RadioCanadaBig-600.ttf", "600"),
  f("Radio Canada Big", "RadioCanadaBig-700.ttf", "700"),
  f("Schibsted Grotesk", "SchibstedGrotesk-900.ttf", "900"),
  f("Caveat", "Caveat-600.ttf", "600"),
  f("Vollkorn", "Vollkorn-500i.ttf", "500", "italic"),
  f("Kalam", "Kalam-400.ttf", "400"),
  f("Archivo Black", "ArchivoBlack-400.ttf", "400"),
]);
