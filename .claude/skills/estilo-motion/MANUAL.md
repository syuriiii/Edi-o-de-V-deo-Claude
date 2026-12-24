# Manual do estilo Motion (medido na referência, 27,3 s, 30 fps)

## Tela
- 1080×1920, 30 fps. Fundo papel `#f2f0ec` com vinheta suave e grade de pontos; textinhos mono quase invisíveis flutuando.
- Terço de cima livre; legenda em y≈356; conteúdo de y≈470 a 1650. Margem lateral 90 px. Nada importante abaixo de 1700.

## Legenda (a alma do estilo)
- Inter 800, 70 px, uma linha, 2 a 4 palavras por grupo. A linha já nasce centralizada: a palavra aparece no lugar dela.
- Cada palavra sobe ~20 px saindo do desfoque em 0,2 s, junto com a fala. A atual é preta; as anteriores ficam cinza.
- Destaque: Playfair itálica roxa + caixa de seleção azul que se desenha da esquerda para a direita (alças em 2 cantos).
  Só a palavra que carrega a ideia, no máximo 1 por grupo e em cerca de metade dos grupos.
- Grupo novo troca seco, sem saída animada.

## Cenas
- Uma por frase (2 a 5 s). Saída em ~0,1 s e a próxima sobe com desfoque. Zoom contínuo quase imperceptível.
- **1º quadro já cheio** (leque aberto + janela): nada de começar vazio.
- Dentro da cena, uma ação nova a cada ~0,5 s, sempre na palavra correspondente, montando de cima para baixo:
  bloco principal → detalhe → cartões → adesivo fechando a frase.
- Variar o bloco principal: terminal, tabela, contador, ondas, chat, palco. Não repetir o mesmo em cenas seguidas.
- O visual mostra o que a fala diz (falou "número", conta um número). Só número real, com fonte do cliente.

## Peças
- Janela: raio 20, barra com 3 bolinhas, sombra ampla. Clara `#f4f2ee` ou escura `#13110f` com JetBrains Mono.
- Cartão vertical 9:16 com borda branca de 5 px e conteúdo SEMPRE em movimento.
- Adesivo: caixa alta, 3 a 5° de inclinação, base mais escura (efeito 3D), salta com leve exagero. 1 por cena (2 no máximo). Verde = positivo/grátis; roxo = padrão.
- Não cobrir texto com cursor, adesivo ou legenda.

## Som
- Tudo que se mexe tem som: whoosh (janela), swoosh (troca/leque), pop (adesivo), clique (seleção/pílula), tecla (digitação), tique (número/check).
- Voz rápida, pausas de até 0,30 s. Final em -14,3 LUFS.
- **Música nunca baixa**: ~11 dB abaixo da voz, cheia desde o 1º quadro, ducking de 3 dB. Trilha escolhida pelo tema.
- ~1 s de respiro no final com o último quadro ainda em movimento.

## Direitos
- Copiamos o estilo, não o conteúdo: nunca usar clipes, marca, perfil ou texto do vídeo de referência.

## Cenas 3D estilo "Zack D Films"
- A referência mostra clipes 3D prontos dentro dos cartões; eles não fazem parte deste motor. Aqui os cartões usam mini cenas 3D próprias
  (objetos em loop) ou material do cliente. Personagens 3D narrando uma história são outro tipo de produção.
