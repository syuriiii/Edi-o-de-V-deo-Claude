# Estilo: Piada-visual (cada frase vira uma piada na tela)

Referência: vídeo "O dólar…" de @abi0ner (130 s, 1276×720, 30 fps, narração sem pausa, **ninguém falando para a câmera**).
É a lógica de *Todo Mundo Odeia o Chris*: o narrador fala sério, a imagem corta e comenta.
Código: `remotion/src/piada/` (composição `Piada`), guiado por roteiro JSON, em 16:9 ou 9:16.
Exemplo de sintaxe (não de estrutura): `remotion/roteiros/piada-cafe.py` (25 s, 19 cenas).

## 0. Direção: a piada vem antes da imagem
O que o usuário pediu para aprender não é a fonte, é **a inteligência**: a imagem nunca ilustra só por ilustrar, ela opina sobre a fala.
Leia a narração inteira e grave `direcao: {tema, tom, ideia}`. A **ideia** é a metáfora que amarra o vídeo e só serve para ele
(demo do café: "o café é um agiota do sono"). Depois, frase por frase, escreva `fala` e `piada` em cada cena **antes** de procurar mídia.

**Como achar a piada (tente nesta ordem e fique com a mais específica):**
| Mecanismo | Pergunta | Na referência |
|---|---|---|
| Ao pé da letra | e se fosse exatamente isso? | "brasileiro não come dólar" → homem comendo com a bandeira; "come dólar" → homem cheirando dinheiro |
| Contradição | o que desmente a fala? | "tá tudo bem" → homem rindo de nervoso; "é claro que não" → imagens mostrando que sim |
| Sentido duplo | que outra coisa essa palavra é? | "farinha" → tijolos de pó branco, e a voz corrige: "não, essa farinha não" |
| Coisa vira gente | quem seria isso, se fosse uma pessoa? | Banco Central com pernas colando o cartaz "JUROS SUBINDO!" |
| Troca de universo | como isso seria num jogo, num filme, num app? | compra vira missão no mapa; farinha vira item raro e carta de Clash Royale |
| Interrupção | quem cortaria a fala agora? | "Quem é João?" → corta para um podcast |
| Meme com fala própria | que cena já diz isso melhor? | o meme toca com o áudio dele e a narração espera |
| Refrão | que frase volta com outro peso? | "era o seu." repetido, até "tbm é seu." |
| Rebobinar | qual detalhe do começo muda de sentido? | "lembra daquela notícia?" → as cenas voltam até a manchete |

**Teste de cada cena:** tire o som. Se a imagem serviria para qualquer vídeo sobre o tema, ainda é ilustração, não piada. Se precisa
de explicação, troque. Nem toda frase é piada: explicação difícil pede desenho claro, e a frase mais séria pede tela limpa.

**Fixo (é o que faz parecer o mesmo estilo):** imagem que comenta · mistura de universos · personagem de traço que volta · mundo claro × escuro ·
texto seco só na palavra-chave · corte seco · sem legenda corrida · fontes da seção 2.
**Muda sempre:** personagem, universos, mecanismos, ordem, abertura, final, música. Não use a sequência da referência nem a da demo.

## 1. O que foi medido
- 86 planos em 130 s: mediana **0,87 s** (metade entre 0,56 e 1,42). ~3 palavras por segundo, quase sem pausa; o silêncio é guardado para antes do golpe.
- Texto grande em ~1 de cada 4 cenas. Sem legenda corrida.
- **Mundo claro** = normal. **Mundo escuro** = problema. **Inverter** no meio do plano (`virar`) = susto.
- Corte seco é a regra. Apagar/acender (0,4 a 0,7 s) só para passagem de tempo ou capítulo. 1 quadro branco no número que assusta.

## 2. Fontes (`fontmatch.py`; scores honestos)
| Papel (`estilo`) | Fonte | Evidência |
|---|---|---|
| `grossa`, `torta` (inclinada) | TeX Gyre Heros 700 (Helvetica livre), tracking −0,07 | escolhida pelos glifos (R, $, a). No score, Archivo 800 deu 0,81 em "todos." e Archivo 700 0,75 em "inflação." |
| `serifa` | EB Garamond Italic a 86% da largura | **aproximação**: 0,33 a 0,45; escolhida pelo "h" que fecha para dentro |
| `mao` | Darumadrop One | 0,705 "GOAT."; 0,69 "vem com o"; 0,50 "COMPARTILHA!" |
| etiqueta de nome (`placa`) | Monocraft | 0,85 |
| manchete (`print`) | Open Sans 700/400 | pelos glifos |
| escrita no desenho / cartela | Patrick Hand / Londrina Solid 900 | pelos glifos, sem score |

## 3. Cores e geometria
Âmbar `#FAB232` · limão `#C8FC43` · verde `#23F72A` · vermelho `#ED2023` · claro `#F7FBFD` · escuro `#010002`. Limão = palavra-chave, vermelho = problema,
âmbar = assinatura. Uma cor por texto. · Bloco no centro, 55 a 76% da largura; a serifa sobe por cima da linha branca, com sombra suave. ·
O fundo escurece 72% **no mesmo quadro** em que a 1ª palavra entra.

