#!/usr/bin/env python3
"""Limpa ruído da voz com DeepFilterNet3 (open source, roda em CPU) mantendo naturalidade.

Uso:
  python3 limpar_voz.py final/decupado.mp4 --saida audio/voz_df.wav [--seco 0.08]

--seco: quanto do áudio original misturar de volta (0.08 = 8%) para não soar "robótico".
Instalação (uma vez):
  pip install torch torchaudio --index-url https://download.pytorch.org/whl/cpu
  pip install deepfilternet "av==16.1.0"     # av 16 mantém o faster-whisper funcionando
  # compat torchaudio>=2.9:
  sed -i 's/^from torchaudio.backend.common import AudioMetaData/AudioMetaData = object/' \\
      $(python3 -c "import df,os;print(os.path.dirname(df.__file__))")/io.py
  # modelo (GitHub bloqueado no ambiente -> espelho jsDelivr):
  mkdir -p ~/.cache/DeepFilterNet && cd ~/.cache/DeepFilterNet && \\
  curl -sLO https://cdn.jsdelivr.net/gh/Rikorose/DeepFilterNet@main/models/DeepFilterNet3.zip && unzip -o DeepFilterNet3.zip
"""
import argparse
import os
import subprocess
import tempfile
import wave

import numpy as np


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("entrada")
    ap.add_argument("--saida", required=True)
    ap.add_argument("--seco", type=float, default=0.08)
    a = ap.parse_args()
    import torch
    from df.enhance import enhance, init_df
    tmp = os.path.join(tempfile.mkdtemp(), "v.wav")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", a.entrada, "-vn", "-ac", "1", "-ar", "48000",
                    "-c:a", "pcm_s16le", tmp], check=True)
    model, st, _ = init_df(model_base_dir=os.path.expanduser("~/.cache/DeepFilterNet/DeepFilterNet3"),
                           log_level="ERROR")
    w = wave.open(tmp)
    x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
    y = enhance(model, st, torch.from_numpy(x)[None].contiguous()).squeeze().numpy()
    y = (1 - a.seco) * y + a.seco * x
    os.makedirs(os.path.dirname(os.path.abspath(a.saida)) or ".", exist_ok=True)
    o = wave.open(a.saida, "wb")
    o.setnchannels(1); o.setsampwidth(2); o.setframerate(48000)
    o.writeframes((np.clip(y, -1, 1) * 32767).astype(np.int16).tobytes()); o.close()

    def piso(v):
        n = len(v) // 2400
        r = np.sqrt((v[:n * 2400].reshape(n, 2400) ** 2).mean(1))
        return np.percentile(20 * np.log10(r + 1e-9), 5)
    print(f"voz limpa: {a.saida} | ruído de fundo {piso(x):.1f} dB -> {piso(y):.1f} dB")


if __name__ == "__main__":
    main()
