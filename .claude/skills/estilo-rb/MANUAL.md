# Manual de Edição: Reels RB (padrão "Black / envelope premiado")

Este manual documenta o vídeo de referência (Reels 9:16, 18,9 s) para que todo bruto
novo seja editado **exatamente no mesmo padrão**. Todas as medidas foram tiradas do
vídeo pixel a pixel e convertidas para a entrega final em **1080×1920**.

> Regra mestra: **decupar primeiro, legendar depois.** O áudio/vídeo sai limpo da
> skill `decupagem-profissional` (sem erros de gravação) e só então recebe a identidade visual
> RB pelo `scripts/legendar.py`.

---

## 1. Anatomia da tela (1080×1920)

```
 y=0    ┌──────────────────────────────┐
        │                              │
        │        (rosto livre)         │  nunca colocar texto sobre olhos/boca
        │                              │
 ~1000  │   ┌──────────────────────┐   │  ← zona dos DESTAQUES
        │   │ linha pequena        │   │    centro do bloco: 1120–1300 (padrão 1230)
        │   │ LINHA GRANDE         │   │    largura do bloco: ~76% (≈820 px)
 1380   │   └──────────────────────┘   │  ← limite inferior do destaque
        │                              │
 1517   │      Legenda normal aqui     │  ← linha de base da fala normal (79%)
        │                              │
 1667   │            ┌RB┐              │  ← topo da logo (86,8%)
 1796   │            └──┘              │  ← base da logo (93,5%)
 1920   └──────────────────────────────┘
```

| Elemento | Fonte | Tamanho | Posição | Cor / efeitos |
|---|---|---|---|---|
| **Logo RB** | PNG branco (monograma, `assets/logo.png`) | 152 px de largura (14% da tela) | centralizada em x=540, topo y=1667 | branca, 100% opaca, **fixa o vídeo inteiro**, inclusive no B-roll e nas transições |
| **Legenda normal** | **Montserrat Light (300)** | 51 px (≈ 4,7% da largura) | 1 linha, centralizada, linha de base y=1517 | branca, sem contorno, sombra suave (1,5 px, 70% preto) |
| **Destaque: linha pequena** | **Montserrat ExtraBold (800)** | 50–76 px | colada na linha grande | branca, sombra 2,5 px |
| **Destaque: linha grande** | **Montserrat ExtraBold (800)** | ajustada para ocupar ~820 px de largura (≈95–130 px em MAIÚSCULAS, até 230 px em minúsculas curtas) | centro do bloco y≈1230 | branca, sombra 2,5 px |

Margem lateral de segurança: 120 px de cada lado (nada passa de x=120…960).
Zona segura do Instagram: tudo que é texto fica entre y=250 e y=1800. A logo já está dentro.

---

## 2. Legenda de fala normal (Montserrat Light)

- **Sempre embaixo**, sempre na mesma linha de base (y=1517). Nunca sobe e nunca muda de tamanho.
- **Uma linha só**, de 2 a 4 palavras (máx. ~24 caracteres). Exemplos do original:
  `Gente, eu ainda` · `não acredito` · `E acima de 350` · `procedimentos,` · `e um escalda-pés.` · `Mas, atenção,` · `Não deixe para depois` · `Chame a nossa equipe`
- **Caixa normal de frase** (maiúscula só no início de frase e nomes), **mantém a pontuação**.
- Números em algarismo (`350`, não "trezentos e cinquenta").
- Corrige o português da transcrição (`pra` → `para`, `tá` → `está`, `pras` → `para as`; erros do Whisper: `dessa black` → `nessa black`, `agente` → `agende`). Correção de **uma palavra** vale palavra a palavra; de várias palavras, por bloco.
- **Sombra difusa** atrás de toda legenda e da logo (preta, 70%, desfoque de 10 px). Não é contorno nem caixa: só garante leitura em parede ou chão branco.
- Troca de bloco: na pontuação final (`.?!`), na vírgula se o bloco já tiver ≥10 caracteres, numa pausa >0,5 s. Frase longa é dividida em blocos **equilibrados** ("Gente, eu ainda" / "não acredito"), nunca deixando uma palavra sozinha.
- **Sempre revisar a transcrição** antes do render: o Whisper erra ("em um escalda pés" → "e um escalda-pés", "Mas, a atenção" → "Mas, atenção"). As correções entram em `correcoes` no `destaques.json`.
- Entra/sai com fade curtíssimo (60 ms). Não tem karaokê nem palavra colorida.
- **Some completamente enquanto um destaque está na tela.** As duas nunca aparecem juntas.

---

### 2.1 Grafia fixa da marca (SEMPRE)
- Na legenda e nos destaques, **"estúdio" se escreve "Studio"**: "Studio RB", nunca "Estúdio RB". No destaque, em maiúsculas: "STUDIO RB".
- Coloque sempre em `correcoes`: `{"Estúdio": "Studio", "estúdio": "Studio"}`, e corrija também `trabalho/final/decupado.json` (o Whisper escreve "R&B", "ARB"; o certo é "Studio RB").

## 3. Legendas de DESTAQUE (Montserrat ExtraBold)

### 3.1 Quando usar
- **Uma por ideia/frase-chave**: no original são 4 destaques em 19 s (um a cada ~4–5 s), alternando com a legenda normal.
- O destaque é sempre a **frase de impacto** daquele trecho:
  1. **Oferta/gancho** → "nos descontos que liberamos / NESSA BLACK"
  2. **Benefício/brinde** → "você ainda ganha / UM ENVELOPE PREMIADO"
  3. **Urgência/escassez** → "essa é / A ÚLTIMA SEMANA"
  4. **CTA** → "e agende / o seu horário"
- Começa **no primeiro sílaba da frase** (entra ~0,1 s depois do início da fala, já com o fade) e fica até o fim da frase. Cobre a frase inteira; a legenda normal não aparece nesse intervalo.
- O texto do destaque pode ser **levemente reescrito** para ficar mais forte (a fala diz "o envelope premiado" e o destaque mostra "UM ENVELOPE PREMIADO"), sem mudar o sentido.

### 3.2 Os 3 layouts (diagramação)

Todas as linhas são **ExtraBold**. O contraste vem do **tamanho** e da **caixa** (alta × baixa), e as linhas ficam **bem juntinhas** (12 px entre a tinta de uma e a da outra).

