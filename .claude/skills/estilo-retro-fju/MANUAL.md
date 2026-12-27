# Manual Retro FJU (sistema visual aprovado em 2026-12-23)

## Ideia
Título: **Retrospectiva FJU 2026** (tudo que aparece aconteceu em 2026).
O ano da FJU é um videogame: abre com "INSIRA A FICHA", cada evento é uma **fase** no **mapa do ano**, quem fala é um **jogador**
e o final pergunta "CONTINUAR?". 1920×1080, 30 fps.

## O que evita "cara de IA"
- Nada de degradê liso, vidro, brilho borrado ou cartão arredondado. Cor passa por **reticulado (dither)** ou **retícula de impressão**.
- Pixel é pixel: cenário desenhado em 480×270 e ampliado 4× sem suavizar (`Pix`).
- Motion em degraus de 15 quadros/s (`passo`); só foto e vídeo correm lisos.
- Sombra dura, contorno creme de adesivo, grão de papel, riscos e linhas de tubo por cima de tudo (`Acabamento`).

## Cores
noite `#140B33` · roxo `#3A1D8A` · violeta `#6B2BD9` · magenta `#F0298B` · laranja `#FF7A1A` · amarelo `#FFD21F` · ciano `#22D3E6` ·
creme `#FFF0D9` · da FJU: marinho `#14224F` e vermelho `#E0202E`. Cada evento tem a sua: Luau ciano, Mega Dance magenta, Mega Help verde-limão, Sunset laranja.

## Letras (contraste de peso)
Blocos desenhados ("RETRO") · **Chango** com contorno, extrusão e retícula (palavra forte, 1 ou 2 por vez) · **Jersey 10** (pixel: apoio, nomes, placar) ·
**Permanent Marker** (recado à mão, no máximo 1 por cena). Destaque = linha pequena em pixel + palavra grande colada embaixo. Sem legenda corrida de baixo.

## Logo
Sempre a **logo oficial da FJU com a pomba** (`public/logo`, recortada de "FJU NORTE SP"; o usuário pediu sem o NORTE SP). Só o material muda (blocos, extrusão).
`LogoFJU` no letreiro, `MarcaDagua` no canto durante o vídeo. Nada cobre a pomba. Logo nova: `scripts/logo.py <arquivo>`.

## Capa (pedido do usuário)
**Sem ícones de videogame** (controle, portátil, fita). Quem ambienta é o cenário: `Cidade` em pixel (serra, prédios com janelas acesas, Ponte Estaiada, palmeiras, nuvens riscadas) no pôr do sol.
O mesmo vale para o final.

## Roteiro (`motor/src/roteiro.tsx`)
O vídeo inteiro é a lista `ROTEIRO`: cada cena tem duração em batidas, sons e passagem; mudou a duração, tudo se reposiciona.
Chegou a gravação: preencha o `src` em `F(n,'TEMA','fala/x.mp4')` (o boneco sai) e ajuste a duração ao tamanho da fala; o som da fala ainda precisa ser ligado na mixagem.
A música inteira tem 224 batidas exatas: emenda sozinha em loop. `quadros.py folha.jpg .55` faz uma folha com 1 quadro por cena (precisa de `out/roteiro.json`).

## Datas de 2026 (confira com o usuário)
Luau 10/jan, Templo de Salomão · Projeto Esporte Jovem ("Olimpíadas") 16 e 17/mai, Centro Olímpico · Mega Dance 18/jul, Ibirapuera (15 mil) ·
Mega Help 19/set, Anhembi (+300 mil, somando outros países) · FJU Sunset 24/out, Villa-Lobos · A Noite da Herança (FJU Night) 13/nov. Fontes: notícias da universal.org;
a da vigília vem de post de rede social e dos arquivos. Parte das fotos de "Olimpíadas" tem arquivo de 22/nov e outra identidade: edição a confirmar.

## Peças (`motor/src/cenas.tsx`)
| Peça | Quando |
|---|---|
| `Abertura` / `Final` | começo e fim |
| `Jogador` | "fala aí, Fulano": nome entra em pixel |
| `Mapa` | troca de evento importante |
| `TelaArte` | arte oficial na TV e mergulho na tela |
| `Cheia` | material bom, tela cheia; **vídeo vertical: 3 lado a lado**, nunca 1 no meio do preto |
| `Dividida` | pessoa de um lado, janelas do outro (`lado`, `lug` A/B/C; alternar) (material fraco fica pequeno aqui) |
| `Retratos` | momento sem fala: texto de um lado, janelas do outro |
| `Canais` | vários eventos rápidos, trocando de canal |
| `Passagem` | `tetris`, `mosaico`, `circulo`, `chiado`: não repetir a mesma em seguida |

