# montar_canto.sh mestre.mp4 com_som.mp4 saida.mp4 : boneca pequena no canto, video em tela cheia
cd ~/projetos/libras; V=$1; A=$2; O=$3; M=${O%.mp4}_mestre.mp4; rm -f pn.ffc
for k in 0 1 2 3; do python3 canto.py "$V" $((9039*k/4)) $((9039*(k+1)/4)) pt$k.mp4 & echo "file pt$k.mp4" >> pn.ffc; done; wait
ffmpeg -v error -y -f concat -safe 0 -i pn.ffc -c copy "$M"; echo MESTRE
X="-c:v libx264 -preset medium -b:v 2330k -maxrate 7000k -bufsize 11600k -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709"
ffmpeg -v error -y -i "$M" $X -pass 1 -passlogfile x2 -an -f null /dev/null
ffmpeg -v error -y -i "$M" -i "$A" -map 0:v -map 1:a $X -pass 2 -passlogfile x2 -c:a copy -movflags +faststart "$O"; echo MONTADO; ls -la "$O"
