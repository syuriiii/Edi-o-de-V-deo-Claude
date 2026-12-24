#!/usr/bin/env python3
"""Margens de corte pela ENERGIA do som (não pelo tempo do Whisper) + pausas para o punch-in.

Por quê: o Whisper marca o fim da palavra cedo em finais fracos ("s" de "líquidos", "-tal" de "fundamental")
e às vezes marca o começo dentro do silêncio. Cortar pelo Whisper comeu o "s" de "líquidos" (vídeo do autocuidado).

Para cada take (trabalho/*.wav) mostra:
  - trechos de voz (limiar = piso de ruído + 8 dB, janelas de 20 ms, junta buracos < 0,12 s)
  - corte sugerido: início da voz − 0,10 s · fim da voz + 0,25 s (limitado ao arquivo)
  - pausas >= 0,15 s dentro da fala, com o ponto do meio: candidatas a corte de punch-in (fim de um clipe = ini do próximo)
Bastidor ("Foi.", "Vai") costuma aparecer como trecho curto isolado no começo do take: confira com o resumo.md.

Uso: python3 margens.py ~/projetos/<nome>
"""
import glob
import os
import subprocess
import sys

import numpy as np


def trechos(f):
    y = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", f, "-ac", "1", "-ar", "16000", "-f", "s16le", "-"],
                                     capture_output=True).stdout, np.int16) / 32768
    h = 320
    db = np.array([20 * np.log10(np.sqrt(np.mean(y[i:i + h] ** 2)) + 1e-9) for i in range(0, len(y) - h, h)])
    piso = np.percentile(db, 10)
    on = db > piso + 8
    seg, s = [], None
    for i, v in enumerate(on):
        if v and s is None:
            s = i
        if not v and s is not None:
            seg.append([s, i]); s = None
    if s is not None:
        seg.append([s, len(on)])
    m = []
    for a, b in seg:
        if m and a - m[-1][1] <= 6:
            m[-1][1] = b
        else:
            m.append([a, b])
    return [(a * 0.02, b * 0.02) for a, b in m if b - a >= 3], piso, len(y) / 16000


def main():
    P = os.path.expanduser(sys.argv[1])
    for k, f in enumerate(sorted(glob.glob(os.path.join(P, "trabalho", "*.wav")))):
        tr, piso, dur = trechos(f)
        print(f"arq{k} {os.path.basename(f)} ({dur:.2f}s, ruído {piso:.0f} dB)")
        print("   voz:", " ".join(f"{a:.2f}-{b:.2f}" for a, b in tr))
        if tr:
            print(f"   corte sugerido (fala principal): ini {max(0, tr[0][0] - 0.10):.2f} · fim {min(dur, tr[-1][1] + 0.25):.2f}"
                  "  (tire do começo o que for bastidor)")
        pausas = [(b, c) for (_, b), (c, _) in zip(tr, tr[1:]) if c - b >= 0.15]
        if pausas:
            print("   pausas p/ punch-in:", " ".join(f"{(b + c) / 2:.2f} ({c - b:.2f}s)" for b, c in pausas))


if __name__ == "__main__":
    main()
