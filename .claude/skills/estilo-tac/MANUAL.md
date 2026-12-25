# Manual de Edição: Reels TAC Saúde e Seguros

Este é o estilo de vídeo da TAC Corretora (TAC Saúde e Seguros, plano de saúde): o corretor fala para a câmera, com
motions explicativos roxo e branco, imagens de apoio e a assinatura TAC no final.

O estilo foi medido no vídeo de referência do cliente e ajustado com o feedback dele em 2 vídeos aprovados:
- "História do Tiago" (institucional).
- "Natal: cuide da saúde dos seus pais e avós".

**Regras marcadas com ⚠️ vieram de correções do cliente. Nunca quebrar.** O cliente é exigente com detalhe.

---

## 0. Fluxo completo (ordem obrigatória)

```bash
SK=.claude/skills/estilo-tac          # caminhos relativos à raiz do repositório
P=~/projetos/<nome>                   # pasta de trabalho, FORA do Git

# 1. COR: conversão padrão (obrigatória, antes de tudo)
python3 .claude/skills/conversao-hdr/scripts/converter_hdr.py $P/brutos/ --saida $P/sdr/

# 2. Decupagem (a partir de sdr/)
python3 .claude/skills/decupagem-profissional/scripts/transcrever.py $P/sdr/ --saida $P/trabalho/
#    ... escolha a melhor take de cada frase -> trabalho/cortes.json (ver exemplos/cortes_natal.json)
python3 .claude/skills/decupagem-profissional/scripts/renderizar.py $P/trabalho/cortes.json --frases $P/trabalho/frases.json \
    --saida $P/final/base.mp4 --formato vertical --zoom 1.08 --max-pausa 0.25 --respiro 0.10

# 3. Palavras na base decupada + janelas dos overlays
python3 $SK/scripts/mapear_palavras.py $P/final/base_relatorio.json --trabalho $P/trabalho/ --video $P/final/base.mp4 \
    --saida $P/final/palavras.json --corrigir "Taki=TAC" --janela B1 "presentes" "saúde?" --janela M1 "faixa" "proposta."

# 4. Motions, B-roll, música, SFX e assinatura (Remotion)
bash $SK/scripts/preparar_remotion.sh $P/edit
cp $P/final/base.mp4 $P/edit/public/base.mp4      # + B-roll em public/broll/ + trilha em public/sfx/
#    edite $P/edit/src/Edit.tsx (BASE_END = frames da base, janelas, textos dos cards)
(cd $P/edit && npx remotion render src/index.ts Edit out/edit.mp4)

# 5. Legenda (por último), primeiro só os quadros de conferência
python3 $SK/scripts/legendar.py $P/edit/out/edit.mp4 --palavras $P/final/palavras.json \
    --saida $P/final/TAC_<tema>.mp4 --sem-legenda <ini-fim dos motions>,<início do CTA>-99 --so-frames 1.5,5,13
python3 $SK/scripts/legendar.py ...  (mesmo comando, sem --so-frames)
```

As dependências vêm do `instalar.sh` da raiz: ffmpeg, faster-whisper, numpy e pillow. Para `focus_point.py` e `grade_match.py`, instale também `pip install opencv-python-headless`. O Remotion precisa de Node.
O `preparar_remotion.sh` roda `npm install`, e a config usa o Chromium em `/opt/pw-browsers/chromium_headless_shell`
(ou a variável `REMOTION_CHROME`).

---

## 1. Cor ⚠️ (obrigatório em todo vídeo)

- O iPhone grava em **HDR**: HLG em BT.2020, às vezes Dolby Vision 8.4 sobre base HLG.
- **Use sempre a conversão padrão aprovada, a skill `conversao-hdr`:**
  `python3 .claude/skills/conversao-hdr/scripts/converter_hdr.py brutos/ --saida sdr/`
  - O que ela faz: luz linear a 100 nits, depois primárias BT.709, depois tone mapping **hable com `desat=0`**, depois Rec.709.
  - **Sem LUT, sem curva, sem saturação extra, sem filtro por cima.**
- **Converta ANTES de transcrever e decupar.** Daí em diante, use só os arquivos de `sdr/`.
- O `renderizar.py` da decupagem não mexe na cor. Não use nenhum outro tone-map ou look.
- Medido no vídeo de Natal (v4, aprovado):
  - Pele natural, sem laranja.
  - Roxo da camisa fiel.
  - Parede branca sem amarelar.
  - Realces até ~0,93, com só 0,2% de pixels no máximo.
