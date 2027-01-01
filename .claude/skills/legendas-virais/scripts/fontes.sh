#!/usr/bin/env bash
# Baixa as fontes que não podem ficar no repositório (públicas para baixar, mas não para redistribuir).
set -e; D="$(cd "$(dirname "$0")/.." && pwd)/fontes/baixadas"; mkdir -p "$D"
pega(){ # slug  arquivo-dentro-do-zip  nome-final
  [ -s "$D/$3" ] && return 0; T=$(mktemp -d)
  if curl -fsSL -m 40 -A "Mozilla/5.0" "https://dl.dafont.com/dl/?f=$1" -o "$T/a.zip" && unzip -o -q -j "$T/a.zip" -d "$T/z"; then
    f=$(find "$T/z" -iname "$2" | head -1); [ -n "$f" ] && cp "$f" "$D/$3" && echo "fonte ok: $3" || echo "AVISO: $2 não veio no zip"
  else echo "AVISO: não baixou $1 (o motor usa a reserva livre)"; fi; rm -rf "$T"; }
pega coolvetica "Coolvetica Rg.otf" Coolvetica.otf
pega relationship_of_melodrame "Relationship*.ttf" Melodrame.ttf
pega hey_november "Hey November.ttf" HeyNovember.ttf
