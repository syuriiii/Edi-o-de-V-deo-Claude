# Estilo: Arquivo-ensaio (ensaio narrado com imagens de arquivo)

Referência: `instagram.com/reel/DhDnRoxxzit` (84 s, 1916×1078, 25 fps, narração em inglês, **ninguém falando para a câmera**).
Código: `remotion/src/arquivo/Arquivo.tsx` (composição `Arquivo`), guiado por roteiro JSON. Sai em 16:9 ou 9:16 (`"formato"`).
Exemplo de sintaxe (não de estrutura): `remotion/roteiros/arquivo-santos-dumont.py` (26 s, 27 cenas).

## 0. Direção: o estilo é uma linguagem, não um molde
Pedido do usuário: manter o estilo da edição, mas **entender o roteiro** e usar os elementos de formas diferentes a cada vídeo.
Antes de escolher cena, leia a narração inteira e grave no roteiro `direcao: {tema, tom, ideia}`:
- **tema**: do que fala, de quem, em que época e lugar. · **tom**: urgente, íntimo, irônico, épico, sombrio, didático…
- **ideia**: a imagem que amarra o vídeo, tirada DESTE roteiro (Santos Dumont: "cada queda deixa uma peça; as peças viram o avião").
  Teste: se a ideia serviria para outro roteiro, ainda não é a ideia.

**Fixo (é o que faz parecer o mesmo estilo):** legenda minúscula no centro · troca na palavra falada · corte seco como maioria ·
texto grande só na palavra-chave · fontes da seção 2 · fundo preto, branco e uma cor de destaque · acabamento de foto antiga.

**Muda conforme o roteiro:**
| O que o texto faz | Pense em | Em vez de sempre |
|---|---|---|
| abre com pergunta ou contradição | `digita` seco, ou um plano longo e parado que quebra na resposta | `rajada` |
| abre com fato ou data | `jornal`, `numero`, `tv` | `rajada` |
| abre com pessoa | `retrato`, `tiras`, detalhe da foto que abre até o rosto | nome em caixa |
| lista ou etapas | `trio`; `mural` ganhando itens; mesmo enquadramento trocando só o objeto | `trio` |
| número | `numero` sobre a foto; quantidade mostrada em imagens (`colagem` que enche) | número sozinho |
| conflito entre dois lados | `recortes` frente a frente; positivo × `neg`; preto × branco | `manchete` |
| emoção, perda, silêncio | **pare**: 1,5 a 2,5 s numa foto só, sem efeito, música sozinha | mais corte |
| virada | troque uma regra ali: o P&B ganha cor, a legenda some, o ritmo dobra ou para | lente vermelha |
| fecha com lição ou chamada | volte à 1ª imagem com outro sentido; última palavra no `liso`; `terminal` só em tema de tecnologia | `terminal` |

**Tom → ritmo e cor.** Urgente: mediana 0,45 s, `impacto` e negativo. Íntimo: 0,9 a 1,2 s, `foco`, `serif`/`manuscrita`, quase sem efeito.
Didático: 0,7 s, `trio`/`mural`/`espacado`. Sombrio: preto, `retrato`, `tv`, poucos sons. Irônico: corte que desmente a fala.
O ritmo respira **dentro** do vídeo também: lista acelera, frase forte segura.
Cor: `"paleta": {"vermelho": "#…", "ciano": "#…"}` troca o destaque e o negativo dele. Vermelho é o padrão; mude quando o tema pedir
(cor da marca, dourado de fé, verde de dinheiro). **Uma** cor de destaque por vídeo.
Música e sons: outra faixa a cada vídeo, escolhida pelo tom.

**Metáfora própria:** todo vídeo tem ao menos 1 cena que só existe por causa daquele roteiro (combinação nova dos tipos da seção 5 ou tipo novo
no `Arquivo.tsx`, seguindo o "fixo"). Não use todos os tipos: 5 a 8 bem escolhidos bastam.

**Conferência:** `scripts/conferir_arquivo.py roteiro.json` acusa abertura, final ou ordem iguais aos vídeos já feitos, efeito repetido e ritmo de metrônomo.
Corrija ou explique. Aprovado o vídeo, `--salvar "Nome"` e commit, para o próximo sair diferente.

