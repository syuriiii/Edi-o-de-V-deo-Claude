#!/usr/bin/env python3
"""Acha o ponto de corte limpo (vale de silêncio) perto de um tempo do bruto.

Uso: vale.py <audio_ou_video> <tempo_s> [--janela 0.6]
Mostra o perfil de energia (dB a cada 20 ms) e sugere o instante mais silencioso
— use como "ini"/"fim" de um clipe {"arq":0,"ini":..,"fim":..,"exato":true}.
Regra: início de gancho e fim de vídeo SEMPRE num vale (< -40 dB), nunca colado em palavra.
"""
import argparse, subprocess, numpy as np

p = argparse.ArgumentParser()
p.add_argument("arq"); p.add_argument("t", type=float)
p.add_argument("--janela", type=float, default=0.6)
a = p.parse_args()
sr, passo = 16000, 320
ini = max(0.0, a.t - a.janela)
raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(ini), "-t", str(2 * a.janela), "-i", a.arq,
                      "-ac", "1", "-ar", str(sr), "-f", "s16le", "-"], capture_output=True).stdout
x = np.frombuffer(raw, np.int16).astype(np.float32) / 32768
n = len(x) // passo
db = [20 * np.log10(np.sqrt(np.mean(x[i*passo:(i+1)*passo] ** 2)) + 1e-9) for i in range(n)]
for i, d in enumerate(db):
    t = ini + i * 0.02
    print(f"{t:8.2f}s {d:6.1f} dB {'#' * max(0, int((d + 60) / 2))}{'  <- pedido' if abs(t - a.t) < 0.01 else ''}")
# vale: janela de 60 ms mais silenciosa
m = np.convolve(db, np.ones(3) / 3, mode="same")
k = int(np.argmin(m))
print(f"\nvale sugerido: {ini + k*0.02:.2f}s ({m[k]:.1f} dB){'  ⚠ não é silêncio' if m[k] > -40 else ''}")
