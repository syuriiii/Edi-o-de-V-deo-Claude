# Manual dos formatos da reunião

Valores tirados dos arquivos do projeto (quadro 1080×1920, 30 fps). `y` é a altura em pixels a partir do topo.
Situação em 24/12/2026: **6 e 7 aprovados** pelo usuário. **1 a 5 na 2ª versão**, refeitos a partir do retorno dele e entregues, ainda **sem o ok final**;
da 1ª versão ele elogiou a ideia do cartão do 1.

## O que vale para todos
**Aprovado / pedido**
- Mesma identidade da referência (letra, contraste, estilo), com animação melhor; cara viral, "sem cara de Claude".
- Uma letra por vídeo. Take inteiro, **sem zoom**, para não perder a qualidade das pessoas. Take pode demorar mais na tela.
- Take escolhido com critério e sem repetir no mesmo vídeo.
- A mesma finalização em todos: a vinheta do coração.
- Coração pequeno só onde faz sentido: 2, 4, 5, 6 e 7. No 1 e no 3, só na finalização.

**Reprovado**
- Fundo desfocado atrás das pessoas ("ficou meio feio… estranho"). Contorno de luz recortado também foi descartado.
- Zoom em cima das pessoas; cartão grande; a mesma letra em todos; motion distante da referência; finalização da FJU nestes vídeos.
- Data do Jejum de Daniel no vídeo 6: o usuário mandou tirar.

**Imagem:** sem banco vazio, sem ritual, sem imagem de uma religião específica. Sem zoom, a parede aparece: escolha o trecho do take sem extintor e sem placa.
O letreiro com a cruz e a TV ficam visíveis em alguns planos; avise.
**Cor** (`preparar_takes.py`): curva suave, preto levemente azulado e luz quente, saturação .96, vinheta de borda .26, teto escurecido (`teto` .1 a .5), halo leve só nas luzes.
**Área segura:** texto e coração até y 1500 (78%); laterais com 60 px ou mais.
**Encoder:** H.264 crf 19, até 9 Mb/s, bt709, AAC 256k.

## Os 7 formatos
### 1. `cartao`: memória cheia
- Ideia: cartão SD enchendo; a barra chega a 100%, fica vermelha e pisca "MEMÓRIA CHEIA".
- Cartão a 68% (cerca de 435×420), centro y 1180. Montserrat caixa alta: 600 em 25 px, frase forte 800 em 42 px, rótulos 21 px.
- Barra amarela → vermelha acima de 86%; cheia em 4,67 s, com impacto grave no mesmo instante.
- 13 takes, um a cada 2 batidas (0,467 s), corte seco; o cartão dá um pulinho de 3% no corte. Vinheta em 6,1 s, total 10,45 s. Sem coração.
- Reprovado antes: cartão de 640 px, corte a cada batida com zoom, takes repetidos, finalização da FJU.

### 2. `viral`: palavra falada em amarelo
- Bebas Neue caixa alta, 1 linha de 1 a 4 palavras, branca com contorno preto e sombra. Palavra falada em amarelo `#FFEC14`, brilho suave e salto de 12% que assenta em 6%.
- 132 px; palavras fortes de 170 a 250 px. Centro y 1215. O bloco entra em 0,13 s (80% → 106% → 100%).
- **Toda palavra falada aparece**, até a última: o script para se sobrar ou faltar. Se a legenda usa contração ("pro"), junte antes no arquivo de palavras.
- 9 takes de 2 a 4 s, trocando no fim da frase. Uma legenda nunca atravessa o corte. Vinheta em 29,7 s, total 34,9 s.

### 3. `volume`: qual voz você está ouvindo?
- Duas barras de volume em pé (156×516, canto 62) em x 368 e 556, centro y 1130: fundo de vidro escuro, enchimento branco, ícone de som e mudo embaixo.
- EB Garamond 600 caixa alta: "VOZ DO / MUNDO" à esquerda (60 px), "VOZ DE / DEUS" à direita (60 e 68 px); o lado que perde apaga para 38%.
- De 0,9 a 2,9 s uma desce enquanto a outra sobe e a imagem vai de fria e sem cor para colorida. Pergunta letra por letra a partir de 5,1 s (176 e 78 px).
- **Um take só**, parado. Vinheta em 10,2 s, total 15,5 s. Sem coração.
- Som: ruído do mundo cai junto com a barra (até sumir em 3,1 s), impacto leve em 2,85 s, música sobe 4 dB.
- Reprovado antes: barras deitadas, tremor, cortes de 0,17 s, imagem piscando.

