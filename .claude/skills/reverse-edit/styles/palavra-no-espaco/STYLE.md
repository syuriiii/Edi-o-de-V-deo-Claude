# Estilo: Palavra no Espaço (texto preso à cena, câmera virtual e mundos gráficos)

Referência: https://www.instagram.com/reel/Df88tV5hVmE/ (54 s, 1080×1920, 30 fps, criador falando em inglês sobre storytelling).
Código: `remotion/src/espaco/Espaco.tsx`, composição `Espaco`, guiada por roteiro JSON (modelo: `remotion/roteiros/espaco_demo.json`).

## 1. O que faz o estilo
1. O texto **mora na cena**: fica ao lado, em volta ou atrás da pessoa e anda junto com a câmera. Não é legenda no rodapé.
2. Só **branco e amarelo**. A palavra que importa é amarela, com brilho suave.
3. Cada palavra entra **letra a letra, no tempo da fala**, com rastro de movimento. Cada uma vem de um lado.
4. **Câmera virtual** sempre andando: avança devagar e dá um pulo rápido até o próximo texto. O texto velho desfoca e sai pela borda.
5. A cada 4 a 6 s a fala dá lugar a um **mundo gráfico** (quadrinho, jornal, quadro de investigação, cena ilustrada).
6. Cenários de fala mudam (rua, mesa, sofá) e a pessoa segura um objeto: vale pedir isso ao cliente na gravação.

## 2. Fontes
| Papel | Fonte | Evidência (fontmatch) |
|---|---|---|
| fala (`pilha`, `linha`, `arco`, `selecao`, `caixa`, `pilulas`) | Inter Tight 700, tracking −0,015 em | 0,84 em "takes." (+0,02), 0,67 em "my storytelling" (−0,01) |
| título e palavras soltas (`placa`, `solto`, `faixa`) | Anton 400 | 0,60 em "LESSONS", 0,57 em "Someone to" (1º lugar nas duas) |
| manuscrito (`mao`, notas) | Reenie Beanie 400 + contorno 0,016 em | BAIXA: por glifos; a original parece a Ink Free (paga, da Microsoft) |
| cursiva (`script`) | Damion 400 | BAIXA: por glifos |
| balão de quadrinho | Permanent Marker 400 | por glifos |
| manchete do jornal | Prata 400, caixa-alta | por glifos |

Todas têm os acentos do português (conferido no arquivo). Nanum Pen, Gaegu e Edu SA não têm: não trocar por elas.

## 3. Cores medidas
Amarelo da fala `#FCDC2C` · amarelo da placa `#FCCC04` · preto `#050505` · branco `#FFFFFF` · vermelho do jornal `#E3121B` ·
quadrinho: ocre `#B0651B`, laranja `#C98A1E`, oliva `#B9C233`, creme `#D9DE96`.

## 4. Movimento (30 fps)
| O quê | Como |
|---|---|
| Letra | começa 2 q antes da fala, 6 q de duração, meio quadro entre letras, 130 px de percurso com esticada e borrão |
| Câmera | chave alcançada em ~9 q (0,3 s); entre chaves, avanço de ~2% por segundo; borrão pela velocidade |
| Texto velho | `desfoca`: 5 px e 50% de opacidade em ~10 q |
| Manuscrito | revela da esquerda para a direita em ~0,45 s, como escrito |
| Pílulas | nascem laranja, tortas e achatadas; viram brancas em 9 q; a linha chega 0,3 s antes |
| Troca `negativo` | 2 q com a imagem invertida e borrada (1,9 s, 5,2 s e 17,1 s na referência) |
| Trocas `chicote`, `zoom` | 7 a 8 q com borrão |
| Investigação, saída | fotos e notas caem, com `cai` |