- Se o cliente pedir o rapaz mais escuro, mexa **só na exposição**, sem tocar em cor ou saturação. Pergunte antes: o padrão é a conversão pura.
  - Histórico: antes da skill, o cliente pediu duas vezes para diminuir o brilho do rapaz.
- **Proibido:**
  - mobius, reinhard ou clip: amarelado ou estourado.
  - `desat` > 0: cor lavada.
  - O fluxo antigo "curva HLG + curves + saturação 1,25": substituído pela conversão padrão.
- **Imagens de apoio (stock):** já são SDR, não converter. Se destoarem da fala, `scripts/grade_match.py --strength 0.35` com a fala como referência. É só para combinar, nunca para mudar o look da fala.

## 2. Formato e qualidade ⚠️

- Vertical **1080×1920, 30 fps**, saída marcada como BT.709.

| Etapa | Configuração |
|---|---|
| `converter_hdr.py` | CRF 16 |
| Base decupada (`renderizar.py`) | x264 `slow`, CRF 14 |
| Remotion | JPEG 100, `setCrf(14)` |
| Legenda (saída final) | x264 `slow`, CRF 15, tags BT.709 |
| Imagens de apoio | CRF 14 |

## 2.1 Enquadramento e fundo ⚠️ (regra fixa, todo vídeo)

Aprovado pela cliente (Carol), dez/2026. Vale para **todo** vídeo da TAC.

- **Sempre reto.** Take torto é endireitado com `rot` (por take), mas **só o necessário**: rotação grande obriga zoom e deixa a imagem embaçada e o fundo distorcido. Acima de ~2,5° prefira outro take reto.
- **Zoom nunca para esconder bagunça.** Zoom forte deixa o enquadramento desproporcional (teto demais em cima da cabeça, imagem mole). Zoom só leve (≤ 1,15) e com a cabeça no terço de cima.
- **Nunca mostrar pessoa atrás/na frente nem bagunça** (sacola, árvore de Natal, enfeite, monitor, gente trabalhando). Se o take tem isso, **troque o take**. Se não houver outro take da frase, avise antes de entregar.
- Confira em quadros do vídeo final cada take: reto, proporcional, nítido e com fundo limpo.

## 3. Decupagem (`decupagem-profissional/`)

- O material bruto tem muito take errado e fala errada. Use só a **melhor take** de cada frase: completa e sem tropeço, mesmo que não seja a última.
- **Sai sempre:**
  - Falso começo e repetição.
  - Contagem ("um, dois, três").
  - Conversa de bastidor ("Ô Carol…", "vamos só essa parte").
  - "ééé", tosse e respiração alta.
- **Nunca** tire fala importante nem deixe frase pela metade.
- ⚠️ **Ritmo dinâmico, sem silêncio chato:** `--max-pausa 0.25 --respiro 0.10 --zoom 1.08` (zoom alternado entre cortes).
- ⚠️ **A transcrição pula trechos.** Onde há voz alta sem texto transcrito, retranscreva só aquele pedaço: janela curta, `condition_on_previous_text=False`, sem VAD.
  - Exemplo: um take tinha 5 tentativas de "Em 2001…" e só a última estava inteira.
- ⚠️ **Leitura fora do microfone / voz baixa de fundo:** voz em ~-30 dB (a fala dele fica em ~-8 a -12 dB) é alguém lendo o roteiro antes de ele repetir. Sai sempre, inteira: só fica a fala da pessoa principal.
  - Nos vídeos de tráfego isso acontece em **quase toda frase** (leitura → ele repete). O Whisper costuma transcrever a leitura de fundo e PULAR a fala dele: não confie no `resumo.md`.
  - Faça assim: volume a cada 50 ms (máximo numa janela de ±0,15 s): > -17 dB = fala dele, -37 a -17 dB = fundo. Retranscreva cada trecho de fala dele sozinho (sem VAD, `condition_on_previous_text=False`).
  - Corte com `"exato": true` no ponto em que o volume sobe/desce (resolução de 10 ms): entrada ~20 ms antes do ataque, saída ~30 ms depois do decaimento, sem pegar o começo da leitura de fundo nem resto de fala antiga, e sem cortar o fim da palavra dele.
  - Confira transcrevendo o decupado: tem que sair só o roteiro, sem nenhum trecho de -36 a -20 dB sobrando.
