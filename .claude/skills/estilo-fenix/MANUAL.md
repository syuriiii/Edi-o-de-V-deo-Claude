# Manual de Edição — Criativos Mentoria Fênix

Regras consolidadas a partir dos pedidos do cliente. Valem para todos os criativos.

## 1. Escopo e seleção
- Seguir o **Briefing de montagem** (ordem Hook + Corpo + CTA) e o compilado de criativos aprovados.
- **Pular**: criativos 01 e 02 (já feitos), 03, e qualquer criativo que cite **pessoa específica pelo nome** ou peça foto/prova de aluno (ex.: "mostrar Tavares", Germano, André Kenji, Eduardo Girardi, mentorado do Hook 11) → hoje: 04, 06, 07.
- Fazer apenas os que não dependem de material de terceiros: **05, 08, CE01, CE02**.
- Para economizar, refazer só o que mudou.

## 2. Decupagem (cortar sem dó)
O vídeo inteiro tem que ficar **fluido**, sem nenhum respiro morto.
- **Fala que começou errada → corta.** Se ele inicia a frase, trava e recomeça, fica **só a versão natural** (a última, completa).
- **Repetições** ("E comecei a ganhar… E comecei a ganhar dinheiro") → remove a primeira.
- **Travadas / hesitações** no meio da frase → corta.
- **Silêncios do nada** (pausa e depois volta a falar) → corta. Pausa máxima entre frases ≈ 0,1 s.
- **Nunca cortar o finalzinho da palavra**: manter ~0,08 s depois do fim da fala e ~0,05 s antes do início.
- Respiração/estalo isolado sem palavra → corta.
- Frase duplicada entre peças (ex.: fim do Independente 1 = início do CTA dele) → manter só uma.
- Em cortes maiores, alternar leve zoom (100% ↔ 112%) para esconder o pulo.
- **Não basta pegar as falas da transcrição** — o transcritor "conserta" o recomeço e esconde o erro. Sempre fazer a **análise minuciosa**:
  1. dividir o clipe em trechos de fala pelas micro-pausas;
  2. transcrever **cada trecho isoladamente**;
  3. comparar trecho com o seguinte: se um trecho é o começo do próximo (recomeço), uma reformulação da mesma ideia, termina truncado, ou repete palavras → **corta**;
  4. trecho sem fala / nível baixo (respiração, ruído, "obrigado" alucinado) → **corta**;
  5. em caso de dúvida de texto, comparar as leituras possíveis no áudio e usar a que bate com o roteiro.
- **Retakes dentro da frase (o erro nº 1 a eliminar)**: o Whisper esconde repetições ("foi usando, foi usando" vira um só). Por isso, **sempre** passar o áudio também por um reconhecedor **acústico verbatim** (wav2vec2 português, CTC), que transcreve exatamente o que foi dito, com repetições, palavras erradas e gaguejadas. Ler **fala por fala** procurando:
  - recomeço da mesma frase ("e se você… se você", "você sabia… você sabia", "não ganharia que ele… não ganharia");
  - palavra errada corrigida na hora ("motivos de… modelos de negócio");
  - gaguejada/sílaba solta ("sem co-… considerar", "e foi exap-… e foi usando");
  - frase reformulada logo em seguida.
- **Como cortar o retake**: cortar do **início da tentativa errada** até o **início da tentativa boa** (normalmente na mesma palavra em que ele recomeça), mantendo a tentativa boa inteira. Se a fala não flui de jeito nenhum, remover a frase inteira — liberdade total para cortar.
- **Transições — em TODO corte, sempre variadas e NATURAIS** (nunca corte seco que pareça bug, nunca a mesma repetida, nada "tremido"). Rodízio:
  - **Desfoque (blur-in)**: a cena entra desfocada e ganha nitidez em ~0,3 s — mesma linguagem da animação do texto;
  - **Zoom seco**: corte direto para um enquadramento mais fechado (~118%), sem animação;
  - **Flash branco**: clarão branco rápido que revela a cena (~0,18 s);
  - **Zoom in**: aproximação lenta e contínua ao longo do plano (~8%);
  - **Push**: entra a ~110% e assenta devagar (~0,4 s).
  Na passagem Hook → Corpo → CTA: **desfoque** ou **flash branco**. O enquadramento alterna (100% ↔ 110%) a cada corte.
  - **NÃO usar lens flare** (o cliente achou feio), nem slide/zoom out exagerados.
