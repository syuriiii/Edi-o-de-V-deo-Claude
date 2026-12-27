#!/usr/bin/env bash
# STEP 1 — mechanical analysis of a reference video.
# IDIOMA=en|auto quando a referência não for em português
# usage: analyze.sh reference.mp4|https://link workdir [crop x0,y0,x1,y1 if the edit sits inside a mockup]
set -euo pipefail
V="$1"; O="$2"; CROP="${3:-}"; D="$(cd "$(dirname "$0")" && pwd)"
mkdir -p "$O"
case "$V" in http://*|https://*)   # link (YouTube, TikTok, Instagram público...): baixa antes de medir
  command -v yt-dlp >/dev/null || python3 -m pip install -q yt-dlp
  yt-dlp --no-warnings -q --no-playlist --js-runtimes node -f 'bv*+ba/b' --merge-output-format mp4 --write-info-json -o "$O/referencia.%(ext)s" "$V" \
    || { echo "Não deu para baixar o link. Instagram costuma exigir login: peça o arquivo do vídeo."; exit 1; }
  V="$O/referencia.mp4";;
esac
ffprobe -v error -show_entries format=duration:stream=codec_type,width,height,r_frame_rate -of compact "$V" | tee "$O/probe.txt"
echo "== cuts (scene > 0.25)"
ffmpeg -hide_banner -i "$V" -vf "select='gt(scene,0.25)',showinfo" -vsync vfr -f null - 2>&1 | { grep -oE "pts_time:[0-9.]+" || true; } | cut -d: -f2 | tee "$O/cuts.txt" | tr '\n' ' '; echo
echo "== loudness"
ffmpeg -hide_banner -i "$V" -af ebur128=framelog=quiet -f null - 2>&1 | { grep -E "I:|LRA:" || true; } | tee "$O/loudness.txt"
ffmpeg -v error -y -i "$V" -vn -ac 1 -ar 16000 "$O/audio16.wav"
ffmpeg -v error -y -i "$V" -vn -c:a aac -b:a 192k "$O/audio.m4a"
python3 -I "$D/contact_sheet.py" "$V" "$O/sheets" 2 $CROP
echo "== transcribe (word timestamps)"
python3 -I "$D/transcribe.py" "$O/audio16.wav" "$O/words.json" "${WHISPER:-medium}" "${IDIOMA:-pt}" 2>/dev/null | tail -1
echo "done -> $O  (now LOOK at $O/sheets/sheet_*.jpg)"