- Quando ele erra e comenta ("Venha conhecer a TAC, não, faltou alguma coisa"), a frase inteira sai e entra a take seguinte certa.
- **Início de palavra com plosiva ou "co-"** pode vir antes do tempo da transcrição. Olhe o volume a cada 20 ms antes de cortar.
  - Caso real: "cobertura" virou "abertura".
  - Se o fim de uma palavra for fraco ("s" final), use `"fim_exato": true` no clipe.
- **Arquivo longo:** o Whisper deriva no tempo. Remapeie as palavras pelos segmentos ou transcreva em janelas.
- **Conferência final obrigatória:** transcreva o vídeo pronto e leia tudo, procurando duplicata ou palavra cortada.
- ⚠️ **O Whisper esconde corte e silêncio:** ele "completa" palavra com final cortado ("ajud" vira "ajuda") e espalha palavras sobre o silêncio. Confira **pelo áudio**: em cada corte, o fim da palavra (S, A, E, O) tem que decair até o silêncio antes do corte; e nenhum silêncio > 0,4 s no meio da fala.
- **Voz de outra pessoa ao fundo** (a Carol falando durante o take) também sai: troque o trecho/take.
- Motion de CTA entra colado no fim da fala: ele não pode ficar parado em silêncio antes da tela.

## 4. Legenda da fala (`scripts/legendar.py`, modelo CapCut)

| Item | Valor |
|---|---|
| Fonte | **Staatliches** (`fontes/Staatliches-Regular.ttf`), CAIXA ALTA, branca |
| Altura da maiúscula | 40 px (em 1080 de largura) |
| Espaçamento entre letras | 6% do tamanho da fonte |
| Engrossar | 0,8% do tamanho da fonte |
| Posição | centralizada, centro da linha em y≈1501 (**78% da altura**), fixa |
| Contorno | escuro e fino (dilatação de 2,4 px, desfoque de 1,35 px) |
| Sombra | suave, 60%, desfoque de 6 px, deslocada (3, 3,75) |
| Caixinha | **roxo TAC `#502382`** atrás da palavra falada, raio de 9 px, folga de 15 px nas laterais, 19,5 px em cima e 16,5 px embaixo |
| Animação | a caixinha **desliza** para a próxima palavra em **0,10 s** (ease-out), mudando de largura |
| Bloco | 1 a 3 palavras, no máximo 16 caracteres |
| Quebra de bloco | na pontuação ou numa pausa > 0,40 s |
| Final do bloco | nunca termina em conectivo solto (E, O, DE, QUE…) |
| Saída do bloco | fica até 0,45 s depois da última palavra, ou até o próximo bloco |

- ⚠️ **Pontuação de pergunta:** mantenha o **"?"** (e o "!") no fim da palavra, por exemplo "PARA SUA FAMÍLIA?".
  - Confira **toda pergunta** pela entonação e pelo conteúdo, mesmo que o Whisper não tenha posto o "?".
  - O cliente reclamou de um "?" faltando em "para sua família ou para sua empresa?".
- Outra pontuação some: vírgula, ponto, reticências.
- **Some durante os motions e na assinatura TAC:** `--sem-legenda ini-fim,...`. Na hora em que o card do CTA entra, a legenda some até o fim (`<ini_CTA>-99`).
- **Fala do fim do motion não some:** o que é dito nos últimos 0,5 s do motion (ou ainda está sendo dito quando ele sai) entra na legenda **assim que o motion some**, começando por essa palavra. A legenda nunca aparece junto com o motion (o script imprime `legenda: nunca junto com motion ✅`); se avisar `legendas rápidas`, a fala entre dois motions está espremida: afaste um dos motions. (Mesmo erro corrigido na Serenari: "para a última hora" sumia da legenda.)
- Aparece **por cima das imagens de apoio**, como na referência.

## 5. Grafia e regras do cliente ⚠️

- A marca é sempre **TAC**, em maiúsculas. O Whisper erra: "Taki", "Tac", "o ataque" → "a TAC". Corrija com `--corrigir`.
- Nome completo: **TAC Saúde e Seguros**.
- "Link na bio": o Whisper escreve "Bill." → corrija para "bio.".
- Nomes próprios: confirme com o cliente ("Tiago" ou "Thiago"?).
- Logos de operadoras (Bradesco, Amil…): **só com autorização.** Sem ela, use o nome em texto.
- Não prometa preço nem cobertura que não foi falada. O texto dos cards resume **o que ele disse**.

## 6. Motions (Remotion, `remotion/src/`)

