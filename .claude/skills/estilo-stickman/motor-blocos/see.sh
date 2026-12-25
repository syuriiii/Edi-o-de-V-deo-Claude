#!/bin/bash
# see.sh nome t1,t2,... [colunas] [largura]
D=/tmp/claude-0/s/140073506920/scratchpad; rm -rf $D/$1; IFS=, read -ra T <<< "$2"; n=${#T[@]}; P=(); for w in 0 1 2; do L=(); for ((i=w;i<n;i+=3)); do L+=(${T[i]}); done; [ ${#L[@]} -gt 0 ] && { (IFS=,; node render.mjs stills "${L[*]}" $D/$1) & P+=($!); }; done; wait
cd $D/$1 && ffmpeg -y -v error -pattern_type glob -i '*.jpg' -vf "scale=${4:-480}:-1,tile=${3:-4}x$(( (n+${3:-4}-1)/${3:-4} ))" -frames:v 1 ../$1.jpg
