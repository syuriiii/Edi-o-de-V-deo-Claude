---
name: estilo-retro-prata
description: Kit "RETRÔ prata" de retrospectiva horizontal 16:9 da FJU (letras prata 3D, tira de filme, play vermelho, fundo escovado azul que muda de cor por evento), feito para a Retrô 2026 da FJU Brasilândia. Monta fotos, vídeos curtos, artes oficiais, narração e música por evento no Remotion, com som em cada movimento, mapa do Brasil do Ide e capa final. Use quando pedirem "retrospectiva" com esse visual, "RETRÔ prata", "igual à Retrô da Brasilândia", ou retrospectiva feita só de fotos + narração (a versão pixel/videogame é a `estilo-retro-fju`).
---

# Retrô prata

Leia o `MANUAL.md` inteiro antes de montar. Entrega só com `REVISÃO FINAL: LIBERADO ✅` (skill `revisao-final`).

1. Projeto fora do Git: `~/projetos/<nome>/` com `drive/ narr/ sfx/ musica/ rt/` (copie `motor/` para `rt/` e rode `npm i`).
   Nos scripts, troque `PROJETO_AQUI` pela pasta: `sed -i "s#PROJETO_AQUI#$P#" scripts/*.py`.
2. Fotos: `fotos.py` (vira e melhora) → `sheets.py` (olhar todas) → `rostos.py` (acha os rostos) → `recorte.py` (recorte p/ texto atrás).
3. `kit.py` (artes, logos, fundos por cor) e `luz.py` (queima de filme, brilhos).
4. Narração + tempo de cada palavra em `narr/palavras.json`; música em `musica/seg/<bloco>.wav` com refrão em `musica/blocos.json`; separar com demucs.
5. `linha.py` é o roteiro: cenas e textos presos à palavra falada, cortes na batida, refrão depois da fala. É o exemplo de 2026: troque os blocos.
6. `node render.mjs pacote` → `P=<projeto> bash st.sh nome 5 quadros` para olhar → `node render.mjs partes pasta 0-199,...`.
7. Testemunhos longos: `dep.py` (corta só as pontas) → `compor.py`; vídeo já entregue que mudou: `plano.py` → `montar.py`.
8. `voz.py` (limpa depoimentos) → `mix.py` (mistura) → `ouve.py` (transcreve) → `revisar.py`.