- ⚠️ **Poucos, mas bons: no máximo 2 por vídeo, contando o CTA** (pedido do cliente: "não exagere nos motions"). Só nos momentos de explicação: número, lista, trajetória, missão e CTA.
- **Fundo (`Backdrop`):**
  - Creme `#F9F7F5` com grid roxo bem fino que se mexe devagar.
  - Manchas roxas desfocadas que "respiram" e vinheta leve.
- **Cartão (`Card`):** branco translúcido (72%), largura de 940 px, cantos de 56 px, sombra roxa suave `0 50px 120px rgba(80,35,130,.16)`.
- **Fontes**, medidas na referência por comparação de pixels (`fontes/`):
  - Títulos: **Bebas Neue** (IoU 0,915), 160–170 px.
  - Linha pequena (kicker) e itens: **Inter 600/700** (IoU 0,79). Itens com 46 px.
  - Itens com mais de 22 letras usam 40 px, sempre em uma linha só.
- **Cores (`tokens.ts`):**

| Uso | Cor |
|---|---|
| Base | roxo `#502382` |
| Claro | `#8A5CC9` |
| Lilás | `#EEE6F7` |
| Lilás suave | `#F6F1FB` |
| Texto | `#24123A` |

- **Entrada:**
  - Flash de luz branco-lilás (`LightFlash`).
  - O cartão sobe com mola e desfoque.
  - O título é revelado palavra por palavra por máscara (`MaskTitle`), com sublinhado desenhado.
- **Saída:** leve zoom com desfoque e fade (8 frames).
- **Tudo sincronizado com a palavra falada, 2 frames antes:** item do checklist, número contando, selo, nó da linha do tempo, pílula.
- **Modelos prontos:**

| Modelo | Arquivo | Uso | Exemplo |
|---|---|---|---|
| `BigNumber` | `Scenes2.tsx` | número que conta + faixa roxa | "COMEÇOU AOS 18 ANOS" |
| `TimelineCard` | `Scenes2.tsx` | linha do tempo com nós e selo | 2001 → 2010 → 2025 + "CORRETOR" |
| `MissionCard` / `CompareCard` | `Scenes2.tsx` / `Scenes.tsx` | ícone desenhado no traço + checklist | "AJUDAR A DECIDIR" |
| `StatScene` | `Scenes.tsx` | estatística | "50% DE DESCONTO" |
| `AnalyzeCard` | `Scenes3.tsx` | checklist de até 5 itens, sem ícone | "O QUE ANALISAR" |
| `CTACard` | `Scenes3.tsx` | "FALE COM A TAC" + balão + pílula (`pill`, padrão "LINK NA BIO"; anúncio com botão: `pill="CLIQUE NO BOTÃO" arrow="down"`, `kicker` livre) | corta direto para a assinatura, **sem animação de saída** |
| `BRollWindow` | `Scenes3.tsx` | imagem de apoio em janela | §7 |

- Exemplos completos: `remotion/src/Edit.tsx` (Natal, que é o template) e `exemplos/Edit_tiago.tsx` (institucional).

## 7. Imagens de apoio / B-roll ⚠️

- Use em alguns momentos (2 a 4 por vídeo), nunca no vídeo todo. Pode passar direto de um B-roll para o card do CTA (sem presenter no meio), e de um card para o CTA.
- Têm que mostrar **exatamente o que está sendo falado**.
  - **Fonte do B-roll: material enviado pelo cliente ou por você** (arquivo, pasta ou link do Drive). A busca/download no
    Magnific foi removida (não funcionava). Peça os clipes junto com o bruto: "manda também imagens de X e Y".
    Quando o cliente pedir um tema que ele não mandou (ex.: "tela dividida com transportadora"), pode usar banco
    gratuito (Pexels/Pixabay), escolhendo pelo que aparece na imagem.
  - **Fonte do B-roll: material do cliente OU bancos gratuitos com uso comercial. Nunca o Magnific** (removido a pedido do cliente).
    1. Leia a transcrição inteira e marque só os momentos em que a imagem ajuda a entender a fala/ação. Apresentador fica no gancho e nas falas fortes.
    2. Busque em inglês por ação + ambiente + enquadramento: `scripts/broll_stock.py busca <pasta> "<termo Coverr>" "<tags-mixkit>"` e olhe `contato.jpg`.
    3. Bancos: Mixkit (**só Stock Video Free License**; "Restricted" não), Coverr (clipes gratuitos do próprio banco), Pexels/Pixabay só com chave de API (aqui não há; se bloquear, passe ao próximo).
       `broll_stock.py licenca <pasta> N` confere a licença na página; `broll_stock.py baixar <pasta> N BROLL/<nome>.mp4` baixa o 1080p oficial.
    4. Um take por momento, natural, sem marca-d'água, ≥1080p; horizontal só se o recorte 9:16 preservar a ação (senão `BRollWindow`). Sem repetir take, sem imagem genérica de enchimento. Em depoimento, nada que pareça registro real da pessoa. Sem take que encaixe → deixa a fala na câmera.
    5. Guarde os MP4 em `BROLL/` do projeto e entregue a tabela: entrada | saída | frase | arquivo | link | licença.
  - Prepare cada um com `scripts/broll_preparar.py <arquivo|pasta|link> <segundos> public/broll/b1.mp4 [--in 1.0] [--lut grade.cube]`:
    vídeo é cortado no tempo certo (1920 px, sem áudio, 30 fps); foto vira vídeo com zoom lento. Pasta: `--escolher N`.
  - Escolha pelo que **aparece na imagem**, não pelo nome do arquivo.
