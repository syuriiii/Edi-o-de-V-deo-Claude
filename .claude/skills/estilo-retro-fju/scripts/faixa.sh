#!/bin/bash
# faixa.sh parte.mp4 saida.jpg ini n passo : folha 8 colunas a partir do quadro ini da parte
ffmpeg -v error -y -ss $(python3 -c "print($3/30)") -i $1 -vf "select='not(mod(n,$5))',scale=320:-2,tile=8x$(( ($4+7)/8 ))" -frames:v 1 -fps_mode vfr -q:v 3 $2
