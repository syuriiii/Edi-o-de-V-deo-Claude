#!/usr/bin/env bash
# preparar.sh <pasta do projeto>: monta o projeto e gera personagem + cenários (~5 min, tudo em código)
set -e; D="$(cd "$(dirname "$0")" && pwd)"; S="$(dirname "$D")"; P="$1"; mkdir -p "$P/f"; cp -R "$S/estilo-3d/motor/." "$P/"; cp -R "$D/motor/." "$P/"; cd "$P"; npm i --ignore-scripts >/dev/null
PW=$(node -e "console.log(require('path').dirname(require.resolve('playwright/package.json')))"); ln -sfn "$PW" node_modules/playwright; ln -sfn "$(dirname "$PW")/playwright-core" node_modules/playwright-core
for f in Anton-Regular BowlbyOne-Regular BebasNeue-Regular CourierPrime-Bold Kalam-400 PatrickHand-400 PermanentMarker-400 Inter-700 Inter-500 PlayfairDisplay-900 Tinos-400 PlayfairDisplay-MediumItalic Archivo-900 LondrinaSolid-900; do cp "$(find "$S" -name "$f.ttf" | head -1)" f/; done
EXTRA=1 node passes.mjs 18 1 alb id nor luz beleza palco pista
node camadas.mjs & for a in 0 24 48; do node cidade.mjs $a $((a+24)) 1 & done; wait
