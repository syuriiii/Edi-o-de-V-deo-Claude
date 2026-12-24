#!/usr/bin/env bash
# bash montar.sh <pasta do projeto> <pasta dos quadros renderizados> <saida.mp4>   (volume final -14 LUFS, pico -1)
set -euo pipefail
D=$1; Q=$2; O=$3; F=$(python3 -c "import json,sys;print(json.load(open(sys.argv[1]+'/projeto.json')).get('fps',30))" "$D")
G=$(ffmpeg -hide_banner -i "$D/mix0.wav" -af loudnorm=print_format=json -f null - 2>&1 | sed -n '/{/,/}/p' | python3 -c "import json,sys;print(-13.8-float(json.load(sys.stdin)['input_i']))")
ffmpeg -v error -y -i "$D/mix0.wav" -af "volume=${G}dB,aresample=192000,alimiter=limit=0.86:attack=3:release=60:level=0,aresample=48000" "$D/mix.wav"
ffmpeg -v error -y -framerate "$F" -i "$Q/%04d.jpg" -i "$D/mix.wav" -vf "scale=in_range=pc:out_range=tv:in_color_matrix=bt601:out_color_matrix=bt709,format=yuv420p" \
 -c:v libx264 -preset medium -crf 19 -maxrate 12M -bufsize 18M -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:a aac -b:a 256k -movflags +faststart -shortest "$O"
ffmpeg -hide_banner -i "$O" -af ebur128=peak=true -f null - 2>&1 | tail -14 | grep -E "I:|Peak:"
