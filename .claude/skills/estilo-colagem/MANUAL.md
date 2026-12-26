# Manual: colagem documental 2.5D

Medido quadro a quadro na referência (68,75 s, 720×1280, 24 fps, 160 palavras). Itens com ✅ o motor já faz sozinho.

## 1. O que define o estilo
| Elemento | Medida na referência |
|---|---|
| Cadência ✅ | Imagem muda a **12 fps** (cada quadro repetido 2x em arquivo de 24 fps). É o que dá a cara de stop motion. Nunca "suavizar" |
| Mundo contínuo | Uma cena grande (o elevador) visitada várias vezes pela câmera, com cenas avulsas no meio. O final volta à cena da abertura |
| Câmera ✅ | Arranca muito rápido e pousa macio em ~0,8 s; depois deriva devagar até o próximo movimento. Nunca fica parada |
| Profundidade ✅ | 4 a 7 camadas: fundo claro e lavado, estrutura, personagem, primeiro plano desfocado (cabeças, vigas, madeira) |
| Texto ✅ | **Instrument Serif Italic**, letras bem juntas, 1 palavra-chave ~1,6x maior por frase |
| Tarja ✅ | Retângulo reto teal (`#176572`) ou azul (`#1c4c7c`), entra **inteira** com a 1ª palavra; as palavras se revelam da esquerda para a direita |
| Texto preso ao mundo ✅ | O texto mora na cena: a câmera se afasta e ele fica lá, menor. Objetos da frente podem passar por cima dele |
| Flash de impacto ✅ | 2 quadros de 12 fps: negativo ciano → vermelho/verde. Só no golpe (referência: 3 em 68 s). A pose do personagem troca durante o flash |
| Cartão de papel | Papel claro rosado com gravura quase apagada no canto, texto escuro pequeno no centro. Respiro para data ou virada |
| Preto e branco | Fotos antigas em tela cheia, texto claro **sem tarja**, zoom lento, corte seco. Lista de lugares: ~0,6 s cada, com tarja |
| Passagem de tempo ✅ | Escurece 0,4 s; a palavra já aparece no preto e a foto acende atrás |
| Acabamento ✅ | Retícula fina (4,4 px a 35°), preto esverdeado, branco rosado, vinheta forte, poeira, grão |
| Som | -14 LUFS, voz ocupando quase tudo, pausas de 0,2–0,4 s, efeito em cada movimento |

## 2. Roteiro (estrutura da referência)
1. **Gancho 0–4 s**: a cena mais tensa, já em ação, sem apresentar ninguém.
2. **Promessa 4–8 s**: por que esse momento importa hoje.
3. **Data em cartão** (~1 s): "É 1854."
4. **Problema 9–25 s**: quem, o que falha, consequência.
5. **Solução e descrença 26–35 s**.
6. **Clímax 35–53 s**: volta à cena do gancho, completa, com a frase dita pelo personagem em tarja inclinada.
7. **Consequência 53–62 s**: preto e branco, "Três anos depois", lista rápida de lugares.
8. **Fecho 62–67 s**: volta à cena do gancho e resume em uma imagem ("um homem e um machado").

Frases de 3 a 9 palavras, uma ideia visual por frase, troca visual a cada 1–2,5 s. Fato histórico: conferir em fonte antes de narrar.

## 3. Peças
Regra: tudo do mesmo mundo visual (litografia vitoriana colorida, cobre + azul-marinho), menos as fotos preto e branco.
Personagem recorrente: gere uma vez e use a imagem como referência para as outras poses.

- **Personagem**: `<descrição>, whole figure visible. Victorian hand-colored chromolithograph illustration, painterly detail, warm copper and navy palette, visible print texture. Isolated on a plain flat light grey background, no shadow, no text.`
- **Objeto/cenário recortado**: igual, trocando o sujeito; primeiro plano: `fills the bottom of the frame edge to edge`.
- **Fundo**: `old engraving matte painting, desaturated warm grey and beige, low contrast, large empty sky, no people, no text` (9:16).
- **Foto antiga**: `Black and white archival photograph, 1890s ..., deep blacks, misty sky, old film grain, vertical` (9:16).
- **Papel**: `Old off-white pinkish paper, mostly empty, faint washed-out grey engraving of <tema> in the lower left corner` (9:16).
- **Nuvem/fumaça**: gere sobre fundo preto e use a luminância como transparência.

Recorte com `images_remove_background` e depois apare as bordas transparentes (`getbbox`), senão as posições ficam erradas.
- **Brilho de luz** (`luz.png` do exemplo): PNG amarelo-claro com transparência radial. **Onda da frente** (`onda.png`): faixa de baixo do fundo do mar com a borda de cima esfumada. Os dois são feitos com Pillow, sem gerar imagem.

