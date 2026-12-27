# Manual: estilo Doc LED

Referência: Reel DgGECDuRJZI (@dopemotionzone), 55,5 s, 1440x1080 (4:3), 30 qps, analisado quadro a quadro em 27/12/2026.
"Medido" = número tirado do arquivo. "Olho" = lido nos quadros, sem medida.

## O que faz o estilo
1. **Ritmo**: 103 trocas de imagem em 55 s (contando o salto de zoom dentro da matéria); mediana 0,47 s, menor 0,2 s, maior 1,5 s (medido).
   Cena nova a cada 1 a 3 palavras. A imagem mostra o que é dito: nome → a pessoa ou o prédio; dinheiro → cédula; abstrato → laboratório, código, cidade, pintura.
2. **Tela de LED** em tudo, inclusive no texto: trama de 4,6 px nos dois eixos (medido), azul e vermelho separados cerca de 1 px, borda desfocada, brilho nas luzes altas.
3. **Clarão no corte**: a imagem nova entra estourada e assenta em 6 a 8 quadros. Às vezes, 2 quadros com a metade de baixo em negativo (`inverte`).
4. **Abertura em mosaico 3x3**: imagem única desfocada → cada quadro pisca branco e vira outra cena → o do meio fica preto com o número → todos viram a cena seguinte.
5. **Matéria real**: começa com a página inteira, salta para o trecho, marca-texto laranja RGB (196,107,13) (medido) correndo com a fala. Legenda oculta nessa hora.
6. **Final**: fundo lilás-claro RGB (242,234,243) (medido); cada palavra nasce de uma tarja preta; só a palavra do comentário é grande e pesada.

## Direção: o roteiro escolhe os elementos
**Fixo (a identidade):** textura de LED, Bricolage + itálica, texto no centro, imagens curtas que mostram o que é dito, laranja no marca-texto, som em cada ação.
**Livre (muda a cada vídeo):** abertura, ordem, quais elementos entram, cores das cenas, ritmo, tamanho dos textos e fechamento. Não precisa usar todos; 2 ou 3 bem escolhidos bastam.

1. Leia tudo e responda: qual é a frase que a pessoa vai lembrar? Onde a história vira? O tom é espanto, tensão, admiração, humor, esperança?
2. Escolha pelo que a frase FAZ, não pela posição dela:

| A frase... | Pode virar |
|---|---|
| dá um número que impressiona | gigante sobre uma imagem só; ou mosaico de tudo que ele representa; ou número no preto, sem imagem |
| afirma algo que duvidam | matéria real com marca-texto |
| fala de várias coisas ou muita gente | mosaico; ou rajada de cenas de 0,2 a 0,3 s, sem texto |
| mostra crescimento, caminho, anos passando | pontos verdes sobre a imagem; ou o mesmo lugar em épocas diferentes |
| apresenta alguém | rosto parado com palavras abertas dos dois lados; ou detalhes (mão, objeto) antes do rosto |
| contradiz a anterior | corte `inverte`; ou a mesma cena que volta em `negativo` ou `pb` |
| tem emoção ou intimidade | cena mais longa, luz baixa, itálica sozinha, sem efeito |
| tem perigo ou exagero | `termico`; cortes mais curtos |
| pergunta | olhar direto da pessoa, texto pequeno, som quase sumindo |

3. **Abertura** é a parte mais forte deste roteiro: mosaico, matéria, rosto, detalhe em close, pergunta no preto, rajada. Não repita a do vídeo anterior.
4. **Ritmo respira**: aperte antes da virada e segure nela. Nada de cena com duração sempre igual.
5. **Fechamento** responde à abertura: fundo claro com tarja só quando há chamada para comentar; senão, última imagem, preto com itálica ou a volta da primeira cena.
6. O tema traz imagens próprias. Igreja, esporte, saúde e história não usam gráfico de bolsa nem código só porque a referência usava. As regras do cliente continuam valendo.

Exemplos do mesmo estilo com direções diferentes: *recorde do Pix* (espanto) = mosaico, gigante, matéria; *história de um atleta* (superação) = close da mão, rosto com
palavras abertas, pontos no caminho, fecho na itálica; *golpe no celular* (tensão) = pergunta no preto, `inverte`, `termico`, matéria no meio.

## Texto
| Papel | Fonte | Tamanho (4:3) | Entrada |
|---|---|---|---|
| Legenda | Bricolage Grotesque 500 (opsz 96), tracking -0,022 | 52 px | palavra cai 13 px com brilho, 9 quadros |
| Gigante | a mesma, tracking -0,035 | até 150 px, 74% da largura | letra por letra, sobe de baixo, 1,3 quadro por letra |
| Itálica | Instrument Serif Italic | até 168 px | fade de 7 quadros |
| Final | Bricolage 500, palavra-chave em 700 | 52 / 150 px | tarja preta, 6 quadros |

Fonte escolhida por comparação de pixels (IoU 0,62 e 0,64) e pelos cortes no "t" e no "h". A itálica foi reconhecida **no olho** (a trama atrapalhou a medida).
Sempre no centro da tela, branca, sombra curta, 1 a 3 palavras por vez. Gigante só em número e nome: 1 a cada 3 a 4 s, no máximo.

## Som
- Voz contínua, pausas curtas. Referência em -14,3 LUFS (medido), trilha sempre presente nas pausas. Nosso `mixar.py` entrega em -14,3.
- Efeitos: baque no texto gigante, whoosh no clarão, tique em cada quadro do mosaico, clique na tarja e no salto da matéria.

## Não fazer
- Cena parada por mais de 1,5 s fora de matéria e do final. Mesma cena duas vezes. Dólar em assunto brasileiro.
- Legenda por cima de matéria. Print inventado. Número sem fonte.
- Imagem escura com contraste alto sem subir a `luz`: some na trama.

## Lacunas
- A referência distorce a última letra do nome (o "X" inclinado de SpaceX) e usa gráfico em cima de pintura; aqui só há pontos e grade.
- Efeitos sonoros da referência estão misturados à trilha: tipo e volume dos nossos são escolha própria, não cópia medida.
- O Whisper marca tarde o começo de número falado por extenso no meio da frase: confira o tempo do gigante e ajuste a cena com `#n-0.2`.
