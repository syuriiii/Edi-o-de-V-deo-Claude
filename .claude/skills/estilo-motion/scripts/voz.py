#!/usr/bin/env python3
"""Prepara a locução: encurta pausas longas, transcreve e alinha com o roteiro.
uso: voz.py <projeto> --voz voz_bruta.mp3 [--pausa 0.30] [--modelo large-v3-turbo] [--velocidade 1.0]
Lê <projeto>/roteiro.txt (uma frase por linha). Grava voz.wav, palavras.json e falas.txt."""
import argparse, difflib, json, os, re, subprocess, unicodedata, wave
import numpy as np

ap = argparse.ArgumentParser()
ap.add_argument("projeto"); ap.add_argument("--voz", default="voz_bruta.mp3")
ap.add_argument("--pausa", type=float, default=0.30, help="pausa máxima entre falas (s)")
ap.add_argument("--velocidade", type=float, default=1.0)
ap.add_argument("--modelo", default="large-v3-turbo")
a = ap.parse_args()
P = os.path.expanduser(a.projeto); SR = 48000

def ler(arq, sr, filtro="anull"):
    b = subprocess.run(["ffmpeg", "-v", "error", "-i", arq, "-af", filtro, "-ar", str(sr), "-ac", "1", "-f", "s16le", "-"],
                       capture_output=True, check=True).stdout
    return np.frombuffer(b, np.int16).astype(np.float32) / 32768

x = ler(os.path.join(P, a.voz), SR, f"atempo={a.velocidade}")
# 1) pausas: janela de 10 ms; só o miolo do silêncio sai, a fala nunca é tocada
h = SR // 100; n = len(x) // h
rms = np.sqrt((x[:n * h].reshape(n, h) ** 2).mean(1))
voz = rms > max(rms.max() * 0.03, 1e-4)
idx = np.flatnonzero(voz); ini = max(0, idx[0] - 3); fim = min(n, idx[-1] + 12)
manter = []; i0 = ini; quieto = 0; lim = int(a.pausa * 100)
for i in range(ini, fim):
    if voz[i]:
        if quieto > lim:
            sobra = lim // 2
            manter.append((i0, i - quieto + sobra)); i0 = i - (lim - sobra)
        quieto = 0
    else: quieto += 1
manter.append((i0, fim)); f = SR // 200; partes = []
for u, v in manter:
    p = x[u * h:v * h].copy(); r = np.linspace(0, 1, f); p[:f] *= r; p[-f:] *= r[::-1]; partes.append(p)
y = np.concatenate(partes)
with wave.open(os.path.join(P, "voz.wav"), "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(y, -1, 1) * 32767).astype(np.int16).tobytes())

# 2) transcrição (só para os tempos) + texto certo do roteiro
from faster_whisper import WhisperModel
seg, _ = WhisperModel(a.modelo, compute_type="int8").transcribe(ler(os.path.join(P, "voz.wav"), 16000), language="pt", word_timestamps=True)
ouv = [(w.word.strip(), w.start, w.end) for s in seg for w in s.words]
norm = lambda t: re.sub(r"[^a-z0-9]", "", unicodedata.normalize("NFD", t.lower()).encode("ascii", "ignore").decode())
linhas = [l.split() for l in open(os.path.join(P, "roteiro.txt"), encoding="utf8") if l.strip()]
rot = [(w, k) for k, l in enumerate(linhas) for w in l]
T = [None] * len(rot); avisos = []
sm = difflib.SequenceMatcher(None, [norm(w) for w, _ in rot], [norm(o[0]) for o in ouv], autojunk=False)
for op, a1, a2, b1, b2 in sm.get_opcodes():
    if op == "equal":
        for k in range(a2 - a1): T[a1 + k] = ouv[b1 + k][1:]
    elif a2 > a1:
        avisos.append(f"roteiro '{' '.join(w for w, _ in rot[a1:a2])}' x ouvido '{' '.join(o[0] for o in ouv[b1:b2])}'")
        t0 = ouv[b1][1] if b2 > b1 else (ouv[b1 - 1][2] if b1 else 0)
        t1 = ouv[b2 - 1][2] if b2 > b1 else (ouv[b1][1] if b1 < len(ouv) else t0 + .3)
        for k in range(a1, a2):
            d = (t1 - t0) / (a2 - a1); T[k] = (t0 + d * (k - a1), t0 + d * (k - a1 + 1))
    else: avisos.append(f"só no áudio: '{' '.join(o[0] for o in ouv[b1:b2])}'")
pal = [{"i": i, "p": w, "frase": k, "ini": round(float(t[0]), 3), "fim": round(float(t[1]), 3)} for i, ((w, k), t) in enumerate(zip(rot, T))]
json.dump({"duracao": round(len(y) / SR, 3), "palavras": pal}, open(os.path.join(P, "palavras.json"), "w"), ensure_ascii=False, indent=1)
txt = "\n".join(" ".join(f"{p['p']}[{p['i']}|{p['ini']:.2f}]" for p in pal if p["frase"] == k) for k in range(len(linhas)))
open(os.path.join(P, "falas.txt"), "w").write(txt + "\n")
print(txt); print(f"duração {len(y)/SR:.2f}s"); print("AVISOS:" if avisos else "roteiro = locução ✅", *avisos, sep="\n  ")
