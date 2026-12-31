# Edição de vídeos: skills e estilos

- Vídeos da cliente Studio RB (estúdio de beleza): use a skill **`estilo-rb`** (`.claude/skills/estilo-rb/`).
  Leia o `SKILL.md` e o `MANUAL.md` dela inteiros antes de editar.
- Vídeos do Serenari Spa: use a skill **`estilo-serenari`** (`.claude/skills/estilo-serenari/`). Leia o `SKILL.md` e o `MANUAL.md` dela inteiros antes de editar.
- Vídeos da Dra. Ingrid Villarraso: use a skill **`estilo-ingrid-villarraso`** (`.claude/skills/estilo-ingrid-villarraso/`).
  Leia o `SKILL.md` e o `MANUAL.md` dela inteiros antes de editar.
- Começo de cada conversa: `bash instalar.sh` (ffmpeg, Whisper, DeepFilterNet).
- **Decupagem de qualquer cliente: skill `decupagem-profissional`** (leia o `SKILL.md` inteiro: catálogo de erros que as
  clientes já apontaram + conferência automática `conferir_decupagem.py`). Nenhum vídeo sai com alerta da conferência
  sem correção ou justificativa, nem sem olhar a folha de contato.
- **Entrega de qualquer vídeo: skill `revisao-final`.** Só envie vídeo com `REVISÃO FINAL: LIBERADO ✅` (o `finalizar` já roda;
  na Sin, o `finalizar.sh`; na TAC, na Fênix e em vídeo avulso, rode `revisar.py`). Escolha só as frases: o tempo de cada corte é refeito pelo som, sozinho, no `decupar`.
- **Edição de qualquer cliente: use o comando único da skill `fluxo-rapido`** (`editar.py preparar → cortes → decupar → finalizar`, com conferência automática). Leia só os resumos que ele grava. Uma conversa nova por vídeo economiza tokens.
- **Aftermovie / vídeo de evento no ritmo da música** (qualquer cliente, ex.: Lips Day): use a skill **`aftermovie`**
  (`.claude/skills/aftermovie/`). Leia o `SKILL.md` e o `MANUAL.md` dela inteiros antes de editar; as regras fixas do cliente continuam valendo.
- **Escolha automática dos takes (vídeo com retake/takes separados): skill `decupagem`**, via `editar.py decupar-auto` → `decupar`
  (só a fala principal, sem retake/erro/voz de fundo/repetição, take até a última sílaba, sem travada, conferência
  automática do decupado). Leia o `decupagem.md` que ele grava; não decupe "no olho".
- **Aftermovie de cinema 16:9 com fala + mini-história bíblica + motion do evento** (vigília, Virada da Honra, "igual ao Família ao Pé da Cruz"): skill **`aftermovie-cinema`**. É o **estilo oficial** dos aftermovies da igreja: letra reta e parada (sem tracking), um motion entrega o próximo sem tela preta nem clarão (`costuras.py`), cor natural do take (sem preset escuro), trilha que varia com a história e logo oficial centralizada no fim. Leia o `SKILL.md` dela inteiro; aftermovie da igreja é **horizontal**.
- B-roll de filme/série/meme ("imagem de filme", tela dividida com cena de filme): skill **`viral-cinematic-broll`**.
  As cenas vêm da `broll-viral` (YouTube, Pinterest, TikTok, Instagram, Dailymotion), do archive.org ou de arquivos do cliente.
  Troca de tela cheia ↔ dividida sempre num corte do bruto (ou ≥0,7 s longe dele).
- **B-roll: skill `broll-viral`** (pesquisa, baixa e encaixa cena de filme, Reel, TikTok, Pinterest, YouTube e meme na palavra falada). O usuário liberou em 26/12/2026 baixar material com direito autoral e assume o risco: não pergunte de novo.
  **Qualidade sempre primeiro**: imagem ruim só se combinar com o visual. Frase de filme (tipo Clip.Cafe): `broll.py frase`.
  Material do cliente vem primeiro. Banco livre (Mixkit, Coverr; `estilo-tac/scripts/broll_stock.py`) quando o cliente pedir ou for anúncio pago. Nunca buscar B-roll no Magnific.
- Gravação com alguém lendo o roteiro fora de câmera: use **só a voz da apresentadora**. O `preparar` marca 🔈VOZ BAIXA
  (voz do roteiro) e 🗣 (fala dela sem transcrição); confira no quadro (boca fechada = não é ela).
