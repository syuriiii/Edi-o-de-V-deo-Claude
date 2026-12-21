#!/usr/bin/env python3
"""Compara versões limpas da voz contra o original e diz qual NÃO distorce a fala.

Regra da cliente/usuário: limpeza de voz só entra se não distorcer. Ouvido não basta; este script mede,
TAKE A TAKE, quantas palavras da fala certa (trabalho/final/palavras.json) o Whisper ainda reconhece em cada
versão. Uma versão que "amassa" palavras perde pontos onde o original acerta.

Caso real (vídeo da reserva, áudio de longe e com eco):
  take 1: original 84% | VEED 88% | DeepFilterNet 76%     take 2: original 94% | VEED 100% | DeepFilterNet 82%
  ElevenLabs Voice Isolator limpou mais, mas trocou "momento"→"aumento", "final"→"menor": descartado.

Uso (na pasta do projeto, depois do decupar):
  ffmpeg -i final/decupado.mp4 -vn -ac 1 -ar 48000 audio/voz_bruta.wav
  python3 comparar_voz.py ~/projetos/<nome> original=audio/voz_bruta.wav veed=audio/voz_veed.wav df=audio/voz_df.wav
Escolha a versão com acerto >= original em TODOS os takes (empate: a mais limpa). Se nenhuma, fique com a original
ou o DeepFilterNet com --seco maior.
Também confere atraso (tem que ser 0 ms) e duração.
"""
import difflib
import json
import os
import re
import subprocess
import sys

import numpy as np
from faster_whisper import WhisperModel


def rd(f):
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", f, "-ac", "1", "-ar", "16000", "-f", "s16le", "-"],
                       capture_output=True).stdout
    return np.frombuffer(r, np.int16) / 32768


def atraso_ms(a, b):
    n = 16000 * 3
    out = []
    for t in (2, len(a) // 32000, max(2, len(a) // 16000 - 5)):
        x, y = a[t * 16000:t * 16000 + n], b[t * 16000:t * 16000 + n]
        if len(x) < n or len(y) < n:
            continue
        c = np.fft.irfft(np.fft.rfft(x, 2 * n) * np.conj(np.fft.rfft(y, 2 * n)))
        k = int(np.argmax(c)); k = k if k < n else k - 2 * n
        out.append(-k / 16)
    return out


def main():
    P = os.path.expanduser(sys.argv[1])
    cand = dict(x.split("=", 1) for x in sys.argv[2:])
    cand = {k: (v if os.path.isabs(v) else os.path.join(P, v)) for k, v in cand.items()}
    rel = json.load(open(os.path.join(P, "final", "decupado_relatorio.json")))["segmentos_detalhe"]
    ws = json.load(open(os.path.join(P, "trabalho", "final", "palavras.json")))["palavras"]
    t, lim, prev = 0.0, [], None
    for s in rel:
        if s["arq"] != prev:
            lim.append([s["arq"], t, t])
        t += s["fim"] - s["ini"]; lim[-1][2] = t; prev = s["arq"]
    norm = lambda s: re.sub(r"[^\wà-ú%]", "", s.lower())
    A = {k: rd(v) for k, v in cand.items()}
    ref0 = next(iter(A.values()))
    for k, x in A.items():
        print(f"{k}: duração {len(x) / 16000:.2f}s, atraso vs {next(iter(A))}: {atraso_ms(ref0, x)} ms")
    m = WhisperModel("medium", compute_type="int8")
    tot = {k: [] for k in A}
    for arq, a, b in lim:
        ref = [norm(w["w"]) for w in ws if a - 0.05 <= w["ini"] < b - 0.05]
        if not ref:
            continue
        linha = f"take {arq + 1} ({a:5.1f}-{b:5.1f}s):"
        for k, x in A.items():
            seg = x[int(a * 16000):int(b * 16000)].astype(np.float32)
            hyp = [norm(w) for s in m.transcribe(seg, language="pt")[0] for w in s.text.split()]
            sm = difflib.SequenceMatcher(None, ref, hyp)
            acc = sum(bl.size for bl in sm.get_matching_blocks()) / len(ref)
            tot[k].append(acc); linha += f" {k} {acc:.0%} |"
        print(linha, flush=True)
    print("média:", " | ".join(f"{k} {np.mean(v):.0%}" for k, v in tot.items()))


if __name__ == "__main__":
    main()
