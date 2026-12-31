---
name: reverse-edit
description: Engenharia reversa COMPLETA de edição de vídeo. Recebe um vídeo de referência (Reels/TikTok/Shorts) e copia tudo: fontes (busca a ideal por comparação de pixels), tracking, alinhamento, espaçamento, contraste, backgrounds, animações, cor/grade, estrutura de cenas, tratamento de B-roll, efeitos sonoros e música. Reconstrói em Remotion e gera um manual de estilo (STYLE.md). Ao aplicar o estilo a um vídeo novo, busca B-roll que tem 100% a ver com o que está sendo falado (busca semântica + verificação visual + grade igual à referência + reenquadramento no sujeito). Use quando o usuário mandar uma referência, pedir "edita nesse estilo", "copia essa edição", "reconstrói as animações/fontes", ou quiser aplicar um estilo salvo.
---

# Reverse Edit — copiar TUDO de uma edição e reaplicar com inteligência

**Mandamento:** copiar a referência por inteiro. Fonte, background, animação, alinhamento,
espaçamento, cor, ritmo, B-roll, som. Nada fica "no estilo de". Tudo é **medido** e cada decisão
tem **evidência** (score, medida, strip, overlay). E toda entrega termina com um **relatório de lacunas**:
o que ainda é aproximação, por quê, e como fechar.

## Mapa da skill

```
scripts/
  analyze.sh            1 comando: cortes, loudness, contact sheets, áudio, transcrição por palavra
  classify_shots.py     cada plano → TALKING / BROLL / GRAPHIC + layout (split, window) + cores
  contact_sheet.py      visão geral para OLHAR
  strip.py              quadro a quadro de uma animação (easing, blur, ordem)
  transcribe.py         whisper com timestamp por palavra
  fetch_font.py / fetch_axes.py   baixa Google Fonts (estáticas e eixos variáveis)
  fontmatch.py          ranqueia fontes vs recorte + mede tracking (IoU + overlay)
  measure_stack.py      geometria de composições tipográficas
  compare.py            QA: referência × render, overlay + IoU + dx/dy sugerido
  grade_match.py        mede o grade da referência e gera LUT .cube para qualquer clipe
  broll_search.py       busca semântica de B-roll → contact sheet de candidatos
  broll_fetch.py        baixa o escolhido, corta no trecho, aplica LUT, encoda
  recorte_webm.sh       recorta a pessoa em WebM transparente (texto atrás dela)
  espaco_plano.py       a inteligência do palavra-no-espaco: `planejar` lê a fala e o rosto e monta o roteiro; `conferir` mede
                        texto no rosto, texto fora da tela, palavra sem texto e entrada fora da fala
  conferir_variedade.py acusa fórmula no roteiro do palavra-no-espaco (ordem copiada, repetição)
  paleta_cena.py        tira da cena a cor do letreiro, miolo + contorno (letreiro-seriado)
  rastrear.py           gruda o texto no cenário quando a câmera mexe (letreiro-seriado)
  serifa_cinetica.py    refaz a serifa do estilo tipografia-cinetica a partir da Playfair
  focus_point.py        acha o sujeito (rostos/corpo/saliência) → reenquadramento vertical
  quadros.sh            confere quadros do arquivo-ensaio e do piada-visual (COMP=Piada FPS=30) numa folha só (copie para a pasta do projeto)
  conferir_arquivo.py   acusa fórmula no roteiro do arquivo-ensaio (contra os vídeos já feitos)
  conferir_piada.py     acusa fórmula e cena sem piada no roteiro do piada-visual
  mixar_arquivo.py      mixagem do arquivo-ensaio e do piada-visual sem renderizar de novo
  sfx_detect.py         acha trilha de fundo + whoosh/hit/riser e se caem no corte
  audio_search.py       busca/baixa efeitos sonoros e música
styles/<estilo>/STYLE.md      manual de cada referência (+ evidence/)
remotion/                     motor de render (tokens.ts + componentes paramétricos)
  src/components/HeroStack.tsx  Captions.tsx  Scenes.tsx  BRoll.tsx
  broll/plan.json               plano semântico de B-roll (modelo)
```
Setup: `pip install -r scripts/requirements.txt`, `cd remotion && npm i`.
Banco de mídia: `api.magnific.com` (API estilo Freepik: `/v1/videos`, `/v1/resources`, `/v1/icons`,
`/v1/sound-effects`, `/v1/music`). **Downloads podem consumir créditos da conta do usuário:
busque à vontade, baixe só o que for para o corte final.**

