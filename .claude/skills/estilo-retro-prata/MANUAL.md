# Manual: Retrô prata (FJU Brasilândia, 2026)

## A ideia (serve para qualquer retrospectiva)
O ano contado como um filme jovem: cada evento é um capítulo com **cor, música, passagem e emoção próprias**. Não é slideshow com texto.
1. **Capa animada** com a arte do cliente (~10 s) e a abertura: "2026 não foi um ano qualquer..." + clique no play.
2. **Eventos grandes** na ordem do cliente, um bloco de 15 a 30 s cada: nome entra com impacto → arte oficial → fotos presas às palavras → refrão da música com mural, leque ou rolo.
3. **O dia a dia** (vigílias, encontros, atendimentos, batismos, rua): mais curto e mais sincero.
4. **Pessoas**: mapa do Brasil acende o estado, a pessoa aparece na janela e fala inteiro, com legenda e 1 a 3 destaques.
5. **Final**: agradecimento, mural com todas as fotos, gancho do próximo ano em ouro.

Muda de um vídeo para outro: eventos, fatos, fotos, artes, músicas, cores e frases. Fica: letras prata, tira de filme, play vermelho, voz, ritmo e som em cada movimento.
Se for do mesmo grupo no mesmo ano, varie passagens, cenas e músicas para não sair um vídeo gêmeo.

## O que pedir ou achar no Drive
Ordem dos eventos; pasta de fotos por evento; arte oficial e logo em PNG; músicas (ou deixar a escolha com a gente); vídeos de depoimento; nome e estado de quem fala; se pode citar número ou colocação.
Falta de algo não para o trabalho: evento sem material fica fora e isso é contado no fim.

## Visual
- Letras: Archivo Variable 900 expandida, prata 3D com grão e brilho que atravessa; lateral na cor do evento. Ouro só para Deus, vida nova, 2027 e os estados do Ide.
- Frase pequena em Montserrat Light com play vermelho, colada em cima da palavra forte.
- Tira de filme em cima e embaixo nas telas de arte/frase; círculos finos; poeira dourada; fundo escovado.
- Cor por evento: luau turquesa, dance roxo, help verde, sunset laranja, olimpíadas vermelho, vigília violeta, atendimentos ocre, batismo azul claro.
- Logo oficial da FJU com a pomba na capa; nunca "FJU" em fonte solta no lugar dela.

## Cada evento
1. Passagem própria (queima, feixe dourado, faixas, obturador, íris, play, chicote).
2. Arte oficial entra em 3D e bate quando o nome é falado.
3. Fotos com um destaque por ideia da fala; número grande contando, com foto dentro das letras.
4. Depois da fala entra o refrão com voz: mural com a arte no meio, leque, rolo de filme ou giro 3D.

Ordem da Brasilândia: luau, mega dance, mega help, sunset, olimpíadas, Consagração Nacional, vigílias, encontro jovem, Algo a Mais, atendimentos, batismos, pé no bairro/ponto de fé, Ide, final.

## Pedidos da cliente (v2, 25/12/2026)
- "Ide" é palavra, nunca sigla: na narração por IA escreva **Íde** (com acento) e confira no espectrograma; "IDE" sai soletrado.
- Quem faz 50 anos é a Igreja Universal, **não a FJU**. Da FJU só se diz: "2027 será o Ano do Jubileu e a FJU estará cumprindo o Ide".
- Testemunho dos pastores e esposas entra **inteiro**; só sai o silêncio das pontas.
- Vídeo do "Algo a Mais" toca inteiro com o som original; a música do vídeo sai por completo nesse trecho.
- A Consagração da FJU não pode faltar. Conferir todas as pastas do Drive contra a lista de blocos antes de entregar.
- Foto do troféu do Mega Dance em destaque ("TEVE TROFÉU!"); não dizer a colocação sem confirmação.

## Regras que evitam retrabalho
- Texto nunca sobre rosto: `rostos.py` mede e `linha.py` escolhe o canto; se nada servir, a foto vira quadro e o texto fica embaixo.
- `cabe()` mede a palavra e diminui o que passaria da margem.
- Texto atrás da pessoa: no máximo ~31% de cada letra coberta (`recorta()`).
- Foto parada em tela cheia até ~3 s; nunca repetir a mesma entrada em seguida.
- Sem foto/vídeo do assunto: não entra nem é falado.
- Números e datas só com fonte conferida (universal.org).
- Foto com menos de ~1900 px: usar em quadro, mural ou tira, não em tela cheia.

## Som
- Uma música da Banda FJU por evento, escolhida pelo tema; instrumental sob a narração, com voz no refrão.
- Voz -15 LUFS, música 10 dB abaixo medida trecho por trecho, refrão no mesmo nível do vídeo (-14 LUFS, pico -1,3).
- Efeitos cinemáticos: vento na troca, impacto grave na arte e no título, câmera em cada foto, clique no rolo, brilho no ouro. O `linha.py` gera a lista sozinho.
- Depoimentos: DeepFilterNet com limite de 15 dB (com 24 o fim de "almas" ficou menos claro).

