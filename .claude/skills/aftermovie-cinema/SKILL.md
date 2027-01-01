---
name: aftermovie-cinema
description: Aftermovie de cinema 16:9 para evento da igreja (vigília, reunião, Virada da Honra) com fala do pastor sobre os takes, mini-história bíblica no meio com narrador, motion do evento na virada e final na logo oficial. Use quando pedirem "aftermovie da vigília", "aftermovie igual ao Família ao Pé da Cruz", "aftermovie com história da Bíblia", "Virada da Honra", ou mandarem os takes da vigília. Para recap curto só no ritmo da música, sem história, use a skill aftermovie.
---

# Aftermovie de cinema (fala + história + motion)

**Estilo oficial dos aftermovies da igreja** (o usuário pediu para defini-lo em 31/12/2026, depois do teste v4: "top, gostei bem mais"). O oficial é a direção, não a sequência do exemplo.

Horizontal 1920x1080, 30 qps. Nasceu do teste da Virada da Honra (31/12/2026), feito a partir da referência "Família ao Pé da Cruz".
Projeto fora do Git (`~/projetos/<nome>/`), com um `plano.py`. Modelo comentado: `exemplos/plano_virada_da_honra.py`.

## O que o usuário reprovou na 1ª versão (31/12/2026): não repita
"Tá horrível": relógio aparecendo em tela cheia várias vezes; serifa dourada em degradê; telas de motion separadas da imagem; filtro bege lavado; take tremido; "passa a cena, troca".
Ele quer **imersão no tema do começo ao fim, clímax de verdade e uma edição que faça milagre com take fraco**.

Na v3 (mesmo dia): Anton condensada em tudo "dá agonia", jogada por cima da imagem; texto grande demais e sem ligação com o take; fogos atrás do 2027 "tipo umas bombas";
letra sem som próprio. "70% do aftermovie é a inteligência de colocar o efeito sonoro certo na hora certa, sem abusar, mas certo." E a direção: "a gente tem a fonte da própria logo, olha o contraste que ela tem".

Na v4: gostou do túnel do tempo ("incrível"), mas a saída dele travava (sumia, tela preta, cena nova); e a letra presa à parede, andando com a câmera e jogada no canto, "não é profissional nem bonito".

Na v5: o relógio que vira o ano, "top um montão". Reprovou: a música "não traz emoção" (uma faixa só, sempre no mesmo clima; ele quer "algo que vai variando, tipo a referência"),
os sons do final (torcida, trava, tilintar de metal: "nada a ver"), a logo baixa e em 3D (quer a logo original, como ela é) e o "preset escuro" nos takes ("chega a ficar estranho").

## Direção (a ideia, não a fórmula)
1. **Um fio só: o tema do evento.** Escreva em uma frase a pergunta que o vídeo faz e a resposta que ele dá. Virada da Honra: "neste ano, quem você honrou?" →
   Eli honrou os filhos mais do que a Deus → "nesta noite, nós escolhemos honrar" → "… honrarei aqueles que me honram, …" → a contagem vira 2027.
2. **O objeto do evento cruza a cena em doses pequenas** (o véu da referência; aqui, o aro e o ponteiro de cobre da arte): passa pela câmera, varre a tela trocando o take,
   vira túnel. Inteiro, só no clímax e no fecho. Nunca a mesma passagem duas vezes seguidas.
3. **Clímax na identidade, sem fogos**: o mostrador da arte anda um passo por batida (5 a 1, algarismo de metal), um respiro de silêncio (~0,25 s) e trava no ano novo. A câmera entra pelo "0" (como entrou na data da abertura), sai na luz
   e a **logo oficial** chega inteira, no centro da tela, reta, com as cores originais e ~6 s de tela. Nunca a logo redesenhada em 3D, nunca pedaço de logo aparecendo por um buraco. Logo pequena na arte? Use o contorno do arquivo grande com o degradê do original.
