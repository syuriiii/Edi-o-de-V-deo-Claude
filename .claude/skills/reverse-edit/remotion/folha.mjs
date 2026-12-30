// Folha de quadros RÁPIDA do Espaco (um navegador só, em paralelo). Rode de dentro da pasta do projeto.
// uso: node folha.mjs roteiro.json saida.jpg t1 t2 ...       (sem tempos: meio e fim de cada cena)
import { bundle } from "@remotion/bundler"; import { openBrowser, renderStill, selectComposition } from "@remotion/renderer";
import { execFileSync } from "node:child_process"; import fs from "node:fs"; import os from "node:os"; import path from "node:path";
const [rot, out, ...ts] = process.argv.slice(2), d = JSON.parse(fs.readFileSync(rot, "utf8")), inputProps = d.roteiro ? d : { roteiro: d }, r = inputProps.roteiro;
const tempos = ts.length ? ts.map(Number) : r.cenas.flatMap((c) => [(c.de + c.ate) / 2, c.ate - 0.07]);
const browserExecutable = fs.existsSync("/opt/pw-browsers/chromium_headless_shell") ? "/opt/pw-browsers/chromium_headless_shell" : null, cr = { chromiumOptions: { gl: "swangle" }, browserExecutable };
const serveUrl = await bundle({ entryPoint: path.resolve("src/index.ts") }), tmp = fs.mkdtempSync(path.join(os.tmpdir(), "folha-"));
const nav = await openBrowser("chrome", cr), composition = await selectComposition({ serveUrl, id: process.env.COMP ?? "Espaco", inputProps, puppeteerInstance: nav, ...cr });
let falhas = 0; const fila = tempos.map((t, i) => [t, i]), um = async () => { for (let q; (q = fila.shift());) await renderStill({ composition, serveUrl, inputProps, frame: Math.min(composition.durationInFrames - 1, Math.round(q[0] * composition.fps)), output: path.join(tmp, String(q[1]).padStart(4, "0") + ".jpeg"), imageFormat: "jpeg", jpegQuality: 88, scale: Number(process.env.ESC ?? 0.3), puppeteerInstance: nav, ...cr, timeoutInMilliseconds: 60000 }).catch((e) => { falhas++; console.log("ERRO em", q[0], String(e.message).split("\n")[0].slice(0, 200)); fs.writeFileSync(path.join(tmp, String(q[1]).padStart(4, "0") + ".falhou"), ""); }); };
await Promise.all(Array.from({ length: 4 }, um)); await nav.close({ silent: true });
if (falhas === tempos.length) { console.log("nenhum quadro saiu: confira os caminhos da mídia em public/ (atalho de arquivo não funciona, use cópia)"); process.exit(1); }
const ref = fs.readdirSync(tmp).find((f) => f.endsWith(".jpeg")); for (const f of fs.readdirSync(tmp).filter((f) => f.endsWith(".falhou"))) fs.copyFileSync(path.join(tmp, ref), path.join(tmp, f.replace(".falhou", ".jpeg"))), console.log("quadro", tempos[parseInt(f)], "na folha é REPETIDO: falhou");
const col = Number(process.env.COLS ?? Math.min(8, tempos.length)); execFileSync("ffmpeg", ["-v", "error", "-y", "-i", path.join(tmp, "%04d.jpeg"), "-vf", `tile=${col}x${Math.ceil(tempos.length / col)}:padding=6`, "-frames:v", "1", out]);
fs.rmSync(tmp, { recursive: true }); console.log("->", out, tempos.map((t) => t.toFixed(2)).join(" ")); process.exit(falhas ? 1 : 0);
