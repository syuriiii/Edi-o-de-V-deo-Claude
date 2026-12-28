"""Compositor único: planos de câmera (com zoom suave) + fotos + legenda → um encode só, quadro exato.

Imagem: cada plano lê a câmera em (tempo_mestre + offset), aplica a conversão de cor padrão e o zoom
subpixel. Som: vem pronto do mix (mestre) — mesmo número de quadros, então nunca dessincroniza.
"""
import math
import subprocess

import numpy as np
from PIL import Image

from .destaque3d import Destaque3D
from .multicam import tempo_cam
from .fotos import Cartela, Foto, Mural, _afim, _ease, _smooth
from .util import filtro_cor, sonda

SOBRA = 1.25  # a câmera é lida 25% maior que a saída, para o zoom não perder nitidez


def _zoom(pl, k, fps, socos):
    """Zoom do quadro k do plano: base (aberto/fechado), push/pull lento e 'soco' nos destaques."""
    z = pl["zoom"]
    n = max(pl["n"], 1)
    prog = k / n
    if isinstance(z, str):  # "push:1.0-1.08" / "pull:1.1-1.0"
        a, b = [float(v) for v in z.split(":")[1].split("-")]
        val = a + (b - a) * (0.5 - 0.5 * math.cos(math.pi * prog))
    else:
        val = float(z)
    t = (pl["q0"] + k) / fps
    for s in socos:  # soco de zoom: +6% em 0,12 s, volta em 0,35 s
        d = t - s
        if 0 <= d < 0.47:
            val *= 1 + 0.06 * (_ease(d / 0.12) if d < 0.12 else 1 - _ease((d - 0.12) / 0.35))
    return val


def _leitor(cam, src, n, W, H, fps):
    info = sonda(cam["arq"])
    w, h = int(W * SOBRA) // 2 * 2, int(H * SOBRA) // 2 * 2
    vf = (f"{filtro_cor(info)},{cam['ajuste'] + ',' if cam.get('ajuste') else ''}fps={fps},scale={w}:{h}:force_original_aspect_ratio=increase:flags=lanczos,"
          f"crop={w}:{h},format=rgb24")
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-ss", f"{tempo_cam(cam, src):.4f}", "-i", cam["arq"],
                          "-frames:v", str(n), "-vf", vf, "-f", "rawvideo", "-"], stdout=subprocess.PIPE)
    tam = w * h * 3
    ult = None
    for _ in range(n):
        b = p.stdout.read(tam)
        if len(b) == tam:
            ult = np.frombuffer(b, np.uint8).reshape(h, w, 3)
        yield ult if ult is not None else np.zeros((h, w, 3), np.uint8)
    p.stdout.close()
    p.wait()


