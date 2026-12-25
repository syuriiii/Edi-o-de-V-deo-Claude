#!/usr/bin/env python3
"""LEGENDA SIN SEGUROS — mesmo modelo de legenda da TAC (CapCut), com a cor da Sin (vertical 9:16).

Legenda de fala: fonte Staatliches, CAIXA ALTA, branca com contorno escuro + sombra suave,
caixinha AMARELA #EBD84D arredondada (a palavra dentro dela fica PRETA) que desliza e muda de largura palavra por palavra (0,10 s).
1 a 3 palavras por vez, posição fixa (centralizada, 78% da altura). Mantém "?" e "!" no fim da palavra.
Some sozinha nos destaques, motions e assinatura (--edicao roteiro.json).
Aplicar por ÚLTIMO, no vídeo que já saiu do Remotion (motions, B-roll, música e assinatura).

Uso:
  python3 legendar.py edit/out/edit.mp4 --palavras final/palavras.json --saida final/SIN_<tema>.mp4 \
      --edicao edit/src/roteiro.json [--sem-legenda 16.88-24.64] [--corrigir "sim=Sin"] [--so-frames 1.5,5,13]
  --palavras: tempos remapeados pelos cortes (scripts/mapear_palavras.py). Sem ele, transcreve o vídeo.
  --so-frames: gera só PNGs de conferência (rápido), na pasta <saida>_frames/.
  Também aceita o formato antigo: python3 legendar.py config.json
Dependências: ffmpeg, Python 3.10+, numpy, pillow, faster-whisper.
"""
import json
import os
import re
import subprocess
import sys
import tempfile
import unicodedata
import wave

import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont

AQUI = os.path.dirname(os.path.abspath(__file__))
STAAT = os.path.join(AQUI, "..", "fontes", "Staatliches-Regular.ttf")

W, H, FPS, SR = 1080, 1920, 30, 48000
S = W / 720.0  # medidas tiradas da referência em 720x1280

# ------------------------------------------------------------------ ESTILO (medido na referência)
ESTILO = {
    "leg_caixa": (0xEB, 0xD8, 0x4D),  # AMARELO SIN da caixinha #EBD84D (cor enviada pelo cliente)
    "leg_cap": 27 * S,                 # altura da letra maiúscula (40 px em 1080)
    "leg_track": 0.06,                 # espaçamento entre letras (fração do tamanho da fonte)
    "leg_negrito": 0.008,              # engrossar a fonte (fração do tamanho)
    "leg_y": 1001 * S,                 # centro vertical da linha (78% da altura)
    "leg_y_baixo": 1076 * S,           # durante motion, destaque e assinatura
    "leg_pad_x": 10 * S, "leg_pad_top": 13 * S, "leg_pad_bot": 11 * S, "leg_raio": 6 * S,  # caixinha
    "leg_desliza": 0.10,               # segundos para a caixinha ir de uma palavra à outra
    "leg_max_palavras": 3, "leg_max_chars": 16,
}


def norm(t):
    t = unicodedata.normalize("NFKD", t.lower())
    t = "".join(c for c in t if not unicodedata.combining(c))
    return re.sub(r"[^a-z0-9]+", "", t)


def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode:
        raise SystemExit("falhou: " + " ".join(cmd) + "\n" + r.stderr[-2500:])
    return r.stdout


def ease_out(x):
    x = min(1, max(0, x))
    return 1 - (1 - x) ** 3


_fcache = {}


def fonte(path, size):
    k = (path, int(size))
    if k not in _fcache:
        _fcache[k] = ImageFont.truetype(path, int(size))
    return _fcache[k]


def cap_ratio(path):
    f = fonte(path, 200)
    b = f.getbbox("H")
    return (b[3] - b[1]) / 200.0


def linha_glifos(texto, path, size, track, negrito):
    """Renderiza cada letra separada (para animar letra a letra). Retorna lista de
    (img_L, x, y_top_rel_baseline) e largura/altura da maiúscula."""
    f = fonte(path, size)
    sw = max(0, int(round(size * negrito)))
    asc = f.getmetrics()[0]
    glifos, x = [], 0.0
    for ch in texto:
        adv = f.getlength(ch)
        if ch != " ":
            pad = sw + 4
            box = f.getbbox(ch)
            im = Image.new("L", (int(box[2] - box[0] + 2 * pad + 2), int(box[3] - box[1] + 2 * pad + 2)), 0)
            ImageDraw.Draw(im).text((pad - box[0], pad - box[1]), ch, font=f, fill=255,
                                    stroke_width=sw, stroke_fill=255)
            glifos.append({"im": im, "x": x + box[0] - pad, "y": box[1] - pad - asc, "ch": ch})
        x += adv + size * track
    largura = x - size * track
    return glifos, largura


