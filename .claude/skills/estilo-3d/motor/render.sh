#!/usr/bin/env bash
# Render final em 4 partes simultâneas. uso (na pasta do projeto): bash render.sh <duração em s>
set -e; D=$1; export GL=${GL:-swiftshader} PR=1.5; L=()
for i in 0 1 2 3; do a=$(python3 -c "print(round(round($D*30*$i/4)/30,4))"); b=$(python3 -c "print(round(round($D*30*($i+1)/4)/30,4))"); node render.mjs video p$i.mp4 30 $a $b > p$i.log 2>&1 & L+=($!); done
for p in "${L[@]}"; do wait $p; done
printf "file '%s'\n" p0.mp4 p1.mp4 p2.mp4 p3.mp4 > partes.txt; ffmpeg -v error -y -f concat -safe 0 -i partes.txt -c copy imagem.mp4; ffprobe -v error -show_entries stream=nb_frames,duration -of csv imagem.mp4
