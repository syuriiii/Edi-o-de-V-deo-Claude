# Manual — estilo retrô motion

## 1. O que a referência faz (medido quadro a quadro: 39,7 s, 720x1280, 30 fps, -14,4 LUFS)

| Tempo | Fala | Cena | `tipo` aqui |
|---|---|---|---|
| 0-2,5 | Most great inventions come from labs | parede vazia → câmera recua, pessoas recortadas entram uma a uma; título serifado branco/amarelo | `camadas` |
| 2,5-4,7 | This one came from a jail cell | parede P&B, "THIS ONE" 3D vermelho letra a letra, objeto girando; câmera recua e as grades passam na frente | `camadas` + texto `bloco` |
| 4,7-9 | In 1780, William Addis was imprisoned | fundo laranja com sombra de janela, ano, polaroid que gira 360° e troca a foto | `polaroid` |
| 9-11,7 | he noticed how poorly people cleaned... | cela, personagens entram dos dois lados | `camadas` |
| 11,7-16,3 | he used a small bone, drilled holes... | madeira escura, mãos entram pelas bordas, legenda de 1 palavra | `camadas` + `legenda` |
| 16,3-17,8 | After his release | portão abre, câmera recua | `camadas` |
| 17,8-21,2 | he improved the design... | caderno claro, faixa vermelha com a frase, objetos correndo de lado | `faixa` |
| 21,2-25,8 | His simple idea eventually became... | preto riscado, moldura tracejada, linhas coloridas digitadas com brilho | `neon` |
| 25,8-27,2 | And the strangest part? | palavras soltas brilhando, câmera recua | `dispersas` |
| 27,2-29,2 | A tool we barely think about | foto grande-angular atual (contraste com o antigo) | `camadas` (só fundo) |
| 29,2-33,6 | prisoner's solution... better way | papel quadriculado, cantos rasgados vermelho/azul, polaroid, papel gira, frase em escada | `papel` |
| 33,6-39,7 | CTA + site | cartão + barra de busca digitada | `busca` |

**Regras que dão a cara do estilo**
- Cena nova a cada 2-4,5 s, sempre com fundo e cor diferentes da anterior (quente → P&B → laranja → escuro → claro → preto).
- A câmera **chega rápido e freia** (expo-out), depois deriva devagar. Nada fica 100% parado.
- Tudo que se mexe rápido tem motion blur na direção do movimento.
- Elemento/palavra aparece **na palavra falada**, nunca antes.
- Um estilo de texto por cena. Vermelho/amarelo só na palavra-chave.
- Acabamento em tudo: lente barril leve, trama de impressão, grão, vinheta (automático).
- Narrativa: gancho em contraste ("quase toda X... essa aqui...") → ano + personagem → problema → solução com as mãos → escala → "a parte mais estranha?" → moral → CTA.

## 2. roteiro.json

Raiz: `voz`, `musica`, `palavras`, `respiro` (s após a voz; ~1, ou ~2,6 com `busca` no fim), `musica_db` (em relação à voz, padrão -8: **música audível, não baixar**), `sfx_db`, `cenas`.
Caminhos relativos ao roteiro. Quadro 1080x1920; `x`,`y` = centro do elemento. Texto importante entre x 90-990 e y 200-1600 (a lente corta ~5% das bordas).

**Tempo**: segundos ou `"@palavra"` (sem acento/pontuação também serve), `"@e#2"` = 2ª ocorrência, `"@saiu-0.1"`. A busca começa no início da cena.

Toda cena: `tipo`, `ini`, `entra` (transição), `textos`, `legenda` (`true` ou `{y,tam,cor,de}`), `vinheta:0` desliga.
Transições: `sobe` (chicote vertical, padrão) · `lado` · `zoom` · `fenda` (abre do meio) · `painel` (cobre de baixo) · `corte`.

Textos `{estilo,t,em,sai,x,y,tam,cor,r}`: `serif` (Playfair itálica, entra borrada), `bloco` (3D, letra a letra), `ano` (condensada áspera).

