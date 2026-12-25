#!/usr/bin/env bash
# Revisa, corrige os cortes, refaz decupado + voz e revisa de novo (Sin/estilos com Remotion). Uso: revisao_completa.sh <projeto>
P="$(cd "$1" && pwd)"; D="$(cd "$(dirname "$0")" && pwd)"; K="$D/../../.."; T="$K/tratamento-voz/scripts"; exec 9>/tmp/revisao.lock; flock 9; cd "$K/../.."
python3 "$D/boca.py" "$P" | tail -1   # quem está falando: a boca da pessoa mexe?
if [ "$2" != voz ]; then   # "voz" = só refaz a voz e confere (cortes já certos)
if [ "$2" != dec ]; then python3 "$D/revisar.py" "$P" --ajustar 2>/dev/null; python3 "$D/corrigir.py" "$P" cortes || { echo FIMREV; exit 2; }; fi   # "dec" = cortes já corrigidos, continua do decupado
python3 "$K/fluxo-rapido/scripts/editar.py" decupar --projeto "$P" > "$P/dec.log" 2>&1; grep -q PRONTO "$P/dec.log" || { tail -5 "$P/dec.log"; echo FIMREV; exit 2; }
python3 "$D/corrigir.py" "$P" tempos || { echo FIMREV; exit 2; }
[ -f "$P/trabalho/textos.txt" ] && python3 "$K/estilo-sin/scripts/alinhar_texto.py" "$P/final/decupado.mp4" "$P/final/decupado_relatorio.json" "$P/trabalho/textos.txt" "$P/trabalho/final/palavras.json" | tail -1   # texto conferido à mão, 1 linha por corte
fi
python3 "$T/tratar_voz.py" "$P/final/decupado.mp4" --cortes "$P/final/decupado_relatorio.json" --saida "$P/audio/voz_tratada.wav" | tail -1
rm -f "$P/trabalho/respiros.json"; python3 "$T/respiros.py" "$P" --so-som | tail -1; python3 "$T/varrer_respiros.py" "$P" --mutar | grep -v conso | tail -1   # respiro: só o som
python3 "$D/firmar_voz.py" "$P"; python3 "$D/boca.py" "$P" --calar
bash "$K/estilo-sin/scripts/preparar_remotion.sh" "$P/edit" "$P" | grep base_dur
echo "---- depois"; python3 "$D/revisar.py" "$P" --ajustar 2>/dev/null; echo FIMREV
