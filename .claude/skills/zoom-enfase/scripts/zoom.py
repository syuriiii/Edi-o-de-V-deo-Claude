#!/usr/bin/env python3
"""Zoom na palavra falada, num vídeo já cortado. Áudio copiado, duração igual.

  zoom.py palavras video.mp4                               transcreve e mostra cada palavra com o tempo
  zoom.py aplicar video.mp4 mapa.json --saida novo.mp4     aplica (ou --mapa-texto "soco:muda;aproxima:isso..tudo")

mapa.json: lista de
  {"tipo":"soco","palavra":"muda"}  ou  {"tipo":"soco","t":3.2,"dura":0.5,"zoom":1.15}   entra e sai seco (ênfase)
  {"tipo":"aproxima","de":"isso","ate":"tudo"}  ou  {"tipo":"aproxima","t0":4,"t1":7}      aproxima devagar (frase forte)
  {"tipo":"lista","palavras":["corte","cor","som"]}                                         sobe um degrau por item
"palavra#2" = a 2ª vez que a palavra aparece. O zoom mira o rosto (ou --foco 0.5,0.4), nunca passa de --max
e termina no corte de cena, para não vazar para o take seguinte.
Ideia dos três movimentos: louisedesadeleer/add-zooms (MIT). Motor próprio, com posição fracionada (não treme)."""
import argparse, json, os, re, subprocess, sys, unicodedata
import cv2, numpy as np

PAD = {"soco": 1.15, "aproxima": 1.08, "lista": 1.06}


def norm(s): return re.sub(r"[^a-z0-9]", "", unicodedata.normalize("NFD", s.lower()).encode("ascii", "ignore").decode())