- Exemplos aprovados:

| Fala | Imagem |
|---|---|
| "cabeamento" | técnico mexendo em cabos no rack |
| "transporte escolar" | crianças embarcando |
| "crianças, pais, escolas" | mãe levando a filha à escola |
| "indecisão" | casal pensativo |
| Natal com "pais e avós" | abraço de família com gorro de Natal |
| "conversar sobre o plano" | filha e pai idoso no notebook |

- Prefira vídeo vertical. Faça um leve zoom de 1,14 para 1,0 e enquadre no rosto (`scripts/focus_point.py`, valores `fx`/`fy`).
- ⚠️ **Entrada e saída sem travada** (correção do cliente, duas vezes):
  - **Entrar num corte** é bom: a imagem esconde o jump cut.
  - **Sair NUNCA em cima de um corte nem de uma troca de cena.** A saída fica DENTRO de uma take, depois que a frase terminou, numa fronteira entre palavras.
    - Folga mínima: **≥ 0,5 s depois do último corte** e **≥ 0,9 s antes do próximo**.
    - Quando a fala volta, ele está no meio da take, sem pulo.
  - Nunca deixe ~1 s da take anterior antes de um jump cut. Se a take seguinte for curta demais, a imagem atravessa o corte e sai na take depois.
  - Vale também para a saída dos motions. O CTA final é a exceção: corta direto para a assinatura.
  - `scripts/mapear_palavras.py --janela` calcula isso sozinho.
- **Imagem em janela (`BRollWindow`):** quando o recorte vertical cortaria as pessoas (duas pessoas afastadas no quadro 16:9):
  - Use o clipe inteiro num cartão arredondado de 1000×562, raio de 40 px e borda branca.
  - Ele fica sobre o próprio clipe desfocado (40 px, brilho 0,75).
  - Entra em mola, com whoosh e pop.
- Confira se o clipe cobre a duração depois do encaixe. Se não cobrir, baixe de novo, mais longo.

## 8. Som ⚠️

- **Todo motion tem efeito sonoro na entrada** (`assets/sons/`).

| Momento | Efeito | Volume | Quando |
|---|---|---|---|
| Entrada do motion | `whoosh_spark.mp3` | 0,55 | 5 frames antes |
| Cada item ou nó que aparece | `pop.mp3` | 0,42 | 3 frames antes |
| Número, selo ou faixa | `ding.mp3` 0,25–0,28 + `click.mp3` 0,6 | — | — |
| Saída do motion | `swoosh_quick.mp3` | 0,32 | 9 frames antes do fim |
| Entrada do B-roll em tela cheia | `swoosh_quick.mp3` | 0,22–0,25 | 2 frames antes |
| Entrada do B-roll em janela | `whoosh_ui.mp3` 0,45 + `pop.mp3` 0,3 | — | — |
| Entrada da assinatura | `whoosh_ui.mp3` | 0,4 | 6–9 frames antes |

  - Silêncio no começo de cada arquivo, já compensado nos tempos acima: whoosh_spark 0,15 s, whoosh_ui 0,28 s, pop 0,11 s.
- ⚠️ **Música:** sempre, com **volume 0,12** no Remotion (~-18 dB sob a voz).
  - O cliente pediu a música mais alta que os 0,085 do primeiro vídeo.
  - Fade de entrada de 15 frames. Some em fade na assinatura.
