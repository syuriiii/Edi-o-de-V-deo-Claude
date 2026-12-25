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
mkdir -p "$DEST/public/filme" "$DEST/public/fotos"; cp "$AQUI"/assets/filme/*.mp4 "$DEST/public/filme/"
(cd "$DEST" && { [ -d node_modules ] || npm install --silent; })
if [ -n "$2" ]; then
  V="$2/audio/voz_tratada.wav"   # limpeza + timbre + volume nivelado por fala (skill tratamento-voz)
  [ -f "$V" ] || python3 "$AQUI/../tratamento-voz/scripts/tratar_voz.py" "$2/final/decupado.mp4" --cortes "$2/final/decupado_relatorio.json" --saida "$V"
  # fim do vídeo: continua com a imagem REAL do bruto debaixo da transição (nunca quadro congelado). "cauda": {"ini","fim"} no cortes.json escolhe o trecho (ex.: antes de a pessoa virar o rosto)
  python3 - "$2" "$V" "$DEST/public/base.mp4" <<'PY'
import json, os, subprocess, sys
P, V, O = sys.argv[1:]; s = json.load(open(P + "/final/decupado_relatorio.json"))["segmentos_detalhe"][-1]; A = json.load(open(P + "/trabalho/frases.json"))["arquivos"][s["arq"]]; c = json.load(open(P + "/trabalho/cortes.json")).get("cauda", {})
q = lambda f, e: subprocess.check_output(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", e, "-of", "csv=p=0", f], text=True).split()[0].strip(",")
dec = P + "/final/decupado.mp4"; w, h, r = q(dec, "stream=width,height,r_frame_rate").split(","); n, d = map(int, r.split("/")); fps = n / d; fim = float(q(A, "stream=duration")); T = round(.36 * fps) / fps
a = c.get("ini", s["fim"]); b = min(c.get("fim", a + T), fim - .02)
if b - a < 1.5 / fps: a = max(0, b - .1)
# bruto acabou antes da hora: recua o corte (se já não há fala ali) em vez de deixar a cauda em câmera lenta
rec = 0; pw = P + "/trabalho/final/palavras.json"; dd = float(q(dec, "stream=duration"))
if not c and os.path.exists(pw) and T - (b - a) > .02:
    x = round((T - (b - a)) * fps + .49) / fps; ult = max(k["fim"] for k in json.load(open(pw))["palavras"])
    if ult + .2 < dd - x: rec = x; a -= x
tv = f"trim=end={dd - rec:.4f}," if rec else ""; ta = "a" + tv if rec else ""
z = float(s.get("zoom") or 1); cx, cy = s.get("cx", .5), s.get("cy", .4)   # a cauda leva o MESMO zoom do último take (sem isso a imagem dá um pulo)
est = T / (b - a); cd = O + ".cauda.mp4"
subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{a:.3f}", "-t", f"{b - a:.3f}", "-i", A, "-an", "-vf", f"scale={w}:{h}:force_original_aspect_ratio=increase,crop={w}:{h},crop=iw/{z}:ih/{z}:(iw-iw/{z})*{cx}:(ih-ih/{z})*{cy},scale={w}:{h}:flags=lanczos,setsar=1,setpts=(PTS-STARTPTS)*{est:.4f}" + f",fps={r}" + f",tpad=stop_mode=clone:stop_duration=1,trim=duration={T:.4f},format=yuv420p", "-c:v", "libx264", "-crf", "14", cd], check=True)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", dec, "-i", cd, "-i", V, "-filter_complex", f"[0:v]{tv}setsar=1,format=yuv420p,setpts=PTS-STARTPTS[a];[1:v]setpts=PTS-STARTPTS[b];[a][b]concat=n=2:v=1[v];[2:a]{ta}apad=pad_dur={T:.4f}[s]", "-map", "[v]", "-map", "[s]", "-r", r, "-c:v", "libx264", "-preset", "fast", "-crf", "14", "-pix_fmt", "yuv420p", "-ar", "48000", "-c:a", "aac", "-b:a", "256k", O], check=True); os.remove(cd)
print(f"fim: {b - a:.2f}s reais em {T:.2f}s | recuo {rec:.2f}s | zoom {z}")
PY
  python3 - "$DEST" <<'PY'
import json, subprocess, sys
d = sys.argv[1]; p = d + "/src/roteiro.json"; R = json.load(open(p))
s = json.loads(subprocess.check_output(["ffprobe", "-v", "error", "-select_streams", "v:0", "-count_packets", "-show_entries", "stream=nb_read_packets,r_frame_rate", "-of", "json", d + "/public/base.mp4"]))["streams"][0]
n, q = s["r_frame_rate"].split("/")
if not R.get("base"): R["itens"] = []   # roteiro ainda era a vitrine: começa vazio
R.update(base="base.mp4", fps=round(int(n) / int(q)), base_dur=round(int(s["nb_read_packets"]) * int(q) / int(n), 3))
json.dump(R, open(p, "w"), ensure_ascii=False, indent=1); print("base_dur =", R["base_dur"], "s")
PY
  python3 "$AQUI/scripts/emendas.py" "$2"
fi
echo "Pronto: $DEST"
echo "Falta: public/base.mp4, src/roteiro.json (peças e tempos), public/broll/*.mp4 e a trilha em public/sfx/."
