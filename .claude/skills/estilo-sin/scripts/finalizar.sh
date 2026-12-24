#!/usr/bin/env bash
# Auditoria de fala cortada (trava) + render + legenda + master + conferência. Uso: finalizar.sh <projeto> <NOME_SAIDA>   (demora: rodar em segundo plano)
set -eo pipefail
P="$(cd "$1" && pwd)"; N="$2"; S="$(cd "$(dirname "$0")" && pwd)"; T="$S/../../tratamento-voz/scripts"; rm -f "$P/ren.ok"
python3 "$T/auditar_cortes.py" "$P"    # sai com erro se houver fala cortada: não renderiza
python3 "$S/../../decupagem-profissional/scripts/liberar_decupagem.py" "$P"    # trava da decupagem (alertas e folha)
python3 "$S/../../revisao-final/scripts/letra/revisar.py" "$P" --ajustar    # trava: letra por letra (palavra cortada, voz vazando, retake)
python3 "$T/conferir_voz.py" "$P"
cd "$P/edit"; npx remotion bundle src/index.ts --out-dir=b >/dev/null; npx remotion render b Edit out/edit.mp4 --crf=16 2>&1 | tail -1
python3 "$S/legendar.py" out/edit.mp4 --palavras "$P/trabalho/final/palavras.json" --edicao src/roteiro.json --saida "$P/final/$N.mp4" | tail -1
bash "$S/masterizar.sh" "$P/edit" "$P/final/$N.mp4"; touch "$P/ren.ok"; echo "RENDER PRONTO $P/final/$N.mp4 (falta a revisão final, abaixo)"
python3 "$S/../../revisao-final/scripts/revisar.py" "$P/final/$N.mp4" --projeto "$P"    # só entregue com LIBERADO