**A. `pequena_grande`: contexto pequeno em cima + PALAVRA-CHAVE GIGANTE em baixo**
```
      nos descontos que liberamos        ← minúscula, ~52–62 px
          NESSA BLACK                     ← MAIÚSCULA, ajustada a ~820 px
```
- Use quando a palavra-chave tem 1–3 palavras e o contexto vem antes dela.
- Se a parte grande for longa, quebre em 2 linhas grandes do mesmo tamanho (`UM ENVELOPE` / `PREMIADO`).
- Se a linha pequena for longa, ela cresce até ficar **com a mesma largura** da grande (efeito justificado).

**B. `grande_pequena`: palavra curta GIGANTE em cima + complemento em MAIÚSCULAS pequeno**
```
         essa é                           ← minúscula, enorme (até 230 px)
      A ÚLTIMA SEMANA                     ← MAIÚSCULA, ~74 px, mesma largura da de cima
```
- Use quando a frase começa com 1–2 palavras curtas de impacto ("essa é", "só hoje", "atenção").

**C. `grande_direita`: verbo/ação GIGANTE + complemento pequeno alinhado à direita**
```
       e agende                           ← minúscula, ~145 px
             o seu horário                ← minúscula, ~54 px, encostada na direita
```
- Use no **CTA** e em frases do tipo "verbo + objeto" ("e agende / o seu horário", "chama no direct / agora").

### 3.3 Posição vertical
- Centro padrão do bloco: **y=1230** (região do peito, entre o queixo e a cintura).
- Varia de **1120 a 1300** conforme o enquadramento: o bloco **nunca cobre olhos nem boca** e **nunca desce abaixo de y=1380**.
  - Plano fechado sentado (rosto grande) → bloco mais baixo (~1300).
  - Plano americano em pé (rosto pequeno, alto) → bloco ~1120–1240.
- Sempre centralizado no eixo x=540.

### 3.4 Regras de escrita
- Linha pequena: frase de ligação começando com **letra MAIÚSCULA** e o resto em minúsculas ("Especialmente para", "Quer garantir o seu", "Reserve"). Pedido da cliente no vídeo da reserva (ela marcou a 1ª letra). O `legendar.py` já faz isso sozinho.
- Linha grande: o **substantivo/benefício** em MAIÚSCULAS, ou a **palavra curta de impacto** em minúsculas gigantes.
- Nunca mais de 3 linhas. Nunca ponto final no destaque.
- Acentos corretos sempre (Ú, É, Á…).

---

## 4. Animações dos destaques (padrão: `auto`)

A legenda normal **não anima**: só um fade de 60 ms. Toda a "graça" fica nos destaques.

### 4.1 Presets (você pode pedir pelo nome: "coloca **impacto**", "faz esse no **blur**")

| Preset | Como fica | Melhor para |
|---|---|---|
| **impacto** | A linha pequena desliza e sai do desfoque. A linha GRANDE **bate na tela**: entra a 165% com blur forte, encolhe para 94% e assenta em 100%, com uma tremidinha de rotação (-3° → 1,5° → 0°). Junto vêm um **brilho branco que explode e some** e um **soco de zoom no vídeo** (+7%, volta em ~0,3 s). Durante a fala a linha "respira" de 100% para 103%. | gancho (1º destaque) e CTA (último) |
| **blur** | *Blur reveal*: **palavra por palavra** sai de um desfoque forte (70 ms entre uma e outra), enquanto as letras se aproximam (*tracking* fechando). Elegante. | benefício, frase descritiva |
| **palavra** | Cada palavra aparece **exatamente quando é falada** (sincronizada com a voz), saindo do blur. | urgência, listas, frases com ritmo |
| **mascara** | Cada linha **sobe de trás de uma linha invisível** (máscara), em cascata. Sai desfocando. | frases curtas de impacto ("essa é / A ÚLTIMA SEMANA") |
| **pop** | Entra estourando de 120% para 96% e assenta em 100%, linha a linha. | números, preços, "GRÁTIS" |
| **referencia** | Igual ao vídeo original: fade e desfoque rápidos (0,14 s). | quando quiser fidelidade total |

**Saída** (todos os presets): borrão horizontal (estica 122%), desfoque e some em 0,24 s, igual ao original. Na **máscara** a linha só desfoca e some.

### 4.2 Regra `auto` (padrão do script)
- **Todos os destaques** → `mascara` (padrão aprovado pela cliente no vídeo da reserva).
- **`impacto` saiu do automático**: no celular, a entrada a 165% com blur forte e tremida deixava rastro duplicado nas letras e a cliente achou que era "bug". Só use se ela pedir.
- Número/preço ("20% DO VALOR TOTAL"): `"animacao": "pop"` no destaque.
- Para forçar um preset num destaque específico, coloque `"animacao": "blur"` (ou outro) nele, dentro do `destaques.json`. Para o vídeo todo, use `--animacao impacto`.
- O soco de zoom no vídeo acompanha só os destaques `impacto`. Para desligar, use `--sem-zoom-impacto`.

### 4.3 Transições entre cenas
- **Light leak quente** (clarão laranja/rosa/amarelo com raios verticais) de ~0,4–0,6 s nas trocas de locação. No original: 4,4 s (sentada → em pé) e 10,9 s (B-roll → nova locação). Precisa do arquivo de light leak (.mp4), aplicado com `blend=screen`.

## 5. Ritmo, cortes, cor e áudio