- **Estilo da música:**
  - **Sempre corporativa.**
  - História ou institucional: corporativa inspiradora (ex.: "Deep Roots", id 5990).
  - Promoção ou Black Friday: corporativa mais animada (ex.: "Connected Minds", id 3172).
  - Tema específico: liberdade para escolher. Natal: "Heartfelt Holidays" (id 3093).
  - A API do Magnific passou a recusar a chave (401, dez/2026). Use trilha corporativa do **Mixkit** (Stock Music Free License, uso comercial):
    lista em `https://mixkit.co/free-stock-music/tag/corporate/` (JSON-LD da página traz nome, licença e MP3 `assets.mixkit.co/music/<id>/<id>.mp3`).
    Aprovada nos anúncios de tráfego: "Motivating Mornings" (id 33), a partir de 11,9 s (parte cheia).
  - Baixe pronta da internet: `python3 .claude/skills/fluxo-rapido/scripts/buscar_musica.py --estilo corporate --saida public/sfx/` e copie a escolhida para `public/sfx/musica.mp3` (nunca gerar, nunca Magnific).
  - A trilha não fica no Git.
- Loudness final: cerca de -14 LUFS.

## 9. Transições e final

- Sem transições de efeito entre cortes: o ritmo vem dos cortes secos com zoom alternado. Os B-rolls e motions escondem os jump cuts.
- ⚠️ **Sempre fechar com a assinatura TAC** (logo roxo sobre fundo lilás, **2,7 s = 81 frames**) com o som dela.
  - Gerada por `scripts/gerar_assinatura.py`, a partir de `assets/assinatura_tac.png` (quadro do vídeo de referência).
  - Entra com flash lilás de 0,3 s e assentamento de zoom.
  - Som: `assets/sons/assinatura_tac.mp3`.
- No Edit.tsx, a assinatura entra em `BASE_END - 1`, logo depois do CTA. A legenda já sumiu no CTA.
- Não há respiro de fala depois do CTA: "Fale com a TAC no link da bio." termina e corta para a assinatura.

## 10. API Magnific (legado: `audio_search.py`, `sons_magnific.py`; respondeu 401 em dez/2026; nunca para B-roll)

| Busca | Parâmetro | Observação |
|---|---|---|
| Efeitos sonoros e música | **`q=`** | `term=` é ignorado e devolve sempre os mesmos resultados |

- `/download` devolve `download_url`. Baixe só o que vai para o vídeo final.
- A autenticação é feita pelo proxy do ambiente. Não precisa de chave.
- **Voz de IA (TTS, só quando pedida):** escreva **"Taque"** no texto para a voz falar TAC como palavra (com "TAC" ela
  soletra T-A-C). Voz usada no teste: "Tiago Macedo" (locutor brasileiro).
- Para pastas do Drive, use `gdown.download_folder(url, output)`. A opção `remaining_ok` não existe mais.

## 11. Checklist de entrega

- [ ] Cor convertida com `conversao-hdr` (hable a 100 nits, desat=0, sem LUT) antes da decupagem.
- [ ] Decupagem conferida pela transcrição do vídeo final: sem take errado, repetição ou leitura fora do microfone, e sem palavra cortada.
- [ ] Enquadramento: reto, sem zoom desproporcional, sem pessoa/bagunça no fundo (seção 2.1).
- [ ] Cortes conferidos pelo áudio (fim de palavra inteiro, sem silêncio > 0,4 s, sem voz de fundo).
- [ ] Toda pergunta com "?" na legenda. "TAC" escrito certo.
- [ ] Legenda some nos motions e na assinatura.
- [ ] B-roll mostra o que é falado. Entrada no corte, saída dentro da take, longe de corte.
- [ ] No máximo 2 motions (contando o CTA), todos com efeito sonoro. Música corporativa em 0,12.
- [ ] Só a fala dele: nenhuma leitura de fundo, nenhum mini silêncio ou resto de fala de outra take nos cortes.
- [ ] Volume final -14 LUFS (se o `conferir` acusar, normalize só o áudio com loudnorm em 2 passagens, `-c:v copy`).
- [ ] Assinatura TAC no final.
- [ ] Qualidade: CRF 14/15, `slow`, BT.709.
- [ ] Quadros de conferência olhados (`--so-frames` e stills do Remotion) antes do render final.
- [ ] Nada de vídeo, áudio de projeto ou render dentro do repositório.
