# v8: a Virada da Honra com os takes reais (141,8 s)
- `plano.py`: que take entra em cada segundo. Horizontal é a base; takes em pé entram em trio (`tri()`), cada painel com ponto de enquadramento próprio, subindo por cima do take anterior (nunca sobre fundo preto).
- `falas.py`: cada frase com arquivo, começo, fim e legenda. É a única fonte de tempo da fala: gera `caps8.json` e `frentes8.json` e o som lê a mesma lista.
- `som.py`: trilha por momento, um ganho de voz por bloco de fala (palavra solta não salta).
- `filme.tsx`: `local()` dá a cada trecho o relógio próprio; o que é novo vive em 2000 + tempo do vídeo.
- Abertura e história de Samuel vêm prontas da v7 (`r4.sh` mostra a emenda).
- Trocar take: mude a linha no `plano.py`, renderize só o bloco de quadros dele (`r2.sh`) e refaça do `r3.sh` em diante.
Erros pegos aqui: corte que cai exatamente em cima do quadro deixa 1 quadro preto (por isso o recuo de 0,0005 s no fim do `plano.py`);
letra sobre o 2027 de balões (a frase subiu e o take foi desacelerado para o número aparecer depois); letra atravessando o ventilador da parede.
Vídeo, áudio e fotos ficam fora do Git.
