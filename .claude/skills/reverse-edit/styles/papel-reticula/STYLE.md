# Estilo: Papel + Retícula (colagem editorial P&B com mostarda)

Referência: reel de 17 s, 30 fps, narração + motion, **sem ninguém falando para a câmera**. O arquivo original vem num
mockup (moldura "Comment CLAUDE"); a edição de verdade é a tela `x124–594, y216–1051` do 720×1280 (a base cobre o que passa de y≈1030).
Código: `remotion/src/papel/Papel.tsx` (composição `Papel`), guiado por um roteiro JSON (`remotion/roteiros/exemplo.json`).

## 1. O que faz o estilo
1. Papel claro liso com **retícula de impressão por cima de TUDO** (texto, foto, caixa).
2. **Uma só cor**: mostarda. O resto é preto e branco, inclusive as fotos.
3. Título de 2–3 linhas coladas: **serifada fina pequena** → **sans pesada** com a palavra-chave em mostarda (letra ou caixa).
4. Fotos **recortadas sem fundo**, grandes, sangrando pela borda + muito vazio.
5. Parágrafos minúsculos justificados: textura de revista, não é para ler.
6. Câmera que **nunca para**: entra rápido e desacelera, com parallax entre camadas.

## 2. Fontes (fontmatch.py)
| Papel (`papel`) | Fonte | Tracking final | Evidência |
|---|---|---|---|
| `hero` (palavra-chave) | Inter Tight 700 | −0.012 em (−0.035 a −0.085 quando a palavra é "esmagada") | Inter Tight 1º lugar, 0.86 em "wolf pack" |
| `linha` (2ª linha) | Inter 600 | −0.065 em | Inter 0.78 em "didn't just fool the" (empate técnico no topo, 0.78) |
| `serif` (linha fina) | Tinos 400 (métrica da Times New Roman) | −0.045 em | 0.38/0.49, confiança BAIXA (traço fino + retícula); escolhida pelos glifos |
| `caps` (frase sem destaque grande) | Inter 400, caixa-alta | −0.095 em | família por coerência com `linha`; o score puro dava Golos/Roboto |
| parágrafo | Inter 500, 17–22 px, entrelinha 1.12, justificado | −0.045 em | por glifos |
| rótulo ("LONG ISLAND 1989") | Archivo 900, 29 px | 0 | por glifos |

## 3. Tokens (1080×1920; 1 px da referência = 2,298 px)
- Papel `#F4F6F3` antes da retícula (média final ≈ 228,230,227) · tinta `#161816` · mostarda `#B08420` (média final ≈ 168,131,46).
- Retícula: linhas alternadas, **período 7,35 px** (3,2 px medidos por FFT), ponto preto 36% + brilho branco diagonal. Some enquanto a cena está desfocada.
- Margem esquerda ≈ 105–115 px. Título começa em ≈ 0,09·H (cenas com foto grande) ou ≈ 0,31·H (cena com bloco central).
- Corpos: serif 45–60 px · linha 50–60 · hero 80–145 · caps 60.
- Linhas do título **encostadas** (sem respiro). Caixa: altura 0,93 × corpo, padding lateral ~0,05 em.

## 4. Movimento (30 fps)
| O quê | Como |
|---|---|
| Câmera | escala e deslocamento de cada camada voltam a zero por `exp(−t/0,6 s)`; medido 120→31→0 px entre 0,4/1,2/2,1 s. Foto anda ~3× mais que o texto |
| Entrada `foco` | borrão forte → nítido em ~7 quadros |
| Saída `foco` | encolhe ~9% e borra nos últimos 4–9 quadros |
| Palavra | aparece por opacidade (8 q), cinza → cor, no tempo da fala |
| Tracking | **entra solto (+0,055 em) e fecha** com a cena |
| Caixa mostarda | abre da esquerda (12 q); variante `"abre":"centro"` |
| Barra vertical | cresce junto com o título |
| Formas (quadrado, asteriscos) | giram devagar o tempo todo |
| `pisca` | troca seca de imagem a cada 3–6 q (positivo/negativo, objetos do mesmo tema) |
| `blocos` | 2–3 retângulos brancos piscam sobre a foto nos primeiros ~10 q |
| Transição `zoom` | borrão radial com franja azul/laranja; **1 vez no vídeo**, na virada |
| Saída `dissolve` | some em manchas, ~4 q |
| Última palavra | sozinha, centralizada, letra a letra (`"letras": true`) |

## 5. Estrutura (17 s, 9 cenas, ~1,9 s cada)
| Tempo | Composição |
|---|---|
| 0–2,4 | perfil recortado + quadrado + asterisco + rótulo; título com caixa |
| 2,4–4,9 | objeto recortado + busto; caixa grande + parágrafo |
| 4,9–6,9 | barra + título com hero em letra; foto retangular + recorte |
| 6,9 | transição radial |
| 7,0–9,4 | colagem: painel, círculo, 2 `pisca`, 2 parágrafos |
| 9,4–11,3 | bloco central: `pisca` com sombra + parágrafo centralizado |
| 11,3–13,0 | 2 faixas horizontais (close nos olhos + ambiente) |
| 13,0–14,5 | recorte pequeno no meio + 1 frase em caps → dissolve |
| 14,6–15,9 | foto em `card` 3D com sombra longa + `blocos` |
| 16,0–17 | uma palavra sozinha |

Ritmo: composições cheias no começo, cada vez mais vazias até a palavra final. Sempre 1 destaque mostarda por cena.

## 6. Como fazer um vídeo novo
1. Precisa de: narração (áudio) + 6–12 fotos **do cliente** (regra do repositório: não buscar B-roll no Magnific). Instalar: `bash instalar.sh`.
2. Copiar `remotion/` para `~/projetos/<nome>/` e rodar `npm i` lá (mídia e render nunca vão pro Git).
3. Transcrever (`scripts/transcribe.py`) e dividir em cenas de 1,3–2,5 s, uma ideia por cena.
4. Recortar as fotos sobre **branco puro** (jpg serve: entram em `multiply`); retangulares usam `"solido": true` ou `"card": 17`.
5. Escrever o roteiro JSON a partir de `roteiros/exemplo.json`. `at` = tempo da fala; o motor já adianta 3 quadros.
6. `npx remotion render src/index.ts Papel saida.mp4 --props=roteiro.json --crf=18`
7. Música audível sob a voz, escolhida pelo tema (`musica`, `musicaVol`); efeitos em `sfx` (whoosh na transição radial, clique nas caixas).
8. Conferir 1 quadro parado de cada cena + as entradas quadro a quadro.

## 7. Não fazer
- Segunda cor, foto colorida, sombra em texto. · Título centralizado (só a frase em caps e a palavra final).
- Dar respiro entre as linhas do título. · Recorte com fundo cinza (vira um quadro visível no `multiply`).
- Fusão no `pisca` (é troca seca). · Mais de uma transição radial por vídeo.

## 8. Lacunas
- Serifada com confiança baixa: a referência é pequena e tem retícula por cima.
- Som: `sfx_detect.py` não isolou nenhum efeito (a narração cobre quase tudo). Os sons sugeridos no item 7 são escolha nossa, não cópia.
- Franjas de cor da transição radial são aproximadas; o parágrafo da referência também fecha o tracking, o nosso não.