### 4. `balao`: frase em balão
- Frase inteira deformada em forma de balão, 640×650, centro y 560. Gloock, creme `#FFF2BD`, brilho dourado de leve quando completa.
- Palavra por palavra a cada 0,27 s, saindo do desfoque. Seis linhas curtas; as do meio mais largas e altas.
- Um take escuro e azulado, mais escuro em cima, onde fica a frase. Entra do preto em 0,8 s. Vinheta em 7,15 s, total 12,4 s.

### 5. `misto`: letra fina x negrito
- Montserrat caixa alta, 400 com as palavras fortes em 800, 2 linhas de 62 px, centro y 1215, palavra a cada 0,10 s.
- Um take por frase, cerca de 3 s. Fecha com versículo em caixa normal no alto (y 520) sobre plano geral.
- "2026" vira "2027" rolando só o último número (250 px, y 1080). Vinheta em 27,55 s, total 32,75 s.
- Versículo: confira na Bíblia do usuário antes de entregar; não confie na memória.

### 6. `pausa`: uma frase por respiro (APROVADO)
- Radio Canada Big 600 (66 px) + linha de destaque em Playfair Display Italic 800 (até 190 px), centro y 1190, palavra a cada 0,26 s.
- Seis takes de cerca de 4 s, cada um entra (0,45 s) e sai (0,3 s) no preto; poeira de luz leve. Aproximação de 1,00 a 1,09.
- Vinheta em 25 s, total 30,3 s.

### 7. `mensagem`: áudio falado sobre imagens (APROVADO)
- Mesma dupla de letras do 6, blocos de 2 ou 3 linhas com uma em destaque, palavra no tempo da voz. Centro y 1190.
- Imagens de família de banco licenciado + takes da reunião, 2 a 5 s cada. Vinheta em 31,2 s, total 36,5 s.
- Se o usuário pedir só o áudio de uma gravação, a imagem dela não entra.
- Os takes de 6 e 7 foram feitos na 1ª versão, com recorte e estabilização. A regra atual é take inteiro; use `"folga": true` no preparo se quiser a aproximação.
- A dupla Radio Canada + Playfair é **só destes dois**. Usada em todos, foi reprovada.

## Finalização (todos)
Vinheta branca do coração, cerca de 5,3 s, a partir de 10,17 s do Reel público `DgxbR19huWo`. `vinheta.py` baixa e recorta o coração usado no rodapé
(100 px, y 1488). Ela não está no repositório por ser vídeo; se o Reel sair do ar, use o fim de qualquer um dos 7 vídeos prontos.
Deixe cerca de 1 s de respiro depois da última palavra ou nota.

## Som
- Total de −14 LUFS (−15 no 4), pico abaixo de −1,5 dB: `grava()`.
- Voz: `trata_voz()`; corte silêncios sem comer fim de palavra e use também a skill `tratamento-voz`.
- Música sempre bem audível: −1,5 dB livre e cerca de −7 dB embaixo da voz: `ducking()`. Busque pronta; não gere trilha.
- Para mudar a duração da música, `emenda()` voltando um número inteiro de batidas. Claude não ouve: diga onde emendou e peça para escutar.
- Efeito só no que importa: impacto no "100%" e na virada das barras.
- As trilhas de 1 a 6 vieram das referências, são de terceiros. Avise que o Instagram pode barrar.

## O que não está guardado
Takes, referências, músicas, voz, transcrições e vídeos prontos: ficam só com o usuário (o repositório é público). Sem eles dá para refazer o **estilo**, não o mesmo vídeo.
Os scripts foram reorganizados para ler um roteiro; os números de letra, posição e tempo são os do projeto.

## Lista antes de entregar
1. A letra é a da referência e é diferente da dos outros vídeos da leva?
2. Todo take inteiro, nítido, sem repetir? Extintor, placa ou pessoa cortada em algum canto, do primeiro ao último quadro do take?
3. Texto em cima de rosto? Legenda atravessando corte? Alguma palavra sem legenda?
4. O gancho se entende em 2 s e sem som?
5. Vinheta certa, inteira, com respiro?
6. `conferir.py`: 1080×1920, 30 fps, −14 a −15 LUFS, sem preto nem congelado?
7. Mensagem ao usuário curta e simples, com o que ele precisa ouvir, conferir ou trocar?
