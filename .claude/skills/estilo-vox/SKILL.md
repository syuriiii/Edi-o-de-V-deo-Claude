---
name: estilo-vox
description: Estilo Vox (colagem de papel animada em 2.5D, "vox animation", "estilo vox", "estilo voz", "animação de recorte", "colagem", "aquele vídeo do Claude/Titanic") e engenharia reversa de vídeo de referência ("engenharia reversa", "reproduz esse vídeo", "nesse exato estilo"). Cria Reels 9:16 a partir de um texto ou narração, sem filmagem, com fotos de época recortadas com borda de papel, títulos vermelhos gigantes que sobem por trás dos recortes, câmera com profundidade, cenas ligadas por árvore/jornal/mergulho de câmera, bilhetes com checklist, manchete de jornal e som em cada entrada.
---

# Estilo Vox: colagem de papel animada

Leia o `MANUAL.md` inteiro antes de montar. Exemplo completo: `exemplos/santos_dumont.py` (4 cenas, 15 s). Vídeo longo com narração do cliente: `exemplos/24_horas.py` (7 cenas, 42 s: relógio, celular, porta em perspectiva, balança).
`V=.claude/skills/estilo-vox/scripts` · trabalhe em `~/projetos/<nome>/` (`img/`, `rec/`); mídia **nunca** vai para o Git.

1. `bash instalar.sh && bash $V/preparar.sh` (1x por conversa).
2. **Referência nova?** `python3 -I $V/engenharia_reversa.py ref.mp4 analise/ [--recorte L:A:X:Y]` → leia `resumo.md`, `falas.txt` e as folhas.
   Se for outro estilo, siga o MANUAL §8.
3. **Texto → voz.** Voz gravada do cliente (preferida; antes passe em `python3 $V/melhorar_voz.py bruto.mp3 voz.wav`, que mantém a duração) ou rascunho: `python3 $V/voz.py frases.json voz.wav`. Transcreva com tempo por palavra:
   toda entrada na tela cai em uma palavra.
4. **Cenas**: uma por frase (3 a 4 s). Para cada uma: 1 título gigante, 1 herói recortado, fundo, 1 detalhe de papel (MANUAL §3).
5. **Imagens** em `img/`: material do cliente primeiro; depois acervo de domínio público/CC0. Anote fonte e licença em `creditos.md`.
   Recorte: `python3 $V/recortar.py rec img/*.jpg`. Olhe cada recorte sobre fundo rosa antes de usar.
6. Copie o exemplo para `~/projetos/<nome>/roteiro.py` (ajuste o `sys.path` para `$V`) e escreva as cenas.
7. `VOX_PROJ=. python3 roteiro.py folha f.png 0.5,1.2,...` → olhe **toda** cena e transição; corrija; só então `render mudo.mp4` (uns 2 min).
8. `python3 $V/trilha.py musica.wav <dur> <bpm>` (alegre), `trilha_reflexiva.py musica.wav <dur> <virada_s> <final_s>` (piano e cordas, tema de fé/reflexão) ou trilha do cliente → `python3 $V/mixar.py mix.json mix.wav` → junte com ffmpeg (`-c:v copy`).
9. Confira o arquivo final: transcrição bate com o texto, -14 LUFS, folha de frames a 2,5 qps sem corte de título nem defeito.