def sombra(alpha, raio, opac, off=(0, 0), dilata=0):
    a = alpha
    if dilata:
        a = a.filter(ImageFilter.MaxFilter(dilata * 2 + 1))
    a = a.filter(ImageFilter.GaussianBlur(raio))
    a = a.point(lambda v: int(v * opac))
    return a, off


class Legendas:
    def __init__(self, palavras, bloqueios, correcoes, baixo=()):
        E = ESTILO
        self.size = E["leg_cap"] / cap_ratio(STAAT)
        ws = []
        for w in palavras:
            t = correcoes.get(w["w"].strip(".,!?;:").lower(), w["w"])
            t = t.strip().strip(",.;:…").lstrip("!?¿¡").upper()  # mantém ? e ! no fim (pedido do cliente)
            t = t.rstrip("!?") + ("?" if w["w"].rstrip().endswith("?") else "!" if w["w"].rstrip().endswith("!") else "")
            if t:
                ws.append(dict(w, txt=t, pont=w["w"][-1:] in ".,!?;:…"))
        # palavras que estão dentro de um destaque não aparecem na legenda de fala
        # (só as que o destaque mostra: as outras continuam na legenda; ela nunca some com alguém falando)
        def limpa(x): return re.sub(r"[^\w]", "", x.lower())
        def coberta(w):
            m = (w["ini"] + w["fim"]) / 2
            return any(a - 0.15 <= m <= b and (txt is None or limpa(w["w"]) in txt or limpa(w["txt"]) in txt) for a, b, txt in bloqueios)
        ws = [dict(w, some=coberta(w)) for w in ws]
        LIG = {"E", "O", "A", "OS", "AS", "DE", "DO", "DA", "UM", "UMA", "QUE", "EM", "NO", "NA"}
        for p, w, q in zip(ws, ws[1:], ws[2:]):      # "A" sozinho no meio do destaque não vira legenda solta
            if not w["some"] and w["txt"] in LIG and p["some"] and q["some"]: w["some"] = True; print("letra solta escondida:", w["txt"], round(w["ini"], 2))
        self.baixo = baixo   # motions, destaques e assinatura: a legenda desce para não encostar
        grupos, g = [], []
        for w in ws:
            if w["some"]:
                if g: grupos.append(g); g = []
                continue
            if g:
                txt = " ".join(x["txt"] for x in g + [w])
                if (len(g) >= E["leg_max_palavras"] or len(txt) > E["leg_max_chars"] or (g[-1]["pont"] and len(" ".join(x["txt"] for x in g)) > 2)
                        or w["ini"] - g[-1]["fim"] > 0.40):
                    grupos.append(g); g = []
            g.append(w)
        if g:
            grupos.append(g)
        # legenda não termina em conectivo solto ("ESCALDA PÉS E" → "ESCALDA PÉS" / "E O NOSSO")
        CONECT = {"E", "O", "A", "OS", "AS", "DE", "DO", "DA", "UM", "UMA", "COM", "QUE", "EM", "NO", "NA", "POR", "PARA"}
        for i in range(len(grupos) - 1):
            g, h = grupos[i], grupos[i + 1]
            while len(g) > 1 and g[-1]["txt"] in CONECT and not g[-1]["pont"] and h[0]["ini"] - g[-1]["fim"] < 0.4 and \
                    len(h) < E["leg_max_palavras"] and \
                    len(" ".join(x["txt"] for x in [g[-1]] + h)) <= E["leg_max_chars"] + 2:
                if g[-2]["fim"] - g[0]["ini"] < 0.35: break   # não deixa palavra sozinha piscando ("ANTES")
                h.insert(0, g.pop())
        # nenhum grupo pisca: menos de 0,4 s na tela junta com o vizinho da mesma frase
        junto = lambda p, q: q[0]["ini"] - p[-1]["fim"] < 0.35 and not p[-1]["pont"] and len(" ".join(x["txt"] for x in p + q)) <= 24 \
            and not any(w["some"] and p[-1]["fim"] - .01 <= w["ini"] < q[0]["ini"] for w in ws)
        i = 0
        while i < len(grupos):
            g = grupos[i]; prox = grupos[i + 1][0]["ini"] if i + 1 < len(grupos) else 1e9
            if min(prox, g[-1]["fim"] + .2) - g[0]["ini"] < 0.4:
                if i + 1 < len(grupos) and junto(g, grupos[i + 1]): grupos[i] = g + grupos.pop(i + 1); continue
                if i and junto(grupos[i - 1], g): grupos[i - 1] += grupos.pop(i); continue
            i += 1
        self.grupos = []
        for i, g in enumerate(grupos):
            fim = g[-1]["fim"] + 0.45
            if i + 1 < len(grupos):
                fim = min(fim, max(g[-1]["fim"], grupos[i + 1][0]["ini"] - 0.10))
            fim = max(fim, g[-1]["fim"])
            for b0, b1, _ in bloqueios:  # sai quando um destaque entra, mas nunca antes de a palavra terminar
                if g[0]["ini"] < b0 < fim:
                    fim = max(b0, g[-1]["fim"])
            ini = max(self.grupos[-1]["fim"] if self.grupos else 0, g[0]["ini"] - 0.10)   # entra um tiquinho antes da voz
            self.grupos.append({"ws": g, "ini": ini, "fim": fim, "img": None, "baixo": any(a <= (g[0]["ini"] + g[-1]["fim"]) / 2 <= b for a, b in baixo)})

    def _render(self, gr):
        E = ESTILO
        size = self.size
        partes, x = [], 0.0
        space = fonte(STAAT, size).getlength(" ") + size * E["leg_track"]
        for w in gr["ws"]:
            gl, lw = linha_glifos(w["txt"], STAAT, size, E["leg_track"], E["leg_negrito"])
            partes.append((gl, x, lw))
            x += lw + space
        total = x - space
        cap = E["leg_cap"]
        pad = int(40 * S)
        Wd, Hd = int(total + 2 * pad), int(cap + 2 * pad)
        alpha = Image.new("L", (Wd, Hd), 0)
        caixas = []
        for gl, x0, lw in partes:
            for g in gl:
                # y: topo da maiúscula = pad
                alpha.paste(255, (int(round(pad + x0 + g["x"])), int(round(pad + cap + g["y"]))), g["im"])
            caixas.append((pad + x0, lw))
        sh, _ = sombra(alpha, 0.9 * S, 1.0, dilata=int(round(2.2 * S)))   # contorno escuro nítido
        sh2, _ = sombra(alpha, 4 * S, 0.60, dilata=int(round(1 * S)))     # sombra suave
        branco = Image.new("RGBA", (Wd, Hd), (255, 255, 255, 0)); branco.putalpha(alpha)
        sombra_img = Image.new("RGBA", (Wd, Hd), (0, 0, 0, 0))
        sombra_img.putalpha(sh)
        s2 = Image.new("RGBA", (Wd, Hd), (0, 0, 0, 0)); s2.putalpha(sh2)
        gr["img_texto"] = (branco, sombra_img, s2)
        gr["caixas"] = caixas
        gr["ox"] = W / 2 - pad - total / 2
        gr["oy"] = (E["leg_y_baixo"] if gr["baixo"] else E["leg_y"]) - cap / 2 - pad
        gr["pad"] = pad

    def desenhar(self, layer, t):
        E = ESTILO
        for gr in self.grupos:
            if not (gr["ini"] <= t < gr["fim"]):
                continue
            if gr["img"] is None:
                self._render(gr); gr["img"] = True
            ws = gr["ws"]
            k = max([i for i, w in enumerate(ws) if w["ini"] <= t] or [0])
            x_alvo, w_alvo = gr["caixas"][k]
            if k > 0:
                prog = ease_out((t - ws[k]["ini"]) / E["leg_desliza"])
                xa, wa = gr["caixas"][k - 1]
                x_alvo, w_alvo = xa + (x_alvo - xa) * prog, wa + (w_alvo - wa) * prog
            ox, oy, pad = gr["ox"], gr["oy"], gr["pad"]
            cap = E["leg_cap"]
            d = ImageDraw.Draw(layer)
            x0 = ox + x_alvo - E["leg_pad_x"]; x1 = ox + x_alvo + w_alvo + E["leg_pad_x"]
            y0 = oy + pad - E["leg_pad_top"]; y1 = oy + pad + cap + E["leg_pad_bot"]
            branco, sh, s2 = gr["img_texto"]
            # igual ao CapCut: a caixinha passa ATRÁS; a letra fica sempre branca, com contorno e sombra
            d.rounded_rectangle([x0, y0, x1, y1], radius=E["leg_raio"], fill=E["leg_caixa"] + (255,))
            layer.alpha_composite(s2, (int(ox + 2 * S), int(oy + 2.5 * S)))
            layer.alpha_composite(sh, (int(ox + 0.4 * S), int(oy + 0.8 * S)))
            layer.alpha_composite(branco, (int(ox), int(oy)))


