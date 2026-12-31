---
name: aftermovie-cinema
description: Aftermovie de cinema 16:9 para evento da igreja (vigília, reunião, Virada da Honra) com fala do pastor sobre os takes, mini-história bíblica no meio com narrador, motion do evento na virada e final na logo oficial. Use quando pedirem "aftermovie da vigília", "aftermovie igual ao Família ao Pé da Cruz", "aftermovie com história da Bíblia", "Virada da Honra", ou mandarem os takes da vigília. Para recap curto só no ritmo da música, sem história, use a skill aftermovie.
---

# Aftermovie de cinema (fala + história + motion)

Horizontal 1920x1080, 30 qps. Nasceu do teste da Virada da Honra (31/12/2026), feito a partir da referência "Família ao Pé da Cruz".
Projeto fora do Git (`~/projetos/<nome>/`), com um `plano.py`. Modelo comentado: `exemplos/plano_virada_da_honra.py`.

## O que o usuário reprovou na 1ª versão (31/12/2026): não repita
"Tá horrível": relógio aparecendo em tela cheia várias vezes; serifa dourada em degradê; telas de motion separadas da imagem; filtro bege lavado; take tremido; "passa a cena, troca".
Ele quer **imersão no tema do começo ao fim, clímax de verdade e uma edição que faça milagre com take fraco**.

## Direção (a ideia, não a fórmula)
1. **Um fio só: o tema do evento.** Escreva em uma frase a pergunta que o vídeo faz e a resposta que ele dá. Virada da Honra: "neste ano, quem você honrou?" →
   Eli honrou os filhos mais do que a Deus → "nesta noite, nós escolhemos honrar" → "… honrarei aqueles que me honram, …" → a contagem vira 2027.
2. **O objeto do evento cruza a cena em doses pequenas** (o véu da referência; aqui, o aro e o ponteiro de cobre da arte): passa pela câmera, varre a tela trocando o take,
   vira túnel. Inteiro, só no clímax e no fecho. Nunca a mesma passagem duas vezes seguidas.
3. **Clímax**: contagem 5-4-3-2-1 em cima da batida, o ponteiro dá uma volta por batida e descobre o take seguinte; no zero, golpe, fogos, número gigante, logo em arco como na arte.
4. **Texto de cartaz**: Anton gigante branca, **uma** cor de destaque (cobre `#ffb066`) só na palavra do tema; legenda pequena em Bricolage 500. A serifa fica só na logo.
   Gigante abaixo do rosto (y ~800); atrás da pessoa quando houver recorte.
5. **Banco de imagem de cinema** (`estilo-tac/scripts/broll_stock.py`) para o que não é a igreja: o ano passando, dinheiro, celular, céu, glória, fogos. Nunca show nem outra igreja no lugar da nossa.
   Coverr com marca "coverr+": fora. Clipe antigo do Mixkit só existe em 720p (troque 1080 por 720 no link).
6. **Tratamento que salva take ruim**: `noite()` no `motor.py` (a parede clara desce e esfria, a pele fica; sem máscara, sem contorno; em foto, `rosto()` devolve a cor da pele ao brilho da testa, senão ele fica azul: confira um rosto em tamanho cheio) + trama de LED da `estilo-doc-led` (`remotion/tela.py`) + clarão no corte.
7. Imagem literal a cada 0,4 a 0,8 s nos trechos rápidos (`arquivo-ensaio`); a história bíblica respira mais, sem LED.
8. **Palavra e imagem dizem a mesma coisa**: "É ABRAÇAR" pede abraço na tela, "É OUVIR" pede ouvido. Brasa e faísca só onde há fogo na cena.
**Nunca deixe um trecho cair em "take + voz + música".**

## Passo a passo
`S=.claude/skills/aftermovie-cinema/scripts` · `export PROJETO=~/projetos/<nome>`
1. Takes do Drive (`python3 -m gdown --folder`) → `python3 $S/triagem.py $PROJETO/takes --saida $PROJETO/triagem`. **Olhe todas as folhas.**
   Fora: bebê ou criança em destaque, mão no nariz, bocejo, celular, cara estranha, chão. Se a criança estiver num take que vale
   muito: `borra=[(seg, x, y, raio), ...]` no take desfoca só o rosto, acompanhando.