- **Formato**: 9:16, 1080×1920, 30 fps. Duração alvo de 15 a 35 s.
- **Decupagem**: preset **Reels** da `decupagem-profissional` (`--max-pausa 0.30 --respiro 0.12 --zoom 1.10`). Zero erro, retake ou bastidor ("pera", "Foi.", "vou de novo").
- **Zoom**: punch-in nos jump cuts (decupagem) + soco de zoom nos destaques `impacto` (legendar).
- **Decupagem**: preset **Reels** da `decupagem-profissional` (`--max-pausa 0.30 --respiro 0.12 --zoom 1.10`). Zero erro, retake ou bastidor ("pera", "Foi.", "vou de novo").
- **Zoom para dinamismo (punch-in)**: take longo (> ~4 s) é dividido em 2–3 clipes `exato` seguidos, com o corte numa **pausa natural** (vírgula, respiração, fim de frase; nunca no meio de palavra): o `fim` de um clipe é o `ini` do próximo. O áudio continua contínuo e o renderizador alterna o enquadramento aberto/fechado (1,0 ↔ 1,10). Pedido da cliente ("dar zoom para dar dinamismo"); plano aberto parado de 6 s cansa.
- **Takes tortos**: rode `scripts/endireitar.py ~/projetos/<nome>` logo depois do `preparar` (antes da decupagem). Ele mede a inclinação pelas verticais do cenário, gira o take com o zoom mínimo (original em `sdr_original/`) e gera `endireitar.png` para conferir. No vídeo da reserva todos os takes estavam de 1,8° a 4,8° tortos e a cliente reclamou.
- **Margem das falas (nunca cortar palavra)**: o fim de cada clipe vem da **energia do som**, não do tempo do Whisper. Final fraco ("s" de "líquidos", "-tal" de "fundamental") vai 0,2–0,5 s além do que o Whisper marca. Regra: início = começo da voz − 0,10 s; fim = fim da voz (limiar piso+8 dB, janelas de 20 ms) + **0,25 s**. Se o take acabar antes, use até o fim do arquivo. `scripts/margens.py ~/projetos/<nome>` calcula isso para todos os takes e lista as pausas boas para o punch-in.
- **Fim de cada take**: olhe os quadros do respiro final de cada take (`fps=10,tile`). Se ela parar e olhar para cima/para o lado, encerrar a pose ou mexer no cabelo, corte ali (mas só depois da palavra terminar de soar). Pedido da cliente no vídeo da reserva ("ela está olhando pra cima, cortar").
- **B-roll**: cobre só a frase que cita algo visual (~1 s). Logo e legenda continuam por cima.
- **Final com respiro**: depois da última palavra, deixe **~1 s** de imagem antes de acabar. Nunca corte colado na fala.
  Use o resto real do clipe depois da fala e, se faltar, segure o último quadro (`tpad=stop_mode=clone`) até completar ~1 s, com a trilha em fade-out:
  `ffmpeg -i final/decupado.mp4 -ss <fim_do_corte> -i <clipe_final> -filter_complex "[1:v]setpts=PTS-STARTPTS,scale=1080:1920,setsar=1,fps=30,format=yuv420p[tv];[1:a]asetpts=PTS-STARTPTS,aresample=48000,aformat=channel_layouts=stereo,volume=-6dB[ta];[0:v]fps=30,format=yuv420p,setsar=1[v0];[0:a]aresample=48000,aformat=channel_layouts=stereo[a0];[v0][a0][tv][ta]concat=n=2:v=1:a=1[v][a];[v]tpad=stop_mode=clone:stop_duration=0.8[vv];[a]apad=pad_dur=0.8[aa]" -map "[vv]" -map "[aa]" final/decupado_cauda.mp4`
  e use o `decupado_cauda.mp4` no `limpar_voz.py` e no `legendar.py`.

