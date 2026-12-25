# Manual de Edição: Reels da Dra. Ingrid Villarraso

Estilo medido pixel a pixel no vídeo de referência "Lips Day" (as vagas se esgotaram, evento em 5 e 6 de dezembro).
Todas as medidas abaixo estão em 1080×1920 e já estão programadas em `scripts/legendar.py`. Não é preciso digitar nenhuma delas.
Imagem aprovada pela cliente: `exemplos/comparacao_fontes_aprovada.png` (referência × nosso render).

---

## 1. Formato
- Reels/TikTok **9:16, 1080×1920, 30 fps**, H.264 CRF 17, AAC 192 kbps, tags bt709.
- Duração típica de 25 a 35 s. Fala direta para a câmera, cortes rápidos.

## 2. Anatomia da tela

| Elemento | Fonte | Tamanho | Posição | Observação |
|---|---|---|---|---|
| Destaque, linha "C" | **Creato Display ExtraBold** | 87 px, tracking -1% | bloco centrado em y≈1240 (64,5%) | branco puro |
| Destaque, linha "G" | **Apple Garamond Bold Italic** | 117 px, tracking -1% | idem | branco puro, ligadura "fi" preservada |
| Legenda normal | **Montserrat Bold (700)** | 44 px | centralizada, linha de base **y=1584** (82,5%) | branca, sombra suave |
| Logo | — | — | **sem logo** | a cliente não usa (`--logo` só se ela pedir; vai centralizada em y=1667, 152 px) |

- Palavras curtas crescem automaticamente até 1,5× para manter presença (largura mínima: 470 px na C e 450 px na G). Largura máxima da linha: 980 px. Se passar disso, a fonte diminui.
- Faixa útil dos destaques: y 1000–1440. Se o rosto estiver nessa altura, mova com `"centro_y"` no destaque.

## 3. Legenda de fala normal (Montserrat Bold)
- Blocos de **até 3 palavras / 20 caracteres**. Quebra em pausa >0,25 s, pontuação ou troca de frase.
- Não termina bloco em palavra fraca (pra, de, do, da, que, no, na, um, uma, meu, minha, em, com, por, se, eu, te, me, ao...): ela passa para o próximo bloco.
- Palavra órfã no fim da frase puxa a anterior ("Lips Day" fica junto).
- Sem pontuação final. Entra com fade de 0,06 s. Sombra (0, 3 px, desfoque 4, 45%).
- **Some enquanto houver destaque na tela.**
- Correções de grafia vão em `"correcoes"` no `destaques.json` (só afetam a legenda normal).
- Histórico: a 1ª versão usou peso 600 e a cliente achou "peso estranho". Agora é **700 (Bold)**, aprovado ("perfeito").

## 4. Destaques (o coração do estilo)

### 4.1 Quando usar
- Um destaque por ideia/frase forte: gancho, emoção, notícia, número/data, CTA. Na referência há 9 em 29 s (~1 a cada 3 s).
- O destaque repete **exatamente** o trecho falado (ex.: fala "uma notícia triste pra te dar" → C "Uma notícia triste" + G "pra te dar").

### 4.2 Diagramação (varia entre estas combinações)
| Combinação | Exemplo da referência |
|---|---|
| C em cima + G embaixo (a mais comum) | "Uma notícia triste / *pra te dar*", "A melhor / *do ano*", "5 e 6 / *de dezembro*", "Ficou / *de fora*" |
| G em cima + C embaixo | "*Confiou* / no meu trabalho" |
| C + C | "Contagem / regressiva" |
| Só G (1 linha) | "*se esgotaram*", "*nos meus stories*" |

- A palavra emocional ou importante vai na Garamond itálica, e a "frase-base" vai na Creato.
- **Linhas coladas**: a altura-x da linha de baixo começa logo abaixo da linha de base da de cima. As linhas chegam a se tocar ou se sobrepor um pouco, e é isso que cria o efeito de camadas.
  Folgas medidas: C→G -2 px, G→C +4, C→C +10, G→G +6 (já no script).
- Tudo **centralizado**.

### 4.3 Sombra 3D (camadas)
- **Sombra realista em 4 camadas, sem contorno e sem extrusão**: (ox, oy, desfoque, opacidade) =
  (0,2,1.8,38%) contato · (2,6,5,34%) · (4,13,12,32%) · (6,22,24,26%) ambiente.
