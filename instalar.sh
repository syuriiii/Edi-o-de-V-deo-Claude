#!/usr/bin/env bash
# Prepara o ambiente para editar (rodar 1x no começo de cada conversa nova). Idempotente.
set -e
command -v ffmpeg >/dev/null || (apt-get update -qq && apt-get install -y -qq ffmpeg)
P="python3 -m pip install -q --disable-pip-version-check"
python3 -c "import faster_whisper, gdown, rapidfuzz, numpy, PIL" 2>/dev/null || $P faster-whisper gdown rapidfuzz numpy pillow
python3 -c "import torch, torchaudio" 2>/dev/null || $P torch torchaudio --index-url https://download.pytorch.org/whl/cpu
# cv2 (detecção de rosto do legendar.py); versão que aceita numpy 1.x (o DeepFilterNet exige numpy<2)
python3 -c "import cv2" 2>/dev/null || $P "opencv-python-headless==4.10.0.84" "numpy<2"
# decupagem inteligente: verbatim (wav2vec2, pega repetição que o Whisper esconde) + identificação de voz (ECAPA)
python3 -c "import transformers, speechbrain" 2>/dev/null || $P "transformers==4.49.0" "speechbrain==1.1.2" "numpy<2"
python3 -c "import df" 2>/dev/null || $P deepfilternet "av==16.1.0"
# acha a pasta do pacote SEM importar (o import é justamente o que quebra antes do patch)
F=$(python3 -c "import importlib.util,os;print(os.path.dirname(importlib.util.find_spec('df').origin))")/io.py
sed -i 's/^from torchaudio.backend.common import AudioMetaData/AudioMetaData = object/' "$F"
if [ ! -d ~/.cache/DeepFilterNet/DeepFilterNet3 ]; then
  mkdir -p ~/.cache/DeepFilterNet && cd ~/.cache/DeepFilterNet && \
  curl -sLO https://cdn.jsdelivr.net/gh/Rikorose/DeepFilterNet@main/models/DeepFilterNet3.zip && unzip -qo DeepFilterNet3.zip
fi
python3 -c "import faster_whisper, df, torch; print('ambiente pronto para editar')"
