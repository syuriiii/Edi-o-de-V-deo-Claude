---
name: estilo-colagem
description: Estilo "colagem documental 2.5D" tirado por engenharia reversa do vídeo de referência "Work with us / Book a call" (história do elevador do Otis). Vídeo narrado 9:16 sem apresentador, feito de ilustrações recortadas em camadas com câmera virtual e profundidade, movimento a 12 fps, texto Instrument Serif Italic em tarja teal/azul palavra por palavra, flash negativo no impacto, cartões de papel, fotos antigas em preto e branco, retícula de impressão. Use quando pedirem "estilo colagem", "estilo do elevador", "estilo Otis", "estilo documentário", "vídeo de colagem", "igual ao vídeo Work with us" ou "engenharia reversa" desse vídeo.
---

# Estilo colagem documental 2.5D

Não é estilo de um cliente: serve para qualquer tema contado como história. Leia o `MANUAL.md` inteiro antes de montar.

1. Na raiz do repositório: `bash instalar.sh`. Trabalhe em `~/projetos/<nome>/` (nada de vídeo, peça ou áudio no Git).
2. **Roteiro**: frases curtas, 45–70 s (estrutura no manual). Se o usuário não mandou narração, confirme se é voz dele ou voz de IA.
3. **Narração** em `audio/voz.mp3` → transcreva com tempos por palavra (faster-whisper, `word_timestamps=True`). Os tempos mandam em tudo.
4. **Peças** em `pecas/`: material do usuário tem prioridade. O que faltar é ilustração criada para o vídeo (não é busca de B-roll):
   gere no Magnific com os prompts do manual e recorte o fundo.
5. **`cena.json`**: escreva por um script Python (copie `exemplos/faz_cena.py`; o resultado está em `exemplos/cena_farol.json`).
6. **Prova**: `python3 .claude/skills/estilo-colagem/scripts/colagem.py --projeto P --quadros 0.9,2.4,...`
   (1 quadro por frase, com ela já completa). Corrija todo AVISO e olhe os PNGs de `P/quadros/`.
7. **Render**: mesmo comando sem `--quadros` → `P/final.mp4`. Só som: `--so-audio`.
   **Obrigatório, mesmo que o usuário não peça:** `python3 .claude/skills/revisao-final/scripts/revisar.py P/final.mp4` (skill `revisao-final`).
   Ela aponta e não trava. Pausa de narração e quadro parado podem ser do estilo; o resto, corrija ou explique ao usuário.
8. Confira a folha de quadros do final e entregue.
