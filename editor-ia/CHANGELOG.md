# CHANGELOG

Uma linha por mudança de estilo/comportamento: data · o quê · por quê (palavras do cliente entre aspas).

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
