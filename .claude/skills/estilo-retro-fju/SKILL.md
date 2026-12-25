---
name: estilo-retro-fju
description: Estilo "Retro FJU" da retrospectiva da FJU (Força Jovem Universal) - vídeo horizontal 16:9 com estética de fliperama, pixel e anos 80/90/2000. Cada evento é uma fase num mapa do ano; TV de tubo com a arte oficial, janelas de computador antigo, letreiro de blocos, "Jogador 1" para apresentar quem fala, passagens em pixel e sons 8-bit na batida. Use quando pedirem "vídeo retrô", "Retro FJU", "retrospectiva da FJU", "estilo videogame" ou "estilo pixel".
---

# Estilo Retro FJU

**Situação (2026-12-25): versão 3 montada (`motor/src/filme.tsx`, 5:01): Yuri com a camisa da FJU em blocos (armadura) e a fase especial Torneio no Society antes do Encontro Jovem. Leia as partes "Versão 2" e "Versão 3" do manual, que valem sobre as anteriores.**

1. Leia o `MANUAL.md` inteiro.
2. Fala: skill `decupagem-profissional` (bruto do iPhone: `conversao-hdr` antes). Voz: `tratamento-voz`.
3. `mkdir -p ~/projetos/retro-fju/remotion && cp -r motor/. ~/projetos/retro-fju/remotion/ && cd ~/projetos/retro-fju/remotion && npm i`.
   Copie `scripts/`, baixe o Drive em `drive/` e a música em `musica/`; rode `sons.py`, `prep.py` e `prep2.py`, converta `public/sfx_real/*.mp3` para `public/sfx/*.wav`; gere `public/musica.wav`.
4. `node render.mjs stills 20,150,300` (quadros) · `node render.mjs video saida.mp4 [ini-fim]` · `scripts/folha26.py saida.jpg t_ini t_fim .5 .9` (folha com o nome de cada cena). Dúvida de Remotion: skill `remotion-best-practices`.
5. Entrega só com a skill `revisao-final` liberada.
