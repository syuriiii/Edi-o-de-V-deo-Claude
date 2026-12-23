#!/usr/bin/env bash
# Auditoria de fala cortada (trava) + render + legenda + master + conferência. Uso: finalizar.sh <projeto> <NOME_SAIDA>   (demora: rodar em segundo plano)
set -eo pipefail
P="$(cd "$1" && pwd)"; N="$2"; S="$(cd "$(dirname "$0")" && pwd)"; T="$S/../../tratamento-voz/scripts"; rm -f "$P/ren.ok"
python3 "$S/../../revisao-final/scripts/revisar.py" "$P" --ajustar 2>/dev/null   # trava: palavra cortada, voz vazando, silêncio, retake (sem liberação manual)
python3 "$T/conferir_voz.py" "$P"
cd "$P/edit"; npx remotion bundle src/index.ts --out-dir=b >/dev/null; npx remotion render b Edit out/edit.mp4 --crf=16 2>&1 | tail -1
python3 "$S/legendar.py" out/edit.mp4 --palavras "$P/trabalho/final/palavras.json" --edicao src/roteiro.json --saida "$P/final/$N.mp4" | tail -1
bash "$S/masterizar.sh" "$P/edit" "$P/final/$N.mp4"; touch "$P/ren.ok"; echo "PRONTO $P/final/$N.mp4"
