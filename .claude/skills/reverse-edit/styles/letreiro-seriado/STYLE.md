# Estilo: letreiro-seriado (letra gorda anos 70, na cor da cena, atrás da pessoa)

Referência: ensaio narrado sobre "Todo Mundo Odeia o Chris" enviado pelo usuário em 29/12/2026 (117,75 s, 1280×720, 24 fps, 53 planos). Ele pediu: copiar fonte, cor, ideia, texto e efeito, "igual tem no Todo Mundo Odeia o Chris", para editar os vídeos dele nesse mesmo nível.
Código: `remotion/src/letreiro/Letreiro.tsx` (composição `Letreiro`), guiado por roteiro JSON. Sai em 16:9, 9:16, 1:1 ou 4:5, a 24 fps.
Exemplo de sintaxe (não de estrutura): `remotion/roteiros/letreiro-familia.py` ("comida de família", 25 s, tema próprio).

## 0. Em uma frase
Um narrador conta uma ideia por cima de cenas inteiras, e **a palavra que importa vira letreiro dentro da cena**: letra gorda de seriado, com contorno, nas cores que já estão na roupa ou no cenário, crescendo letra por letra, presa na parede e atrás da pessoa.

**A inteligência está em quatro decisões, tomadas plano a plano:**
1. **Que palavra?** Só a que carrega a ideia. O resto fica na legenda pequena.
2. **Que cor?** Uma que a pessoa já vê na cena (agasalho, meia, blusa, bandeira). Nunca uma cor fixa da marca do estilo.
3. **Onde mora?** No espaço vazio, na profundidade certa: atrás de quem fala, grudado na parede, ou na frente quando a cena é cheia.
4. **Como chega?** No ritmo da voz: rápido em frase corrida, uma letra de cada vez em nome próprio, pronto no corte em golpe.

**Fixo:** as duas fontes · cor tirada da cena · contorno · crescer pela base · corte seco · legenda branca pequena.
**Muda pelo roteiro:** quais elementos da seção 4 entram, onde, a abertura, a ordem, o final. Não repita a sequência da seção 7 nem a do exemplo.

## 1. Fontes
| Papel | Original | Usamos | Confiança |
|---|---|---|---|
| Letreiro | Cooper Black | **Cooper\* 900** (indestructible-type, SIL OFL), `Cooper-900.ttf` | alta: realidade 0,86 · Dublagem 0,85 · diferente 0,81 · consegue 0,77 de sobreposição |
| Legenda | sem serifa humanista | **Open Sans SemiBold 600** | média: 0,41 a 0,45, decidida pelo desenho das letras |

- Letreiro: espaço entre letras +0,012 em; entrelinha **0,87** (linhas encostam, a de baixo passa por cima); quase tudo **minúsculo**.
- Tamanhos em px de um quadro de 720 de altura: comum **112** (15,5% da altura) · palavra forte 129 · número 190.
- Contorno: 0,08 em para cada lado, cantos redondos. O contorno de todas as letras fica atrás do miolo de todas (sem risco entre letras coladas).
- Legenda: 24,5 px em 720 (33 no vertical), branca, 1 linha, centro em 80% da altura (76% no 9:16, fora da barra do Instagram), sombra curta. **Some quando o letreiro diz a mesma frase.**
- Acento e português certos sempre. A referência errou ("ja", "familia"); não copie o erro.

## 2. Cor: sempre da cena
`python3 -I scripts/paleta_cena.py video.mp4 ini fim --area x0,y0,x1,y1 --onde x0,y0,x1,y1 --folha f.jpg` sugere pares. `--area` = a roupa ou o objeto (certeira: área larga erra); `--onde` = onde o texto fica. A escolha final é olhando.

| Tipo de cena na referência | Miolo / contorno |
|---|---|
| agasalho verde e amarelo (Brooklyn) | `#2EF477` / `#0300FF` |
| escola (cultura) | `#EDF42B` / `#047F2D` |
| EUA (outro país) | `#F52D2D` / branco + branco / azul, uma linha de cada |
| corredor (anos 80) | `#FCFCFC` / `#032CFD` |
| sala vermelha (realidade · segredo) | `#FB0000` / `#F8DE8F` · `#B01013` / `#FDF942` |
| pai · mãe (Julius · Rochelle) | `#F5D069` / `#F0090A` · `#EFD39F` / `#72A19A` |
| tom sobre tom (melhor · paz) | `#DE9761` / marrom · `#E7D4BB` / `#596B24` |
| bandeira (Brasil) | `#ECF952` / `#3BC350` |
| cartela-título (Dublagem) | `#EEEEF6`, sem contorno |

