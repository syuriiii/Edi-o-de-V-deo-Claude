# CHANGELOG

Uma linha por mudança de estilo/comportamento: data · o quê · por quê (palavras do cliente entre aspas).

## 2026-12-28: v0.6.1
- `"exposicao": 1.0` no historia.json: clareia só as câmeras do protagonista (curva nos meios-tons, preto e branco
  presos), sem mudar o estilo escuro. Pedido do pastor via cliente: "melhorar a iluminação na parte dele".
  Não é LUT nem look: a cor continua a conversão padrão; só a exposição sobe.
- `"trilha_db"` no historia.json: desloca o volume da música em todos os atos. Pedido: "abaixar a trilha um pouco"
  (testemunho do Fernando: −3 dB). `"trilha_atos"`: ajuste por ato ("na parte que ele tá sendo abençoado… ficou alto ainda").

## 2026-12-25: v0.6 (segunda pessoa no testemunho)
- `"fontes"` + itens `{"mae": [i, j]}`: outra pessoa com vídeo, transcrição e energia próprios, intercalada na história.
  Pedido: "conforme vai avançando a narrativa do Fernando, você vai avançando a narrativa dela… o volume dele e o dela
  tem que estar normalizado… sem ruído".
- Voz da outra pessoa igualada à do protagonista pelo nível da FALA antes da limpeza (DeepFilterNet) e da compressão.
- `reparar_bordas`: toda borda de corte que ainda pisa em voz vai para o silêncio mais perto (o Whisper erra o começo).
- Silêncio > 1,2 s sempre sai, mesmo deixando um plano curto (antes um pedaço < 1,7 s podia devolver 6 s de silêncio).
- Trilha sem loop mais curta que o vídeo: repete um trecho do meio onde a música casa consigo, saltando um número
  inteiro de compassos (a batida não tropeça na emenda); o final continua no fim.
- Foto e destaque dele nunca cobrem a outra pessoa; títulos com halo escuro suave (lê em fundo claro).

## 2026-12-23: v0.5
- Testemunho **sem legenda de baixo**; o texto vem nos destaques, que viram 10–14 por vídeo (toda frase forte).
  Pedido: "a legenda de baixo pode remover… tá cheia de problema… se é algo que merece o efeito de destaque, pode botar".
  `perfis/testemunho.json` legenda.fala=false; `"legenda_fala": true` no historia.json religa.
- "e Deus veio sobre mim" volta como destaque (pedido do cliente).

## 2026-12-23: v0.4 (revisão do cliente no testemunho)
- **Sem travada**: silêncio real (pela energia) > 0,5 s dentro da fala vira corte, e a sobra de silêncio nas bordas sai
  (`montagem.apertar_pausas`). Pedido: "após a fala na base dessa droga dá uma travada", "tirar as travadas".
- **Legenda sempre**: só as palavras dentro do destaque saem (antes caía o bloco inteiro); conferência 🤖 nova.
  Pedido: "tem momentos que a legenda embaixo não aparece mesmo sem o destaque".
- **Rótulo da foto** vira plaquinha embaixo do quadro, com margem de 5% e fundo suave. Pedido: "rodeado de amigos sai
  pra fora da tela, tem que ter margem de segurança", "convite fica sem contraste… um fade branco bem suave".
- **Destaque letra por letra** saindo de trás dele, colado ao lado do corpo, brilho de luz. Pedido: "animação mais
  cinematográfica letra por letra e não tão longe dele", "falta ser mais inteligente… ficou bem básica".
- **Transições do cliente** nas passagens com o whoosh aprovado. Pedido: "o efeito sonoro do final ficou lindo, por
  que não colocou em todas essas passagens", "faltou umas transições legais".
- **Trilha tensão → transformação**. Pedido: "tava melancólica… trilha de tensão e na transformação troca pra música
  de transformação clássica… ele não fica com essa música chata atrás o tempo todo".
- Câmera da galeria não para no fim (parecia travar). Checklist "Revisão do cliente" em regras/01.

## 2026-12-23: v0.3 (direção de arte única: "a galeria da vida dele")
- **Uma estética só** (Remotion, `motion/`): fotos penduradas sob a luminária numa parede de museu (escura no passado,
  branca com sol na mudança), a foto da vez nítida e as outras fora de foco em volta (mural Vox), palavra datilografada
  ao lado. Pedido: "não faz um Carnaval… um padrão visual pro vídeo inteiro", "gosto dessa estética dos pintores",
  "colocar todas as fotos… várias fotos desfocadas e a foto do momento… estilo Vox", "senti falta nas telas".
