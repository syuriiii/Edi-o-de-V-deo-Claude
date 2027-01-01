# Estilo: ideia-literal (falou, apareceu)

Referência: Reel da **Barsol Media** (mercado imobiliário de luxo, "Selling a $2M property with just 40 photos and a floor plan"), enviado pelo
usuário em 29/12/2026: 42,1 s, 720×1280, 24 fps, inglês, −14,1 LUFS. O usuário descreve como "tipo Todo Mundo Odeia o Chris": a pessoa fala e a cena encena.
Código: `remotion/src/ideia/Ideia.tsx` (composição `Ideia`, 1080×1920, 24 fps), guiado por roteiro JSON.
Exemplo próprio: `remotion/roteiros/ideia-exemplo.py` (sintaxe, **não** receita de ordem).

## 0. Em uma frase
Cada ideia falada vira **uma cena que mostra aquilo ao pé da letra**, em vermelho-sangue e preto de cinema, com letra gigante atrás da pessoa e uma ideia visual nova a cada 1 a 2,5 s.

**Fixo:** vermelho + preto + creme + fagulha amarela · bloco condensado gigante misturado com serifa, manuscrita e sem serifa na MESMA frase · pessoa na frente da palavra · objeto que encena a fala · corte com truque (negativo, clarão, rasgo).
**Muda pelo roteiro:** quais cenas, qual objeto, a ordem e o final. Não repita a sequência da referência nem a do exemplo.

## 1. O método (é isto que faz o estilo, mais que o visual)
Leia o roteiro inteiro. Para cada frase, responda em uma linha: **"se eu levasse isso ao pé da letra, o que apareceria?"**

| Na fala há… | Pergunte | Exemplos da referência → cena |
|---|---|---|
| dinheiro, número | o que cai, enche, conta? | "$2 million" → notas voando + pôster com o número |
| lista, quantidade | como fica visto de cima? | "40 fotos numa planta" → chão coberto de fotos em perspectiva |
| algo que falha, cansa | como quebra? | "não sentem nada" → a fagulha estilhaça as fotos |
| tempo, prazo | qual medidor? | "primeiros 30 segundos" → arco enchendo de vermelho |
| "se ver morando lá" | de que ponto de vista? | galeria deitada que desvira, câmera sobre a grama |
| sentimento, filme | onde se assiste? | "film sells the feeling" → parede de TVs antigas |
| lugar | qual mapa ou selo? | "Toronto, Marbella, LA" → mapa de pontos de luz + selos que se acumulam |
| muita gente, igual | como repetir? | "o mesmo padrão" → três rostos em tiras dizendo a mesma fala |
| concorrente, erro | qual meme ou cena de filme? | fala de outro agente → cena de filme dentro do visor |

Regras do método:
1. A imagem entra **na palavra**, não na frase. "Cai dinheiro": as notas aparecem em "cai".
2. Uma ideia por cena. Se a cena precisa de explicação, a ideia está errada.
3. Alterne: pessoa falando → cena sem ela → pessoa. Nunca três cenas gráficas longas seguidas.
4. Pelo menos uma vez a ideia **continua** na cena seguinte (selos que se acumulam, a fagulha que atravessa, pergunta → resposta).
5. Frase sem imagem óbvia: só ela falando com o texto em volta. Não force objeto.
6. Escreva a tabela `frase | leitura literal | cena | objeto | texto` antes do JSON. É ela que evita vídeo genérico.