## Som
Música "Space City" (CC0, opengameart.org/content/space-city), 115 BPM; cortes contados em batidas (`b(n)`). Não gerar trilha.
Efeitos 8-bit sintetizados em `sons.py`, sempre com grave embaixo para não soar infantil. Com voz, ajustar o volume da música, sem deixá-la baixa.

Sons reais gerados no Magnific em `motor/public/sfx_real` (ficha, TV, canal, fita): converter para `public/sfx/*.wav`. O usuário liberou o Magnific para PSD, elementos e efeitos sonoros (não para música).

## Cuidado com as letras
Texto nunca solto em cima de branco, roupa ou foto clara: tarja escura ou contorno. Palavra dentro da margem, inteira e sem encostar na marca d'água.
Conferir cada texto num quadro grande antes de entregar.

## Material
- Selfie espelhada (letreiro ao contrário): desvirar no `prep.py`.
- Sem desfoque atrás das pessoas; sobra de tela vira cenário, janela.
- Rosto e cabeça inteiros no quadro; não usar `VIGÍLIAS/VID-20261114-WA0061` (meme com imagem de terceiros).
- Artes oficiais em `motor/public/arte` (site oficial, universal.org, Sympla e enviadas pelo usuário); Noite da Herança foi montada de 36 quadros do telão (`arte_telao.py`). Pé no Bairro: sem o texto de baixo. Encontro Jovem: a **logo oficial** (`logo/encontro_branco.png`) é o nome da fase.
- Pastas vazias no Drive em 2026-12-23: Atendimentos, IDE - Altar, Intellimen, Godllywood.

## Encaixe das letras (conferir em quadro grande antes de entregar)
- Nada de retícula, grão forte ou grade passando por cima de letra: a retícula do acabamento fica só na quina da tela.
- Nome de quem fala não encosta na pessoa: o tamanho já se ajusta ao comprimento do nome; confira com a gravação real.
- Rótulo do mapa e recado à mão sempre em tarja escura quando houver linha ou grade atrás.
- A TV da arte oficial aparece inteira, sem botão cortado na borda.


## Vídeo com fala (pedidos de 2026-12-24)
- **O mapa aparece sempre**: acabou um evento, vai para o próximo mapa. Ordem fixa de cada fase: `Voo` no mapa → `ArteTV` → pessoa + material → próximo `Voo`.
- **Mapa em 3D** (`mundo.tsx`, three.js a 480×270 ampliado 4×): sai do telão → panorâmica com os dois bonequinhos andando → mergulha em **primeira pessoa** (`Bracos`) até o telão com a arte → a arte vira a TV.
  `NOS` = fases; cada uma tem telão, letreiro, plateia, cenário e clima próprios. `voo`, `dentro` (fundo atrás de quem fala) e `geral` (ilha inteira) são as câmeras.
- **Voz sempre por cima e em alta qualidade**; trilha **combinando com cada evento**, trocada no começo de cada voo e audível sob a fala (cheia nos voos). Tudo CC0 do OpenGameArt; lista abaixo.
- A frase de passagem ("E o Mega Help, hein?") toca **sobre o mapa**, com a pessoa na frente; ela sai antes do mergulho.
- Quem fala varia: recorte na fase (`Fase`), janela (`JanFala`), filmadora em tela cheia (`Fita`), dentro da TV (`NaTV`).

## Recorte (sem tela verde)
`recorte.py <parte> <de>` (RobustVideoMatting ResNet50, ONNX) grava `public/fala/<bloco>/0000.webp` (figurinha com contorno) e `r0000.jpg` (quadro normal). Depois:
- `maos.py`: tira pedaço solto. **Mão que entra pela borda de baixo fica solta no ar**: ali use `Fita` ou `JanFala` (quadro normal), não o recorte. Procure com `tira.py`.
- `centros.py`: centro da cabeça por quadro; a figurinha acompanha quem se mexe. O corpo que encosta na borda da gravação fica encostado na borda da tela (`Pessoa` já cuida), senão aparece o corte reto.
- Não usar Real-ESRGAN em rosto: muda a pessoa.

