# Manual — estilo Carol (v3, aprovado em cima da REFERÊNCIA do Drive + pedidos da cliente)

> **v3 (12/2026) — o que a Carol pediu e vale daqui pra frente:**
> - **SEM telas cheias com escrita e SEM cards** ("no meu perfil não uso essas telas entrando com escrita").
> - **Tela dividida com as DUAS pessoas**: foto(s) do assunto em cima, quem fala embaixo ("tem que aparecer eu e ela").
> - Destaque **estilo Ingrid** (Creato ExtraBold + Garamond Bold Italic, abaixo dela) em alguns momentos, no lugar do destaque branco.
> - **Transição com som em toda troca de take.** Cortes medidos pelo som (nenhum fim de palavra cortado). Final com respiro REAL, nunca congelado.
> - **Gancho**: a tela dividida entra na 1ª frase sobre o assunto (no 1º vídeo, em "mudou seu cabelo", depois de 1,3 s com ela em tela cheia + destaque do nome; a cliente preferiu assim a começar já dividido) e o vídeo começa JÁ FALANDO (nada de silêncio inicial: cortar até ~0,08 s antes da 1ª sílaba, medido pelo som).
> - Zoom pedido pela cliente num take = zoom ANIMADO e forte (1.0→1.4 no take inteiro, easing sin), não o empurrão sutil.
> - Foto de terceiro: usar a que a cliente mandar/confirmar; foto da imprensa abaixo de ~1000 px fica "sem qualidade" no vídeo (ela conhece o visual "atual" melhor que a imprensa). Na dúvida, perguntar antes.
> - Fim de fala antes de troca de take: deixar ~0,5 s de folga (ela sentiu corte com 0,15 s).
> - Entrega em **qualidade máxima**: master 4K (2160×3840) + versão 1080, num .zip só.

Referência: Reel vertical 107 s (talking head + motion em tela branca). Medido com a skill reverse-edit
(contact sheets, strips, fontmatch, sfx_detect). Primeiro vídeo feito: "Virgínia mudou o cabelo" (62 s).

## 1. Fontes (fontmatch contra Creato Display, todos os pesos)
| Papel | Fonte | Peso | Tracking | Evidência |
|---|---|---|---|---|
| Destaque vermelho (lateral, tela cheia, rótulo de card) | Creato Display | **Medium 500** | −0.04 em | IoU 0.76 "COM", 0.72 "ANOS", 0.71 "INCERTEZA", 0.66 "AQUELA" (Bold 2º lugar) |
| Legenda pequena branca | Creato Display | **Medium 500** | −0.02 em | IoU 0.51 "foi essa frase" (Bold 0.52 empata; Regular < 0.46) — confiança média, texto de 18 px na ref |

Não usar Regular nem Bold nesses papéis. Tudo em CAIXA ALTA no vermelho; legenda branca sempre minúscula.

## 2. Tokens (1080×1920)
- Vermelho `#E31414` (medido 229,18,12) só em telas cheias brancas e rótulos de card. Destaques laterais = branco puro com sombra suave.
- Legenda branca 40 px, sombra `0 2px 10px rgba(0,0,0,.55)` (fundos claros de céu/parede).
- Destaque lateral 54 px, line-height 0.98, sombra leve `0 2px 12px rgba(0,0,0,.28)`.
- Tela cheia 138 px, line-height 0.88, halo `0 0 40px rgba(227,20,20,.14)`, centralizado.
- Rótulo de card 48 px; tags ANTES/AGORA 40 px.

## 3. Gramática
- **Posição FIXA** (aprovado na v2): cada texto fica parado numa composição que funcione do começo ao fim da sua
  duração — NÃO segue o rosto quadro a quadro. Fica ao lado do rosto, na altura dos olhos, sem cobrir o rosto.
  O texto é filho da camada de vídeo com zoom: acompanha o zoom junto com a pessoa, naturalmente.
  Motor `place()` do Edit.tsx: amostra a duração do item, une as caixas do rosto, testa lado → lado reduzido
  (até −15%) → acima/abaixo da cabeça → menor; tudo dentro das margens seguras (x 64 px, topo 170, base 330).
  Se não cabe de um lado, troca de lado — nunca sai da margem.
- **Linhas explícitas** no plan.ts (sem quebra automática), alinhadas pela borda que encosta no rosto.
- **Lados**: padrão à esquerda; trocar para a direita em pares/contrastes ("ACERTOU" esq. + "OU ERROU?" dir.,
  "NÃO PRA REELS" + "OU TIKTOK" na ref) e quando houver reflexo/objeto do lado esquerdo.
- **Legenda branca**: trechos de 2–4 palavras, trocam seco a cada trecho (não acumulam).
- **Destaque BRANCO** em caixa alta (cliente pediu na v2: tirar o vermelho dos destaques laterais): palavra-chave/número. Linhas entram uma a uma no tempo da fala:
  `stack` (empilhado) ou `stair` (escada, +56 px por linha — "3 / MIL / CLIENTES"). Prefira palavras curtas na escada.
- ~~Tela cheia branca~~ e ~~card de foto em fundo branco~~: **removidos na v3 a pedido da cliente.** Não usar.
- **Tela dividida** (`SPLITS` no plan.ts): metade de cima = foto(s) (1 foto inteira ou 2 lado a lado com tags
  ANTES/AGORA), metade de baixo = quem está falando, aproximado 1.22× com o rosto a 42% da metade, empurrão 1.22→1.26.
  Foto entra com "flash" de câmera (branco 0.85→0 em 4 quadros, escala 1.08→1) + som de câmera. Rótulo branco
  Creato Medium 60 px centralizado na emenda, troca a cada trecho falado (pop). Usar quando a fala cita alguém/algo
  que dá pra mostrar (1º vídeo: antes × agora da Virgínia no gancho; "o loiro Virgínia?" com foto ATUAL dela).
  Foto de pessoa pública que a cliente não mandou: buscar na imprensa (visual atual, alta resolução, sem marca d'água,
  diferente das que já estão no vídeo).
