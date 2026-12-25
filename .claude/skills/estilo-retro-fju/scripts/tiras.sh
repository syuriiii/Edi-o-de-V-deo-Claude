# tiras.sh parte.mp4 saida.jpg [passo] -> folha com 1 quadro a cada N
ffmpeg -v error -y -i $1 -vf "select='not(mod(n,${3:-10}))',scale=384:-2,tile=8x7" -frames:v 1 -q:v 4 $2
