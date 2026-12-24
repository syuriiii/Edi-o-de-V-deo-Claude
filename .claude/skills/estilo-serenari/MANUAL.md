# Manual de Edição: Reels Serenari Spa

Padrão extraído do vídeo de referência da cliente (*"O fim do ano chegou…"*, Serenari Spa, 26 s) e refinado com
as correções que ela pediu em cima dos testes. Todas as medidas foram tiradas da referência pixel a pixel (720×1280)
e convertidas para a entrega em **1080×1920**.

> Regra mestra: **converter a cor → decupar → legendar.** A cor sai da conversão padrão, o áudio e o vídeo saem limpos
> da `decupagem-profissional` e só então recebem a identidade visual Serenari pelo `scripts/legendar.py`.

> **REGRAS OBRIGATÓRIAS DE DECUPAGEM E MONTAGEM (pedido da cliente; erro aqui = refazer o vídeo):**
> 1. **Só a fala principal**: nada de voz de fundo, take errado, falso começo, fala repetida ou silêncio travado.
> 2. **Take termina depois da última sílaba** (~0,08 s depois do último som) e começa ~0,04 s antes da 1ª.
> 3. **B-roll vai ATÉ o corte**: se o B-roll termina a menos de 1,2 s de um corte, ele é esticado até o quadro exato
>    do corte (e começa no corte se estiver perto dele). **Nunca** aparece um pedacinho do take anterior/seguinte
>    entre o B-roll e o próximo take. Use `broll.py --cortes $(python3 scripts/cortes_reais.py final/decupado_cauda.mp4 final/decupado_relatorio.json)` (cortes medidos no próprio vídeo,
>    quadro a quadro) e confira que só há UMA troca de imagem em cada corte. A transição entra nesse corte.
> 4. **Toda palavra falada aparece na tela**: ou na legenda de fala ou no destaque. A legenda nunca junta palavras
>    de antes e de depois de um destaque. O `legendar.py` para com erro se alguma palavra ficar sem texto.
> 5. **Música mais alta**: `--musica-db -9` (padrão do `legendar.py`; antes era -15 e a cliente achou baixa).
> 6. **Pergunta → "?" no destaque**: se a frase do destaque é pergunta, a linha de baixo termina com "?"
>    (`"base": "duas horas?"`; a fala é achada igual, a pontuação é ignorada na busca). Ex.: "VIVER JUNTOS?",
>    "DUAS HORAS?", "SERENARI SPA?".
> 7. Abrir o vídeo inteiro mentalmente pela transcrição final + conferir os quadros dos cortes antes de entregar.

---

## 1. Formato
| Item | Valor |
|---|---|
| Resolução | 1080 × 1920, 30 fps, H.264 CRF 18 |
| Duração alvo | 20–30 s (a referência tem 26 s) |
| Áudio | AAC 256k, master **-11 LUFS** (a cliente achou -14 baixo), pico máximo **-2 dBTP** (`--master-lufs`) |
| Logo | **não usa logo**: a referência da cliente não tem. Se ela mandar uma, combinar a posição antes |

## 2. Cor (OBRIGATÓRIO): conversão padrão
- Antes de transcrever e decupar: `python3 .claude/skills/conversao-hdr/scripts/converter_hdr.py brutos/ --saida sdr/`
- O que faz: HLG / Dolby Vision 8.4 do iPhone (e PQ/HDR10) → **Rec.709**, tone mapping **hable a 100 nits**, **`desat=0`**,
  saída marcada bt709. SDR que já é Rec.709 só é redimensionado.
- **Sem LUT, sem look e sem filtro por cima.** A cor fica como foi gravada. Daí em diante use **só** os arquivos de `sdr/`.
- Ferramentas de luz/pele (`pele_suave.py`) só se a cliente pedir, num take específico.

## 3. Decupagem (sempre)
Skill `decupagem-profissional/` (leia o `SKILL.md` e o `references/manual_decupagem.md` dela).
1. **Nunca fala repetida**: de cada frase fica uma take, a melhor (completa > fluida > clara > mais recente).
2. **Sem falso começo, sem bastidor, sem "é…"**.
3. **Sem silêncio chato**: pausa interna > 0,30 s vira respiro de 0,12 s. Ritmo **dinâmico**.
4. Corte sempre no silêncio, nunca no meio da palavra (snap automático + micro-fade da skill).
5. **SEM ZOOM / PUNCH-IN** (pedido da cliente: "não precisa dar esse zoom gigante, o vídeo fica normal"):
   renderize com `--zoom 1`. Enquadramento exatamente como gravado.
6. Ordem final segue o roteiro; abertura com a take mais firme.

**Corte pela voz principal (obrigatório, pedido da cliente: "não pode haver silencinho, travamentinho"):**
- Gere os cortes com `python3 .claude/skills/fluxo-rapido/scripts/cortes_precisos.py <projeto> trabalho/spans.json`
  (cada span = `{"arq", "de", "ate"}` da fala escolhida). Ele mede o nível da **voz principal** e corta no ataque/final
  dela: não come sílaba, não deixa pausa > 0,2 s (entre frases sobra ~0,1 s) e **não pega voz de fundo**.
- **Voz de fundo**: quem grava costuma contar "um, dois, três" ou falar "beleza, gente" ~20 dB abaixo da fala, colado
  no começo do take. Isso NÃO pode entrar. O Whisper às vezes atribui essa voz à fala (ex.: "Aqui" em 0,0 s); confira
  isolando o trecho e transcrevendo.
