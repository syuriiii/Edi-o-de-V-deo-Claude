---
name: dez-estilos
description: Vídeo 9:16 de história animada em 10 estilos feitos 100% em código, sem créditos de IA - filme de anime, colagem de jornal, um contra todos (plateia vermelha), desenho "Dia 1", cidade de brinquedo 3D, quadrinho neon, rabisco no Paint, corrida neon, caderno animado e floresta pintada. O mesmo personagem corre, anda, para, fala, comemora, ora ou fica triste em qualquer estilo, com cores e textos trocáveis por um roteiro.json. Use quando pedirem um desses estilos pelo nome, "os 10 estilos", "os 10 tipos de animação", "igual ao vídeo da vaca correndo", "o jovem correndo", ou uma história curta animada com troca de estilo. Para boneco-palito use estilo-stickman; para colagem narrada tipo Vox use estilo-vox.
---

# Dez estilos de animação

**Os 10 estilos foram aprovados pelo usuário em 31/12/2026** (teste da corrida). As ações além de correr, as cores e os textos trocáveis vieram depois: mostre a folha de prova antes do render na primeira vez.
Veja `amostras/01.jpg` a `10.jpg` (a corrida aprovada) e `amostras/exemplo.jpg` (outras ações).

## Fluxo
```bash
D=.claude/skills/dez-estilos; P=~/projetos/<nome>
bash $D/preparar.sh $P && cd $P           # menos de 1 min
# escreva roteiro.json (modelo: exemplo.json)
python3 produzir.py roteiro.json --prova  # folha.jpg com 1 quadro por cena. Na 1ª vez gera personagem e cenários (~5 min: rode em segundo plano)
python3 produzir.py roteiro.json          # video_mudo.mp4, ~15 s por cena de 2 s; só refaz a cena que mudou
```
Depois: som, `revisao-final` e entrega.

## roteiro.json
`cores` (opcional): `pele`, `camisa`, `calca`, `cachecol`, em hexadecimal. Valem para o vídeo todo: é o mesmo personagem.
`cenas`: lista de `{estilo, acao, dur, textos}`.

**Ações**: `correr`, `andar`, `parado`, `falar`, `comemorar`, `orar`, `triste`. O cenário anda na velocidade da ação e para com ela.

| Estilo | Bom para | `textos` |
|---|---|---|
| `anime` | esperança, começo, viagem | nenhum |
| `jornal` | notícia, denúncia, "o que aconteceu" | `jornal`: [linha 1, linha 2], `etiqueta` |
| `plateia` | pressão, julgamento, solidão | nenhum |
| `dia1` | desafio, rotina, humor | `placar`: [nome, valor, nome, valor], `placa` |
| `cidade` | cotidiano, dado leve | `balao` |
| `quadrinho` | virada, ação, grito | `grito` (1 palavra) |
| `paint` | piada, sinceridade | `rabisco`: [linha 1, linha 2] |
| `corrida` | comparação, meta, superação | `led`: 4 palavras, `corredor`, `marca`, `rival1` e `rival2`: [nome, valor] |
| `caderno` | memória, capítulo, reflexão | `caderno` |
| `floresta` | paz, fé, final | nenhum |

Texto que falta no roteiro usa o do teste ("ELE NÃO PAROU", "SEM PLANO"): **preencha todos os textos** das cenas de `jornal`, `dia1`, `quadrinho`, `paint`, `corrida` e `caderno`.

## Direção
- Escolha o estilo pela emoção da frase, não pela ordem da tabela. Um vídeo não precisa dos 10: 3 a 6 contam melhor uma história.
- Alterne claro e escuro, e desenho e 3D. Deixe o mais forte (`quadrinho` ou `plateia`) para a virada.
- Texto curto: até ~11 letras por linha no jornal, ~15 no rabisco, ~22 no caderno. Ele diminui sozinho para caber, mas perde força.
- Com narração (o usuário gera a voz no Gemini: `VOZ-GEMINI.md`), espere o áudio e use os tempos das frases em `dur`. O personagem que fala não tem a boca sincronizada com a voz.
- Sem narração, corte no compasso: `dur` = 240 ÷ BPM (o teste usou 125 BPM = 1,92 s).

## Som
Padrão aprovado: som de cinema em camadas (skill `som-de-cinema`, se já estiver no repositório; senão, `efeitos-sonoros`), música do Mixkit. Cada estilo com o som do seu material:
anime vento · jornal papel rasgando e caneta · plateia torcida e golpe · dia1 mola e pop · cidade trânsito · quadrinho golpe e chuva · paint clique e rabisco · corrida whoosh · caderno folha virando · floresta pássaros e brilho.
Um só golpe grande por vídeo. `som.py` é o `cinema.json` do teste, para copiar. Monte um vídeo de cada vez: o `cinema.py` usa o mesmo temporário.
A `revisao-final` acusa "SILÊNCIO/RESPIRAÇÃO" em vídeo sem narração: é esperado, justifique. Os outros alertas valem.

## Vídeo de lista (o do teste: lista dos nomes ao lado do cartão)
`bash prova.sh "" 1 2 3 4 5 6 7 8 9 10` (clipes da corrida, precisa de `ACAO=correr` já gerado pelo `produzir.py` e da `cidade`), depois `python3 montar.py prova` e `montar.py lista|cheia <quadro inicial> <final>`.

## Por dentro (para acrescentar)
- **Ação nova**: uma entrada em `ACOES` no `src/corredor.js` (pose por fase de 0 a 1, em laço), o nome em `ACOES` do `produzir.py` e a linha `VEL,NC` do `estilos.py`.
- **Personagem**: sai em camadas (cor, luz, contorno, volume) em `passes/<ação>/`, e cada estilo redesenha essas camadas em `estilos.py` (`s1` a `s10`).
- **Cenários**: `camadas.html`, repetindo a cada 1980 px; a cidade é 3D (`src/cidade.js`).
- Desenho troca de pose a cada 2 ou 3 quadros de propósito. Não "suavize".
- Ainda não faz: sentar, ajoelhar, dois personagens na mesma cena, outro rosto ou cabelo. Avise o usuário antes de prometer.
