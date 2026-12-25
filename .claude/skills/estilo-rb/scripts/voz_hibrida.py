#!/usr/bin/env python3
"""Voz híbrida por take: uma versão limpa (ex.: VEED) em quase tudo e outra (ex.: DeepFilterNet) só nos takes
em que a primeira distorce. Casa o volume da fala e emenda com 20 ms nas trocas de take.

Por quê: no vídeo "novo ciclo" o VEED trocou "para as festas de final de ano" por "férias clínicas" no take mais
ruidoso (colega trabalhando ao fundo), mas foi o melhor nos outros. comparar_voz.py mostra take a take quem ganha.

Uso:
  python3 voz_hibrida.py ~/projetos/<nome> --base audio/voz_veed.wav --troca audio/voz_df_deepfilter.wav --arqs 4
  (--arqs = números dos arquivos, como no resumo.md: arq4 → 4; vários: 1,4)
Grava audio/voz_df.wav (o arquivo que o finalizar usa). Depois rode comparar_voz.py de novo com hibrida=audio/voz_df.wav.
"""
import argparse
import json
import os
import subprocess

import numpy as np

SR = 48000


def rd(f):
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", f, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"],
                       capture_output=True).stdout
    return np.frombuffer(r, np.float32).copy()


def fala_rms(x):
    f = x[:len(x) // 480 * 480].reshape(-1, 480)
    e = np.sqrt((f ** 2).mean(1))
    return np.sqrt(np.mean(f[e > np.median(e)] ** 2)) + 1e-9


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("projeto")
    ap.add_argument("--base", required=True)
    ap.add_argument("--troca", required=True)
    ap.add_argument("--arqs", required=True)
    ap.add_argument("--saida", default="audio/voz_df.wav")
    a = ap.parse_args()
    P = os.path.expanduser(a.projeto)
    cam = lambda f: f if os.path.isabs(f) else os.path.join(P, f)
    rel = json.load(open(os.path.join(P, "final", "decupado_relatorio.json")))["segmentos_detalhe"]
    t, lim, prev = 0.0, [], None
    for s in rel:
        if s["arq"] != prev:
            lim.append([s["arq"], t, t])
        t += s["fim"] - s["ini"]; lim[-1][2] = t; prev = s["arq"]
    V, D = rd(cam(a.base)), rd(cam(a.troca))
    D = np.pad(D, (0, max(0, len(V) - len(D))))[:len(V)]
    out, x = V.copy(), int(0.02 * SR)
    arqs = {int(k) for k in a.arqs.split(",")}
    for arq, i, f in lim:
        if arq not in arqs:
            continue
        i0, i1 = int(i * SR), min(len(V), int(f * SR))
        g = fala_rms(V[i0:i1]) / fala_rms(D[i0:i1])
        w = np.ones(i1 - i0); w[:x] = np.linspace(0, 1, x); w[-x:] = np.linspace(1, 0, x)
        out[i0:i1] = V[i0:i1] * (1 - w) + D[i0:i1] * g * w
        print(f"arq{arq} {i:.2f}-{f:.2f}s: troca (ganho {20 * np.log10(g):+.1f} dB)")
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", "-c:a",
                    "pcm_s16le", cam(a.saida)], input=out.astype(np.float32).tobytes(), check=True)
    print("PRONTO:", cam(a.saida))


if __name__ == "__main__":
    main()
