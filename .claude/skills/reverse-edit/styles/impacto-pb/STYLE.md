# Estilo: impacto-pb (fala + preto e branco que vira do avesso)

Referência: vídeo "Pressure" enviado pelo usuário em 29/12/2026 (27,7 s, 960×720 = 4:3, 30 fps, inglês).
Código: `remotion/src/impacto/Impacto.tsx` (composição `Impacto`), guiado por roteiro JSON. Sai em 4:3, 9:16, 16:9 ou 1:1.
Exemplo de sintaxe (não de estrutura): `remotion/roteiros/impacto-exemplo.py` = a referência reconstruída; `impacto-boxe.py` = exemplo próprio em 9:16.

## 0. Em uma frase
Uma fala curta e forte vira texto Helvetica pesado no centro; **nada tem animação de entrada, tudo aparece seco num quadro**;
a energia vem do fundo trocando preto ↔ branco na virada da frase, com golpe grave no mesmo instante.

**Fixo:** uma fonte só · só preto, branco e fotos escuras · texto no centro · entrada seca palavra por palavra · golpe grave na virada de fundo · respiros sem fala.
**Muda pelo roteiro:** quais cenas usar, a ordem, onde estoura a palavra gigante, onde fica o silêncio. Não repita a sequência da seção 5.

## 1. Fonte (medida palavra por palavra)
- Original: família **Helvetica pesada, corte Display** (ponto e pingo do i quadrados, R de perna reta, letras quase encostando). Provável Helvetica Now Display ou Neue Haas Bold; **identificada pelos glifos, não confirmada**. É paga.
- Usamos **TeX Gyre Heros Bold** (Helvetica livre) + contorno de 0,012 em. Sobreposição em palavras isoladas: PRESSURE 0,90 · BAD 0,89 · need 0,93 · relax 0,90 · bored 0,87 · kill 0,85 · chill 0,80 · thing. 0,79.
- Alternativas próximas: Creato Display ExtraBold, Inter Display Bold (as duas têm pingo redondo). Se o usuário tiver a licença da Helvetica Now Display Bold, troque o arquivo.
- Espaço entre letras: −0,043 em (frase), −0,03 (pequeno), −0,037 (CAIXA ALTA). Em CapCut/Premiere equivale a tracking perto de −40.
- "NO" parece outra fonte (Geist deu 0,96, Inter Tight 0,94, Heros 0,93); mantida a Heros para ter uma fonte só.

| `tam` | px em 720 de altura | % da altura | Uso |
|---|---|---|---|
| `p` | 38 | 5,3% | frase calma, sem ênfase |
| `m` | 56 | 7,8% | frase principal |
| `g` | 91 | 12,6% | 1 palavra sobre o mosaico |
| `gg` | 103, entrelinha 1,0 | 14,3% | 2 palavras empilhadas, mesma largura |
| `xg` | 152 | 21% | a palavra do impacto |
| `estouro` | 17× | maior que a tela | 2 quadros antes de assentar pequena |

Tudo minúsculo na fala; CAIXA ALTA só na palavra-chave. Pontuação quase nenhuma: ponto só no fim da ideia, aspas na frase dos outros.

## 2. Cor
- Preto `#000000`, branco `#FCFCFC`, texto `#FFFFFF`. **Nenhuma cor de destaque.** A única cor vem das fotos (tela azulada, abajur laranja).
- **Texto em modo de mesclagem Diferença** (Difference): em cima da pele fica azulado, em cima da tela ganha manchas claras, em cima do branco vira preto sozinho.
  Exceção: `PRESSURE` no mosaico é branco normal com sombra suave (`sombra: true`).
- Fotos escurecidas: a mesma foto aparece clara no cartão e escura no mosaico, com ~43% do brilho (**escurecer ~58%**). Nas cenas escuras o ponto mais claro fica em 67 a 86 de 255, por isso o texto salta.
  Saturação cai de ~89 no cartão para 21 a 35 na rajada: use `pb` 0,6 a 0,7 ali.
