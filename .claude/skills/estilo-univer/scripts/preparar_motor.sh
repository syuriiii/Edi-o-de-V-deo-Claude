#!/bin/bash
# copia o motor Remotion e as fontes para rm/ do projeto e instala. Uso, na pasta do projeto: bash preparar_motor.sh
set -e; D=$(cd "$(dirname "$0")/.." && pwd); mkdir -p rm/public/{f,img,sr} trabalho base
cp -r "$D/motor/." rm/; cp "$D"/fontes/*.ttf rm/public/f/; cd rm; npm install --no-audit --no-fund --silent; echo "motor pronto"