## 2. Fontes (sete papéis)
| Papel | Tipo no código | Fonte usada | Confiança |
|---|---|---|---|
| Palavra-chave gigante | `bloco` | **Bloco Alto** (própria, `scripts/fonte_bloco.py`; maiúscula = cartaz, minúscula a/e/r/t = variante alta) | sobreposição 0,64 a 0,84, largura 0,96 a 0,98. A melhor grátis testada (Smooch Sans) dava 0,66, mas larga demais (1,7×) |
| Apoio forte, curvas | `grossa`, `arco`, `tarja` | Montserrat 800 | a olho |
| Lugar em 3D | `neon` | Montserrat 800 itálica com luz | a olho |
| Conector elegante (so, in the, but) | `serifa` | Playfair Display 800 itálica | 0,45 |
| Conector manuscrito de traço único | `laco` | Send Flowers | a olho (medida baixa) |
| Assinatura fina (first, seconds) | `assina` | Kristi | a olho |
| Legenda limpa | `limpa` | Montserrat 500 | a olho |

- As fontes originais **não foram identificadas** (provavelmente pagas). Todas as usadas são livres. Se o usuário souber o nome, troque o arquivo.
- **Contraste dentro da frase:** palavra que carrega o sentido em `bloco` (tam 400 a 640); conectores em 84 a 170, encostados ou por cima do bloco. Formam **um bloco só**, nunca palavras soltas.
- Conector minúsculo; bloco em CAIXA ALTA. "?" em toda pergunta. Fio vermelho com borda branca fina (2,5 px, embaixo e à direita) e sombra suave.

