---
name: dez-estilos
description: Dez estilos de animação feitos 100% em código a partir de uma única corrida 3D (filme de anime, colagem de jornal, um contra todos, desenho "Dia 1", cidade de brinquedo, quadrinho neon, rabisco no Paint, corrida neon, caderno animado, floresta pintada), por engenharia reversa do Reel da @aisenseii. Use quando pedirem um desses estilos pelo nome, "os 10 estilos", "igual ao vídeo da vaca correndo" ou "o jovem correndo".
---

# Dez estilos, uma corrida

Situação: teste de 30/12/2026, **ainda sem aprovação do usuário**. Hoje só há a corrida do jovem de moletom amarelo; outra ação pede uma pose nova em `src/corredor.js`.

1. `bash .claude/skills/dez-estilos/preparar.sh ~/projetos/<nome>` e `pip install opencv-python-headless scipy beat-this`.
2. Prova: `bash prova.sh 14,44 1 2 3` (quadros em `prova/`). Clipe de 2,4 s em laço: `bash prova.sh "" 1 2 3` (em `clipes/`).
3. Apresentação: `montar.py prova`, depois `montar.py lista|cheia <quadro inicial> <final>` em partes paralelas. Som: `som.py` gera o `cinema.json` (montar um de cada vez: os dois usam o mesmo temporário).

## Como funciona
- `passes`: o personagem 3D sai em camadas (cor chapada, luz, contorno, volume). Cada estilo redesenha essas camadas em `estilos.py` (`s1` a `s10`).
- `camadas.html`: cenários desenhados em canvas, repetindo a cada 1980 px. Chão a 55 px por quadro, fundo mais devagar, frente mais rápido.
- Estilo desenhado troca de pose a cada 2 ou 3 quadros; os 3D (3, 5 e 8) andam a 30 por segundo.
- Números: 1 anime, 2 jornal, 3 um contra todos, 4 Dia 1, 5 cidade, 6 quadrinho, 7 Paint, 8 corrida neon, 9 caderno, 10 floresta. Amostras em `amostras/`.
- Cada estilo dura um compasso da música (125 BPM = 1,92 s).
