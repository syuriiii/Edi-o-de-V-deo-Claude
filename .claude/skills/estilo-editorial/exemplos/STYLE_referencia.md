# Estilo: Editorial Serif Stack

Referência: reel vertical de fotógrafo/criador (fala para a câmera + motion), 41 s, 30 fps,
editado num estilo "revista": destaque em serifada itálica pesada, linhas pequenas em grotesca,
e cenas de motion sobre um papel técnico (grid + marcações "UNFOLD 2010TX").
Obs.: o arquivo original é um *antes/depois* em mockup (telefones BRUTO × EDITADO sobre fundo
bege). O que reconstruímos é só a tela EDITADO: retângulo `x234–655, y262–1010` no 720×1280.

Evidências em `evidence/` (overlays do fontmatch, strips de animação).

---

## 1. Fontes (escolhidas por fontmatch, não por olho)

| Papel | Fonte | Peso | Tracking | Evidência |
|---|---|---|---|---|
| Destaque | **Playfair Display Italic** | 800 (700–900 empatam) | **−0.075 em** | 1º lugar em "destaca" 0.72, "individual" 0.66, "diretamente" 0.70 (54 serifadas testadas) |
| Linha pequena | **Radio Canada Big** | 500 | −0.01 em | 0.53 vs 0.43 do 2º em "e fortaleça a sua marca" (52 sans) |
| Palavra pesada | **Schibsted Grotesk** | 900 | **−0.07 em** | 0.86 em "PESSOAL" (38 display pesadas) |
| Legenda simples | Radio Canada Big | 600 | 0 | — |
| Lista do bloco de notas | **Vollkorn Italic** | 500 | −0.05 em | 0.54 em "-Cabelo" (40 serifadas itálicas; Merriweather 0.53 / Crimson Pro 0.52 empatam) |
| "Aqui" (manuscrito) | **Kalam** | 400 | 0 | confiança BAIXA (0.24, traço fino penaliza) — escolhida pelos glifos A/q |
| "no estúdio!" | **Archivo Black** | 400 | 0 | 0.51 (Unbounded 0.52 descartada: é expandida) — marrom #3B2A1E |

> Correção v2: na v1 a lista estava em Caveat (manuscrita). Medindo, ela é **serifada itálica
> condensada**; só "Aqui" é manuscrito, e "no estúdio!" é grotesca pesada.

Alternativas próximas se a principal não estiver disponível: destaque → Source Serif 4 opsz60
900 italic / Alegreya 900 italic; pesada → Archivo 900 (−0.13 em) / Golos Text 900.

## 2. Tokens (canvas 1080×1920) — espelhados em `remotion/src/tokens.ts`

- Texto pequeno: **62 px constante** em todas as pilhas (medido 58–67 px).
- Destaque: largura da tinta = `clamp(0.18 + 0.055 × nº de caracteres, 0.36, 0.65) × W`, teto de 420 px de corpo.
  (medido: foto 0.40·W, destaca 0.57·W, individual 0.66·W, diretamente 0.625·W).
  Ou seja: palavra curta fica MENOR, não esticada até a largura total.
- Todos os destaques de uma mesma pilha usam o mesmo corpo (o menor).
- Centro vertical do bloco: **0.54·H** (validado por compare.py: dy = 0 em "individual").
- Palavra pesada: 0.84·W de largura.

## 3. Geometria da pilha (o "alinhamento" que faz o estilo)

```
      •reunião•                 ← linha de cima: alinhada à ESQUERDA, recuo 0.10×corpo
   individual                   ← destaque centrado pela TINTA (não pela caixa)
           com cada cliente!    ← linha de baixo: alinhada à DIREITA, recuo 0.12×corpo
```
- Escada diagonal: cima-esquerda → destaque → baixo-direita.
- **Baseline da linha de cima** = linha da altura-x do destaque − 0.07×corpo
  (ela "senta" encostada no topo das minúsculas e sobrepõe as ascendentes).