- Cada linha é uma camada separada. **A linha de baixo é desenhada por cima e projeta sombra na de cima**: parece que uma está sobre a outra.
- Histórico: a extrusão sólida ficou "taxada" e foi recusada. A cliente quer o 3D **na sombra, realista**.

### 4.4 Animações
- **Creato**: as letras surgem uma a uma em **ordem aleatória** (cada letra com atraso de 0–0,30 s e fade de 0,10 s). A linha completa em ~0,4 s.
- **Garamond**: vem **do desfoque, de baixo para cima**. Sobe 55 px, desfoque 9→0, escala 110%→100%, opacidade em 0,25 s, curva ease-out em 0,42 s.
- A 1ª linha entra 0,06 s antes da 1ª palavra. A 2ª entra quando a 1ª palavra dela é falada (ou com `"de"` na linha).
- Saída: fade de 0,10 s. O destaque fica até 0,45 s depois da última palavra (`"segura"` muda isso), no mínimo 0,9 s depois da última linha entrar, e sai 0,04 s antes do próximo destaque.

## 5. Movimento: zoom em todos os takes
- Cada take tem movimento, alternando: **zoom in 1,00→1,07** e **zoom out 1,11→1,04**, curva suave (ease in-out), centro (50%, 45%).
- Os cortes vêm do `decupado_relatorio.json` (`--relatorio`). Por isso a decupagem roda com `--zoom 1` (sem punch-in duplicado).

## 6. Transições
- Overlays **Vintage Film Leader** (pacote da cliente no Drive). IDs aprovados: **18, 06, 08, 05** (tons rosa/branco), em ciclo.
- Ficam nas **viradas de assunto**, ~1 a cada 7 s (na referência: 3,87 / 7,44 / 15,9 / 24,07 s).
- Blend **screen**, com o quadro mais claro do overlay **exatamente no corte** (esconde a troca). O som do próprio overlay vai a **-10 dB** (`--leak-db`).
- `scripts/transicoes.py` baixa o pacote para `~/.cache/estilo-ingrid/transicoes/` (nunca para o repo) e gera `leak.mp4` (vídeo + som).

## 7. Cor
- **Conversão padrão obrigatória** (skill `conversao-hdr`), **antes** de transcrever e decupar:
  `python3 .claude/skills/conversao-hdr/scripts/converter_hdr.py brutos/ --saida sdr/`
  HLG/Dolby Vision → Rec.709, hable 100 nits, desat=0. **Sem LUT, sem look e sem filtro por cima.** Use só `sdr/` dali em diante.
- O `eq=contrast=1.02:saturation=1.03` que o protótipo usava foi **removido**. A cor é só a da conversão.
- Pele estranha num take: `scripts/pele_suave.py`, só se a cliente pedir.

## 8. Áudio

### 8.1 Voz
- `scripts/limpar_voz.py` (DeepFilterNet3) no decupado com cauda.
- Cadeia do `legendar.py` (mesma da Studio RB): highpass 80 Hz, -1,5 dB em 250 Hz, +2 dB em 3,2 kHz, compressor 2,5:1. Master **-14 LUFS**, pico -2 dBTP, limiter 0,82.

### 8.2 Música (confirmar com a cliente)
- A referência **não tem trilha**, e a cliente ainda não pediu música. Por padrão, entregue **sem música**.
- Se ela pedir: padrão do repositório, trilha instrumental sem voz a **-15 dB** (`--musica-db -15`), ducking leve (`--duck 3`), **cheia desde o 1º quadro** e fade-out de 1 s. O script nivela a trilha a -19 dBFS RMS antes. Estilo sugerido: pop/lo-fi elegante e leve, 100–115 bpm. Use a trilha que ela mandar ou uma pronta da internet: `.claude/skills/fluxo-rapido/scripts/buscar_musica.py --estilo lofi` (nunca gerar, nunca Magnific).

### 8.3 Efeitos sonoros (todo destaque tem som)
| Quando | Som (`assets/sons/`) | Volume |
|---|---|---|
| Entrada de cada linha **Creato** | `click.mp3` (click de interface) | -6 dB (`--sfx-db`) |
| Entrada de cada linha **Garamond** | `pop_whoosh.mp3` | -7 dB |
| Contextual: "clica na bio", "link", "toca aqui" | `clique_bio.mp3`, via `"sfx_extra": {"som": "clique_bio", "em": "bio"}` | -6 dB |
| Transições | som do próprio overlay | -10 dB |

