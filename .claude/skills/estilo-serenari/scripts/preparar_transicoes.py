#!/usr/bin/env python3
"""Baixa o pacote de transições da cliente (Google Drive, ~330 MB) e prepara as APROVADAS do catálogo
em assets/transicoes/<nome>.mp4 (1080x1920, 30 fps, com o som original). Vídeos não vão para o Git:
rode isto uma vez por conversa, antes do legendar.py com --transicoes.

Uso: python3 preparar_transicoes.py [--zip pacote.zip]   (--zip: usar um zip já baixado)
"""
import argparse
import json
import os
import re
import subprocess
import tempfile
import urllib.request
import zipfile

SKILL = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DEST = os.path.join(SKILL, "assets", "transicoes")
ID = "1kZPlWJ_B5GzDzS-Y8slLBYlHhISKLW-L"


def baixar(destino):
    url = f"https://drive.google.com/uc?export=download&id={ID}"
    html = urllib.request.urlopen(url).read()
    if html[:2] == b"PK":                       # veio o arquivo direto
        open(destino, "wb").write(html)
        return
    campos = dict(re.findall(rb'name="(\w+)" value="([^"]*)"', html))
    q = "&".join(f"{k.decode()}={v.decode()}" for k, v in campos.items())
    urllib.request.urlretrieve(f"https://drive.usercontent.google.com/download?{q}", destino)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--zip")
    a = ap.parse_args()
    cat = json.load(open(os.path.join(DEST, "catalogo.json")))["transicoes"]
    falta = [c for c in cat if c.get("aprovada") and not os.path.exists(os.path.join(DEST, c["nome"] + ".mp4"))]
    if not falta:
        print("transições já preparadas"); return
    tmp = tempfile.mkdtemp(prefix="trans_")
    z = a.zip or os.path.join(tmp, "pacote.zip")
    if not a.zip:
        print("baixando o pacote do Drive (~330 MB)..."); baixar(z)
    with zipfile.ZipFile(z) as zf:
        nomes = {os.path.basename(n): n for n in zf.namelist()}
        for c in falta:
            src = zf.extract(nomes[c["arquivo"]], tmp)
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", src, "-vf",
                            "scale=1080:1920:flags=lanczos,fps=30,format=yuv420p", "-c:v", "libx264",
                            "-preset", "medium", "-crf", "16", "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
                            os.path.join(DEST, c["nome"] + ".mp4")], check=True)
            os.remove(src)
            print("ok", c["nome"])
    print(f"{len(falta)} transições prontas em {DEST}")


if __name__ == "__main__":
    main()
