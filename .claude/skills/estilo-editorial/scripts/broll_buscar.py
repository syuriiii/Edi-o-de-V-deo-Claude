#!/usr/bin/env python3
"""Busca B-roll grátis (Mixkit, licença livre, sem chave) e monta uma folha de miniaturas para ESCOLHER OLHANDO.
uso:  broll_buscar.py "termo1" "termo2" ... --saida trabalho/broll_busca      (termos em inglês, 1-2 palavras: mountain, hiking, prayer)
      broll_buscar.py --baixar <id> --como public/broll/b1_src.mp4
Leia as folhas (folha_<termo>.jpg): cada miniatura tem o id. Escolha a que mostra EXATAMENTE o que é falado.
"""
import argparse, os, re, subprocess, sys
from PIL import Image, ImageDraw
UA = ["-A", "Mozilla/5.0"]

def curl(url, out):
    return subprocess.run(["curl", "-s", "-L", "-m", "120", *UA, "-o", out, "-w", "%{http_code}", url], capture_output=True, text=True).stdout

def buscar(termos, saida):
    os.makedirs(os.path.join(saida, "th"), exist_ok=True)
    for q in termos:
        slug = re.sub(r"[^a-z0-9]+", "-", q.lower()).strip("-")
        html = os.path.join(saida, f"{slug}.html")
        if curl(f"https://mixkit.co/free-stock-video/{slug}/", html) != "200":
            print(f"{q}: sem página (tente outro termo, 1 palavra em inglês)"); continue
        h = open(html, encoding="utf-8", errors="ignore").read()
        ids = list(dict.fromkeys(re.findall(r"assets\.mixkit\.co/videos/(\d+)/\1-thumb-360-0\.jpg", h)))[:24]
        ims = []
        for i in ids:
            p = os.path.join(saida, "th", f"{i}.jpg")
            if not os.path.exists(p): curl(f"https://assets.mixkit.co/videos/{i}/{i}-thumb-360-0.jpg", p)
            try: im = Image.open(p).convert("RGB"); im.thumbnail((320, 320))
            except Exception: continue
            c = Image.new("RGB", (320, 200)); c.paste(im, (0, 0)); d = ImageDraw.Draw(c)
            d.rectangle((0, 0, 70, 22), fill=(0, 0, 0)); d.text((4, 4), i, fill=(255, 255, 0)); ims.append(c)
        if not ims: print(f"{q}: nada"); continue
        S = Image.new("RGB", (320 * 6, 200 * ((len(ims) + 5) // 6)))
        for k, c in enumerate(ims): S.paste(c, ((k % 6) * 320, (k // 6) * 200))
        f = os.path.join(saida, f"folha_{slug}.jpg"); S.save(f, quality=75); print(f"{q}: {len(ims)} → {f}")

def baixar(i, como):
    os.makedirs(os.path.dirname(como) or ".", exist_ok=True)
    for r in ("1080", "720"):
        if curl(f"https://assets.mixkit.co/videos/{i}/{i}-{r}.mp4", como) == "200":
            print(f"{como} ({r}p)"); return
    sys.exit(f"não consegui baixar {i}")

ap = argparse.ArgumentParser(); ap.add_argument("termos", nargs="*"); ap.add_argument("--saida", default="broll_busca")
ap.add_argument("--baixar"); ap.add_argument("--como"); a = ap.parse_args()
baixar(a.baixar, a.como) if a.baixar else buscar(a.termos, a.saida)