- Outros sons contextuais: gere com `sons_magnific.py` e salve em `assets/sons/<nome>.mp3`. Para usar, escreva `"sfx_extra": {"som": "<nome>", "em": "<palavra>"}`.
- Origem: Mixkit (licença gratuita): click = "Cool interface click tone" (2568), pop_whoosh = 3005, clique_bio = "Mouse click close" (1113).

## 9. Final / respiro
- **Não terminar seco nem com silêncio do nada**: ~**0,5 s** de respiro depois da última palavra (resto real do take ou quadro congelado com `tpad`), com fade-out de 0,35 s no áudio (`--fade-final`).
- Cauda: renderize o decupado e acrescente 0,5 s com
  `ffmpeg -i final/decupado.mp4 -vf tpad=stop_mode=clone:stop_duration=0.5 -af apad=pad_dur=0.5 final/decupado_cauda.mp4`
  (ou use o resto real do clipe, se não tiver bastidor).

## 10. B-roll, tela dividida e tela cheia
- **Só quando a cliente pedir.** Use `scripts/broll.py`, com imagens do Magnific (`sons_magnific.py` / API Magnific) ou dela.

### 10.1 Ícones 3D (motion de apps/ferramentas)
- Quando ela cita apps/ferramentas (ex.: "Claude, ChatGPT, Muse"), dá para colocar **ícones 3D animados** (`scripts/icones3d.py`, chamado pelo `legendar.py`).
  No `destaques.json`: `"icones": [{"nome": "Claude", "glifo": "claude.png", "fundo": ["#F7F1E8", "#E8DCCB"], "cor": "#D97757", "t": 19.26, "sai": 21.2}, ...]`
  (`glifo` em `assets/icones/`, ou `"texto": "M"` para letra). `t` = início da palavra no áudio −0,06 s (meça na energia da voz, não só no Whisper).
- Tile de app com espessura, brilho e sombra realista; entra girando 75°→0 no eixo Y com pop (0,45 s), flutua, sai encolhendo (0,28 s). Lado a lado, centralizados em y≈1210. Pop-whoosh na entrada de cada um. A legenda normal some enquanto houver ícone.
- Se um destaque anterior ainda estiver na tela, use `"sai": <s>` nele para sair antes do 1º ícone.

## 11. Grafia e regras da cliente
- **"Dra. Ingrid Villarraso"**, **"Lips Day"** (duas palavras, L e D maiúsculos), **"stories"** em minúsculo (o Whisper escreve "Histories", então corrija).
- Datas com algarismos: "5 e 6 de dezembro".
- Regras especiais adicionais (marcas, cores, palavras proibidas): **ainda não definidas**. Acrescente aqui quando ela informar.

## 12. Fluxo de trabalho (comandos)
```
SK=.claude/skills/estilo-ingrid-villarraso; D=.claude/skills/decupagem-profissional/scripts; R=$SK/scripts
mkdir -p ~/projetos/ingrid-<tema> && cd ~/projetos/ingrid-<tema>
```
1. Baixar: `python3 $D/baixar_drive.py "<link>" --saida brutos/`
2. **Cor**: `python3 .claude/skills/conversao-hdr/scripts/converter_hdr.py brutos/ --saida sdr/` (obrigatório; daqui em diante só `sdr/`)
3. Transcrever: `python3 $D/transcrever.py sdr/* --saida trabalho/`
4. Mapa: `python3 $D/preparar_decupagem.py trabalho/*.json --saida trabalho/`
5. Cortes (`trabalho/cortes.json`, ver `decupagem-profissional/references/manual_decupagem.md`): sem silêncios chatos, erros nem repetições; melhor take de cada frase; abrir com o gancho.
6. Render da decupagem:
   `python3 $D/renderizar.py trabalho/cortes.json --frases trabalho/frases.json --saida final/decupado.mp4 --formato vertical --max-pausa 0.30 --respiro 0.12 --zoom 1`