## 1. O que faz o estilo
1. **Corte rápido**: ~100 planos em 84 s, mediana **0,6 s**. Imagem nova a cada 1 a 3 palavras, sempre na palavra falada.
2. **Imagem literal**: fala "patente" → desenho de patente; "de trás para frente" → carro capotando ao contrário.
3. **Legenda minúscula, branca, parada no centro exato** (1 a 3 palavras, sem caixa). O olho nunca sai do meio.
4. **Na palavra-chave a legenda some** e vira uma cena de motion com texto grande. Uma a cada 2 a 4 s.
5. **Três cores de motion**: preto, branco e o destaque (vermelho na referência; ver `paleta`). Ciano só como negativo dele.
6. **Capítulos**: o mesmo trio de objetos brilhando no preto volta a cada parte, com a câmera indo ao próximo.

## 2. Fontes (medidas com `fontmatch.py`, recorte limpo)
| Papel (`estilo`) | Fonte | Tracking | Evidência (IoU) |
|---|---|---|---|
| `legenda`, `numero`, `digita` | TeX Gyre Heros (Helvetica livre), 400 + contorno de 0,024 em para imitar o Medium | −0,09 / −0,075 / −0,06 em | 0,82 em "2014" (1º, no Bold) e 0,78 em "as a kid" (Nimbus Sans, mesmo desenho: 0,82). Em "junior" a Inter deu 0,86; ficou a Helvetica pelos glifos (a, R, 1) |
| `cond`, `caixa`, `espacado` | TeX Gyre Heros Condensed Bold | −0,065 / −0,045 / abre até +0,44 | 0,73 em "GIVE UP" (Roboto Condensed 0,76; escolhida pelos glifos) |
| `serif` | EB Garamond 400 com largura 80% | −0,055 | **sem medida própria**: a referência é uma Garamond condensada; Playfair deu 0,52 |
| `mono` | JetBrains Mono 700 | −0,10 | por glifos (o brilho atrapalha o score: melhor 0,50) |
| `manuscrita` | Nothing You Could Do + contorno | −0,03 | **aproximação**, por glifos |

## 3. Tokens (quadro com lado menor = 1080)
- Legenda 74 px, y = 49,7% · número 311 · condensada 262 · caixa 128 · digitado até 215.
- Vermelho `#EB0406` · ciano `#12F5E6` · tinta `#1B1B1E` · branco `#FFFDFF`.
- Fundo branco: 245 no centro, 228 em cima/embaixo, 176 nas laterais. Lente: cantos pretos redondos.
- Acabamento de foto: borda desfocada, brilho difuso leve, vinheta. **Não há trama de pixel** (parece haver nas miniaturas; é compressão).
- Jornal: retícula de ~7 px. Mosaico: grade 3×3 com linhas em 32,6/67,4% (x) e 32,5/67,5% (y).

## 4. Movimento (25 fps)
| O quê | Como |
|---|---|
| Foto/vídeo | zoom de +5% que assenta em ~3 quadros e segue ~4,5%/s; nunca para |
| Abertura (`rajada`) | 1 foto a cada **2 quadros**, com a frase digitada letra a letra e cursor `_` |
| `digita` | texto preto na lente; letras da borda esticam; rastro de 1 quadro ao digitar |
| Negativo (`neg`) | 1 a 3 quadros invertidos numa palavra forte |
| Retângulo negativo (`ret`) | 2 quadros invertendo só um pedaço do título |
| `mosaico` / `mosaico-centro` | 9 blocos brancos acendem em sequência (1 por quadro) e apagam em ~7, revelando a cena nova |
| `ciano` | 1 quadro vermelho na cena velha + 1 quadro ciano na nova; usar antes de `digita` |
| `foco` | desfoque de saída 4 q, de entrada 6 q |
| `espacado` | palavra abre o espaço entre letras em ~9 q |
| `trio` | câmera vai ao objeto em 0,42 s; rótulo `embaralha` até formar o nome |

