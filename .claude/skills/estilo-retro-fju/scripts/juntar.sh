#!/bin/bash
# junta as partes com a mixagem e comprime em 2 passagens: juntar.sh <partes/> <mix.wav> <saida.mp4> [kbps]
set -e; P=$1; M=$2; O=$3; K=${4:-3300}; T=$(mktemp -d)
for f in $(ls $P/p*.mp4 | sort); do echo "file '$(realpath $f)'"; done > $T/l.txt
ffmpeg -v error -y -f concat -safe 0 -i $T/l.txt -c copy -an $T/m.mp4
V="-c:v libx264 -preset medium -b:v ${K}k -maxrate $((K*3))k -bufsize $((K*5))k -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709"
ffmpeg -v error -y -i $T/m.mp4 $V -pass 1 -passlogfile $T/x -an -f null /dev/null
ffmpeg -v error -y -i $T/m.mp4 -i $M -map 0:v -map 1:a $V -pass 2 -passlogfile $T/x -c:a aac -b:a 256k -ar 48000 -shortest -movflags +faststart $O
mv $T/m.mp4 ${O%.mp4}_mestre.mp4; rm -r $T; ls -la $O; ffprobe -v error -show_entries format=duration:stream=nb_frames,codec_name -of csv=p=0 $O
