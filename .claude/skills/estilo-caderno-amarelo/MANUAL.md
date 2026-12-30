# Manual do estilo caderno amarelo

Referência: Reel da @mari.chinarelli (teste do círculo de Torrance), 44,6 s, 720x1280, 30 fps. Tudo medido quadro a quadro.

## Identidade
| Item | Valor medido | No motor |
|---|---|---|
| Papel | RGB 254,187,24 (lido em BT.709), grade de 28 px, linha ~2 px só 11 níveis mais escura | `#FEBB18`, 42 px em 1080 |
| Tinta | RGB 39,37,39 (nunca preto puro) | `#272527` |
| Palavra gigante | família Helvetica condensada pesada, borda gasta, esticada para caber | TeX Gyre Heros Condensed Bold (semelhança 0,77 a 0,85), engordada + desgaste |
| Linha pequena | Poppins Bold minúscula, 48 px, sem ponto final | Poppins 700 |
| Palavra temática | letra de nuvem grudada, só em NUVEM e ASTRONAUTA | Gluten 900 (aproximação) |
| Cores do texto | papel: tinta. Fala: pequena branca, gigante amarela (branca em 2). Mídia: tudo amarelo, ou branca + amarela | automático |

- Bloco = linha pequena colada em cima da gigante, centro em ~48% da altura. A pequena já nasce no lugar final e as palavras só aparecem: nada anda para o lado.
- Gigante de 200 a 540 px de largura; altura de 95 (DECLINAR) a 436 (SER). A altura varia muito de propósito: é o que dá ritmo.
- Acento achatado, quase um traço.

## Movimento
- **Tudo entra e sai em corte seco**, no quadro da palavra. Sem fade, sem mola, sem sombra.
- **Esticada** (3 em 44 s: DESENHARIA?, ORIGINAL, COM QUE; e IDEIAS): largura fixa, altura cresce até 2,3x a partir do centro em 8 quadros. Curva: 0, 2, 8, 20, 50, 80, 94, 98, 100%. A linha pequena sobe junto.
- **Desenhos no círculo**: um a cada 4 quadros (0,13 s), 8 seguidos, depois círculo vazio. Som de tique em cada um.
- **Meio rosto**: entra gigante e borrado e pousa em 4 quadros; a palavra cresce de dentro da cabeça.
- **Zoom na pessoa**: seco 1,28x junto da palavra (RÁPIDA), 1,17x (ARTISTA), e crescendo até 1,25x em ~8 quadros (DECLINAR). Fora isso a câmera é parada.
- **Imagem no alto**: 36% da tela, esfumada, entra em 13 quadros e sai em 8. É o único fade do vídeo.

## Ritmo e estrutura
- Papel 41%, pessoa 46%, mídia 12%. Palavra gigante a cada ~1,7 s. Tela de papel dura 3,5 a 5 s, com 2 a 4 blocos dentro.
- Abre com 0,7 s de pessoa em movimento e já corta para o papel com a pergunta.
- Pergunta para quem assiste = sempre papel. Dado ou autoridade = pessoa com elemento atrás. História ou metáfora = mídia.
- O fim repete o objeto do começo (o círculo, agora no post-it) e devolve a pergunta. Corta seco, sem CTA nem logo.

## Som
- **Antes da virada (55% do vídeo): quase vazio.** Uma nota grave a cada 1,59 s e os sons das ações. A voz fica sozinha.
- Subida de 1,5 s, 0,2 s de silêncio, e **a batida (127 BPM) entra na 1ª palavra que fala com quem assiste** ("me responde").
- Depois da virada: música constante ~9 dB abaixo da voz. Volume final -14 LUFS.
- O `mixar.py` faz isso sozinho, tirando a nota grave da própria faixa.

## Inteligência: do roteiro para a tela
1. **Ache o objeto do roteiro** (na referência, o círculo). Ele aparece no gancho, vira ícone no meio e volta no final. Sem objeto claro, escolha um da lista de desenhos ou crie outro.
2. **Ache a virada**: onde o texto para de informar e cobra a pessoa. Marque em `virada`.
3. **Palavra gigante = a que mudaria o sentido se saísse** (verbo da ordem, número, conceito). Nunca artigo. "COM QUE" e "UM" da referência são só ritmo: use no máximo 1.
4. **Mostre ao pé da letra**: "ideias" sai da cabeça; "mundo" é o globo; "300 mil" vira 300K gigante; "evoluindo" é gráfico subindo; "declinar" encolhe e a câmera chega perto.
5. **Reserve a esticada** para pergunta ou palavra que a voz alonga. Mais de 4 por vídeo perde a graça.
6. **Frase de respiro sem nada**: na referência, 4,5 s só com legenda de uma palavra antes de ARTISTA. O vazio prepara a pancada.
7. Mídia: material do cliente, depois `broll-viral` ou banco livre. A letra temática só quando a palavra descreve a imagem.

## Variar de um vídeo para o outro
Troque: a cor do papel (se o cliente tiver marca), o objeto, os desenhos, quem abre (papel ou pessoa), quais 4 a 6 recursos entram, a faixa. `conferir.py` compara com o `historico.json` e acusa repetição.

## Não fazer
- Diabinho, demônio, chifre, caveira, boneco "do mal" (o `conferir.py` barra). Na prova, o diabinho virou pizza e a cara brava virou sorriso.
- Sombra, contorno, brilho ou emoji no texto. Mais de uma palavra gigante por bloco (fora do segundo andar).
- Texto sobre olhos ou boca; destaque com mais de 13 letras; palavra gigante por menos de 0,13 s.
- Copiar as frases, o rosto ou os clipes da referência em vídeo de cliente.

## Lacunas conhecidas
- A fonte gasta exata não foi identificada: a nossa é muito próxima (mesmas letras, desgaste parecido), não idêntica. A de nuvem é só parecida.
- Música e efeitos são outros, com a mesma lógica. Ninguém ouviu: níveis medidos. Peça para o usuário conferir de fone.
- A prova foi feita sem o bruto: o texto antigo foi apagado do vídeo pronto, e pode sobrar mancha leve embaixo das letras. Com bruto de verdade isso não existe.
- Fontes: Poppins e Gluten (OFL), TeX Gyre Heros (GUST), uso comercial livre.
