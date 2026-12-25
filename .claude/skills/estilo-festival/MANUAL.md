# Manual do estilo Festival

Origem: chamada do "Festinal no Society" (dezembro/2026), 29,4 s, 1080x1920, 30 qps. Valores tirados dos arquivos do projeto
(versão 3, a última entregue). Os scripts daqui foram conferidos contra ela: som idêntico e quadros visualmente iguais.
O usuário pediu duas correções (§7) e disse para **não mexer no texto**; depois da versão 3 não pediu mais nada.

## 1. A ideia
Referência: abertura de um Reels em que cada palavra fica numa profundidade diferente e a câmera avança por dentro do texto.
O vídeo alterna **destaque** (bloco 3D) nas frases que importam e **legenda normal** no resto. Toda fala tem legenda.

## 2. Ritmo e cortes
- Começa já na fala: sem "pode começar", sem ordem para o cinegrafista ("ó, vem aqui").
- Reação da galera só se somar. Brincadeira ou resposta que não se entende: corte logo no fim da palavra anterior.
- Entre um take e outro, no máximo ~0,15 s sem voz, e coberto por transição. Pessoa parada antes de falar = cortar.
- Destaques: 8 em 24,6 s de fala, de 1,5 a 3,4 s cada. A arte final fica 4,8 s.
- Imagem: ampliação lanczos, nitidez leve, contraste 1,03, saturação 1,05. Sem LUT e sem desfocar o fundo atrás das pessoas.

## 3. Destaque 3D
Cada palavra: `[texto, tempo, x, linha de base, tamanho, estilo, profundidade]`, em px de 1080x1920. Tudo em minúscula.

| Estilo | Fonte | Cor | Uso | Tamanho | Profundidade |
|---|---|---|---|---|---|
| `b` | Liberation Sans Bold, espaço −0,055em | creme `#FFF0D7` | palavras de apoio | 96–230 | 0 a 70 |
| `n` | Liberation Sans Bold, −0,06em, brilho neon | amarelo `#FFE400` | **a** palavra-chave (1 por bloco; 2 no máximo) | 150–380 | 60 a 70 |
| `g` | Instrument Serif Italic | dourado `#FFC93A` | ligação, verbo | 140–185 | −60 a −30 |
| `s` | Instrument Serif Italic | creme `#FFF0D7` | ligação | 130–140 | −30 a −20 |

- As fontes são livres (OFL) e **equivalentes** às da referência (família Helvetica + serif itálica), não as mesmas.
- **Posição:** bloco entre y 1050 e 1660, x 130 a 930 (sobra para o avanço). No chão, abaixo do rosto. Nunca sobre a fachada clara nem sobre rosto.
- Linhas bem juntas, tamanhos muito diferentes, serif encostando na linha de cima. Vizinhas na mesma linha: ~25 px de folga.
- **Entrada:** cada letra levanta (rotateX −88° → 0) em 0,2 s, com atraso sorteado de até 0,12 s, no tempo exato da palavra. 1ª palavra do vídeo em −0,12 s, para já aparecer no 1º quadro.
- **Durante:** câmera avança de −25 a +40; as palavras próximas crescem mais e desfocam até ~1 px. A imagem cresce 4,5%, o chão escurece em marinho e o neon ilumina a cena.
- **Saída:** nos últimos 0,24 s a câmera atravessa o texto (+640, desfoque até 13 px).
- Nome do evento: use o título em PNG (`"titulo": [tempo, y]`) no lugar da palavra, com o brilho prismático.

## 4. Legenda normal
Liberation Sans Bold Italic 66 px, amarelo `#FFD21F`, sombra dura 4 px, centralizada em y 1300, minúscula, 1 a 3 palavras,
entra em 0,1 s (94% → 100%). Não deixe palavra solta piscando: "finalizando no" junto, nunca "no" sozinho.

## 5. Transições e motions
- **`bola_lateral`**: bola de 1500 px atravessa girando, de 0,3 s antes a 0,32 s depois do corte.
- **`bola_camera`** (feita a pedido, para tapar o corte da brincadeira): em 0,4 s a bola sai pequena do chão, gira e cresce até tapar a tela no corte; o take novo entra a 130%, girado 5° e desfocado, e assenta em 0,5 s.
- As duas dependem do PNG de bola. Em outro tema, troque por um objeto do pack daquele evento.
- **Objeto** (bola e chuteiras): 640 px, sobe por baixo em 0,35 s e desce em 0,2 s, só quando a fala combina.
- **Seta** à mão, creme, 9 px, ligada ao que ele mostra ("essa belezinha" → troféu).
- **Arte final:** a oficial inteira, sem recriar. Clarão dourado de 0,17 s, 135% → 100% saindo do desfoque em 0,6 s, fogos uma vez, partículas a 45%, avanço de 2,5% até o fim. A última palavra termina antes de a arte entrar.