## Tropeços
- `birefnet-portrait` estoura a memória; usar `birefnet-general-lite`.
- Render em swangle: ~50 s a cada 200 quadros com 4 núcleos; não rodar outra coisa pesada junto.
- Mudou `src/`, `linha.json` ou `public/`: refazer o `pacote` antes de renderizar.
- Base instrumental de música que começa só no dedilhado some embaixo da fala: medir a faixa a cada 2 s e montar a base com os trechos cheios, emendados no compasso (ver `mix.py`, bloco `ide`).
- Selfie com rosto grande no canto: usar `Quadro` com `inteira=1` (foto 4:3 inteira), nunca tela cheia.
- Render: 2 processos (um do começo, outro do fim) quase dobram a velocidade; refazer a parte do meio, que os dois gravam. Na junção, codificar 4 trechos em paralelo.
- `revisar.py` sem projeto só aponta: nas pausas de voz com refrão, medir o nível da música; nas "palavras cortadas", comparar com o arquivo da narração.
- Testemunho longo sem navegador: `Placa` (mapa em ciclo de 300 quadros) + `Legs` (legendas em PNG) + `compor.py`; o navegador só faz entradas, destaques e trocas. Conferir 3 quadros contra o navegador (diferença média < 3).
- Mudança em vídeo já entregue: `plano.py` lista o que mudou e `montar.py` junta quadros antigos e novos (`checar` → `enc` → `juntar`). Bloco novo no meio tem de ter número inteiro de quadros, e a tira de filme leva um `salto`.
- Boca: o vídeo do depoimento entra 4 quadros adiantado no arquivo e é lido com +4; sem isso a boca saía 0,13 s antes da voz.
- `demucs` junto com o render deixa os dois lentos; separar as músicas antes.
- Fundo musical longo: separar 4 stems (demucs com `OMP_NUM_THREADS=1`; com o render junto, várias linhas travam) e usar harmonia + baixo + bateria baixa + um rabo longo da própria harmonia (`cama()`), senão a música some nas pausas da faixa.
- Dois `compor.py` ao mesmo tempo é o máximo com 15 GB de memória.
- Selfie com a cabeça no topo da foto: `foco='50% 0%'`; conferir o quadro na folha final.
- Fim de testemunho: se a pessoa fica parada mais de ~0,5 s depois da última palavra, adiantar a saída da janela (diminuir `dur` do item) e não deixar encarando a câmera.
- Envio pelo chat: mirar abaixo de 390 MB (o limite já recusou 489 MB; o conector do Drive só aceita ~7 MB). Vídeo longo: gerar UM arquivo só em 2 passadas (`-preset slow`, taxa = (390 MB − áudio) / duração), nunca em partes nem zip: o editor quer o arquivo final inteiro.
- IntelliMen: fica entre Encontro Jovem e Algo a Mais; grafite azulado, música "5G" (Banda FJU), gancho nas próprias fotos (carro cheio, punho fechado, Templo de Salomão). Foto de carro com rostos nas pontas nunca vai no `Trio` (corta rosto): usar `Cheia` ou `Rolo`.
- Bloco novo depois da entrega: rodar `linha.py`, comparar com a linha antiga (só pode mudar o bloco novo + deslocamento), renderizar só ele com 20 quadros de sobra em cada ponta e encaixar no `montar.py` (`X0`, `X1`, `XN`); recodificar apenas os pedaços que mudaram.
- Legenda de depoimento: mudar em `textos.py`, refazer só aquele PNG (`COMP=Legs node render.mjs legs pasta N`) e o trecho do `compor.py`.
- Efeitos sonoros (gerar no Magnific `audio_sfx_generate`, não vão para o Git): whoosh1-3 (rolo de filme passando, 2 s), impacto1-2 (pancada de trailer, 2 s), foto1-2 (obturador de câmera, 1 s), ouro1-2 (rastro dourado, 2 s), click1-2 (foto batendo na mesa, 1 s), riser (3 s), projetor (6 s), agua (mergulho, 3 s).
- `luz.py` antes do `pacote`: sem ele faltam brilhos e queimas nas passagens.

## Versão com mini histórias (dez/2026, `blocos_historias_2026.py`)
Pedido do usuário: mesma ideia, "melhor e mais bonito", com uma mini história antes de cada evento e uma mensagem forte no fim.
1. **Mini história de 8 a 12 s antes de cada evento**, num mundo visual que combina com a arte dele: praia em anime (Luau), mangá preto, branco e vermelho (Olimpíadas), musical antigo (Mega Dance), fábrica de brinquedos (Mega Help), aquarela numa estação (Sunset), tinta e correntes (Noite da Herança), pixel (Esporte de novembro), caderno que ganha cor (Encontro Jovem). Cada uma tem conflito, virada e a frase que chama o evento.
   Imagem-chave no Magnific, animada em clipe curto de 5 a 10 s, convertida para 30 fps em `rt/public/v/`. Sem igreja inventada, sem símbolo católico, sem abraço de rapaz e moça.
