#!/bin/bash
# render.sh duracao : 4 partes em paralelo
cd ~/projetos/casa-abandonada/motor; D=$1; mkdir -p ../clipes; P=()
for i in 0 1 2 3; do a=$(python3 -c "print(round($D*30*$i/4)/30)"); b=$(python3 -c "print(round($D*30*($i+1)/4)/30)"); node render.mjs video ../clipes/p$i.mp4 30 $a $b > ../clipes/p$i.log 2>&1 & P+=($!); done; for p in ${P[@]}; do wait $p || exit 1; done
cd ../clipes; printf "file 'p%d.mp4'\n" 0 1 2 3 > l.txt; ffmpeg -y -v error -f concat -safe 0 -i l.txt -c copy ../imagem.mp4; ffprobe -v error -select_streams v -show_entries stream=width,height,nb_frames,duration -of csv ../imagem.mp4