- Pausas < 0,15 s dentro da frase (ex.: fechamento do "p" em "as pás") são naturais → **não cortar**.
- **Conferência final obrigatória** (em todos os clipes e no vídeo final): detector de ruído de impacto + detector de estalos + verbatim no clipe **já cortado** com o detector automático de repetição (palavras/sequências parecidas a menos de 3 s uma da outra) e de pausas > 0,2 s. Só monta quando o relatório sair limpo.
- Registrar as decisões de corte por clipe (trechos removidos e motivo).

## 3. Legenda normal
- Fonte **Creato Display** (atenção: é Creato, não Clash) peso normal/Medium, **branca**, sem cor de destaque (nada de amarelo).
- **Sem contorno/traço.** Apenas **sombra suave**: fina, bem difusa e translúcida (nunca uma "auréola" grossa). Tem que parecer luz natural, como na referência.
- 1 a 3 palavras por vez, centralizada, na altura do peito (abaixo do rosto, acima da área de UI do Reels).
- Letras levemente juntas (tracking negativo).
- Entrada sutil (fade/escala leve), sem efeitos chamativos.
- Corrigir erros de transcrição (ex.: "maturinha" → mentoria, "copiário colado" → copiar e colar).

## 4. Legenda de destaque (referência: "na cabeça / das pessoas")
- Usar nos **momentos-chave** da fala, não em todos.
- **Texto = as próprias palavras faladas**, quebradas em duas linhas: linha de cima menor (contexto), linha de baixo grande (palavra-chave).
- **Mesma família, pesos contrastantes — nunca o mesmo peso nas duas linhas**:
  - linha de cima: **Creato Display Regular** (peso leve), menor;
  - linha de baixo: **Creato Display ExtraBold**.
- **Branca**, sem amarelo, sem traço/contorno.
- **Palavras bem juntinhas** (tracking negativo forte) e **linhas encostadas** — a de cima quase tocando a de baixo, mas com espaço visível entre as palavras.
- Proporção aproximada: linha de cima ≈ 55–60% do tamanho da de baixo.
- **Sombra suave** em ambas — fina, difusa, translúcida (a de cima continua legível mesmo encostada).
- Centralizada, num enquadramento limpo (sobre o peito, sem cobrir o rosto).
- **Animação (rápida e elaborada, letra por letra)** — cada letra é um elemento independente:
  - **placa de sombra suave** (retângulo preto bem desfocado e translúcido) surge atrás das duas linhas para destacar do fundo;
  - linha de cima: entra **palavra por palavra**, subindo e saindo do desfoque (≈75 ms entre palavras);
  - linha de baixo: entra **no tempo exato da palavra-chave** com **flip 3D letra a letra** (cada letra gira do plano para frente, sobe e ganha foco, em cascata de ~30 ms);
  - saída em cascata: letras somem com desfoque (~150 ms);
  - tempo mínimo de tela da palavra-chave ≈1,2 s;
  - espaço entre palavras visível nas duas linhas (nada de "umdiagnóstico").
- Enquanto o destaque está na tela, a legenda normal some.
- O destaque **nunca** se sobrepõe a uma print: termina antes de a print entrar.

## 5. Prints de resultado (b-roll) — manter como aprovado
- **REGRA DO CLIENTE: print de COMISSÃO só quando ele fala "comissão"** (ex.: "única comissão", "pagam milhares de reais em comissão", "comissões como essa"). Falou de milhões/faturamento/médico/etc. sem "comissão" → **sem print de comissão**.
- **Print específica de resultado** (ex.: painel de R$ 503 mil do aluno) só no momento exato em que ele cita aquele valor ("meio milhão"). Formato premium: **print atrás dele** — pessoa recortada por IA (segmentação), cenário desfocado/escurecido com tom violeta, print como telão inclinado atrás da cabeça com brilho, círculo vermelho no valor, ele na frente. Recortar dados pessoais (nome, telefone) da print.
- **Onde sai a print, entra a "magia"**: b-roll animado em **estilo desenho** (Remotion + traço à mão rough.js) ilustrando exatamente o que ele fala, na metade de cima (tela dividida), sincronizado palavra a palavra. Identidade: fundo preto-azulado com textura, traço branco, destaque laranja-fogo (fênix), violeta (luz do cenário), texto Creato Display. Biblioteca pronta de cenas: NoBarriers (sem produto/conteúdo/anúncio), CopyPaste, DoubleSalary, Checklist (plano de ação/diagnóstico), FlatZero (R$ 0), CustomVsGeneric, DoctorRx (médico/diagnóstico), CoinsVsOne (100 vendas × 1 venda), CommissionSplit (R$5 mil → R$2 mil você), GoldRush (corrida do ouro/pás), Markets (drop/info/invest./cripto), Teacher, ScaleChart (margem/escala), Partnership.
- Destaque de texto que começaria durante uma animação é removido; se começa antes, termina antes dela. Eventos nunca se sobrepõem.
- Só entram **quando a fala é sobre resultado/comissão/dinheiro** e faz sentido no momento.
- Escolher **os melhores resultados (maior valor)**: R$ 40.000 (WA0016), R$ 22.656 (WA0013), R$ 15.000 (WA0011), R$ 12.586 + várias vendas (WA0019), R$ 9.000 (WA0020).
- Motion orgânico que prova que é print real:
  1. a **print inteira** entra (cantos arredondados + sombra);
  2. **zoom suave** até a notificação;
  3. **círculo vermelho desenhado à mão** em volta do valor.
