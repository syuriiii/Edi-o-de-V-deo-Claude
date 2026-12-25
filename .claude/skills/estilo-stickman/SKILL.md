---
name: estilo-stickman
description: Vídeo animado de boneco-palito (stickman, stick figure) a partir de um roteiro, em 20 estilos (traço minimalista, TV retrô, pixel, quadro branco, cotidiano, suspense, anime, papel etc.). Usa o projeto aberto doorlessai/stickman-video-director (MIT). Use quando pedirem "boneco-palito", "stickman", "vídeo de palitinho", "whiteboard", "quadro branco animado", "lista os estilos de animação", "faz esse roteiro numa animação que combina" ou citarem um código de estilo de A1 a A10 ou de B1 a B10.
---

# Estilo boneco-palito (stickman)

Catálogo com nome, imagem e uso de cada estilo: `ESTILOS.md`. Código e guias do autor: `motor/` (licença em `LICENSE-stickman-video-director`).

## Os dois pedidos mais comuns

**"Lista os estilos"**: responder com os 20 estilos do `ESTILOS.md` (código, nome, para que serve, tipo de produção), sem instalar nada.
Mandar junto a galeria com os vídeos de amostra: https://claude.ai/artifact/XX5a6seQcE6MxfsQ4zK27T (só o dono abre).

**Roteiro + "faz numa animação que combina"**: escolher o estilo pelo roteiro, dizer qual foi e por quê em uma frase, e produzir. Não devolver a escolha ao usuário.

| O roteiro é... | Estilo |
|---|---|
| Reflexão, mensagem de fé, hábito, história curta que emociona | B10 |
| Explicação, passo a passo, comparação | B9 |
| Explicação com personagem expressivo, produto | B1 |
| Sono, ansiedade, psicologia do dia a dia | B2 |
| Curiosidade, mistério curto | B3 |
| Suspense, lenda urbana | B4 |
| Canal com mascote ou apresentador fixo | B5 |
| História absurda, golpe, humor rápido | B6 |
| Escolhas da vida, clima de videogame | B7 |
| Mito, lenda | B8 |

- Entre dois que servem, preferir o que sai só com código (A9 com o `motor-blocos/`, B3, B7, B9, B10).
- Estilos A (vídeo de IA) gastam mais créditos: usar quando o usuário pedir um deles ou quando o roteiro depender disso, e informar o custo.
- Sem outra indicação: vertical 9:16 e roteiro sem mudar as palavras. Voz: a gravação que ele mandar; sem gravação, voz do Magnific, e no B10 só legenda e som.

## Passo a passo

1. `bash instalar.sh` na raiz do repositório e `bash .claude/skills/estilo-stickman/preparar.sh`.
   O segundo baixa o projeto original completo, na versão testada, em `~/projetos/_stickman`.
   A cópia em `motor/` não tem sons, vídeos de referência nem as fontes de `assets/`: serve de consulta e de reserva.
2. **Estilo**: o que o usuário pediu ou, sem pedido, o da tabela acima.
3. Ler no projeto baixado o `SKILL.md` e os guias do estilo escolhido em `references/`. Assistir à referência do estilo antes de desenhar.
4. **Produção por tipo**
   - Só código: B3, B7, B9, B10 e o A9 ("bloquinhos") com o motor próprio em `motor-blocos/` (leia o `README.md` dele).
   - Código + imagens: B1, B2, B4, B5, B6, B8. Imagens geradas no Magnific do usuário.
   - Vídeo de IA: os outros A. O dono prefere animação em código; vídeo de IA só se ele pedir. Conferir o custo com `simulate_cost` antes.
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