def transcrever(video, tmp, modelo="large-v3-turbo", roteiro=""):
    from faster_whisper import WhisperModel
    wav = os.path.join(tmp, "a16k.wav")
    run(["ffmpeg", "-y", "-v", "error", "-i", video, "-ac", "1", "-ar", "16000", wav])
    with wave.open(wav) as wf:
        a = np.frombuffer(wf.readframes(wf.getnframes()), np.int16).astype(np.float32) / 32768
    m = WhisperModel(modelo, device="cpu", compute_type="int8", cpu_threads=os.cpu_count() or 4)
    segs, _ = m.transcribe(a, language="pt", word_timestamps=True, initial_prompt=roteiro or None,
                           condition_on_previous_text=False, beam_size=5, vad_filter=False)
    return [{"w": w.word.strip(), "ini": w.start, "fim": w.end}
            for s in segs for w in (s.words or []) if w.word.strip()]


def ler_args():
    if len(sys.argv) == 2 and sys.argv[1].endswith(".json"):
        C = json.load(open(sys.argv[1]))
        os.chdir(os.path.dirname(os.path.abspath(sys.argv[1])))
        return C
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("video")
    ap.add_argument("--saida", required=True)
    ap.add_argument("--palavras")
    ap.add_argument("--sem-legenda", default="", help="trechos extras sem legenda: ini-fim,ini-fim")
    ap.add_argument("--edicao", help="roteiro.json do Remotion: tira a legenda dos destaques, motions e assinatura")
    ap.add_argument("--corrigir", action="append", default=[], help='"palavra=GRAFIA" (ex.: sim=Sin)')
    ap.add_argument("--roteiro", default="", help="texto do roteiro para ajudar a transcrição")
    ap.add_argument("--so-frames", default="")
    a = ap.parse_args()
    C = {"video": a.video, "saida": a.saida, "palavras": a.palavras, "roteiro": a.roteiro,
         "correcoes": dict(x.split("=", 1) for x in a.corrigir),
         "baixo": [], "sem_legenda": [[float(v) for v in x.split("-")] for x in a.sem_legenda.split(",") if x],
         "so_frames": [float(x) for x in a.so_frames.split(",") if x]}
    if a.edicao:
        R = json.load(open(a.edicao))
        for i in R["itens"]:
            if i["t"] == "destaque":
                txt = {re.sub(r"[^\w]", "", p.lower()) for l in i["linhas"] for p in l["txt"].split()}
                C["sem_legenda"].append([i["de"], i["ate"], txt]); C["baixo"].append([i["de"], i["ate"]])
            elif i["t"] not in ("pill", "broll", "zoom", "corte", "split"):   # motion: a legenda continua, só desce
                C["baixo"].append([i["de"] - 0.24, i["ate"] + 0.30])
        C["baixo"].append([R["base_dur"] - 0.24, 9999])
    return C


