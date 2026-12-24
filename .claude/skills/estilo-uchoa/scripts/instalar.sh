#!/usr/bin/env bash
# Ambiente do estilo-uchoa (rodar 1x por conversa). Idempotente.
set -e
command -v ffmpeg >/dev/null || (apt-get update -qq && apt-get install -y -qq ffmpeg)
python3 -c "import faster_whisper, onnxruntime, numpy, PIL" 2>/dev/null || \
  python3 -m pip install -q --disable-pip-version-check faster-whisper onnxruntime numpy pillow
# Modelo de recorte (RobustVideoMatting ResNet50, ~107 MB) fica fora do repositório
M=~/.cache/estilo-uchoa; mkdir -p $M
[ -s $M/rvm_resnet50_fp32.onnx ] || curl -sL -o $M/rvm_resnet50_fp32.onnx \
  https://github.com/PeterL1n/RobustVideoMatting/releases/download/v1.0.0/rvm_resnet50_fp32.onnx
python3 -c "import faster_whisper, onnxruntime; print('estilo-uchoa: ambiente pronto')"
