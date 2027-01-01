#!/usr/bin/env python3
"""Transcreve a fala já decupada: palavras.json (com o tempo de cada palavra) e falas.txt (palavra[índice|segundo]).
palavras.py <projeto> [--fala fala.mp4] [--modelo small] [--troca "Torrings=Torrance,vinha=vinham"]"""
import argparse, json, os, re, subprocess
from faster_whisper import WhisperModel
ap = argparse.ArgumentParser(); ap.add_argument("projeto"); ap.add_argument("--fala", default="fala.mp4"); ap.add_argument("--modelo", default="small"); ap.add_argument("--troca", default=""); a = ap.parse_args(); P = os.path.expanduser(a.projeto)
tr = dict(x.split("=") for x in a.troca.split(",") if "=" in x); W = []
for s in WhisperModel(a.modelo, device="cpu", compute_type="int8").transcribe(f"{P}/{a.fala}", language="pt", word_timestamps=True, condition_on_previous_text=False)[0]:
    for w in s.words:
        p = w.word.strip(); n = re.sub(r"\W", "", p)
        if n: W.append({"p": p.replace(n, tr.get(n, n)), "ini": round(w.start, 3), "fim": round(w.end, 3)})
for x, y in zip(W, W[1:]):  # o Whisper às vezes dá o mesmo instante para duas palavras: separa 2 quadros
    if y["ini"] < x["ini"] + .067: y["ini"] = round(x["ini"] + .067, 3)
d = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f"{P}/{a.fala}"], capture_output=True, text=True).stdout)
json.dump({"duracao": round(d, 3), "palavras": W}, open(f"{P}/palavras.json", "w"), ensure_ascii=False, indent=0)
t = " ".join(f"{w['p']}[{i}|{w['ini']:.2f}]" for i, w in enumerate(W)); open(f"{P}/falas.txt", "w").write(t); print(t)