- **Variar** entre **tela cheia** (print sobre o vídeo desfocado) e **tela dividida** (print em cima, apresentador embaixo).
- Enquanto a print está na tela: **desfoque suave atrás da legenda**.
- **Não usar** prints com dados de terceiros (CPF, nomes, fotos de outras pessoas): WA0018, WA0007, WA0014 (LinkedIn), WA0017 (Uber).
- Duração ~2,5–3 s; evitar que avance muito sobre a frase seguinte.

- **Alunos citados pelo nome** (cena Student, tela cheia): perfil do Instagram original desce com mola → prova do resultado entra inclinada com brilho → selo laranja com o resultado no momento em que ele fala. **Mentorado em destaque** (ProfileHero): foto com anel do Instagram desenhado, contador de seguidores + círculo à mão, selo do resultado. **Fonte oficial** (ex.: DIEESE): página real do documento em alta resolução, zoom no valor + círculo.

## 6. Som e entrega
- **Conferência de legenda obrigatória: nenhuma palavra sem legenda.** Cruzar cada palavra falada com as legendas/destaques; pedaço curto de legenda se junta ao vizinho, nunca é descartado (só é omitido se a palavra já estiver no destaque).
- **Limpeza de voz com IA (DeepFilterNet3)** em todos os clipes já decupados: remove o zumbido/ar-condicionado/ruído de sala da gravação mantendo o brilho da voz. Usar **redução limitada a ~25 dB** (não total): limpeza total deixa as pausas em silêncio digital e a palavra seguinte entra "seca", soando como estalo. A duração não muda, então legenda/prints/transições continuam sincronizados.
- **Ordem obrigatória**: decupar → renderizar → **limpar com IA** → **só então reparar estalos** (a IA realça o resto de um estalo reparado antes).
- Voz em alta qualidade: filtro de graves suave abaixo de 70 Hz, normalização −14 LUFS, AAC 256 kbps.
- **Efeitos sonoros: sim, discretos** (o cliente passou a pedir em dez/2026; antes eram proibidos): swoosh na transição, clique no destaque, whoosh no motion e nos prints, "ding" suave no círculo, sempre abaixo da voz.
- Detector de estalos: considerar só picos fortes **e** grandes em valor absoluto; em áudio limpo, início de consoante ("p", "c") depois de pausa gera razão alta mas pico pequeno — não é estalo.
- **Ruídos de impacto** ("som de panela", batida na mesa, toque no microfone): rodar o detector de ruído de impacto (ataque brusco nos agudos, bem acima do nível da voz, com decaimento longo ~0,3 s) em todos os clipes. Ruído entre palavras → **cortar** o trecho (do fim da palavra até o fim do decaimento). Não confundir com consoante ("p", "t", "c", "s"): consoante dura ~0,1 s e cai dentro da palavra.
- **Estalos**: verificar o áudio inteiro atrás de cliques (estalo de boca/lapela, "track"). Detectar picos curtos que fogem muito do nível local e **reparar cirurgicamente** (reconstruir ~3 ms + suavizar em volta), sem mexer na fala. Conferir de novo no vídeo final.
- **Não usar "pop"/tique sintético** com cara de plástico: prefira sons gravados e suaves.
- Áudio normalizado em −14 LUFS.
- Formato 1080×1920 (9:16), H.264, 29,97 fps.

- **Antes de emendar os clipes, padronizar o mesmo formato de áudio** (PCM 24 bits, 48 kHz, estéreo); misturar 16 e 24 bits transforma a voz em ruído.

