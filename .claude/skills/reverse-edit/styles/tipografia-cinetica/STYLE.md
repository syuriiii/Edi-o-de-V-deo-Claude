# Estilo: Tipografia Cinética (suíço branco e vermelho, serifa pixelada, contador, recorte P&B)

Referência: arquivo enviado pelo usuário em 29/12/2026 (13,3 s, 1280×720, 25 fps, corte de podcast em inglês, 34 palavras faladas).
Código: `remotion/src/cinetica/Cinetica.tsx`, composição `Cinetica`, roteiro JSON (modelo: `remotion/roteiros/cinetica-exemplo.json`). Sai em 9:16 ou 16:9.
Evidência: `evidence/ref-x-render.jpg` (à esquerda a referência, à direita o nosso render, no mesmo quadro).

## 1. O que faz o estilo
1. **Quase tudo é vazio.** Branco puro, uma cor só (vermelho) e uma ideia por tela.
2. **Duas vozes de letra:** grotesca suíça fina, bem apertada, para a frase; **serifa itálica** para a palavra que dói.
3. **A serifa tem borda pixelada**, em degraus, no cartão e no contador. Na cena P&B ela é lisa.
4. **Tamanho é a ênfase:** a frase inteira aparece junta, com palavras de 40 a 230 px, encavaladas e desalinhadas de propósito.
5. **O texto interpreta, não transcreve.** A voz diz "130 horas é muito segundo"; a tela mostra **468.000 segundos**. "And if you lose" passa sem texto nenhum, só com a linha andando.
6. **Animação em passo de 2 quadros** (12,5 imagens por segundo): dá o ar de feito à mão. O vídeo da pessoa pode seguir liso.
7. **Uma linha vermelha fina costura** a cena do número com a das palavras.
8. **Três cortes secos em negativo.** O resto é uma câmera só, que desliza.

## 2. Fontes
| Papel | Na referência | Usamos (livre) | Evidência (fontmatch) |
|---|---|---|---|
| frase fina | família Helvetica/Neue Haas, peso Light (pelos glifos) | Archivo 300, tracking −0,08 em | 0,83 "every" · 0,82 "you" · 0,80 "say" |
| palavra média (`second`, `You`, legenda da cena final) | mesma família, Medium | Archivo 500, −0,05 em | 0,86 "second" (Inter Tight 500 deu 0,87) |
| número `130` | mesma família, Bold | TeX Gyre Heros 700, −0,06 em | 0,86 |
| serifa itálica | **não identificada**, provavelmente comercial | Playfair Display Italic 500 adaptada (`SerifaCinetica`), −0,08 em, inclinada mais 3,4° | BAIXA/MÉDIA: 0,56 "lost.", 0,26 "468.000" |

A `SerifaCinetica` é a Playfair (licença OFL) com algarismos alinhados e ponto final quadrado e inclinado, feita por `scripts/serifa_cinetica.py`.
Se o usuário tiver Helvetica Neue ou outra serifa licenciada, troque os arquivos em `cineticaFonts`. Todas têm os acentos do português.

## 3. Cores medidas
Vermelho `#F64B2E` · branco `#FFFFFF` · papel da cena P&B `#F4F4F4` · texto cinza `#6F6F6F` · preto `#111111` · grade `#DADADA`. Nenhuma outra cor.
Vídeo colorido: quente e escuro (parede laranja, sombra marrom). Vídeo P&B: escuro, pretos em `#181818`, sem branco puro.

## 4. Cenas da referência
| Tempo | Cena (`tipo`) | O que acontece |
|---|---|---|
| 0–1,5 | `cartao` | vídeo em tela cheia; piscada em negativo no quadro 1; a câmera recua e o vídeo vira cartão de canto arredondado (74%) sobre branco. As palavras caem secas, uma a uma, e **vazam para fora do cartão**. Raios de pontinhos em perspectiva somem em ~1 s |
| 1,5–1,8 | saída | tudo desliza para a esquerda acelerando; as palavras grandes andam em velocidade diferente (profundidade) |
| 1,8–5,1 | `numero` | contador entra pela direita, pequeno; cresce ~2,2× enquanto freia em 468.000. A grade surge, aperta e depois abre na horizontal. "seconds" acende letra a letra |
| 5,1–8,3 | `palavras` | a linha recua; "Let's / say / you / win" trocam no mesmo lugar; depois a pilha "every **second** but one." se forma com a câmera recuando |
| 8,3–9,7 | `recorte` | negativo; pessoas e mesa recortadas em P&B, fundo com **retícula de pontos** só dentro do painel; "lost" gigante vermelho atrás de tudo; câmera recua de 1,6× |
| 9,7–12,8 | `fala` | negativo; mesma cena em cor; palavras pequenas no centro, uma de cada vez, depois pilha torta à esquerda |
| 12,8–13,3 | `preto` | corte seco no preto, com um clique |

