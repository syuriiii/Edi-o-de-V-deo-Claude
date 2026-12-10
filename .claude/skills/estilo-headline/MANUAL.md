# Manual — corte com headline (João Victor)

Fontes do padrão: brief no WhatsApp (09/12/2026), áudio de 1:17 e o vídeo de referência
("Shopping no fim de semana é coisa de pobre", reel `Dgps3J4MHc7`), analisado quadro a quadro (edição reversa).

## 1. Estrutura (o que a referência faz)
1. **Gancho (0 → ~3 s)**: a melhor frase do vídeo, tirada do meio da fala e colocada no começo
   ("Vindo no shopping na terça-feira, porque final de semana é coisa de pobre"). Em **preto e branco**
   (os dois painéis). A mesma frase pode aparecer de novo depois, no lugar dela — é o normal.
2. **Corte seco para a cor** e segue a fala do começo, na ordem, até o fim do raciocínio.
3. Sem transição, sem zoom, sem b-roll, sem efeito sonoro. A edição é simples; o valor está no gancho e na limpeza.

## 2. Decupagem (zero erro de fala)
- Corta **pausas, respiros, erros, retakes, gaguejadas**. Pausa máxima ≈ 0,1–0,2 s.
- O expert costuma falar bem: normalmente basta tirar respiros e pausas longas — mas confira cada frase.
- **Sílabas cortadas**: nunca cortar começo/fim de palavra (o `decupar` avisa se cortou).
- **Bruto picotado**: o bruto muitas vezes começa com o **fim de uma frase anterior** (ex.: "...produto. Ah, o teu modelo...")
  e termina com o **começo de outra frase** ("...o teu produto. E aí, Donato, já..."). Corte esse pedaço: começa na
  primeira frase completa e termina no fim da última frase completa.
- O Whisper esconde recomeços. Em dúvida, rode o verbatim (wav2vec2) da skill da Fênix no trecho.

## 3. Gancho e headline
- **Gancho**: frase mais **polêmica, contraintuitiva ou de convicção forte** / estratégia inteligente. Curta (2–4 s),
  completa e sem erro. Use o **melhor take** dela.
- **Headline** (caixa vermelha): resumo do gancho em **2 linhas**, curta, maiúscula, que gera curiosidade ou polêmica.
  Ex.: "SHOPPING NO FIM DE SEMANA | É COISA DE POBRE". Fica o vídeo todo.
- **Print de cima**: quadro congelado do **melhor take** — olhos abertos, boca neutra/fechada, gesto forte, sem desfoque
  de movimento. Fica o vídeo todo (P&B durante o gancho, colorida depois).

## 4. Layout 9:16 (1080×1920, medido na referência)
- Painel de cima: 1080×684 (print). Painel de baixo: 1080×1236 (vídeo), corte seco entre os dois.
- Headline: **Bebas Neue** branca, ~54 px, 2 linhas centralizadas; caixa **vermelha #F30102**, cantos quase retos,
  ~545 px de largura, base em y≈738 (passa um pouco do painel de cima).
- Legenda: **Bebas Neue** branca, **MAIÚSCULA**, ~60 px, 1–3 palavras, centro em y≈1447 (75%), sombra suave,
  sem contorno, sem cor de destaque. Mantém a pontuação da fala ("EU ACHO.").

## 4b. Bruto horizontal (reunião/mentoria filmada em 16:9)
- O `montar.py` reenquadra sozinho (`scripts/reenquadrar.py`): detector de pessoas (torchvision) acha o **orador = quem
  está em pé** (cabeça mais alta e corpo maior) e uma câmera virtual segue ele com zona morta e movimento suave.
- **Zoom adaptativo**: orador longe → aproxima até 1,45x; perto → abre. `"zoom"` no destaques.json aumenta o zoom base.
- Orador fora do quadro > 1 s (o cinegrafista não acompanhou) → enquadra os ouvintes, nunca o quadro branco vazio.
- Plano parado/1 pessoa: `"fixo_x": 0.5` trava o recorte. O resultado fica em cache (`decupado_9x16.mp4`); apague para refazer.
- Confira a folha de contato do `decupado_9x16.mp4` antes do render: ele perdeu o orador em algum trecho?

## 5. Velocidade, som e entrega
- Acelerar **1,2x** (1,3x no máximo), som e imagem juntos.
- Música **viral e dinâmica**, começando cheia no 1º quadro, ducking leve sob a voz; voz limpa (DeepFilterNet);
  final −14 LUFS, pico ≤ −1,5 dB; ~0,5 s de respiro no final com a música saindo em fade.
- Cor: conversão padrão, sem LUT. H.264, 30 fps.
- Ritmo: 2 vídeos por dia (pode entregar mais numa vez só).
