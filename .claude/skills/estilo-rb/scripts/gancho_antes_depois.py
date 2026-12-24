#!/usr/bin/env python3
"""Gancho ANTES/DEPOIS: tela dividida (antes em cima, depois embaixo), linha branca no meio, aproximação lenta e os letreiros
entrando do desfoque. Aprovado nos vídeos de cílios e sobrancelha da Studio RB.

  gancho_antes_depois.py --antes sdr/A.mp4:2.6:0:900:960 --depois sdr/B.mp4:18.5:30:790:864:0.52 --dur 3.96 --saida gancho.mp4
  gancho_antes_depois.py ... --quadros 0.3,1.3,2.5,3.8     (só os PNGs, para conferir)

take = arquivo:início_s:x:y:largura[:velocidade]   (recorte 9:8 no vídeo 1080x1920; velocidade 0.52 = câmera lenta)
"""
import argparse, os, subprocess, tempfile
from PIL import Image, ImageDraw, ImageFilter, ImageFont

FPS, W, H, MEIO = 30, 1080, 1920, 960
FONTE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "fontes", "Montserrat-ExtraBold.ttf")


def take(txt):
    p = txt.rsplit(":", 5) if txt.count(":") >= 5 else txt.rsplit(":", 4)
    arq, ini, x, y, larg = p[0], float(p[1]), int(p[2]), int(p[3]), int(p[4])
    return {"arq": arq, "ini": ini, "x": x, "y": y, "w": larg // 2 * 2, "h": int(larg * MEIO / W) // 2 * 2, "vel": float(p[5]) if len(p) > 5 else 1.0}


def letreiro(txt, tam):
    f = ImageFont.truetype(FONTE, tam); b = f.getbbox(txt); tamanho = (b[2] - b[0] + 80, b[3] - b[1] + 80)
    sombra = Image.new("RGBA", tamanho, (0, 0, 0, 0)); letra = sombra.copy()
    ImageDraw.Draw(sombra).text((43 - b[0], 44 - b[1]), txt, font=f, fill=(0, 0, 0, 170))
    ImageDraw.Draw(letra).text((40 - b[0], 40 - b[1]), txt, font=f, fill=(255, 255, 255, 255))
    return Image.alpha_composite(sombra.filter(ImageFilter.GaussianBlur(9)), letra)


def camada(saida, dur, itens):
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-c:v", "qtrle", saida], stdin=subprocess.PIPE)
    for k in range(int(round(dur * FPS))):
        t, q = k / FPS, Image.new("RGBA", (W, H), (0, 0, 0, 0))
        for im, cx, cy, entra in itens:
            if t < entra:
                continue
            e = 1 - (1 - min(1, (t - entra) / 0.32)) ** 3          # 0,32 s: escala 1,35 → 1, desfoque 16 → 0
            g = im.resize((int(im.width * (1.35 - 0.35 * e)), int(im.height * (1.35 - 0.35 * e))), Image.LANCZOS)
            if e < 0.98:
                g = g.filter(ImageFilter.GaussianBlur(16 * (1 - e))); g.putalpha(g.getchannel("A").point(lambda v: int(v * e)))
            q.alpha_composite(g, (max(0, int(cx - g.width / 2)), max(0, int(cy - g.height / 2))))
        p.stdin.write(q.tobytes())
    p.stdin.close()
    if p.wait():
        raise SystemExit("ffmpeg falhou na camada dos letreiros")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--antes", required=True); ap.add_argument("--depois", required=True)
    ap.add_argument("--dur", type=float, default=3.96); ap.add_argument("--saida", required=True)
    ap.add_argument("--pos-antes", default="280,320", help="centro do letreiro ANTES (x,y); ponha em área vazia, nunca sobre o olho")
    ap.add_argument("--pos-depois", default="300,1075"); ap.add_argument("--tam", type=int, default=90)
    ap.add_argument("--quadros", help="tempos: gera só PNGs para conferir")
    a = ap.parse_args()
    lados = [take(a.antes), take(a.depois)]
    xy = [tuple(int(v) for v in p.split(",")) for p in (a.pos_antes, a.pos_depois)]
    with tempfile.TemporaryDirectory() as tmp:
        rot = os.path.join(tmp, "rotulos.mov")
        camada(rot, a.dur, [(letreiro("ANTES", a.tam), *xy[0], 0.10), (letreiro("DEPOIS", a.tam), *xy[1], 0.75)])
        z = f"(1+0.04*t/{a.dur})"
        cmd, fc = ["ffmpeg", "-v", "error", "-y"], []
        for k, s in enumerate(lados):
            cmd += ["-ss", str(s["ini"]), "-t", f"{a.dur * s['vel'] + 0.2:.3f}", "-i", s["arq"]]
            fc.append(f"[{k}:v]setpts=(PTS-STARTPTS)/{s['vel']},fps={FPS},crop={s['w']}:{s['h']}:{s['x']}:{s['y']},"
                      f"scale=w='trunc({W}*{z}/2)*2':h='trunc({MEIO}*{z}/2)*2':eval=frame:flags=lanczos,crop={W}:{MEIO},setsar=1[v{k}]")
        fc.append(f"[v0][v1]vstack,drawbox=x=0:y={MEIO - 3}:w={W}:h=6:color=white@0.92:t=fill[s];[s][2:v]overlay=0:0:format=auto,format=yuv420p")
        video = os.path.join(tmp, "split.mp4") if a.quadros else a.saida
        subprocess.run(cmd + ["-i", rot, "-filter_complex", ";".join(fc), "-t", str(a.dur), "-c:v", "libx264", "-preset", "fast", "-crf", "15", "-an",
                              video], check=True)
        for t in (a.quadros or "").split(","):
            if t:
                png = f"{os.path.splitext(a.saida)[0]}_{t}.png"
                subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", t, "-i", video, "-frames:v", "1", png], check=True); print(png)
    if not a.quadros:
        print("PRONTO:", a.saida)


if __name__ == "__main__":
    main()
