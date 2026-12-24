#!/usr/bin/env bash
# Ambiente do aftermovie (1x por conversa, idempotente). Whisper e DeepFilterNet vêm do instalar.sh da raiz do repo.
# Ambiente próprio isolado: librosa (batidas), OpenCV 4.10 (rosto; o 5.x não tem detector de rosto), Pillow.
set -e
V=/root/venv-aftermovie
if ! $V/bin/python -c "import librosa, soundfile, scipy, cv2, PIL; cv2.CascadeClassifier" 2>/dev/null; then
  python3 -m venv $V
  $V/bin/pip install -q --disable-pip-version-check librosa soundfile scipy pillow "opencv-python-headless==4.10.0.84"
fi
$V/bin/python -c "import librosa, cv2; print('aftermovie pronto: librosa', librosa.__version__, '| opencv', cv2.__version__)"
