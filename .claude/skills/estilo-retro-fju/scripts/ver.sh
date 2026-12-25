#!/bin/bash
# ver.sh saida.jpg f1,f2,... -> folha com quadros do filme
cd /root/projetos/retro-fju/remotion; node render.mjs stills $2 2>&1 | grep -iE "error|cannot" | head -5; python3 ../scripts/folhinha.py $1 ${2//,/ }