def compor(fr, leg, t):
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    leg.desenhar(layer, t)
    bb = layer.getbbox()
    if bb:
        fr = np.array(fr)
        Lr = np.asarray(layer.crop(bb), np.float32)
        a = Lr[..., 3:4] / 255
        reg = fr[bb[1]:bb[3], bb[0]:bb[2]].astype(np.float32)
        fr[bb[1]:bb[3], bb[0]:bb[2]] = (reg * (1 - a) + Lr[..., :3] * a).astype(np.uint8)
    return fr


def main():
    C = ler_args()
    tmp = tempfile.mkdtemp(prefix="legenda_")
    base = os.path.join(tmp, "base.mp4")
    global FPS   # mantém o fps do vídeo (24 fica 24)
    n, q = run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=r_frame_rate", "-of", "csv=p=0", C["video"]]).strip().rstrip(",").split("/")
    FPS = round(int(n) / int(q))
    ar = W / H
    run(["ffmpeg", "-y", "-v", "error", "-i", C["video"], "-vf",
         f"crop='min(iw,ih*{ar})':'min(ih,iw/{ar})',scale={W}:{H}:flags=lanczos,setsar=1,fps={FPS},format=yuv420p",
         "-c:v", "libx264", "-preset", "fast", "-crf", "14", "-c:a", "aac", "-b:a", "256k", base])
    dur = float(run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", base]))
    if C.get("palavras"):
        palavras = json.load(open(C["palavras"]))
        palavras = palavras["palavras"] if isinstance(palavras, dict) else palavras   # editar.py grava {"palavras": [...]}
    else:
        print("transcrevendo (tempo exato de cada palavra)...", flush=True)
        palavras = transcrever(base, tmp, C.get("modelo", "large-v3-turbo"), C.get("roteiro", ""))
    print("   " + " ".join(w["w"] for w in palavras), flush=True)
    # trechos sem legenda (ex.: onde entra outro texto): [[ini, fim], ...]
    bloqueios = [(x[0], x[1], x[2] if len(x) > 2 else None) for x in C.get("sem_legenda", [])]
    leg = Legendas(palavras, bloqueios, {k.lower(): v for k, v in C.get("correcoes", {}).items()}, C.get("baixo", []))
    # conferência: toda palavra está na legenda ou num destaque
    na = {round(w["ini"], 3) for g in leg.grupos for w in g["ws"]}
    print("na legenda:", len(na), "| no destaque:", len(palavras) - len(na), "| grupo mais curto: %.2fs" % min(g["fim"] - g["ini"] for g in leg.grupos), flush=True)
    curtos = [(" ".join(w["txt"] for w in g["ws"]), round(g["ini"], 2), round(g["fim"] - g["ini"], 2)) for g in leg.grupos if g["fim"] - g["ini"] < 0.3]
    if curtos: print("piscam rápido (ajustar o destaque vizinho):", curtos)

    if C.get("so_frames"):
        pasta = os.path.splitext(C.get("saida", "saida"))[0] + "_frames"
        os.makedirs(pasta, exist_ok=True)
        for t in C["so_frames"]:
            b = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t:.3f}", "-i", base, "-frames:v", "1",
                                "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
            fr = np.frombuffer(b[:W * H * 3], np.uint8).reshape(H, W, 3)
            dest = os.path.join(pasta, f"t{t:05.2f}.png")
            Image.fromarray(compor(fr, leg, t)).save(dest)
            print("  ", dest)
        return

    print("renderizando...", flush=True)
    saida = C.get("saida", "saida_legendada.mp4")
    dec = subprocess.Popen(["ffmpeg", "-v", "error", "-i", base, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                           stdout=subprocess.PIPE)
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                            "-r", str(FPS), "-i", "-", "-i", base, "-map", "0:v", "-map", "1:a?",
                            "-c:v", "libx264", "-preset", "slow", "-crf", "15", "-pix_fmt", "yuv420p", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
                            "-c:a", "copy", "-shortest", "-movflags", "+faststart", saida], stdin=subprocess.PIPE)
    for k in range(int(dur * FPS)):
        b = dec.stdout.read(W * H * 3)
        if len(b) < W * H * 3:
            break
        fr = compor(np.frombuffer(b, np.uint8).reshape(H, W, 3), leg, k / FPS)
        enc.stdin.write(np.ascontiguousarray(fr).tobytes())
    enc.stdin.close(); enc.wait(); dec.stdout.close(); dec.kill(); dec.wait()
    # legenda também em .srt
    def st(x):
        ms = int(round(x * 1000)); h, ms = divmod(ms, 3600000); m, ms = divmod(ms, 60000); s, ms = divmod(ms, 1000)
        return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"
    open(os.path.splitext(saida)[0] + ".srt", "w").write("\n".join(
        f"{n}\n{st(g['ini'])} --> {st(g['fim'])}\n{' '.join(w['txt'] for w in g['ws'])}\n"
        for n, g in enumerate(leg.grupos, 1)))
    print(f"PRONTO: {saida}")


if __name__ == "__main__":
    main()
