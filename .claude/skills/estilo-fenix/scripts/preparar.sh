#!/usr/bin/env bash
# Prepara a pasta de trabalho da Fênix (rodar 1x por conversa, depois do instalar.sh da raiz). Idempotente.
# Uso: bash .claude/skills/estilo-fenix/scripts/preparar.sh [pasta]   (padrão: ~/projetos/fenix)
set -e
SKILL="$(cd "$(dirname "$0")/.." && pwd)"
PROJ="${1:-${FENIX_PROJ:-$HOME/projetos/fenix}}"
mkdir -p "$PROJ"/{raw,clean,edl,analysis,verbatim,trans,work,out,tmp,prints,cards} "$HOME/.fonts"
cp -n "$SKILL"/fontes/*.otf "$HOME/.fonts/" && fc-cache -f >/dev/null 2>&1 || true
python3 -m pip install -q --disable-pip-version-check transformers torchvision pdfplumber fonttools --index-url https://download.pytorch.org/whl/cpu --extra-index-url https://pypi.org/simple 2>/dev/null || true
mkdir -p "$PROJ/motion/public"
cp -r "$SKILL/motion/src" "$SKILL/motion/render.mjs" "$SKILL/motion/package.json" "$PROJ/motion/"
cp -n "$SKILL"/fontes/*.otf "$PROJ/motion/public/"
[ -d "$PROJ/motion/node_modules/remotion" ] || (cd "$PROJ/motion" && npm i --silent)
[ -f "$PROJ/scripts/decoupage.json" ] || { mkdir -p "$PROJ/scripts"; echo '{}' > "$PROJ/scripts/decoupage.json"; }
echo "export FENIX_PROJ=$PROJ"
echo "pasta Fênix pronta em $PROJ"
