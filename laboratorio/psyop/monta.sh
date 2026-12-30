n=$1; ffmpeg -v error -y -framerate 30 -i q/$n/%04d.jpg -i out/$n.wav -vf "scale=out_range=tv:out_color_matrix=bt709:flags=accurate_rnd+full_chroma_int,format=yuv420p" -c:v libx264 -preset slow -crf ${2:-16} -maxrate 45M -bufsize 60M -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv -c:a aac -b:a 256k -shortest -movflags +faststart out/teste_$n.mp4
ls -la out/teste_$n.mp4; ffprobe -v error -show_entries format=duration -of csv=p=0 out/teste_$n.mp4
ffmpeg -v error -y -i out/teste_$n.mp4 -vf "fps=4,scale=120:-2,tile=16x3" -frames:v 1 -update 1 st/final_$n.jpg
