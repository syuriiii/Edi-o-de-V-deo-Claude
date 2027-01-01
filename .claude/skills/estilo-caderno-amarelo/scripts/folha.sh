#!/usr/bin/env bash
# junta quadros/ numa folha só: folha.sh <projeto> [colunas]
cd "$1"; ls quadros/*.jpg | sed "s/^/file '..\//;s/$/'/" > quadros/l.txt; n=$(ls quadros/*.jpg | wc -l); c=${2:-7}
ffmpeg -v error -y -f concat -safe 0 -i quadros/l.txt -vf "scale=270:-1,tile=${c}x$(( (n+c-1)/c )):padding=4" -frames:v 1 folha.jpg
