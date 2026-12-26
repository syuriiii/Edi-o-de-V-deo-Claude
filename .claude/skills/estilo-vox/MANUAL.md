# Manual do estilo Vox

Fonte: engenharia reversa de um Reel de 14 s enviado em 22/12/2026 (narração "Claude made this whole Vox animation"). O demo
`santos_dumont.py` reproduz a mesma gramática com outro tema. "Voz" no pedido original queria dizer **Vox**.

## 1. O que a referência faz (medido)
| Tempo | Fala | Tela |
|---|---|---|
| 0,0–2,7 | "made this whole Vox animation" | Câmera **recua**; icebergs abrem para os lados; CLAUDE sobe por trás (0,5–1,0 s); tira de papel digita a frase; pássaros, nuvens, chave pendurada |
| 2,7–5,9 | "it finds the pictures" | Câmera **mergulha** atravessando o título; o dia vira noite; lua com facho de luz no navio |
| 5,9–8,7 | "builds every scene" | **Cipreste gigante varre** a tela; homem P&B na frente do título SCENE; "builds every" escrito à mão; papel antigo entra de lado; bilhete com checklist marcando no ritmo |
| 8,7–10,7 | "a video like this" | **Castanheira varre**; céu P&B; MOTION atrás do navio; etiqueta seguindo o navio com número mudando |
| 10,7–14 | "The skill is in my profile" | **Jornal sobe por baixo** em close; câmera recua; sublinhado vermelho; câmera **desce a mesa** até o notebook com barra de progresso |

Ritmo: 14 s, 4 cenas, nenhum corte seco, algo novo a cada 0,3 a 0,8 s. -14,5 LUFS.
A moldura de editor com BEFORE/AFTER da referência é só a embalagem do post, não o estilo. Não está no motor; faça só se pedirem.

## 2. Identidade
- Vermelho `#B2002E` em tudo que é ênfase. Fundos: azul papel (dia), azul-marinho (noite), cinza P&B (drama), creme (jornal).
- **Título**: Anton esticada na vertical, 60–90% da largura, tinta gasta (pontinhos e vincos). Fica **atrás** do herói, coberto em até 1/3, sempre legível.
- Manuscrito: Mrs Saint Delafield, pequeno, acima do título. Papel/bilhete/etiqueta: Courier Prime Bold.
- Fotos de época: P&B ou cor de fotocromo sobre cenário colorido. **Borda de papel** de 7–14 px (22 na árvore da transição) e sombra curta.
- Grão de papel e vinheta em tudo; tremor mínimo (0,1–0,25°) a 8 qps para o papel parecer vivo.

## 3. Receita de cena
Fundo (d 4–5) → nuvens/lua (3–4,5) → título (≈2) → cenário médio (1,2–1,7) → herói (1) → papel com informação (≈0,9) → moldura desfocada (≈0,6).
Sem legenda corrida: as palavras-chave **são** o título. Uma palavra por título (ou nome em 2 linhas).

## 4. Movimento
- Entra com `sai` (rápido e assenta) ou `mola` (passa um pouco e volta), em 0,3–0,6 s, começando ~0,05 s antes da palavra.
- Depois de entrar nada congela: câmera deriva devagar o tempo todo.
- Transições (alterne): mergulho no título com fusão · árvore varrendo (cena velha à esquerda, nova à direita) · papel subindo · câmera descendo a mesa.
- Detalhes que dão vida: número contando na etiqueta, checkbox marcando na sílaba, frase digitada, sublinhado riscado.
- Final: último quadro parado e legível por ≥1 s depois da fala.

- Transição de primeiro plano combina com o assunto: árvore na viagem, relógio gigante girando para trás em "lembra de quando...".
- Pan lateral até outro painel: a câmera anda X, então cada camada do painel fica em `X/d + posição` (d = profundidade). Sem isso o título sai cortado.
- Título nunca tapa o rosto: se a cabeça está em cima, o título vai para baixo. Vermelho pede fundo claro ou creme; no azul-escuro use um vermelho mais aceso.

## 5. Motor (`vox.py`)
- `Camada(img, x, y, d, rot, esc, alfa, ini, fim, escreve, tremor, fixa, modo, foco)`: x,y = onde aparece com a câmera neutra; valores aceitam `kf((t,v),(t,v,curva))`.
- `Cena(camadas, cam=kf((t,(x,y,z,rot))), foco, abertura)`: z>0 entra na cena; camada com `d - z < 0,3` some ao passar pela câmera.
- `titulo, recorte, sombra, rasgado, texto, colar, girar, pb, cor, largura, maior_pedaco`: tudo em RGBA.
- Título sempre com `foco=False` (o desfoque de profundidade borra letra). Borrão de movimento é automático.

## 6. Som
- Voz -14 LUFS; **música nunca baixa**: 9 dB abaixo da voz, sem ducking (`musica_abaixo_db`). Trilha escolhida pelo tema.
- BPM escolhido para o compasso cair nas trocas de cena (no demo, 123 BPM = cenas em 3,9 s e 7,8 s).
- Som em cada entrada: whoosh na transição, impacto quando o título assenta, clique no checkbox/digitação, pop no papel.

- Trilha calma some entre as frases: nivele com compressor (a `trilha_reflexiva.py` já faz) e use `musica_abaixo_db` 6. Confira o nível nas pausas da fala (perto de 7 dB abaixo da voz).