- Retake colado ("supermercado. Você enfrenta…"): corte no vale de energia entre as duas (`ini_min`/`fim_max` no span).
- Frase inteira de um take = um span só (não picotar "Ritual / escalda pés / frutas" em clipes separados).
- Nunca emendar pedaço de take de erro/risada para "completar" uma frase: se nenhuma take tem a frase inteira, tire a
  frase e mantenha o roteiro corrido.
- Depois do decupado: transcreva o áudio inteiro (large-v3-turbo, sem VAD) e liste os silêncios > 0,22 s. Zero.
- **Quem está em quadro fala** (cliente: "a pessoa está de boca fechada e o som rodando"): se a frase aparece 2× no
  mesmo take, a 1ª costuma ser quem lê o roteiro fora de quadro (mais alta, boca parada). Use a da pessoa em quadro:
  compare nível da voz e movimento da boca (diferença de quadros na região da boca) antes de escolher.
- **Respiro natural em todo corte** (cliente, dez/2026: "cortes muito em cima da palavra, todo vídeo"): o
  `cortes_precisos.py` deixa 0,15 s antes do ataque e 0,30 s depois do fim da fala (sem encostar na voz vizinha).
  Pausa de 0,25–0,45 s entre frases é natural e fica. Depois do `cortes.json`, rode
  `python3 .claude/skills/fluxo-rapido/scripts/conferir_bordas.py <projeto>` (o Whisper estica a 1ª palavra até o
  silêncio, então alerta de começo se confirma pela energia; alerta de fim é sério).
- **Batida no microfone** antes da fala (grave forte <200 Hz, ex.: "o início o áudio dela está ruim"): comece o
  clipe depois dela (`ini_min`).
- **Take que perde o foco** (ex.: ele aproxima o voucher e o rosto desfoca): use outro take ou outro trecho do mesmo
  take com o rosto nítido; meça a nitidez (variância do Laplaciano no rosto) quando houver dúvida.
- **Não comer o fim da palavra** ("supermercado" cortado): quando usar `fim_max`, transcreva o trecho com 1 s a mais e
  confira onde a última palavra termina de verdade; o corte fica depois dela.
- **Não comer o começo** ("Falta", "Vive"): deixe 0,10–0,15 s antes do ataque da voz (F, V, S quase não aparecem na
  energia). Se o `decupar` avisar "cortou o começo", recue o `ini` do clipe.
- **Nada de voz de fundo no começo do clipe** (o "e" antes do "Temos"): olhe a energia dos primeiros ~1 s do take; voz
  ~20 dB abaixo da principal fica fora (`ini_min` no ataque da voz principal).
- **"Estalo"/take picado**: não divida uma frase do mesmo take por pausa < 0,6 s (padrão do `cortes_precisos.py`);
  um pulo de imagem no meio da frase é pior que a pausa curta.
- **Abertura = o roteiro**: se a cliente diz onde o vídeo começa, tudo antes sai, e os destaques daquele trecho também
  (senão o `legendar.py` para com "não achei a fala").
- Depois de re-transcrever, confira os destaques contra o texto novo (o Whisper alterna "pra"/"para", "Duo"/"Du").

Cuidados aprendidos:
- O mapa pode marcar como "retake" duas frases que são **continuação** uma da outra (ex.: "90 minutos de massagem" +
  "escalda pés…"). Leia o texto, não só a etiqueta.
- **Voz de quem lê o roteiro (vídeo de fim de ano, erro que a cliente pegou):** fora de câmera, alguém fala a frase
  baixinho (~-30 dB) e a apresentadora repete em volume normal (~-13 dB). O Whisper transcreve as duas, ou só a do
  roteiro. **Nunca use a voz do roteiro**: na imagem, ela está sorrindo de boca fechada. O `editar.py preparar` marca
  essas frases com 🔈VOZ BAIXA e lista as falas em volume normal sem transcrição (🗣). Transcreva a take dela isolada e
  use um clipe manual `exato`. Confira o volume no início de cada clipe para não sobrar o finzinho da voz do roteiro.
- **Take torto** (a cliente reclamou): confira o prumo de todo take pelo logo/parede (o logo do Serenari é vertical).
  Meça a rotação de cada take contra um quadro reto do mesmo salão (SIFT + `estimateAffinePartial2D` na área da parede)
  e endireite só os trechos tortos (≥ 1°), com zoom mínimo para não aparecer borda: `rotate` + escala `cos θ + 16/9·sen θ`.
  No vídeo de fim de ano: IMG_7277 −2,9°, IMG_7278 −2,3°, fim do IMG_7274 +2,3°. A conferência de sincronia acusa falso
  alerta nos trechos girados (ela compara com o bruto sem rotação); confirme que tempo e número de quadros não mudaram.
- Não corte colado no fim da palavra: o "s" final do "viagens" ia até 9,86 s e o corte em 9,78 s o comia ("viagem").
  O `editar.py decupar` agora avisa "fim de palavra cortado" (som agudo de "s"/"ch" depois do corte): estenda o `fim`.
- Endireitar: `python3 .claude/skills/fluxo-rapido/scripts/endireitar.py --projeto ... --ref <arq>:<s> --area 0,0,0.65,0.47`
  (régua = quadro reto, área só parede/logo, sem árvore nem pessoa). Rode `--so-medir` antes.