- Vídeo do iPhone (HDR): skill **`conversao-hdr`** antes de decupar (já está no fluxo do manual).
- **Narração de vídeo sem gravação: o usuário gera a voz no Gemini e manda o arquivo.** Leia o `VOZ-GEMINI.md`: entregue roteiro + prompt, espere o áudio e só então anime. Nunca a voz Kokoro `pf_dora`.
- **Música: buscar pronta, nunca gerar** (exceto trilha própria que o cliente mandar): internet com licença livre para uso comercial, anotando a fonte
  (`fluxo-rapido/scripts/buscar_musica.py --estilo lofi` ou `buscar_trilha.py listar`), ou a busca do Magnific
  (`estilo-sin/scripts/audio_search.py music "<clima>"`; se der erro 401, avise o editor).
- Palavra cortada, voz de quem sopra o texto ou retake que insiste: `editar.py revisar --projeto <P>` revisa letra por letra e corrige (tem que dar "PROBLEMAS: 0"). Na Sin é obrigatório.
- Trabalhe fora do repositório (ex.: `~/projetos/<nome>/`): vídeos, áudios e renders **nunca** vão para o Git.
- Quando a cliente aprovar uma mudança de estilo, atualize o `MANUAL.md`/scripts da skill aqui e faça commit e push,
  para a próxima conversa já sair com o padrão novo.
- Regras fixas da RB: "estúdio" se escreve sempre **Studio** ("Studio RB" / "STUDIO RB"); cor = conversão padrão, sem LUT;
  música -1 dB (~6 dB abaixo da voz) com ducking leve 1.5, começando no trecho cheio contínuo da faixa já no 1º quadro; efeitos sonoros audíveis acima da música e abaixo da voz (-9 dB, whoosh na máscara);
  ~1 s de respiro no final; takes tortos endireitados; destaques com máscara e 1ª letra maiúscula; voz limpa
  pelo VEED Clean Speech só se não distorcer (MANUAL da RB).
- Vídeos da TAC Saúde e Seguros (TAC Corretora): use a skill **`estilo-tac`** (`.claude/skills/estilo-tac/`). Leia o `SKILL.md` e o `MANUAL.md` dela inteiros antes de editar.
  Regras fixas da TAC (as de cima são da RB): marca sempre **TAC**; "?" em toda pergunta; cor = conversão padrão, sem LUT;
  música corporativa em volume 0,12; no máximo 2 motions por vídeo (contando o CTA), todos com efeito sonoro; só a fala do apresentador (voz baixa de fundo lendo o roteiro sai sempre); assinatura TAC no final;
  enquadramento sempre reto e proporcional, sem zoom exagerado, sem pessoa ou bagunça no fundo (troque o take, não dê zoom);
  cortes conferidos pelo áudio (fim de palavra inteiro, sem silêncio); voz de IA escreve "Taque" (MANUAL 2.1).
- Criativos/anúncios da Mentoria Fênix (Igor Kadooka): use a skill **`estilo-fenix`** (`.claude/skills/estilo-fenix/`). Leia o `SKILL.md` e o `MANUAL.md` dela inteiros antes de editar.
  Regras fixas da Fênix: print de comissão só quando ele fala "comissão"; zero retake (conferir com o verbatim); nomes/@ de aluno embaçados.
- Vídeos da Sin Seguros: use a skill **`estilo-sin`** (`.claude/skills/estilo-sin/`). Leia o `SKILL.md` e o `MANUAL.md` dela inteiros antes de editar.
  Regras fixas da Sin: mesma lógica da TAC em preto + amarelo `#EBD84D`; bastante legenda de destaque e pills; motions que explicam (não só texto);
  música escolhida pelo tema do vídeo e **nunca baixa** (`vol` 0,30); legenda de fala sempre visível e sempre branca com sombra; voz sempre pela skill `tratamento-voz`; assinatura animada da Sin no final.
- Vídeo narrado no **estilo colagem documental 2.5D** (referência "Work with us", história do elevador): use a skill **`estilo-colagem`** (`.claude/skills/estilo-colagem/`). Leia o `SKILL.md` e o `MANUAL.md` dela inteiros antes de montar.
  Aqui as ilustrações podem ser geradas no Magnific (não é busca de B-roll); material do cliente tem prioridade.
