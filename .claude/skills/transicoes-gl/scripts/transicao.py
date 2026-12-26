#!/usr/bin/env python3
"""Transições entre cenas num vídeo JÁ CORTADO, sem mexer na duração nem no áudio (a fala nunca desloca).

  transicao.py listar [--tag zoom,blur] [--busca papel]
  transicao.py previa CENA_A CENA_B --nomes CrossZoom,Cube [--saida folha.jpg]     (imagem ou vídeo) olhar antes de escolher
  transicao.py aplicar video.mp4 --cortes "3.2:CrossZoom:0.4,8.0:DirectionalWarp" --saida novo.mp4

Cada corte é tempo:Nome[:duração]. A transição fica centrada no corte: a cena que sai segura o último quadro dela e a
que entra segura o primeiro, então nada da fala é comido. O tempo é ajustado para o corte real (±4 quadros)."""
import argparse, json, os, subprocess, sys, tempfile
import numpy as np
from PIL import Image, ImageDraw

AQUI = os.path.dirname(os.path.abspath(__file__))
CAT = {t["name"]: t for t in json.load(open(os.path.join(AQUI, "../dados/catalogo.json")))["transicoes"]}
M709 = "scale=in_color_matrix=bt709:out_color_matrix=bt709"


def ff(*a, **k):
    return subprocess.run(["ffmpeg", "-v", "error", "-nostdin", "-y", *map(str, a)], check=True, **k)


def info(v):
    p = json.loads(subprocess.check_output(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
        "stream=width,height,r_frame_rate:stream_side_data=rotation:format=duration", "-of", "json", v]))
    s = p["streams"][0]; n, d = map(int, s["r_frame_rate"].split("/")); w, h = s["width"], s["height"]
    if any(abs(int(x.get("rotation", 0))) in (90, 270) for x in s.get("side_data_list", [])): w, h = h, w
    return w, h, s["r_frame_rate"], n / d, float(p["format"]["duration"])


def conferir(nomes):
    ruim = [n for n in nomes if n not in CAT]
    if ruim:
        for n in ruim:
            perto = [c for c in CAT if n.lower() in c.lower() or c.lower() in n.lower()][:6]
            print(f"não existe: {n}" + (f" (parecidas: {', '.join(perto)})" if perto else ""), file=sys.stderr)
        sys.exit(2)


def render(w, h, itens, tmp):
    f = os.path.join(tmp, "tarefa.json"); json.dump({"largura": w, "altura": h, "itens": itens}, open(f, "w"))
    if subprocess.run(["node", os.path.join(AQUI, "gl.js"), f]).returncode: sys.exit("falhou ao desenhar a transição")


def listar(a):
    tags = {t for t in (a.tag or "").split(",") if t}
    for n, t in sorted(CAT.items()):
        if tags and not tags & set(t["tags"]): continue
        if a.busca and a.busca.lower() not in (n + t["description"] + " ".join(t["tags"])).lower(): continue
        print(f"{n:26s} [{', '.join(t['tags'][:4])}] {t['description'][:110]}")


