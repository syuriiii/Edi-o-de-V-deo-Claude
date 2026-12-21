#!/usr/bin/env python3
"""Prepara um B-roll (vídeo ou foto) que VOCÊ ou o cliente mandou, no formato que o Remotion da TAC usa
(public/broll/bN.mp4). Substitui a busca/download do Magnific (removidos: não funcionavam).

Uso:
  broll_preparar.py <arquivo | pasta | link do Drive> <segundos> public/broll/b1.mp4 [--in 1.0] [--lut grade.cube]
                    [--escolher 2] [--zoom 1.06]
- vídeo: corta [in, in+segundos+0.4], 1920 px de largura (mantém a proporção), sem áudio, 30 fps
- foto (jpg/png/heic): vira vídeo com zoom lento (Ken Burns suave) da duração pedida
- pasta ou link de pasta do Drive: lista os arquivos; --escolher N usa o N-ésimo (1 = primeiro)
- --lut: igualar cor ao vídeo principal (grade.cube de scripts/grade_match.py)
"""
import argparse
import glob
import os
import subprocess
import sys
import tempfile

VID = (".mp4", ".mov", ".m4v", ".mkv", ".webm")
IMG = (".jpg", ".jpeg", ".png", ".webp", ".heic")
AQUI = os.path.dirname(os.path.abspath(__file__))


def baixar(link):
    d = tempfile.mkdtemp(prefix="broll_")
    subprocess.run(["python3", os.path.join(os.path.dirname(os.path.dirname(AQUI)), "decupagem-profissional", "scripts", "baixar_drive.py"),
                    link, "--saida", d], check=True)
    return d


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("fonte"); ap.add_argument("secs", type=float); ap.add_argument("out")
    ap.add_argument("--in", dest="tin", type=float, default=None); ap.add_argument("--lut")
    ap.add_argument("--escolher", type=int, default=1); ap.add_argument("--zoom", type=float, default=1.06)
    a = ap.parse_args()
    f = baixar(a.fonte) if a.fonte.startswith("http") else a.fonte
    if os.path.isdir(f):
        arqs = sorted(x for x in glob.glob(os.path.join(f, "**", "*"), recursive=True) if x.lower().endswith(VID + IMG))
        for i, x in enumerate(arqs, 1):
            print(f"  {i:2d}. {os.path.relpath(x, f)}")
        if not arqs:
            sys.exit("nenhum vídeo/foto na pasta")
        f = arqs[min(a.escolher, len(arqs)) - 1]
    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    lut = f",lut3d={a.lut}" if a.lut else ""
    if f.lower().endswith(IMG):
        src = f
        if f.lower().endswith(".heic"):
            from PIL import Image, ImageOps
            from pillow_heif import register_heif_opener
            register_heif_opener()
            src = os.path.join(tempfile.mkdtemp(), "foto.jpg")
            ImageOps.exif_transpose(Image.open(f)).convert("RGB").save(src, quality=95)
        from PIL import Image
        w0, h0 = Image.open(src).size
        h1 = int(round(1920 * h0 / w0 / 2)) * 2          # mantém a proporção da foto
        n = int(round((a.secs + 0.4) * 30))
        z = f"1+({a.zoom}-1)*on/{n}"
        vf = (f"scale=3840:-2:flags=lanczos,zoompan=z='{z}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={n}:s=1920x{h1}:fps=30"
              f"{lut},format=yuv420p")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-loop", "1", "-i", src, "-vf", vf, "-frames:v", str(n), "-an",
                        "-c:v", "libx264", "-crf", "18", "-preset", "medium", a.out], check=True)
        print("->", a.out, f"(foto, {a.secs + 0.4:.2f}s)")
        return
    dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f],
                               capture_output=True, text=True).stdout)
    tin = a.tin if a.tin is not None else max(0.0, min(1.0, dur - a.secs - 0.5))
    vf = f"scale=1920:-2:flags=lanczos{lut},format=yuv420p"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(tin), "-t", str(a.secs + 0.4), "-i", f, "-vf", vf, "-an",
                    "-c:v", "libx264", "-crf", "18", "-preset", "medium", "-r", "30", a.out], check=True)
    print("->", a.out, f"(in={tin:.2f}s, {a.secs + 0.4:.2f}s) de {os.path.basename(f)}")


if __name__ == "__main__":
    main()
