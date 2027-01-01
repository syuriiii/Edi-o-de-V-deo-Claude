# Estilo: Depoimento-cinema (corte de podcast com cenas de filme)

Referência: corte "Deep Story" enviado pelo usuário em 29/12/2026 (45,6 s, 1280×720, 29,97 fps, fala em português).
Código: `remotion/src/depoimento/Depoimento.tsx` (composição `Depoimento`), guiado por roteiro JSON. Sai em 16:9 ou 9:16 (`"formato"`).
Exemplo de sintaxe (não de estrutura): `remotion/roteiros/depoimento-demo.py`.

## 0. Direção: linguagem, não molde
Leia a fala inteira antes e grave `direcao: {tema, tom, ideia}`. **Fixo:** barras pretas, imagem escura, legenda serifada no centro, destaque raro,
corte no começo da frase, música contínua. **Muda por roteiro:** quais cenas, quantos destaques, onde a luz vira, quando a luz falha, o final.
O que faz o vídeo funcionar é o **arco de luz**: a imagem escurece com a dor e clareia com a virada (seção 5). Ache a virada na fala primeiro.

## 1. O que faz o estilo
1. **Fala 35% do tempo, cena 65%.** A pessoa abre o vídeo e volta a cada 1 a 3 cenas, sempre em outro ângulo.
2. **17 planos em 40,5 s**, mediana **2,3 s** (de 1,5 a 3,9 s). Calmo: não é corte frenético.
3. **O corte cai no começo da frase**, quase sempre a ±0,1 s da primeira palavra. Nunca no meio de uma ideia.
4. **Destaque grande só nos primeiros 8 s** (3 vezes): é o gancho. Depois só a legenda pequena, e o vídeo fica íntimo.
5. **Quase tudo é corte seco.** Uma única transição com efeito, na entrada da tela final.
6. **Texto parado.** Quem se move é a imagem.

## 2. Fontes (medidas)
| Papel | Fonte | Corpo (quadro de 720) | Espaço | Evidência |
|---|---|---|---|---|
| Palavra grande | **Playfair 900**, corte óptico 20 (`Playfair-o20-900.ttf`) | 93 a 113 px | −0,082 em | IoU 0,82 / 0,81 / 0,82 em 3 palavras, 45 serifas testadas |
| Frase pequena | **Inter 300** | 27 px | −0,03 em | IoU 0,66 (1ª de 24), confirmada por sobreposição |
| Legenda | **Tinos 400** (= Times New Roman), CAIXA ALTA | 25 px | **+0,32 em** | posição das letras com erro de 0,5% do corpo (1ª de 22) |
| Chamada final | **Inter 600**, CAIXA ALTA | 24,5 px | +0,355 em | pela forma das letras e pela largura medida |
| Logo | desenho da marca, traço de caneta | 330 px de largura | | não é fonte: use a logo do cliente |

Para 1080p, multiplique por 1,5. No CapCut: Playfair Display Black, Inter Light, Times New Roman e Inter SemiBold são as mais próximas.

## 3. Cores e quadro
- Ouro `#CFBC49` (paixão, virada) com sombra escura suave para a direita e para baixo. Vermelho `#E90004` (dor, perigo) com brilho vermelho em volta. Resto do texto branco.
  Cor pelo **sentido** da palavra, uma por destaque.
- Barras pretas de 5,55% em cima e embaixo (40 px de 720): a imagem fica em **2:1**.
- Legenda no **centro exato** da tela, com sombra, sem caixa; passa por cima do rosto. Se o cliente não aceitar isso, use `legendaY`.
- Destaque no vão ao lado da pessoa, nunca no rosto.

## 4. Composição do destaque (o detalhe que dá acabamento)
- Tudo encaixado: a base da frase pequena fica 9,5 px acima da altura do "a"; a linha de baixo, 26,5 px abaixo da base.
- Em cima, o texto entra **no vão das letras**: "eu terminei ● sendo muito" passa dos dois lados do pingo do i; "eu era" começa depois da haste do d.
- Embaixo, começa logo **depois da perna do p**.
- O componente calcula isso sozinho. Se a palavra curta não tem vão, ele sobe a frase para cima das hastes. `antes: ["…","…"]` divide no pingo; `antesDx`/`depoisDx` ajustam à mão.

