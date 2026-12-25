#!/usr/bin/env bash
# Prepara o ambiente do estilo Vox (depois do instalar.sh da raiz). Idempotente. Modelos em ~/.cache/vox
set -e
python3 -c "import cv2, onnxruntime, mido, soundfile, piper" 2>/dev/null || python3 -m pip install -q opencv-python-headless "numpy<2" onnxruntime mido soundfile piper-tts
[ -f /usr/share/sounds/sf2/FluidR3_GM.sf2 ] || (apt-get install -y -qq fluidsynth fluid-soundfont-gm || (apt-get update -qq && apt-get install -y -qq fluidsynth fluid-soundfont-gm)) >/dev/null
M=${VOX_MODELOS:-~/.cache/vox}; mkdir -p "$M"; H=https://huggingface.co; P=rhasspy/piper-voices/resolve/main/pt/pt_BR/faber/medium/pt_BR-faber-medium.onnx
baixa() { [ -s "$M/$1" ] || { curl -fsL -o "$M/$1.tmp" "$2" && mv "$M/$1.tmp" "$M/$1"; }; }
baixa birefnet.onnx $H/onnx-community/BiRefNet_lite-ONNX/resolve/main/onnx/model.onnx & a=$!
baixa pt_BR-faber-medium.onnx $H/$P & b=$!
baixa pt_BR-faber-medium.onnx.json $H/$P.json & c=$!
wait $a; wait $b; wait $c
echo "estilo-vox pronto"
