#!/bin/bash
# render em 4 partes (repete a que falhar), junta e coloca o som. Uso, na pasta do projeto: bash render.sh final.mp4
set -e; N=$(python3 -c "import json;print(json.load(open('rm/src/dados.json'))['total'])"); : > pt.txt
for k in 0 1 2 3; do r=$((N*k/4))-$((N*(k+1)/4-1)); ok=
 for t in 1 2 3; do (cd rm && node render.mjs ../pt_$k.mp4 $r) > pt.log 2>&1 && ok=1 && break; echo "parte $k falhou, tentando de novo"; done
 [ -n "$ok" ] || { tail -5 pt.log; exit 1; }; echo "file 'pt_$k.mp4'" >> pt.txt; echo "parte $k ok"; done
ffmpeg -v error -y -f concat -i pt.txt -c copy mudo.mp4
ffmpeg -v error -y -i mudo.mp4 -i base/mix.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 320k -movflags +faststart "$1"