- **Decupagem rigorosa (pedido da cliente, vídeos 3 e 4):** só a fala principal. Sai: voz de pessoa no fundo
  (ex.: "Onde este é?" antes do take, "É isso aí", contagem "um, dois, três"), takes quebrados ("Já sabe?",
  "imaginou viver uma… ah, não"), retake inferior mais baixo/abafado. Takes gravados um por arquivo: use clipe
  **`exato`** com início/fim medidos na energia do áudio (10 ms): início ~0,04 s antes do 1º som, fim ~0,08 s depois
  do último som (o "s" final some devagar, não cortar). Sem corte interno quando as pausas do take são ≤ 0,30 s
  (cortar dentro do take dá a "travada"). Confirme transcrevendo trechos isolados (o Whisper erra o tempo da 1ª
  palavra e inventa palavra em ruído de fundo).
- Depois do `decupar`, confira se o `falas.txt` começa cada take pela 1ª palavra; se faltar, gere as palavras da
  legenda transcrevendo o próprio decupado.
- B-roll de massagem/ofurô: pasta de takes da cliente no Drive; escolher os melhores pelo contact sheet (3 quadros
  por arquivo, só verticais), converter a cor (`converter_hdr.py`) e pôr **em tela cheia** (`broll.py`) só onde a
  fala cita massagem/ofurô. A subpasta "Cópia de Sem edição" é atalho sem acesso público: baixe os arquivos pelo ID.
- Quando a mesma frase é repetida, o Whisper às vezes "engole" a repetição numa palavra só (ex.: "Agora é o momento"
  sumiu dentro do "de"). Use um clipe manual por tempo (`{"arq":0,"ini":31.06,"fim":34.40}`).

## 4. Legenda de fala (posição FIXA): recriação do modelo de legenda do CapCut
| Item | Valor |
|---|---|
| Fonte | **Staatliches** (`fontes/Staatliches-Regular.ttf`), a do modelo do CapCut. Encontrada comparando letra por letra com a prévia "LE RAPIDE RENARD BRUN" que a cliente mandou |
| Caixa | CAIXA ALTA, branca |
| Altura da maiúscula | 40 px |
| Espaçamento entre letras | +6% do tamanho da fonte; leve engrossado (0,8%) |
| Contorno / sombra | contorno escuro fino e nítido + sombra suave por baixo |
| **Caixinha** | retângulo arredondado **verde `#214122`** (mediana de 12 quadros da referência), raio 9 px, folga 15 px nas laterais, 19 px em cima e 16 px embaixo |
| **Animação** | a legenda entra seca (sem fade). A caixinha fica atrás da palavra falada e **desliza e muda de largura** até a próxima em **0,10 s** (ease-out) |
| Palavras por vez | **1 a 3** (até ~16 letras). Quebra em vírgula/ponto ou pausa > 0,4 s. Não termina em conectivo ("E", "DE", "COM"…) quando a próxima tem espaço; **nunca passa de 3 palavras** |
| Posição | **fixa**, sempre: centralizada, centro da linha a **78% da altura (y = 1501)**. Nunca muda |
| Convivência | some enquanto um destaque está na tela. **Nenhuma palavra fica sem legenda**: só as palavras que o destaque mostra saem da legenda (a palavra seguinte aparece mesmo com o destaque saindo) |
| Pergunta | **"?" sempre** na legenda e no destaque (`"base": "especial?"`) |
| Convivência | some enquanto um destaque está na tela (**nunca aparece junto com o destaque**). **Nenhuma palavra fica sem legenda**: só as palavras que o próprio destaque mostra saem da legenda de baixo. Se a fala continua colada no destaque (ex.: "…de Natal **para a** última hora"), essas palavras entram na legenda de baixo **assim que o destaque some**, começando por elas, mesmo que tenham sido ditas um pouquinho antes. Se a fala entre dois destaques é curta demais para ler (o script avisa `aviso legenda: legendas rápidas`), **tire ou troque um dos destaques** em vez de mostrar legenda junto com destaque. O `legendar.py` confere sozinho e imprime `legenda: todas as N palavras aparecem ✅` ou `ATENÇÃO legenda: palavras faladas sem legenda: ...` (não entregue com ATENÇÃO) |
| Convivência | some enquanto um destaque está na tela. **Nenhuma palavra fica sem legenda**: só as palavras do próprio destaque saem da legenda de baixo; a palavra colada logo depois dele ("compromissos / **EM** dezembro", "Serenari / **CADA** detalhe") sempre aparece |

## 5. Legenda destaque ("cascata 3D"), sempre ABAIXO da pessoa
| Linha | Fonte | Caixa | Tamanho |
|---|---|---|---|
| Cima | **Creato Display ExtraBold** (conferida por medição: espessura e largura batem com a referência) | frase normal ("Nossa sala") | maiúscula = **50%** da de baixo |
| Baixo | **Bebas Neue** | CAIXA ALTA ("EXCLUSIVA") | pela largura: 45–85% da tela (máx. 15% da altura) |

- **Linhas alinhadas, com um respiro entre elas (pedido da cliente, vídeo da premiação):** NÃO sobrepor uma linha na
  outra. Espaço = 30% da altura da linha de cima (`dest_espaco`), o que também livra as pernas de "p", "g" e "ç".
  Sombra suave 3D continua (a de cima projeta sombra leve para baixo). A linha de baixo tem a própria sombra no vídeo.
- **Acentos sempre visíveis:** se a palavra de baixo tem acento (VOCÊ, OFURÔ, É), o espaço aumenta o suficiente para
  o acento aparecer inteiro.