Limite: cortes secos são a maioria. Efeito (mosaico, ciano, negativo) em ~1 de cada 4 cortes, nunca dois iguais seguidos.
Flashes repetidos podem incomodar quem tem fotossensibilidade: não encadeie mais de 3 por segundo.

## 5. Tipos de cena (`fundo.tipo`)
`midia` foto ou vídeo · `rajada` abertura · `tiras` 3 tiras de olhos · `digita` lente branca/vermelha · `retrato` pessoa recortada no preto ·
`jornal` · `mural` cortiça com polaroid e fio · `trio` capítulos · `manchete` notícia escura com marca-texto · `colagem` foto central com fotos em volta ·
`recortes` pessoas em P&B no azul · `tv` tela antiga · `liso` fundo claro · `terminal` monitor verde do final.

## 6. Estrutura da referência (exemplo, não receita: quem manda é a seção 0)
gancho em rajada (0–3 s) → tese em 1 palavra vermelha → personagem com nome em caixa + prova (jornal, mural) → "três movimentos" (`trio`) →
cada um: definição + exemplo real + número → virada na lente ("mas ninguém joga sozinho") → chamada no `terminal` → logo.
Fala de ~180 palavras por minuto na referência.

## 7. Como fazer um vídeo novo
1. `bash instalar.sh`; copie `remotion/` para `~/projetos/<nome>/`, `npm i`; mídia em `public/<nome>/`. Nada disso vai para o Git.
2. Narração do cliente (rascunho: `estilo-vox/scripts/voz.py`) → `scripts/transcribe.py` com tempo por palavra.
3. Conte **1 imagem a cada ~0,8 s** (60 s ≈ 60 a 75 imagens). Ordem: material do cliente → acervo (Internet Archive, Library of Congress) → skill `broll-viral` → Coverr/Mixkit.
4. Recortes (`retrato`, `trio`, `recortes`): `estilo-vox/scripts/recortar.py`. Tiras de olhos: corte a foto antes, com o olho no centro.
5. Escreva a direção (seção 0) e um plano `frase → o que se vê → por quê`; depois o roteiro em Python, usando o exemplo só pela sintaxe. A legenda **não** repete o texto grande da cena.
6. `scripts/quadros.sh roteiro.json pasta 0.5 1.2 …` e olhe a folha; rode `scripts/conferir_arquivo.py`; corrija; só então
   `npx remotion render src/index.ts Arquivo saida.mp4 --props=roteiro.json --crf=17`.
7. `scripts/mixar_arquivo.py video.mp4 roteiro.json public saida.mp4`: voz ~12 dB à frente da música, ducking leve, -14 LUFS (não renderiza de novo).
   O Remotion sai em faixa cheia (`yuvj420p`); converta para `yuv420p` bt709 `tv` antes de entregar, senão a cor pode mudar no Instagram.
8. Skill `revisao-final`. Aqui ela acusa "fim de palavra cortado" quando a imagem troca junto com a fala: confirme que a narração não tem emenda.

O texto se encolhe e volta para dentro da margem sozinho. No 9:16, `tiras` pede fotos menos largas.

## 8. Não fazer
- Legenda embaixo, com caixa ou colorida. · Texto grande sem estar na palavra falada. · Plano parado por mais de 1,5 s sem motivo no texto (pausa de emoção pode).
- Mais cores de destaque. · Imagem genérica: se não mostra o que é dito, troque.
- Manchete ou jornal **inventado sobre pessoa ou fato atual**: use notícia real, com a fonte. Data, número e nome sempre conferidos.
- Copiar as fotos, a voz ou a música da referência.

## 9. Lacunas
- Não reproduzidos: cenas 3D (peças de xadrez caindo, tabuleiro com linhas), logo desenhado em neon, explosão radial verde e globo de linhas. Peça como `midia` pronta.
- O `trio` da referência é 3D de verdade; o nosso é recorte com leve giro.
- Som: `sfx_detect.py` achou só 10 efeitos separáveis da voz (whoosh e impacto, 6 deles em cima de corte). Digitação, pop e volumes são escolha nossa; a trilha também.
- Posição calibrada pelas medidas da caixa das letras, não por overlay de todas as cenas.
