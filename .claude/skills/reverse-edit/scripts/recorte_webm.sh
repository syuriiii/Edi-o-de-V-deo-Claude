#!/usr/bin/env bash
# Recorta a pessoa e grava WebM com transparência, para texto ATRÁS dela (campo "recorte" da cena "fala").
# uso: recorte_webm.sh clipe_30fps.mp4 saida.webm [inicio_s] [duracao_s]   (~0,2 s por quadro; recorte só o trecho usado)
# Com inicio_s > 0, use como "src" o mesmo trecho já cortado, para "ini" valer igual nos dois arquivos.
# FIRME=2.2 aperta a borda da máscara (use quando há cor viva atrás da pessoa, ex.: cena "recorte" da tipografia-cinetica).
# FPS=24 grava em 24 quadros (estilo letreiro-seriado).
set -euo pipefail; export FPS="${FPS:-30}"
D="$(cd "$(dirname "$0")/../../estilo-uchoa/scripts" && pwd)"; T=$(mktemp -d); mkdir "$T/trabalho"; I="${3:-0}"; L=(${4:+-t "$4"})
[ -s ~/.cache/estilo-uchoa/rvm_resnet50_fp32.onnx ] || bash "$D/instalar.sh"
TAM=$(ffprobe -v error -select_streams v:0 -show_entries stream=width,height -of csv=p=0:s=x "$1")   # vertical ou deitado
ln -s "$(realpath "$1")" "$T/bruto.mp4"
python3 "$D/recortar_pessoa.py" "$T" --inicio "$I" --tam "$TAM" ${4:+--dur "$4"}
ffmpeg -v error -y -ss "$I" "${L[@]}" -i "$1" -i "$T/trabalho/alpha.mp4" -filter_complex "[0]fps=${FPS:-30}[v];[1]format=gray${FIRME:+,lutyuv=y=clip((val-128)*$FIRME+118\\,0\\,255)}[a];[v][a]alphamerge,format=yuva420p" \
  -an -c:v libvpx-vp9 -crf 18 -b:v 0 -row-mt 1 -cpu-used 5 -auto-alt-ref 0 "$2"
rm -r "$T"; echo "-> $2"
