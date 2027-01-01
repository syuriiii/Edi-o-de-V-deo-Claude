# Virada da Honra com os takes reais (versão final v9, 163,6 s)
- `plano.py`: que take entra em cada segundo. Horizontal é a base; takes em pé entram em trio (`tri()`), cada painel com ponto de enquadramento próprio, subindo por cima do take anterior (nunca sobre fundo preto).
- `falas.py`: cada frase com arquivo, começo, fim e legenda. É a única fonte de tempo da fala: gera `caps8.json` e `frentes8.json` e o som lê a mesma lista.
- `som.py`: trilha por momento, um ganho de voz por bloco de fala (palavra solta não salta).
- `filme.tsx`: `local()` dá a cada trecho o relógio próprio; o que é novo vive em 2000 + tempo do vídeo.
- Abertura e história de Samuel vêm prontas da v7 (`r4.sh` mostra a emenda).
- Trocar take: mude a linha no `plano.py`, renderize só o bloco de quadros dele (`r2.sh`) e refaça do `r3.sh` em diante.
Erros pegos aqui: corte que cai exatamente em cima do quadro deixa 1 quadro preto (por isso o recuo de 0,0005 s no fim do `plano.py`);
letra sobre o 2027 de balões (a frase subiu e o take foi desacelerado para o número aparecer depois); letra atravessando o ventilador da parede.
Vídeo, áudio e fotos ficam fora do Git.

## v9 (final): o que mudou
- Ato final depois do 2027: a câmera entra no zero e sai no relógio real da parede à meia-noite, bênção do pastor, fachada à noite com "Um feliz 2027", anel abre na logo. Falas em `falas_fim.py`, contadas a partir de `LV`.
- `motor.py natural()`: cada take é medido uma vez (luz mediana, contraste, saturação) e levado para perto do meio da turma, com limite curto. Cena noturna fica como está.
- `pente.py`: folha com começo, meio e fim de todos os takes, mais as medidas. Rode e OLHE antes do render final; take escuro, torto, estourado, de costas ou com texto de outra hora sai.
- Ordem: `falas.py` → `motor.py render` → `som.py` → `v9_mont.sh` → `v9_render.sh` → `v9_fim.sh`.
- Pedaço de base que começa um quadro antes do take dá quadro preto: varra o vídeo pronto inteiro com blackdetect.
- Música: medir `musica.wav` contra `voz.wav` só onde há fala. A versão final ficou 9 a 11 dB abaixo da voz (13 a 15 estava baixo demais).
- Disco: cada render do Remotion deixa ~550 MB em /tmp; o `v9_render.sh` dá uma pasta temporária a cada trecho e apaga ao acabar.
- Só confira o arquivo exportado depois que o ffmpeg terminar (MP4 pela metade abre com erro).

## v10: refino de imagem (o áudio da v9 foi aprovado e ficou)
- **Entrada na história bíblica (`Volta` em `filme.tsx`)**: a cena da igreja, ainda em movimento, recua para dentro do aro do relógio, os anos descem de 2026 a 1100 a.C. e a câmera entra no aro já na primeira imagem da história. Nunca tela preta com "boom". O último quadro do motion tem que ser igual ao primeiro da história, e o acabamento (`tela8.py`) muda de força aos poucos no giro.
- **Escolha de take**: `v10_mede.py` mede estouro, foco e tremida de todos os brutos; `v10_melhor.py` monta a folha com as melhores janelas. Fora: mão no rosto, cabeça cortada, TV com listras, zoom digital no pastor, take de costas quando há rosto. Olhe o take inteiro, não só o meio (a mão pode ir ao rosto no fim).
- **Cor (`natural()`)**: comprime só a luz alta com filtro guiado; parede e roupa clara não estouram e o rosto fica natural. Meta: estouro perto de 0% no `pente.py`.
- **Prumo**: `v10_niv.py` → `v10_prumo.py` → `v10_prumo_json.py` mede o giro pelas colunas e portas. Letreiro inclinado costuma ser perspectiva, não use como referência.
- **Estabilização**: vidstab leve dentro do `cache()` (suavização 18, limite de 3% do quadro): tira o tranco e mantém a mão. Confira com `v10_trem.py`.
- **Câmera lenta** sempre com quadros interpolados (`minterpolate`); repetir quadro dá picotado. Confira se o bruto não acaba antes do take (quadro congelado).
- **Troca de take**: fusão de 0,3 a 0,45 s somada na luz, centrada na batida, com os dois takes em movimento. Sem clarão. Corte seco só nas palavras grandes.
- Ao trocar transição na base, tire também o motion que a acompanhava (sobrou um ponteiro cruzando a tela) e o som dela. `takes.json` antigo troca take pela posição: apague ao mudar a lista.
