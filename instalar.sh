#!/usr/bin/env bash
# Prepara o ambiente para editar (rodar 1x no começo de cada conversa nova). Idempotente.
set -e
RAIZ="$(cd "$(dirname "$0")" && pwd)"
command -v ffmpeg >/dev/null || (apt-get update -qq && apt-get install -y -qq ffmpeg)
P="python3 -m pip install -q --disable-pip-version-check"
python3 -c "import faster_whisper, gdown, rapidfuzz, numpy, PIL" 2>/dev/null || $P faster-whisper gdown rapidfuzz numpy pillow
python3 -c "import torch, torchaudio" 2>/dev/null || $P torch torchaudio --index-url https://download.pytorch.org/whl/cpu
# OpenCV (detecção de rosto do pos:auto nos destaques); <4.11 mantém numpy<2, que o DeepFilterNet exige
python3 -c "import cv2" 2>/dev/null || $P "opencv-python-headless<4.11" "numpy<2"
python3 -c "import df" 2>/dev/null || $P deepfilternet "av==16.1.0"
# baixa vídeo de referência por link (sempre a última versão: os sites mudam e a antiga para de funcionar)
$P -U yt-dlp || echo "aviso: yt-dlp não atualizou (só afeta baixar referência por link)"
python3 -c "import transformers, soundfile, num2words" 2>/dev/null || $P transformers soundfile num2words   # revisão letra por letra
# torchvision de placa de vídeo + torch de CPU quebra o transformers inteiro (alinhador de palavras): troca pelo de CPU
python3 -c "import torchvision" 2>/dev/null || $P --force-reinstall --no-deps torchvision --index-url https://download.pytorch.org/whl/cpu
python3 -c "import beat_this, librosa" 2>/dev/null || $P "librosa<0.11" beat-this einops rotary-embedding-torch   # direcao-musical: batida e compasso
# acha a pasta do pacote SEM importar (o import é justamente o que quebra antes do patch)
F=$(python3 -c "import importlib.util,os;print(os.path.dirname(importlib.util.find_spec('df').origin))")/io.py
sed -i 's/^from torchaudio.backend.common import AudioMetaData/AudioMetaData = object/' "$F"
if [ ! -d ~/.cache/DeepFilterNet/DeepFilterNet3 ]; then
  mkdir -p ~/.cache/DeepFilterNet && cd ~/.cache/DeepFilterNet && \
  curl -sfLO --retry 4 --retry-delay 3 --retry-all-errors https://cdn.jsdelivr.net/gh/Rikorose/DeepFilterNet@main/models/DeepFilterNet3.zip && unzip -qo DeepFilterNet3.zip || echo "aviso: modelo de limpeza de voz não baixou; rode de novo"
fi
bash "$RAIZ/.claude/skills/legendas-virais/scripts/fontes.sh" || true   # fontes das legendas virais que não podem ficar no Git
python3 -c "import faster_whisper, df, torch; print('ambiente pronto para editar')"