- **Edição reversa / refazer vídeo a partir de referência** (cliente manda link dos brutos + vídeo de referência):
  use a skill **`edicao-reversa`** e **RECONSTRUA** o vídeo sobre os brutos (`rebuild.py`). A referência serve só para
  aprender cortes, tempos, zoom e textos; nunca componha em cima dela. Textos (legendas e destaques) sempre novos, com
  animação; transição de papel = pacote da cliente; troca entre cenas = "combinar" suave (mix de ~0,3 s), nada travado;
  aplique só as alterações pedidas e **revise o português** das legendas (ex.: "desvenda", concordância).
- **Estilo não é fórmula (vale para todos os estilos):** entenda o roteiro e use os elementos da skill de formas diferentes a cada vídeo, sem sair da identidade
  (cores, fontes, movimento) nem das regras fixas do cliente. Não repita a sequência do exemplo ou do último vídeo.
- Áudio: para deixar a voz em nível profissional (ruído, chiado, eco, voz abafada) use a skill **`audio-profissional`**
  (`restaurar.py` na voz montada, antes de mixar a música). Ela valida original × tratado e mantém o original se a IA piorar.
- Copiar o estilo de um vídeo de referência, ou editar no estilo **papel-reticula** (colagem P&B com mostarda e retícula), **palavra-no-espaco** (texto branco e amarelo em volta da pessoa, quadrinho, jornal, investigação, perfil do Instagram, polaroids na mesa verde, bloco de notas; Reel Df88tV5hVmE, "estilo do Zache"; o rascunho sai do `espaco_plano.py`), **depoimento-cinema** (corte de podcast ou testemunho com cenas de filme escuras, legenda serifada no centro e destaque dourado/vermelho; "estilo Deep Story"), **arquivo-ensaio** (ensaio narrado com arquivo cortado a cada ~0,6 s, legenda mínima no centro; "estilo do Reel do xadrez") ou **tipografia-cinetica** (branco e vermelho, serifa pixelada, contador de número, recorte P&B com palavra gigante atrás) ou **impacto-pb** (fala curta com virada, Helvetica pesada no centro, fundo preto ↔ branco, estrobo negativo; "estilo do Pressure") ou **ideia-literal** (cada frase vira uma cena ao pé da letra, vermelho e preto, palavra gigante atrás da pessoa; "estilo Todo Mundo Odeia o Chris", "estilo Barsol") ou **letreiro-seriado** (cenas inteiras com letra gorda anos 70 na cor da cena, crescendo atrás da pessoa; "letreiro do Chris") ou **piada-visual** (narração séria sem apresentador e cada frase vira uma piada na tela: boneco de traço, meme, manchete, jogo, texto seco na palavra-chave; "estilo do dólar") ou **manifesto-cinema** (trailer de ideia, rajada de imagens, clarão, som de cinema; "estilo Lightyear"): use a skill **`reverse-edit`** (`.claude/skills/reverse-edit/`). Leia o `SKILL.md` e o `styles/<estilo>/STYLE.md` inteiros antes de editar.
  "Estilo do Chris" sem mais detalhe: cena montada mostrando a frase ao pé da letra = `ideia-literal`; cena real ou de filme com a palavra virando letreiro colorido = `letreiro-seriado`;
  narração sem apresentador, com desenho e meme tirando sarro da fala = `piada-visual`.
- Vídeos de história/curiosidade em motion retrô (sem gravação, estilo da referência da escova de dentes ou da história do Lego com texto em cacos): use a skill **`estilo-retro-motion`** (`.claude/skills/estilo-retro-motion/`). Leia o `SKILL.md` e o `MANUAL.md` dela inteiros antes de montar.
- Vídeos 100% motion graphics (sem filmagem, "estilo motion", "motion nesse estilo"): use a skill **`estilo-motion`** (`.claude/skills/estilo-motion/`). Leia o `SKILL.md` e o `MANUAL.md` dela inteiros antes de criar.
  Tem comandos próprios (não usa o `editar.py`); música ~11 dB abaixo da voz.
