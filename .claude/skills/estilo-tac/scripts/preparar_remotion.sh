#!/usr/bin/env bash
# Monta o projeto Remotion dos motions TAC numa pasta de trabalho (FORA do repositório).
# Uso: bash preparar_remotion.sh ~/projetos/<nome>/edit
set -e
AQUI="$(cd "$(dirname "$0")/.." && pwd)"
DEST="${1:?informe a pasta do projeto, ex.: ~/projetos/natal/edit}"
mkdir -p "$DEST"
cp -r --update=none "$AQUI/remotion/." "$DEST/"
mkdir -p "$DEST/public/fonts" "$DEST/public/sfx" "$DEST/public/broll"
cp "$AQUI"/fontes/BebasNeue-400.ttf "$AQUI"/fontes/Inter-600.ttf "$AQUI"/fontes/Inter-700.ttf "$DEST/public/fonts/"
cp "$AQUI"/assets/sons/*.mp3 "$DEST/public/sfx/"
[ -f "$DEST/public/outro.mp4" ] || python3 "$AQUI/scripts/gerar_assinatura.py" "$DEST/public/outro.mp4"
(cd "$DEST" && [ -d node_modules ] || npm install --silent)
echo "Pronto: $DEST"
echo "Falta: public/base.mp4 (base decupada), public/broll/*.mp4 e a trilha em public/sfx/ (scripts/audio_search.py music ...)."
