cd ~/projetos/psyop
j(){ mkdir -p f/$1; ffmpeg -v error -y -i clip/$1.mp4 -vf "$2" -q:v 3 f/$1/%04d.jpg; }
for x in riso rua taxi skate tenis duelo; do j $x "hue=s=0,eq=contrast=1.25:brightness=0.02,scale=540:540" & done
j danca "hue=s=0,eq=contrast=1.25,crop=1080:1080:110:0,scale=720:720" & j basq "hue=s=0,eq=contrast=1.2,scale=1080:1080" & j ator "hue=s=0,eq=contrast=1.2,scale=1080:1080" & wait; for d in f/*; do echo $d $(ls $d|wc -l); done
