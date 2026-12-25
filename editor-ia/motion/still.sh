#!/bin/bash
# uso: ./still.sh <saida.png> <quadro> '<props json>'
cd "$(dirname "$0")"
npx remotion still src/index.ts Galeria "$1" --frame="$2" --browser-executable=/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell --props="$3" 2>&1 | tail -2