## 5. Movimento (medido a 25 fps)
| O quê | Como |
|---|---|
| Recuo para o cartão | exponencial, constante de ~7 quadros: metade em 0,4 s, 97% em 0,85 s. O texto encolhe quase o dobro do cartão (está mais perto da câmera) |
| Saída lateral | ~11 quadros, acelerando (cúbica) |
| Contador | exponencial, novo valor a cada 2 quadros; tamanho 0,45 → 1 entre 60% e 92% da contagem |
| `seco` | aparece inteiro, no quadro da palavra. É o padrão |
| `varre` | acende da esquerda para a direita, cinza claro → cinza, ~12 quadros |
| `sobe` | 50% → 100% de opacidade e sobe 12% da altura, 6 quadros |
| `desfoca` | entra borrada, vindo da direita, 6 quadros. Uma vez por vídeo |
| `negativo` | 3 quadros: invertido escuro, claro lavado, invertido puro |
| Pilha | câmera recua 1,5 → 1 enquanto as palavras entram |

## 6. Som
- Trilha minimalista de **120 BPM**, nota grave pulsando a cada 0,25 s, sem bateria aparente. Fica ~6 LU abaixo da voz (voz −14,6; trilha e efeitos −20,5, separados por IA). Total −14,1 LUFS.
- O corte das cenas cai na batida: 8,32 s (batida em 8,34). O de 9,72 s cai fora, na palavra. **A palavra manda; se couber, encaixe na batida.**
- Tique a cada ~0,07 s durante o contador, clique em cada palavra da cena branca, impacto em cada negativo, whoosh nas passagens, clique no preto final.
- O componente põe esses sons sozinho, a partir do roteiro (`somAuto`, `sfxVol`). Música: busque pronta e, se preciso, ajuste o andamento (`atempo`).

## 7. Adaptar ao roteiro
O estilo é a identidade, não a ordem acima. **Fixo:** branco + vermelho, as duas letras, passo de 2, vazio, corte seco, som junto do movimento.
**Livre:** quais cenas entram, a ordem, a palavra em serifa, o lado das pilhas, o final.

Leia o roteiro inteiro e pergunte por frase: *qual é a única palavra ou número que precisa ficar?*
| A frase… | Possibilidades |
|---|---|
| tem número, prazo, preço | `numero`; converta para a unidade que impressiona (e **confira a conta**) |
| apresenta quem fala | `cartao` |
| é condição, dúvida, suspense | `palavras`, uma por vez, com pausa vazia antes |
| é a virada, a perda, a revelação | `recorte` com UMA palavra gigante |
| é a moral, a emoção | `fala` em cor, texto pequeno, quase parado |
| é ponte ("e aí", "então") | nada: deixe a linha ou o vazio |

- Sem número no roteiro, não invente um: tire a cena. Uma única `recorte` por vídeo de até 30 s.
- Em vídeo longo (acima de ~40 s), intercale com `fala` limpa; tela branca o tempo todo cansa.
- Cliente com manual próprio: valem as cores e regras dele (`"cor"` no roteiro troca o vermelho).

## 8. Fazer um vídeo novo
1. Decupar antes e tratar a voz. Transcrever por palavra e conferir o português à mão.
2. `cp -r remotion ~/projetos/<nome>/`, `npm ci`, mídia em `public/`.
3. Para a cena `recorte`: `FIRME=2.2 bash scripts/recorte_webm.sh clipe.mp4 public/pessoa.webm 0 <dur>` (aceita vídeo deitado). `FIRME` tira o halo vermelho na borda.
   Pessoa cortada pela borda da gravação precisa encostar na borda da tela (`video.x` ≤ 0), senão aparece o corte reto.
4. Roteiro: tempos em segundos do vídeo final; `x,y` = **centro** do texto em px; no `cartao`, as posições são as do fim do recuo; `ini` = segundo de entrada do clipe.
   Voz inteira em `"voz"`; vídeos entram mudos. Com a boca à vista, `ini` = segundo do clipe que casa com `de`.
5. `npx remotion still src/index.ts Cinetica q.jpg --frame=N --props=roteiro.json --scale=0.4` no começo e no fim de cada cena.
6. `npx remotion render src/index.ts Cinetica saida.mp4 --props=roteiro.json --crf=17`, limitar o pico (`-af alimiter=limit=0.84:level=0`) e rodar a `revisao-final`.
   Ela acusa a tela preta do final: é do estilo, justifique.

Pixel da serifa: 4 a 5 px em 1080 de largura para palavra de 120 a 300 px. Abaixo de ~100 px de altura, use `pixel` 3 ou nenhum: vira borrão.
Palavra comprida em português: em 9:16, até ~8 letras com `tam` 190 na cena `palavras`; mais que isso, diminua.

## 9. Não fazer
Segunda cor de destaque · contorno, brilho ou degradê no texto · legenda corrida embaixo junto com este estilo · quicar ou girar letra ·
`negativo` em toda troca (máximo 3 por vídeo e nunca seguidos: pisca forte pode fazer mal a quem tem epilepsia sensível à luz) · encher o branco.

## 10. Lacunas
- **Serifa:** o "t" com ponta de lança e o "4" da original não existem na Playfair. É a maior diferença visível.
- Fonte fina: Archivo é próxima; "a", "t" e "y" da original são um pouco mais fechados.
- O canto "squircle" do painel depende da versão do Chrome do Remotion; sem suporte sai arredondado comum.
- Na referência a mesa também está recortada em P&B; o recorte automático pega só as pessoas. Mesa recortada precisa de máscara à mão.
- Perspectiva dos raios de pontos e espaçamento da grade são aproximados. A referência é 720p comprimido: detalhe menor que ~2 px não dá para medir.
- Nomes e níveis dos efeitos são escolha nossa; medimos onde eles batem, não quais arquivos são.