## 7. Imagens
- **Vídeo de fé (pedido do cliente): nada de imagem católica** ou de uma religião específica: sem santo, véu, terço, vitral, altar, iluminura. Use o geral: mãos de pessoa comum orando, Bíblia simples (função `biblia` do exemplo), luz, porta, céu, quarto. Confira também o título da obra de origem, não só o que aparece.
- Met Museum, Art Institute of Chicago e Cleveland têm API aberta com filtro de domínio público e foto grande: bons para objetos (relógio, balança, livro) e pinturas.
- Fontes boas: Internet Archive (`propix`, CC0), Biblioteca do Congresso, NASA, Wikimedia Commons (poucos arquivos por vez; se responder 429 pela
  política de robôs, **pare** e use outra fonte ou peça o arquivo). Confira a licença na página de cada foto: CC BY/BY-SA exige crédito na legenda.
- Magnific não é usado para buscar B-roll. Gerar imagem por IA gasta crédito: só com o OK do usuário.
- Foto real fica real: não montar pessoa em lugar/ação que não aconteceu, não inventar cabeçalho de jornal existente. Número e data só com fonte.
- Defeitos comuns: buraco no recorte (use `maior_pedaco`), roupa preta em fundo preto (complete com polígono), marca d'água do acervo (corte fora),
  gente de cabeça para baixo em textura espelhada, título cortado pela moldura lateral.

## 7b. Logo, convite e finalização do cliente (FJU)
- Logo no começo: recorte só a parte pedida (a FJU usa só "FJU", sem "NORTE SP"), letras entrando uma a uma e a pomba voando até o lugar, numa etiqueta azul rasgada. Ver `etiqueta()` em `exemplos/24_horas_versoes.py`.
- **A finalização do cliente é sempre a última coisa do vídeo**, com transição de câmera: entrar na luz da porta, ou mergulhar na tela da TV até ela virar o quadro inteiro.
- Finalização em baixa resolução: amplie com Real-ESRGAN (`realesr-general-x4v3.onnx`, ~1,8 s por quadro) e use `limpo()` para não somar grão nem vinheta na arte do cliente.
- Encontro Jovem **Retro** se escreve sem acento. Trilha de virada: `trilha_retro.py`.
- Render longo: faça em pedaços de ~120 quadros, cada um salvo em arquivo, e junte no fim com `concat` (uma queda não perde tudo).

## 7c. Formato 3x4 (feed) e série curta de ~10 s
- `VOX_H=1440` antes de importar o `vox` = 1080x1440; o centro neutro vira (540,720). Sem a variável continua 9:16.
- Modelo completo em `exemplos/luau_3x4/` (Luau FJU 2027, 5 vídeos): `base.py` tem fundo com raios, tiras, multidão, templo, cartela final e a classe `Filme` com 3 trocas de cena (`papel`, `mergulho`, `vira`); cada `vN.py` é um vídeo; `som.py` faz a mixagem.
- Estrutura: gancho já montado no quadro 0, 2 ou 3 cenas, cartela final (logo + data + hora + lugar) com ~2 s parada. Voz de 8 a 10 s com `atempo` 1,15.
- Camada com `foco=False` e d<1 escorrega para fora com o avanço da câmera: texto de rodapé fica até y=1290 (ou use `fixa=True`). Título com até 930 px de largura.
- Série: uma música diferente por vídeo, na mesma pegada; efeitos cinemáticos (`editor-ia/assets/sons/cinema/`), sem "pop".
- Número somado de várias cidades leva a fonte na tela; foto do evento leva crédito.

## 7d. Storytelling de memórias (scrapbook, polaroids, "a foto de 2037")
- Modelo completo em `exemplos/foto_2037/` (9:16, ~52 s): `base.py` (mesa de papel envelhecido, `pol`/`polf` polaroid com foto viva, `velha` envelhece a foto, fita, carta, balão, anel), `roteiro.py` (8 cenas presas à palavra falada) e `som.py`.
- **Uma imagem carrega a história**: a mesma foto aparece velha, ganha vida, perde gente, some até ficar em branco e volta com o lugar "você!". Plantar cedo o que paga no fim (a data escrita na polaroid).
- Consistência das pessoas: gerar 1 foto-mestra e usar como referência para as outras (cena vazia, detalhes); clipe de 5 s imagem→vídeo, câmera parada, para a foto viva. O recorte da mesma foto dá os contornos tracejados.
- Turma da FJU: rapazes de um lado, moças do outro, sem abraço entre eles; roupa discreta; cenário genérico (o Templo só entra em foto real).
- Mão segurando foto/celular: gerar em fundo branco com a tela cinza lisa; recortar pelo branco (a IA de recorte come os dedos) e pintar o conteúdo dentro da área cinza.
- Voz contínua; as pausas dramáticas entram depois, cortando só no silêncio. Música com subida no momento em que a lembrança ganha vida e virada no flash; no "não existe" ela quase some.
- Desempenho: imagem que muda a cada quadro usa `sombra_r` (sombra guardada) e `cv2.setNumThreads(1)`. Renderizar em 2 partes em segundo plano.

## 8. Engenharia reversa de outro estilo
1. Rode o script; se a arte estiver dentro de uma moldura, use `--recorte`.
2. Preencha a tabela da §1: tempo, fala, o que entra, de onde, por quanto tempo, como troca de cena.
3. Extraia identidade (§2): 3 cores, fontes por função, tratamento da foto, textura.
4. Refaça **a gramática, não o conteúdo**: tema, texto e imagens próprios; nada de copiar arte, marca ou voz do autor.
5. Compare lado a lado com a referência em folha de frames antes de entregar. Aprovou? Vira skill `estilo-<nome>`.
