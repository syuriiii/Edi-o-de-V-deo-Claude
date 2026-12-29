#!/usr/bin/env bash
# Voice Studio AI: prepara (só na primeira vez) e abre no navegador. Linux e macOS.
set -euo pipefail
cd "$(dirname "$0")"
CASA="${VOICE_STUDIO_HOME:-$HOME/.voice-studio-ai}"; AMB="$CASA/venvs/app"; PY="$AMB/bin/python"
export PATH="$HOME/.local/bin:$PATH"
if ! command -v ffmpeg >/dev/null || ! command -v ffprobe >/dev/null; then
  echo "Falta o FFmpeg. Instale e rode de novo:"; echo "  Ubuntu/Debian: sudo apt install ffmpeg"; echo "  macOS: brew install ffmpeg"; exit 1
fi
if ! command -v uv >/dev/null; then
  if command -v pip3 >/dev/null && pip3 install --user --quiet uv 2>/dev/null; then :
  elif command -v brew >/dev/null; then brew install uv
  else echo "Falta o uv (gerenciador de Python, gratuito). Instale por https://docs.astral.sh/uv/ e rode de novo."; exit 1; fi
fi
MARCA="$AMB/.requisitos"
if [ ! -x "$PY" ] || ! cmp -s backend/requirements.txt "$MARCA"; then
  echo "Preparando o estúdio (só na primeira vez)..."
  [ -x "$PY" ] || uv venv -q --python 3.12 "$AMB"
  uv pip install -q --python "$PY" -r backend/requirements.txt
  cp backend/requirements.txt "$MARCA"
fi
cd backend && exec "$PY" -m vsa "$@"