## 5. Cor e luz (medida nos quadros, claridade de 0 a 100)
| Momento | Claridade | Saturação | Tom |
|---|---|---|---|
| Fala | 14 a 26 | 34 a 51% | pele quente, sombra verde-escura `#1E201C`, fundo quase preto |
| Dor | 13 a 17 | 18 a 50% | verde-petróleo ou cinza, preto fechado |
| Bíblia/reflexão | 18 | 56% | âmbar |
| Oração, virada, natureza | **32 a 56** | 12 a 28% | névoa clara, branco acinzentado, contraluz |

Vinheta em tudo. Cena de fora **sempre** passa por `grade_match.py` contra a referência; o `clima` do roteiro (`fala`, `dor`, `luz`) é só o acerto final.
Resumo dos tempos bons na referência: fala 1.5/11/19, dor 5/16.5, luz 27.5/33.5.

## 6. Movimento (30 fps)
| O quê | Como |
|---|---|
| Palavra grande | sobe 44 px e assenta: a distância cai a 80% a cada quadro (~15 q); aparece em ~4 q; sem saída, some no corte |
| Frase pequena | vem da direita (30 px, mesma curva); a de cima junto, a de baixo 3 q depois |
| Antecedência | a frase entra inteira **no começo da ideia**, não palavra por palavra ("apaixonada" aparece ~1 s antes de ser dita) |
| Legenda | troca seca, a frase inteira de uma vez, 2 a 5 palavras; só a 1ª surge em 10 q (`surge`) |
| Zoom na fala | abertura +4,3%/s; plano de mesa +2,7%/s; os outros parados (`anda`) |
| Luz falhando (`pisca`) | brilho cai a ~20% e volta, ~2,8 vezes por segundo, em **uma** cena de dor |
| Entrada do final | 4 quadros de risco diagonal desfocado (chicote de câmera) |
| Logo | escrita à mão em 2,9 s, da esquerda para a direita; a chamada já está na tela |

Aviso: `pisca` pode incomodar quem tem fotossensibilidade. Não passe de 3 por segundo nem de ~2 s.

## 7. Cenas (o que entra em cada frase)
| Fala na referência | Imagem | Regra |
|---|---|---|
| "era dependente emocional" | casal feliz, escurecido | a imagem contradiz: feliz, mas sombria |
| "completamente cega" | abraço em que só ela olha para fora | emoção no rosto, não a palavra ao pé da letra |
| "a coisa mais difícil" | choro contido em close | rosto em close |
| "moribundo, não tem energia" | silhueta curvada contra a luz | corpo inteiro, sem rosto |
| "ficava curvada" | choro no banho com a luz falhando | pico da dor |
| "uma dor tão grande" → "fui pra Deus" | página da Bíblia → mãos em contraluz | a ponte da virada |
| "tirei o óculos do sofrimento" / "vesti outro" | tempestade / capim ao sol | metáfora em par: antes e depois |

Cena: material do cliente → `broll-viral` (cena de filme) → banco livre. Em vídeo de fé, siga o que o cliente pede sobre símbolos (nada de terço, por exemplo).

## 8. Som
- Trilha ambiente (piano e camada de cordas), do 1º quadro ao fim, ~65 BPM, um acorde a cada ~3,7 s; fica ~10 a 14 dB abaixo da voz.
- Um grave discreto no pico da dor (~14,7 s) e **um impacto muito grave na entrada do final** (40,5 s): o som mais forte do vídeo.
- Depois do impacto a música quase some e um acorde volta quando a logo termina (43,7 s). Sem whoosh ou pop nos textos.
- Volume da referência: −14,4 LUFS.

