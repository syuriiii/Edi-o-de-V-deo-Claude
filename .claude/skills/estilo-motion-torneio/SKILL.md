---
name: estilo-motion-torneio
description: Motion 9:16 a partir de uma ARTE pronta de torneio/campeonato/evento (jogador, bola, título 3D, data e endereço em recortes PNG). Câmera virtual com parallax, refletores acendendo, bola cruzando a tela, letras do título caindo uma a uma com impacto, brilho dourado, som sintetizado no quadro certo e final na arte oficial. Traz 3 versões (principal 10 s, arena 9 s, impacto 9 s). Use quando pedirem "motion do torneio", "motion do festival FJU", "anima essa arte do campeonato", "motion da arte com os elementos separados".
---

# Motion de torneio (arte oficial animada em 2.5D)

Aprovado no vídeo do Festival FJU. Recuperado do chat "Motions para torneio FJU".

1. **Peça os elementos separados** (PNG com fundo transparente): jogador, bola, título, cada letra do título, faixa de data, faixa de apoio,
   endereço, traço, e o **fundo limpo**. Animar por cima da arte achatada deixa blur feio atrás dos elementos: já foi reprovado.
2. Monte `~/projetos/<nome>/assets/` como no `MANUAL.md` §1. Arte, fotos e renders **nunca** vão para o Git.
3. `pip install numpy scipy "opencv-python-headless<4.11"`, e então
   `MOTION_PROJ=~/projetos/<nome> python3 .claude/skills/estilo-motion-torneio/src/render.py principal --preview --frames 0.8,1.25,2.4,3.5,4.4,5.6,6.5,9`
   → olhe os quadros com Read.
4. Ajuste tempos e textos em uma cópia de `src/scenes.py` (cada propriedade é função do tempo) e renderize sem `--preview`:
   `render.py` faz as 3 versões; `render.py principal | variacao_A_arena | variacao_B_impacto` faz uma.
5. Checklist do MANUAL §4 antes de entregar.
