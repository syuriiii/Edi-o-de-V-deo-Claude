#!/usr/bin/env bash
# Ambiente de edição (1x por sessão, idempotente): ffmpeg, Whisper, DeepFilterNet3, gdown.
set -e
command -v ffmpeg >/dev/null || (apt-get update -qq && apt-get install -y -qq ffmpeg)
P="python3 -m pip install -q --disable-pip-version-check"
python3 -c "import faster_whisper, gdown, rapidfuzz, numpy, PIL" 2>/dev/null || $P faster-whisper gdown rapidfuzz numpy pillow
python3 -c "import torch, torchaudio" 2>/dev/null || $P torch torchaudio --index-url https://download.pytorch.org/whl/cpu
python3 -c "import df" 2>/dev/null || $P deepfilternet "av==16.1.0"
F=$(python3 -c "import importlib.util,os;print(os.path.dirname(importlib.util.find_spec('df').origin))")/io.py
sed -i 's/^from torchaudio.backend.common import AudioMetaData/AudioMetaData = object/' "$F"
M=~/.cache/DeepFilterNet
if [ ! -d $M/DeepFilterNet3 ]; then   # jsDelivr recusa > 50 MB: usar o raw do GitHub
  mkdir -p $M && cd $M && curl -sLO https://raw.githubusercontent.com/Rikorose/DeepFilterNet/main/models/DeepFilterNet3.zip \
    && unzip -qo DeepFilterNet3.zip
fi
python3 -c "import faster_whisper, df, torch, rapidfuzz; print('ambiente pronto para editar')"