- **camadas**: `fundo`, `filtroFundo`, `cam {de:{x,y,z},para,dur,deriva}`, `escuro` 0-1, `camadas [{img,x,y,w,prof,em,entra:baixo|cima|esq|dir|nada,r,gira:[grausIni,grausFim],giraVel,balanco,filtro,dur}]`. `prof` maior = mais perto (fundo é 0,6; pessoas 0,9; frente 1,2+). Ordem da lista = de trás para frente.
- **polaroid**: `ano{t,em,sai}`, `foto{img,zoom,pos}`, `nome`, `em`, `vira[{em,foto{...,nome}}]`. `zoom` em % da largura, `pos` = background-position.
- **faixa**: `objetos[{img,em,w,y,r,filtro}]`, `cor`, `passo`. As palavras da faixa são as faladas na cena.
- **neon**: `linhas[{t,em,cor,tam}]` (4-6 linhas, larguras igualadas sozinhas).
- **dispersas**: `palavras[{t,em,x,y,r,tam}]`.
- **papel**: `foto`,`nome`,`vira` (instante em que o papel gira e a polaroid sai), `escada[{t,em}]`, `cor1`,`cor2`.
- **busca**: `texto`, `em`, `y`.

## 3. Som
Whoosh, impacto, clique e tecla são sintetizados e colocados sozinhos em cada evento. Música escolhida pelo tema, com batida desde o 1º quadro, clara sob a voz.

## 4. Imagens
- Para este estilo, gerar imagem por IA faz parte da receita (a regra de B-roll só do cliente vale para os vídeos dos clientes). Se for vídeo de cliente, usar o material dele.
- Fundo: "empty, no people, 9:16", com área vazia onde vai o texto. Recorte: "isolated on a plain light grey background" + remover fundo, e aparar as bordas transparentes.
- Um objeto por imagem; pessoa de corpo inteiro (a mesa/frente esconde os pés); mão entrando por uma borda, com a manga cortada nela.
- Mesma direção de luz e mesma época. A mesma pessoa serve para a cena e para a polaroid (P&B automático).
- Pessoa real: não gerar retrato realista inventado; usar foto de arquivo com licença ou personagem genérico ("O químico").
- O recorte não pode ficar atrás de texto no rosto/objeto principal.

## 5. Fontes
Playfair Display Italic, Bowlby One, Anton, Outfit (todas livres, OFL), equivalentes visuais das da referência.

## 6. Formato 3:4 e identidade de evento (feito para o Luau FJU 2027)
- Raiz do roteiro: `altura: 1440` (3:4; sem isso é 1920). Texto entre x 100-980 e y 200-1310, porque a lente corta ~5%. Vários roteiros podem ficar na mesma pasta (`v1.json` → `v1_final.mp4`).
- `fontes: {"Luau": "arquivo.ttf"}` + texto `estilo:"luau"` (letra a letra, brilho em `brilho`). Exo 2 ExtraBold Italic (OFL) chega perto da letra da arte do Luau.
- `marca: {img,x,y,w,op}` = logo fixa em marca-d'água.
- `sons: {vento:[...], impacto:[...], pop:[...], ...}` troca o som sintetizado por arquivo e alterna as variações; lista vazia = mudo. Na camada, `som`/`vol` põem um som próprio (trem, galera).
- Na camada: `salta` (escala inicial), `pulsa`+`bpm`, `roda` (graus/s), `op`, `sai`. No texto: `som`.
- Cor de recorte: aplicar na imagem, não com `filtro` de matiz: durante o motion blur o filtro cai e a imagem pisca em cinza.
- Som de abertura e `sfx_db` altos cobrem a 1ª sílaba. Começar em `sfx_db: -11` e conferir na transcrição do vídeo final.
- `exemplos/luau/`: scripts de recorte, retícula, fundos e roteiros dos 5 vídeos (as imagens não ficam no Git).