2. Falas: transcreva, escolha 4 a 6 frases completas. Limpeza: `audio-profissional/scripts/separar_musica.py` (tira música e
   ambiente) e depois `python3 $S/voz.py voz.wav voz_pro.wav`. Transcreva de novo: se perdeu palavra, use menos limpeza.
3. Música: **uma faixa só, em pedaços** (sobe, some, explode), assim tudo fica no mesmo tom. Meça a batida com `beat_this` no trecho
   usado; meio centésimo de erro por batida aparece no fim. Trilha do teste: "We Will Get It" (Mixkit 598): cai até
   52,9 s, abre em 52,98 s, some em ~178 s, explode em 183,87 s; 0,78 s por batida. Outro vídeo da mesma série = outra música.
4. `plano.py`: tempos sempre em batidas (`b1`, `b3`); boca aparecendo = `ini` calculado para a fala casar com a imagem.
5. **Base** (takes, cor, cortes, sem texto): `motor.py cache`, `motor.py foto folha.jpg 1 5 9.4 ...`, **olhe**, `motor.py pessoa` (recorte do pastor de costas) e `motor.py render INI FIM parte.mp4` em 8 partes.
6. **Motions em Remotion** (`remotion/`, copie para `$PROJETO/rm`, `npm i`): a base entra em `public/base.mp4`; `node stills.mjs 9.3 17.2 80.5` mostra quadros soltos, `node video.mjs INI FIM saida.mp4` renderiza;
   `python3 tela.py entrada.mp4 saida.mp4 N` dá o acabamento de LED. Refez só um trecho? Passe a lista `arquivo:primeiro_quadro:quantos,...` no lugar da entrada. Passagens da `transicoes-gl` em trechos curtos cortados à parte (queima de filme na chegada do profeta, dissolução no menino → Samuel), nunca no vídeo inteiro.
   Textura de foto no 3D: só monte a cena depois que todas carregarem, senão ela sai vazia.
   Som: `som.py` → `efeitos-sonoros/scripts/cinema.py montar $PROJETO/som/cinema.json --saida final.mp4` → leia `som/prova.md`. Os tempos são os do teste: refaça, cada som com o porquê.
   `python3 $S/cobertura_voz.py final.mp4` diz quanto a voz está à frente em cada frase (mínimo ~13 dB).
7. `revisao-final` e só então entregue. Em aftermovie ela acusa cada pausa com música como silêncio (é de propósito); os outros avisos,
   como fim de palavra cortado, prove um por um na gravação original e conte ao usuário.

## Chegaram os takes: é só encaixar
`motor.py vagas` lista cada cena da igreja com número, segundo e duração. Escreva `$PROJETO/takes.json`:
`{"7": {"a": "/caminho/take.mp4", "i": 3.2, "fy": 0.4}}` (i = segundo do take, fy = altura do rosto) e renderize a base de novo.
Corte, texto, motion e som não mudam.

## Regras que valem sempre
- Voz ~13 dB à frente; a música começa a baixar 0,45 s antes da fala e volta em 0,9 s. Corte brusco só nas duas paradas de propósito.
- Take em pé de baixa qualidade: três painéis lado a lado (`tri=[...]`), nunca esticado na tela toda. Take 4K em pé: corta 16:9 com `fy`.
- Cena de série: corte que deixe a marca do canal fora do quadro (`fx`, `z`) e evite trecho com legenda queimada.
- Versículo: confira o texto e a versão na fonte. Trecho com reticências e referência completa.
- Voz do narrador no teste: Chatterbox pt-BR (Voice Studio). O narrador final pode vir do Gemini (`VOZ-GEMINI.md`). Troque o arquivo em `F` e acerte `C`.
- Nada de zoom de entrada em todo take, efeito sem motivo na imagem ou desfoque de fundo atrás de pessoa.