## 9. Estrutura da referência (exemplo, não receita)
gancho com 3 destaques (0–8 s) → fundo do poço, só legenda (8–21 s) → ponte (21–29 s) → virada, imagem clara (29–37 s) → frase de fecho em contraluz (37–40,5 s) →
final de 5 s: impacto, bastidor desfocado e torto, logo escrita à mão, "assista ao episódio completo / link na bio", ícones do YouTube e do Spotify.

## 10. Como fazer um vídeo novo
1. `bash instalar.sh`; decupagem da fala (skill `decupagem`); copie `remotion/` para `~/projetos/<nome>/`, `npm i`; mídia em `public/<nome>/`. Nada disso vai para o Git.
2. `scripts/transcribe.py` na fala montada. Divida em frases; marque a virada, os destaques (até 3, no gancho) e o pico da dor.
3. Escolha a cena de cada frase (seção 7), trate a cor com `grade_match.py` e escreva o roteiro em Python a partir do exemplo.
4. Confira quadros soltos: `npx remotion still src/index.ts Depoimento q.jpeg --props=roteiro.json --frame=N --scale=0.4`.
5. `npx remotion render src/index.ts Depoimento saida.mp4 --props=roteiro.json --crf=17`.
6. Som: `scripts/mixar_arquivo.py saida.mp4 roteiro.json public final.mp4 --alvo 12`. Impacto: `boom_whoosh_long` da skill `efeitos-sonoros` (o golpe fica a 1,6 s do começo do arquivo).
7. Skill `revisao-final`.

Logo no final: `logo` (PNG/SVG, revelada da esquerda para a direita), `tracos` (caminhos SVG de linha, escritos de verdade) ou `nome` (letra manuscrita provisória).

## 11. Não fazer
- Destaque o vídeo inteiro, legenda colorida ou palavra por palavra. · Transição com efeito entre cenas. · Cena clara antes da virada.
- Copiar as imagens, a música ou a logo da referência.

## 11b. Lições do convite da Vigília (30/12/2026, narração sem apresentador)
- **Abertura vista fora de contexto**: homem adulto segurando menina que chora pareceu ameaça. Olhe o 1º quadro como quem não conhece o filme.
  Funciona: uma pessoa sozinha, de cabeça baixa, com uma luz ao fundo.
- **Um personagem só** costura a história: o mesmo jovem triste, lembrando, olhando para cima e tomado pelo sol (cenas do mesmo filme).
- **Sem zoom de entrada em todo take**: o usuário achou desconfortável. O movimento é o da própria filmagem.
- **Virada sem corte brusco**: a luz do último plano escuro cresce e vira a luz do primeiro plano claro, com as barras abrindo junto. Nada de tela preta nem rajada.
- **Som em modo cinema** (`efeitos-sonoros/scripts/cama.py`): lugar contínuo, chegando antes do corte.
- **Lembrança boa = amigos vestidos, conversando no campo dourado.** Rapaz correndo sem camisa foi reprovado ("não combina").
- **Nada de banco de igreja, vela ou cruz**, nem pingente: parece católico. Amplie o quadro antes de aprovar; se aparecer, feche no rosto.
- **O mesmo rosto da lembrança volta na virada**: ri com os amigos e depois, sozinho, o sol nasce atrás dele. Truque: plano ao contrário, para o sol surgir.
- **Contraluz**: escureça e doure o plano antes, para a luz ter de onde crescer. Céu já branco mata a virada e o texto.
- **Passagem para a cartela sem clarão**: a última cena vira uma foto impressa, a foto gira e do outro lado está a igreja (foto real).

## 12. Lacunas
- A palavra grande é a fonte livre mais próxima; o "t" da referência tem o topo mais pontudo, sinal de uma serifa comercial parecida.
- IoU da sobreposição final: 0,66 a 0,75 na palavra grande; posições a 0–4 px.
- O logo com traço real precisa dos caminhos em SVG; com PNG é uma revelação lateral.
- Não dá para saber se a luz falhando foi efeito do editor ou já estava na cena. A trilha não foi identificada; BPM e volume são estimativas com a voz por cima.
- 9:16 é adaptação nossa: a referência é horizontal.
