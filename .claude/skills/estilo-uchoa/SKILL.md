---
name: estilo-uchoa
description: Estilo de edição "Uchoa" — Reels 9:16 de fala com gancho polêmico/viral e, no corpo, imagens virais (cenas de filme/série, memes, prints de notícia) num retângulo ATRÁS da pessoa recortada, trocando a cada mudança de assunto, com legenda Creato Display Bold branca com sombra suave. Use quando pedirem "estilo Uchoa", "skill Uchoa", "igual àquele vídeo da Corrente do Bem", "imagem atrás de mim", "foto atrás dele conforme o assunto", "gancho com imagem polêmica", "gancho em tela dividida", "legenda entre as duas telas" ou "edita no mesmo estilo da referência com cena de filme/meme".
---

# Estilo Uchoa

1. Leia o `MANUAL.md` inteiro (valores aprovados, o que foi reprovado e o checklist ⚠️).
2. Ambiente: `bash .claude/skills/estilo-uchoa/scripts/instalar.sh`. Precisa de internet aberta para buscar imagens.
3. Projeto FORA do repo: `~/projetos/<nome>/bruto.mp4` (link do Drive: baixe com
   `curl -L -o bruto.mp4 "https://drive.usercontent.google.com/download?id=<ID>&export=download&confirm=t"`).
4. `python3 scripts/transcrever.py <proj>` → leia a fala, monte `<proj>/correcoes.json` (formato em `exemplos/correcoes_exemplo.json`)
   e confira os blocos com `python3 scripts/legendas.py <proj>`.
5. `python3 scripts/recortar_pessoa.py <proj>` (em segundo plano, ~0,2 s/quadro) → `python3 scripts/medir_cabeca.py <proj>`.
6. Divida a fala por assunto e escolha 1 imagem viral por assunto (MANUAL §4): `scripts/buscar_cenas_tmdb.py` (cenas de filme/série)
   e `scripts/buscar_imagem_pagina.py` (Know Your Meme, Wikipedia, Imgflip, notícia). Nada de banco de imagem.
7. Escreva `<proj>/timeline.json` (modelo: `exemplos/timeline_exemplo.json`) → `python3 scripts/previa_imagens.py <proj>` e
   OLHE a folha: enquadramento + checklist de conteúdo (MANUAL §8, nada sensual).
8. Teste o gancho: `python3 scripts/montar.py <proj> --saida <proj>/teste.mp4 --dur 6`, olhe quadros; depois render inteiro:
   `python3 scripts/montar.py <proj>` → `<proj>/final/video.mp4`.
9. Confira a folha de contato do final (1 quadro a cada 5 s) antes de entregar.
