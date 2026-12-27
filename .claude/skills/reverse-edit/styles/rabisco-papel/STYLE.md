# Estilo: Rabisco no Papel (fala + colagem desenhada à mão)

Referência: Reel do Digital Spaghetti (instagram.com/reel/DgdJy2wzm5U), 26,8 s, 1080×1920, **25 fps**, corte de podcast.
Código: `remotion/src/rabisco/` (composição `Rabisco`), guiado por roteiro JSON (`remotion/roteiros/exemplo-rabisco.json`, em português).
Comparação: `evidence/referencia-x-nosso.jpg` (em cima a referência, embaixo o nosso; feita antes do último ajuste de peso da letra).

## 1. O que faz o estilo
1. Pessoa falando em tela cheia **trocando com** cenas de papel creme em tela cheia. Corte seco, nunca fusão.
2. No papel, a frase é **escrita na tela palavra por palavra** e o desenho mostra a mesma ideia.
3. **4 cores**: amarelo, azul, oliva e preto sobre creme. Nada de vermelho, sombra ou degradê.
4. Tudo parece feito à mão: borda tremida, grão na tinta, tamanhos e ângulos levemente diferentes por palavra (±1 a 5°).
5. Animação "em dois": o papel anda a **12,5 poses por segundo**. Isso é o que dá cara de desenho; não suavizar.
6. O personagem desenhado é a **pessoa do vídeo** (cabelo, óculos, barba, pele, roupa), piscando e mexendo a boca.

## 2. Fontes (`fontmatch.py`)
| Papel | Fonte | Evidência |
|---|---|---|
| Texto no papel | Nimbus Sans (clone livre da Helvetica) + contorno de 0,03 em = Medium | glifos (R de perna reta, G com esporão). Só pela nota: 0,64–0,69 em "changing/weirdly/VIDEO", 0,53 em "comedy"; a Inter ganha nas minúsculas (0,76) e perde nas maiúsculas (0,57 × 0,66). Decidido pelos glifos: **confiança média** |
| Legenda da fala | Poppins 800, caixa-alta, 80 px | 0,80 a 0,86 em 4 palavras, entre as primeiras em todas |
| Cartela final | Archivo Black | só por glifos, não medida |
| Título da folha | Kalam | só por glifos |

## 3. Tokens (1080×1920)
- Papel `#F4F1D7` · tinta `#050304` · amarelo `#FBD600` · azul `#1F4BF7` · oliva `#949A30` · pele `#FCD2A3` · cabelo `#A07448` · camisa `#6488F5` · madeira `#8A5A3C` · laranja `#D99248`.
- Legenda: letra `#F9DE74`, contorno preto, **extrusão preta de 14 px para baixo-esquerda**. Centro em y = 1490 (tela cheia) ou 44 px acima da divisa (tela dividida). Fica acima da área da interface do Instagram.
- Texto no papel: palavras pequenas 80–105 px, palavra-chave 116–134 px. Marca-texto = altura 1,05 × corpo.
- O bloco inteiro ocupa **y 440 a 1400** (metade de cima); embaixo fica vazio de propósito.
- Quadrinho 360×250 (proporção 1,44), ~350 px de largura em par ou ~440 px empilhado.

## 4. Movimento
| O quê | Como |
|---|---|
| Entrada (palavra, forma, quadro, seta) | 4 poses: 60% → 100% → 108% → 104% → 100%, sem opacidade nem desfoque |
| Marca-texto | abre da esquerda em 3 poses, **uma pose antes** da palavra |
| Quando entra | na palavra falada (0 a 0,1 s antes). Desenho entra logo depois da palavra que ele ilustra |
| Quadrinho | troca de pose na 3ª pose (mão no queixo → mão aberta) |
| Folha | cai de cima, passa um pouco do ponto e assenta |
| Seta fina | desenha em 3 poses, a ponta aparece no fim |
| `raios` | riscos amarelos saindo do quadro + olho arregalado, na palavra de impacto |
| Saída | não tem: corte seco para a fala |
| Fala | corte seco entre câmeras/ângulos, sem zoom animado |
| Glitch | 6 quadros, **1 vez**, só antes da cartela final |