def info(v):
    p = json.loads(subprocess.check_output(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height,r_frame_rate:stream_side_data=rotation", "-of", "json", v]))["streams"][0]
    n, d = map(int, p["r_frame_rate"].split("/")); w, h = p["width"], p["height"]
    if any(abs(int(x.get("rotation", 0))) in (90, 270) for x in p.get("side_data_list", [])): w, h = h, w
    return w, h, p["r_frame_rate"], n / d


def palavras(v):
    c = os.path.splitext(v)[0] + ".palavras.json"
    if os.path.exists(c) and os.path.getmtime(c) > os.path.getmtime(v): return json.load(open(c))
    from faster_whisper import WhisperModel
    seg, _ = WhisperModel(os.environ.get("WHISPER", "small"), device="cpu", compute_type="int8").transcribe(v, language="pt", word_timestamps=True)
    r = [{"p": w.word.strip(), "ini": round(w.start, 2), "fim": round(w.end, 2)} for s in seg for w in s.words]
    json.dump(r, open(c, "w"), ensure_ascii=False); return r


def achar(W, nome, depois=0.0):
    nome, _, k = nome.partition("#"); k = int(k or 1)
    c = [w for w in W if norm(w["p"]) == norm(nome) and w["ini"] >= depois]
    if len(c) < k: sys.exit(f"palavra não encontrada: {nome}" + (f" (só {len(c)}x)" if c else ""))
    return c[k - 1]


def do_texto(s):
    r = []
    for x in filter(None, (y.strip() for y in s.split(";"))):
        t, _, q = x.partition(":")
        r.append({"soco": lambda: {"tipo": t, "palavra": q}, "aproxima": lambda: dict(zip(("tipo", "de", "ate"), (t, *q.split("..")))), "lista": lambda: {"tipo": t, "palavras": q.split(",")}}[t]())
    return r


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("acao", choices=["palavras", "aplicar"]); ap.add_argument("video"); ap.add_argument("mapa", nargs="?")
    ap.add_argument("--mapa-texto"); ap.add_argument("--saida"); ap.add_argument("--max", type=float, default=1.2)
    ap.add_argument("--foco", help="x,y de 0 a 1 (padrão: rosto)"); ap.add_argument("--crf", type=int, default=17)
    a = ap.parse_args()
    if a.acao == "palavras":
        print(" ".join(f"{w['p']}[{w['ini']}]" for w in palavras(a.video))); return
    if not a.saida or not (a.mapa or a.mapa_texto): ap.error("faltou o mapa ou --saida")
    M = do_texto(a.mapa_texto) if a.mapa_texto else json.load(open(a.mapa))
    w, h, taxa, fps = info(a.video); mw, mh = 96, max(2, round(96 * h / w / 2) * 2)
    raw = subprocess.run(["ffmpeg", "-v", "error", "-nostdin", "-i", a.video, "-map", "0:v:0", "-vf", f"fps={taxa},scale={mw}:{mh},format=gray", "-f", "rawvideo", "-"], capture_output=True, check=True).stdout
    mini = np.frombuffer(raw, np.uint8).reshape(-1, mh * mw).astype(np.int16); N = len(mini)
    dif = np.r_[0, np.abs(np.diff(mini, axis=0)).mean(1)]
    cortes = [0] + [i for i in range(1, N) if dif[i] > 12 and dif[i] > 4 * np.median(dif[max(1, i - 10):i + 11])] + [N]
    cena = np.searchsorted(cortes, np.arange(N), side="right") - 1
    W = palavras(a.video) if any({"palavra", "de", "palavras"} & set(e) for e in M) else []
    z = np.ones(N)

    def por(i, f, val):                             # val(quadros) só dentro da cena onde o zoom começou
        i, f = max(0, round(i * fps)), min(N, round(f * fps))
        if i >= f: sys.exit("zoom fora do vídeo")
        f = min(f, cortes[cena[i] + 1]); q = np.arange(i, f); z[q] = np.maximum(z[q], val(q, i, f)); return i, f
    for e in M:
        t, pico = e["tipo"], min(a.max, e.get("zoom", PAD[e["tipo"]]))
        if t == "soco":
            if "palavra" in e: p = achar(W, e["palavra"]); t0, d = p["ini"] - 1 / fps, max(.35, p["fim"] - p["ini"] + .15)
            else: t0, d = e["t"], .5
            i, f = por(t0, t0 + e.get("dura", d), lambda q, i, f: np.full(len(q), pico)); quem = e.get("palavra", e.get("t"))
        elif t == "aproxima":
            if "de" in e: p = achar(W, e["de"]); t0, t1 = p["ini"], achar(W, e["ate"], p["ini"])["fim"]
            else: t0, t1 = e["t0"], e["t1"]
            if t1 - t0 < .8: sys.exit("aproximação curta demais (< 0,8 s): use soco")
            fc = cortes[cena[min(N - 1, max(0, round(t0 * fps)))] + 1] / fps
            if fc < t1 and fc - t0 < .8: print(f"AVISO aproxima {e.get('de', t0)}: a cena troca {fc - t0:.1f}s depois, sem tempo de aproximar; pulei"); continue

            def rampa(q, i, f):
                x = (q - i) / max(1, f - i); return 1 + (pico - 1) * np.clip(x * x * (3 - 2 * x), 0, 1)
            i, f = por(t0, t1, rampa); quem = e.get("de", t0)
        else:
            ps, u = [], 0.0
            for x in e["palavras"]: p = achar(W, x, u); ps.append(p); u = p["fim"]
            i0 = None
            for k, p in enumerate(ps):
                fim = ps[k + 1]["ini"] if k + 1 < len(ps) else p["fim"] + .3; g = min(a.max, 1 + (pico - 1) * (k + 1))
                i, f = por(p["ini"] - 1 / fps, fim, lambda q, i, f: np.full(len(q), g)); i0 = i if i0 is None else i0
            i = i0; quem = ",".join(e["palavras"])
        print(f"{t:9s} {quem}: {i / fps:.2f}s a {f / fps:.2f}s, zoom {z[i:f].max():.2f}")
    if (parte := (z > 1.001).mean()) > .5: print(f"AVISO: {parte:.0%} do vídeo com zoom; quando tudo tem ênfase, nada tem")
    foco = {}
    if a.foco: fx, fy = map(float, a.foco.split(",")); foco = {c: (fx, fy) for c in set(cena)}
    det = cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_frontalface_default.xml")
    D = subprocess.Popen(["ffmpeg", "-v", "error", "-nostdin", "-i", a.video, "-map", "0:v:0", "-vf", f"fps={taxa},scale=in_color_matrix=bt709:flags=accurate_rnd+full_chroma_int,format=bgr24", "-f", "rawvideo", "-"], stdout=subprocess.PIPE)
    E = subprocess.Popen(["ffmpeg", "-v", "error", "-nostdin", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{w}x{h}", "-r", taxa, "-i", "-", "-i", a.video, "-map", "0:v", "-map", "1:a?", "-c:a", "copy",
        "-vf", "scale=out_color_matrix=bt709:flags=accurate_rnd+full_chroma_int,format=yuv420p", "-c:v", "libx264", "-crf", str(a.crf), "-preset", "medium", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-movflags", "+faststart", a.saida], stdin=subprocess.PIPE)
    for i in range(N):
        b = D.stdout.read(w * h * 3)
        if len(b) < w * h * 3: break
        if z[i] > 1.0005:
            fr = np.frombuffer(b, np.uint8).reshape(h, w, 3); c = cena[i]
            if c not in foco:                       # um foco por cena: o enquadramento não fica pulando
                k = 480 / max(w, h); g = cv2.cvtColor(cv2.resize(fr, None, fx=k, fy=k), cv2.COLOR_BGR2GRAY)
                r = det.detectMultiScale(g, 1.1, 6, minSize=(40, 40))
                if len(r): x, y, l, m = max(r, key=lambda q: q[2] * q[3]); foco[c] = ((x + l / 2) / k / w, (y + m / 2) / k / h)
                else: foco[c] = (.5, .42); print(f"AVISO: sem rosto na cena em {i / fps:.1f}s, foco no centro alto (confira ou use --foco)")
            fx, fy = foco[c]; s = z[i]
            b = cv2.warpAffine(fr, np.float32([[s, 0, fx * w * (1 - s)], [0, s, fy * h * (1 - s)]]), (w, h), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE).tobytes()
        E.stdin.write(b)
    E.stdin.close(); D.stdout.close(); D.wait()
    if E.wait(): sys.exit("falhou ao gravar")
    print("pronto:", a.saida)


main()
