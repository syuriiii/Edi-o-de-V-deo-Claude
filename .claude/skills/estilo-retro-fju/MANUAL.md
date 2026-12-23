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
- Artes oficiais em `motor/public/arte` (universal.org e Sympla): Luau, Mega Dance, Mega Help, Sunset, Esporte Jovem; Noite da Herança foi montada de 36 quadros do telão (`arte_telao.py`). Sem arte achada: Encontro Jovem, Pé no Bairro, Batismos.
- Pastas vazias no Drive em 2026-12-23: Atendimentos, IDE - Altar, Intellimen, Godllywood.

## Encaixe das letras (conferir em quadro grande antes de entregar)
- Nada de retícula, grão forte ou grade passando por cima de letra: a retícula do acabamento fica só na quina da tela.
- Nome de quem fala não encosta na pessoa: o tamanho já se ajusta ao comprimento do nome; confira com a gravação real.
- Rótulo do mapa e recado à mão sempre em tarja escura quando houver linha ou grade atrás.
- A TV da arte oficial aparece inteira, sem botão cortado na borda.
