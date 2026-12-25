#!/usr/bin/env bash
# STEP 1 — mechanical analysis of a reference video.
# usage: analyze.sh reference.mp4 workdir [crop x0,y0,x1,y1 if the edit sits inside a mockup]
set -euo pipefail
V="$1"; O="$2"; CROP="${3:-}"; D="$(cd "$(dirname "$0")" && pwd)"
mkdir -p "$O"
ffprobe -v error -show_entries format=duration:stream=codec_type,width,height,r_frame_rate -of compact "$V" | tee "$O/probe.txt"
echo "== cuts (scene > 0.25)"
ffmpeg -hide_banner -i "$V" -vf "select='gt(scene,0.25)',showinfo" -vsync vfr -f null - 2>&1 | grep -oE "pts_time:[0-9.]+" | cut -d: -f2 | tee "$O/cuts.txt" | tr '\n' ' '; echo
echo "== loudness"
ffmpeg -hide_banner -i "$V" -af ebur128=framelog=quiet -f null - 2>&1 | grep -E "I:|LRA:" | tee "$O/loudness.txt"
ffmpeg -v error -y -i "$V" -vn -ac 1 -ar 16000 "$O/audio16.wav"
ffmpeg -v error -y -i "$V" -vn -c:a aac -b:a 192k "$O/audio.m4a"
python3 -I "$D/contact_sheet.py" "$V" "$O/sheets" 2 $CROP
echo "== transcribe (word timestamps)"
python3 -I "$D/transcribe.py" "$O/audio16.wav" "$O/words.json" "${WHISPER:-medium}" 2>/dev/null | tail -1
echo "done -> $O  (now LOOK at $O/sheets/sheet_*.jpg)"
