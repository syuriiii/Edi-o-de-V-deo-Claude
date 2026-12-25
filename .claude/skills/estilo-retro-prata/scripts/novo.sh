#!/bin/bash
# cria o projeto de uma retrospectiva nova: bash novo.sh ~/projetos/<nome>
set -e
P=$(realpath -m "$1"); K=$(cd "$(dirname "$0")/.." && pwd)
[ -n "$1" ] || { echo "uso: novo.sh <pasta>"; exit 1; }
[ -e "$P/rt" ] && { echo "$P ja tem projeto"; exit 1; }
mkdir -p "$P"/{drive,narr,musica/seg,sfx,render,scripts,rt/public}; cp -r "$K/motor/." "$P/rt/"; cp "$K"/scripts/* "$P/scripts/"
sed -i "s#PROJETO_AQUI#$P#g" "$P"/scripts/*; cp "$P/scripts/blocos_modelo.py" "$P/scripts/blocos.py"
mkdir -p ~/.u2net; Y=~/.u2net/yunet.onnx
[ "$(stat -c %s $Y 2>/dev/null || echo 0)" -gt 100000 ] || curl -fsSL -o $Y https://media.githubusercontent.com/media/opencv/opencv_zoo/main/models/face_detection_yunet/face_detection_yunet_2023mar.onnx
[ "$2" = sem-npm ] || (cd "$P/rt" && npm i --no-audit --no-fund --silent)
echo "pronto: $P"