## 4. Movimento
- **Texto entra seco**, palavra por palavra, na palavra falada. Sem fade, sem pulo.
- **Tremido de desenho refeito à mão**: traço troca 8 vezes por segundo, texto 6 (já embutido).
- Zoom lento de ~3%/s em manchete e desenho (`zoom`). · `abre`: câmera recua em ~1,1 s e revela o que estava fora (o preço, a conta).
- Objetos entram secos, um a um, cada um na sua palavra (`em`).

## 5. Peças
`fundo.tipo`: `midia` (vídeo/foto; `canto` = câmera de reação) · `desenho` (`mundo`, `pecas`, `virar`) · `print` (manchete real, `fonte` obrigatória) ·
`cartela` ("TRÊS HORAS DEPOIS") · `memoria` (rebobina cenas, clareando até a que importa) · `liso`.
Troca: `entra` corte/acende/branco, `sai` corte/apaga.
Desenho (`Desenho.tsx`): `boneco` (parado, pensa, ombros, aponta, oferece, bebe, caido, costas, comemora; chapéu, óculos, gravata, rosto) · `placa` · `texto` ·
`balao` · `papel` · `xicara` · `porta` · `mesa` · `bateria` · `tv` · `relogio` · `maleta` · `estante` · `moita` · `raios` · `seta` · `sombra` ·
`traco` (qualquer desenho em caminho SVG) · `img` (ilustração a traço pronta) · `video` (meme recortado em .webm transparente **dentro** do desenho).
O vídeo novo quase sempre pede um objeto que não existe: desenhe com `traco` ou acrescente a peça. Unidade: menor lado do quadro = 1000, origem no centro.

## 6. Som
Medido: música contínua por baixo da voz (~6 dB abaixo nas pausas), −14,3 LUFS, e a música cai quando o meme fala. Só 4 efeitos deu para separar da voz.
**O mapa de efeitos é escolha nossa:** pop no objeto que surge, clique no relógio, golpe grave na revelação, trombone triste na decepção, rebobinar na memória,
caixa registradora no dinheiro. No máximo 1 efeito a cada ~2 s. Fontes: `broll-viral`/bibliotecas livres ou a skill `efeitos-sonoros`.
Voz: tom sério e reto. Quem faz graça é a imagem.

## 7. Como fazer
1. `bash instalar.sh`; copie `remotion/` para `~/projetos/<nome>/rem/`, `npm i`; mídia em `rem/public/<nome>/`. Nada disso vai para o Git.
2. Narração → `scripts/transcribe.py` (tempo por palavra). Apare silêncio, menos o que vem antes do golpe.
3. Direção + tabela `fala → mecanismo → o que se vê`. ~1 cena por segundo (60 s ≈ 55 a 70). Só depois busque mídia (`broll-viral`).
4. Meme em fundo verde: `ffmpeg … colorkey=0x<cor medida>:0.14:0.05,despill=green` → VP9 `yuva420p`. Comece em 0,14; mais que isso comeu pescoço e roupa.
   Encoste a base do recorte no pé do quadro ou esconda atrás de um desenho (senão ele parece flutuar).
5. Roteiro em Python (use o exemplo só pela sintaxe) → `COMP=Piada FPS=30 scripts/quadros.sh roteiro.json q 0.5 1.4 …` → **olhe a folha** → `scripts/conferir_piada.py roteiro.json`.
6. `npx remotion render src/index.ts Piada mudo.mp4 --props=roteiro.json --crf=17 --muted` → `scripts/mixar_arquivo.py mudo.mp4 roteiro.json public mix.mp4 --alvo 8`.
7. Converta de `yuvj420p` para `yuv420p` bt709 `tv` (`-vf scale=in_range=pc:out_range=tv,format=yuv420p`) e rode a `revisao-final`. Ela pode acusar "gaguejo" em
   pergunta e resposta ("Quem é Cláudio? Cláudio é…") e "tela preta" na `cartela` que acende: confira e explique.
8. Aprovado: `conferir_piada.py roteiro.json --salvar "Nome"` e commit.

## 8. Não fazer
- Legenda corrida, texto com animação de entrada, transição enfeitada. · Imagem genérica de banco no lugar da piada.
- Manchete ou fala **inventada** sobre pessoa, empresa ou fato real: só notícia real, com o link em `fonte`. Etiqueta e cartaz fictícios só em personagem fictício.
- Piada com tragédia, doença, etnia ou religião. Em vídeo da igreja, humor leve e sem deboche da fé; em cliente sério (seguro, saúde), 2 ou 3 piadas bastam.
- Copiar as piadas, os desenhos, a voz ou a música da referência. · Meme e cena de filme em **anúncio pago** sem avisar o cliente do direito autoral.

## 9. Lacunas
- A serifa é aproximada. · O traço da referência é giz/lápis de cor hachurado; o nosso é contorno a traço com cor chapada. Para igual, use `img` com ilustração pronta.
- Carta de Clash Royale, mapa do GTA e Minecraft da referência não foram refeitos como peça: entre com captura em `midia` ou desenhe.
- Texto e desenho foram comparados lado a lado com a referência, sem overlay numérico de posição.
- Os "momentos em que o meme fala" não têm campo próprio: monte o áudio do meme já dentro da trilha de voz e deixe o vídeo mudo em `midia`.
