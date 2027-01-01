---
name: direcao-musical
description: Direção musical de vídeo - analisa a faixa (BPM, batida, compasso, partes, crescendos, quedas, impactos, silêncios, tom), escolhe o trecho para a virada da música cair no grande momento, aponta os cortes ideais e baixa a música sob a fala. Tem catálogo local pesquisável de 1.443 trilhas liberadas, por clima, andamento e duração. Use quando pedirem "escolher a música", "trilha", "encaixar a música", "cortar na batida", "música que combina", "abaixar a música na fala" ou mandarem uma música para o vídeo. Nunca gera música.
---

# Direção musical

`M=.claude/skills/direcao-musical/scripts/musica.py`

## Fluxo
```
python3 $M buscar "tenso esperança" --bpm 70-100 --dur 60       # catálogo local; ou Mixkit: fluxo-rapido/scripts/buscar_musica.py
python3 $M baixar "Título" --saida P/trilha                      # grava CREDITOS.txt
python3 $M analisar P/trilha/x.mp3                               # mapa da faixa
python3 $M plano P/trilha/x.mp3 --projeto P [--alvo 15.2]        # precisa do som.py analisar antes; o alvo vem do grande_momento
python3 $M mixar --projeto P --sob-voz -10 --nas-pausas 4        # P/som/musica.wav, no tempo do vídeo
python3 .claude/skills/efeitos-sonoros/scripts/som.py montar --projeto P --musica P/som/musica.wav --musica-pronta --saida final.mp4
```
Referência de música ou de vídeo: `referencia ARQ --clima "épico"` mede o andamento e lista faixas liberadas parecidas.
Só com clipe no ritmo, sem fala: skill `aftermovie` (usa o mesmo detector de batida).

## De onde vem a música (nunca gerada)
1. Música que o cliente mandou, ou a do próprio evento.
2. **Mixkit** (`buscar_musica.py`, `buscar_trilha.py`): comercial, sem crédito.
3. **Catálogo local** (`catalogo/`, Kevin MacLeod, CC BY 4.0): comercial, **com o crédito na descrição do post**. Se o cliente não vai pôr crédito, não use.
4. Busca do Magnific (`estilo-sin/scripts/audio_search.py music`).

## Decidir como diretor
- **A música tem um papel**: empurrar, segurar, aliviar ou ironizar. Escreva qual antes de buscar.
- O clima vem da história, não do assunto. Vídeo de seguro pode pedir suspense e depois alívio.
- **Um encaixe só importa: a virada da faixa no grande momento do vídeo.** O `plano` procura por ele e explica.
- Comece num trecho que já funciona: nada de introdução vazia no 1º quadro.
- Mudou a emoção? Tire a música, troque de parte ou deixe silêncio. Volume baixo não é mudança de emoção.
- Corte na batida só quando não há fala: a frase inteira vale mais que o tempo forte. Faixa com "andamento solto" não tem grade confiável.
- Série de vídeos: uma faixa diferente para cada um, no mesmo clima.

## Volume
A regra do manual do cliente ganha sempre. Sem regra: fala para a câmera `--sob-voz -8`; narração `-11` a `-13` (o usuário achou 7 dB muito perto);
`--nas-pausas 4` faz a música voltar quando ninguém fala. **Música nunca some por descuido**: confira o nível no `relatorio.md`.

## Precisão medida (29/12/2026)
BPM: 6 de 6 faixas com gabarito e 14 de 14 reais (duas com metade ou dobro do valor publicado). Batida: F 0,987 e erro de 6 ms (o librosa, usado antes, 0,902 e 26 ms).
Em duas faixas alteradas por nós: queda e entrada forçadas achadas com até 0,2 s de erro, silêncio com até 0,06 s. Crescendo: achado nas duas, com
começo e fim a até 2 s. Ele também aponta mudanças da própria música: use como sugestão e confira no `plano`. Sem o `beat_this`, cai para o librosa e avisa.