2. Cena `Historia` (`motor/src/hist.tsx`): `m` escolhe o letreiro do mundo; textos com `X(texto, entra, sai, tamanho, x%, y%)`, presos à palavra da narração.
3. A arte oficial nasce de dentro da história: `A_(...)` com `sobre=1` faz os pedaços da arte voarem por cima do clipe e baterem quando o nome é falado.
4. Passagem de um bloco para o outro no mundo do próximo: `onda, hq, cortina, portao, aquarela, tinta, pixel, caderno, apaga, luz`.
5. Final em três tempos: `Passou` (fotos viram cinza) → `Verso` (versículo com voz diferente da narração, mais grave, com sala grande; a palavra PECADOS se desfaz em pó e sobra a página limpa; a música termina em silêncio) → `Vida` / `Pagina` / `Final` (vida nova, "a primeira página começa agora", fotos viram a logo).
6. Versículo escrito igual ao texto que o usuário mandou. No bloco `verso` a música continua a do bloco anterior, sem voz cantada.

Ferramentas novas: `bpm.py` (andamento), `compasso.py` (corta a música no começo do refrão), `q.sh nome colunas segundos...` (folha de quadros por segundo do vídeo), `fixo=('be',130)` numa cena (posição e tamanho do texto na mão), `larg`/`topo` no `Recorte` (turma menor para o título aparecer inteiro), `rap` no `Artes` (mural enche rápido).
Mais regras: selfie de celular costuma vir espelhada (camisa ao contrário): `espelha:1` no `ajustes.json`; em tira de meses, cada foto tem de ser do mês dela; corrigir algo com o render andando = `PAC=/tmp/outro node render.mjs pacote` e refazer só as partes que mudaram.

### Ajustes pedidos pelo cliente depois da entrega (v2)
- **Evento que tem música própria usa a dela.** Mega Dance e Mega Help: música oficial do ano, da entrada ao fim do bloco. Pedir a faixa ao cliente antes de escolher outra.
- **Olimpíadas pedem música com cara de esporte** (batida forte, letra de superação). Nada que pareça "corinho de fogo"; pode ser Banda FJU, simples e que funcione.
- Música curta (30 s) mandada pelo cliente: `cliente_musicas.py`. Entrada cantada antes da narração, base sob a fala, volta emendada na batida e a frase certa cantada depois da fala. `pronta:1` em `musica/blocos.json` diz ao `mix.py` que a voz já está escolhida; `entra` sobe a entrada cantada. Em `blocos.py`: `REFRAO` (tempos até o refrão) e `ADI` (adianta a narração) abrem o espaço. O letreiro da mini história mostra a frase cantada.
- **FJU Nights:** resumir todas as noites do ano num bloco curto (nome oficial, mês e a ideia de cada uma) e terminar na última, que ganha o bloco maior. Conferir nome e mês nos vídeos do canal oficial; se só der para inferir o dia, falar só o mês. Cena `Noites`: artes acendem na batida e a última toma a frente.
- Trechos dos aftermovies oficiais são 24 quadros: passar para 30 (`setpts=0.8*PTS` mostra todos os quadros sem tranco; câmera lenta com `minterpolate`).
- Finalização oficial "Juntos & Misturados" no fim: `rt/public/v/vinheta.mp4` + `musica/vinheta.wav`; `linha.py`, `mix.py` e `index.tsx` põem sozinhos.
- `render.mjs partes` pula parte que já existe: para refazer uma, tirar o arquivo antigo da pasta antes.

### Versão para abrir a reunião ("Seja bem-vindo ao Encontro Jovem Retrô")
O cliente passa a retrospectiva antes do Encontro Jovem e quer que o fim chame a reunião. Fazer sempre as duas versões: a de postar (sem citar a reunião) e a de abrir a reunião, com a vinheta logo depois de "Viva uma vida nova" e ANTES da finalização oficial da FJU, que fecha o vídeo sempre (o cliente estranhou a vinheta depois dela). Entregar também a vinheta separada.
- Cena `Bemvindo` (`motor/src/bv.tsx`, 15 s): o play é apertado, entra "seja bem-vindo ao", acende a logo oficial do Encontro Jovem e RETRÔ bate letra por letra na explosão da música; termina parada na arte (no vídeo completo, usar 14 s com escurecida de 14 quadros antes da finalização; na vinheta separada, sem escurecer).
- Som: `scripts/bemvindo.py`. Música "Seja Bem-Vindo à FJU" (Banda FJU) desde a introdução: fala na parte calma, explosão no "RETRÔ", uma frase cantada e o fim no compasso.
- Render: `COMP=Bemvindo PRE=b node render.mjs partes ../render/bv 0-224,225-449`; emendar com `concat` e recodificar.
- `Prata` com acento (Ô, Ã): usar `alto`, senão o acento sai cortado.
- Conferir o saldo do Magnific antes de prometer narração nova.
