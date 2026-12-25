---
name: estilo-retro-prata
description: Kit "RETRÔ prata" de retrospectiva horizontal 16:9 da FJU (letras prata 3D, tira de filme, play vermelho, fundo escovado azul que muda de cor por evento), feito para a Retrô 2026 da FJU Brasilândia. Monta fotos, vídeos curtos, artes oficiais, narração e música por evento no Remotion, com som em cada movimento, mapa do Brasil do Ide e capa final. Use quando pedirem "retrospectiva" com esse visual, "a mesma ideia da retrô da Brasilândia", "outra retrospectiva dos eventos do ano", "RETRÔ prata", "igual à Retrô da Brasilândia", ou retrospectiva feita só de fotos + narração (a versão pixel/videogame é a `estilo-retro-fju`).
---

# Retrô prata

Leia o `MANUAL.md` e o `NARRACAO.md` inteiros antes de montar. Entrega só com `REVISÃO FINAL: LIBERADO ✅` (skill `revisao-final`).

## Retrospectiva nova
1. `bash scripts/novo.sh ~/projetos/<nome>`: cria as pastas, copia motor e scripts com o caminho certo, instala e baixa o detector de rostos.
2. Material do cliente em `drive/<evento>/`; pasta ou arquivo com ARTE ou LOGO no nome não entra como foto. Artes em `artes.json`.
3. Preparar: `fotos_novo.py` → `sheets.py` (olhar todas) → `cenario.py` → `luz.py` → `rostos.py` → `recorte.py` (só para texto atrás da pessoa).
4. Narração pela receita do `NARRACAO.md`, em `narr/00.mp3`, `01.mp3`...; `narr.py` grava e mostra o segundo de cada palavra.
5. Música: um trecho por bloco em `musica/seg/<id>.wav`, com folga antes e depois; `{"bpm","c"}` em `musica/blocos.json`; separar a voz: `demucs --two-stems=vocals -o musica/dm musica/seg/*.wav`.
6. Roteiro: `scripts/blocos.py` (já vem do `blocos_modelo.py`). As cenas prontas estão em `blocos_brasilandia_2026.py`; com mini história antes de cada evento e versículo no final, em `blocos_historias_2026.py` (MANUAL, "Versão com mini histórias"). Rodar `linha.py`.
7. Efeitos em `sfx/` com os nomes da lista do MANUAL. Depois, do item 6 ao 8 da lista abaixo (olhar quadros, depoimentos, som, revisão final).

## Detalhe de cada script (projeto de 2026)
1. Projeto fora do Git: `~/projetos/<nome>/` com `drive/ narr/ sfx/ musica/ rt/` (copie `motor/` para `rt/` e rode `npm i`).
   Nos scripts, troque `PROJETO_AQUI` pela pasta: `sed -i "s#PROJETO_AQUI#$P#" scripts/*.py`.
2. Fotos: `fotos.py` (vira e melhora) → `sheets.py` (olhar todas) → `rostos.py` (acha os rostos) → `recorte.py` (recorte p/ texto atrás).
3. `kit.py` (artes, logos, fundos por cor) e `luz.py` (queima de filme, brilhos).
4. Narração + tempo de cada palavra em `narr/palavras.json`; música em `musica/seg/<bloco>.wav` com refrão em `musica/blocos.json`; separar com demucs.
5. `linha.py` é o motor do tempo (não mexer): prende cenas e textos à palavra falada, corta na batida, põe o refrão depois da fala. O roteiro fica em `blocos.py`.
6. `node render.mjs pacote` → `P=<projeto> bash st.sh nome 5 quadros` para olhar → `node render.mjs partes pasta 0-199,...`.
7. Testemunhos longos: `dep.py` (corta só as pontas) → `compor.py`; vídeo já entregue que mudou: `plano.py` → `montar.py`.
8. `voz.py` (limpa depoimentos) → `mix.py` (mistura) → `ouve.py` (transcreve) → `revisar.py`.