- **Destaque estilo Ingrid** (`IGS`): em ~5 momentos fortes (pergunta, conclusão, data, frase-resumo), no lugar do
  destaque branco. Linha C = Creato Display ExtraBold 87 px (letras surgem uma a uma em ordem aleatória, 0–0,30 s);
  linha G = Apple Garamond Bold Italic 117 px (vem do desfoque, de baixo pra cima, 0,42 s). Linhas coladas,
  centralizado, bloco em y≈1250 (abaixo do rosto, no peito/colo), sombra 3D em 4 camadas, sai com fade 0,1 s.
  A palavra emocional vai na Garamond ("E divide / *opiniões?*", "2027 / *tá batendo na porta*").
  Fonte Garamond: `../estilo-ingrid-villarraso/fontes/AppleGaramond-BoldItalic.ttf` (proprietária; a Carol usa a mesma do CapCut).
  A legenda branca some enquanto ele está na tela.
- **Transição de take** (`TRANS`): em toda troca de arquivo, 0,22 s de entrada (escala 1.12→1 + desfoque 10→0) com
  whoosh (`estilo-tac/assets/sons/swoosh_quick.mp3`, −12 dB, 0,12 s antes do corte).
- **Zoom SUAVE** (cliente pediu na v2): punch-in seco leve (~1.15) nas palavras de destaque e zoom de
  **continuidade** bem lento (1.0→1.04–1.08, easing sin) em falas mais longas e entradas (porta). Entrada de texto:
  pop de 3 quadros (0.9→1.03→1).
- Proporção v3 (64 s): 2 telas divididas, 5 destaques Ingrid, ~17 destaques brancos, legenda branca no resto.

## 4. Som
- Referência tem trilha de fundo (nível nas pausas −10 dB vs fala, tonal) e nenhum SFX audível; a cliente pediu SFX:
  - 1ª linha de cada destaque = **câmera** (`assets/sons/camera.wav`, −9 dB); linhas seguintes = pop (−12 dB);
  - foto entrando na tela dividida = câmera (−6 dB); troca de rótulo = pop (−13 dB);
  - destaque Ingrid: linha Creato = `click.mp3` (−6 dB), linha Garamond = `pop_whoosh.mp3` (−7 dB) (sons da skill Ingrid);
  - troca de take = whoosh (−12 dB).
- Trilha começa cheia no 1º quadro, −17 dB, ducking leve (sidechain 3:1) sob a voz, fade de 1.2 s no respiro final.
  Banco usado: FreePD (domínio público, archive.org/details/freepd) — "Chill Beat" no 1º vídeo.
  (A chave do Magnific estava inválida em 12/2026.)
- Loudness final −14 LUFS, voz limpa (DeepFilterNet do fluxo-rápido).

## 5. Decupagem
- Sai: contagem "1, 2, 3", falso começo, erro de fala (cortar na retomada certa), mini-silêncios
  (`--max-pausa 0.25 --respiro 0.10`). Ordem = ordem de gravação, salvo roteiro.
- Conferir por energia (RMS) o FIM de cada trecho e a saída de cada motion: nenhuma palavra cortada no final
  (ex.: "Virgínia?" cortada na v1). Tirar pose parada/travada no início de take e pausas longas dentro da frase
  (a "travada" em "acertou" na v1).
- **Fim de corte pelo SOM, não pela transcrição**: o Whisper marca o fim da palavra cedo (ex.: "por|ta" — o silêncio
  do "t" foi lido como fim e o "-ta" ficou de fora). Medir RMS em janelas de 20 ms depois do fim: só cortar quando a voz
  cai ao ruído de fundo, +0,06–0,1 s de folga. Conferir também o COMEÇO (o "V" de "Virgínia" estava cortado).
  Usar clipes explícitos `{"arq","ini","fim","exato":true}` para tudo, depois de medir.
- **Final**: o último clipe vai até o fim do take (respiro real de ~1,2 s, música em fade). Nunca congelar quadro.
- Pessoas convidadas (ex.: a moça loira dos takes "quem fez o loiro?") ficam no vídeo.

## 6. Lacunas
- Peso da legenda branca: confiança média (texto muito pequeno na ref).
- Animação de entrada da ref é praticamente seca; o pop de 3 quadros é escolha nossa para dar dinamismo.
- SFX não existem na referência (pedido da cliente).

## 7. Qualidade máxima (entrega)
- `converter_hdr.py brutos/*.MOV --saida sdr4k --resolucao 2160x3840 --crf 12` (os MOV do iPhone são 4K).
- Decupagem/análise/rosto em 1080 (rápido); depois `renderizar.py cortes4k.json` (config `formato: original`) com
  `frases4k.json` apontando para `sdr4k/` → `final/decupado4k.mp4` (mesma EDL).
- Remotion: `--scale=2 --crf=12 --jpeg-quality=100 --x264-preset=slow --color-space=bt709` com o decupado 4K em `public/`.
- Mixar (`scripts/mixar.py`, vídeo copiado) → master 4K; versão 1080 = lanczos, x264 slow CRF 14, BT.709.
- Entregar as duas num **.zip** (se passar do limite de envio, zip dividido em partes).
