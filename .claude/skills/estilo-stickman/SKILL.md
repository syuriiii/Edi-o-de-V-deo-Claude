---
name: estilo-stickman
description: Vídeo animado de boneco-palito (stickman, stick figure) a partir de um roteiro, em 20 estilos (traço minimalista, TV retrô, pixel, quadro branco, cotidiano, suspense, anime, papel etc.). Usa o projeto aberto doorlessai/stickman-video-director (MIT). Use quando pedirem "boneco-palito", "stickman", "vídeo de palitinho", "whiteboard", "quadro branco animado" ou citarem um código de estilo de A1 a A10 ou de B1 a B10.
---

# Estilo boneco-palito (stickman)

Catálogo com nome, imagem e uso de cada estilo: `ESTILOS.md`. Código e guias do autor: `motor/` (licença em `LICENSE-stickman-video-director`).

1. `bash instalar.sh` na raiz do repositório e `bash .claude/skills/estilo-stickman/preparar.sh`.
   O segundo baixa o projeto original completo, na versão testada, em `~/projetos/_stickman`.
   A cópia em `motor/` não tem sons, vídeos de referência nem as fontes de `assets/`: serve de consulta e de reserva.
2. **Estilo**: se o usuário não escolheu, recomendar um só pelo `ESTILOS.md`. Mensagem que emociona → B10. Explicação → B1 ou B9.
3. Ler no projeto baixado o `SKILL.md` e os guias do estilo escolhido em `references/`. Assistir à referência do estilo antes de desenhar.
4. **Produção por tipo**
   - Só código: B3, B7, B9, B10.
   - Código + imagens: B1, B2, B4, B5, B6, B8. Imagens geradas no Magnific do usuário.
   - Vídeo de IA: A1 a A10. Conferir o custo com `simulate_cost` antes.
5. Vídeo novo = cenas, poses e gestos novos. Não reaproveitar cena, personagem ou música das amostras do autor.
6. Projeto e renders em `~/projetos/<nome>/`, nunca no Git.

## O que vale sobre os guias do autor

- Texto e voz em português do Brasil. Voz: gravação do usuário ou Magnific (`audio_tts`). Os guias recomendam OpenSpeaker e APIMart, que são parceiros do autor: não são necessários.
- Música pronta com licença, nunca gerada, sempre bem audível sob a voz.
- Entrega só depois da skill `revisao-final`.

## Testado em 25/12/2026 (versão cfe229e)

- `python3 examples/b10-window/render.py --out <pasta nova>`: 20 s, 1080×1920, 60 fps, com som, em ~30 s. Tem `--test` para 5,5 s.
- `motion.cjs` desse exemplo traz caminhada, parada e contato da mão. É a melhor base para o B10.
- O comando `autopilot.mjs init` não atende o B10: o autor manda escrever o código da cena no projeto.
- O exemplo `examples/b1` não passa na conferência atual do próprio autor (mais de 2,5 s sem movimento). Não usar como base.
- Poppins, Comic Neue, Caveat e Nunito do pacote têm os acentos do português.
