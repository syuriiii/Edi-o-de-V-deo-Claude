# Manual do estilo Uchoa

Origem: conversa de dezembro de 2026. O editor mandou um Reels de referência (apresentador falando de Jensen Huang,
legenda pequena branca, fotos atrás dele trocando por assunto) e um bruto de 2:30 (vídeo sobre o filme "A Corrente do Bem"
aplicado a indicação de clientes). Valores abaixo tirados dos scripts usados na entrega (`scripts/montar.py` reproduz o vídeo
entregue: diferença média de pixel < 1/255 nos quadros conferidos). ⚠️ = pedido/correção explícita do editor.

## 1. Estrutura
- **Gancho** (primeira frase, ~3,5 s; no vídeo entregue `gancho_fim` = 3,45 s, fim de "...Corrente do Bem.").
- **Corpo**: imagem atrás da pessoa trocando quando o assunto muda.
- **Final/CTA** (~últimos 10 s, a partir de "se você quer ter acesso..."): sem imagem, só pessoa + legenda (igual à referência).
  CTA no meio do vídeo também ficou sem imagem (85,9–94,4 s).

## 2. Gancho — duas versões entregues
- **v2 — tela dividida (a última pedida ⚠️, `modo: split`)**: metade de cima (0–960 px) = capa/imagem viral inteira
  (altura 960, zoom lento 1,00→1,05 durante o gancho), laterais preenchidas pela mesma imagem desfocada (blur 28) e escurecida (×0,55);
  metade de baixo (960–1920) = o vídeo da pessoa, recortado a partir de 140 px acima do topo da cabeça (p10 do trecho).
  ⚠️ Legenda do gancho **centralizada na linha entre as duas metades** (y = 960). Só no gancho; depois volta para y = 1500.
- **v1 — como a referência (`full` + `full_cut`)**: 0–2,05 s imagem em tela cheia (escala de cobertura ×1,08, zoom lento 6%);
  2,05–3,45 s outra imagem em tela cheia com a pessoa recortada no canto inferior esquerdo (escala 0,62, x = −40 px, encostada embaixo).
- Imagem do gancho: a mais forte/polêmica do assunto (no vídeo: o cartaz brasileiro do filme; na referência: foto polêmica do assunto).

## 3. Imagem atrás da pessoa (`modo: box`)
- Retângulo centralizado, **largura 705 px** (65% de 1080, medido na referência), altura pela proporção, **máx. 640 px**.
- Proporção máxima **4:3** (imagens mais largas são cortadas no centro, ou em `fx`). Memes com texto lateral: `maxa` maior
  (Stonks 1,78; Drake lado a lado 2,0). Recorte fino por imagem com `crop` [esq, topo, dir, baixo].
- Sem borda, sem canto arredondado, sem sombra, corte seco (sem transição) — igual à referência.
- **Posição vertical pela cabeça**: base do retângulo = topo da cabeça mais alto do trecho (percentil 10 de `cabeca.json`) + **110 px**.
  Topo mínimo 30 px; se não couber, a imagem diminui em vez de ser escondida. A pessoa (máscara do recorte) passa POR CIMA da imagem.
  Correção feita na entrega: com a base fixa em 680 px, a cabeça tapava quase toda a imagem quando o apresentador subia no quadro.
- Recorte: RobustVideoMatting ResNet50 (`downsample_ratio` 0,25), máscara salva em x264 CRF 8. Borda pode falhar em mão rápida.

## 4. Escolha das imagens ⚠️
- ⚠️ "Imagem viral, orgânica": cenas de filme/série conhecidas, memes famosos, fotos virais de notícia, capa de livro, foto da
  pessoa citada. ⚠️ **Nunca banco de imagem** (Shutterstock, Freepik, ilustração genérica — uma ilustração de blog foi descartada).
- Uma imagem por assunto, trocando no início da frase que muda o assunto. Ritmo do vídeo entregue: 24 imagens em 2:30
  (trechos de 2,5 a 10 s; média ~5 s). "Não precisa encharcar de trocar o tempo todo."
