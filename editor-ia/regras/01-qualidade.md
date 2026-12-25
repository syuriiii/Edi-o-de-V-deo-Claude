# 01: Padrão de qualidade (checagem antes de toda entrega)

A conferência automática (`conferencia.md`) cobre os itens marcados com 🤖. Os outros você olha nos quadros.

## Som
- 🤖 Nenhuma fala cortada no início ou no fim (bordas pela energia do áudio, não pelo Whisper).
- 🤖 Duração do vídeo = linha do tempo (imagem e som com o mesmo nº de quadros).
- 🤖 −14 LUFS, pico ≤ −1 dBTP. Voz limpa (DeepFilterNet limitado a 25 dB) + EQ de presença + compressor leve.
- Trilha nunca disputa com a voz. Começa cheia no 1º quadro. ~1 s de respiro de imagem no final, com fade da trilha.
- Sem estalo nos cortes (micro-fade de 6 ms já aplicado).

## Imagem
- 🤖 Todo corte muda ângulo e/ou zoom. 🤖 Nenhum plano < 1,6 s.
- Cor: conversão padrão (sem LUT). Câmera com imagem ruim (preta, borrada, tampada) é evitada automaticamente.
- Zoom digital máximo 1,20 (acima disso perde nitidez em 1080p de origem).
- Rosto livre: legenda e títulos nunca sobre olhos e boca.

## Conteúdo
- 🤖 Sem bastidor, sem outra voz, sem ditado, sem retake, sem frase repetida.
- A história se entende sozinha para quem não estava lá (começo, luta, virada, depois, mensagem).
- Abertura forte nos primeiros 5 s (gancho). Final limpo, na mensagem, sem "é isso, tchau".
- 🤖 Foto nunca em cima de destaque. Foto entra no momento exato em que ele fala daquilo.

## Revisão do cliente (testemunho Fernando, 2026-12-23): conferir em TODO vídeo
Pedidos que viraram regra. Conferir cada um assistindo o final, não só pela conferência automática.
- [ ] **Sem travada**: nenhum respiro/pausa longa (> 0,5 s) depois de frase, nenhuma imagem parada; gaguejo e
      palavra arrastada saem (ex.: "na base dessa droga" + pausa). Conferir com `conferir_decupagem.py --so-fala`.
- [ ] **Testemunho: sem legenda de baixo** (pedido de 2026-12-23: "a legenda de baixo pode remover… tá cheia de
      problema"); o texto vem nos **destaques**, que ficam mais frequentes (toda frase forte). Em vídeo com legenda de
      fala ligada (`"legenda_fala": true`), ela aparece em toda fala fora do destaque 🤖.
- [ ] **Margem de segurança** (5% de cada lado) em todo texto do motion: rótulo da foto, frase, destaque, nome.
- [ ] **Contraste**: texto sobre parede clara ou foto clara ganha fundo branco/escuro suave (fade), nunca solto;
      a legenda branca da fala também (faixa escura suave embaixo nas telas claras).
- [ ] **Foto certa no assunto certo**: foto que não é daquilo que ele fala (ex.: "vigília" com foto que não é da
      vigília) sai ou vai para a parte da transformação dele.
- [ ] **Frases fortes viram destaque**: toda frase-tese ("eu entreguei o meu tudo pelo tudo de Deus", "e Deus veio
      sobre mim") tem destaque; ~1 a cada 15–20 s nos momentos fortes, nunca autolesão/suicídio como destaque.
- [ ] **Destaque cinematográfico, não básico**: letra por letra, perto dele (ao lado, sem ficar longe), com
      profundidade/luz; animação de testemunho sério.
- [ ] **Transições** nos momentos de mudança (passagens de ato, entrada/saída de telas) com o efeito sonoro de
      passagem aprovado (o do final), sempre combinando.
- [ ] **Trilha com arco**: tensão (não melancólica/arrastada) na fase escura → troca para trilha de transformação
      (clássica/épica que cresce) na virada. Nunca a mesma música chata o vídeo todo.

## Segunda pessoa no testemunho (mãe, pai, pastor…), pedido de 2026-12-25
"Conforme vai avançando a narrativa do Fernando, você vai avançando a narrativa dela… depois que ele faz a
transformação, entra a parte dela falando da transformação também." Conferir:
- [ ] **Intercalada pela história, não em bloco**: a apresentação dela ("meu nome é…, o Fernando cresceu na igreja")
      entra logo depois que ele fala de onde veio; cada fala dela sobre o "antes" entra depois da fala dele sobre o mesmo
      assunto; o "depois" dela só depois da virada dele. Tira o que repete (se ela conta, a frase igual dele sai).
- [ ] **Mesmo volume e mesma qualidade**: as duas vozes niveladas fala a fala (o código mede a fala, não o silêncio,
      e iguala; depois limpeza DeepFilterNet e compressão na trilha inteira de voz). Sem ruído.
- [ ] **Voz atrás da câmera**: transcreva CADA pedaço dela sozinho (o Whisper da gravação inteira funde "só mais alto"
      dentro de uma palavra). Nada de "é…", "tá bom?", "pode cortar", pergunta de quem grava.
- [ ] **Nome dela** datilografado na entrada (`titulos` com `item`), limpo: nenhuma foto dele por cima.
- [ ] Destaque/foto dele nunca invade o plano dela (o código corta antes).

## Entrega
- `~/entregas/<nome>/<nome>_final.mp4`. Resumo curto ao usuário: duração bruta → final, o que saiu, ⚠️ restantes.