### 5.1 Cor (natural, sem amarelado)
1. **HDR → SDR** (iPhone grava HLG): conversão com tonemap ao preparar os clipes (§6 passo 2).
2''. **PADRÃO ATUAL DA CLIENTE (desde o vídeo dos pés): conversão padrão** (`converter_hdr.py` / skill `conversao-hdr`). Ela viu as versões lado a lado e escolheu a conversão padrão: "ficou bizarra de bom". Os itens abaixo (BT.2390, look Drive, LUTs) passam a ser **alternativas**, usadas só se ela pedir.
2'. **NOVO (vídeo dos pés): conversão natural BT.2390, o método do CapCut** (a cliente achou o look_drive "lavado"):
   `python3 $R/hdr_bt2390.py brutos/IMG.MOV --saida sdr/IMG.mp4 --pico 400`. Depois, se houver contraluz, rode `luz_local.py` (§2b').
   - É o tone mapping da norma ITU-R BT.2390 (o mesmo do libplacebo/mpv e de editores como o CapCut ao "converter espaço de cor → Rec.709 SDR"). Mantém sombras, meios e cores como gravados e só dobra suavemente o que passa do branco.
   - `--pico 400`: nesses estúdios muito claros a parede branca fica em ~430 nits. Com 203 tudo estoura; com 550 escurece.
   - A skill comunitária `ffmpeg-hdr-color` (damionrashford/media-os) usa para HLG o hable a 100 nits, igual à nossa base antiga (por isso não muda nada). O caminho "alta qualidade" dela é o libplacebo BT.2390, que precisa de GPU: no Vulkan por software (lavapipe) sai com blocos e manchas. Por isso fiz o `hdr_bt2390.py`, com a mesma fórmula em numpy.
   - Versão "padrão" para comparar (receita exata da skill): `zscale=t=linear:npl=100:tin=arib-std-b67,format=gbrpf32le,zscale=p=bt709,tonemap=tonemap=hable:desat=0,zscale=t=bt709:m=bt709:r=tv`.
   - Entregue as duas (A padrão, B natural) quando a cliente estiver em dúvida sobre a cor.
2. **PADRÃO DA CLIENTE (desde a v7): cores originais do Drive**. A cliente quer as mesmas cores que vê ao abrir o vídeo original no Drive ou no celular, só adaptadas, sem filtro.
   - Base: tonemap **hable a 100 nits** (§6 passo 2). É a conversão padrão mais próxima do Drive (ΔE 5,9 contra 11 do mobius antigo, que amarelava os meios).
   - Em cima: o LUT fixo `assets/look_drive.cube`, igual para todos os takes: `python3 $R/look_drive.py --aplicar $A/look_drive.cube sdr_bruto/*.mp4 --saida sdr/`. Com isso a diferença para o print do Drive cai para ΔE ≈ 3, quase imperceptível.
   - O LUT foi **aprendido de um print do Drive** que a cliente mandou: `look_drive.py --aprender print.jpg --clipes sdr_bruto/*.mp4 --cube assets/look_drive.cube`. O script acha o quadro, alinha e ajusta o modelo. Se ela mandar um print novo de outro vídeo/luz, reaprenda.
   - O modelo é restrito em Lab (curva de brilho, saturação 0,7–1,0 e balanço por faixa de luz). Não inventa matiz: o vermelho do Papai Noel continua vermelho. `--forca 0.8` deixa o efeito mais suave.
   - Visual resultante: menos saturado e menos amarelo que o tonemap genérico, meios um pouco mais escuros e pele natural.
2b'. **Luz local (contraluz e estourado)**: `python3 $R/luz_local.py sdr/IMG.mp4 --saida sdr_luz/IMG.mp4 --sombras 0.55 --alvo 0.55`.
   - Quando usar: rosto escuro em contraluz (fundo de corredor, luminária atrás) ou luminária/vidro estourado. Para achar esses momentos, meça o L* do rosto ao longo do vídeo: nos takes bons fica ~55–65.
   - Como funciona: local tone mapping, igual ao HDR inteligente do iPhone. Um filtro guiado separa "luz" e "detalhe", clareia só as regiões escuras (até +1,3 EV), segura as acima de 0,80 e devolve o detalhe intacto. A cor não muda e não pisca.
   - Anti-halo (obrigatório, já no script): o mapa de luz é refinado na resolução cheia, o ganho é metade região e metade o próprio ponto, o que já é claro (>0,72) nunca é clareado, e o quase preto (cabelo) clareia pouco e sem ganhar cor. Sem isso aparece um contorno claro em volta da cabeça e o cabelo fica avermelhado.
   - Sempre confira com um recorte ampliado do rosto/cabelo contra a parede antes do render final.
   - Aplique em **todos** os takes do vídeo com os mesmos valores (os takes bons quase não mudam), depois do `look_drive`.
   - No vídeo dos pés: rosto no salão de L* 24–36 para 45, no corredor de 42–49 para 54; área estourada de 3,5% para 0,2%.
   - Testado e descartado: fusão de exposições (Mertens). Luminária é fonte de luz e continua branca em qualquer exposição, e a fusão clareou as paredes.
2a'. **Alternativa: LUT natural "sem amarelado" (v6)**: `python3 $R/lut_natural.py sdr_bruto/*.mp4 --saida sdr/` (use sobre o tonemap mobius).
   Detalhes do lut_natural: `python3 $R/lut_natural.py sdr_bruto/*.mp4 --saida sdr/`. Funciona como as rodas de cor de um colorista: mede o tom dos neutros (parede, teto, sofá, sombras cinzas) separadamente em **sombras, meios e altas** e leva cada faixa a um neutro levemente quente (a*≈+0,5, b*≈+1,5). Não mexe em brilho nem em contraste. Pele, roupa e plantas ficam protegidas (recebem só 55–70% da correção) e o preto não é tingido. Gera um `.cube` por take, que também abre no DaVinci e no Premiere. `--calor 0` deixa os neutros totalmente brancos; `--calor 3` deixa mais quente; `--forca` padrão 0.9. Por que trocou o `cor_auto --so-branco`: ele só neutralizava o branco (altas). No "Dezembro", meios e sombras continuavam com b* +8 a +10 (amarelado vindo do tonemap HDR→SDR e da luz quente). Com o LUT natural ficaram com b* ≈ +2. Paredes que são realmente bege ou de madeira continuam bege, porque essa é a cor real.
2-. Alternativa mais leve (só o branco): `cor_auto.py --so-branco`.
2a. **Opcional: igualar o tom de todos os clipes**: `scripts/igualar_tom.py` (só quando pedirem; também existe como skill separada, `igualar-tom`). Iguala o branco das paredes, a luz e a saturação da **pele do rosto** (detectada com OpenCV) e suaviza pretos/brancos. Gera um LUT `.cube` por clipe.
   - No "Dezembro": a luz da pele variava 13 pontos entre os clipes e passou a variar 6,7; o branco ficou entre R/B 1,00 e 1,03 em todos.
   - Referência automática (o clipe mais típico) ou `--referencia clipe.mp4 | foto.jpg` para seguir um look específico.
   - `--limpar-ruido` para clipes de qualidade pior.
2b. **Alternativa simples (só branco)**: `scripts/cor_auto.py`. Ele mede as superfícies brancas (parede, teto, mármore) e corrige os canais até o branco ficar neutro, aplicando 90% da correção, com contraste +4% e saturação +5%.
   - Por quê: o studio tem luz quente e cada clipe fica com um amarelo diferente. No projeto "Dezembro" a parede chegava a R/B 1,14 (IMG_1779) e ficou entre 1,01 e 1,03 em todos os clipes.
   - Para deixar mais quente: `--calor 1.02`. Para corrigir menos: `--forca 0.7`.
3. **Programas/skills de cor recomendados**:
   - Automático aqui: `lut_natural.py` (ffmpeg + numpy, LUT .cube por take), já no fluxo. Depende de `igualar_tom.py` (funções de cor Lab), que precisa ficar na mesma pasta.
   - Manual fino: **DaVinci Resolve** (gratuito), com o `.edl` da decupagem e um nó de balanço + curva leve.
   - LUT: dá para aplicar uma `.cube` com `ffmpeg -vf lut3d=arquivo.cube` se a marca tiver uma LUT própria.

### 5.2 Áudio (voz limpa e natural)
0. **PADRÃO ATUAL (vídeo da reserva): VEED Clean Speech pelo Magnific** (ferramenta `audio_clean_speech` do conector Magnific, `targetLufs -16`, força padrão 0,874). Envie o áudio do decupado (`ffmpeg -i final/decupado.mp4 -vn -ac 1 -ar 48000 audio/voz_bruta.wav`; `creations_request_upload` → PUT → `creations_finalize_upload`) e baixe o resultado.
   - **Só entra se não distorcer**: compare com `scripts/comparar_voz.py ~/projetos/<nome> original=audio/voz_bruta.wav veed=audio/voz_veed.wav df=audio/voz_df.wav`. Use a versão com acerto ≥ original em todos os takes e atraso 0 ms. Depois copie para `audio/voz_df.wav` (é o arquivo que o `finalizar` usa) e, se o decupado ganhou cauda, aplique o mesmo `apad`.
   - **Se o VEED distorcer só em algum take**, use a voz híbrida: `scripts/voz_hibrida.py ~/projetos/<nome> --base audio/voz_veed.wav --troca audio/voz_df_deepfilter.wav --arqs <N>` (VEED no resto, DeepFilterNet no take N, volume casado). Caso real ("novo ciclo"): o VEED trocou "festas de final de ano" por "férias clínicas" no take com a colega trabalhando ao fundo. Antes de culpar a limpeza, olhe o texto: se o original erra igual (fala rápida, "ultimora"), é o Whisper, não distorção.
   - **ElevenLabs Voice Isolator (`audio_isolate`) foi descartado**: limpou mais, mas trocou palavras ("momento"→"aumento", "final"→"menor") em áudio gravado longe e com eco.
   - Resultado na reserva: ruído de fundo de 17 para 25 dB abaixo da fala; acerto das palavras igual ou maior que o original em todos os takes.
1. **Limpeza de ruído com IA open source: DeepFilterNet3** (`scripts/limpar_voz.py`). É o melhor modelo aberto para voz falada, roda em CPU e foi feito para remover ruído de ambiente, ar-condicionado e eco leve sem deixar a voz robótica. Mistura 8% do original de volta para manter a naturalidade. No projeto "Dezembro" o ruído de fundo caiu de -49,5 para -58,5 dB.
   - Outras opções abertas: **Resemble Enhance** (também restaura/“equaliza” a voz, mais pesado), **Demucs / UVR** (separam a voz da música, úteis quando já há música no bruto), **RNNoise** (`ffmpeg arnndn`, leve, qualidade menor).
   - Fechado (referência): Adobe Podcast Enhance.
2. **Cadeia da voz** (já no `legendar.py`): passa-alta 80 Hz → corte de 1,5 dB em 250 Hz (tira o "embolado") → +2 dB em 3,2 kHz (presença) → compressor leve (2,5:1).
3. **Master**: -14 LUFS, pico máximo -2 dBTP (padrão Instagram/TikTok).

### 5.3 Trilha sonora
- Trilha **instrumental, sem voz**, combinando com o tema do vídeo, contínua do 1º ao último frame, com fade de entrada (0,4 s) e de saída (1,2 s).
- **Música (padrão aprovado no vídeo do autocuidado)**: base **-15 dB** e ducking leve (`--duck 3`): a trilha abaixa pouco quando a voz fala, fica presente o vídeo inteiro e sempre abaixo da voz. Ela já **começa cheia no 1º quadro** (`--musica-fade-in 0.05`), entrando na primeira batida forte da trilha (`--musica-ini` automático). O `legendar.py` nivela qualquer trilha para -19 dBFS RMS antes, então -15 é sempre o mesmo volume. Histórico: -22 → -18 → -15.
- **Música: buscar, nunca gerar** (gerar trilha no Magnific gasta a cota do editor): `python3 .claude/skills/estilo-sin/scripts/audio_search.py music "<clima>"` (busca do Magnific) ou música da internet com licença livre para uso comercial (anote a fonte). Se a busca der erro 401, avise o editor.
- (Histórico, não usar mais para trilha) Como era gerada: Magnific Sound Effects (ElevenLabs) com `loop` ligado faz loops musicais de até 22 s que emendam sem corte (`scripts/sons_magnific.py`, ex.: `--pedido trilha "Elegant upbeat Christmas pop instrumental loop ... 112 bpm, no vocals" 22 loop`). O endpoint de geração de música do Magnific foi descontinuado.
- Separe 2 opções e escolha a de pulso mais estável (~108–115 bpm).
- **Música (padrão desde o vídeo dos cabelos)**: base **-6 dB** e ducking leve (`--duck 2`): a música fica ~11 dB abaixo da voz durante a fala (a cliente achou -15 "quase sem dar para escutar"; também não pode ficar alta a ponto de abafar a voz). Mesma lógica de antes: a trilha abaixa pouco quando a voz fala, fica presente o vídeo inteiro e sempre abaixo da voz. Ela já **começa cheia no 1º quadro** (`--musica-fade-in 0.05`), entrando na primeira batida forte da trilha (`--musica-ini` automático). O `legendar.py` nivela qualquer trilha para -19 dBFS RMS antes, então -15 é sempre o mesmo volume. Histórico: -22 → -18 → -15 → -6 (duck 3 → 2).
- **Como achar (padrão desde o vídeo dos cabelos, pedido da cliente): música da internet, NÃO do Magnific.** Use `python3 .claude/skills/fluxo-rapido/scripts/buscar_trilha.py`:
  `listar --tags fashion,lifestyle` (outras tags: beauty, relaxation, christmas, corporate) → `conferir <ids> --saida musica/`
  (baixa, confere voz cantada com o Whisper, mede o bpm e acha o ponto do **groove cheio**). Fonte: **Mixkit** (licença livre,
  uso comercial em Reels, sem crédito obrigatório). Pixabay e Chosic bloqueiam o acesso daqui.
  Render: `--musica musica/mk_<id>.mp3 --musica-ini <groove> --musica-db -6 --duck 2 --musica-fade-in 0.05`.
- Para salão/beleza: house/lounge suave e elegante (~100–125 bpm). Usada no vídeo dos cabelos: **"Hazy After Hours"**
  (Mixkit 132, groove em 15,13 s). Ouça 2–3 candidatas pelos nomes/tags e escolha a de pulso mais estável.
- **Música (PADRÃO ATUAL, vídeo "novo ciclo")**: base **-1 dB** e ducking leve (`--duck 1.5`), já são o padrão do `legendar.py`. A música fica **~6 dB abaixo da voz** (medido por stems: voz -15,7, música sob a fala ~-22), audível do 1º ao último quadro. O script nivela pelo trecho que realmente toca e começa no **trecho cheio CONTÍNUO** da faixa: janelas de 0,25 s, nenhum respiro/pausa da banda durante o vídeo inteiro, alinhado na batida forte. Caso real: em 'Sweet September' o trecho em 12,6 s tem um respiro a cada 1,5 s e a cliente disse que a música "não começa no ponto certo"; o automático agora acha 37,87 s (trecho denso até 64,5 s). Confira a linha "trilha começa em …" no log.
- **De onde vem a trilha**: banco gratuito **Mixkit** (mixkit.co/free-stock-music, licença livre para uso comercial, sem crédito). A lista de faixas está no JSON-LD de cada página de gênero (Chillout, Downtempo, Dream Pop); o mp3 fica em `assets.mixkit.co/music/<id>/<id>.mp3`. Já aprovadas: "Serene View" (Arulo, id 443) e "Sweet September" (Arulo, id 282). Confira sempre que não tem voz cantada (Whisper).
- **Efeito sonoro em TODO destaque** (obrigatório): `--sons assets/sons` já está no `finalizar`. Confira no áudio final (correlação do som do efeito no instante do destaque).
- Histórico do volume: -22 → -18 → -15 (autocuidado) → -9 (cliente achou baixa) → -6 + início no trecho cheio (reserva). → -1 (~6 dB abaixo da voz; cliente achou -6 "bem baixa" no vídeo novo ciclo).
- (antigo) **Música (vídeo do autocuidado)**: base **-15 dB** e ducking leve (`--duck 3`): a trilha abaixa pouco quando a voz fala, fica presente o vídeo inteiro e sempre abaixo da voz. Ela já **começa cheia no 1º quadro** (`--musica-fade-in 0.05`), entrando na primeira batida forte da trilha (`--musica-ini` automático). O `legendar.py` nivela qualquer trilha para -19 dBFS RMS antes, então -15 é sempre o mesmo volume. Histórico: -22 → -18 → -15.
- Como gerar: Magnific Sound Effects (ElevenLabs) com `loop` ligado faz loops musicais de até 22 s que emendam sem corte (`scripts/sons_magnific.py`, ex.: `--pedido trilha "Elegant upbeat Christmas pop instrumental loop ... 112 bpm, no vocals" 22 loop`). O endpoint de geração de música do Magnific foi descontinuado.
- Gere 2 opções e escolha a de pulso mais estável (~108–115 bpm).
- Como achar: música **pronta, pesquisada na internet e baixada** (nunca gerar, nunca Magnific):
  `python3 .claude/skills/fluxo-rapido/scripts/buscar_musica.py --estilo pop --saida trilha/` (ou `lofi`, `chill`, `piano`).
  Mixkit, licença livre para uso comercial em vídeo. Escolha a de pulso mais estável (~108–115 bpm) e use `--musica-ini` no ponto em que ela entra cheia.
- Conferir sempre: (a) com o Whisper, se não tem voz cantada; (b) se o ritmo é estável (BPM); (c) se a fala do vídeo final continua 100% compreensível (transcrever o final com `large-v3-turbo`).
- Se a marca tiver uma trilha preferida ou licenciada, use-a com `--musica arquivo.mp3`.

### 5.4 Efeitos sonoros dos destaques (automáticos)
Biblioteca em `assets/sons/` (gerada no Magnific). O `legendar.py --sons assets/sons` sincroniza o **pico** de cada som com o instante da animação:

| Animação | Som | Quando bate |
|---|---|---|
| `impacto` | **impacto** (boom com whoosh) | 280 ms depois do início, quando a palavra grande "bate" |
| `blur` | **whoosh** suave | 200 ms |
| `mascara` | **whoosh** (cresce junto com as linhas subindo; pico quando o texto assenta). O swoosh_up "não combinava com a animação": começa seco e tem cauda longa | 400 ms |
| `palavra` | **pop** suave em cada palavra falada | no instante de cada palavra |
| `pop` | **pop** | 120 ms |
| extra temático | **brilho** (sininhos), via `"sfx_extra": "brilho"` no destaque | 300 ms |

**Transições NÃO levam som** (preferência da cliente): o clarão é só visual. Não usar `--transicoes`. Efeito sonoro só nas palavras de destaque.

Volume base dos efeitos: **-9 dB** (`--sfx-db`; com o whoosh da máscara o efeito fica ~3 dB acima da música e abaixo da voz. Histórico: swoosh_up a -9 = "bem alto"; whoosh a -18 = "nem dá pra escutar"). Os pops ficam 7 dB abaixo disso. Para outros temas, gere sons novos com `sons_magnific.py` usando os mesmos nomes.

## 6. Fluxo de trabalho quando chegar o bruto do Drive

Pastas: `D=.claude/skills/decupagem-profissional/scripts`, `R=manual-edicao-rb/scripts`, `A=manual-edicao-rb/assets`.

1. **Setup**: `bash $D/setup.sh` e instalar as fontes de `fontes/` (o `legendar.py` já aponta para elas).
2. **Baixar**: `python3 $D/baixar_drive.py "<link>" --saida brutos/` (aceita pasta do Drive).
   - **iPhone grava em HDR (HLG / Dolby Vision 8.4 com base HLG)**. Converter **antes** de tudo, com a **conversão padrão** (skill `conversao-hdr`, aprovada pela cliente como "bizarra de boa"):
     `python3 $R/converter_hdr.py brutos/ --saida sdr/`
     O script detecta HLG/PQ/SDR sozinho, aplica hable a 100 nits com `desat=0`, marca bt709 e confere a duração. Use `sdr/` na transcrição e na decupagem.
   - **Sem LUT e sem look por cima**: a cor fica como gravada. Só se a cliente pedir: `luz_local.py` (contraluz) ou a versão BT.2390 (`hdr_bt2390.py --pico 400`).
3. **Transcrever**: `python3 $D/transcrever.py brutos/* --saida trabalho/`
4. **Mapa**: `python3 $D/preparar_decupagem.py trabalho/*.json [--roteiro roteiro.txt] --saida trabalho/`
5. **Decidir os cortes** (`trabalho/cortes.json`) seguindo `decupagem-profissional/references/manual_decupagem.md`. Abertura com a take mais firme. Mostrar a tabela da decupagem para aprovação.
6. **Renderizar a decupagem SEM legenda** (a legenda é a nossa):
   `python3 $D/renderizar.py trabalho/cortes.json --frases trabalho/frases.json --saida final/decupado.mp4 --formato vertical --max-pausa 0.30 --respiro 0.12 --zoom 1.10`
7. **Transcrever o decupado** (tempos finais): `python3 $D/transcrever.py final/decupado.mp4 --saida trabalho/final/` (apague `trabalho/final/` antes se for re-render; o script reaproveita JSON antigo).
   **Ler a transcrição inteira**: bastidor como "Foi." no começo/fim dos clipes escapa da decupagem. Se aparecer, corte com clipe manual (`{"arq":N,"ini":..,"fim":..}`) e renderize de novo.
   **Cuidados aprendidos (vídeos de pés e cílios):**
   - Palavra solta no começo do take ("Vai", "Foi", "Fui", "Oi") pode ser de quem está filmando. Meça o volume: 15–20 dB abaixo da voz dela é bastidor, então corte. Se estiver no volume dela, isole o trecho e transcreva sozinho: no vídeo dos pés, o "Vai!" era dela e fazia parte da frase.
   - Nomes curtos falados rápido ("Estúdio RB") o Whisper erra ("R&B", "ARB", "arrebênico"). Corrija direto no `trabalho/final/decupado.json`.
   - Palavra duvidosa ("confortabilizações"): confira o take bruto com `large-v3` antes de decidir. Se ela falou certo, só corrija a legenda.
   - Duas frases seguidas do mesmo take: use um clipe manual contínuo (`{"arq":N,"ini":..,"fim":..}`), sem corte no meio.
   - Cauda final: nunca pegue além do início de um bastidor ("Nossa!"). Pegue só até antes dele e complete com quadro congelado (`tpad`).
8. **Escolher os destaques** (§3) e escrever `trabalho/destaques.json` (modelo: `exemplos/destaques_referencia.json`): `de`/`ate` = início da 1ª palavra e fim da última palavra da frase, `layout`, `linhas`, `centro_y` se o enquadramento pedir, e `correcoes` para a legenda normal.
9. **Conferir em frames** (rápido):
   `python3 $R/legendar.py final/decupado.mp4 --transcricao trabalho/final/decupado.json --destaques trabalho/destaques.json --logo assets/logo.png --saida final/video_rb.mp4 --so-frames 2.5,8,13`
   e olhar cada PNG: texto fora do rosto? linhas coladas? nada passando da margem?
9b. **Transições light leak**: escolha 2–3 trocas de locação (uma após o gancho, uma no meio, uma antes do fim) e gere:
   `python3 $R/lightleak.py --tempos 1.71,14.73,22.08 --duracao <dur> --saida trabalho/leak.mp4` (tempos = instantes dos cortes, do `decupado_relatorio.json`). Depois passe `--leak trabalho/leak.mp4` no render.
9c. **Voz limpa**: `python3 $R/limpar_voz.py final/decupado.mp4 --saida audio/voz_df.wav`
9d. **Trilha**: busque ou receba a trilha (§5.3) e confira se não tem voz cantada.
10. **Render final**: `python3 $R/legendar.py final/decupado_cauda.mp4 --transcricao ... --destaques ... --leak trabalho/leak.mp4 --voz audio/voz_df.wav --musica trilha.mp3 --sons $R/../assets/sons --saida final/video_rb.mp4`.
    Depois, transcreva o final com `large-v3-turbo` para confirmar que a fala está 100% clara.
    As animações seguem a regra `auto` (§4.2), a não ser que o usuário peça um preset.
11. **Checklist** (§7) e entrega: `video_rb.mp4` + `.ass` (legenda editável) + `.edl` + resumo da decupagem.

---

## 7. Checklist de entrega
- [ ] Nenhum erro de gravação, retake, falso começo ou fala de bastidor (transcrição do final lida inteira).
- [ ] Logo RB em todos os frames, em x=540 e y=1667–1796.
- [ ] Legenda normal sempre em Montserrat Light, uma linha, base y=1517, português corrigido.
- [ ] Destaques em Montserrat ExtraBold, linhas coladas, ~820 px de largura, sem cobrir o rosto, acima de y=1380.
- [ ] Legenda normal e destaque **nunca** ao mesmo tempo.
- [ ] Um destaque por ideia-chave (gancho, benefício, urgência, CTA).
- [ ] Transição light leak nas trocas de locação; B-roll onde a fala pede.
- [ ] Grafia: "Studio RB" (nunca "Estúdio").
- [ ] Luz: rosto sem contraluz escuro e nada estourado (L* do rosto parecido em todos os takes; se não, `luz_local.py`).
- [ ] Cor: conversão padrão (`converter_hdr.py`: hable 100 nits, desat=0, sem LUT); saída marcada bt709.
- [ ] Takes retos (`endireitar.py`) e punch-in nas pausas dos takes longos.
- [ ] Nenhuma palavra comida no fim do corte (margem pela energia do som, +0,25 s) e nenhum fim de take com ela olhando para cima/parada.
- [ ] Destaques com máscara e 1ª letra maiúscula na linha pequena.
- [ ] Voz limpa (VEED Clean Speech, conferida com `comparar_voz.py`; senão DeepFilterNet3), trilha sem voz começando no trecho cheio contínuo, ~6 dB abaixo da voz, efeito sonoro em **todo** destaque, audível: ~3 dB acima da música, abaixo da voz (transição sem som).
- [ ] ~1 s de respiro depois da última palavra, com a trilha em fade-out.
- [ ] Master em -14 LUFS e pico de no máximo -2 dBTP. Transcrição do final 100% correta com `large-v3-turbo`.
- [ ] Termina no CTA.

---

## 8. Decupagem do vídeo de referência (minutagem)

| Tempo | Plano | Fala | Texto na tela |
|---|---|---|---|
| 0,00–2,04 | sentada no studio (esmaltes ao fundo), push-in | "Gente, eu ainda não acredito" | normal: `Gente, eu ainda` → `não acredito` |
| 2,04–4,45 | idem | "nos descontos que liberamos nessa black." | **A**: `nos descontos que liberamos` / `NESSA BLACK` |
| 4,45 | transição light leak | | |
| 4,60–7,57 | em pé, sala de procedimentos, segurando envelope azul | "E acima de 350 procedimentos," | normal: `E acima de 350` → `procedimentos,` |
| 7,58–9,80 | idem | "você ainda ganha o envelope premiado" | **A** (3 linhas): `você ainda ganha` / `UM ENVELOPE` / `PREMIADO` |
| 9,85–10,90 | **B-roll**: escalda-pés + pantufas RB | "e um escalda-pés." | normal: `e um escalda-pés.` |
| 10,90 | transição light leak | | |
| 11,0–12,5 | em pé, recepção (balão dourado RB) | "Mas, atenção," | normal: `Mas, atenção,` |
| 12,56–13,90 | idem | "essa é a última semana," | **B**: `essa é` / `A ÚLTIMA SEMANA` |
| 14,1–15,5 | idem | "não deixe para depois." | normal: `Não deixe para depois` |
| 15,74–17,07 | idem | "Chame a nossa equipe" | normal: `Chame a nossa equipe` |
| 17,08–18,44 | idem | "e agende o seu horário." | **C**: `e agende` / `o seu horário` (o destaque vai mais alto, centro y≈1130) |
| 18,44–18,87 | idem, ela se vira | (fim) | só a logo |

Centros dos destaques no original (y em 1080×1920): 1298 · 1237 · 1123 · 1127.

---

## 9. Arquivos deste pacote
- `MANUAL.md`: este manual.
- `SKILL.md`: instruções curtas para eu (Claude) seguir o fluxo automaticamente.
- `scripts/legendar.py`: aplica logo (redimensionada em alta qualidade, sem franja), legenda normal, destaques com os presets de animação, soco de zoom e trilha (posições já calibradas).
- `scripts/look_drive.py` + `assets/look_drive.cube`: **cor padrão**, as cores do Drive (aprende de um print e aplica em todos os takes).
- `scripts/converter_hdr.py`: **conversão padrão HDR→SDR** (skill `conversao-hdr`), a cor oficial.
- `scripts/hdr_bt2390.py`: HDR→SDR natural (BT.2390, método CapCut/libplacebo) sem GPU.
- `scripts/luz_local.py`: luz local (clareia rosto em contraluz, segura luminária/vidro estourado).
- `scripts/lut_natural.py`: alternativa, um LUT natural "sem amarelado" por take (sombras, meios e altas).
- `scripts/cor_auto.py`: alternativa leve, só o balanço de branco. `scripts/igualar_tom.py`: iguala o tom pela pele; também guarda as funções Lab usadas pelo `lut_natural`.
- `scripts/limpar_voz.py`: limpa o ruído da voz (DeepFilterNet3). `scripts/sons_magnific.py`: gera efeitos sonoros e trilhas. `scripts/lightleak.py`: light leak nas transições.
- `exemplos/destaques_referencia.json`: destaques do vídeo de referência (serve de modelo).
- `fontes/`: Montserrat Light, Bold e ExtraBold (OFL).
- `assets/logo.png`: logo oficial RB (PNG branco, fundo transparente). `assets/logo_provisoria.png` é só reserva.
- `decupagem-profissional/`: a skill de decupagem que você enviou (sem alterações).

## B-roll (fotos/vídeos da cliente)
- `scripts/broll.py` **antes** do `legendar.py` (legenda, destaques, logo e leak ficam por cima). Tela cheia, assenta devagar (Ken Burns suave), fusão de 0,2 s; itens colados viram sequência com fusão cruzada.
- **Só no trecho em que a fala cita o que a imagem mostra** (massagem → "Temos massagens…"; cílios → "opções de cílios delicados… volumoso"; pés → "unhas dos pés lindas e bem cuidadas" / "Venha preparar os seus pés"). Nunca misturar b-roll de um vídeo no outro. 1,2–2,8 s por item, sem atravessar troca de cenário.
- Final de palavra com som fraco (o "s" de "líquidos") pode ser comido pelo snap: no `cortes.json` use `"fim_exato": true` no clipe e confira transcrevendo só aquele trecho.

## Reel de procedimento (sem roteiro falado)
- Quando os brutos são só o procedimento com conversa de bastidor: `scripts/montar.py montagem.json` junta trechos com velocidade própria (montagem 1,4–1,5×), áudio original só nas falas úteis da profissional (o resto mudo, a trilha cobre) e foto final com Ken Burns para o CTA.
- Estrutura: gancho visual forte (o momento mais "satisfatório") com destaque-pergunta → fala explicando a técnica → montagem do passo a passo → fala de benefício/mito → resultado ("olha a diferença") → foto + "STUDIO RB".
- Fotos HEIC do iPhone: `pillow-heif` (`ImageOps.exif_transpose`) para jpg.

## Versão "só música" (sem fala nem texto)
- `scripts/montagem_musical.py cenas.json --saida var/base.mp4 --bpm <bpm da trilha>`: cada cena dura 4 batidas, zoom lento alternando, transições suaves (fade, smoothleft, smoothup, dissolve; fadewhite para a foto final). Depois `legendar.py` com transcrição e destaques vazios + `--musica`: entra a logo RB e a trilha. Bom quando as falas do material são ruins.

## Pele laranja/vermelha em um take
- `scripts/pele_suave.py sdr/IMG.mp4 --saida sdr_fix/IMG.mp4 --forca 0.7` (forte) / `0.85` (leve): reduz saturação só nos tons de pele e puxa o matiz para o natural. Só nos takes que precisam e só se a cliente pedir; guarde o original em `sdr_original/`.

## Legenda: palavra sozinha
- Se a transcrição puser a 1ª palavra de um take antes do corte (ex.: "E" de "E o cuidado…"), a legenda mostra a palavra sozinha. Ajuste o `ini` dela no `decupado.json` para depois do corte.
- B-roll de vídeo/foto deve ir até a troca de take + 0,2 s (a fusão de saída revela o take seguinte, sem piscar o anterior).

## Narração por cima dos takes (áudio separado + takes sem fala) — aprovado no vídeo dos cabelos ("top, perfeito")
- A voz é o áudio enviado (ex.: `.opus` do WhatsApp); o som dos takes não entra (é bastidor). Transcreva a narração com
  `large-v3-turbo` e **meça o volume a cada 0,1 s**: o Whisper pulou uma repetição ("entre em contato conosco" dito 2x).
  Zero retake: fique com a última repetição e encurte pausas > 0,5 s (cortes com fade de 20–30 ms). Transcreva o resultado.
- Takes **na ordem de gravação** (número do arquivo), cada um ~1–1,5 s, e casando com a fala (lavatório aberto em "espaço
  completo", secador em "escova", resultado final nos últimos ~6 s). Comece cada take no trecho mais bonito (contact sheet).
- Transição **"mesclar" (igual ao CapCut)** em todas as trocas: `xfade=transition=fade:duration=0.4`, centrada no corte, e
  zoom lento 1,00 → 1,06 em cada take. Nesse formato não usa light leak.
- Depois: `limpar_voz.py` na narração, `palavras.json` (`{"palavras":[{"w","ini","fim"}]}`), destaques e
  `legendar.py base.mov --voz audio/voz_df.wav --sons ... --musica ...` com ~1 s de respiro após a última palavra.
