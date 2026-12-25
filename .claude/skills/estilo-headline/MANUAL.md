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
> **Revisão do cliente (dez/2026):** nada de "E" solto, palavra repetida ou fala cortada no começo/fim. Obrigatório:
> - **Gancho começa no silêncio**, nunca colado ao fim de outra palavra ("Só que | o formato" vazou um "e").
>   Se não há silêncio antes da frase, monte o gancho com pedaços que começam limpos (ex.: "Esse formato é bom" +
>   "mas ele é perigoso") com clipes `"exato": true` cortados no vale de energia.
> - **Gancho sem repetição audível** ("pra gente, a gente cria" soa como "gente gente") → comece depois da repetição.
> - **Fim do vídeo = fim de frase completa, com a última sílaba inteira** ("principal" virou "príncipe" quando o
>   renderizador cortou cedo). Último clipe manual `"exato": true` até o silêncio depois da palavra.
> - **Bruto que acaba no meio da palavra** → não use essa frase: termine na última frase completa anterior.
> - Conferência: rode o verbatim (wav2vec2) nos **6 s iniciais e finais** do decupado — tem que ler a frase limpa.

- Corta **pausas, respiros, erros, retakes, gaguejadas**. Pausa máxima ≈ 0,1–0,2 s.
- O expert costuma falar bem: normalmente basta tirar respiros e pausas longas — mas confira cada frase.
- **Sílabas cortadas**: nunca cortar começo/fim de palavra (o `decupar` avisa se cortou).
- **Bruto picotado**: o bruto muitas vezes começa com o **fim de uma frase anterior** (ex.: "...produto. Ah, o teu modelo...")
  e termina com o **começo de outra frase** ("...o teu produto. E aí, Donato, já..."). Corte esse pedaço: começa na
  primeira frase completa e termina no fim da última frase completa.
- O Whisper esconde recomeços. Em dúvida, rode o verbatim (wav2vec2) da skill da Fênix no trecho.

## 2b. Português da legenda
- O Whisper erra nomes e termos: confira a legenda inteira antes de entregar ("no Macau" era **"numa call"**; "Govê" é **Gouvea** — já na grafia do cliente `headline`).
- Correção pontual: `"correcoes": {"no Macau": "numa call"}` no destaques.json (troca a sequência e mantém os tempos).
- Nome próprio duvidoso: transcreva o trecho isolado e, se continuar em dúvida, pergunte ao cliente.

## 3. Gancho e headline
- **Gancho**: frase mais **polêmica, contraintuitiva ou de convicção forte** / estratégia inteligente. Curta (2–4 s),
  completa e sem erro. Use o **melhor take** dela.
- **Headline** (caixa vermelha): resumo do gancho em **2 linhas**, curta, maiúscula, que gera curiosidade ou polêmica.
  Ex.: "SHOPPING NO FIM DE SEMANA | É COISA DE POBRE". Fica o vídeo todo.
- **Print de cima**: quadro congelado do **melhor take** — olhos abertos, boca neutra/fechada, gesto forte, sem desfoque
  de movimento. Fica o vídeo todo (P&B durante o gancho, colorida depois).

## 4. Layout 9:16 (1080×1920, medido na referência)
- Painel de cima: 1080×684 (print). Painel de baixo: 1080×1236 (vídeo), corte seco entre os dois.
- Headline (aprovada na revisão de dez/2026, igual ao print do cliente): **Bebas Neue** branca **encorpada**
  (contorno de 1 px da própria cor), ~52 px, 2 linhas centralizadas com ~27 px entre elas, **sombrinha** escura e difusa
  atrás do texto; caixa **vermelho quente (234, 38, 28)** com **cantos arredondados** (raio 14), ~545 px de largura,
  base em y≈738 (passa um pouco do painel de cima).
- Legenda: **Bebas Neue** branca, **MAIÚSCULA**, ~60 px, 1–3 palavras, centro em y≈1447 (75%), sombra suave,
  sem contorno, sem cor de destaque. Mantém a pontuação da fala ("EU ACHO.").

## 4b. Bruto horizontal (reunião/mentoria filmada em 16:9)
- O `montar.py` reenquadra sozinho (`scripts/reenquadrar.py`): detector de pessoas (torchvision) acha o **orador = quem
  está em pé** (cabeça mais alta e corpo maior) e uma câmera virtual segue ele com zona morta e movimento suave.
- **Zoom adaptativo**: orador longe → aproxima até 1,45x; perto → abre. `"zoom"` no destaques.json aumenta o zoom base.
- Orador fora do quadro > 1 s, ou na maior parte de um plano (o cinegrafista não acompanhou) → contraplano nos ouvintes, nunca o quadro branco vazio. A câmera recomeça a cada corte da decupagem.
- Plano parado/1 pessoa: `"fixo_x": 0.5` trava o recorte. O resultado fica em cache (`decupado_9x16.mp4`); apague para refazer.
- Confira a folha de contato do `decupado_9x16.mp4` antes do render: ele perdeu o orador em algum trecho?

## 4c. Orador + mentorados (pedido do cliente, dez/2026)
- **Painel de baixo alterna** entre o orador e os **mentorados na mesa** assistindo: ~5 s nele, ~2 s neles, corte seco
  sempre numa pausa entre palavras, nunca no gancho nem nos 2 s finais (`agenda_ouvintes` no `montar.py`;
  `"ouvintes": true` padrão, `false` desliga, ou lista `[[a, b], ...]` em tempos do decupado).
- Mentorados = pessoas **sentadas à esquerda do orador** (fora quem está atrás do vidro/recostado do outro lado);
  detectados pela cabeça baixa (sentados: topo > 40% da altura). Quando só 1 aparece (o outro fica atrás do monitor),
  o recorte estende para a esquerda para pegar os dois. O recorte pega o grupo com folga. Se no bruto eles não aparecem naquele momento, o contraplano é cancelado.
- **Print de cima aberta** (`"print_largo": true`): quadro original 16:9 onde aparecem **orador e mentorados juntos**,
  ninguém atrás da caixa da headline. Ajuste com `"print_x"` (centro horizontal) e `"print_y"`. Escolha numa folha de
  contato do `decupado.mp4` recortada em 1080×684.

## 5. Velocidade, som e entrega
- Acelerar **1,2x** (1,3x no máximo), som e imagem juntos.
- Música **viral e dinâmica** da pasta do cliente (Drive "músicas virais", baixada em `~/projetos/musicas/`):
  `scripts/musica.py ~/projetos/musicas` mostra o **ponto viral** de cada uma (entrada do drop/refrão) → use em
  `"musica_ini"`. A música começa **no ponto viral**, cheia no 1º quadro. Combine com o clima: polêmica/negócio →
  Succession, Scheming, Soviet Connection; história/inspiração → Ethereal (drums), Black Out Days, The Fallen.
  `"musica_db"` −18 a −19 (as trilhas são masterizadas alto).
- Música ducking leve sob a voz; voz limpa (DeepFilterNet);
  final −14 LUFS, pico ≤ −1,5 dB; ~0,5 s de respiro no final com a música saindo em fade.
- Cor: conversão padrão, sem LUT. H.264, 30 fps.
- Ritmo: 2 vídeos por dia (pode entregar mais numa vez só).
