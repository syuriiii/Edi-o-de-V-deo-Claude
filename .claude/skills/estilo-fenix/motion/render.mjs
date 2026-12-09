// Usage: node render.mjs jobs.json   (jobs: [{id, props:{dur,cues,...}, out, still?:frame}])
import { bundle } from "@remotion/bundler";
import { renderMedia, renderStill, selectComposition } from "@remotion/renderer";
import fs from "fs";
import path from "path";

const B = "/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell";
const jobs = JSON.parse(fs.readFileSync(process.argv[2], "utf8"));
const serveUrl = await bundle({ entryPoint: path.resolve("src/index.ts") });
for (const j of jobs) {
  const comp = await selectComposition({ serveUrl, id: j.id, inputProps: j.props, browserExecutable: B });
  if (j.still !== undefined) {
    await renderStill({ composition: comp, serveUrl, output: j.out, frame: j.still, inputProps: j.props, browserExecutable: B });
  } else {
    await renderMedia({ composition: comp, serveUrl, codec: "h264", crf: 16, outputLocation: j.out, inputProps: j.props,
      browserExecutable: B, concurrency: 4, muted: true });
  }
  console.log("ok", j.out);
}