- O meme tem que bater com a frase: "roleta russa" → O Franco Atirador; "precisa pedir" → Oliver com a tigela; "multiplicar" → Stonks;
  "dívida/favor" → O Poderoso Chefão; "duas semanas depois" → Titanic "84 anos"; "em vez de perguntar, diga" → Drake;
  "ela vai pesquisando" → Pepe Silvia; "você tem que ver" → Leo apontando; "fui no avião" → Lobo de Wall Street no avião.
- Texto em inglês dentro do meme: corte fora (84 anos: `crop` até 0,8 da altura).
- Fontes que funcionaram: TMDB (cenas em 4K/1080p, `buscar_cenas_tmdb.py`), Know Your Meme, Imgflip (templates), Wikipedia,
  Open Library (capas: `https://covers.openlibrary.org/b/isbn/<ISBN>-L.jpg`), sites de notícia (og:image).
  Não funcionaram: busca de imagens do Bing (resultado errado) e a API interna do DuckDuckGo (bloqueada — não usar).
- Fonte de cada imagem deve ser anotada; editor deve conferir direitos autorais antes de postar.

## 5. Legenda
- **Creato Display Bold** (`fontes/CreatoDisplay-Bold.otf`, licença OFL) ⚠️ "tome muito cuidado pra colocar a fonte certa"
  (o editor chamou de "Creator Display"; é a Creato Display).
- Tamanho **52 px** em 1080×1920 (calibrado pela largura da frase na referência: 348/720 px), espaçamento entre letras **−0,02 em**
  (≈ −1, como no CapCut), branca, sombra suave: blur 7, deslocada 3 px para baixo, opacidade 0,6.
- Centro em **y = 1500** (78% da altura, altura do peito), centralizada. No gancho em tela dividida: y = 960.
- Blocos de até **3 palavras / 20 caracteres**, mantém pontuação e maiúsculas da fala; pausa > 0,55 s abre bloco novo;
  não termina bloco em artigo/preposição solta; pausa < 0,8 s emenda até o próximo bloco.
- Transcrição: Whisper large-v3 (int8, beam 5, VAD, tempo por palavra). Corrigir erros em `correcoes.json`
  (no vídeo: palavra-chave do CTA escrita errada, "noação" → "a indicação", "intervenção" → "interação" — esta última sem
  confirmação do editor; pergunte quando a troca muda o sentido).

## 6. Formato e som
- Saída 1080×1920, **30 fps** (o bruto era 60 fps; a referência é 30 — o editor não pediu 60), H.264 CRF 17, AAC 192 kbps, faststart.
- Som: só o áudio original do bruto, sem música e sem efeitos (a referência não tem; nada de música foi pedido nem testado).
- Sem cortes na fala (o bruto já veio decupado pelo editor). Sem correção de cor.

## 7. Histórico de pedidos
1. Edição no estilo da referência → entregue (gancho v1).
2. ⚠️ Conferir se havia mulher de biquíni / sem roupa → nenhuma, mas a cena da festa do Lobo de Wall Street (0:48) tinha uma mulher
   ao fundo que podia estar de roupa íntima: trocada pelo Leo jogando dinheiro na beira do mar.
3. ⚠️ Variação do gancho em tela dividida com a legenda entre as duas telas → entregue (gancho v2).
Aprovação final explícita não ficou registrada na conversa.

## 8. Checklist antes de entregar ⚠️
- [ ] Fonte é Creato Display **Bold** (não Inter, não Medium); legenda em y 1500 (960 no gancho dividido).
- [ ] **Nenhuma imagem sensual**: biquíni, roupa íntima, nudez, decote como foco — nem no fundo da cena. Olhar a `previa_imagens.jpg`
      e os quadros reais; na dúvida, trocar. Cenas de festa (Lobo de Wall Street etc.) são as mais arriscadas.
- [ ] Nenhuma imagem de banco; todas ligadas à frase em que aparecem; sem texto em inglês sobrando.
- [ ] Cabeça passa na frente só da borda de baixo; a imagem continua legível em todos os trechos (folha de contato a cada 5 s).
- [ ] CTA final sem imagem; duração do final = duração do bruto; áudio presente.
- [ ] Mesma imagem usada em dois modos (ex.: gancho e corpo) funciona — já houve bug de cache aqui (corrigido no `montar.py`).