7. Cauda de 0,5 s (§9) → `final/decupado_cauda.mp4`. Transcrever: `python3 $D/transcrever.py final/decupado_cauda.mp4 --saida trabalho/final/` e ler inteiro (corrigir nomes).
8. `trabalho/destaques.json` (modelo `exemplos/destaques_lipsday.json`).
9. Conferir:
   `python3 $R/legendar.py final/decupado_cauda.mp4 --transcricao trabalho/final/decupado_cauda.json --destaques trabalho/destaques.json --relatorio final/decupado_relatorio.json --saida final/video.mp4 --so-frames 1.5,6,11`
   (+ `--fundo-preto` para ver só as animações, ou um render inteiro com `--fundo-preto` para avaliar animação + áudio).
10. Transições: `python3 $R/transicoes.py --tempos <cortes de virada> --duracao <dur> --saida trabalho/leak.mp4`
11. Voz: `python3 $R/limpar_voz.py final/decupado_cauda.mp4 --saida audio/voz_df.wav`
12. Render final:
    `python3 $R/legendar.py final/decupado_cauda.mp4 --transcricao trabalho/final/decupado_cauda.json --destaques trabalho/destaques.json --relatorio final/decupado_relatorio.json --leak trabalho/leak.mp4 --voz audio/voz_df.wav [--musica trilha.mp3] --saida final/video_ingrid.mp4`
13. Checklist (§13) e transcrição do final com `large-v3-turbo` para confirmar a fala.

## 13. Checklist de entrega
- [ ] Converteu com a conversão padrão antes de transcrever, sem LUT nem filtro de cor.
- [ ] Sem silêncios chatos, erros nem repetições, e ritmo dinâmico.
- [ ] Zoom in / zoom out alternando em todos os takes.
- [ ] Destaques: fontes certas (Creato ExtraBold / Apple Garamond Bold Italic), linhas coladas, sombra 3D realista, animações certas, nada sobre o rosto.
- [ ] Todo destaque com som (click / pop-whoosh) e sons contextuais onde ela cita (bio, link).
- [ ] Legenda Montserrat Bold 44 px em y=1584, até 3 palavras, sumindo durante o destaque, com grafia corrigida.
- [ ] Transições 18/06/08/05 nas viradas, com pico no corte e som a -10 dB.
- [ ] Sem logo. Sem b-roll/tela dividida, a não ser que ela tenha pedido.
- [ ] Áudio em -14 LUFS sem clipar. Música só se pedida (-15 dB, ducking 3).
- [ ] Final com ~0,5 s de respiro e fade, sem corte seco nem silêncio longo.
- [ ] Nada de vídeo, áudio ou render no Git.

## 14. Histórico de correções da cliente
1. Legenda normal: Montserrat 600 → **700** ("peso estranho" → "perfeito").
2. Destaques sem tracking → **-1%** nas duas fontes.
3. Creato "bem diferente" → **ExtraBold** (era Bold).
4. Itálica: EB Garamond → **Apple Garamond Bold Italic** (a do CapCut, "Garamond-BdIt"). Comparada por IoU com a referência: 0,64–0,68 contra 0,52 da EB.
5. 3D com extrusão "taxado" → **sombra realista em camadas**, com a linha de baixo por cima da de cima.
6. Pedido de teste com **fundo preto + áudio** para avaliar animações → `--fundo-preto`.
7. Cor: removido o look `eq=contrast/saturation`. Agora só a conversão padrão.

## 15. Arquivos
- `scripts/legendar.py`: zoom por take, destaques, legenda, SFX, transições e mix final.
- `scripts/transicoes.py`: trilha de overlays (baixa o pacote do Drive para o cache).
- `scripts/limpar_voz.py`, `sons_magnific.py`, `broll.py`, `pele_suave.py`, `montagem_musical.py`: as mesmas ferramentas da estilo-rb.
- `decupagem-profissional/`: decupagem (transcrever, mapa, cortes, render).
- `fontes/`: CreatoDisplay-ExtraBold.otf (OFL), AppleGaramond-BoldItalic.ttf, Montserrat-Bold.ttf (OFL).
  ⚠️ A Apple Garamond é fonte proprietária da Apple, enviada pela cliente. Use só nos vídeos dela.
- `assets/sons/`: click, pop_whoosh, clique_bio (Mixkit).
- `exemplos/destaques_lipsday.json`: os 9 destaques aprovados. `exemplos/comparacao_fontes_aprovada.png`: o visual aprovado.
