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
- A tela dividida foi testada só com a própria referência.

## 9. Variação "melhores momentos" (futebol e dia da turma, ~3 min)
Vários clipes de celular, narrador atrás da câmera, falas engraçadas + lances + desenhos. Montador: `scripts/melhores_momentos/`.

**Pasta de trabalho** (fora do repositório): `hd/` (clipes 1080×1920 a 30 q/s, sem som), `w48/` (som original 48 kHz), `dfc/` (som limpo no
DeepFilterNet), `tx/<clipe>.json` (tempo por palavra), `musica/`, `sfx/`, `rot/`. Copie os scripts, preencha `elenco.py` e `edl.py`, rode
`montar.py` (corta pelo som, tira pausa, alinha a legenda, grava o roteiro) e `mix.py` (nivela frase por frase, abaixa a música na fala e mede).
`quadros.cjs` tira 1 quadro de cada plano, para conferir tudo antes do render. Com `hd/` grande, faça o bundle sem ele e ligue por atalho em `build/public/hd`.

| Peça do `edl.py` | Para quê |
|---|---|
| `V` | fala; `txt` já com o português certo. `papel(...)` cobre um trecho com desenho, `take(...)` cobre com outra imagem |
| `P` | desenho sozinho: a reação depois da piada (1 a 2 s) |
| `L` | lance com o som da quadra; deixe **até a jogada acabar** |
| `exato=(ini, fim)` | corte no vale de som medido; use quando `cortes.py` acusar (torcida ao fundo engana o corte automático) |
| `sinc=True` | pessoa falando em cena: não tira pausa, para a boca não sair do tempo |

**Cenas** (`Futebol.tsx`, camada `futebol`, `elenco` = pessoas): titulo, organizado, garcom, coach, milagre, placar, passe, caderno, cansado, tv,
tvnuvem, defesa, tombo, trave, trofeu, escorpiao, briga, bolacara, naovar, sera, temporal, andachuva, guardachuva, buraco.
Camisas, bonés e cabelos podem fugir das 4 cores: é o que faz a turma se reconhecer.

**Ritmo:** fala → desenho no **fim da frase, na palavra da piada** → próxima fala. Papel ≈ 30% do tempo. O desenho também cobre chicote de
câmera e imagem borrada. Não repita desenho em piadas diferentes, e confira se ele diz o mesmo que o texto (gol ≠ goleiro defendendo).
**Som:** voz ~13 dB acima de música + efeitos (medido durante a fala); efeito na entrada do desenho; a música troca quando muda o assunto.
**Marca:** `marca` no roteiro põe a logo clara no canto (escura no papel); plano `fim` fecha com a logo e a turma desenhada.

**Revisão:** releia a voz já montada (`voz.wav`) com o Whisper e compare com as legendas: foi assim que apareceu palavra que ficou de fora e
legenda de fala que ninguém ouve. Palavra incerta sai da legenda, não se adivinha. `projeto.py` grava os cortes reais no formato da
`revisao-final` (rode com `--projeto`); sem ele, chicote de câmera vira alarme falso de corte. Imagem trocada por cima da fala do narrador
acusa sincronia: meça à parte onde a pessoa fala em cena.

**"Tira só essa parte" com o vídeo já pronto:** não refaça tudo. Ponha o intervalo em quadros em `tirar.json` (`[[918,1036]]`): o `montar.py`
retira das imagens, legendas, falas e efeitos de uma vez e a música é remixada inteira, sem tranco. A imagem sai do vídeo pronto pulando os
mesmos quadros. Tire junto o desenho que respondia à fala retirada, senão ele fica sem sentido.

## 10. Várias telas: plano `mural` (2ª referência do mesmo estúdio)
Referência: vídeo do Digital Spaghetti sobre texto de miniatura (40,3 s, 720×1280, base de 24 q/s, desenho em poses de 2 quadros).
Código: `remotion/src/rabisco/Mural.tsx`.
A fala deixa de ser sempre tela cheia: vira **filmagem dentro de moldura desenhada**, sozinha ou com outras telas, sobre fundo colorido.

