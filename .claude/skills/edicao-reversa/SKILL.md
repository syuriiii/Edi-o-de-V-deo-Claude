---
name: edicao-reversa
description: Edição reversa — refaz um vídeo JÁ EDITADO (exportado do CapCut, sem acesso ao projeto) a partir dos brutos, mantendo exatamente legendas, fontes, artes, cartões, transições, música e cor do editado, e aplicando só as alterações pedidas (espelhar a pessoa, trocar imagem/b-roll, cortar repetição, trocar take). Use quando disserem "edição reversa", "perdi o projeto do CapCut", "refaz igual com os brutos", "só espelhar o vídeo", "trocar uma imagem do vídeo pronto".
---

# Edição reversa (vídeo editado + brutos → mesma edição com alterações)

> **REGRA DA CLIENTE (aprovada): RECONSTRUIR, nunca compor em cima do editado.** O editado serve só de
> referência (tempos, qual bruto/quadro, zoom, textos). O quadro final é feito **só** com: brutos espelhados +
> textos novos (fontes, animação) + transições do pacote de papel da cliente + artes limpas (ilustração dos cartões,
> conteúdo dos b-rolls). Nada de pixel do editado por cima (gera borrão, papel bugado, foto por cima da transição).
> Script: **`rebuild.py`** (substitui o `final.py`).

Ideia: o vídeo editado é o **mestre** (tempo, áudio, legendas, artes). Para cada quadro, achamos o bruto
e o quadro exato que o originou, alinhamos (zoom/posição) e casamos a cor. A diferença entre o editado e
esse "quadro limpo" são as camadas gráficas (legendas, destaques, cartões, papel rasgado, fotos). Com isso dá
para trocar a camada de vídeo (por exemplo, espelhada) e recolocar as artes **pixel a pixel**, sem refazer fonte
nem animação.

Trabalhe em `~/projetos/<nome>/` (variável `PROJ`), nunca no repositório. Pastas: `editado/editado.mp4`, `brutos/*.MOV`.

## Passo a passo (scripts em `scripts/`)
1. `bash instalar.sh`; `pip install opencv-python-headless demucs`.
2. Áudio dos brutos em `rawwav/` (16 kHz mono) e `editado.wav`. **`match.py`** casa cada janela de 1 s do editado com
   o bruto e o deslocamento (correlação de áudio); **`segs.py`** agrupa os cortes em `segs.json` (arquivo, `d`=offset).
   A velocidade deve ser 1 (spread 0); quase sempre é.
3. **`conv_trim.py`**: converte (receita da skill `conversao-hdr`) **só os pedaços usados** de cada bruto, em
   1440×2560 (folga para os zooms), para `trim/`. Bem mais rápido que converter tudo.
4. **`analyze2.py a2.json`**: transformação por corte (ECC em cima de ORB). No CapCut aparecem dois enquadramentos
   típicos: `0.750,0,0` (quadro inteiro) e `1.015,-191,-235` (zoom ~1,35×).
5. **`colorfit2.py`**: ajusta a cor do bruto convertido à do editado (polinômio + LUT 65³ → `lut65.npy`).
   Erro mediano esperado: ~2,5/255. É o que garante "a cor igual ao editado".
6. **`plan.py a b planN.json`** (rode 3 em paralelo): para cada quadro do editado, qual bruto, qual quadro (k) e qual
   transformação; com 2 candidatos é uma fusão (dissolve).
