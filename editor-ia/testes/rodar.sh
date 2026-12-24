#!/usr/bin/env bash
# Teste ponta a ponta com material sintético (2 câmeras com offset conhecido, outra voz, retake, fotos).
# Obrigatório antes de todo commit que mexe em edicao/ (regras/00-fluxo-de-mudanca.md). Leva ~30 s.
set -e
R="$(cd "$(dirname "$0")/.." && pwd)"; T=$(mktemp -d); cd "$T"
python3 "$R/testes/gerar_material.py" >/dev/null
ffmpeg -v error -y -f lavfi -i testsrc2=s=1280x720:r=30 -i a0.wav -t 40 -c:v libx264 -preset ultrafast -c:a aac -shortest cam0.mp4
ffmpeg -v error -y -f lavfi -i mandelbrot=s=1280x720:r=30 -i a1.wav -t 37.6 -c:v libx264 -preset ultrafast -c:a aac -shortest cam1.mp4
python3 -c "
from PIL import Image, ImageDraw
for i,(c,s) in enumerate([((180,60,40),(900,1200)),((40,120,200),(1600,900))]):
    im=Image.new('RGB',s,c); ImageDraw.Draw(im).ellipse([s[0]*.2,s[1]*.2,s[0]*.8,s[1]*.8],fill=(240,220,120)); im.save(f'foto{i}.jpg')"
mkdir -p proj/trabalho proj/fotos && cp foto*.jpg proj/fotos/ && cp palavras.json proj/trabalho/transcricao.json
"$R/editar" preparar --fonte cam0.mp4 cam1.mp4 --projeto proj >/dev/null
python3 - <<'PY'
import json; mc=json.load(open("proj/trabalho/multicam.json"))
off=mc["cameras"][1]["offset"]; assert abs(off+2.345)<0.002, f"sincronia errada: {off}"
f={x["id"]:x for x in json.load(open("proj/trabalho/falas.json"))["falas"]}
assert f["S001"]["voz"]=="O" and f["S001"]["sugestao"]=="sai", "não separou a outra voz/bastidor"
assert f["S002"]["sugestao"]=="sai", "não achou o retake"
print("ok: sincronia exata, outra voz e retake detectados")
PY
cp "$R/testes/historia_exemplo.json" proj/trabalho/historia.json
"$R/editar" montar --projeto proj --rascunho >/dev/null
grep -q "tudo certo" proj/conferencia.md || { cat proj/conferencia.md; exit 1; }
echo "ok: montagem + conferência verdes ($T)"
