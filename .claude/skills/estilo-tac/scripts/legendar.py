#!/usr/bin/env python3
"""LEGENDA TAC — modelo de legenda do CapCut aprovado para a TAC Saúde e Seguros (vertical 9:16).

Legenda de fala: fonte Staatliches, CAIXA ALTA, branca com contorno escuro + sombra suave,
caixinha ROXA TAC #502382 arredondada que desliza e muda de largura palavra por palavra (0,10 s).
1 a 3 palavras por vez, posição fixa (centralizada, 78% da altura). Mantém "?" e "!" no fim da palavra.
Some nos trechos de motion e na assinatura TAC (--sem-legenda).
Aplicar por ÚLTIMO, no vídeo que já saiu do Remotion (motions, B-roll, música e assinatura).

Uso:
  python3 legendar.py edit/out/edit.mp4 --palavras final/palavras.json --saida final/TAC_<tema>.mp4 \
      --sem-legenda 16.88-24.64,26.02-99 [--corrigir "taki=TAC"] [--so-frames 1.5,5,13]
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
from PIL import Image, ImageDraw, ImageFilter, ImageFont

AQUI = os.path.dirname(os.path.abspath(__file__))
STAAT = os.path.join(AQUI, "..", "fontes", "Staatliches-Regular.ttf")

W, H, FPS, SR = 1080, 1920, 30, 48000
S = W / 720.0  # medidas tiradas da referência em 720x1280

# ------------------------------------------------------------------ ESTILO (medido na referência)
ESTILO = {
    "leg_roxo": (0x50, 0x23, 0x82),   # ROXO TAC da caixinha  #502382 (cor base do cliente)
    "leg_cap": 27 * S,                 # altura da letra maiúscula (40 px em 1080)
    "leg_track": 0.06,                 # espaçamento entre letras (fração do tamanho da fonte)
    "leg_negrito": 0.008,              # engrossar a fonte (fração do tamanho)
    "leg_y": 1001 * S,                 # centro vertical da linha (78% da altura)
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
    def __init__(self, palavras, bloqueios, correcoes):
        E = ESTILO
        self.size = E["leg_cap"] / cap_ratio(STAAT)
        ws = []
        for i, w in enumerate(palavras):
            t = correcoes.get(w["w"].strip(".,!?;:").lower(), w["w"])
            t = t.strip().strip(",.;:…").lstrip("!?¿¡").upper()  # mantém ? e ! no fim (pedido do cliente)
            t = t.rstrip("!?") + ("?" if w["w"].rstrip().endswith("?") else "!" if w["w"].rstrip().endswith("!") else "")
            if t:
                ws.append(dict(w, txt=t, pont=w["w"][-1:] in ".,!?;:…", i=i))
        # Fala do MEIO de um motion fica sem legenda (o motion ocupa a tela). Mas a fala do FINAL do motion
        # (ainda sendo dita quando ele sai, ou dita nos últimos 0,5 s dele) não pode sumir: ela entra na legenda
        # assim que o motion some, começando por essa palavra. O CTA final (<ini>-99) continua sem legenda.
        def escondida(w):
            for a, b in bloqueios:
                if a - 0.02 <= (w["ini"] + w["fim"]) / 2 <= b:
                    return b >= 90 or w["fim"] <= b - 0.5
            return False
        ws = [w for w in ws if not escondida(w)]
        grupos, g = [], []
        for w in ws:
            if g:
                txt = " ".join(x["txt"] for x in g + [w])
                if (len(g) >= E["leg_max_palavras"] or len(txt) > E["leg_max_chars"] or g[-1]["pont"]
                        or w["i"] != g[-1]["i"] + 1          # trecho escondido no meio: legenda nova
                        or w["ini"] - g[-1]["fim"] > 0.40):
                    grupos.append(g); g = []
            g.append(w)
        if g:
            grupos.append(g)
        # legenda não termina em conectivo solto ("ESCALDA PÉS E" → "ESCALDA PÉS" / "E O NOSSO")
        CONECT = {"E", "O", "A", "OS", "AS", "DE", "DO", "DA", "UM", "UMA", "COM", "QUE", "EM", "NO", "NA", "POR", "PARA"}
        for i in range(len(grupos) - 1):
            g, h = grupos[i], grupos[i + 1]
            while len(g) > 1 and g[-1]["txt"] in CONECT and not g[-1]["pont"] and \
                    len(h) < E["leg_max_palavras"] and \
                    len(" ".join(x["txt"] for x in [g[-1]] + h)) <= E["leg_max_chars"] + 2:
                h.insert(0, g.pop())
        # ---- tempo de cada legenda: nunca junto com motion, e nenhuma fala do fim do motion perdida
        blq = sorted((max(0.0, b0), b1) for b0, b1 in bloqueios)
        livres, t0 = [], 0.0
        for b0, b1 in blq:
            if b0 > t0:
                livres.append((t0, b0))
            t0 = max(t0, b1)
        livres.append((t0, 1e9))
        por_janela = {}
        for g in grupos:
            ini = g[0]["ini"]
            j = next((k for k, (f0, f1) in enumerate(livres) if ini < f1), len(livres) - 1)
            por_janela.setdefault(j, []).append(g)
        self.grupos = []
        for j, gs in sorted(por_janela.items()):
            f0, f1 = livres[j]
            nat = [max(g[0]["ini"], f0) for g in gs]
            minimo = min(0.40, (f1 - nat[0]) / len(gs)) if f1 < 1e8 else 0.40
            ini = []
            for k, n in enumerate(nat):
                ini.append(n if k == 0 else max(n, ini[-1] + minimo))
            for k in range(len(ini) - 1, -1, -1):
                lim = (f1 if k == len(ini) - 1 else ini[k + 1]) - minimo
                ini[k] = max(f0, min(ini[k], lim))
            for k, g in enumerate(gs):
                fim = max(g[-1]["fim"] + 0.45, ini[k] + minimo)
                if k + 1 < len(gs):
                    fim = min(fim, ini[k + 1])
                fim = min(fim, f1)
                self.grupos.append({"ws": g, "ini": ini[k], "fim": fim, "img": None})
        juntos = [f'{gr["ini"]:.2f}' for gr in self.grupos for b0, b1 in bloqueios
                  if gr["ini"] < b1 - 0.01 and gr["fim"] > b0 + 0.01]
        curtas = [" ".join(x["txt"] for x in gr["ws"]) for gr in self.grupos if gr["fim"] - gr["ini"] < 0.25]
        print("legenda: " + ("ATENÇÃO, junto com motion em " + ", ".join(juntos) if juntos else "nunca junto com motion ✅")
              + (" | aviso, legendas rápidas (<0,25 s): " + ", ".join(curtas) if curtas else ""), flush=True)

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
        sh, _ = sombra(alpha, 0.9 * S, 1.0, dilata=int(round(1.6 * S)))   # contorno escuro nítido
        sh2, _ = sombra(alpha, 4 * S, 0.60, dilata=int(round(1 * S)))     # sombra suave
        branco = Image.new("RGBA", (Wd, Hd), (255, 255, 255, 0)); branco.putalpha(alpha)
        sombra_img = Image.new("RGBA", (Wd, Hd), (0, 0, 0, 0))
        sombra_img.putalpha(sh)
        s2 = Image.new("RGBA", (Wd, Hd), (0, 0, 0, 0)); s2.putalpha(sh2)
        gr["img_texto"] = (branco, sombra_img, s2)
        gr["caixas"] = caixas
        gr["ox"] = W / 2 - pad - total / 2
        gr["oy"] = E["leg_y"] - cap / 2 - pad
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
            layer.alpha_composite(s2, (int(ox + 2 * S), int(oy + 2.5 * S)))
            d.rounded_rectangle([x0, y0, x1, y1], radius=E["leg_raio"], fill=E["leg_roxo"] + (255,))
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
    ap.add_argument("--sem-legenda", default="", help="trechos sem legenda: ini-fim,ini-fim (motions e final TAC)")
    ap.add_argument("--corrigir", action="append", default=[], help='"palavra=GRAFIA" (ex.: taki=TAC)')
    ap.add_argument("--roteiro", default="", help="texto do roteiro para ajudar a transcrição")
    ap.add_argument("--so-frames", default="")
    ap.add_argument("--projeto", default="", help="pasta do projeto (para a trava da decupagem; senão é achada pelo caminho do vídeo)")
    a = ap.parse_args()
    C = {"video": a.video, "saida": a.saida, "palavras": a.palavras, "roteiro": a.roteiro,
         "correcoes": dict(x.split("=", 1) for x in a.corrigir),
         "sem_legenda": [[float(v) for v in x.split("-")] for x in a.sem_legenda.split(",") if x],
         "so_frames": [float(x) for x in a.so_frames.split(",") if x], "projeto": a.projeto}
    return C


def trava_decupagem(C):
    """Render final só com a decupagem liberada (skill decupagem-profissional: alertas corrigidos/justificados + folha olhada)."""
    P = C.get("projeto") or ""
    if not P:
        d = os.path.dirname(os.path.abspath(C["video"]))
        for _ in range(5):
            if os.path.exists(os.path.join(d, "final", "decupado.mp4")):
                P = d
                break
            d = os.path.dirname(d)
    if not P:
        sys.exit("TRAVA: não achei o projeto (final/decupado.mp4) pelo caminho do vídeo — passe --projeto ~/projetos/<nome>")
    lib = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))),
                       "decupagem-profissional", "scripts", "liberar_decupagem.py")
    if subprocess.run([sys.executable, lib, P]).returncode != 0:
        sys.exit(1)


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
    if not C.get("so_frames"):
        trava_decupagem(C)
    tmp = tempfile.mkdtemp(prefix="legenda_")
    base = os.path.join(tmp, "base.mp4")
    ar = W / H
    run(["ffmpeg", "-y", "-v", "error", "-i", C["video"], "-vf",
         f"crop='min(iw,ih*{ar})':'min(ih,iw/{ar})',scale={W}:{H}:flags=lanczos,setsar=1,fps={FPS},format=yuv420p",
         "-c:v", "libx264", "-preset", "fast", "-crf", "14", "-c:a", "aac", "-b:a", "256k", base])
    dur = float(run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", base]))
    if C.get("palavras"):
        palavras = json.load(open(C["palavras"]))
    else:
        print("transcrevendo (tempo exato de cada palavra)...", flush=True)
        palavras = transcrever(base, tmp, C.get("modelo", "large-v3-turbo"), C.get("roteiro", ""))
    print("   " + " ".join(w["w"] for w in palavras), flush=True)
    # trechos sem legenda (ex.: onde entra outro texto): [[ini, fim], ...]
    bloqueios = [tuple(x) for x in C.get("sem_legenda", [])]
    leg = Legendas(palavras, bloqueios, {k.lower(): v for k, v in C.get("correcoes", {}).items()})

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
