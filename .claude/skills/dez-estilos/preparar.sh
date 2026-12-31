#!/usr/bin/env bash
# preparar.sh <pasta do projeto>: monta o projeto (o personagem e os cenários são gerados na primeira vez que o produzir.py roda)
set -e; D="$(cd "$(dirname "$0")" && pwd)"; S="$(dirname "$D")"; P="$1"; mkdir -p "$P/f"; cp -R "$S/estilo-3d/motor/." "$P/"; cp -R "$D/motor/." "$P/"; cd "$P"; npm i --ignore-scripts >/dev/null 2>&1
PW=$(node -e "console.log(require('path').dirname(require.resolve('playwright/package.json')))"); ln -sfn "$PW" node_modules/playwright; ln -sfn "$(dirname "$PW")/playwright-core" node_modules/playwright-core
for f in Anton-Regular BowlbyOne-Regular BebasNeue-Regular CourierPrime-Bold Kalam-400 PatrickHand-400 PermanentMarker-400 Inter-700 Inter-500 PlayfairDisplay-900 Tinos-400 PlayfairDisplay-MediumItalic Archivo-900 LondrinaSolid-900; do cp "$(find "$S" -name "$f.ttf" | head -1)" f/; done
python3 -c "import cv2, numpy, PIL" 2>/dev/null || python3 -m pip install -q opencv-python-headless numpy pillow
echo "projeto pronto em $P"
