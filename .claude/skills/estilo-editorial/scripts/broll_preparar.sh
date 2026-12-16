#!/usr/bin/env bash
# Prepara um B-roll (vídeo ou foto) para o plano: corta o trecho, iguala a cor ao vídeo e acha o foco.
# uso: broll_preparar.sh <origem.mp4|.jpg> <inicio_s> <duracao_s> <saida em public/broll/bN.mp4|.jpg> <base.mp4> <t_base>
#   <base.mp4>/<t_base>: momento do vídeo da pessoa para igualar a cor (grade_match, força 0.6).
#   Foto: só copia (o Remotion dá o movimento Ken Burns sozinho) e imprime o foco.
set -e
S="$(cd "$(dirname "$0")" && pwd)"; SRC="$1"; SS="$2"; LEN="$3"; OUT="$4"; BASE="$5"; TB="$6"
case "${SRC,,}" in
  *.jpg|*.jpeg|*.png|*.webp) cp "$SRC" "$OUT"; python3 "$S/focus_point.py" "$OUT" 2>/dev/null | tail -1 || true; exit 0;;
esac
CUBE="${OUT%.*}.cube"
python3 "$S/grade_match.py" --ref "$BASE" --ref-t "$TB" --src "$SRC" --src-t "$SS" "$(python3 -c "print($SS+$LEN/2)")" --out "$CUBE" --strength 0.6 >/dev/null 2>&1 || CUBE=""
ffmpeg -v error -y -ss "$SS" -t "$LEN" -i "$SRC" -vf "${CUBE:+lut3d=$CUBE,}scale=w='if(gt(iw,ih),-2,1080)':h='if(gt(iw,ih),1080,-2)',fps=30" -an -c:v libx264 -crf 17 -pix_fmt yuv420p "$OUT"
echo "foco: $(python3 "$S/focus_point.py" "$OUT" 2>/dev/null | tail -1)"
