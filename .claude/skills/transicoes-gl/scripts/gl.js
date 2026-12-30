// Desenha transições do gl-transitions num Chromium sem tela. Uso interno do transicao.py: node gl.js tarefa.json
// tarefa: {largura, altura, itens:[{nome, params, quadros:[{de, para, p, saida}]}]}
const fs = require("fs"), path = require("path");
let pw; try { pw = require("playwright"); } catch { pw = require("/opt/node22/lib/node_modules/playwright"); }
const T = JSON.parse(fs.readFileSync(process.argv[2]));
const C = Object.fromEntries(JSON.parse(fs.readFileSync(path.join(__dirname, "../dados/catalogo.json"))).transicoes.map(t => [t.name, t]));
const mime = f => f.endsWith(".png") ? "image/png" : "image/jpeg";
(async () => {
  const b = await pw.chromium.launch({ args: ["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"] });
  const pg = await b.newPage();
  await pg.setContent("<canvas id=c></canvas>");
  await pg.evaluate(([w, h]) => {
    const cv = document.getElementById("c"); cv.width = w; cv.height = h;
    const gl = window.gl = cv.getContext("webgl", { preserveDrawingBuffer: true, premultipliedAlpha: false });
    if (!gl) throw new Error("sem WebGL");
    gl.getExtension("OES_standard_derivatives");
    gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL, true);
    gl.pixelStorei(gl.UNPACK_COLORSPACE_CONVERSION_WEBGL, gl.NONE);
    gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer());
    gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 3, -1, -1, 3]), gl.STATIC_DRAW);
    const tex = {};
    window.carregar = async (id, src) => {
      const im = await createImageBitmap(await (await fetch(src)).blob(), { colorSpaceConversion: "none", imageOrientation: "flipY" });
      const t = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, t);
      gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, im);
      for (const [k, v] of [[gl.TEXTURE_MIN_FILTER, gl.LINEAR], [gl.TEXTURE_MAG_FILTER, gl.LINEAR], [gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE], [gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE]]) gl.texParameteri(gl.TEXTURE_2D, k, v);
      im.close(); tex[id] = t;
    };
    window.soltar = id => { gl.deleteTexture(tex[id]); delete tex[id]; };
    let prog;
    window.usar = (t, vals) => {
      const comp = (tipo, s) => { const x = gl.createShader(tipo); gl.shaderSource(x, s); gl.compileShader(x); if (!gl.getShaderParameter(x, gl.COMPILE_STATUS)) throw new Error(t.name + ": " + gl.getShaderInfoLog(x)); return x; };
      prog = gl.createProgram();
      gl.attachShader(prog, comp(gl.VERTEX_SHADER, "attribute vec2 _p;varying vec2 _uv;void main(){gl_Position=vec4(_p,0.,1.);_uv=_p*.5+.5;}"));
      gl.attachShader(prog, comp(gl.FRAGMENT_SHADER, "precision highp float;varying vec2 _uv;uniform sampler2D from,to;uniform float progress,ratio;vec4 getFromColor(vec2 uv){return texture2D(from,uv);}vec4 getToColor(vec2 uv){return texture2D(to,uv);}\n" + t.glsl + "\nvoid main(){gl_FragColor=vec4(transition(_uv).rgb,1.);}"));
      gl.bindAttribLocation(prog, 0, "_p"); gl.linkProgram(prog);
      if (!gl.getProgramParameter(prog, gl.LINK_STATUS)) throw new Error(t.name + ": " + gl.getProgramInfoLog(prog));
      gl.useProgram(prog); gl.enableVertexAttribArray(0); gl.vertexAttribPointer(0, 2, gl.FLOAT, false, 0, 0);
      for (const [n, p] of Object.entries(t.params)) {
        const v = [].concat(vals[n] ?? p.default ?? 0).map(Number), l = gl.getUniformLocation(prog, n), k = v.length;
        if (/^(int|bool|ivec|bvec)/.test(p.type)) gl[`uniform${k}iv`](l, v);
        else if (p.type.startsWith("mat")) gl[`uniformMatrix${Math.sqrt(k)}fv`](l, false, v);
        else gl[`uniform${k}fv`](l, v);
      }
    };
    window.desenhar = (de, para, p) => {
      gl.viewport(0, 0, w, h);
      [["from", de], ["to", para]].forEach(([n, id], i) => { gl.activeTexture(gl.TEXTURE0 + i); gl.bindTexture(gl.TEXTURE_2D, tex[id]); gl.uniform1i(gl.getUniformLocation(prog, n), i); });
      gl.uniform1f(gl.getUniformLocation(prog, "progress"), p); gl.uniform1f(gl.getUniformLocation(prog, "ratio"), w / h);
      gl.drawArrays(gl.TRIANGLES, 0, 3);
      return cv.toDataURL("image/png").slice(22);
    };
  }, [T.largura, T.altura]);
  for (const it of T.itens) {
    const t = C[it.nome]; if (!t) { console.error("ERRO transição não existe: " + it.nome); process.exitCode = 1; continue; }
    const vivos = new Set();
    try {
      await pg.evaluate(([t, v]) => usar(t, v), [t, it.params || {}]);
      for (const [i, q] of it.quadros.entries()) {
        for (const f of [q.de, q.para]) if (!vivos.has(f)) { await pg.evaluate(([i, s]) => carregar(i, s), [f, `data:${mime(f)};base64,` + fs.readFileSync(f).toString("base64")]); vivos.add(f); }
        fs.writeFileSync(q.saida, Buffer.from(await pg.evaluate(([a, b, p]) => desenhar(a, b, p), [q.de, q.para, q.p]), "base64"));
        const prox = it.quadros[i + 1];
        for (const f of [...vivos]) if (!prox || (f != prox.de && f != prox.para)) { await pg.evaluate(i => soltar(i), f); vivos.delete(f); }
      }
    } catch (e) { console.error("ERRO " + it.nome + ": " + String(e.message).split("\n")[0]); process.exitCode = 1; }
  }
  await b.close();
})();
