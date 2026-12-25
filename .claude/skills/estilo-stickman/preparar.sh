#!/usr/bin/env bash
# Baixa o projeto original completo (com fontes, sons e vídeos de referência), na versão que foi testada.
# Uso: bash preparar.sh [destino]   (padrão: ~/projetos/_stickman)
set -e
AQUI=$(cd "$(dirname "$0")" && pwd)
D=${1:-$HOME/projetos/_stickman}
V=cfe229e
if [ ! -d "$D/.git" ]; then
  mkdir -p "$(dirname "$D")"
  if ! GIT_LFS_SKIP_SMUDGE=1 git clone -q https://github.com/doorlessai/stickman-video-director "$D"; then
    echo "Projeto original fora do ar. Use a cópia do código em $AQUI/motor (sem fontes extras, sons e vídeos de referência)."; exit 1
  fi
fi
git -C "$D" checkout -q "$V"
S="$D/skills/directing-stickman-videos"
cd "$S" && npm ci --ignore-scripts --no-audit --no-fund --silent
node scripts/autopilot.mjs doctor
echo "Pronto: $S"
