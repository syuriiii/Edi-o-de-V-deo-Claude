#!/usr/bin/env bash
# quadros.sh roteiro.json pasta t1 t2 ...  (COMP=Piada FPS=30 para o piada-visual)  -> 1 quadro por tempo + folha.jpg (rápido: um só navegador)
R=$1; O=$2; shift 2; mkdir -p $O; rm -f $O/*.jpeg
B=$(mktemp -d); npx remotion bundle src/index.ts --out-dir $B/b --log=error >/dev/null
printf '%s\n' "$@" | xargs -P 3 -I{} sh -c 'n=$(python3 -c "print(round({}*'${FPS:-25}'))"); npx remotion still '$B'/b '${COMP:-Arquivo}' '$O'/$(printf %05d $n).jpeg --image-format=jpeg --props='$R' --frame=$n --scale=0.4 --log=error 2>&1 | grep -iE "error" '
ffmpeg -v error -y -pattern_type glob -i "$O/*.jpeg" -vf "tile=${COLS:-4}x${ROWS:-7}:padding=4" -frames:v 1 $O/folha.jpg