- Animação 3D explicativa com personagem ("vídeo 3D", "estilo Zack D Films", "/zach-d-films", "e se..."): use a skill **`estilo-3d`** (`.claude/skills/estilo-3d/`). Leia o `SKILL.md` dela inteiro antes de criar.
- **Testemunho (2 câmeras, mesmo áudio)**: use o projeto `editor-ia/` (leia `editor-ia/AGENTS.md`).
  Tem estrutura própria (comando único `editor-ia/editar`, regras em `editor-ia/regras/`, fluxo de mudança).
- Animação estilo Vox (colagem de papel, sem filmagem) e **engenharia reversa** de vídeo de referência: use a skill **`estilo-vox`** (`.claude/skills/estilo-vox/`). Leia o `SKILL.md` e o `MANUAL.md` dela inteiros antes de montar.
  Regras fixas do Vox: título vermelho atrás do recorte; toda entrada cai na palavra falada; música 9 dB abaixo da voz (nunca baixa); foto com fonte e licença anotadas.
- Retrospectiva da FJU / vídeo retrô, pixel, videogame: use a skill **`estilo-retro-fju`** (`.claude/skills/estilo-retro-fju/`). Leia o `SKILL.md` e o `MANUAL.md` dela inteiros antes de editar.
- Cortes com headline do João Victor (print em cima + headline vermelha + vídeo embaixo): use a skill **`estilo-headline`** (`.claude/skills/estilo-headline/`), cliente `headline` no `editar.py`. Leia o `SKILL.md` e o `MANUAL.md` dela inteiros antes de editar.
  Regras fixas: headline e legenda em **Bebas Neue** (headline encorpada, com sombrinha, caixa vermelha arredondada); gancho (melhor frase, polêmica/contraintuitiva) no começo em P&B, começando no silêncio; acelerar 1,2x (máx. 1,3x); zero pausa/respiro/erro/repetição/sílaba picotada; fim em frase completa; português da legenda conferido; música viral da pasta do cliente começando no ponto viral (`musica.py`).
- Reels da Carol Alves (marketing): use a skill **`estilo-carol`** (`.claude/skills/estilo-carol/`). Leia o `SKILL.md` e o `MANUAL.md` dela inteiros antes de editar.
  Regras fixas da Carol: Creato Display Medium (destaque BRANCO em caixa alta + legenda branca minúscula ao lado do rosto, texto fixo na composição e dentro da margem; zoom suave; SEM telas cheias com escrita/cards; tela dividida mostra ela + a foto; destaque estilo Ingrid em alguns momentos); som de câmera nos destaques e whoosh na troca de take; corte medido pelo som (nunca cortar fim de palavra), final sem congelar; entrega 4K + 1080 num .zip; vídeo de REFERÊNCIA do Drive não entra no corte.
- Vídeos no **estilo editorial** (serif stack: "A Subida" / Encontro Jovem FJU, "estilo editorial", "igual ao A Subida"): use a skill
  **`estilo-editorial`** (`.claude/skills/estilo-editorial/`). Leia o `SKILL.md` e o `MANUAL.md` dela inteiros antes de editar.
  Regras fixas: texto sempre logo abaixo do queixo e acima de 78% da altura; cenas escolhidas pelo conteúdo, nunca em ordem fixa
  (`planejar.py --conferir` acusa fórmula); B-roll mostra exatamente o que é falado (cliente → fotos → Mixkit → motion próprio).
- Vídeo da Noite da Salvação (fotos + motion): use a skill **`estilo-noite-salvacao`**. Leia o `SKILL.md` dela inteiro antes de editar.
- Legenda animada pedida por nome ou "legenda viral" (42 modelos: Neon Pincel, Carmim, Roxo Gigante, Cartaz, Marca-Texto, Etiqueta, Ouro, Carimbo...): skill **`legendas-virais`** (`legendar.py roteiro → previa → render`).
  Leia o `SKILL.md`. Em vídeo de cliente com manual próprio, vale a legenda do manual. Em anúncio/cliente use `SO_LIVRES=1` se não houver licença da serifa.
- Transição entre cenas: skill **`transicoes-gl`** (499 prontas; não mexe na fala). Zoom na palavra falada: skill **`zoom-enfase`**.
  Ordem: decupagem → zoom → transição → legenda → som. Se o manual do cliente já define transição, zoom ou som, vale o do cliente.