class Clipe:
    """Clipe pronto (tela do Remotion ou B-roll) lido quadro a quadro, já no tamanho da saída.
    B-roll: push-in lento e, no passado, cor apagada e mais escura (mesma ambiência da galeria).
    Retorna (rgb float, alpha) como Foto/Mural: entra e sai com dissolve suave (nunca seco)."""

    def __init__(self, arq, W, H, fps, n, ss=0.0, broll=False, fase="antes", fade=(0.35, 0.5)):
        self.W, self.H, self.fps, self.n, self.broll = W, H, fps, n, broll
        self.fade = fade
        w, h = (int(W * 1.08) // 2 * 2, int(H * 1.08) // 2 * 2) if broll else (W, H)
        look = ""
        if broll:
            look = ",eq=saturation=0.35:brightness=-0.06:contrast=1.08" if fase == "antes" else ",eq=saturation=0.9"
        vf = f"fps={fps},scale={w}:{h}:force_original_aspect_ratio=increase:flags=lanczos,crop={w}:{h}{look},format=rgb24"
        self.p = subprocess.Popen(["ffmpeg", "-v", "error", "-ss", f"{ss:.3f}", "-i", arq, "-frames:v", str(n), "-vf", vf,
                                   "-f", "rawvideo", "-"], stdout=subprocess.PIPE)
        self.wh, self.ult = (w, h), None

    def quadro(self, k):
        w, h = self.wh
        b = self.p.stdout.read(w * h * 3)
        if len(b) == w * h * 3:
            self.ult = np.frombuffer(b, np.uint8).reshape(h, w, 3)
        fr = self.ult if self.ult is not None else np.zeros((h, w, 3), np.uint8)
        if self.broll:
            fr = np.asarray(_afim(Image.fromarray(fr), self.W, self.H, (self.W / w) * (1.0 + 0.06 * k / max(1, self.n))))
        t, dur = k / self.fps, self.n / self.fps
        a = 1.0 if not self.fade else min(1.0, _smooth(t / self.fade[0]), _smooth((dur - t) / self.fade[1]))
        return fr.astype(np.float32), a

    def fechar(self):
        self.p.stdout.close()
        self.p.wait()


class Transicao:
    """Transição do cliente (luz vazada / queimado de filme sobre preto), somada por cima em modo tela (screen):
    o preto não aparece, só a luz. Centrada no corte."""

    def __init__(self, arq, W, H, fps):
        self.c = Clipe(arq, W, H, fps, 10 ** 6, fade=None)
        self.n = round(float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", arq],
                                            capture_output=True, text=True).stdout or 1) * fps)

    def aplicar(self, out, k):
        tr = self.c.quadro(k)[0]
        return 255 - (255 - out.astype(np.float32)) * (255 - tr) / 255