**Neste repositório:** mídia e renders nunca vão pro Git (por isso `public/` só traz fontes; a composição `Example` do 1º estilo
precisa da mídia original). B-roll de cliente = só material do cliente, a busca no Magnific da Parte B não se aplica.
Use a transcrição e a instalação do `instalar.sh` do repositório.

## Estilos salvos
| Estilo | Quando usar | Render |
|---|---|---|
| `papel-reticula` | narração + fotos recortadas, colagem P&B com mostarda e retícula (sem ninguém falando para a câmera) | composição `Papel` + roteiro JSON |
| `arquivo-ensaio` | narração + fotos e vídeos de arquivo cortados a cada ~0,6 s, legenda mínima no centro, motion na palavra-chave (Reel do xadrez/startups, 16:9 ou 9:16) | composição `Arquivo` + roteiro JSON |
| `piada-visual` | narração com humor (explicação, opinião, curiosidade): cada frase vira uma piada na tela, no jeito de *Todo Mundo Odeia o Chris*; boneco de traço, meme, manchete, jogo, texto seco na palavra-chave (vídeo "O dólar", 16:9 ou 9:16) | composição `Piada` + roteiro JSON |
| `palavra-no-espaco` | pessoa falando, texto branco e amarelo em volta e atrás dela, câmera virtual; mundos: quadrinho, jornal, investigação, perfil do Instagram, polaroids na mesa verde, celular, bloco de notas, câmera do iPhone, cartaz serifado, céu com TV (Reels Df88tV5hVmE e "How I write them", do imzache) | composição `Espaco` + roteiro JSON |
| `depoimento-cinema` | corte de podcast, testemunho ou história emocional: fala + cenas de filme escuras, legenda serifada pequena no centro, destaque dourado ou vermelho no gancho, logo escrita à mão no final (16:9 ou 9:16) | composição `Depoimento` + roteiro JSON |
| `impacto-pb` | fala curta e forte com virada; Helvetica pesada no centro, preto ↔ branco, estrobo negativo, fotos escuras, golpe grave (vídeo "Pressure") | composição `Impacto` + roteiro JSON |
| `ideia-literal` | pessoa falando e cada frase vira uma cena ao pé da letra ("tipo Todo Mundo Odeia o Chris"): falou dinheiro, cai dinheiro; vermelho e preto, palavra gigante atrás da pessoa, 11 cenas e 8 trocas (Reel da Barsol Media) | composição `Ideia` + roteiro JSON |
| `tipografia-cinetica` | frase curta e forte (15 a 40 s), de podcast ou fala: branco e vermelho, serifa pixelada, contador, recorte P&B com palavra gigante; 9:16 ou 16:9 | composição `Cinetica` + roteiro JSON |
| `letreiro-seriado` | ensaio narrado ou fala com cenas inteiras: letra gorda anos 70 com contorno, na cor da própria cena, crescendo letra por letra atrás da pessoa; contorno de adesivo, colagem (vídeo do "Todo Mundo Odeia o Chris"; 16:9 ou 9:16) | composição `Letreiro` + roteiro JSON |
| `manifesto-cinema` | fala inspiradora ou de marca em clima de trailer: arquivo, rajada de imagens, clarão de 1 quadro, tela preta, som de cinema em camadas (Reels da Lightyear) | sem composição própria ainda: `Arquivo` + `efeitos-sonoros/CINEMA.md` |
| `editorial-serif-stack` | pessoa falando para a câmera, destaque em serifada itálica | `HeroStack`, `Captions`, `Scenes` |

Para aplicar um estilo salvo, leia o `STYLE.md` dele inteiro e pule a Parte A.
**Estilo é linguagem, não molde:** entenda o roteiro primeiro (tema, tom, ideia) e combine os elementos do estilo de um jeito próprio
para ele. Fontes, cores e jeito de cortar ficam; abertura, ordem das cenas, ritmo e final mudam de vídeo para vídeo.

---

## PARTE A — Engenharia reversa da referência

### A1. Análise mecânica
```
scripts/analyze.sh ref.mp4 work/ [x0,y0,x1,y1]
scripts/analyze.sh https://youtube.com/... work/    # link também serve (yt-dlp); Instagram público costuma baixar; se pedir login, peça o arquivo. Fala em outro idioma: `IDIOMA=en scripts/analyze.sh …`
python3 -I scripts/classify_shots.py ref.mp4 work/cuts.txt work/shots.json [--screen ...]
python3 -I scripts/sfx_detect.py work/audio16.wav work/words.json work/cuts.txt
```
**Olhe todas as contact sheets** e confirme o classificador (ele erra: cards gráficos com foto podem
sair como BROLL). Monte a **tabela de cenas**: tempo, tipo, layout, texto, gráficos, transição, som.
Se a referência for um "antes/depois" em mockup, ache o retângulo da tela editada e use em tudo.

