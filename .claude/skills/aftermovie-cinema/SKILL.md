---
name: aftermovie-cinema
description: Aftermovie de cinema 16:9 para evento da igreja (vigília, reunião, Virada da Honra) com fala do pastor sobre os takes, mini-história bíblica no meio com narrador, motion do evento na virada e final na logo oficial. Use quando pedirem "aftermovie da vigília", "aftermovie igual ao Família ao Pé da Cruz", "aftermovie com história da Bíblia", "Virada da Honra", ou mandarem os takes da vigília. Para recap curto só no ritmo da música, sem história, use a skill aftermovie.
---

# Aftermovie de cinema (fala + história + motion)

Horizontal 1920x1080, 30 qps. Nasceu do teste da Virada da Honra (31/12/2026), feito a partir da referência "Família ao Pé da Cruz".
Projeto fora do Git (`~/projetos/<nome>/`), com um `plano.py`. Modelo comentado: `exemplos/plano_virada_da_honra.py`.

## Roteiro em 4 atos (a ideia, não a fórmula)
1. **Silêncio** (10% do tempo): rostos em oração no escuro, uma frase forte, o símbolo do evento (relógio 23:59) andando na batida.
2. **Abre**: a música entra e a igreja aparece. Um take a cada 1 ou 2 batidas. A fala vem por cima; as palavras dela viram letreiro atrás da pessoa.
3. **Parada seca + história**: tela preta, lugar e data, tarja de cinema, narrador, e a frase principal na voz do próprio ator.
   Um contador de anos atravessa da história até hoje.
4. **A maior virada**: volta tudo na explosão da música, mosaico, versículo com marca-texto, símbolo completa e vira a logo.
**Nunca deixe um trecho cair em "take + voz + música"** (o usuário não gostou dessa parte da referência): a cada ~8 s algo muda
(letreiro, janela, três painéis, mosaico, silêncio, motion). Em vídeo de 3 min, repita abre/para mais vezes, com outra ideia a cada volta.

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
5. `python3 $S/motor.py cache`, depois `foto folha.jpg 1 5 9.4 ...` e **olhe** antes de `python3 $S/motor.py video`.
6. `python3 $S/som.py` → `efeitos-sonoros/scripts/cinema.py montar $PROJETO/som/cinema.json --saida final.mp4` → leia `som/prova.md`.
   Os tempos dos golpes e das camas no `som.py` são os do teste: refaça para o vídeo novo, cada um com o porquê.
7. `revisao-final` e só então entregue. Em aftermovie ela acusa cada pausa com música como silêncio (é de propósito); os outros avisos,
   como fim de palavra cortado, prove um por um na gravação original e conte ao usuário.

## Regras que valem sempre
- Voz ~13 dB à frente; a música começa a baixar 0,45 s antes da fala e volta em 0,9 s. Corte brusco só nas duas paradas de propósito.
- Take em pé de baixa qualidade: três painéis lado a lado (`tri=[...]`), nunca esticado na tela toda. Take 4K em pé: corta 16:9 com `fy`.
- Cena de série: corte que deixe a marca do canal fora do quadro (`fx`, `z`) e evite trecho com legenda queimada.
- Elemento de luz da identidade sempre com borda dissolvida (`el()` já faz): recorte reto aparece.
- Versículo: confira o texto e a versão na fonte. Trecho com reticências e referência completa.
- Voz do narrador no teste: Chatterbox pt-BR (Voice Studio). O narrador final pode vir do Gemini (`VOZ-GEMINI.md`). Troque o arquivo em `F` e acerte `C`.
- Nada de zoom de entrada em todo take, efeito sem motivo na imagem ou desfoque de fundo atrás de pessoa.
