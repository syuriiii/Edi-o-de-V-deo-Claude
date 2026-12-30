#!/usr/bin/env python3
"""Separa a voz da música quando elas já vêm MISTURADAS (corte de live, Reel baixado, vídeo sem o projeto).
Demucs htdemucs (Meta, código MIT). Não use para ruído de gravação: para isso é o restaurar.py.
Uso: python3 separar_musica.py ENTRADA(.mp4/.wav/.mp3) --saida PASTA     → PASTA/voz.wav e PASTA/fundo.wav (48 kHz, mesma duração)
Teste de 29/12/2026 (voz + música 6 dB abaixo): PESQ 1,16 → 2,88; o DeepFilterNet no mesmo arquivo, 2,56. Cerca de 0,75x a duração em CPU.
"""
import argparse, os, subprocess, sys
import numpy as np


def main():
    a = argparse.ArgumentParser(); a.add_argument("entrada"); a.add_argument("--saida", required=True); a = a.parse_args()
    try: import demucs.apply, demucs.pretrained
    except ImportError: subprocess.run([sys.executable, "-m", "pip", "install", "-q", "demucs"], check=True); import demucs.apply, demucs.pretrained
    import torch, soundfile as sf; from scipy.signal import resample_poly
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", a.entrada, "-vn", "-ac", "2", "-ar", "44100", "-f", "f32le", "-"], capture_output=True, check=True).stdout
    x = torch.from_numpy(np.frombuffer(r, np.float32).reshape(-1, 2).T.copy()); m = demucs.pretrained.get_model("htdemucs").eval(); mi, dp = x.mean(), x.std() + 1e-8
    with torch.no_grad(): y = demucs.apply.apply_model(m, ((x - mi) / dp)[None], split=True, overlap=.25, device="cpu")[0] * dp + mi
    v = y[m.sources.index("vocals")].numpy(); os.makedirs(a.saida, exist_ok=True)
    for n, z in (("voz", v), ("fundo", x.numpy() - v)): sf.write(os.path.join(a.saida, n + ".wav"), np.clip(resample_poly(z, 160, 147, axis=1).T, -1, 1), 48000, subtype="PCM_24")
    print(f"{a.saida}/voz.wav e {a.saida}/fundo.wav ({x.shape[1] / 44100:.1f}s)")


if __name__ == "__main__": main()