def renderizar(planos, fotos, mc, W, H, fps, total_quadros, audio, saida, ass=None, socos=(), cfg_cam=None,
               rascunho=False, destaques=(), transicoes=()):
    # ambiência do vídeo inteiro (mesma das telas): vinheta suave + grão de filme leve
    vf = ["vignette=angle=PI/5.5", "noise=alls=4:allf=t"] + ([f"ass={ass}"] if ass else [])
    enc = subprocess.Popen(
        ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(fps),
         "-i", "-", "-i", audio, "-map", "0:v", "-map", "1:a", *(["-vf", ",".join(vf)] if vf else []),
         "-c:v", "libx264", "-preset", "veryfast" if rascunho else "medium", "-crf", "23" if rascunho else "17",
         "-pix_fmt", "yuv420p", "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709",
         "-c:a", "aac", "-b:a", "256k", "-shortest", "-movflags", "+faststart", saida], stdin=subprocess.PIPE)
    centros = (cfg_cam or {}).get("centro", {})
    fotos_ativas = []
    for f in fotos:  # f: {q0, n, arq, fase, estilo}
        fotos_ativas.append(f)
    escritos, ultimo_cam = 0, None
    trans = []
    for t in transicoes:      # {"q": quadro do corte, "arq": clipe}: a transição fica centrada no corte
        b = subprocess.run(["ffmpeg", "-v", "error", "-i", t["arq"], "-vf", f"fps={fps},scale=32:18,format=gray",
                            "-f", "rawvideo", "-"], capture_output=True).stdout
        brilho = np.frombuffer(b, np.uint8).reshape(-1, 18 * 32).mean(1)
        trans.append(dict(t, q0=t["q"] - int(brilho.argmax())))   # o clarão máximo cai exatamente no corte
    trans.sort(key=lambda x: x["q0"])
    ativas = []

    class _Saida:      # todo quadro passa aqui: aplica as transições ativas (pelo nº do quadro na saída)
        def write(self, b):
            while trans and trans[0]["q0"] <= escritos:
                t = trans.pop(0)
                t["obj"] = Transicao(t["arq"], W, H, fps)
                ativas.append(t)
            if ativas:
                fr = np.frombuffer(b, np.uint8).reshape(H, W, 3)
                for t in list(ativas):
                    k = escritos - t["q0"]
                    if k >= t["obj"].n:
                        t["obj"].c.fechar()
                        ativas.remove(t)
                    elif k >= 0:
                        fr = t["obj"].aplicar(fr, k)
                b = np.ascontiguousarray(np.clip(fr, 0, 255).astype(np.uint8)).tobytes()
            enc.stdin.write(b)

        def close(self):
            enc.stdin.close()
    saida_q = _Saida()
    for pl in planos:
        if pl.get("clipe"):          # tela de frase pronta (Remotion): ocupa a tela inteira
            ct = Clipe(pl["clipe"], W, H, fps, pl["n"], fade=None)
            for k in range(pl["n"]):
                out = ct.quadro(k)[0].astype(np.uint8)
                saida_q.write(np.ascontiguousarray(out).tobytes())
                escritos += 1
            ct.fechar()
            continue
        if "cartela" in pl:
            ct = Cartela(pl["cartela"], W, H, fps, pl["n"] / fps, ultimo_cam, pl.get("fundo"))
            for k in range(pl["n"]):
                out = ct.quadro(k)
                saida_q.write(np.ascontiguousarray(out).tobytes())
                escritos += 1
            continue
        cam = mc["fontes"][pl["fonte"]] if pl.get("fonte") else mc["cameras"][pl["cam"]]
        cx, cy = centros.get(str(pl["cam"]), [0.5, 0.5])
        for k, fr in enumerate(_leitor(cam, pl["src"], pl["n"], W, H, fps)):
            q = pl["q0"] + k
            z = _zoom(pl, k, fps, socos)
            m = 0.5 / max(z, 1.0)                     # metade da janela visível (fração da imagem)
            img = _afim(Image.fromarray(fr), W, H, z / SOBRA, min(max(cx, m), 1 - m), min(max(cy, m), 1 - m))
            ultimo_cam = img
            rgb = None
            arr = None
            for d in destaques:   # destaque atrás dele, saindo em 3D (pessoa sempre na frente)
                if d["q0"] <= q < d["q0"] + d["n"]:
                    if "obj" not in d:
                        d["obj"] = Destaque3D(d["linhas"], W, H, fps, d["n"])
                    arr = d["obj"].aplicar(np.asarray(img) if arr is None else arr, q - d["q0"])
                elif "obj" in d and q >= d["q0"] + d["n"]:
                    del d["obj"]
            if arr is not None:
                img = Image.fromarray(arr)
            for f in fotos_ativas:
                if f["q0"] <= q < f["q0"] + f["n"]:
                    if "obj" not in f and f.get("clipe"):
                        f["obj"] = Clipe(f["clipe"], W, H, fps, f["n"], f.get("ss", 0.0), f.get("broll", False), f.get("fase", "antes"))
                    if "obj" not in f:
                        f["obj"] = (Mural([f["arq"], *f.get("vizinhas", [])], W, H, fps, f["n"] / fps, f["q0"], f.get("fundo"))
                                    if f.get("estilo") == "mural" else
                                    Foto(f["arq"], W, H, fps, f["n"] / fps, f.get("fase", "depois"), f.get("estilo"), f.get("fundo")))
                    fo, a = f["obj"].quadro(q - f["q0"])
                    base = np.asarray(img, np.float32) if rgb is None else rgb
                    rgb = base * (1 - a) + fo * a
                elif "obj" in f and q >= f["q0"] + f["n"]:
                    if hasattr(f["obj"], "fechar"):
                        f["obj"].fechar()
                    del f["obj"]
            out = np.asarray(img) if rgb is None else rgb.astype(np.uint8)
            saida_q.write(np.ascontiguousarray(out).tobytes())
            escritos += 1
    while escritos < total_quadros:  # nunca deveria acontecer; garante duração = áudio
        saida_q.write(np.ascontiguousarray(out).tobytes())
        escritos += 1
    saida_q.close()
    if enc.wait():
        raise RuntimeError("encode falhou")
    return saida