### A2. Inventário COMPLETO de elementos (não pule nenhum)
Para cada cena, liste e trate como item a reconstruir:
- **Texto**: cada *papel* (destaque, linha pequena, legenda, pílula, palavra pesada, lista, manuscrito, CTA)
- **Background**: cor/gradiente/grid/textura/vinheta/elementos HUD (meça cores com classify_shots/pixel)
- **Gráficos**: cards, ícones, molduras, setas, anéis, sinais — forma, cor, sombra, brilho
- **B-roll**: onde entra, quanto dura, **tratamento** (full / split / window / card), grade, movimento
- **Transições**: corte seco, blur, flash, whip, zoom — duração em frames
- **Som**: trilha (gênero/clima/nível), SFX (tipo, onde, se sincroniza com corte/palavra)
- **Grade da fala**: `grade_match.py --measure` em planos de fala e de B-roll (separado)

### A3. Fontes — sempre busca, nunca chute
Para **cada papel de texto** (inclusive lista, manuscrito, CTA, palavra de 1 frame):
1. Frame onde o texto está parado e nítido; recorte só a palavra (resolução cheia; amplie 4× se pequeno).
2. 30–60 candidatas do gênero certo (pergunte-se: serifa? itálico? condensada? manuscrita? peso?).
   **Erro comum: chamar de "manuscrito" algo que é serifada itálica** — classifique pelos glifos.
3. `fontmatch.py [--dark-on-light] [--big-only 0.55] [--band F] -- crop.png "texto" fonts/dir`
   em ≥3 palavras. Use `--` se o texto começar com "-".
4. Confiança: IoU ≥0.6 alta · 0.4–0.6 média (desempate pelos glifos assinatura) · <0.4 baixa →
   refaça o recorte; se continuar baixa, decida por glifos e **registre como lacuna**.
5. Registre fonte, peso, tracking medido, cor, efeitos (sombra/glow/gradiente).

### A4. Geometria (alinhamento/espaçamento)
Tamanhos relativos, recuos, baselines vs altura-x, sobreposições, o que a linha pequena **desvia**
(hastes, pingos, acentos), posição vertical do bloco, largura do destaque vs nº de letras.
`measure_stack.py` para começar; a verdade vem do overlay (A7).

### A5. Movimento
`strip.py` em cada tipo de entrada/saída/transição. Converta em frames: antecedência à fala,
duração, blur, escala, ordem (palavra/letra/aleatória), brilho pós-entrada, saída.

### A6. Manual
`styles/<nome>/STYLE.md` (modelo: `styles/editorial-serif-stack/STYLE.md`) com: fontes+scores,
tokens, geometria, cor/contraste, grade (números), animação, **tratamento e frequência de B-roll**,
som, estrutura/ritmo, "não fazer", **lacunas**. Espelhe os números em `remotion/src/tokens.ts`.

### A7. Reconstrução + QA por overlay (obrigatório)
Composição de calibração com os mesmos textos → `compare.py ... --screen ... --zoom ...` → ajuste
tokens até dx/dy ≈ 0. **Não confie no olho para posição: confie no número.** Revise stills de
TODAS as cenas antes do render final; faça strips do seu render e compare com os da referência.

---

## PARTE B — Inteligência de B-roll (ao reconstruir E ao aplicar o estilo)

### B1. Onde vai B-roll
Siga a referência: mesmos *tipos de momento* (na referência analisada: explicação de processo →
split; promessa de resultado → window), mesma frequência e duração média. Se a referência usa
B-roll em X% do tempo, mantenha ~X%.

### B2. Plano semântico (Claude escreve `broll/plan.json`)
Uma *beat* por ideia falada (normalmente 1.3–4 s; corte novo quando muda o sujeito/ação):
```json
{"beat":"b1","start":9.53,"end":13.1,"said":"eu entendo o seu momento de carreira",
 "concept":"consultor ouvindo cliente à mesa, café, luz de janela, tons frios",
 "queries":["consultant listening to client meeting table","two people conversation coffee window", "..."],
 "avoid":["multidão","telas com texto"],"treatment":"split","grade":"split"}
```
Regras para o conceito:
- **Literal primeiro**: substantivo/ação concreta dita → mostre exatamente isso ("fotógrafo" → fotógrafo fotografando).
- **Abstrato → metáfora visual da mesma área** ("posicionamento" → pessoa orientando num moodboard), nunca clichê genérico (aperto de mão, gráfico subindo) se houver opção melhor.
- **Coerência com o falante**: mesmo nicho, público, país/estética, época; evite "banco de imagem óbvio".
- **Compatível com o grade e o enquadramento** da referência (escuro/claro, quente/frio, vertical cabe?).
- 3–5 queries em inglês variando sujeito/ação/cenário (a API indexa em inglês).

