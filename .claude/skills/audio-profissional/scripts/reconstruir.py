#!/usr/bin/env python3
"""Reconstrói fala muito ruim (celular longe, eco, ventilador) com o Sidon (sarulab-speech/sidon-v0.1, licença MIT).

  python3 reconstruir.py voz.wav saida.wav [voz2.wav saida2.wav ...]

Na 1ª vez cria ~/.venvs/sidon (torch 2.7: o 2.16 não abre TorchScript) e baixa ~1 GB. CPU: ~1 min por minuto de áudio.
"""
import os, subprocess, sys, urllib.request
V = os.path.expanduser("~/.venvs/sidon"); PY = f"{V}/bin/python"; M = f"{V}/modelos"
if os.path.realpath(sys.prefix) != os.path.realpath(V):
    if not os.path.exists(f"{V}/ok"):
        subprocess.run([sys.executable, "-m", "venv", V], check=True)
        subprocess.run([PY, "-m", "pip", "-q", "install", "torch==2.7.1", "torchaudio==2.7.1", "--index-url", "https://download.pytorch.org/whl/cpu", "--extra-index-url", "https://pypi.org/simple"], check=True)
        subprocess.run([PY, "-m", "pip", "-q", "install", "transformers<5", "numpy<2.4"], check=True)
        os.makedirs(M, exist_ok=True)
        for f in ("feature_extractor_cpu.pt", "decoder_cpu.pt"):
            urllib.request.urlretrieve(f"https://huggingface.co/sarulab-speech/sidon-v0.1/resolve/main/{f}", f"{M}/{f}")
        open(f"{V}/ok", "w").close()
    os.execv(PY, [PY, os.path.abspath(__file__), *sys.argv[1:]])

import numpy as np, torch, torchaudio.functional as F, transformers
if len(sys.argv) < 3 or len(sys.argv) % 2 == 0:
    sys.exit(__doc__)
pre = transformers.SeamlessM4TFeatureExtractor.from_pretrained("facebook/w2v-bert-2.0")
fe = torch.jit.load(f"{M}/feature_extractor_cpu.pt", map_location="cpu"); dec = torch.jit.load(f"{M}/decoder_cpu.pt", map_location="cpu")
L, G = 16000 * 20, 16000 * 2  # blocos de 20 s com 2 s de margem
for i, o in zip(sys.argv[1::2], sys.argv[2::2]):
    x = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", i, "-ar", "16000", "-ac", "1", "-f", "f32le", "-"], capture_output=True, check=True).stdout, np.float32).copy()
    x = F.highpass_biquad(torch.from_numpy(.9 * x / (abs(x).max() + 1e-9))[None], 16000, 50)[0]; R = []
    with torch.inference_mode():
        for a in range(0, len(x), L):
            s, e = max(0, a - G), min(len(x), a + L + G); c = torch.nn.functional.pad(x[s:e], (160, 160 + 24000))
            h = fe(pre(c.numpy(), sampling_rate=16000, return_tensors="pt")["input_features"])["last_hidden_state"]
            R.append(dec(h.transpose(1, 2)).view(-1).numpy()[(a - s) * 3:(a - s) * 3 + (min(len(x), a + L) - a) * 3])
    y = np.concatenate(R); y = np.concatenate([np.zeros(672, np.float32), y])[:len(x) * 3]  # o modelo adianta ~14 ms
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", "48000", "-ac", "1", "-i", "-", "-c:a", "pcm_s16le", o], input=y.astype(np.float32).tobytes(), check=True)
    print(f"ok {o} {len(y)/48000:.1f}s")