4. **A letra é a da logo**: linha FINA espaçada + linha FORTE, as duas na mesma largura, coladas (aqui Cinzel 400 × 900). Três jeitos de usar, conforme o take:
   - **reta e parada na tela, sempre.** Nunca tracking: letra que anda com a câmera entrega o truque. O movimento é só o da entrada (sobe da própria linha ou vira como placa de relógio, e um brilho corre uma vez) e a saída é limpa;
   - **atrás da pessoa** quando há parede ou céu livre e a frase continua legível (`letras.py` + `textos.py`; modelo em `exemplos/`): grande, perto da pessoa ou centralizada nela, com o relevo da parede. Parede de duas cores engana o recorte: ponha a frase numa cor só;
   - **na frente** quando não há (`FRENTE` no `filme.tsx`): eixo central, sempre na mesma linha de base, sobre a roupa ou o peito, nunca no rosto. Em lista ("honrar é ouvir, se curvar, abraçar"), a linha fina fica cravada e só a palavra forte troca, na batida. Margem mínima de 110 px;
   - **metal 3D** (`metal.tsx`) só nos momentos grandes: data, palavra do tema, contagem, logo. A imagem de baixo perde opacidade;
   - **digitada** (Montserrat leve) para a frase do narrador na abertura, com a tecla batendo no mesmo quadro (`TEC` no `filme.tsx` = `digita()` no `som.py`: mudou um, mude o outro).
   Legenda de fala: Montserrat 400 pequena, com a palavra que importa em 800.
   **Um motion entrega o próximo, sem quebra** (o que mais incomoda o usuário): nada de tela preta, clarão, tela chapada ou motion que surge pronto entre duas cenas. A cena seguinte já existe no fundo da anterior e a câmera nunca para: o último aro do túnel já é a multidão e o HONRAR chega no mesmo voo; a câmera entra no aro das fotos e sai no céu do versículo; o mostrador chega antes da 1ª batida e, na última, a câmera sobe até o ano novo no mesmo enquadramento que abre o final. A única parada seca é a de propósito, antes da história.
   Confira **toda** passagem com `costuras.py final.mp4 folha.jpg 9.36 52.6 56.7 ...`, quadro a quadro.
   **A passagem nasce do motion**: a câmera entra pelo "0" da data e pelo "O" de HONRAR (`Porta`), o aro abre a cena seguinte por dentro (`AroAbre`), o ponteiro varre, o take encolhe e vira foto na roda (`Roda`). Dentro do buraco vai o 1º quadro do take seguinte (`public/corte/*.jpg`: refaça se o take mudar).
5. **Banco de imagem de cinema** (`estilo-tac/scripts/broll_stock.py`) para o que não é a igreja: o ano passando, dinheiro, celular, céu, glória, fogos. Nunca show nem outra igreja no lugar da nossa.
   Coverr com marca "coverr+": fora. Clipe antigo do Mixkit só existe em 720p (troque 1080 por 720 no link).
6. **Cor natural nos takes da igreja** (`natural()` no `motor.py`): a qualidade do take fica como veio. Só acerta a exposição pela parte escura (rosto e roupa, não a parede), a luz alta com ombro, contraste leve só na luz e metade do balanço de branco. Pele real.
   Nada de preset escuro, trama de LED ou vinheta pesada em cima deles: a trama fica só na abertura, e a cópia de cinema cheia (`tela.py`), na história e nos motions. `noite()` só para cena de clima que não seja a igreja.
   **Desfoque de lente** (`foco=(x, y, raio)` no take): nítido no assunto e caindo devagar até a borda, sem recorte de pessoa. Só em alguns takes (fundo que distrai, close de emoção), nunca em plano geral. Confira que o rosto inteiro ficou nítido.
   Rosto escuro contra janela: `contraluz=.6` abre só a sombra. Parede clara pede sombra macia no rodapé enquanto há legenda (`Rodape` no `filme.tsx`) e letra atrás da pessoa em azul-marinho.
   Não aproxime mais do que o take pede: rosto ocupando a tela toda incomoda. Gravação na horizontal resolve.