| Peça | Medido na referência (em 1080×1920) | No roteiro |
|---|---|---|
| Fundo | verde `#3F8252` com quadriculado torto claro; vermelho `#EF4239` manchado; vinho `#6F221E` | `fundo` grade, pintado, chuva · `cor` verde, vermelho, vinho, noite |
| Moldura | ~735×1040 em pé, centro y 760; borda rosa `#A9444A` ou ouro `#E3B341`; sombra dura preta para baixo-direita; cantos fora do esquadro | `moldura` com `w h take cor` · `de` pop, cima, lado |
| Plaquinha | bolinha + nome em serifada torta em cima à esquerda, X à direita | `nome` |
| Duas telas | principal deitada + tela pequena por cima do canto de baixo à direita | duas `moldura`, a pequena com `at` maior |
| Estouro e brilhos | estrela creme saindo **de trás** da moldura, estrelinhas de 4 pontas piscando | `estouro` antes da moldura, `brilhos` |
| Letreiro | letras recortadas que **saltam de baixo**, 2 por pose, passam do ponto e assentam | `letreiro` (`pula`) |
| Etiqueta | plaquinha creme à mão com seta | `etiqueta` com `seta: [x, y]` |
| Volta à mão, barbante | laranja em volta da palavra; barbante amarelo entrando pelos cantos | `circulo`, `barbante` |
| Cortina | fechada 1 pose, aperta na cintura, sai pelos lados: ~0,75 s | `cortina: true` |
| Empurrão | cena nova entra da direita levando a velha: 80% → 5% → 0 (2 poses) | `empurra: true` em qualquer plano |
| Legenda | no mesmo lugar; quem fala em segundo lugar tem legenda **branca** | `cor` na legenda |
| Dividida | slide em cima (31%) e fala embaixo (69%), por 11 s | plano `dividida` |

**Fontes** (`fontmatch.py`): letreiro Grandstander 900 (0,65 em "WASTE", 0,40 em "FULL": média/baixa; a original é desenhada à mão) · etiqueta Patrick Hand
(0,55 em "TITLE") · plaquinha Simonetta 900 (0,47: baixa). As três têm acento em português; candidatas sem acento foram descartadas.

**Quando usar cada uma (pela fala, não em rodízio):**
- apresentar alguém → moldura com plaquinha · "participação especial", revelação → cortina · mostrar detalhe da mesma coisa → três telas
- "a gravação mostrou" → tela principal + telinha · gol, impacto, título → vermelho com letreiro · chuva, noite → fundo `noite` com `chuva`
- **lance de jogo continua em tela cheia**: na moldura a bola some. Papel creme continua sendo a piada desenhada.
- mural ≈ 20 a 25% do tempo em vídeo que já tem papel creme. Cor do fundo muda quando muda o assunto, não a cada corte.

**Cuidados:** a moldura corta a filmagem em pé para ~0,7: ajuste `take.x`/`take.y` olhando **começo, meio e fim** do plano (gente sai do quadro).
A filmagem segue no tempo real: a boca continua sincronizada. Tela que entra depois já vem tocando no ponto certo.

**Aplicar num vídeo pronto:** `scripts/melhores_momentos/mural.py` (exemplo) troca planos do `video.json` sem mexer na fala nem na duração;
`trechos.py` lista os quadros que mudaram, para renderizar só eles; `encaixa.py` troca
esses quadros no vídeo pronto. **Cor:** o Remotion entrega BT.601 full range; ao recodificar é preciso **converter** para BT.709 (o `encaixa.py` faz), não só trocar a etiqueta.

**Lacunas:** cenários ilustrados completos (lixeira na garagem, isca, prato de espaguete) são arte própria da referência; aqui a base é a turma
desenhada e as peças acima. Objeto pendurado que balança e mão que entra em cena ainda não têm peça pronta.

## 11. Variação "minissérie em episódios" (sobras engraçadas)
Para falas soltas, sem história entre elas: agrupe por assunto e dê a cada grupo um **episódio** com cartela, desenho e música próprios.
Modelo: `scripts/melhores_momentos/edl_episodios.py` (use como `edl.py`; os outros scripts são os mesmos da seção 9).

| Peça | Como pedir | Quando |
|---|---|---|
| Cartela de episódio | `ep(n, nome, cor, cena, elenco, som)`, 1,75 s, entra empurrando | abre cada assunto; cor de fundo diferente em cada uma |
| Peças por cima da filmagem | `mural(..., sobre="sync")` com `cir` e `eti` | a etiqueta **desmente ou comenta** a fala ("tá salvando" → "(sentado)") |
| Quadro congelado P&B | `PM(..., congela="hd/quadro.png")` + círculo e seta | apontar o absurdo que passou sem ninguém ver |
| Tremida | `trm=segundo` no `PM` | impacto do letreiro (trovão, veredito) |
| Soco de zoom | `zz(ini, fim, zoom, x, y)` | última palavra da piada, no mesmo take |
| Silêncio cômico | efeito `MUDO` | a música para, sobra o grilo ou o disco arranhado; volta no próximo `"MUSICAx"` |

**Cenas novas** (`Futebol.tsx`): maonabola, tatica, muralha, suspeito, canela, dicionario, mapa, bolha.

**A graça é a resposta da edição**, não o desenho repetindo a frase: contradizer, levar ao pé da letra, contar (3º, 4º, 5º batendo no
número falado) ou dar veredito. No máximo uma resposta por fala.
**Corte:** `cortes.py` acusa as bordas; `vale.py` mostra o nível a cada 20 ms em volta de cada ponta, para mover até o vale. `reouve.py`
transcreve cada fala da voz montada e compara com a legenda. Outra pessoa falando junto no começo da frase: entre depois dela.
**Cuidado:** placa de carro fica fora do quadro (zoom ou desenho por cima); brinque com a situação, nunca com o corpo de quem aparece.
