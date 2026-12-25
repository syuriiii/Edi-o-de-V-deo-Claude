#!/usr/bin/env bash
# Instala o motor de restauração (CPU ou GPU). Uso: bash instalar.sh [--gpu]
set -e
D="$(cd "$(dirname "$0")" && pwd)"
command -v ffmpeg >/dev/null || (apt-get update -qq && apt-get install -y -qq ffmpeg)
python3 -c "import torch" 2>/dev/null || {
  if [ "$1" = "--gpu" ]; then pip install -q torch torchaudio; else pip install -q torch torchaudio --index-url https://download.pytorch.org/whl/cpu; fi; }
pip install -q -r "$D/requirements.txt" 2>&1 | grep -v WARNING || true
# clearvoice fixa numpy<2: garante que scipy/torch continuam importando
python3 -c "import numpy,scipy.signal,torch,soundfile,clearvoice,df; print('audio-profissional: ok, numpy', numpy.__version__)"
