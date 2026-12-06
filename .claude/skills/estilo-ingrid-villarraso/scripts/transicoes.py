#!/usr/bin/env python3
"""Gera a trilha de transições do estilo Dra. Ingrid Villarraso (overlays "Vintage Film Leader").

Os vídeos do pacote NÃO ficam no Git. Na primeira vez o script baixa o pacote do Google Drive (gdown)
para ~/.cache/estilo-ingrid/transicoes/ e reaproveita depois.

Cada tempo é o instante de um corte (virada de assunto). O quadro mais claro do overlay fica
exatamente no corte e o som do próprio overlay vai junto. A saída é um mp4 preto com os overlays
e o áudio deles. O legendar.py aplica a trilha em modo screen (--leak) e o som a -10 dB (--leak-db).

Uso:
  python3 transicoes.py --tempos 3.87,7.44,15.9,24.07 --duracao 29.4 --saida trabalho/leak.mp4
        [--ids 18,06,08,05] [--pasta ~/.cache/estilo-ingrid/transicoes]

IDs aprovados (rosa/branco, combinam com o estilo): 18, 06, 08, 05, usados em ciclo.
"""
import argparse
import glob
import os
import subprocess
import zipfile

import numpy as np

DRIVE_ID = "1kZPlWJ_B5GzDzS-Y8slLBYlHhISKLW-L"   # pacote de transições enviado pela cliente (zip ~326 MB)
CACHE = os.path.expanduser("~/.cache/estilo-ingrid/transicoes")
W, H, FPS = 1080, 1920, 30


def garantir_pacote(pasta):
    if glob.glob(os.path.join(pasta, "*_[0-9][0-9].mp4")):
        return
    os.makedirs(pasta, exist_ok=True)
    zp = os.path.join(pasta, "pacote.zip")
    if not os.path.exists(zp):
        print("baixando pacote de transições do Drive...", flush=True)
        subprocess.run(["gdown", DRIVE_ID, "-O", zp], check=True)
    with zipfile.ZipFile(zp) as z:
        for n in z.namelist():
            if n.lower().endswith(".mp4") and "vertical" in n.lower() and "__macosx" not in n.lower():
                with open(os.path.join(pasta, os.path.basename(n)), "wb") as f:
                    f.write(z.read(n))
    os.remove(zp)


def arquivo_do_id(pasta, i):
    c = sorted(glob.glob(os.path.join(pasta, f"*VERTICAL*_{int(i):02d}.mp4")) or
               glob.glob(os.path.join(pasta, f"*_{int(i):02d}.mp4")))
    if not c:
        raise SystemExit(f"transição {i} não encontrada em {pasta}")
    return c[0]


def pico(arq):
    """Índice (em quadros a 30 fps) do quadro mais claro do overlay."""
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", arq, "-vf", f"scale=54:96,fps={FPS}", "-f", "rawvideo",
                          "-pix_fmt", "gray", "-"], capture_output=True).stdout
    fr = np.frombuffer(raw, np.uint8).reshape(-1, 96 * 54)
    return int(fr.mean(1).argmax())


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--tempos", required=True, help="instantes dos cortes, separados por vírgula")
    ap.add_argument("--duracao", type=float, required=True)
    ap.add_argument("--saida", required=True)
    ap.add_argument("--ids", default="18,06,08,05")
    ap.add_argument("--pasta", default=CACHE)
    a = ap.parse_args()
    pasta = os.path.expanduser(a.pasta)
    garantir_pacote(pasta)
    ids = [x for x in a.ids.split(",") if x]
    tempos = [float(t) for t in a.tempos.split(",") if t]

    cmd = ["ffmpeg", "-y", "-v", "error", "-f", "lavfi", "-i", f"color=black:s={W}x{H}:r={FPS}:d={a.duracao:.3f}",
           "-f", "lavfi", "-i", f"anullsrc=r=48000:cl=stereo:d={a.duracao:.3f}"]
    fv, base, amix = [], "[0:v]", ["[1:a]"]
    for k, tc in enumerate(tempos):
        arq = arquivo_do_id(pasta, ids[k % len(ids)])
        ini = tc - pico(arq) / FPS                  # pico de brilho no corte
        corte = max(0.0, -ini)                       # overlay começa antes do vídeo: corta a cabeça
        ini = max(0.0, ini)
        cmd += ["-i", arq]
        j = k + 2
        fv.append(f"[{j}:v]scale={W}:{H},fps={FPS},format=yuv420p,trim=start={corte:.3f},"
                  f"setpts=PTS-STARTPTS+{ini:.3f}/TB[o{k}]")
        fv.append(f"{base}[o{k}]overlay=eof_action=pass:repeatlast=0[b{k}]")
        base = f"[b{k}]"
        ms = int(ini * 1000)
        fv.append(f"[{j}:a]aformat=sample_rates=48000:channel_layouts=stereo,atrim=start={corte:.3f},"
                  f"asetpts=PTS-STARTPTS,adelay={ms}|{ms}[a{k}]")
        amix.append(f"[a{k}]")
        print(f"  corte {tc:.2f}s -> {os.path.basename(arq)} (entra em {ini:.2f}s)")
    fv.append(f"{''.join(amix)}amix=inputs={len(amix)}:duration=first:normalize=0[a]")
    os.makedirs(os.path.dirname(os.path.abspath(a.saida)) or ".", exist_ok=True)
    cmd += ["-filter_complex", ";".join(fv), "-map", f"{base}" if tempos else "0:v", "-map", "[a]",
            "-c:v", "libx264", "-crf", "16", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k",
            "-t", f"{a.duracao:.3f}", a.saida]
    subprocess.run(cmd, check=True)
    print("transições:", a.saida)


if __name__ == "__main__":
    main()