## Montagem (`filme.tsx`)
`fala(bloco, t0, t1, [[cena, até, elemento, sons, passagem]...], sobra)`: tempos em segundos da própria fala; o resto se recalcula. `musica('m3')` troca a trilha ali.
`voz.sh` (trata cada pessoa separada, para não igualar os timbres) → `vozblocos.py` (um wav por bloco, chiado das pausas abaixado).
**Começo de fala: medir no som, não na transcrição.** O Whisper completou um "Não" cortado pela metade ("Não queremos que você apenas assista"), o que inverteria a frase; `auditar_cortes.py` acusou.

## Trilhas (opengameart.org/content/<nome>, todas CC0)
abertura space-city · Luau sandy-seaside-2 (CosmicCrystal) · Olimpíadas winning-the-race (Tozan) · Mega Dance funky-house (ali_kilinc) · Mega Help elevate (Fupi) ·
Sunset the-past-8-bit-lofi-hip-hop (Bobjt) · FJU Night midnight-drive (Pro Sensory) · Encontro Jovem summer-sunday (josepharaoh99) · Pé no Bairro slampe-synthwave-house (Fupi) ·
Batismos e reflexão up-in-the-sky (AntumDeluge) · virada "ainda há tempo de recomeçar" e final elevate-instrument-tracks (Fupi)

Mixagem: `scripts/mixar.py saida.wav -2.5 -9` (lê `out/mix.json`, gravado pelo `render.mjs`): voz -14 LUFS, 10 a 12 dB acima de trilha + efeitos; imprime a medida por fala.
`scripts/ouvir.py` transcreve a mixagem pronta: toda frase tem de sair inteira. Trilhas em `public/mus/m0..m10.wav`, niveladas a -16 LUFS.
Render em partes: `node render.mjs partes partes 0-452,453-932,...` (`out/partes.txt`), depois junta com o som; mudou uma cena, refaz só a parte dela. Juntar e comprimir (2 passagens, menos de 100 MB em 3:30): `scripts/juntar.sh partes out/mix.wav saida.mp4 3300`. Mudou cena ou som, rode o `mixar.py` de novo antes.

## Efeitos gerados no Magnific em 2026-12-24 (baixar pela criação, sem gerar de novo; áudio não vai para o Git)
mergulho `fHdJwj8CDY` · passos `TdRqFaQVNR` · galera `lJqWnRkgv9` · mar `p8Gk5Qyehw` · agua `Sy50WGJUb8` · subida `mEMSlxRhJQ` → `public/sfx/<nome>.wav`

## Conferir sempre
- Destaque grande não encosta na marca d'água (canto direito de baixo): largura máxima 1400 e fim do texto acima de 960.
- Pessoa do lado direito: a marca d'água sobe para o canto de cima (`MarcaDagua alto`), senão bate no FJU da camisa.
- Foto parada em tela cheia: no máximo uns 3 s; passou disso, divide em duas cenas com destaque próprio.
- Gravação em tela cheia (`Fita`) não leva linhas de TV por cima: elas já vêm no acabamento.
- Vídeo mais curto que a cena congela no último quadro: compare a duração do arquivo com a da cena.
- Cabeça inteira na filmadora (`Fita` ancora no topo).
- Primeira panorâmica também se move (vem da ilha inteira); mapa parado parece imagem fixa.


# Versão 2: histórias em 3D (pedidos de 2026-12-24, depois da primeira versão)
O usuário gostou muito da v1 e pediu para ir além: mini história antes de cada evento, boneco que vira a pessoa, transições 3D variadas,
Yuri sempre recortado (sem o quarto dele atrás) e começo com historinha. **`filme.tsx` agora é a v2 (4:17).** `Fita`, `JanFala`, `ArteTV` e `Voo` saíram.

**Ordem fixa de cada fase:** `Viagem` (mapa) → `Hst` (mini história) → `Arte` (arte oficial) → `Virada` (telão, boneco vira a pessoa) → material → próxima `Viagem`.