### B3. Busca + escolha VISUAL
```
python3 -I scripts/broll_search.py remotion/broll/plan.json work/broll_cands
```
**Abra cada `<beat>_sheet.jpg` e escolha pelo que se VÊ** (ação, pessoas, cenário, luz), não pelo título.
Critérios: bate 100% com a fala · cabe no tratamento (sujeito reenquadrável) · luz/cor próximas da
referência · filmagem real > IA · duração ≥ beat. Se nada servir, reescreva as queries e busque de novo.
Mesma pessoa/cenário em beats seguidos é um plus (continuidade).

### B4. Baixar, cortar, casar cor, reenquadrar
```
python3 -I scripts/broll_fetch.py <id> <segundos> work/b1_raw.mp4 --in 1.5
python3 -I scripts/grade_match.py --ref ref.mp4 --ref-t <tempos do B-roll da ref> --ref-crop ... --src work/b1_raw.mp4 --out b1.cube --strength 0.8
ffmpeg -i work/b1_raw.mp4 -vf lut3d=b1.cube,format=yuv420p -c:v libx264 -crf 18 remotion/public/broll/b1.mp4
python3 -I scripts/focus_point.py remotion/public/broll/b1.mp4      # → focus {x,y}
```
Escolha o ponto de entrada (`--in`) onde a ação acontece. No Remotion: `<BRoll clips=[{src, from, to,
treatment, focus}]>` — `focus` vira objectPosition + origem do push-in. Para corpo inteiro, desça o y.
**Sempre confira um still de cada B-roll no tratamento final** (o sujeito tem que estar no quadro).

---

## PARTE C — Som
- Referência: `sfx_detect.py` diz se há trilha (nível nas pausas, planura espectral) e onde há
  whoosh/hit/riser e se caem no corte.
- Vídeo novo: `audio_search.py sfx "whoosh transition"` / `music "calm piano corporate"` →
  `--get ID --out`. Coloque SFX nos mesmos *tipos* de momento (whoosh em transição, hit no destaque,
  riser no CTA). Trilha ~-20 dB abaixo da voz, mesmo clima/BPM. Se usar o áudio original da referência,
  ele já contém trilha e SFX: não duplique.

---

## PARTE D — Aplicar o estilo a um vídeo novo
**Estilo não é fórmula.** Copie a identidade (cor, fonte, movimento, som), nunca a sequência de cenas da referência ou do último vídeo.
Leia o roteiro inteiro, entenda o que cada frase faz e escolha o elemento que serve a ela; varie de um vídeo para o outro.
1. `analyze.sh` no vídeo novo (transcrição por palavra + grade da fala).
2. Roteiro visual: para cada frase escolha o tratamento conforme a gramática do STYLE.md
   (pilha com 1 palavra-destaque = palavra enfatizada; legenda simples nas transições; cena de motion
   a cada ~5–7 s; B-roll nos momentos equivalentes aos da referência).
3. B-roll: Parte B inteira. Motion: reuse `Scenes.tsx`; ícones via `/v1/icons` se precisar.
4. Fala: `<OffthreadVideo>` do falante sob as camadas; aplique LUT da fala da referência se o grade
   original for diferente (grade_match.py com `--ref-t` em planos de fala).
5. Som: Parte C.
6. QA: stills de todas as cenas, strips das entradas principais, render, revisão final.

---

## Checklist de entrega
- [ ] Tabela de cenas completa (tipo, layout, texto, gráficos, transição, som)
- [ ] Fonte medida para CADA papel de texto (≥3 palavras no principal), tracking medido
- [ ] Geometria calibrada por overlay (dx/dy ≈ 0) nas composições principais
- [ ] Backgrounds/HUD/gráficos reconstruídos com cores medidas
- [ ] Animações conferidas por strip (seu render × referência)
- [ ] B-roll: plano semântico → escolha visual → LUT → focus → still conferido
- [ ] Som: trilha/SFX tratados (ou explicado por que não)
- [ ] **Relatório de lacunas** no STYLE.md e na resposta ao usuário
