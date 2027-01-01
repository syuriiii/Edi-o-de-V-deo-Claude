---
name: estilo-doc-led
description: Mini-documentário narrado de notícia, negócio ou dinheiro, sem apresentador, tirado por engenharia reversa do Reel da @dopemotionzone (IPO da Anthropic, "$93 billion") - imagem nova a cada meio segundo, textura de tela de LED, mosaico 3x3 na abertura, legenda pequena no centro com palavra gigante letra por letra, matéria real com marca-texto laranja, pontos verdes e final em fundo claro com tarja preta. Use quando pedirem "estilo dopemotion", "igual ao vídeo do IPO", "estilo documentário", "vídeo de notícia/dinheiro com imagens rápidas", "efeito de tela de LED", "estilo doc led".
---

# Estilo Doc LED

**Estilo não é fórmula** (regra do usuário, 27/12/2026): o que se repete é a identidade; abertura, ordem, elementos e fechamento saem do roteiro.
O `exemplo/` mostra a sintaxe, não é molde para trocar as palavras.

Leia o `MANUAL.md` antes, principalmente "Direção". `K=<repo>/.claude/skills`, projeto em `P=~/projetos/<nome>` (nunca no Git).

1. **Roteiro** em `$P/roteiro.txt`, uma frase por linha, 60 a 110 palavras. Número e data só com fonte conferida; anote o link em `fontes.txt`.
2. **Voz**: gravação do cliente em `voz_bruta.mp3`. Sem ela: Magnific `audio_tts` (gasta crédito) ou `python3 $K/estilo-doc-led/scripts/tts_gratis.py $P`.
   Depois `python3 $K/estilo-motion/scripts/voz.py $P --modelo small` → `palavras.json` e `falas.txt` (`palavra[índice|segundo]`).
3. **Imagens** em `$P/midia/`: cliente primeiro; depois `estilo-tac/scripts/broll_stock.py` (livre), `broll-viral`, Wikimedia. Uma por ideia falada.
   Olhe por dentro antes de usar: o Coverr às vezes entrega clipe com marca d'água "coverr+" (não use).
4. **Matéria real**: `node $K/estilo-doc-led/scripts/pagina.js <url> $P/midia/materia.png "trecho exato"`. Acha o trecho, tira barra fixa, cookies e
   faixa de anúncio. Nunca monte matéria falsa nem mude o texto dela.
5. **Direção antes de montar** (MANUAL, "Direção"): leia o roteiro inteiro e escreva em `"direcao"`, no `video.json`, uma frase com o que ESTE roteiro pede.
   Só então escreva as cenas e as legendas. Confira: `python3 $K/estilo-doc-led/scripts/conferir.py $P`. Ele compara com os vídeos anteriores e acusa mesmice.
   Corrija ou tenha um motivo do roteiro para manter.
6. **Olhar antes**: `python3 $K/estilo-doc-led/scripts/render.py $P --quadros 0.1,0.9,2.6,...` (1 por cena) → `quadros/`.
7. **Render**: `render.py $P` (1 min para 21 s de vídeo). Mudou uma cena só: `--cenas 4` e pronto.
8. **Som**: `python3 $K/estilo-motion/scripts/mixar.py $P --musica <faixa> --inicio-musica <ponto cheio> --abaixo 9` → `final.mp4`.
9. `revisao-final` e folha de contato antes de entregar. "FIM DE PALAVRA CORTADO?" numa troca de imagem costuma ser alarme falso (a voz é contínua): prove comparando `voz.wav` com `voz_bruta.mp3` no ponto.
10. Aprovado pelo usuário: `conferir.py $P --registrar "nome curto"` e commit do `historico.json`, para o próximo sair diferente.

## video.json
- `formato`: `4:3` (o da referência, 1440x1080), `9:16`, `1:1`, `16:9`. `altura_legenda` (0 a 1, padrão 0.5). `respiro` final em segundos.
- `legendas`: a fala INTEIRA em grupos separados por `|` (o programa acusa se divergir). Prefixo do grupo:
  sem prefixo = legenda pequena · `G:` gigante, letra por letra · `S:` serifa itálica · `X:` palavras abertas dos dois lados da pessoa · `O:` oculta (use em cima de matéria).
  `P: linha pequena > palavra` = pilha: linha pequena encostada na palavra grande (`> ~palavra` = grande em itálica). É a que mais ajuda a mensagem no 9:16; use na palavra que carrega a frase.
- `tamanho_legenda` (9:16: 80 lê bem no celular; o padrão 58 é o da referência). `escritas`: texto que NÃO é falado, como referência bíblica ou pergunta final:
  `[{"em":52,"ate":"#130","texto":"E você, > ~em que crê?","modo":"P","y":0.66,"escuro":1}]` (`escuro` = letra preta em cima de página clara).
- `cenas`: `em` = `"#12"` (quando a palavra 12 é dita), `"#12+0.3"` ou segundos. Campos: `midia`, `de` (segundo do clipe), `vel`, `foco` [x,y],
  `zoom` [de,até], `luz` (0.6 escurece, 1.4 clareia), `cor` (`pb`, `termico`, `azul`, `verde`, `negativo`, `crua`),
  `entrada` (`suave` padrão, `clarao`, `inverte`, `seco`), `grade` e `pontos` [[x,y],...].
- `tipo`: `cheia` (padrão) · `mosaico` (`itens`: 8 mídias; `vira`: a imagem em que os quadros se transformam) · `pagina` · `claro` (chamada final) · `preto`.
- **Pregação com takes da igreja** (usado em 01/01/2027, 3 cortes da Virada da Honra): no topo do JSON, `textura` (0 = sem LED, 1 = padrão; .35 a .5 com take real) e
  `fundo_texto` (.35: sombra larga atrás da legenda, para letra branca ler em roupa clara). `entrada: "fusao"` com `mix` (segundos) e `brilho` (0 a 1, passagem com luz);
  `tipo: "faixas"` (`itens`: 2 ou 3 takes deitados empilhados, `passo` = atraso entre eles, 0 = juntos); `pagina` com `"legenda": 1` (matéria em cima, fala embaixo);
  `escritas` com `tam` e `y` para versículo e referência. Cor `crua` nos takes da igreja. Nunca bebida alcoólica em imagem de comida; logo escondida quando o letreiro da igreja está atrás.
- `sons`: extras `[{"t":1.2,"nome":"pop","vol":1}]`. Os do estilo entram sozinhos. `nome` aceita caminho completo sem `.mp3` (efeito próprio do projeto).