## 6. Som
- **Voz:** MossFormer2 (ClearerVoice). Comparado com o DeepFilterNet, limpou um pouco mais as pausas e manteve os agudos. Cada frase nivelada no mesmo volume, corte de grave em 80 Hz, presença em 3,5 kHz, compressão leve.
- **Silencie** (`mudo`) todo trecho sem fala útil: o limpador guarda sobra de voz de outras pessoas e sílaba cortada.
- **Trilha:** futebol de rua com palmas e metais, forte desde o 1º quadro. Voz −17,5 dB, música −25,5 dB sob a voz (~8 dB abaixo), +3 dB na galera, +7 dB na arte final. Final: −14 LUFS, pico abaixo de −1 dB.
- A trilha do original foi gerada e **não** está aqui. A regra atual do repositório é **buscar, nunca gerar** (ver `CLAUDE.md`). Pule introdução fraca com `musica.inicio`; se for curta, `musica.emenda` repete na batida.
- **Efeitos** alinhados pelo pico: neon = `impacto_2` −15 dB · entrada de bloco = `swoosh_quick` −15 · saída = `whoosh` −13 · palavra comum = `pop` −19 · título, seta e troféu = `brilho_1`/`swoosh` −15 · bola = chute −9 + `whoosh` −8 a −11 · arte = `whoosh` −8 + `impacto` −7 + fogos −13 + torcida −15.
- Onde estão: `impacto`, `pop`, `whoosh`, `swoosh_up` em `estilo-rb/assets/sons`; `impacto_2`, `brilho_1` em `estilo-serenari/assets/sons`; `swoosh_quick` em `estilo-tac/assets/sons`; `swoosh` em `estilo-colagem/assets/sons`. **Chute, torcida e fogos não estão no repositório:** busque equivalentes.

## 7. Aprovado e reprovado
| Situação | Resultado |
|---|---|
| Visual do texto (3D, neon, serif) | manter: "no texto nem mexe" |
| Resposta zoada da galera depois da pergunta | **reprovado**: cortar e cobrir com transição |
| Mini silêncio dele parado no take seguinte | **reprovado**: o take abre já na fala |
| Resto de "ó" cortado, colado na frase seguinte | **reprovado**: era sobra de voz no fim do take anterior. Olhe a energia do som nos 2 s antes de cada corte |
| Texto saindo da tela no avanço da câmera (visto antes da entrega) | corrigido: margens da §3 e `--medir` |
| Brilho passando por cima do título da arte (visto antes da entrega) | removido: desalinhava e criava um "fantasma" na letra |

## 8. Checklist
- [ ] 1º quadro com texto e música; começa na fala.
- [ ] `--medir` ok; nenhum texto sobre rosto; toda fala com legenda até a última palavra.
- [ ] Data, número e nome batendo com a arte oficial e com a fala.
- [ ] `sincronia.py voz.wav` contra a câmera, em cada bloco: desvio até ~10 ms.
- [ ] 2 s antes e depois de cada corte: sem sílaba cortada, sobra de voz ou silêncio.
- [ ] Transcrição do vídeo final com todas as frases inteiras.
- [ ] −14 LUFS, pico abaixo de −1 dB, música claramente audível.
- [ ] Quadros da transição e da arte final olhados um a um.
- [ ] Skill `revisao-final`. **O vídeo original é anterior a ela e não passou por essa trava.**

## 9. O que não está aqui
Vídeo, voz, trilha, transcrição, artes do pack e os sons de chute, torcida e fogos. O repositório é público: não os adicione.
O usuário precisa mandar o pack do evento: título, bola, objeto, brilho prismático, partículas, fogos (PNG transparente) e a arte 9:16.
Sem alguma imagem o motor pula aquele elemento; sem a bola, a transição fica só com o tranco de câmera.
Sem a arte final, tire `inicio_arte` e ponha `fim` no fim da fala, senão sobra tela vazia.
