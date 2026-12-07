---
name: edicao-reversa
description: Edição reversa — refaz um vídeo JÁ EDITADO (exportado do CapCut, sem acesso ao projeto) a partir dos brutos, mantendo exatamente legendas, fontes, artes, cartões, transições, música e cor do editado, e aplicando só as alterações pedidas (espelhar a pessoa, trocar imagem/b-roll, cortar repetição, trocar take). Use quando disserem "edição reversa", "perdi o projeto do CapCut", "refaz igual com os brutos", "só espelhar o vídeo", "trocar uma imagem do vídeo pronto".
---

# Edição reversa (vídeo editado + brutos → mesma edição com alterações)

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
   - **Nada borrado atrás de legenda/destaque.** Nunca some o resíduo `E − C` com máscara suave em volta do texto
     (mistura o fundo original com o espelhado e vira um borrão). Fora das artes sai **só** `B'`.
     Textos brancos (legendas e destaques) são **recriados**: pega só o contorno exato da letra do editado (é a
     própria fonte, ex.: Futura), redesenha a letra em branco puro e a sombra como um escurecimento suave sobre `B'`.
     Papel e cartões sólidos: preencher buracos da máscara (fechamento 61×61 só em componentes grandes).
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

## Legenda no estilo CapCut "padrão" (fonte Futura-like)
- Fonte **Jost** (Google Fonts, variável). Calibrada: tamanho 51, peso ~420, tracking 3,2 px, topo y=1424 (1080×1920),
  sombra dx2 dy3 blur6 opacidade 0,9, branca, centralizada, troca seca (sem animação).
- Sempre conferir lado a lado com uma legenda do editado (`capcal` em `final.py`/`caption.py`).

## Cuidados
- Memória: nunca carregue o vídeo inteiro em int64; amostre os pixels (o container tem ~15 GB).
- Palavras repetidas: transcreva os brutos (`trraw.py`) e procure takes alternativos antes de cortar.
- Espelhar inverte o que está escrito na cena (camiseta, livros); avise a cliente. Legendas e artes ficam normais.