7. **`final.py`** (modelo: Lídia, vídeo 2): monta a timeline final, compõe e codifica. Composição:
   `out = B' + g·((E − C) + m·(C − B'))`, em que E = editado, C = quadro limpo, B' = quadro limpo espelhado,
   m = máscara das artes, g = região perto das artes. Fora das artes sai **só** B' (sem resíduo).
   - **Textos são RECRIADOS com as fontes, nunca copiados do editado** (copiar deixa borrão/halo, a cliente reprovou).
     Fluxo: `ocr_run.py` (RapidOCR a cada 6 quadros, faixa das legendas) → lista de eventos conferida com a
     transcrição do Whisper (acentos e pontuação) e com uma folha de contato → `txt/events.json` (início/fim no quadro
     exato pelo pico de mudança na faixa) → no render o texto original é **apagado** (máscara = texto redesenhado
     dilatado; lá dentro sai só o quadro limpo espelhado `B'`) e o texto novo é desenhado por `txtlayer.py`.
     `hlfit.py`/`capfit.py` ajustam tamanho/posição/espaçamento contra o editado (IoU da máscara branca).
     Lídia: legenda Jost 56 / peso 380 / tracking 0,5 / centro y 1453 / entrelinha 54 (Futura-like);
     destaque = linha de cima Arimo 500 ~66 (y 1270) + linha de baixo **Playfair Display Italic 800** 125, tracking −8
     (y 1328), sombra dx2 dy4 blur8 0,85, entrada de 9 quadros (fade + blur + sobe), saída seca.
     Fontes: baixar via `fonts.googleapis.com/css2?family=...` (o GitHub pode estar bloqueado).
   - Papel e cartões sólidos: preencher buracos da máscara (fechamento 61×61 só em componentes grandes).
   - Máscara: diferença robusta (dilate/erode 3×3), agrupamento de componentes ≥500 px, e **rejeita manchas
     coloridas pequenas** (reflexo azul de óculos não é arte).
   - Fotos e b-rolls em janelinha: tire da posição original e cole na posição **espelhada** (acompanha o gesto da
     pessoa), com a mesma opacidade do fade (`alpha_sched`).
   - Cartões cheios e cartão final: copia o editado como está.
   - **Transições de papel rasgado** (senão "trava"/pisca entre cenas): antes do `final.py`, rode **`fixplan.py`**, que
     reconhece por ORB a cena que aparece pela abertura do papel (cortes vizinhos ±1,3 s) e grava `planfix.json`
     (lido junto com os `plan*.json`). Assim o papel fica igual ao original e a pessoa sai espelhada durante a transição.
     Quadros que continuam sem correspondência em trechos ≤45 quadros: só papel branco → `E` (papel normal);
     com pessoa → `hflip(E)`. Nunca deixe sair `E` sem espelhar com a pessoa aparecendo.
   - Trechos novos (take trocado): quadro limpo espelhado + legenda redesenhada com `caption.py`.
8. **`audio.py`**: Demucs (`htdemucs_ft`, `--two-stems vocals`) separa voz e música do editado. Fora das alterações
   usa a mixagem original; em fala nova, a voz é bruto → DeepFilterNet → FIR ajustado à voz do editado
   (`vfit2.py`), com nível casado e limitador. A música segue contínua (o pulo fica escondido num corte).
9. Mux: `ffmpeg -i video.mp4 -i final_audio.wav -c:v copy -c:a aac -b:a 256k -shortest`.

## Qualidade da imagem (cliente reclamou: "manchinhas" e imagem mole)
- **Nunca** aplicar a LUT 65³ por vizinho mais próximo (só 65 níveis por canal = degraus/manchas na pele e na parede).
  `planner2.plate()` agora usa `lut256.npy` (65³ expandida por interpolação trilinear, gerada sozinha na 1ª vez).
- Nitidez leve depois da cor (`SHARP`, unsharp σ=1): calibrar com `calib.py` (variância do Laplaciano no rosto,
  nosso/referência ≈ 1). Lídia: Vídeo 3 e Minha história 0,3; Vídeo 2 0,6.
- Codificação final: x264 `-crf 12 -preset slow`, partes juntadas com `-c:v copy` (nunca recodificar de novo).

## Reconstrução (`rebuild.py`)
- Base: `plate()` do bruto (PLAN de `plan0-2.json`), espelhado; dissolves = mistura de 2 brutos. Quadro sem plano →
  bruto vizinho extrapolado (`nearest_plate`).