Regra: um tom claro e um escuro ou vivo, contraste entre miolo e contorno; o contorno separa do fundo. Cada pessoa ou assunto ganha **o seu par** e volta com ele. Cor tirada só de pele não serve.

## 3. Movimento (24 fps)
| O quê | Medida | No roteiro |
|---|---|---|
| Letra por letra | cada letra cresce de 0 a 100% em **17 quadros**, curva cúbica de saída, com o pé preso na linha e o centro parado | `entra:"letras"` (padrão) |
| Intervalo entre letras | 0,5 quadro (frase corrida) · 1 · **2** (nome, título) | `passo` |
| Palavra inteira | cresce de uma vez, palavra por palavra | `entra:"palavras"` |
| Pronto no corte | já está lá no 1º quadro e avança +6% em 0,75 s | `entra:"pronto"`, `anda` |
| Saída | corte, ou ao contrário: a última letra encolhe primeiro (~0,3 s) | `sai:"letras"` |
| Preso no cenário | acompanha o movimento da câmera em posição, escala e giro | `segue` (saída do `rastrear.py`) |
| Troca de cena | corte seco; um único clarão branco de 2 a 3 quadros em 118 s | — |

Letra entra **na palavra falada** (tempo da transcrição por palavra), não no começo da frase.

## 4. Elementos e quando cada um serve
| Elemento | Serve para | Campo |
|---|---|---|
| Letreiro atrás da pessoa | afirmação com alguém em quadro e parede livre | `atras` + `recorte` |
| Letreiro preso na parede | câmera em movimento | `segue` |
| Contorno de adesivo na pessoa (~5 px) + nome | **apresentar** alguém. Uma vez por pessoa | `contornoPessoa`, `efeitoEm` |
| Fundo vira P&B, grupo fica colorido | "essa família", "esse grupo": separar do resto | `fundoPB` + `contornoPessoa` |
| Tela preta de ~0,45 a 0,75 s → cartela | virar a chave antes do título ou da pergunta | cena sem `midia` |
| Bloco torto de 3 ou 4 linhas, tamanhos diferentes | pergunta ou título do vídeo | `giro`, `arco`, `tam` por linha |
| Colagem de papel (raios, papel rasgado, recortes voando) | "todo mundo", lista, mudança de lugar. **No máximo uma por vídeo** | `colagem` |
| Número grande | data, quantidade | `tam` 190 a 250 |
| Print ou cartão crescendo devagar | comentário, post, prova real | `cartao` |
| Cena sem nenhum texto | respiro, piada, reação. A referência tem várias: é o que dá valor ao letreiro | — |

Letreiro em cerca de metade dos planos. Se todo plano tem letreiro, nenhum importa.

## 5. Ritmo
53 planos em 118 s; mediana **1,75 s**, de 0,4 a 6,3 s. Rajada curta em lista, plano longo em emoção. O corte cai na troca de ideia. A imagem mostra o que é dito, ou comenta com humor.

## 6. Som
- Voz limpa na frente; total −14 LUFS.
- Música funk/soul de anos 70, com baixo e bateria (~96 BPM; depois outra de ~111). Fica **8 a 9 dB abaixo da voz** e sobe nas pausas (`vol` aceita `[[segundo, volume], …]`). Buscar pronta, nunca gerar.
- **O truque: a música some por ~2 s na frase da virada** e volta outra (ou outro trecho). Uma vez por vídeo.
- Quase sem efeito sonoro: whoosh discreto na colagem, clique no contorno. Letra crescendo não tem som.

## 7. Estrutura da referência (exemplo, não receita)
Pergunta já nos primeiros segundos com letreiros → 0,75 s de preto → título torto → tese em cenas curtas → pai e mãe apresentados com contorno → família em cor sobre P&B → "E aqui no Brasil" sem música, colagem → parte da dublagem, com nome lento → fecho afetivo → print de comentário.