def previa(a):
    nomes = a.nomes.split(","); conferir(nomes)
    with tempfile.TemporaryDirectory() as tmp:
        c = []
        for i, f in enumerate((a.cena_a, a.cena_b)):
            o = f"{tmp}/{i}.png"; c.append(o)
            ff("-i", f, "-frames:v", 1, "-vf", f"scale={a.largura}:-2,setsar=1" if i == 0 else f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},setsar=1", o)
            if i == 0: W, H = Image.open(o).size
        ps = (.2, .4, .6, .8)
        render(W, H, [{"nome": n, "quadros": [{"de": c[0], "para": c[1], "p": p, "saida": f"{tmp}/{n}_{p}.png"} for p in ps]} for n in nomes], tmp)
        col = max(1, 1600 // (W * 4 + 12)); lin = -(-len(nomes) // col)
        fl = Image.new("RGB", (col * (W * 4 + 12), lin * (H + 26)), "#181818"); d = ImageDraw.Draw(fl)
        for k, n in enumerate(nomes):
            x, y = k % col * (W * 4 + 12), k // col * (H + 26); d.text((x + 4, y + 6), n, fill="white")
            for j, p in enumerate(ps): fl.paste(Image.open(f"{tmp}/{n}_{p}.png").convert("RGB"), (x + j * W, y + 24))
        fl.save(a.saida, quality=88); print("folha:", a.saida)


def aplicar(a):
    w, h, taxa, fps, dur = info(a.video)
    if w % 2 or h % 2: sys.exit("largura/altura ímpar")
    ped = []
    for c in a.cortes.split(","):
        p = c.strip().split(":"); ped.append((float(p[0]), p[1], float(p[2]) if len(p) > 2 else a.dur))
    ped.sort(); conferir([p[1] for p in ped])
    tam = w * h * 3 // 2
    dec = ["ffmpeg", "-v", "error", "-nostdin", "-i", a.video, "-map", "0:v:0", "-vf", f"fps={taxa},format=yuv420p", "-f", "rawvideo", "-"]
    # 1ª passada: só miniatura da luz, para achar o quadro exato de cada corte
    mw, mh = 64, 112
    raw = subprocess.run(["ffmpeg", "-v", "error", "-nostdin", "-i", a.video, "-map", "0:v:0", "-vf", f"fps={taxa},scale={mw}:{mh},format=gray", "-f", "rawvideo", "-"], capture_output=True, check=True).stdout
    mini = np.frombuffer(raw, np.uint8).reshape(-1, mh * mw).astype(np.int16); N = len(mini)
    dif = np.r_[0, np.abs(np.diff(mini, axis=0)).mean(1)]
    tr, ocupado = [], -1
    for t, nome, d in ped:
        k0 = round(t * fps); lo, hi = max(1, k0 - 4), min(N - 1, k0 + 5)
        if lo >= hi: sys.exit(f"corte {t}s fora do vídeo ({dur:.2f}s)")
        k = lo + int(np.argmax(dif[lo:hi])); viz = np.median(dif[max(1, k - 12):k + 13])
        if dif[k] < max(4, 2.5 * viz): print(f"AVISO {t}s: não achei um corte seco aqui (diferença {dif[k]:.1f}); usei o tempo pedido"); k = min(max(k0, 1), N - 1)
        n = max(3, round(d * fps)); s = k - n // 2
        if s <= ocupado or s < 0 or s + n > N: sys.exit(f"transição em {t}s não cabe (encosta em outra ou na ponta do vídeo)")
        ocupado = s + n - 1; tr.append((k, s, n, nome)); print(f"{nome}: corte no quadro {k} ({k / fps:.2f}s), {n} quadros")
    with tempfile.TemporaryDirectory() as tmp:
        quer = sorted({q for k, s, n, _ in tr for q in range(s, s + n)})
        sel = "+".join(f"between(n\\,{s}\\,{s + n - 1})" for _, s, n, _ in tr)
        ff("-i", a.video, "-map", "0:v:0", "-vf", f"fps={taxa},select='{sel}',{M709}:flags=accurate_rnd+full_chroma_int,format=rgb24", "-fps_mode", "passthrough", "-compression_level", 1, f"{tmp}/q%06d.png")
        arq = {q: f"{tmp}/q{i + 1:06d}.png" for i, q in enumerate(quer)}
        itens = [{"nome": nome, "quadros": [{"de": arq[min(q, k - 1)], "para": arq[max(q, k)], "p": (q - s + 1) / (n + 1), "saida": f"{tmp}/t{q:06d}.png"} for q in range(s, s + n)]} for k, s, n, nome in tr]
        render(w, h, itens, tmp)
        novo = {}                               # converte todos de uma vez (um ffmpeg por quadro era lento)
        for i, q in enumerate(quer): os.rename(f"{tmp}/t{q:06d}.png", f"{tmp}/r{i:06d}.png")
        cru = subprocess.run(["ffmpeg", "-v", "error", "-nostdin", "-i", f"{tmp}/r%06d.png", "-vf", f"{M709},format=yuv420p", "-fps_mode", "passthrough", "-f", "rawvideo", "-"], capture_output=True, check=True).stdout
        if len(cru) != tam * len(quer): sys.exit("quadros da transição incompletos")
        for i, q in enumerate(quer): novo[q] = cru[i * tam:(i + 1) * tam]
        E = subprocess.Popen(["ffmpeg", "-v", "error", "-nostdin", "-y", "-f", "rawvideo", "-pix_fmt", "yuv420p", "-s", f"{w}x{h}", "-r", taxa, "-i", "-", "-i", a.video,
            "-map", "0:v", "-map", "1:a?", "-c:a", "copy", "-c:v", "libx264", "-crf", str(a.crf), "-preset", "medium", "-pix_fmt", "yuv420p",
            "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-movflags", "+faststart", a.saida], stdin=subprocess.PIPE)
        P = subprocess.Popen(dec, stdout=subprocess.PIPE); i = 0
        while len(b := P.stdout.read(tam)) == tam: E.stdin.write(novo.get(i, b)); i += 1
        E.stdin.close(); P.wait()
        if E.wait(): sys.exit("falhou ao gravar")
    d2 = info(a.saida)[4]; print(f"pronto: {a.saida} ({d2:.2f}s, original {dur:.2f}s)")
    if abs(d2 - dur) > 2 / fps + .03: sys.exit("ERRO: a duração mudou")


ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); sp = ap.add_subparsers(dest="c", required=True)
x = sp.add_parser("listar"); x.add_argument("--tag"); x.add_argument("--busca"); x.set_defaults(f=listar)
x = sp.add_parser("previa"); x.add_argument("cena_a"); x.add_argument("cena_b"); x.add_argument("--nomes", required=True); x.add_argument("--saida", default="previa_transicoes.jpg"); x.add_argument("--largura", type=int, default=128); x.set_defaults(f=previa)
x = sp.add_parser("aplicar"); x.add_argument("video"); x.add_argument("--cortes", required=True); x.add_argument("--saida", required=True); x.add_argument("--dur", type=float, default=.4); x.add_argument("--crf", type=int, default=17); x.set_defaults(f=aplicar)
a = ap.parse_args(); a.f(a)