## Revisões aprovadas pelo cliente (dez/2026)
- **Alunos**: mostrar o perfil do Instagram (foto, posts, seguidores, bio), mas **embaçar o nome de exibição e o @** — e qualquer nome em prints (ex.: cabeçalho de conversa). Não remover a foto.
- **Cenas de alunos em sequência**: emendadas (a próxima entra por cima da anterior), **sem o apresentador aparecer por milissegundos** entre uma e outra e sem fade-out entre elas.
- **"Uma única venda"**: a prova tem que ser uma venda única (até ~R$ 5 mil); se a prova do aluno for faturamento total, mantém ela e adiciona embaixo uma notificação de venda única circulada.
- **Zoom no valor** quando a prova tem o número pequeno (ex.: notificação de R$ 5.000,00 do André).
- **Mentorado em destaque (Hook 11)**: sem o @; print só da área de seguidores do perfil, circulada, quando ele fala dos seguidores.
- **Notícia/fonte oficial (DIEESE)**: atrás dele no começo (recorte por IA), com círculo no valor.
- **Criativo independente longo**: precisa de dinamismo — animação em quase toda frase com ideia visual (nichos, parceria, calendário de 12 meses, professor), destaques nos picos.
- Conferência final também inclui: **nenhuma legenda aparecendo junto com outra**.

## Roteiros com vídeo de referência (edição reversa) — regras aprovadas (dez/2026, Roteiro 04)
- **Tela dividida o vídeo INTEIRO**: animação (motion) em cima, linha divisória, ele embaixo. Nunca tirar a animação nem
  voltar para tela cheia, mesmo que a referência faça isso. Cada trecho da fala ganha motion próprio (conta, combinações,
  mapa de valores, equação, "1º passo"/vendas em sequência etc.).
- **Headline** (caixa vermelha, Bebas Neue, texto branco **com sombra escura**) fixa desde o 1º quadro, **sem animação**,
  em cima da divisória, como no PNG do briefing.
- **Legenda da fala na área do motion** (acima da headline), nunca no rosto e nunca embaixo dele (limite do Instagram).
  Ajustar o motion para não bater na legenda.
- **Boca sempre sincronizada com o áudio**: nunca usar take de outro momento embaixo da fala. Se o material não tiver o rosto
  num trecho (ex.: gráfico do YouTube em tela cheia), gerar sincronia labial (Magnific `video_speak`, Lip Sync 2.0) com um
  take limpo dele + o áudio já cortado daquele trecho.
- **Decupagem sem dó, mesmo quando o cliente manda "já decupado"**: tirar todo respiro/pausa > 0,15 s, recomeço
  ("E eu hoje, eu já" → "Eu já"), muleta solta ("foi"), hesitação. Cortes pelo verbatim (wav2vec2) + envelope de energia,
  com margem de ~0,06 s depois do fim e ~0,05 s antes do começo de cada palavra (não comer sílaba). Conferir de novo com
  `retake_check.py`, `clicks.py` e `noise_events.py` no áudio cortado.
- **Sincronia**: montar o vídeo quadro a quadro pelo mapa de tempo (cada quadro de saída → quadro exato do original), nunca
  concatenar trechos com trim (acumula atraso). Áudio e imagem saem da mesma lista de cortes.
- **Música**: usar as trilhas da pasta do cliente (ex.: "Metro Boomin – Too Many Nights [Instrumental]", entrando na parte
  forte), cerca de −22 dB com ducking leve sob a voz; mix final −14 LUFS. Música gerada por IA foi reprovada.
