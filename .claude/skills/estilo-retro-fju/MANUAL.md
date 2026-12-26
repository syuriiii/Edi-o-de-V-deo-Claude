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

## Versão vertical 1080x1920 (convite falado, 2026-12-26; pasta `vertical/`)
Uma pessoa falando, sem material de evento: ela fica recortada na frente e o cenário em pixel troca a cada ideia da fala.
1. Projeto como sempre (`motor/` em `rt/`); copie `vertical/vert.tsx` e `vertical/index.ts` para `rt/src/`. `POS`, `L` (legenda) e as cenas levam os tempos do vídeo: refaça pela `trabalho/final/palavras.json`.
2. `decupar` → quadros a 30 fps em `q/` → `recorte.py k 4` (4 processos; ~3,5 min para 22 s) → `rt/public/fala/`. O recorte também clareia gravação escura. Texturas verticais: `grao0-2.png` (540x960) e `riscos.png` (1080x1920).
3. Legenda palavra a palavra em 3 fontes: Jersey 10 (apoio) + Chango (palavra forte) + Permanent Marker ("olha", "hein?"). Base em y=1575 (fora da HUD do Instagram); no máximo 3 linhas, nunca em cima da boca.
   Tamanho do Chango que cabe na margem: 11 letras 91-99 · 8 letras 130 · 7 letras 134-148 · 5 letras 190.
4. Passagem **atrás da pessoa** quando a fala é contínua (só o fundo troca) e **por cima** só nos cortes de verdade.
5. Música da Banda FJU: instrumental (demucs) sob a voz, ~10 dB abaixo, e o vocal volta na cartela final (`mix.py`; trocar tempos e faixa).
6. Final: logo oficial, nome do evento, foto real da fachada, dia/hora e endereço.
- O `decupar-auto` lê "Não esquece, hein?" como erro de gravação e tira o trecho: conferir o que ele pôs em SAI.
- Corte que tira menos de ~0,15 s de fala contínua só dá tranco: juntar os clipes.
- `revisar.py --projeto` não casa a imagem (o fundo é todo trocado): usar a conferência de som/legenda/sincronia, o modo avulso e as folhas de quadros.

### Mesmo convite na horizontal 1920x1080 (`vertical/horiz.tsx`)
Mesmo som, tempos e recorte da vertical; `COMP=Horizontal node render.mjs video saida.mp4`. Pessoa de um lado (escala ~0,88), legenda e peças na coluna do outro (~1050 px), alternando o lado nas trocas de cena.
Onde a mão esquerda sai da gravação, a pessoa fica colada na borda esquerda da tela (senão aparece corte reto): medir o alfa nas bordas do recorte. Marca d'água do lado da pessoa. Texturas em `public/texh` (as verticais giradas 90°).