- A pessoa falando **não** é escurecida: cor de cinema, fundo quente desfocado, sombras esverdeadas.

## 3. Movimento e transições (30 fps)
| O quê | Medida |
|---|---|
| Palavra | aparece pronta em **1 quadro**, já no lugar final da frase (a linha é centrada pela frase inteira, as palavras vão preenchendo). Zero fade, zero escala |
| Troca de cena | corte seco em quase tudo |
| `estrobo` | 4 quadros alternando normal/negativo, depois fica (preto → branco em 9,27 s) |
| `estrobo-giro` | o mesmo + a foto chega ampliada, girada e borrada e assenta em 4 quadros (3,40 s). O negativo é a cena inteira invertida |
| `mosaico` | 1 foto a cada **8 a 9 quadros**; central 50×50%, laterais 25×25%, embaixo 2 de 50×50%; a palavra fica parada por cima; a última entra 2 quadros antes do corte |
| `rajada` | **6 fotos, 8 quadros cada**, sem texto, na batida |
| Preto ↔ branco | troca no meio da frase: "is not a **bad**" (branco) → "**bad thing.**" (preto); "relax" preto → "chill" branco |
| `estouro` | palavra gigante cortada pela borda por 2 quadros → pequena no centro |
| Frase que atravessa o corte | "being bored will kill" sobre a foto → branco e "you." no mesmo lugar |
| Fotos | paradas (≤0,3% de zoom); só pequenos reflexos ou luzes se mexem. Uma é vídeo de câmera na mão, +2,9% em 2,4 s |
| Final | texto parado ~2,6 s no branco, depois tudo escurece em ~1,75 s junto com a música |

**Cuidado:** o estrobo pisca a tela toda a 15 vezes por segundo e pode fazer mal a quem tem epilepsia fotossensível. No máximo 2 por vídeo, longe um do outro; em anúncio, igreja ou público amplo use `piscas: 1` ou corte seco.

## 4. Som
- Voz seca, à frente. Trilha: um tom contínuo, grave e tenso, sem batida, quase ausente no 1º plano e entrando depois da 1ª frase.
- **Golpe grave (<90 Hz, +15 a +30 dB) em cada virada grande**: 1,7 · 3,5 · 8,3 · 12,3 · 16,4 · 20,6 · 23,0 s. São as entradas do mosaico, do giro, do preto, da rajada, do preto, da palavra gigante e do branco final. Nem toda cena ganha golpe: 7 em 28 s.
- O golpe maior (20,6 s) vem **antes** da palavra "NO" (21,0 s): o som anuncia, a imagem responde.
- Quase silêncio logo antes do golpe (12,2 s cai a −33 dB). Sem esse buraco o golpe perde força.
- Ataques agudos curtos a cada ~0,28 s de 1,7 a 3,4 s (tipo clique de câmera), junto das fotos do mosaico.
- Volume final −14 LUFS. Sons: skill `efeitos-sonoros` (`riser_hit`, impacto, clique) ou `scripts/audio_search.py sfx "deep cinematic boom"`. Música: buscar pronta, "dark ambient drone tension".

## 5. Estrutura da referência (exemplo, não receita)
| s | Cena | Texto |
|---|---|---|
| 0,0 | pessoa falando | your brain needs pressure (`m`) |
| 1,7 | mosaico no preto | PRESSURE (`g`) |
| 3,4 | giro + estrobo → costas e monitores | it needs (`p`) → CONSTANT / PRESSURE (`gg`) |
| 5,9 | cartão 16:9 no branco (56% da largura) | "stress" colado em cima à esquerda, "pressure" embaixo à direita |
| 7,6 | branco → 8,3 preto | is not a bad → bad thing. |
| 9,3 | estrobo → branco | we have this thing · where we feel like (`p`) |
| 11,1 | mãos no teclado | like stress is → **BAD** (`xg`) |
| 12,4 | rajada de 6 fotos | sem texto |
| 14,0 / 15,0 | preto / branco | you need to relax / you need to chill |
| 16,5 | preto, 0,5 s vazio | "stress will kill you" |
| 18,2 | homem curvado, 2,5 s | sem texto: respiro |
| 20,7 | preto vazio → 21,0 | **NO** gigante → pequeno |
| 21,6 | foto escura → 23,0 branco | being bored will kill **you.** |
| 25,9 | escurece até o preto | |