| Arquivo | O que tem |
|---|---|
| `motor.tsx` + `boneco.ts` | bonecos articulados (`poe`, `andar`, `sentado`, `festa`, `rindo`…), luz com foco, `Cena3D` (entra em mosaico) |
| `historias.tsx` | 13 histórias; em todas, o mesmo **jovem de capuz**: sozinho no Luau, chuta no fim das Olimpíadas, se emociona no Mega Dance, é ajudado no Mega Help, canta no Sunset, ora na FJU Night, fica na roda do Encontro, bate na porta no Pé no Bairro, é batizado, e no fim ele chama quem assiste |
| `historia.tsx` | história do Mega Help (logo que vira a cena), `Legenda` (lugar/data, `y` muda a altura) e `Balao` (fala curta, `dir` põe a ponta à direita) |
| `viradas.tsx` | `Arte`: nasce do fim da história (`onda`, `bola`, `cortina`, `logo`, `sol`, `feixe`, `luz`, `porta`). `Virada`: `queda`, `tv`, `bola`, `cortina`, `giro`, `clarao`, `blocos`, `scan`; a cabeça do boneco cai no lugar da cabeça real (`CAB` = altura do rosto e largura, medidas a olho por fala) |
| `mapa.tsx` | cada trecho com um jeito de ir: a pé, tocha, skate, ônibus, balão, lanternas, grupo que cresce, bandeira, barco, multidão até 2027 |
| `filme.tsx` | montagem + passagens 3D (`cubo`, `cuboV`, `carta`, `livro`, `cai`, `portas`), alternadas com as de pixel |
| `pecas.tsx` | `Fase`, `Cheia`, `Janelas`, `Frase`, `Pessoa`, `Fim` |

**Regras que saíram da conferência**
- Nenhuma informação inventada: lugar e data só os das artes oficiais. Encontro Jovem sem horário; FJU Night sem endereço.
- `Entra` usa `isolation:'isolate'`: sem isso a palavra grande fica por cima da passagem de blocos.
- `Frase` encostada na direita: `x + w` até 1800 (a letra ocupa uns 6% a mais que `w`).
- Mão que toca a borda direita da gravação fica com corte reto quando a pessoa anda na tela: ache com alfa na última coluna; troque por `Cheia` ou limpe (`limpa_mao.py`).
- Câmera colada em personagem: esconda quem está no lugar da câmera (`visible=false`).
- Arte 4:3 em tela cheia: escolha `pos` para o título não cortar em cima.
- Cena escura: rosto do boneco tem de dar para ver.
- Artes pequenas (Luau, Mega Dance, Esporte, Encontro) foram ampliadas 2x no Magnific e já estão em `motor/public/arte`.

**Conferir rápido:** `scripts/ver.sh folha.jpg 10,50,90` (quadros soltos) · `scripts/faixa.sh parte.mp4 folha.jpg ini n passo` (movimento) · composição `Teste` (`COMP=Teste`) = histórias em sequência.
Efeitos novos (Magnific, 2026-12-24; ficam fora do Git): porta, gol, risos, mergulhao, vortice, chuva, cortina, onda, luz, queda.


# Versão 3: armadura e Torneio no Society (pedidos de 2026-12-25)
**Armadura:** o Yuri gravou de camisa amarela e pediu a camisa original da FJU em pixel, "tipo uma armadura". `scripts/armadura/`, nesta ordem:
`rastro.py` (acompanha gola, ombros e peito) → `giro.py` (vira do corpo) → `lote.py` (veste os quadros; `armadura.py` desenha, `base.py` tem a camisa) → `limpa.py` (tira sobra da cor antiga) → `resto.py` tem de dar `[]`.
Rosto e pele nunca mudam. Ele veste em cena, logo depois do nome ("ITEM EQUIPADO: CAMISA FJU", `socui.tsx`). Boneco: `YURI` (amarelo) só no quarto, no túnel e na queda; depois `YURI2`.
A camisa em blocos é mais larga: destaque ao lado dele começa em x ≥ 1015.