Não use rosto de pessoa real gerado por IA nem cenas de filme (a referência usa um quadro de filme; não copiar). Imagem histórica só de domínio público.

## 4. cena.json
Coordenadas em pixels de 1080×1920 no plano `z=0` com `dist=1000`. Escala de uma camada = `1000/(dist+z)`.

- Raiz: `largura, altura, dur, cenas[], audio{musica_ini, musica_db(-7), sons[{som,t,vol}]}`
- Cena: `ini, fim` (sem buracos), `camera[]`, `camadas[]`, `flashes[t]`, `pb`, `fundo`, `entra{tipo: corte|escuro|fusao, dur}`
- Câmera (quadros-chave): `t, x, y, dist, foco, giro, treme, abertura, ease`. `dist` menor = mais perto. `foco` = z nítido.
- Camada: `img` | `cor`+`alt` | `texto`; `x, y, larg, z, de, ate, rot, op, blur, espelho, ancora:"base", pivo, filtro, sombra, anim[]`
  - `z` positivo = longe (900 a 1600 fundo), negativo = perto (-60 a -400 primeiro plano). `z` precisa ser > `-dist`.
  - `anim`: quadros-chave de `dx, dy, esc, rot, op, z` · eases: `chega` (padrão), `vaivem`, `linear`, `quica`, `cai`, `salto`.
  - Troca de pose: duas camadas, `ate` de uma = `de` da outra = tempo do flash.
- Texto: `texto:[{tam, tarja:"teal"|"azul"|"mista"|null, dx, p:[["palavra", início, tamanho?], ...]}]`, `alinha`, `corTexto`.

Receitas: movimento = par de quadros-chave de ~0,8 s seguido de outro `linear` com deslocamento de 5 a 20 px. O movimento começa ~0,05 s
antes da frase nova. Coisa que cresce ou entra: `dy` grande → 0 com `chega`. Destaque de um andar/parte: camada `cor:"#e8960c"` por cima, 1 quadro em cada parte.

Opções novas (vídeo do Luau FJU 2027):
- Raiz `cor: "viva"`: branco limpo e cor cheia, para marca colorida (o padrão é o tom envelhecido da referência).
- Raiz `marca: {img, x, y, larg, op, de, ate}`: marca-d'água fixa, fora da câmera (deixe os textos abaixo dela).
- Linha de texto: `tarja` aceita qualquer cor CSS (`"#d9067c"`) e `cor` muda a cor da letra. Imagem: `anim` com `rev` 0→1 revela da esquerda para a direita.
- `audio.auto: false`: usa só os efeitos escolhidos em `audio.sons`.

- **Voz na frente (padrão em vídeo narrado):** o usuário achou o narrador "muito baixo" com a voz só ~7 dB acima do resto. Use `voz_db: 7, duck: 3, sons_db: -2.5, musica_db: -4.5, lufs: -13` em `audio` (voz ~13 dB acima de música + efeitos, com dicção mais aberta).

Receita "virada de cor": o problema em preto e branco sobre papel frio; a cor entra só na palavra da virada, junto com a volta da batida da música.
Recorte de papel (contorno branco irregular), multidão com borda rasgada: `exemplos/recortes_papel.py`. Cena completa de 42 s: `exemplos/cena_luau.py`.
Placa de informação final: `z` mais perto que tudo (ex.: -150) e `blur=0`, senão multidão/foto cobre o texto.

## 5. Texto
- `tam` normal 70–92, palavra-chave 118–170. Tamanho na tela = `tam × 1000/(dist+z)`, mínimo 58 px (o script avisa).
- Texto junto da ação, **nunca sobre o rosto**. Teal na fala normal, azul para contraste, clímax e citação (citação inclinada -5°).
- Fundo claro e liso: sem tarja, `corTexto:"#23282a"`. Preto e branco: sem tarja, claro, numa área calma da foto.
- Grafia em português completa (acentos, vírgula, ponto, "?").

## 6. Som
Automático: swoosh em movimento de câmera, impacto no flash, clack no corte. Extras em `audio.sons`.
Música do tema do vídeo, **sempre bem audível** (preferência do usuário; na referência ela é mais baixa), cheia desde o 1º quadro, ~1 s de respiro no final.

## 7. Checklist
- [ ] Nenhum AVISO no terminal; nenhuma tarja sobre rosto; peças sem borda cortada aparecendo
- [ ] Texto bate com a narração palavra por palavra
- [ ] Algo se move em todo momento; 1 a 3 flashes no máximo
- [ ] Final volta à imagem da abertura
- [ ] Música audível nas pausas e embaixo da voz

## Limites
O motor faz câmera, camadas, texto, flash e acabamento. Personagem não anda nem fala: o movimento vem de troca de pose, giro e câmera,
como na referência. Cada cena nova exige peças novas; é aí que está a maior parte do trabalho e do custo.