- **Animação** (a cliente pediu "animação bem complexa e bonita", não a cópia literal da referência):
  - Cima: cada palavra **sobe de trás de uma máscara**, em sequência (0,07 s entre palavras, 0,34 s de subida).
    Começa quando a fala dela começa.
  - Baixo: quando a palavra é falada, as letras **caem do centro para fora**: entram a 155%, desfocadas e um pouco
    abaixo, e assentam com **quique** leve e **brilho suave no impacto** (cascata de 0,24 s, 0,42 s por letra).
  - Na tela: o bloco **respira** (+3%, bem devagar).
  - Saída (0,24 s): as letras sobem, desfocam e somem em sequência, **antes da próxima palavra falada**.
- **Posição:** zona do corpo, **abaixo do rosto** (centro do bloco entre 55% e 67% da altura, nunca abaixo de 73,5%,
  para não encostar na legenda). **Varie lado e tamanho** de um destaque para o outro, para não ficar na cara da pessoa e
  ficar bem diagramado: `baixo-esq`, `baixo-centro`, `baixo-dir`, `corpo-esq`, `corpo-centro`, `corpo-dir`, `pe-centro`.
  Com `"pos": "auto"` o script detecta o rosto, foge dele e não repete o lugar anterior.
- **Posição livre** `"pos": "al:x:y"` (`al` = `c`|`e`|`d`; x e y em fração da tela, y = centro do bloco), para
  compor no espaço vazio do take (parede de plantas, madeira do ofurô). Use em vídeo de **locução por cima de takes**
  (sem pessoa falando): olhe o quadro de cada destaque e nunca ponha letra branca sobre fundo branco (cama, toalha).
- **Quando usar:** um destaque a cada 3–5 s, na palavra-chave (benefício, produto, CTA). Na referência:
  "Agora / É HORA DE RELAXAR", "Nossa sala / EXCLUSIVA", "Noventa minutos / DE MASSAGEM",
  "Nosso exclusivo / OFURÔ", "Reservar um tempo / PARA VOCÊ".
- **Pergunta leva "?"** no fim da linha de baixo (`"base": "viver juntos?"`).
- O texto mostrado pode diferir do falado: fala "90 minutos", destaque "Noventa minutos" (`fala_topo`).
- **Pergunta leva "?" no destaque** ("Um momento / PRA CUIDAR DE VOCÊ?"): escreva o `?` no `base`/`topo`.

### destaques.json (modelo em `exemplos/destaques_referencia.json`)
```json
{"correcoes": {"escalda-pés": "escalda pés", "estressos": "estresses"},
 "destaques": [
   {"topo": "Nossa sala", "base": "exclusiva", "largura": 0.60, "pos": "baixo-dir"},
   {"topo": "Noventa minutos", "fala_topo": "90 minutos", "base": "de massagem", "largura": 0.70, "pos": "auto"},
   {"topo": "Reservar um tempo", "base": "para você", "largura": 0.66, "segura": 0.9}]}
```
`topo`/`base` precisam ser palavras **faladas em sequência**: o script acha essas palavras na transcrição e sincroniza.
`segura` = segundos depois da última palavra (padrão 0,3; o último destaque do vídeo pode ficar 0,9).

## 6. Grafia do cliente
- **Serenari Spa** (marca).
- **ofurô**, com acento ("OFURÔ" no destaque).
- **escalda pés**, sem hífen na legenda ("ESCALDA PÉS", como na referência). O Whisper escreve "escalda-pés":
  `"escalda-pés": "escalda pés"` em `correcoes`.
- **estresses**. O Whisper às vezes escreve "estressos": `"estressos": "estresses"`.
- "90" falado vira **"Noventa minutos"** por extenso no destaque (referência).
- Acentos sempre corretos e visíveis (Ê, Ô, É).

## 7. Final / respiro
- Depois da última palavra, **~1 s** de imagem antes de acabar (padrão do repositório). Nunca corte colado na fala.
- **Nunca congelar o último quadro** (cliente reprovou, dez/2026). O respiro é **imagem real** do último take:
  no `spans.json` do último trecho use `"cauda": 0.75` (o clipe termina 0,75 s depois da última palavra) e finalize
  direto do `decupado.mp4`, sem `tpad`. A trilha faz fade-out de 1,2 s (o `legendar.py` já faz).
- O último destaque (CTA, ex.: "Reservar um tempo / PARA VOCÊ") pode segurar 0,9 s.

## 8. Áudio: voz, música e efeitos sonoros
**Voz:** `scripts/limpar_voz.py` (DeepFilterNet3, 8% do original de volta) → `--voz` no `legendar.py`. A cadeia do
`legendar.py` (igual à RB): passa-alta 80 Hz, -1,5 dB em 250 Hz, +2 dB em 3,2 kHz, compressor 2,5:1. Master -11 LUFS / -2 dBTP.

