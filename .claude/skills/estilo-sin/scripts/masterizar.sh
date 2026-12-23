#!/bin/bash
# Refaz só o áudio do Remotion (música/efeitos), masteriza em -14 LUFS / pico -1.2 dB e troca no vídeo legendado, sem recomprimir a imagem.
# Uso: masterizar.sh <projeto/edit> <video_legendado.mp4>   (o bundle fica em edit/b)
set -e
E=$1; V=$(realpath "$2"); cd "$E"
npx remotion bundle src/index.ts --out-dir=b >/dev/null 2>&1
npx remotion render b Edit out/mix.wav --codec=wav >/dev/null 2>&1
G=$(ffmpeg -hide_banner -i out/mix.wav -af loudnorm=print_format=json -f null - 2>&1 | python3 -c "import sys,json;t=sys.stdin.read();print(-14-float(json.loads(t[t.rindex('{'):])['input_i']))")
ffmpeg -v error -y -i "$V" -i out/mix.wav -map 0:v -map 1:a -c:v copy -af "volume=${G}dB,aresample=192000,alimiter=limit=0.84:attack=4:release=60:level=0,aresample=48000" -c:a aac -b:a 256k -shortest -movflags +faststart "${V%.mp4}_m.mp4"
mv "${V%.mp4}_m.mp4" "$V"
ffmpeg -hide_banner -i "$V" -af loudnorm=print_format=summary -f null - 2>&1 | grep -E "Input (Int|True)"