7. Imagem literal a cada 0,4 a 0,8 s nos trechos rápidos (`arquivo-ensaio`); a história bíblica respira mais, sem LED.
8. **Palavra e imagem dizem a mesma coisa**: "É ABRAÇAR" pede abraço na tela, "É OUVIR" pede ouvido. Brasa e faísca só onde há fogo na cena.
**Nunca deixe um trecho cair em "take + voz + música".**

## Passo a passo
`S=.claude/skills/aftermovie-cinema/scripts` · `export PROJETO=~/projetos/<nome>`
1. Takes do Drive (`python3 -m gdown --folder`) → `python3 $S/triagem.py $PROJETO/takes --saida $PROJETO/triagem`. **Olhe todas as folhas.**
   Fora: bebê ou criança em destaque, mão no nariz, bocejo, celular, cara estranha, chão. Se a criança estiver num take que vale
   muito: `borra=[(seg, x, y, raio), ...]` no take desfoca só o rosto, acompanhando.
2. Falas: transcreva, escolha 4 a 6 frases completas. **Voz do pastor: `audio-profissional/scripts/voz_maxima.py GRAVACAO.wav pasta --de X --ate Y --texto "..."`**
   (reconstrói a voz como se fosse gravada de perto; no teste v7 a nota foi de 1,1–1,6 para 3,2–3,5, a mesma da narração de estúdio). Nunca misture a gravação original por baixo: era ela o "muito ruído" da v6.
   Escolha frase a frase, palavra certa primeiro. Frase em que toda reconstrução inventa palavra sai do vídeo ou vira narração (caso do "Ninguém sabe o dia de amanhã"). Corte sempre no silêncio, com ~0,07 s de folga antes da palavra.
3. Música: **trilha em movimentos, que conta a história junto** (a referência vai de piano sozinho a orquestra, quase some, volta maior, aperta, explode e resolve). Uma ou duas faixas **do mesmo tom**, cortadas por frase musical (`por(...)` no `som.py`):
   piano na pergunta → cordas quando a igreja aparece → parada seca → cordas escuras na história → a esperança entra na frase da virada ("um menino escolheu ouvir") → auge na palavra do tema → respiro na oração → quase nada no versículo → subida na contagem → orquestra cheia no ano novo → acorde final que se apaga na logo.
   Emende sempre no começo de frase e no tempo forte, com ~0,3 s de cruzamento e a sala da anterior soando. Meça a batida com `beat_this` e leve a faixa ao andamento do vídeo (`rubberband`, até ~4%). A força da música muda ~10 dB entre o respiro e o auge.
   Trilha do teste v6: "Passage Of Time" (80 bpm, levada a 77) + "Ashes Of A Fallen Year", de Scott Buckley, CC BY 4.0 (**crédito obrigatório no post**), via free-stock-music.com. Outro vídeo da mesma série = outra música.