- **Direção sonora: skill `efeitos-sonoros`** (leia o `DIRECAO.md`): entenda o roteiro antes, todo efeito com um porquê escrito, som da cena antes de som genérico,
  um só grande momento, silêncio de propósito, nunca um som em cada corte.
  Vídeo de emoção, fé, história ou aftermovie = **modo cinema** (`cama.py`): som do lugar contínuo, chegando antes do corte; efeito só para ação que se vê, nunca para palavra. Sem mini zoom de entrada em todo take. O rascunho do `som.py propor` nunca vai direto. Sons e volumes do manual do cliente ganham.
  **Trailer, manifesto, abertura, motion ou imagens rápidas ("som de cinema", "som profissional"): `CINEMA.md` + `cinema.py`** (golpe em camadas, vazio antes do golpe, kit Sonniss; os sons nunca vão para o Git).
- **Pôr som de cinema em qualquer vídeo pronto ("coloca som", "sonoriza", "som profissional"): skill `som-de-cinema`** (`sonorizar.py preparar → propor → montar`). Leia o `SKILL.md`; o rascunho sempre passa pelos quadros antes de montar. Padrão aprovado em 30/12/2026.
- **Direção musical: skill `direcao-musical`**: a virada da faixa cai no grande momento; música sempre pronta. Faixa do catálogo local (CC BY) exige crédito no post.
- Antes de baixar skill ou ferramenta de fora: veja `FERRAMENTAS-AVALIADAS.md` (o que já foi comparado e por quê) e registre lá a decisão nova.
- Ao montar qualquer vídeo em Remotion: consulte a skill `remotion-best-practices`.
- Chamada de evento/futebol com legenda 3D que atravessa a câmera e bola voando ("estilo do festival", "Festinal"): skill **`estilo-festival`**.
- Fala com gancho polêmico e imagens virais atrás da pessoa ("estilo Uchoa"): skill **`estilo-uchoa`**.
- `estilo-univer`: vídeos do Univer Vídeo (entrevista e povo fala com painel em arco, títulos azuis e cartela final).
- Retrospectiva 16:9 com letras prata 3D, tira de filme e play vermelho ("Retrô prata", Retrô 2026 da FJU Brasilândia; fotos + narração): skill **`estilo-retro-prata`**. Leia o `SKILL.md`, o `MANUAL.md` e o `NARRACAO.md`.
  Outra retrospectiva "com a mesma ideia" começa por `scripts/novo.sh` (projeto pronto com o modelo de roteiro).
- Vídeo de reunião/igreja nos 7 formatos virais, ou adaptar um Reel de referência aos takes: skill **`formatos-reuniao`**.
  Nas três, leia o `SKILL.md` e o `MANUAL.md` inteiros antes de editar.
- Motion de torneio/campeonato a partir da arte com os elementos separados: skill **`estilo-motion-torneio`**. Leia o `SKILL.md` e o `MANUAL.md`.
- Vídeo de boneco-palito / stickman ("palitinho", estilos A1 a A10 e B1 a B10): use a skill **`estilo-stickman`** (`.claude/skills/estilo-stickman/`). Leia o `SKILL.md` dela inteiro; os 20 estilos estão no `ESTILOS.md`. "Lista os estilos de animação" = listar esses 20; roteiro com "faz numa animação que combina" = escolher o estilo pela tabela da skill e produzir.
- Mini-documentário narrado com textura de tela de LED, imagens rápidas, mosaico e matéria com marca-texto ("estilo dopemotion", "igual ao vídeo do IPO"): use a skill **`estilo-doc-led`** (`.claude/skills/estilo-doc-led/`). Leia o `SKILL.md` e o `MANUAL.md` dela inteiros antes de montar.
  Parecido com o **arquivo-ensaio**: notícia, negócio, dinheiro e tema atual = `estilo-doc-led` (textura de LED, matéria real com marca-texto); história e passado = `arquivo-ensaio` (foto e filme antigos).
- Pessoa falando + telas de papel quadriculado amarelo, palavra gigante gasta que estica, desenhos à mão num círculo ("estilo caderno amarelo", "estilo da Mari", "igual ao vídeo do círculo"): use a skill **`estilo-caderno-amarelo`** (`.claude/skills/estilo-caderno-amarelo/`). Leia o `SKILL.md` e o `MANUAL.md` dela inteiros antes de editar.
  Regras fixas: nunca desenho de diabinho ou boneco "do mal"; batida só entra na virada; tudo em corte seco na palavra.