## Roteiros com referência (Igor Kadooka, dez/2026 — aprovado pelo cliente)
Pacote "Roteiro_NN" (decupagem 1080p + Reel de referência + PDF + PNGs do gancho): aplicar a edição reversa da referência.
- **Gancho escrito (headline)**: caixa vermelha (#FB0200) com texto branco em Bebas Neue, sobre a linha divisória. **Já começa na tela no 1º quadro, sem animação de entrada.**
- **Zero som solto**: depois do gancho (e em toda emenda da decupagem) conferir o envelope em 10 ms. "é", "ã", respiro ou estalo entre frases → **corta**, colando a próxima fala (pausa ≈0,05–0,2 s).
- **Palavrão**: não legendar censurado — **cortar a frase do palavrão** no fim da palavra anterior, mantendo uma pausa curta, e esconder o pulo com zoom seco (~112%).
- **Música nesses roteiros: SIM, mixada.** Trilha instrumental emocionante/inspiradora (piano + cordas, build com bateria), das pastas do cliente ou de banco licenciado (**nunca gerada por IA: foi reprovada**). Volume ≈17 dB abaixo da voz na fala, ducking leve (sidechain), fade de ~1,6 s no fim; master −14 LUFS. Se a referência tiver trilha, tentar separar (`audio_separate_tracks`); se vier vazia, buscar uma pronta parecida.
- Texto queimado no vídeo-base (lower third do YouTube) → remover por inpainting antes de reenquadrar.
- **Tropeço de valor** ("produto de mil… de 100 reais"): cortar do início da 1ª tentativa até o início da boa, para soar como se ele tivesse falado certo. Conferir no áudio final com Whisper isolado no trecho.
- **Sincronia A/V (corrigido na v4)**: NÃO adiantar o áudio pelo `start_time` do vídeo — na v3 isso deixou o áudio 1 quadro adiantado e o cliente reclamou. Monte vídeo e áudio pelo mesmo mapa de cortes (quadro de saída k = quadro-fonte mais próximo do instante-fonte do áudio) e **meça**: `scripts/conferir_sincronia_boca.py <video> <audio> 0 tira.png "t:palavra,..."` gera tiras da boca quadro a quadro com a onda embaixo, em inícios de frase depois de pausa ("mas", "me", "e com"). O som tem que começar no mesmo ponto relativo à abertura da boca que no arquivo original. Faça a tira no original e no final e compare.
- **Legenda**: depois do render, reancorar o início de cada bloco no ataque real da voz no áudio final (Whisper + energia); o Whisper marca palavras cedo depois de pausas/respiros. Tolerância: ±0,05 s.
- **Tela dividida o vídeo INTEIRO** (pedido do cliente, v4): animação sempre no painel de cima (0–952), linha amarela fixa, Igor sempre embaixo (964–1920). Nada de tela cheia do falante nem gráfico em tela cheia; trecho sem animação planejada ganha círculos novos (ex.: "Sonho: emagrecer" × "Personal/nutricionista"; fechamento "Produto melhor → Resultado palpável → Melhor pra mim / Melhor pra ela"). Jump cuts embaixo escondidos com zoom alternado (~100% ↔ ~112%) a cada corte.
- **Trecho em que a fonte não tem o Igor** (cards do YouTube na decupagem): gerar o Igor falando com **lip-sync por IA** (Magnific `video_speak`, modelo `lipsync-2.0`, 30 fps; o `veed-sync-2-v2v` sai em 25 fps). Doador: trecho real dele, espelhado, recortado 1080×1080 no rosto; áudio = o trecho JÁ decupado da voz final. Conferir boca fechando nas pausas e nos "m/p/b" com a tira da boca.
- **Respiros e pausas — cortar TODOS** (v4): rode `scripts/decupar_respiros.py` (frases por energia a −36 dB em 10 ms, extensão até −42 dB por no máx. 80 ms para não comer fim/começo de palavra, margem 40 ms, corta toda pausa/respiro que sobre ≥ 0,10 s; no trecho de lip-sync aceita ≥ 0,05 s). Erros entram como cortes manuais conferidos em 5 ms (tropeço d→d, palavrão, "é" após o gancho). No final, nenhum silêncio ≥ 0,25 s e transcrição Whisper do áudio final sem tropeço nem palavrão.

## Janela cinema (Roteiro 02, referência Alex Hormozi)
Pedidos: "janela cinema", "estilo Hormozi", "vídeo na janela arredondada", "igual ao Roteiro 02". Código: `motion/src/janela_cinema.tsx`
(escreva o seu `Roteiro`, modelo em `EXEMPLO`; fontes Montserrat 800/900 e Kalam 400/700 em `motion/public/`).
- **Fundo preto e janela de cantos arredondados** (1048×680, raio 30, borda escurecida de filme), com o topo em **y=460**: centralizada na área livre
  do Reels. Em 622 o cliente achou "muito pra baixo".
- **Gancho escrito dentro da janela**, à esquerda: letra pesada branca + manuscrita amarela, palavras entrando secas, uma a uma, até ~3,9 s.
- **Legenda amarela** (#FBF43E) embaixo da janela, blocos de 1 a 3 palavras, sem animação.
- **~1/3 do tempo em imagem de apoio dentro da janela**, só no que é falado, em desenho de traço da Fênix. **Um** trecho em preto e branco com aproximação lenta.
- **Fecho**: a última expressão em manuscrita amarela, riscada em laranja junto com a palavra. O vídeo **acaba logo depois da última palavra**, sem
  congelar e sem fade.
- **Som**: impactos nas trocas de cena e música entrando forte no fim; ela abaixa sozinha enquanto ele fala. Trilha tirada de Reel de outra pessoa pode ser
  bloqueada em anúncio: prefira licenciada.
- Desenhos animados sempre dentro de `<Sequence>` (tempo local); com tempo global os traços aparecem já prontos.
