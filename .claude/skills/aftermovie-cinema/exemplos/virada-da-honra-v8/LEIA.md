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