- Transição de papel: pacote "Epic Paper Rip Overlay Pack" da cliente (zip no Drive, 4K 16:9, papel branco sobre
  **preto = transparente**). Recorte central 1215×2160 → 1080×1920, guardado em cinza (`papel_dl/npy/pNN.npy`).
  Alpha = clip((Y−30)/50). Corte seco para o papel no início da janela; a abertura do pacote (`t_open`) cai em
  `fim−12` quadros; por baixo entra a cena nova (bruto + b-roll); legenda só depois de 60 % aberto. SFX: já está na
  mixagem original nos mesmos tempos.
- Cartões: 1º quadro do cartão no editado = caderno vazio (fundo limpo); ilustração e sublinhado = diferença
  para o último quadro (`mkassets.py`). Animação nova: cartão entra (zoom 1,06→1 + fusão 8 q), sublinhado
  desenha, ilustração "pop", texto digitado (Jost em cima, Montserrat 900 colorido embaixo).
- B-roll em janelinha: conteúdo recortado do trecho opaco; entra com pop (ease-out-back), borda branca
  arredondada e sombra; sai com fade. Sempre **dentro da cena** (fica por baixo do papel).
- Troca entre cenas: **"combinar" suave** — todo corte seco e todo dissolve do editado vira um mix único de
  18 quadros (smoothstep), com as duas cenas andando (bruto estendido para frente/trás); cadeias de trocas rápidas
  viram um mix só (`_build_mix`). Nunca usar o peso estimado do editado (treme).
- Revisar o português das legendas contra a fala (Whisper) e a gramática: ex. "desvém das pistas" → "desvenda as
  pistas", "as estratégias também precisam", "reconhecerem", "essa proposta … ganha vida".
- Legendas: pop de 6 quadros (escala 0,86→1 + fade); destaques: fade + blur + sobe (9 quadros).
- **Destaque nunca pode cortar nas pontas** (cliente reprovou): o conjunto (as 2 linhas) é reduzido junto, na mesma
  proporção, até a linha mais larga caber em 900 px (margem ≥ 90 px de cada lado) — `HL_MAXW` no `rebuild_cards.py`.
  Conferir todo destaque longo antes de entregar. Correção pontual: `splice_windows.py` (re-renderiza só as janelas).

## Vídeo com cartões de fotos (sem papel) — modelo: Lídia, "Minha história" (`rebuild_cards.py`)
Edição = takes falando (narração contínua) + cartões brancos com fotos em polaroide (1 ou 2 fotos, retângulo
colorido atrás, cantoneiras, zoom lento ~0,88→1) + logo final. Fluxo:
1. `scan_cuts.py` (diferença de quadros + % de branco) → `cards.json` (janelas dos cartões; último = logo).
2. Brutos com fps misto (24 e 30): `RAWFPS=60 JOBS=4 conv_trim.py` (trims normalizados a 60 fps; k = quadro da
   timeline de 60). Depois `analyze2.py` (3 processos com listas de segmentos) → `a2.json`, `colorfit2.py`,
   `plan_run.py` (pula os cartões).
3. Cartões: `card_motion.py` (ECC por quadro contra o último quadro → `cardmo.json`); `card_plates.py` monta o
   cartão LIMPO na escala do último quadro, trocando cada pixel coberto por texto (caixas do OCR + faixa dos
   destaques) pelo mesmo ponto de outro quadro alinhado; sobra mínima → último quadro / inpaint.
4. Trocar foto do cliente: a polaroide é levemente girada → `photo_quad.fit_lines` (retas das bordas visíveis,
   ajuste robusto) e `warpPerspective` da foto nova (cover); respeitar a ordem (polaroide de baixo fica por cima:
   repor a moldura dela). Exemplo: `replace_photo_example.py`.
5. `rebuild_cards.py`: talk = bruto espelhado (transformação suavizada por trecho, preserva zoom animado);
   cartão = placa limpa com o zoom linear do original (sem espelhar); logo = copiado; TODA troca (take↔take,
   take↔cartão, →logo) = combinar 18 q (smoothstep), trocas próximas viram um mix só. Textos novos por cima:
   legenda Jost 55/peso 400/cy 1615 (pop 6 q); destaque Arimo500 66 (y_top) + PlayfairI800 128 (y_top+67),
   fade+blur+sobe 9 q. Áudio = o do editado (timeline igual). Conferir com `test_frames.py` (FR=...).