## 8. Como fazer um vídeo novo
1. Leia o roteiro inteiro e escreva em `direcao`: tema, tom, ideia visual. Marque a **virada** (música some), os **nomes** (contorno) e de 1 a 2 palavras por ideia (letreiro).
2. Decupe a fala (skills `decupagem` e `decupagem-profissional`) e transcreva por palavra.
3. Cenas: material do cliente primeiro, depois `broll-viral`. Prefira plano com **parede ou céu livre ao lado da pessoa** e roupa de cor forte. Corte cada trecho em 24 fps, do tamanho usado.
4. Pessoa na frente do texto: `FPS=24 scripts/recorte_webm.sh trecho.mp4 trecho.webm`. Olhe o recorte: cabelo, mão e cabeça de quem está ao fundo falham.
5. Cor: `paleta_cena.py`. Câmera em movimento: `rastrear.py trecho.mp4 0 dur --area … --em <início da cena> --recorte trecho.webm`; se avisar que perdeu o fundo, use só `anda`.
6. Copie `remotion/` para `~/projetos/<nome>/`, `npm i`, mídia em `public/<nome>/`; escreva o roteiro e olhe 2 quadros por segundo. Confira: palavra legível apesar da pessoa na frente (até ~20% tampada), sem letra-chave escondida, inclusive no **fim** do plano, quando a pessoa se mexe.
7. `npx remotion render src/index.ts Letreiro saida.mp4 --props=roteiro.json --crf=16` → `loudnorm` −14 → skill `revisao-final`.

**Fala para a câmera** (o caso mais comum): a pessoa fica no quadro, o letreiro entra atrás dela na palavra forte com a cor da roupa, e a tela alterna com cenas inteiras a cada ideia.

**No 9:16:** a pessoa ocupa quase tudo; ponha o letreiro **acima da cabeça** (y 0,12 a 0,24) ou na frente do peito, em 2 ou 3 linhas, e não rode a cena deitada sem reenquadrar.

**À mão (CapCut/Premiere):** fonte Cooper Black, traço externo; animação de entrada "crescer" por caractere, 0,7 s, com âncora embaixo; duplicar o vídeo, remover fundo na camada de cima e pôr o texto no meio.

## 9. Não fazer
Cor igual em todas as cenas · letreiro repetindo a legenda ao mesmo tempo · texto em cima do rosto · sombra 3D, brilho ou degradê na letra · quique ou elástico · transição enfeitada · mais de uma colagem · contorno de adesivo em toda cena · fundo desfocado · copiar cenas, voz ou músicas da referência num vídeo que não seja sobre ela.

## 10. Lacunas
- Cooper\* é a versão livre; a Cooper Black original é paga e tem curvas um pouco diferentes. Bloco de 4 linhas sobre a referência: miolo 0,85, contorno 0,71, desvio de 1 px.
- Fonte da legenda escolhida com confiança média.
- Pares de cor medidos em vídeo comprimido: podem variar um pouco do original.
- **TV antiga mostrando o ano (2006)** não tem componente pronto: faça como cena com a imagem de uma TV e o número por cima.
- `segue` acompanha posição, escala e giro, não perspectiva: parede muito de lado fica aproximada.
- Mixagem descrita por medição. O exemplo usa voz sintética de prova; falta um vídeo completo com fala real.
- 9:16 testado de ponta a ponta com cenas **deitadas** cortadas: funciona em cena aberta, cartela, colagem e no final; com rosto em close o letreiro cobre testa e olhos ("a tia", "o tio", "piada"). No vertical use filmagem vertical ou cena aberta, ou deixe o close só com legenda.
- Um estilo irmão, da mesma família de referência, pode existir com o nome `piada-visual` (corte que comenta a fala com meme e boneco). Este aqui é o do **letreiro dentro da cena**.

## 11. Créditos do exemplo
Vídeos: Coverr (10 cenas de jantar e cozinha) e Mixkit 4760 e 3806, licença "Free" conferida em 29/12/2026. Música: "Got Funk", Kevin MacLeod (incompetech.com), **CC BY 4.0: exige crédito na publicação**.
