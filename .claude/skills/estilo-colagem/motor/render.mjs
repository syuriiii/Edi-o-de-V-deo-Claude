// node render.mjs <projeto> <saida.mp4 | pasta de PNGs> [t1,t2,...]
import { bundle } from "@remotion/bundler";
import { renderMedia, renderStill, selectComposition } from "@remotion/renderer";
import fs from "fs";
import path from "path";
const [proj, saida, tempos] = process.argv.slice(2);
const B = ["/opt/pw-browsers/chromium_headless_shell/chrome-headless-shell-linux64/chrome-headless-shell",
  ...fs.readdirSync("/opt/pw-browsers").filter((d) => d.startsWith("chromium_headless_shell-")).map((d) => `/opt/pw-browsers/${d}/chrome-headless-shell-linux64/chrome-headless-shell`)].find((p) => fs.existsSync(p));
const inputProps = JSON.parse(fs.readFileSync(path.join(proj, "cena.json"), "utf8"));
const serveUrl = await bundle({ entryPoint: path.resolve(import.meta.dirname, "src/index.tsx"), publicDir: path.join(proj, "_publico") });
const base = { serveUrl, inputProps, browserExecutable: B ?? null };
const composition = await selectComposition({ ...base, id: "Colagem" });
if (tempos) {
  await Promise.all(tempos.split(",").map((t) => renderStill({ ...base, composition, frame: Math.min(composition.durationInFrames - 1, Math.round(+t * 12)), output: path.join(saida, `q_${(+t).toFixed(2).padStart(6, "0")}.png`) })));
} else {
  await renderMedia({ ...base, composition, codec: "h264", crf: 12, imageFormat: "jpeg", jpegQuality: 95, outputLocation: saida, concurrency: 4, muted: true });
}
console.log("ok", saida);