## Legenda no estilo CapCut "padrão" (fonte Futura-like)
- Fonte **Jost** (Google Fonts, variável). Calibrada: tamanho 51, peso ~420, tracking 3,2 px, topo y=1424 (1080×1920),
  sombra dx2 dy3 blur6 opacidade 0,9, branca, centralizada, troca seca (sem animação).
- Sempre conferir lado a lado com uma legenda do editado (`capcal` em `final.py`/`caption.py`).

## Cuidados
- Memória: nunca carregue o vídeo inteiro em int64; amostre os pixels (o container tem ~15 GB).
- Palavras repetidas: transcreva os brutos (`trraw.py`) e procure takes alternativos antes de cortar.
- Espelhar inverte o que está escrito na cena (camiseta, livros); avise a cliente. Legendas e artes ficam normais.

## Vídeo com cartões ilustrados + papel (modelo: Lídia, Vídeo 3) — `rebuild_illustrated.py` + Remotion
Edição = fala (narração contínua) + cartões ilustrados (desenho de giz de cera em cartão arredondado, círculo ou
polaroide; título em **Sniglet 800** colorido, às vezes com linha de cima em **Jost 400**) + papel rasgado do pacote
da cliente + destaques + logo final.
1. Janelas: `scan.json` (fração branca → papel; semelhança com o quadro do meio → cartões). Logo = início do trecho fixo.
2. **`card_illustrations.py`**: 1º quadro do cartão = fundo vazio (`plate_*.png`); ilustração = diferença para o último
   quadro, sem a faixa do título (y<1150; o "Maravilhado" precisa de y<1105) e sem borda de 24 px → `ill_*.npz` (cor + alfa)
   e a caixa da ilustração (`cards.json`).
3. **Motions no Remotion** (`scripts/remotion_cards/`, pedido da cliente): `npm i remotion@4 @remotion/cli@4
   @remotion/renderer@4 react@18 react-dom@18`; PNG com alfa das ilustrações + fundos + fontes em `public/`;
   `mkspec.py` gera `spec_base.json` (caixa da ilustração, posição de cada letra calculada com a mesma fonte no PIL,
   tipo de motion). Texto em **SVG** (`<text>` por letra na linha de base; com CSS a letra sai cortada).
   Render: `render_all.sh` com `--browser-executable=/opt/pw-browsers/chromium_headless_shell-*/chrome-headless-shell-linux64/chrome-headless-shell`.
   - Cartões originais: mesmo motion da referência (ilustração aparece com fade + leve zoom aos 4–16 q; título digitado
     2 q/letra, cada letra sobe 6 px; polaroide: faixa pêssego cresce da esquerda).
   - Cartões novos: variar (ilustração `pop`/`drop`/`spin`/`rise`/`jump`/`wipe`; título `bounce`/`words`/`slide`/`type`),
     flutuar de leve e brilhinhos na cor do título.
4. `rebuild_illustrated.py` lê os mp4 do Remotion (`card-<início>.mp4`; antes do início = cartão vazio, depois = último
   quadro), fala espelhada pelos `plan*.json`, mix de 18 q em toda troca (inclusive entrar/sair de cartão), papel do
   pacote por cima (corte seco para o papel; cortes escondidos no papel não viram mix), textos novos.
5. Legendas e destaques: OCR + `text_bands.py` (mudança na faixa → início/fim exatos). Vídeo 3: legenda Jost 400
   59 px, centro y 1474; destaque com a linha de cima **maior** (Arimo 500 104, tracking −1, y 1148) e Playfair Italic 800
   90 embaixo (+83 px). Ajustar medindo largura e linhas no editado (o ajuste por máscara erra com fundo claro).
- Pedido "mostrar menos a pessoa sentada / mais ilustrações": cartões novos (2–4 s) reaproveitando as ilustrações, em
  frases que combinam, com título tirado da fala; o cartão cobre legenda e destaque daquele trecho. Se acabar perto de
  um papel, o cartão vai até o papel.
