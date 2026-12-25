import { loadFont } from "@remotion/fonts";
import { staticFile } from "remotion";
const f = (file: string, weight: string) => loadFont({ family: "Creato Display", url: staticFile(`fonts/${file}`), weight });
export const fontsReady = Promise.all([
  f("CreatoDisplay-Regular.otf", "400"), f("CreatoDisplay-Medium.otf", "500"),
  f("CreatoDisplay-Bold.otf", "700"), f("CreatoDisplay-ExtraBold.otf", "800"),
  loadFont({ family: "Apple Garamond", url: staticFile("fonts/AppleGaramond-BoldItalic.ttf"), weight: "700", style: "italic" }),
]);