- **Linha de baixo**: topo da caixa-alta 0.01×corpo ACIMA do baseline do destaque (encaixa nas descendentes).
- Linha pequena **desvia dos obstáculos** do destaque, em ordem de tentativa:
  1. evitar tudo: hastes macias (d b h k l) + duras (t, gancho do f, pingos do i/j, acentos);
  2. se a linha começaria além de 40% do destaque → evitar só as duras;
  3. se ainda não cabe → só liberar o começo da palavra; 4. senão aceitar sobreposição.
  Exemplos da referência reproduzidos: "Se a ⎵ sua" (vão = t de foto), "Você ⎵ se" (t de destaca),
  "vai ⎵ falar" (vai depois do pingo do i, vão no t), "•reunião•" (entre os pingos dos i).
- Linha pequena logo depois de um destaque e antes de outro ("é planejada com", "que o seu
  trabalho") pendura no destaque de CIMA, alinhada à direita, e o destaque de baixo ganha +0.12×corpo.
- Duas linhas pequenas empilhadas: entrelinha = 1.0 × 62 px.

## 4. Cor e contraste

- Cena escura: texto pequeno #FFF com sombra `0 2px 8px rgba(0,0,0,.55)`; destaque com gradiente
  vertical #FFF → #E4EAEC e brilho `drop-shadow(0 0 22px rgba(255,255,255,.16))`.
- Cena clara (papel #F6F6F4 + grid 90 px rgba(0,0,0,.055)): texto #111; destaque entra cinza
  (rgb 150) e escurece até #0E0E0E enquanto desfoca → foca.
- Sobre vídeo real: escurecer o fundo atrás do bloco (vinheta radial 35–45%) — no original o
  fundo já é low-key (camiseta preta, fundo verde-petróleo escuro), por isso o contraste é alto.

## 5. Gramática de animação (30 fps)

| Elemento | Entrada | Detalhe medido nos strips |
|---|---|---|
| Palavra pequena | opacidade 0→1, blur 6→0 px, sobe 10 px, **6 f** | começa **2 f antes** da fala; uma palavra por vez |
| Destaque | blur **22→0 px**, opacidade 0→1 nos primeiros 35%, escala 1.05→1, **14 f** | "individual": 7.90→8.37 s |
| Varredura de luz | gradiente azul-gelo/branco atravessa o destaque da esq. p/ dir., **16 f**, começa 16 f após a entrada | 8.5–8.8 s (só em cena escura) |
| Destaque com 2 palavras | cada palavra entra no seu tempo ("contra" → "você!") | — |
| Scramble | letras aparecem em ordem aleatória numa janela de 15 f, 3 f cada | "automaticamente." 25.1–25.5 s |
| Palavra pesada | igual ao destaque (blur + escala) | "PESSOAL" |
| Saída da pilha | blur 0→14 + fade, **6 f**, no corte | — |
| Legenda de linha | blocos de 1–3 palavras centrados; bloco novo substitui o anterior | "Antes de qualquer" / "clique," |
| Pílula | caixa vidro escuro (rx 18, borda branca 28%), largura anima com spring entre blocos | cena de B-roll dividida |
| Transição | flash branco radial 10 f; entrada de cena clara com bloom | 29.5 s |

## 5b. Grade (grade_match.py --measure)

| Plano | Luma média | Contraste p95–p5 | Saturação | Lab a* / b* | Leitura |
|---|---|---|---|---|---|
| Fala | 9 | 49 | 46% | −1 / +1 | low-key extremo, sombras verde-petróleo (RGB 4,10,10), pele quente |
| B-roll split | 53 | 89 | **21%** | −1 / **−4** | frio e dessaturado, céu claro |
| B-roll window | 38 | 82 | 35% | +2 / **+10** | dourado/quente, vinheta forte |

B-roll novo SEMPRE passa por LUT gerado contra o plano equivalente da referência (strength 0.8).

## 5c. B-roll (classify_shots.py + frames)

| Tratamento | Quando a referência usa | Geometria | Movimento |
|---|---|---|---|
| **split** | explicação de processo ("eu entendo… oriento") | clipe no topo 0 → 0.46·H, falante embaixo, pílula de legenda na emenda | corte seco, push-in 6% |
| **window** | promessa/resultado ("retrato estratégico… merece") | janela arredondada 800×960, raio 64, vinheta interna pesada, sobre HUD escuro | fade 8 f, push-in 6% |

Frequência: 2 blocos de B-roll em 41 s (~25% do tempo), 3.5–6.7 s cada, 1–2 clipes por bloco.
Conteúdo na referência: reunião à mesa junto à janela (split) e fotógrafo com sombrinha + modelo (window).
Reconstrução v2: b1 = **o mesmo clipe de estoque que a referência usou** (achado pela busca semântica),
b2 = orientação em moodboard, b3 = fotógrafa com sombrinha, b4 = profissional confiante posando.

## 5d. Som (sfx_detect.py)
- Trilha de fundo suave: pausas ~15 dB abaixo da voz, planura 0.26 (tonal) → bed discreta, sem batida marcada.
- SFX: whoosh 5.28 s (saída da cena do card), impacto 12.96 s, **riser/impacto no corte 34.2 s** (entrada do CTA).
- Para vídeo novo: whoosh curto nas trocas de cena de motion, riser entrando no CTA, trilha piano/ambient corporativa ~−20 dB.

## 6. Ritmo / estrutura (41 s)

| Tempo | Cena | Texto |
|---|---|---|
| 0–3.0 | fala | 2 pilhas (gancho: foto / transmite) |
| 3.0–5.4 | motion: card de post + anel pontilhado + sinal de proibido | pilha no topo (0.30·H) |
| 5.4–9.5 | fala | legendas → pilha "individual" |
| 9.5–16.2 | B-roll em tela dividida | pílulas de legenda |
| 16.2–21.0 | motion: quadro laranja + bloco de notas manuscrito | checklist sincronizado com a fala |
| 21.0–23.8 | fala | pilha dupla (imagem / intenção) |
| 23.8–26.1 | papel branco com grid | pilha clara + scramble |
| 26.1–29.5 | foto em janela arredondada | 2 pilhas |
| 29.5 | flash | — |
| 29.6–32.0 | fala | 2 linhas pequenas + destaque |
| 32.0–34.2 | papel branco com arcos | linha + PESSOAL |
| 34.2–36.6 | fala + CTA | legenda + botão "Clique no botão abaixo!" com brilho |
| 36.6–41.2 | fala → fade preto | legendas → pilha final |

Padrão: **uma pilha por frase de impacto**, legendas simples nas frases de transição,
uma cena de motion a cada ~5–7 s, alternando escuro/claro para dar respiro.

## 7. Não fazer
- Não centralizar a linha pequena sobre o destaque (mata a escada diagonal).
- Não esticar palavras curtas até a largura total (foto ≠ individual em tamanho).
- Não usar tracking 0 no destaque: a serifada fica "solta"; o estilo é colado (−0.075 em).
- Não deixar pingo de i/acento cair em cima da primeira letra da linha pequena.
- Não animar tudo junto: palavras pequenas entram uma a uma; o destaque é o momento.
- Não usar sombra pesada no destaque escuro: só um brilho leve + varredura.

## 8. Lacunas (relatório)
Fechadas na v2:
- ✅ B-roll real, escolhido por busca semântica + verificação visual, com LUT da referência e reenquadramento no sujeito.
- ✅ Fontes da cena do bloco de notas medidas (lista, "Aqui", "no estúdio!").
- ✅ Grade medido por tipo de plano; som analisado (trilha + 3 SFX).
- ✅ Card de post com retrato real do banco (`/v1/resources`), cinza + pixelado em blocos de ~1/14 da largura, glow branco forte, anel e sinal com brilho.
Ainda abertas:
- ⚠️ "Aqui": fonte manuscrita com confiança baixa (o original pode ser letra desenhada à mão).
- ⚠️ Ícones HUD (globo, números, letreiro "UNFOLD 2010TX") redesenhados à mão (posições/tamanhos aproximados).
- ⚠️ Planos de fala ficam pretos no exemplo (não temos o vídeo do falante); com vídeo, aplicar LUT da fala.
