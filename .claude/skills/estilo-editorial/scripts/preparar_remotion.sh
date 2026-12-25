#!/usr/bin/env bash
# Monta o projeto Remotion do estilo editorial numa pasta de trabalho (FORA do repositório).
# uso: bash preparar_remotion.sh <pasta_edit> <decupado.mp4> <plano.json>
#   copia o projeto, põe o decupado em public/base.mp4, gera o rastreio do rosto (src/rosto.json)
#   e o plano em src/plano.json. Rodar de novo só atualiza plano/vídeo (não reinstala).
set -e
AQUI="$(cd "$(dirname "$0")/.." && pwd)"
DEST="${1:?pasta, ex.: ~/projetos/x/edit}"; VID="${2:?decupado.mp4}"; PLANO="${3:?plano.json}"
mkdir -p "$DEST"
python3 -c "import cv2; cv2.CascadeClassifier" 2>/dev/null || pip install -q "opencv-python-headless<5" numpy pillow
cp -r --update=none "$AQUI/remotion/." "$DEST/"
mkdir -p "$DEST/public/broll" "$DEST/public/sfx"
# base 1080x1920 30 fps (o decupado já vem vertical; isto só garante o formato)
if [ "$(realpath "$VID")" != "$(realpath -m "$DEST/public/base.mp4")" ] && { [ ! -f "$DEST/public/base.mp4" ] || [ "$VID" -nt "$DEST/public/base.mp4" ]; }; then
  ffmpeg -v error -y -i "$VID" -vf "scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,fps=30" \
    -c:v libx264 -crf 17 -pix_fmt yuv420p -c:a aac -b:a 192k "$DEST/public/base.mp4"
  rm -f "$DEST/src/rosto.json"
fi
[ -f "$DEST/src/rosto.json" ] || python3 "$AQUI/scripts/face_track.py" "$DEST/public/base.mp4" "$DEST/src/rosto.json"
cp "$PLANO" "$DEST/src/plano.json"
(cd "$DEST" && [ -d node_modules ] || npm install --silent)
echo "Pronto: $DEST  →  cd $DEST && npx remotion still src/index.ts Edit q.png --frame=N  |  npx remotion render src/index.ts Edit out/final.mp4"