**Torneio no Society** (`society.tsx`, fase 07, antes do Encontro Jovem). Só material do próprio torneio, **nunca as fotos das Olimpíadas**.
Mapa → história 3D (refletores acendem, "Falta um no time!", veste a camisa, final 1x1, gol no último minuto, taça) → final de verdade com a voz de quem estava lá (`rep`) → "É CAMPEÃO!" → o jovem entrega o troféu para quem assiste: "TEM FUTEBOL NA FJU! O PRÓXIMO CAMPEÃO PODE SER VOCÊ".
Quadra, times (azul x vermelho) e troféu copiam os de verdade. O placar é da história: não dizer qual time ganhou o torneio real.
- Fase nova no mapa: entra em `NOS`; em `mundo.tsx` e `mapa.tsx` os blocos antigos seguem a numeração velha (`i` / `V`), a nova usa 10. Ajuste `telaZ`, `telaY` e os índices no `filme.tsx`.
- Bonecos ficam em cache pela chave: mesma chave com outra roupa mostra a roupa antiga.
- Câmera que cruza alambrado: confira poste passando na frente com `faixa.sh`.
- Vídeo de celular com rotação errada: `195644` precisa de `transpose=2`, `194446` de `transpose=1`.
Trilhas: let-the-games-begin-0 (Tozan, CC0) na partida, victory-road (Snabisch, CC0) da taça em diante. Efeitos (Magnific, fora do Git): apito `MB2KW5cDCm` · chute `gOb0x00SXO` · rede `lJqcrcagv9` · refletor `rgEGbz4xtc`.
`scripts/nivel.py out/mix.wav ini fim`: volume por cena.
- **Nada com cara de festa junina em cena da igreja/FJU:** sem bandeirinhas; varal é de lâmpadas (Luau e Pé no Bairro trocados na v3).
- **Ninguém sem camisa à mostra** (pedido na v3): olhe todo clipe de esporte quadro a quadro; se aparecer, troque o clipe ou borre o tronco (`scripts/borrar_inva.py`: caixas por quadro + borrado de borda suave).

## Versão com Libras (boneco do VLibras)

Scripts em `scripts/libras/` (copiar para `~/projetos/libras/` e rodar lá). O boneco é a Hosana do VLibras, ferramenta gratuita do governo, sem login e sem crédito.

1. `python3 srv.py &`: servidor local que guarda o player e os sinais (`curl` pega `trie.json` em `dicionario2.vlibras.gov.br/static/TREES/2018.3.1.json`).
2. `voz.py medium`: tempo de cada palavra só da voz. Daí sai o `leg.txt` (`início|fim|texto`; `*` na frente = amarelo, nome da fase nos trechos sem fala).
3. `sinais.txt` (`início|GLOSA`): escrever em sinais, curto. Conferir cada palavra com `tem.py`; palavra fora do dicionário é soletrada e demora. Incluir também o que acontece nas historinhas sem fala.
4. `tudo.sh`: mede e grava quadro a quadro (`q/*.png`, transparente). Trecho marcado "rapido" (acima de 1,7x) = tirar palavra. O início parado de cada frase (1,3 s) é pulado.
5. `moldura.js` (moldura e legendas), `ext.py` (desliza o boneco para a mão não sair da coluna; tem que dar quase zero cortados), `montar.sh mestre.mp4 com_som.mp4 saida.mp4` (compõe com `compor.py`, quadro a quadro; o overlay+concat do ffmpeg perdia legenda e boneco). O mestre do Remotion é faixa completa (yuvj420p): ler com `in_range=pc`, senão a cor escurece.

6. `confere.py saida.mp4`: boneco presente e legenda certa no vídeo inteiro (tem que dar zero erros).

**Formato preferido (pedido do usuário em 2026-12-27): boneca pequena no canto, sem legenda.** O vídeo fica em tela cheia; a boneca, recortada com contorno creme, fica no canto inferior ESQUERDO (o direito tem a logo e o nome das fases). Ele achou que a versão com coluna e legenda dava destaque demais.
- Em `src/libras.ts`, `LIBRAS=true` empurra os títulos de baixo para a direita da boneca. Renderizar só as cenas com título (`remendos.json`: lista de `[início, fim]`; saída em `out/lib`).
- `montar_canto.sh mestre.mp4 com_som.mp4 saida.mp4` junta tudo (`canto.py`; `canto.py folha` testa a posição).
- Conferir: `temb.py` (boneca em todos os quadros) e `sinc2.py` (sincronia com a versão sem Libras, lendo os vídeos inteiros; com busca por tempo a medida erra 1 quadro).

Regras da versão com coluna: o vídeo encolhe (70%) e nada fica coberto; fundo escuro e liso atrás das mãos; número de quadros fixo (9039) nos scripts, trocar em vídeo novo. A tradução é automática: pedir para alguém que saiba Libras assistir antes de postar.
