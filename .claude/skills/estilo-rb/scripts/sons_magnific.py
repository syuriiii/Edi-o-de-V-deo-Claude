#!/usr/bin/env python3
"""Gera efeitos sonoros (e loops de trilha) pela API de Sound Effects do Magnific (ElevenLabs).

Uso:
  python3 sons_magnific.py --saida sons/ --pedido impacto "cinematic deep boom impact hit" 1.5 \
                                         --pedido trilha "elegant christmas pop loop" 22 loop

POST /v1/ai/sound-effects {text, duration_seconds 0.5–22, loop, prompt_influence}
GET  /v1/ai/sound-effects/{task_id} -> data.generated[0] (URL do áudio)
A autenticação é feita pelo proxy do ambiente (header com valor fictício).
"""
import argparse
import json
import os
import time
import urllib.request

API = "https://api.magnific.com/v1/ai/sound-effects"
HDR = {"Content-Type": "application/json", "x-magnific-api-key": "dummy"}


def req(url, body=None):
    r = urllib.request.Request(url, data=json.dumps(body).encode() if body else None, headers=HDR,
                               method="POST" if body else "GET")
    with urllib.request.urlopen(r, timeout=60) as f:
        return json.loads(f.read())


def gerar(nome, texto, dur, loop, saida, influencia=0.45):
    t = req(API, {"text": texto, "duration_seconds": dur, "loop": loop, "prompt_influence": influencia})
    tid = t["data"]["task_id"]
    for _ in range(90):
        time.sleep(3)
        d = req(f"{API}/{tid}")["data"]
        if d["status"] == "COMPLETED" and d.get("generated"):
            url = d["generated"][0]
            ext = os.path.splitext(url.split("?")[0])[1] or ".mp3"
            dest = os.path.join(saida, nome + ext)
            urllib.request.urlretrieve(url, dest)
            return dest
        if d["status"] == "FAILED":
            raise SystemExit(f"{nome}: FALHOU")
    raise SystemExit(f"{nome}: tempo esgotado")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--saida", default="sons")
    ap.add_argument("--pedido", nargs="+", action="append", required=True,
                    help='nome "descrição em inglês" duração [loop]')
    a = ap.parse_args()
    os.makedirs(a.saida, exist_ok=True)
    for p in a.pedido:
        nome, texto, dur = p[0], p[1], float(p[2])
        loop = len(p) > 3 and p[3] == "loop"
        print(nome, "->", gerar(nome, texto, dur, loop, a.saida), flush=True)


if __name__ == "__main__":
    main()