## 5. Estrutura da referência
| Tempo | Plano |
|---|---|
| 0–0,36 | tela dividida (62% / 38%): close + plano aberto |
| 0,36–3,56 | papel: frase inteira + 2 quadros com seta |
| 3,56–6,4 | fala fechada |
| 6,4–8,28 | dividida (33% / 67%): exemplo em cima, fala embaixo |
| 8,28–8,88 | fala |
| 8,88–10,88 | papel: fitas + 3 quadros sobre elipse |
| 10,88–15,0 | fala |
| 15,0–18,36 | papel: personagem marca a folha (**com** legenda embaixo) |
| 18,36–19,28 | fala, câmera lateral |
| 19,28–22,08 | papel: título + quadro → quadro + etiquetas "+ X" |
| 22,08–23,6 | fala |
| 23,68–26,8 | glitch e cartela escura com chamada |

Papel ≈ 42% do tempo, 4 cenas de 2 a 3,4 s, nunca duas seguidas. A primeira entra **antes de 0,5 s**: é o gancho.
Papel que já escreve a frase não leva legenda; papel com só rótulos (a folha) leva.

## 6. Como fazer um vídeo novo
1. Decupar antes, pelo fluxo normal (`decupagem-profissional` / `editar.py`). iPhone HDR: `conversao-hdr`. Voz: `audio-profissional`.
2. Copiar `remotion/` para `~/projetos/<nome>/`, `npm i`, e pôr o vídeo decupado em `public/`.
3. Transcrever (`scripts/transcribe.py`). Marcar 1 cena de papel a cada 4–6 s, nas frases que **explicam, comparam ou listam**.
4. `pessoa`: olhar um quadro do vídeo e preencher `pele`, `cabelo`, `estilo` (curto, longo, cacheado, careca), `oculos`, `barba`, `camisa`, `calca`.
5. Montar o roteiro a partir do exemplo. **Frase = camada `linha`** (mede a largura e distribui sozinha, não encavala). `palavra` solta só para rótulo e título torto.
6. Desenhos prontos: `notebook`, `close`, `microfone`, `sofa`, `celular`, `boneco` (aponta), `folha` (com `riscos`). Outro assunto: `src` no `quadro` (imagem), camada `img` (PNG recortado) ou desenho novo em `Desenho.tsx`.
7. Uma câmera só: simular o segundo ângulo com `take.zoom` 1,3–1,5 e `x`/`y` no rosto, trocando no corte.
8. Legendas: `python3 scripts/rabisco_legendas.py words.json roteiro.json` (papel que precisa de legenda: `"legenda": true` no plano). Conferir o português.
9. `npx remotion render src/index.ts Rabisco saida.mp4 --props=roteiro.json --crf=18`
10. Som: a referência não usa efeito nas entradas. Se o usuário quiser, `sfx` no roteiro. Música audível sob a voz.
11. Olhar 1 quadro parado de cada cena + a folha de contato, e passar na `revisao-final`.

## 7. Não fazer
- Suavizar a animação (mola, fusão, 30 poses por segundo). · Quinta cor, sombra ou degradê no papel.
- Encher a metade de baixo. · Mais de 2 palavras com marca-texto por cena. · Copiar o personagem da referência: desenhe a pessoa do vídeo.

## 8. Lacunas
- Os desenhos são nossos, em SVG: mesma linguagem, com menos detalhe de cabelo, planta e pose do que a ilustração original.
- Na referência as palavras vizinhas se empurram um pouco enquanto a nova entra; aqui cada uma cresce no próprio lugar.
- Som: `sfx_detect.py` não achou efeito nas entradas; nas pausas há um fundo contínuo que não deu para separar (música ou som de sala).
- Glitch e poeira da cartela são aproximados.
- Ainda não foi usado num vídeo de cliente: a tela dividida e o `zoom` foram testados só com a própria referência.