4. `plano.py`: tempos sempre em batidas (`b1`, `b3`); boca aparecendo = `ini` calculado para a fala casar com a imagem.
5. **Base** (takes, cor, cortes, sem texto): `motor.py cache`, `motor.py foto folha.jpg 1 5 9.4 ...`, **olhe**, `motor.py pessoa` (recorte do pastor de costas) e `motor.py render INI FIM parte.mp4` em 8 partes.
6. **Motions em Remotion** (`remotion/`, copie para `$PROJETO/rm`, `npm i`): a base entra em `public/base.mp4`; `node stills.mjs 9.3 17.2 80.5` mostra quadros soltos, `node video.mjs INI FIM saida.mp4` renderiza;
   `python3 tela.py entrada.mp4 saida.mp4 N` dá o acabamento de LED. Refez só um trecho? Passe a lista `arquivo:primeiro_quadro:quantos,...` no lugar da entrada. Passagens da `transicoes-gl` em trechos curtos cortados à parte (queima de filme na chegada do profeta, dissolução no menino → Samuel), nunca no vídeo inteiro.
   Letra com degradê que muda de cor no meio da cena: use `backgroundImage`, nunca `background` (vira um retângulo cheio). Trocou a base num trecho que tinha passagem da `transicoes-gl`? Refaça a passagem ali.
   Textura de foto no 3D: só monte a cena depois que todas carregarem, senão ela sai vazia.
   Antes do Remotion: `python3 glifos.py` (letras e logo viram contorno 3D) e `letras.py filme LISTA base6.mp4 N` (`letras.py foto ...` confere). A saída é o `public/base.mp4`.
   Som: `som.py` → `efeitos-sonoros/scripts/cinema.py montar $PROJETO/som/cinema.json --saida final.mp4` → leia `som/prova.md`. Os tempos são os do teste: refaça, cada som com o porquê.
   `audivel.py` mostra som por som se ele se ouve ou se some na música.
   Som deste tipo de vídeo: o lugar de cada cena o tempo todo (capim e ovelhas em Siló, rua, igreja cheia, noite), tipo de metal em cada algarismo da data, tecla em cada letra digitada, clique de câmera quando o take vira foto, relógio grave e sala em cada passo do mostrador (sem trava de metal), um golpe fundo no ano novo e só ar e grave na chegada da logo (sem torcida, sem tilintar), ar e tique em cada aro do túnel (tempos calculados pela mesma conta da animação). A música desce nesses pontos para eles aparecerem.
   `python3 $S/cobertura_voz.py final.mp4` diz quanto a voz está à frente em cada frase (mínimo ~13 dB).
7. `revisao-final` e só então entregue. Em aftermovie ela acusa cada pausa com música como silêncio (é de propósito); os outros avisos,
   como fim de palavra cortado, prove um por um na gravação original e conte ao usuário.

## Chegaram os takes: é só encaixar
`motor.py vagas` lista cada cena da igreja com número, segundo e duração. Escreva `$PROJETO/takes.json`:
`{"7": {"a": "/caminho/take.mp4", "i": 3.2, "fy": 0.4}}` (i = segundo do take, fy = altura do rosto) e renderize a base de novo.
Corte, texto, motion e som não mudam.

## Regras que valem sempre
- Voz ~13 dB à frente; a música começa a baixar 0,45 s antes da fala e volta em 0,9 s. Corte brusco só nas duas paradas de propósito.
- Take em pé de baixa qualidade: três painéis lado a lado (`tri=[...]`), nunca esticado na tela toda. Take 4K em pé: corta 16:9 com `fy`.
- Cena de série: corte que deixe a marca do canal fora do quadro (`fx`, `z`) e evite trecho com legenda queimada.
- Versículo: confira o texto e a versão na fonte. Trecho com reticências e referência completa.
- **Takes reais do evento**: `exemplos/virada-da-honra-v8/` (leia o `LEIA.md`): horizontal na base, verticais em trio lado a lado, `falas.py` como única fonte de tempo para legenda e som.
- Exemplo completo com narração do Gemini e cenas alongadas: `exemplos/virada-da-honra-v7/`. No Remotion, `local()` e `video()` alongam um trecho sem mexer no resto.
- **Narrador: voz grave e reverente do Gemini**, gerada pelo usuário (`VOZ-GEMINI.md`, modelo "trailer bíblico"; aprovada em 31/12/2026). Não acelere: se ela respira mais, alongue a cena. As falas e os cortes moram num `falas.json` (início no vídeo, de, até).
- Voz do narrador nunca em cima de lábio mexendo: no recado de Deus, mostre quem **ouve** (boca fechada, olhos fechados).
- Nada de zoom de entrada em todo take, efeito sem motivo na imagem ou pessoa recortada para desfocar o fundo (o desfoque de lente do item 6 pode).
- **Imagem (v10, 01/01/2027):** só take de qualidade: sem estouro, mão no rosto, cabeça cortada, TV listrada ou zoom digital no pastor; torto se endireita, tremida se estabiliza de leve. Entre takes, fusão suave de cinema; entrar e sair da história bíblica sempre com motion do evento, sem tela preta. Ferramentas e medidas: seção v10 do `exemplos/virada-da-honra-v8/LEIA.md`.
