# montar.sh video_original saida.mp4 : painel + video a 72,5% + legenda
cd ~/projetos/libras; V=$1; A=$2; O=$3
if [ -z "$SO" ]; then for k in 0 1 2 3; do python3 painel.py $((9039*k/4)) $((9039*(k+1)/4)) pn$k.mkv & done; wait; fi
python3 - <<'P'
L=[l.strip().split('|') for l in open('leg.txt')];t=0;o=['ffconcat version 1.0'];r=lambda x:round(round(float(x)*30)/30,5)
for i,(a,b,_) in enumerate(L):
    a,b=r(a),r(b)
    if a-t>.01:o+=["file m/vz.png",f"duration {a-t:.5f}"]
    o+=[f"file m/l{i}.png",f"duration {b-a:.5f}"];t=b
o+=["file m/vz.png",f"duration {301.3-t:.5f}","file m/vz.png"];open('leg.ffc','w').write('\n'.join(o))
open('pn.ffc','w').write('\n'.join(f'file pn{k}.mkv' for k in range(4)))
P
convert m/cx.png -crop 1920x270+0+810 +repage m/vz.png
B="scale=out_color_matrix=bt709:out_range=tv"
ffmpeg -v error -y -loop 1 -framerate 30 -i m/fundo.png -i "$V" -f concat -safe 0 -i pn.ffc -f concat -safe 0 -i leg.ffc -filter_complex "[0:v]$B,format=yuv444p,setparams=colorspace=bt709[f];[1:v]setparams=colorspace=bt709:range=tv,scale=1344:756:flags=lanczos,format=yuv444p[v];[f][v]overlay=24:24:format=yuv444[a];[2:v]setparams=colorspace=smpte170m:range=tv,scale=in_color_matrix=smpte170m:out_color_matrix=bt709,format=yuv444p[p];[a][p]overlay=1398:64:format=yuv444[b];[3:v]fps=30,$B,format=yuva444p[l];[b][l]overlay=0:810:eof_action=repeat:format=yuv444,format=yuv420p[o]" -map "[o]" -frames:v 9039 -c:v libx264 -preset veryfast -crf 13 -colorspace bt709 -color_primaries bt709 -color_trc bt709 ${O%.mp4}_mestre.mp4
echo MESTRE
X="-c:v libx264 -preset medium -b:v 2330k -maxrate 7000k -bufsize 11600k -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709"
ffmpeg -v error -y -i ${O%.mp4}_mestre.mp4 $X -pass 1 -passlogfile x2 -an -f null /dev/null
ffmpeg -v error -y -i ${O%.mp4}_mestre.mp4 -i "$A" -map 0:v -map 1:a $X -pass 2 -passlogfile x2 -c:a copy -movflags +faststart "$O"; echo MONTADO; ls -la "$O"