- **Telas de frase = texto de cinema**: fonte de máquina de escrever da referência (Cutive), datilografada, linha pequena
  logo acima da grande, traço vermelho à mão nas trevas; sem barra e sem Garamond/Creato. Pedido: "tem que ser como se
  fosse um texto de cinema… esse traço não combina… as fontes é muito feia", "usar essas mesmas fontes… padronizar".
- **Destaque atrás dele saindo em 3D** (recorte RVM): "texto sobre o menino acho feio… atrás e vindo pra fora algo cinemático".
- **Efeitos cinematográficos** (tecla, impacto grave, rabisco, papel, whoosh de cinema, swell, vento); fora pop/swoosh/
  brilho. Pedido: "efeito sonoro tipo de criança… precisava de efeitos sonoros cinemáticos". Conferidos por espectro
  com a biblioteca da skill HyperFrames media-use.
- Câmera **segura ≥ 1,8 s depois de foto/B-roll** e não troca durante destaque: "a troca… não pode ser rápida, senão parece que está travando".
- Abertura: cold open → tela-título → história; sem "Olá, meu nome é…": "o começo do vídeo… é um erro".
- B-roll curto de banco grátis onde falta imagem: "quando ver que falta algo… colocar algum broll".
- Trilha em 2 faixas cinematográficas (sem percussão na luta). Vinheta + grão de filme no vídeo inteiro.

## 2026-12-23: v0.2 (1º testemunho real)
- **Cartela** ("o vídeo para e mostra a frase"): quadro congelado da gravação escurecido no violeta da cena, ou
  **fundo de arte gerado** para o clima da frase (fumaça / parede rachada / feixe de luz); flash + impacto na entrada;
  serifa itálica pequena + Creato ExtraBold grande **coladas**, revelação por máscara, barra fina violeta.
  Pedido: "para e mostra a frase com relação àquilo"; a 1ª versão (fundo chapado, linhas longe) foi reprovada:
  "não tem estética, não tem contraste… elas estão muito longe, não passa seriedade, o fundo é feio";
  "gerar lá uma imagem background melhor… algo que traz peso… na hora que ele fala uma frase de algo horrível".
- Trilha **por fase**, uma faixa por ato com troca suave (4 s); na virada a troca cai no respiro. Volume mais alto.
  Pedido: "a música tem que estar combinando com o tipo de coisa que está sendo falado… vai mudando o clima de forma suave".
- Sincronia **por trecho**: celular que perde segundos no meio da gravação (offset muda) é detectado; a câmera não é
  usada na zona do salto. Motivo: no 1º vídeo a lateral pulou 3,7 s no meio.
- Imagem ruim relativa à própria câmera (cena escura de propósito não é "ruim").
- Destaque sobre o vídeo na mesma linguagem da cartela (Apple Garamond itálica + Creato ExtraBold, maior, colado).
- Fotos (antes): alterna mural na parede da identidade com P&B sobre fumaça; depois/virada sobre feixe de luz.
- Começo de ato não se funde ao pedaço anterior (a música/câmera marcam o clímax); fala contínua vira **costura**
  (quadro exato, sem fade nem som repetido). Voz limpa (DeepFilterNet) corrigida para o torchaudio novo.
  Áudio travado no tamanho da linha do tempo (o loudnorm comia ~90 ms e cortava a imagem). `montar --so-audio`.
- `historia.json`: `"ato"` no item (divide a fala no ponto exato da virada), `"cartela"` com `"fundo"`, músicas por ato.

## 2026-12-20: v0.1 (projeto novo)
- Estrutura nova: comando único `./editar`, código em um pacote só (`edicao/`), regras numeradas, perfis em JSON,
  skills/agents/commands, teste ponta a ponta. Motivo: o repositório antigo tinha 4 cópias da mesma decupagem.
- Testemunho multicâmera: áudio mestre único + sincronia por correlação (precisão de amostra).
  Pedido: "alinhar o áudio certo dos dois… os mesmos tempos, pra não zoar".
- Decupagem com voz (tom/nível) + texto (bastidor, ditado, retake). Pedido: "diferenciar o que a pessoa tá falando
  e o que é alguém lendo o roteiro pra ela".
- Bordas pela energia do áudio. Pedido: "não cortar as falas… ele tá terminando de falar e você corta antes".
- Todo corte troca ângulo e zoom; ritmo por ato. Pedido: "quando mudar o plano visual vai variando, mete um zoom".
- Fotos: mural (referência "1 ano caminhando"), virada P&B→cor, moldura no depois. Pedido: "foto num nipe bonitão,
  todo um esquema de motion estético"; "viradas de chave e legenda".
- Trilha com arco: respiro antes da virada, riser + impacto, troca dor → esperança. Pedido: "algo que vai mudando pra
  dar um clímax no vídeo inteiro".
