cd PROJETO_AQUI/render
f(){ ffmpeg -nostdin -y -v error -i e/e$1.mp4 -an -threads 2 -c:v libx264 -preset medium -crf $CRF -maxrate 9M -bufsize 18M -color_range tv -colorspace bt709 -color_primaries bt709 -color_trc bt709 l/t$1.mp4 && mv l/t$1.mp4 l/l$1.mp4; }
export -f f; export CRF=$1; shift; printf '%s\n' "$@" | xargs -P 3 -I{} bash -c 'f {}'
echo LEVE-FIM