O gancho é a pessoa falando só 1,7 s: **o rosto não volta mais**. Dali em diante são fotos do mesmo personagem (mesma roupa, mesma mesa) em ângulos diferentes; é isso que dá cara de filme.
Fala de só ~40 palavras em 23 s: as pausas foram abertas de propósito para a música e as imagens.

## 6. Como fazer um vídeo novo
1. Escolha uma frase de 15 a 30 s com **virada** ("todo mundo diz X. Não. Y."). Transcreva com `scripts/transcribe.py` (`IDIOMA=pt`).
2. **Abra as pausas** no áudio: 0,8 a 2,5 s antes da virada e depois da frase forte.
3. Separe 10 a 14 fotos ou vídeos **da mesma pessoa no mesmo ambiente**, com pouca luz, mostrando o que a frase diz. Primeiro o material do cliente, depois `broll-viral`.
4. Marque no roteiro: palavra-chave (CAIXA ALTA), virada (troca de fundo), frase dos outros (aspas), respiro (imagem sem texto).
5. Copie `remotion/` para `~/projetos/<nome>/`, `npm i`, mídia em `public/<nome>/`; escreva o roteiro e olhe quadros antes de renderizar.
6. `npx remotion render src/index.ts Impacto saida.mp4 --props=roteiro.json --crf=16`; golpes em `sfx`; skill `revisao-final`.

Fazendo à mão (CapCut/Premiere): texto sem animação, mesclagem Diferença, uma camada por palavra ou recorte no tempo; camada preta a ~58% sobre a foto; negativo = efeito Inverter por 1 quadro, alternado.
No 9:16 o texto fica 50% maior em relação à largura e nunca passa de 88% dela. Pele ou roupa clara atrás do texto: `escuro` 0,68 a 0,72. Imagem clara demais atrás do texto deixa a Diferença cinza: escureça mais.

## 7. Não fazer
Fade, pop, bounce ou slide no texto · cor de destaque · legenda embaixo · emoji ou ícone · foto clara de tela cheia · zoom chamativo · música com batida animada · golpe em todo corte · copiar as fotos, a voz ou a trilha da referência.

## 8. Lacunas
- Fonte original não confirmada; a livre é um pouco menos larga nas letras. Frases inteiras ficam a 0–7 px (de 960) da posição original, mas a sobreposição das letras é só 0,36 a 0,77, porque os desenhos e os espaços diferem.
- Giro borrado imitado com 6 cópias; o desfoque original é mais suave e um pouco mais forte no 1º quadro.
- Som descrito por medição do áudio misturado (voz, trilha e efeitos não foram separados). O tipo exato de cada efeito é interpretação, e ainda não há pacote de sons próprio deste estilo.
- Exemplo próprio feito em 9:16 (15 s, boxe, vídeos livres do Mixkit, português): todas as cenas menos o `cartao`, testado à parte. Foi sem voz e sem música; falta um vídeo completo com fala real.
- Golpe usado no exemplo: `ominous_boom_phone_mid` da `efeitos-sonoros` (os outros "boom" somem no celular: quase tudo abaixo de 250 Hz). Falta o usuário aprovar o som.
- Vídeos do exemplo (Mixkit, licença "Free" conferida em 29/12/2026): 4596, 40962, 40276, 40948, 52317.