## 5. Estrutura da referência
| Tempo | Cena | Texto |
|---|---|---|
| 0–1,9 | rua, corpo inteiro | palavras soltas dos lados + placa em balão **atrás da cabeça** |
| 1,9–3,5 | mesa | pilha à esquerda → pulo da câmera → "Twice" com caixa de seleção |
| 3,5–5,2 | quadrinho | pilha dentro do quadro, câmera desce |
| 5,2–6,5 | mesa | pilha ao lado do rosto |
| 6,5–8,9 | jornal P&B | manchete palavra a palavra, legenda na foto, círculo vermelho |
| 8,9–10,9 | rua | placa "nome da série" + faixa preta |
| 10,9–13,1 | detalhe (câmera, mão contra a luz) | pilha saindo da luz, manuscrito neon |
| 13,1–14,4 | rua | arco abaixo do rosto |
| 14,4–17,1 | silhueta na roda-gigante | pilha à esquerda, depois à direita, depois em cima |
| 17,1–18,1 | mesa, objeto na mão | "THE SET UP" (1ª parte) |
| 18,1–20,7 | quadrinho | dois quadros + balões com pergunta |
| 20,7–22,3 | mesa | cursiva → linha branca e amarela |
| 22,3–29 | cena ilustrada em camadas, desce para quarto escuro | manuscrito neon espalhado |
| 29–31,5 | mesa | dois arcos |
| 31,5–34,5 | sofá | linha + manuscrito (2ª parte) |
| 34,5–38,4 | quadro de investigação com o número 3 em alfinetes | uma nota por item |
| 38,4–46,8 | sofá | caixa preta, pílulas ligadas por linha, manuscrito (3ª parte) |
| 46,8–50,8 | rua | chamada: "Comment" + palavra em manuscrito grande |
| 50,8–54 | mesa | pilha + manuscrito + arco |

Fala em ~65% do tempo, mundos gráficos em ~35%. Cena média de 2,5 s. Loudness −14,2 LUFS.

**Escolha do texto:** 3 a 5 palavras → `pilha`. Frase com ritmo ou contraste → `arco`. Palavra emocional → `mao`. Nome de parte ou série → `placa` ou `caixa`.
Lista curta → `pilulas`. Uma palavra decisiva → `selecao`. Lista de problemas → `investigacao`. Frase de impacto → `jornal`. Pessoas e situações → `quadrinho`.
Não repita o mesmo tipo em duas cenas seguidas.

## 6. Fazer um vídeo novo
1. Decupar antes (skill `decupagem-profissional`) e tratar a voz. O estilo entra no vídeo já cortado.
2. `cp -r remotion ~/projetos/<nome>/` e `npm ci` lá. Mídia em `public/`, em 1080×1920 a 30 fps.
3. Transcrever por palavra (`scripts/transcribe.py`) e conferir o português à mão.
4. Texto atrás da pessoa: `bash scripts/recorte_webm.sh clipe.mp4 public/pessoa.webm` → `"recorte"` na cena e `"atras": true` no texto.
5. Escrever o roteiro: tempos em segundos do **vídeo final**; `x,y` em pixels do quadro sem zoom; `ini` = segundo de entrada do clipe.
   Voz inteira em `"voz"`; os vídeos entram sempre mudos. Em vídeo contínuo, `ini` = `de`, senão a boca sai de sincronia.
6. Conferir um quadro parado no **fim** de cada cena (é quando o zoom está maior e corta texto na borda):
   `npx remotion still src/index.ts Espaco q.jpg --frame=N --props=roteiro.json --scale=0.4`
7. `npx remotion render src/index.ts Espaco saida.mp4 --props=roteiro.json --crf=18` e depois a skill `revisao-final`.

Área visível = 1080 ÷ zoom. Com zoom 1,4, só aparecem 770 px de largura em volta do `x` da câmera.
Texto importante acima de y≈1500, fora da interface do Instagram.

## 7. Som
Whoosh em troca de cena, swoosh no pulo da câmera, pop em balão, seleção e pílula, impacto no número e na queda das fotos.
Trilha buscada pronta, conforme as regras do repositório. O `sfx_detect.py` indica trilha contínua na referência e efeitos em 1,9 s, 31,6 s, 38,5 s, 39,2 s e 43,2 s.

## 8. Não fazer
Terceira cor no texto · legenda fixa no rodapé junto com este estilo · texto em cima da boca ou dos olhos · entrada da frase inteira de uma vez ·
mais de ~5 palavras vivas por bloco · câmera parada · `negativo` em toda troca.

## 9. Lacunas
- **Rastreamento de câmera:** na referência o texto acompanha a gravação tremida. Aqui ele acompanha só a câmera virtual. Peça tripé, ou estabilize antes.
- Manuscrito e cursiva são parecidas, não idênticas (confiança baixa). Se o cliente tiver a Ink Free licenciada, basta trocar o arquivo.
- Pessoa surgindo em luz amarela (0 a 0,6 s), interrogação metálica, raio ligando palavra ao objeto e granulado de impressão do quadrinho: não reproduzidos ou simplificados.
- A curvatura de lente do quadrinho é desenhada em cada moldura, não na tela inteira.
- `camadas` (cena ilustrada) precisa de imagens separadas com fundo transparente; o fundo não pode conter o personagem.
- Os níveis dos efeitos sonoros são escolha nossa.
