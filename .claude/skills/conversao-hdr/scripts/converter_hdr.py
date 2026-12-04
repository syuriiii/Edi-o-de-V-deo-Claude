#!/usr/bin/env python3
"""Conversão HDR -> SDR "padrão" (a que a cliente aprovou como "bizarra de boa").

Detecta sozinho o tipo de cada vídeo e converte para Rec.709 SDR com a receita da skill comunitária
ffmpeg-hdr-color (damionrashford/media-os): luz linear a 100 nits -> primárias BT.709 -> tone mapping
hable SEM dessaturar (desat=0) -> Rec.709. Nenhum filtro, LUT ou ajuste por cima: a cor fica como foi
gravada, só adaptada para telas comuns.

  HLG (iPhone, inclusive Dolby Vision 8.4 com base HLG) -> receita HLG
  PQ  (HDR10, HDR10+, Dolby Vision 5/8.1)               -> receita PQ
  SDR (já é Rec.709)                                     -> só redimensiona (cor intocada)

Uso:
  python3 converter_hdr.py brutos/ --saida sdr/                 # pasta inteira
  python3 converter_hdr.py IMG_1.MOV IMG_2.MOV --saida sdr/     # arquivos
  opções: --resolucao 1080x1920 | auto (padrão: lado menor = 1080, mantém proporção)
          --crf 16  --jobs 3  --forcar (refaz mesmo se a saída existir)
"""
import argparse
import concurrent.futures as cf
import json
import os
import subprocess
import sys

EXT = {".mov", ".mp4", ".m4v", ".mkv", ".hevc", ".mxf"}
TAGS = ["-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", "-color_range", "tv"]


def sonda(path):
    r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                        "stream=width,height,color_transfer,color_primaries,color_space:stream_side_data=rotation,"
                        "dv_profile,dv_bl_signal_compatibility_id", "-of", "json", path],
                       capture_output=True, text=True)
    s = json.loads(r.stdout or "{}").get("streams", [{}])[0]
    sd = {k: v for d in s.get("side_data_list", []) for k, v in d.items()}
    trc = s.get("color_transfer", "")
    tipo = "HLG" if trc == "arib-std-b67" else "PQ" if trc == "smpte2084" else "SDR"
    w, h = s.get("width", 0), s.get("height", 0)
    if abs(int(sd.get("rotation", 0) or 0)) in (90, 270):
        w, h = h, w
    dv = f" + Dolby Vision perfil {sd['dv_profile']}" if "dv_profile" in sd else ""
    return tipo, w, h, dv, s.get("color_primaries", "")


def escala(w, h, res):
    if res != "auto":
        W, H = res.lower().split("x")
        return f"scale={W}:{H}:flags=lanczos"
    if min(w, h) <= 1080:
        return "null"
    return "scale=1080:-2:flags=lanczos" if w < h else "scale=-2:1080:flags=lanczos"


def filtro(tipo, prim, sc):
    if tipo == "HLG":
        vf = ("zscale=t=linear:npl=100:tin=arib-std-b67,format=gbrpf32le,zscale=p=bt709,"
              "tonemap=tonemap=hable:desat=0,zscale=t=bt709:m=bt709:r=tv,format=yuv420p")
    elif tipo == "PQ":
        vf = ("zscale=t=linear:npl=100,format=gbrpf32le,zscale=p=bt709,"
              "tonemap=tonemap=hable:desat=0,zscale=t=bt709:m=bt709:r=tv,format=yuv420p")
    elif prim == "bt2020":   # SDR com primárias BT.2020: só troca primárias
        vf = "zscale=primaries=709:transfer=709:matrix=709,format=yuv420p"
    else:
        vf = "format=yuv420p"
    return vf + ("" if sc == "null" else "," + sc)


def converter(path, saida, res, crf, forcar):
    nome = os.path.splitext(os.path.basename(path))[0] + ".mp4"
    dest = os.path.join(saida, nome)
    tipo, w, h, dv, prim = sonda(path)
    if os.path.exists(dest) and not forcar:
        return f"pulado (já existe) {dest}"
    vf = filtro(tipo, prim, escala(w, h, res))
    cmd = ["ffmpeg", "-v", "error", "-y", "-i", path, "-map", "0:v:0", "-map", "0:a:0?", "-vf", vf,
           "-c:v", "libx264", "-preset", "medium", "-crf", str(crf), *TAGS,
           "-c:a", "aac", "-b:a", "256k", "-movflags", "+faststart", dest]
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode:
        return f"ERRO {path}: {r.stderr.strip()[-300:]}"
    t2, w2, h2, _, _ = sonda(dest)
    d1 = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path],
                              capture_output=True, text=True).stdout or 0)
    d2 = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", dest],
                              capture_output=True, text=True).stdout or 0)
    ok = t2 == "SDR" and abs(d1 - d2) < 0.1
    return (f"{'ok ' if ok else 'CONFERIR '}{os.path.basename(path)}: {tipo}{dv} {w}x{h} -> SDR Rec.709 "
            f"{w2}x{h2} | {d1:.2f}s -> {d2:.2f}s | {dest}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("entradas", nargs="+")
    ap.add_argument("--saida", required=True)
    ap.add_argument("--resolucao", default="auto")
    ap.add_argument("--crf", type=int, default=16)
    ap.add_argument("--jobs", type=int, default=3)
    ap.add_argument("--forcar", action="store_true")
    a = ap.parse_args()
    arqs = []
    for e in a.entradas:
        if os.path.isdir(e):
            arqs += sorted(os.path.join(e, f) for f in os.listdir(e) if os.path.splitext(f)[1].lower() in EXT)
        else:
            arqs.append(e)
    if not arqs:
        sys.exit("nenhum vídeo encontrado")
    os.makedirs(a.saida, exist_ok=True)
    with cf.ThreadPoolExecutor(a.jobs) as ex:
        for msg in ex.map(lambda p: converter(p, a.saida, a.resolucao, a.crf, a.forcar), arqs):
            print(msg, flush=True)


if __name__ == "__main__":
    main()