**Música** (padrão do repositório; a cliente ainda não definiu uma trilha própria):
- Instrumental, **sem voz cantada**, **calma e elegante, clima de spa** (ambient/lo-fi suave, piano, pads; ~70–100 bpm).
- **-1 dB com `--duck 3`** (cliente reclamou de música baixa 3 vezes, dez/2026; fica ~12 dB abaixo da fala; nunca acima da voz) com ducking leve (`--duck 3`), começando cheia no 1º quadro (`--musica-fade-in 0.05`, entrada na 1ª batida
- **-9 dB** (pedido da cliente: estava baixa em -15) com ducking leve (`--duck 3`), começando cheia no 1º quadro (`--musica-fade-in 0.05`, entrada na 1ª batida
  forte), fade-out de 1,2 s no final. O script nivela qualquer trilha para -19 dBFS RMS antes, então -15 é sempre o mesmo volume.
- **Música: buscar, nunca gerar** (gerar trilha no Magnific gasta a cota do editor): `python3 .claude/skills/estilo-sin/scripts/audio_search.py music "<clima>"` (busca do Magnific) ou música da internet com licença livre para uso comercial (anote a fonte). Se a busca der erro 401, avise o editor. Clima: "calm spa ambient piano".
- **Lo-fi** em todo vídeo (pedido da cliente, dez/2026). Vídeo de Natal/fim de ano: **música de Natal de verdade**, uma
  **diferente em cada vídeo** da campanha. O lo-fi sintetizado com guizos foi reprovado ("está sem música de Natal").
  Gere no Magnific (`audio_music_generate`, `elevenlabs-music-generation-v2`, `instrumental`, duração ≥ vídeo + 5 s),
  pedindo uma canção natalina de domínio público ("Jingle Bells", "We Wish You a Merry Christmas", "Noite Feliz")
  com sinos/celesta, **melodia já no 1º segundo**, sem intro lenta. Confira o nível dos primeiros segundos.
- Só se o Magnific falhar, sintetize sem licença: `python3 scripts/lofi.py trilha/lofi.wav 66`
  ou `python3 scripts/lofi.py trilha/lofi_natal.wav 20 --natal` (duração ≥ a do vídeo).
- Gerar: `scripts/sons_magnific.py --saida trilha/ --pedido trilha "calm elegant spa ambient instrumental loop, soft piano and pads, 80 bpm, no vocals" 22 loop`.
- Achar: música da internet (Mixkit), **não gerar no Magnific**: `python3 .claude/skills/fluxo-rapido/scripts/buscar_trilha.py` `listar --tags relaxation,lifestyle` →
  `conferir <ids> --saida trilha/` e use o groove em `--musica-ini`.
  Conferir com o Whisper que não tem voz cantada e que a fala continua 100% clara.
**Música: lo-fi PRONTA, pesquisada na internet** (pedido da cliente: nada de gerar música, nada de Magnific):
- Instrumental, **sem voz cantada**, **lo-fi calma que combine com o vídeo** (lo-fi/chillhop suave, piano, pads; ~70–100 bpm).
- Buscar e baixar: `python3 .claude/skills/fluxo-rapido/scripts/buscar_musica.py --estilo lofi --saida trilha/`
  (Mixkit: licença livre para uso comercial em vídeo, sem crédito). Ele baixa as candidatas, descarta as com voz e
  diz onde a faixa "entra cheia" → `--musica trilha/<faixa>.mp3 --musica-ini <segundos>` no render.
  **Vídeo de Natal/fim de ano: música natalina** (`--estilo tag/christmas`). Aprovada: **Christmas Stars** (Mixkit #866)
  a partir de 8,1 s (a lo-fi Sweet September, #282, foi trocada a pedido da cliente). Alternativas: Sleepy Cat (#135),
  Serene View (#443). Pixabay/Chosic bloqueiam download automático; FMA só carrega por JavaScript.
- **-15 dB** com ducking leve (`--duck 3`), começando cheia no 1º quadro (`--musica-fade-in 0.05`, entrada na 1ª batida
- Conferir com o Whisper que a fala continua 100% clara com a música (transcrever o final).
- Trilha própria/licenciada da cliente: `--musica arquivo.mp3`.

**Efeitos sonoros nos destaques (SEMPRE, pedido da cliente).** Ficam em `assets/sons/` (sintetizados com
`scripts/gerar_sfx.py`, clima de spa, suaves) e entram casados com cada fase da animação:

| Momento | Som | Nível (abaixo da voz) |
|---|---|---|
| Linha de cima sobe | `sobe_1..3` (swoosh aéreo) | -15 dB |
| Letras grandes assentam | `impacto_1..3` ("tum" grave e macio) | -11 dB |
| Brilho do impacto | `brilho_1..3` (cintilado leve) | -21 dB |
| Saída | `sai_1..2` (swoosh reverso) | -20 dB |

As 3 variações se alternam. Ajuste geral: `--sfx-db 3` (mais baixo) / `-3` (mais alto); `--sem-sfx` desliga.
Para usar um pacote de SFX próprio, troque os `.mp3` em `assets/sons/` mantendo os nomes.

## 9. Transições: pacote da cliente (Vintage Film Leader)
- Origem: zip que a cliente mandou (link em `assets/transicoes/catalogo.json`). `python3 scripts/preparar_transicoes.py`
  baixa e gera as aprovadas em `assets/transicoes/<nome>.mp4` (1080×1920 / 30 fps, com o som original).
  **Os vídeos não vão para o Git**, só o catálogo.
- **Só transição de qualidade** (pedido da cliente): dos 77 arquivos, **38 aprovados**:
  - **luz** (16): light leak quente/colorido. `luz_04, 05, 06, 08, 09, 14, 19, 20, 23, 24, 25, 31, 33, 34, 50, 60`
  - **queimado** (13): queimado de filme branco, limpo. `queimado_02, 03, 12, 18, 30, 44, 54, 56, 57, 58, 64, 69, 70`
  - **numeros** (9): contagem do film leader, mais marcante. **Só se pedirem**.
  - Descartados: as 30 **manchas cinza escuras** (cara de "fumaça", que a cliente reprovou) e as de pico de brilho fraco.
- Aplicação: **modo Tela (screen)** por cima do vídeo (o preto some), **pico de brilho exatamente no corte**, empurrão
  de zoom de 3,5% só no corte. O som original da transição entra 9 dB abaixo da voz (`--transicao-db`;
  `--transicao-sem-som` desliga).
- **Onde:** entre dois B-rolls seguidos **e na saída do B-roll** para o próximo take de fala (o B-roll acompanha a
  frase até o fim e a transição esconde a troca). Não no começo do B-roll. Use **luz** (`--transicoes-arq luz,...`):
  o queimado "lava" o rosto de quem fala.
- Instantes: `--transicoes 3.18,7.42,17.54` (instantes dos cortes, do
  `decupado_relatorio.json`). `--transicoes-arq auto` (padrão) alterna luz → queimado sem repetir; ou
  `--transicoes-arq luz_20,queimado_54,luz` (nome ou categoria).
- **Nunca** usar as transições procedurais de "fumaça" (light leak + tinta sintetizados): a cliente reprovou.
  Se o pacote não estiver disponível, use corte seco ou um blur simples, nunca fumaça.

**B-roll:** `scripts/broll.py` **antes** do `legendar.py` (legenda e destaques ficam por cima), só no trecho em que a
fala cita o que a imagem mostra (ofurô, sala, massagem). **Entra na palavra citada e só sai depois que a frase termina**
(nunca acaba no meio da fala): **fica até o próximo take de fala começar** (corte do `decupado_relatorio.json`,
≤ ~1 s depois da frase). **Sem fade** de entrada/saída: o `broll.py` faz corte seco por padrão (`--fade` só se pedirem).
Dois B-rolls colados → transição do pacote nesse ponto (som da transição `--transicao-db 15`, para não encobrir fala).
**Cada item citado tem o seu B-roll** (massagem → massagem; escalda pés → escalda pés; frutas/suco → bandeja; ofurô
→ ofurô; "em dupla" → massagem em dupla). Material da captação 07/12: escalda pés = pasta "Cópia de Sem edição"
(final: IMG_8386, 8393, 8409 é o melhor); massagem em dupla = IMG_7593–7683 (melhor: 7683, 7614). Use o take que mostra exatamente o citado (frutas → bandeja de frutas, ofurô → ofurô). Pode usar câmera lenta para cobrir um take com problema.

## 10. Fluxo completo
Pastas: `K=.claude/skills/estilo-serenari`, `D=.claude/skills/decupagem-profissional/scripts`, `R=$K/scripts`. Trabalhe **fora do repositório**
(ex.: `~/projetos/serenari-<nome>/`).
1. `bash instalar.sh` (raiz do repo) e `python3 $R/preparar_transicoes.py`.
2. Baixar: `python3 $D/baixar_drive.py "<link>" --saida brutos/`.
3. **Cor:** `python3 .claude/skills/conversao-hdr/scripts/converter_hdr.py brutos/ --saida sdr/`. Daí em diante só `sdr/`.
4. Transcrever: `python3 $D/transcrever.py sdr/* --saida trabalho/`.
5. Mapa: `python3 $D/preparar_decupagem.py trabalho/*.json [--roteiro roteiro.txt] --saida trabalho/`.
6. Decidir os cortes (`trabalho/cortes.json`, manual da decupagem) e mostrar a tabela da decupagem para aprovação.
7. Renderizar **sem legenda e sem zoom**:
   `python3 $D/renderizar.py trabalho/cortes.json --frases trabalho/frases.json --saida final/decupado.mp4 --formato vertical --max-pausa 0.30 --respiro 0.12 --zoom 1`
8. Respiro final de ~1 s (§7) → `final/decupado_cauda.mp4`. B-roll se houver (`broll.py`).
9. Transcrever o decupado: `python3 $D/transcrever.py final/decupado_cauda.mp4 --saida trabalho/final/`. Ler inteiro.
10. Voz: `python3 $R/limpar_voz.py final/decupado_cauda.mp4 --saida audio/voz_df.wav`.
11. Destaques: `trabalho/destaques.json` (§5) com `correcoes` (§6).
12. Conferir frames:
    `python3 $R/legendar.py final/decupado_cauda.mp4 --transcricao trabalho/final/decupado_cauda.json --destaques trabalho/destaques.json --saida final/video_serenari.mp4 --so-frames 2.5,8,13`
    Compare com `exemplos/aprovado_*.jpg`: fonte, caixinha verde, destaque abaixo do rosto, acentos.
13. Render final:
    `python3 $R/legendar.py final/decupado_cauda.mp4 --transcricao ... --destaques ... --voz audio/voz_df.wav --musica trilha.mp3 --transicoes <cortes> --saida final/video_serenari.mp4`
14. Transcrever o final com `large-v3-turbo`, rodar o checklist e entregar `video_serenari.mp4` + `.srt` + resumo da decupagem.

## 11. Checklist de entrega
- [ ] Cor: conversão padrão (`converter_hdr.py`: hable 100 nits, desat=0, sem LUT); trabalhou só com `sdr/`.
- [ ] Nenhuma fala repetida, falso começo, bastidor ou silêncio chato (transcrição do final lida inteira).
- [ ] Takes **sem zoom/punch-in**.
- [ ] Legenda de fala em Staatliches, caixinha verde #214122 deslizando, 1–3 palavras, sempre em y=1501.
- [ ] Toda fala tem legenda (nenhuma palavra engolida por destaque): o `legendar.py` tem que imprimir `legenda: todas as N palavras aparecem ✅`.
- [ ] Destaques: Creato ExtraBold em cima + Bebas Neue embaixo, sombra em camadas, abaixo do rosto, variando lado e
      tamanho, acentos visíveis, um a cada 3–5 s.
- [ ] Efeitos sonoros em todos os destaques.
- [ ] Transições só do pacote aprovado (luz/queimado), 3–4 por vídeo, nada de "fumaça".
- [ ] Grafia: Serenari Spa, ofurô, escalda pés, estresses.
- [ ] Só a voz da apresentadora (nenhum trecho da pessoa do roteiro; sem 🔈VOZ BAIXA no corte).
- [ ] Voz limpa; trilha lo-fi pronta (buscar_musica.py) sem voz a -15 dB com ducking; ~1 s de respiro no final com fade-out.
- [ ] Master -11 LUFS, pico ≤ -2 dBTP; transcrição do final 100% correta.
- [ ] B-roll vai até o quadro do corte (nenhum pedacinho de outro take); toda palavra com legenda ou destaque.
- [ ] Voz limpa; trilha instrumental sem voz a -9 dB com ducking; ~1 s de respiro no final com fade-out.
- [ ] Master -14 LUFS, pico ≤ -2 dBTP; transcrição do final 100% correta.

## 12. Histórico de preferências e correções da cliente
1. Fontes e animação **iguais à referência**; decupar sempre, sem fala repetida e sem silêncio, bem dinâmico.
2. Legenda de fala sempre na mesma posição da referência; só o destaque varia de lugar e tamanho.
3. "Não precisa ser literalmente aquela animação": proposta mais bonita, a cascata 3D com sombra em camadas. Aprovada:
   "tá bizarro de bonito".
4. **Takes normais, sem o zoom** (a 1ª versão parecia ampliada).
5. **Destaque sempre abaixo da pessoa.**
6. Legenda de fala com **a fonte do CapCut**: a cliente mandou a prévia do modelo, e por medição a fonte é a Staatliches
   (a fonte vem embutida no modelo de legenda do CapCut).
7. Transições sintetizadas tinham "fumaça meio estranha" → usar o **pacote dela, só as de qualidade**.
8. **Efeitos sonoros sempre** que tiver legenda destaque.
9. (Correção técnica) Acento do "VOCÊ" sumia embaixo da linha de cima → espaço abre quando há acento.
10. (Correção técnica) Legenda chegou a ter 4 palavras → limite rígido de 3.
11. Vídeo da premiação: "por que uma letra está em cima da outra?" → destaque com as duas linhas **separadas e alinhadas**
    (não sobrepostas). Também pediu: abertura sem cortes (plano contínuo), zoom para esconder fio no chão, tirar barulho
    de boca entre frases, e cortar a fala de valor em dinheiro (prêmio) quando pedirem.
13. Vídeo do ofurô (locução de áudio por baixo dos takes): transição "Combinar" (dissolve de 0,35 s) entre todos os
    takes + 3–4 do pacote nas viradas de assunto; take casado com o que a locução fala; retake da locução cortado;
    destaque na melhor composição de cada take (posição livre). (Correção técnica) palavra falada logo depois de
    um destaque sumia da legenda durante a saída dele → agora só as palavras do próprio destaque saem da legenda.
13. Vídeos de Natal/fim de ano (dez/2026): "tem travamento, mini silêncio, palavra cortada em cima, voz de fundo
    '1, 2, 3', legenda sem a fala depois do destaque, pergunta sem '?', B-roll acabando antes da fala, meio do vídeo sem
    continuidade (take de erro emendado)". → corte pela voz principal (`cortes_precisos.py`), regras do §3, legenda e
    B-roll do §4/§9.
14. Natal (2ª rodada): "a voz é da pessoa atrás lendo o roteiro, a da câmera está de boca fechada" → quando a frase
    aparece duas vezes no mesmo take, a 1ª é quem lê fora de quadro (mais alta, boca parada); use a da pessoa em
    quadro (confira nível + movimento de boca). Também: B-roll sem fade e até o próximo take, transição só entre
    B-rolls e na saída do B-roll, "estalo" de take picado (não dividir frase por pausa < 0,6 s), música lo-fi, final sem congelar.
13. Vídeo de fim de ano: (a) tinha trecho com a **voz da pessoa do roteiro** no lugar da dela → usar só a take dela (§3);
    (b) legenda de baixo pulava a palavra logo depois do destaque ("EM", "CADA") → corrigido no `legendar.py`;
    (c) "?" depois de "você" no destaque de pergunta; (d) **música lo-fi pesquisada na internet e baixada**, nunca
    gerada e nunca Magnific (§8).
12. (Correção técnica) Cor: o `legendar.py` agora usa matriz BT.709 explícita na ida e volta YUV↔RGB (antes desviava
    levemente a cor da conversão padrão).
13. Vídeo dos vouchers de Natal: "ela fala 'para a última hora' e na legendinha embaixo não aparece" (erro recorrente).
    Causa: a legenda de baixo descartava toda palavra falada durante a saída do destaque (~0,25 s), mesmo não sendo
    do destaque (12 palavras sumiram num vídeo de 36 s). Correção: só saem as palavras que o destaque mostra (pelo
    índice); a fala colada no destaque entra embaixo logo que ele some, começando por ela. Legenda e destaque
    continuam **nunca juntos** na tela. Conferência automática de cobertura no `legendar.py`.
14. Narração em off (áudio de WhatsApp) + B-roll da pasta de takes: escolher **um take por ideia da fala**, sem repetir
    tipo de cena; nada de bastidor (vestir roupão, sair do ofurô, enxugar, abrir lata), nada tremido; **destaque nunca
    no rosto** (nas cenas com pessoa use `pos` fixo embaixo: `pe-centro`/`baixo-*`; o `auto` não acha rosto de perfil ou
    de olhos fechados); **atendimento** = terapeuta concentrada na massagem (não cena na porta); **fechar com a melhor
    cena dela no ofurô**. Trilha lo-fi de banco livre (ex.: HoliznaCC0 "Fire Place", CC0) um pouco mais alta (-11 dB).
13. Vídeos 3 e 4: decupagem "profissional": nada de fala de fundo, take errado, fala repetida, silêncio travado; o
    take não pode acabar colado na última sílaba. B-roll de ofurô/massagem **em tela cheia** quando citar.
14. Correção dos vídeos 3 e 4: B-roll acabava antes do corte e aparecia um pedacinho do outro take ("travada") →
    B-roll vai até o quadro do corte. Legenda de fala sumia depois dos destaques ("POR ISSO", "ENQUANTO", "VOCÊ
    RELAXA") → corrigido no `legendar.py` + trava. Música estava baixa → -9 dB.

## 13. Medidas da referência (para conferência)
- Legenda: maiúscula 27 px em 720 (40 px em 1080), centro y=1001 em 720 (1501 em 1080); caixinha com folgas
  10/13/11 px em 720; verde mediano RGB (33, 65, 34).
- Destaque: linha de cima com maiúscula ≈ 49 px, linha de baixo ≈ 97 px (em 720), centralizadas, linhas quase coladas;
  Creato ExtraBold com espessura/altura 0,22 e largura/altura 7,0 em "Nossa sala", idênticas à fonte.
- Transições da referência: light leak laranja/amarelo + queimado branco + letras de film leader (mesmo estilo do pacote).

## 14. Arquivos desta skill
- `SKILL.md`: instruções curtas. `MANUAL.md`: este manual.
- `scripts/legendar.py`: legenda de fala + destaques + SFX + transições do pacote + mix final (com `--so-frames`).
- `scripts/preparar_transicoes.py`: baixa o pacote do Drive e prepara as 38 aprovadas. `assets/transicoes/catalogo.json`:
  as 77 analisadas (categoria, pico, aprovada/motivo).
- `scripts/gerar_sfx.py`: recria os SFX de `assets/sons/`.
- Copiados da skill estilo-rb: `decupagem-profissional/`, `scripts/limpar_voz.py`, `broll.py`, `sons_magnific.py`, `montar.py`,
- Copiados da skill estilo-rb: `decupagem-profissional/`, `scripts/limpar_voz.py`, `broll.py`, `montar.py`,
  `montagem_musical.py`, `pele_suave.py` (+ `igualar_tom.py`, de que ele depende) e `lightleak.py` (reserva; o padrão é o pacote).
- `fontes/`: Staatliches, Bebas Neue (OFL) e Creato Display ExtraBold (informada como OFL pelo site de download; confirmar
  com a Lafontype para uso comercial).
- `exemplos/`: `destaques_referencia.json` e quadros do visual aprovado (`aprovado_*.jpg`).

## Revisão dez/2026 (vídeos 1–3, campanha de Natal) — não repetir
- **Música desde o 1º quadro, do começo da canção:** passe `--musica-ini` com o ataque real da trilha (meça o
  envelope; a trilha "Noite Feliz" só começa em 0,82 s) e confira que o 1º quadro do vídeo final já tem música.
- **Poucas transições:** "luz" só na saída de um bloco de B-roll para a fala, no máximo ~1 a cada 10 s, com
  `--transicao-db 24` (som discreto). Entre B-rolls seguidos: corte seco. A cliente achou "muita transição com som".
- **Take que acaba logo depois da última palavra** (< 0,75 s): não congele; corte e acrescente ~1 s de B-roll
  do tema (ex.: massagem em dupla) para ter respiro no final.
- **Take com foco que some no meio da frase:** use o take com a frase inteira e cubra só a parte desfocada com
  B-roll; não emende começo cortado de outro take (vídeo 2: 7892 inteiro + voucher 7519 por cima).
- **Take gravado com a voz baixa** (≈10 dB abaixo dos outros; abertura do vídeo 1): iguale o nível e aplique EQ
  (-3 dB em 300 Hz, +3 dB em 3,5 kHz) só nesse trecho do `audio/voz_df.wav` antes do finalizar.
15. (dez/2026) B-roll em narração: **cada take entra já em ação e sai no tempo certo** — começar no frame em que o
    movimento já está acontecendo (fechando o portão, andando, sendo recebida), cortar antes de a pessoa sair do quadro
    e nunca mostrar alguém parado "esperando o take começar". Quando a fala cita uma ação da personagem ("trabalha"),
    mostrar **ela** fazendo, não outra pessoa. Abertura sempre com take chamativo dela. Conferir os quadros de início e
    fim de cada cena antes de entregar.