## 3. Cor
| Uso | Hex |
|---|---|
| vermelho do texto | `#B51B27` (medido entre #B41F28 e #BA2634) |
| vermelho do pôster e fundos | `#610A07` |
| creme (página, papel) | `#ECE6DA` |
| preto da janela | `#120F13` |
| fagulha | `#F5B300` |
| brilho das notas | amarelo-esverdeado, só no dinheiro |

Gravação: vermelho escuro + preto, pele natural, luzes redondas ao fundo. Um segundo ângulo em **verde-petróleo** quebra a monotonia.
O fundo tem de ser real se a pessoa gravou num lugar bom (`src`); o `estudio` gerado é para fundo ruim, com recorte. Em vídeo de igreja/FJU não desfoque o fundo real.

## 4. Movimento (quadros de 24 fps)
| O quê | Medida |
|---|---|
| `bloco` `cresce` | nasce pequeno atrás da cabeça, passa do tamanho em 4 a 5 q e volta devagar; rosa claro → vermelho |
| `bloco` `letra` | uma letra a cada ~1 q, translúcida → sólida em 5 q |
| `bloco` `acende` | borrão de neon vermelho → nítido em 2 a 3 q |
| conectores | letra por letra; a serifa cresce de 20% a 100% com pequeno exagero |
| `arco` | texto em curva em volta da cabeça (`ini` −168 = esquerda) ou por baixo (`baixo`) |
| `contorno: true` | fio das letras passa por cima do rosto enquanto o miolo fica atrás |
| câmera da fala | abre devagar o tempo todo (`cam` com dur 0,6 a 1,4 s); nunca parada |

**Trocas (`entra`, escrito na cena que chega):**
`negativo` metade de cima invertida 3 q, depois a de baixo 2 q · `recorte-negativo` pessoa em negativo sobre a cena velha 2 q → no branco 2 q → cena ·
`flash` dois clarões em 4 q · `barras` faixas pretas fecham até virar 16:9 · `rasgo` a tela racha e abre · `raio` zoom borrado · `chicote` borrão vertical · `corte`.
Use 4 a 6 tipos diferentes por vídeo e deixe metade das trocas em corte seco.

**Cuidado:** negativo e clarão piscam a tela. No máximo 3 clarões por segundo e ~5 por vídeo; em igreja, público amplo ou anúncio, prefira `rasgo`, `raio`, `barras`.

## 5. Cenas disponíveis
| `tipo` | Mostra | Bom para |
|---|---|---|
| `fala` | pessoa (`recorte` .webm com fundo transparente, ou `src`) + objetos | a base do vídeo |
| `poster` | cartaz vermelho em retícula, grade, número gigante | valor, dado, anúncio |
| `chao` | fotos no chão em perspectiva, palavras ocupando casas | quantidade, excesso |
| `galeria` | fotos P&B + vermelho; câmera deitada desvira e cai no texto | ponto de vista, virada |
| `tvs` | parede de TVs antigas | filme, mídia, passado |
| `papel` | colagem rasgada em faixa 16:9, tira desenrolando | memória, poesia, detalhe |
| `janela` | vídeo em janela arredondada com linhas de TV | passeio, exemplo |
| `filme` | 3 fotogramas empilhados: palavra, desenho, palavra | pergunta curta, comparação |
| `objeto` | o objeto falado em quadro escuro, com etiquetas | "câmera", produto, meme |
| `tiras` | 3 tiras verticais em página creme | igualdade, várias pessoas |
| `fim` | bolas de luz viram a marca | assinatura |

Objetos (`objetos` da cena `fala` e `tvs`): `dinheiro` (`voa` atrás / `cai`), `fotos` (+ `quebra`), `luz` (fagulha com caminho), `ponteiro` (medidor), `mapa` (27 estados e `BR`), `selos`, `polaroides`, `fio`.
**Faltou o objeto da fala?** Crie um novo em `Obj` (é um SVG ou uma imagem recortada com movimento). Adaptar o objeto ao roteiro é o normal, não exceção.

## 6. Som
- Voz na frente; música pronta com batida (hip-hop ou trap contido, 90 a 105 bpm), audível: **~7 dB abaixo da voz**. Nunca gerar.
- Cada mudança tem som: golpe com ar na palavra gigante, falha digital no negativo, faísca no estilhaço, ar no chicote e no mapa, "pop" em selo e etiqueta, subida antes do dinheiro, acorde na marca.
  Prontos em `public/sons/ideia/` (feitos em código, livres); os pontos de sincronia estão na tabela `SOM` do exemplo.
- Na referência há golpe grave em ~16 pontos de 42 s, quase sempre em troca de cena.

## 7. Como fazer um vídeo
1. Decupe (skill do cliente ou `decupagem`) e transcreva com tempo por palavra. Tire pausas: o ritmo precisa ser denso.
2. Faça a tabela da seção 1. Junte a mídia: material do cliente primeiro, depois `broll-viral`.
3. Recorte a pessoa: `scripts/recorte_webm.sh` (cerca de 10 s de máquina por segundo de vídeo; recorte só os trechos em que o texto passa atrás).
4. Copie `ideia-exemplo.py`, troque cenas e tempos. Tempo em segundos absolutos; `de`/`ate` no início da palavra.
5. `npx remotion still` de cada cena, confira, depois `npx remotion render src/index.ts Ideia saida.mp4 --props=roteiro.json`.
   Para ir mais rápido, faça `remotion bundle` uma vez e renderize 3 pedaços ao mesmo tempo (`--frames`), com o áudio separado.
6. `revisao-final` e entrega.

## 8. Não fazer
- Efeito sem relação com a palavra. Aqui o efeito **é** a ideia.
- Bloco tapando os olhos, nota parada sobre o rosto, texto abaixo de y ≈ 1600 (interface do Instagram).
- Duas palavras gigantes ao mesmo tempo; mais de uma cor de destaque além do vermelho (amarelo é só da fagulha).
- Copiar marca, roteiro ou imagens da Barsol. Identidade do cliente vence: troque o vermelho (`VM`, `VE`) pela cor dele.

## 9. Lacunas (o que não ficou igual)
- Fontes aproximadas (seção 2).
- Na referência há cenas filmadas de verdade (chão com fotos, TVs, pessoa deitada, drone, câmera na mão); aqui são montadas em 3D simples, e a perspectiva é mais limpa que a real.
- Não reproduzidos: abertura em "V" com imagem aérea entrando por blocos, mancha de tinta, listras em negativo e o texto que segue a câmera girando.
- Música da referência não identificada; ritmo estimado perto de 95 bpm, sem certeza.
