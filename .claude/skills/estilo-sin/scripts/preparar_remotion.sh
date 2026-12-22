#!/usr/bin/env bash
# Monta o projeto Remotion da Sin Seguros numa pasta de trabalho (FORA do repositório).
# Uso: bash preparar_remotion.sh ~/projetos/<nome>/edit [~/projetos/<nome>]
#   com o 2º argumento (projeto do editar.py) já monta public/base.mp4 = decupado + voz limpa, e grava base_dur no roteiro.json
set -e
AQUI="$(cd "$(dirname "$0")/.." && pwd)"
DEST="${1:?informe a pasta do projeto, ex.: ~/projetos/sin1/edit}"
mkdir -p "$DEST/public/fonts" "$DEST/public/sfx" "$DEST/public/broll"
cp -r --update=none "$AQUI/remotion/." "$DEST/"
cp "$AQUI"/fontes/BebasNeue-400.ttf "$AQUI"/fontes/Inter-600.ttf "$AQUI"/fontes/Inter-700.ttf "$DEST/public/fonts/"
cp "$AQUI"/assets/sons/*.mp3 "$DEST/public/sfx/"
(cd "$DEST" && { [ -d node_modules ] || npm install --silent; })
if [ -n "$2" ]; then
  V="$2/audio/voz_df.wav"; [ -f "$V" ] || V="$2/final/decupado.mp4"
  ffmpeg -v error -y -i "$2/final/decupado.mp4" -i "$V" -map 0:v -map 1:a -c:v copy -af loudnorm=I=-15:TP=-1.5:LRA=11 -ar 48000 -c:a aac -b:a 256k "$DEST/public/base.mp4"
  python3 - "$DEST" <<'PY'
import json, subprocess, sys
d = sys.argv[1]; p = d + "/src/roteiro.json"; R = json.load(open(p))
s = json.loads(subprocess.check_output(["ffprobe", "-v", "error", "-select_streams", "v:0", "-count_packets", "-show_entries", "stream=nb_read_packets,r_frame_rate", "-of", "json", d + "/public/base.mp4"]))["streams"][0]
n, q = s["r_frame_rate"].split("/")
if not R.get("base"): R["itens"] = []   # roteiro ainda era a vitrine: começa vazio
R.update(base="base.mp4", base_dur=round(int(s["nb_read_packets"]) * int(q) / int(n), 3))
json.dump(R, open(p, "w"), ensure_ascii=False, indent=1); print("base_dur =", R["base_dur"], "s")
PY
fi
echo "Pronto: $DEST"
echo "Falta: public/base.mp4, src/roteiro.json (peças e tempos), public/broll/*.mp4 e a trilha em public/sfx/."
