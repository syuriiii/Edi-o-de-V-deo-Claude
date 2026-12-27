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
Playfair Display Italic, Bowlby One, Anton, Outfit, Gasoek One (título em cacos), Sacramento (escrita à mão) (todas livres, OFL), equivalentes visuais das da referência.

## 6. Variante "cacos" (referência 2: Reel da história dos bloquinhos, EarnEdits)

Medido: 40,4 s, 1080x1920, -14,3 LUFS (a cópia baixada vem a 16 fps; aqui sai a 30). Exemplo completo, cena por cena: `exemplos/roteiro_blocos.json`.
Use quando pedirem "igual ao do Lego / dos bloquinhos". Diferença para a referência 1: **uma só família de texto no vídeo todo**, imagem
cinematográfica escura com foco de luz no centro, texto **atrás** do assunto, personagem cabeçudo (rosto grande, corpo pequeno).

| Tempo | Fala | Cena | Como fazer |
|---|---|---|---|
| 0-2,8 | Before... billion dollar empire | prédio sobe de trás das casas desfocadas; título preto + branco atrás do prédio | `camadas`, texto dentro de `camadas`, `entra:baixo` |
| 2,8-5,3 | struggling wooden toy business | mesma marca pequena, céu cinza (contraste rico/pobre) | `camadas`, 3 `linhas` |
| 5,3-10,7 | In 1932, Danish carpenter... | personagem atrás da bancada, **gira no lugar** quando o texto troca (ano → nome) | `vira:["@palavra"]`, `sai` |
| 10,7-12,3 | He named his company | documento na madeira, mão escreve o nome | `escreve` + `mao` |
| 14-15,2 | play well | fundo amarelo liso, só a frase preta | `textura:"amarelo"`, `vinheta:0` |
| 15,3-18,8 | devastating factory fire | a mesma fachada de noite; chamas nascem na palavra | `fogo`, `entra:"escuro"` |
| 18,8-20,7 | faced difficult times | preto, 3 linhas com brilho | `textos` com `linhas` |
| 20,7-25 | experimenting with plastic toys / 1958 | tampo de madeira, câmera desliza de objeto em objeto | `mesa` |
| 25-28,3 | patented its famous design | quadro na parede balança e assenta; texto sai de trás dele | `entra:"pendulo"` |
| 28,3-31 | foundation / modern system | peças caem e empilham, a câmera sobe | `entra:"cai"` em cada peça |
| 31-35 | Today... | vídeos reais atuais em corte seco, legenda amarela pequena | `clipes` + `legenda:{estilo:"bloco"}`, `entra:"negativo"` |
| 35-40 | CTA | volta à madeira, texto e ícones em cacos | `camadas` + `linhas` |

**Peças novas**
- Texto em cacos: `{linhas:[{t,em,cor,alto}],x,y,larg,tam,sai,entre,r}`. Todas as linhas ficam com a mesma largura (`larg`), palavra curta fica maior (até `tam`);
  monta em 0,5 s de manchas caindo 90 px. Em `textos` fica na frente; dentro de `camadas` (com `prof` ~0,7) fica **atrás** do que vier depois.
  Cores: amarelo `#f6c40c` (padrão), branco na linha de apoio, `#111` em fundo claro. O assunto pode cobrir parte do texto, nunca a palavra inteira.
- Camada: `vira:[tempos]` (gira 180° no lugar), `entra:"pendulo"` (`forca` em graus, `pino` em % do topo), `entra:"cai"`.
- `{fogo:true,x,y,w,h,em}`: chama feita em código, `y` = pé da chama.
- `{escreve:"Nome",x,y,tam,em,dur,r,mao,maoW,ponta:[x,y]}`: `ponta` = onde está a ponta do lápis no PNG da mão (0 a 1).
- `mesa`: `fundo`, `objetos[{img,em,w,y,r}]`, `frente[{img,x,y,w}]` (desfocados), `passo`.
- `clipes`: `clipes[{video,de,dur,em,filtro}]` (vídeo vira 9:16 sozinho, sem som), corte seco na palavra.
- `legenda:{estilo:"bloco",y,max}`. Em clipe que já tenha texto queimado, trocar o clipe: as legendas se sobrepõem.
- `vinheta:"foco"` (centro claro, bordas quase pretas): usar em quase todas as cenas desta variante. `textura`: amarelo, preto, laranja, papel, caderno, noite.
- Transições: `negativo` (cores invertidas por 4 quadros, entrada do "hoje") e `escuro` (acende do preto).

**Lacunas**: a fonte da referência não foi identificada com certeza (Gasoek One é a mais parecida no olho; IoU 0,71 em "Ole Kirk", onde Modak deu 0,74).
A qualidade final depende das imagens: personagem, fachada, mesa e mão precisam ser geradas ou fornecidas; o motor só faz fogo, texto e texturas.
Tema com marca de terceiros: a referência usa logo real; em vídeo de cliente ou anúncio, avisar antes.

## 7. Adaptar ao roteiro (pedido do usuário em 27/12/2026; vale para as duas referências)
O estilo é a **identidade**, não uma receita. As tabelas das seções 1 e 6 mostram o que cada referência fez com o texto **dela**; não são ordem a seguir.

**Fixo:** recortes em camadas com câmera, texto no tempo da palavra, um estilo de texto por cena, luz e acabamento retrô, som em cada movimento.
**Livre:** quais cenas entram, ordem, quantidade, lado e tamanho do texto, câmera, transições, objetos, cor de fundo.
As duas variantes podem se misturar (ex.: polaroid num vídeo de cacos), desde que o **título** use uma família só.

Antes do JSON, leia o roteiro inteiro e anote por frase: **o que ela faz**, **a palavra que carrega o sentido** e **a imagem que só este assunto tem**. A imagem decide a cena.

| A frase... | Possibilidades (escolha pelo assunto, não a primeira) |
|---|---|
| abre com contraste | algo grande que sobe de trás · o mesmo lugar rico e pobre · objeto sozinho e texto atrás |
| apresenta alguém | personagem que vira · polaroid com nome · mãos trabalhando, sem rosto |
| dá data ou lugar | ano atrás do objeto · ano escrito à mão · placa ou quadro que balança |
| mostra problema | a mesma cena de noite · fogo (só se houver fogo na história) · preto com poucas palavras · objeto que cai |
| explica como foi feito | mesa com as etapas · mãos entrando · peças que se empilham · papel com desenho |
| dá nome ou ideia | escrita à mão · cor lisa com a palavra sozinha · letreiro neon |
| mostra escala | peças caindo · faixa correndo · clipes reais · contagem em neon |
| vira o jogo | negativo · palavras dispersas · escuro e pausa |

- **O tom manda na dose.** Humor: mais giro, queda e balanço. Fé, luto e testemunho: câmera lenta, menos efeitos, mais escuro e silêncio visual.
- Efeito marcante (fogo, mão escrevendo, pêndulo, negativo) entra quando o texto pede, em geral uma vez por vídeo.
- `python3 scripts/conferir_variedade.py roteiro.json [vídeos anteriores]` antes do render: acusa sequência copiada e recurso repetido.
- `exemplos/roteiro_picole.json` usa o estilo dos cacos com outra história e outra montagem.