- Espelhar inverte o texto da camiseta (ex.: "PROFESSORA"): avisar a cliente.
- **Saída de cartão para a fala: papel do pacote, não mix** (cliente reprovou o "fantasma" do cartão sobre a pessoa).
  O cartão fica até perto da próxima fala; o papel abre ~60 % quando a fala começa (no `v3.py`: fim do cartão +
  entrada em `TEAR_WHITE`/`PACK`). Correção pontual sem re-renderizar tudo: renderizar entre dois quadros-chave do
  arquivo HQ e juntar com `concat -c copy` (mesmos parâmetros do x264).

## Espelhar só os trechos da pessoa sozinha (modelo: Lídia, "Feedback") — `scripts/feedback/`
Pedido típico: "espelhar quando apareço sozinha falando; com as crianças/convidados mantém o original".
- **Achar o bruto certo sem baixar a pasta toda**: as pastas do Drive misturam brutos de vários vídeos. Câmera Canon
  (MVI_*.MOV, 1920×1080 24p, SDR, **gravada de lado**) → folha de contato de cada bruto (`fps=1/8,tile`) e conferir
  quem aparece; a transcrição (faster-whisper `small`) confirma a fala. Atenção à ordem das folhas ao juntar várias.
  O áudio do editado (microfone + música) casa mal com o da câmera: use a fala/visual, não só `match.py`.
- Bruto de lado: `transpose=2,scale=1440:2560` (sem conversão HDR) → `sdr/<n>.mp4`.
- `sc_match2.py`: por trecho, afim (ORB) + deslocamento do bruto (busca ±5 s pelo menor erro). Zoom animado do CapCut:
  medir a afim a cada 2 quadros e interpolar (linear ou tabela suavizada).
- `fbr.py`: só as janelas da pessoa são reconstruídas (bruto espelhado + cor polinomial + legendas novas + papel do
  pacote + mix de 18 q nos cortes); o resto (crianças, cartões, foto final, logo) entra do editado sem mudança, juntado
  com `trim`/`concat` num único encode (crf 12). Conferir o número de quadros (igual ao editado).
- Foto de b-roll em faixa no topo (borda esfumada): copiar só a parte **opaca** (até y≈600) e fazer o próprio esfumado
  (600→720) por cima da pessoa espelhada — copiar a borda original deixa "fantasma" do fundo sem espelhar.
- Rasgo de papel: escolher o clipe do pacote por IoU da máscara branca nos quadros de abertura e **reajustar a
  velocidade** para a abertura durar o mesmo que no editado (senão sobram pedaços de papel na tela).
- Legenda desse vídeo: Jost 58 / peso 380 / tracking 0,3, linha de base y 1488 (2 linhas: 1459 e 1517), sombra dx2 dy3 blur6.

## Intercalar fotos (b-roll) num depoimento já editado (modelo: Lídia, "Feedback da mãe") — `scripts/broll_fotos/`
Pedido: "intercalar o depoimento com fotos/vídeos da filha (leitura, conquistas)". Não precisa do bruto: a pessoa não muda.
- Escolher momentos pela fala (OCR das legendas do vídeo inteiro) **sem destaque nem cartão na tela**, ~4–6 s cada, foto
  que combina com a frase (medalha de leitura em "dela poder ler… cardápio", certificado em "foram atingidos? superou").
- Visual (`photo.py`): fundo = a própria foto desfocada (σ 38) e escurecida (×0,62); cartão com borda branca e cantos
  arredondados (largura 720, centro y 725, termina antes da legenda), entra com pop (ease-out-back) e leve giro, zoom lento.
- Transição: **empurrar (slide)**, nunca fade cruzado com a pessoa (cliente reprovou "fantasma"). Foto→foto também slide.
- Legenda redesenhada por cima só com a foto inteira na tela (mesmo estilo calibrado: Jost 58/380/tracking 1, base 1488).
- Só as janelas das fotos são renderizadas; o resto entra do editado (trim/concat, um encode crf 12). Conferir quadros.
