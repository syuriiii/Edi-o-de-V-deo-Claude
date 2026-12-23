#!/bin/bash
# Folha de conferência do Remotion: stills.sh <projeto/edit> "quadro quadro ..." → edit/st.jpg
cd "$1"; npx tsc --noEmit || exit 1; npx remotion bundle src/index.ts --out-dir=b >/dev/null 2>&1; mkdir -p st
echo $2 | tr ' ' '\n' | xargs -P4 -I{} npx remotion still b Edit st/{}.png --frame={} --scale=0.35 >/dev/null 2>&1
montage $(for f in $2; do echo -label $f st/$f.png; done) -tile 8x -geometry 290x+4+4 st.jpg
