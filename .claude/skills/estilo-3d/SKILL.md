---
name: estilo-3d
description: Animação 3D explicativa 9:16 com personagem e objetos ("e se...?", curiosidade, demonstração), no estilo Zack D. Films, feita em código com three.js. Usa o motor da skill pública /zach-d-films (artemnovitckii, MIT) com personagem, mãos, Terra, corda, carro, bola e cenários próprios. Use quando pedirem "vídeo 3D", "animação 3D", "estilo Zack D Films", "/zach-d-films", "e se..." com personagens. Para motion de telas e textos (sem 3D) use estilo-motion.
---

# Estilo 3D explicativo

Base: `/zach-d-films` de github.com/artemnovitckii/claude-animation-skills (licença em `LICENSE-zach-d-films`). O que é nosso: `sdf.js`, `pessoa.js`, `objetos.js`,
`shots.js` (exemplo completo: "corda em volta da Terra", 27,5 s, 10 cenas). `D=.claude/skills/estilo-3d` · `K=.claude/skills/estilo-motion`

1. `bash instalar.sh`. Projeto: `cp -R $D/motor ~/projetos/<nome> && cd ~/projetos/<nome> && npm i --ignore-scripts`.
   Playwright já instalado: `PW=$(node -e "console.log(require('path').dirname(require.resolve('playwright/package.json')))"); ln -s $PW node_modules/playwright; ln -s $(dirname $PW)/playwright-core node_modules/playwright-core`
2. **Roteiro** (70 a 85 palavras): pergunta "E se…" → o que parece óbvio → "Mas" → mecanismo → resposta que surpreende. **Conferir os fatos e as contas.** Salvar em `roteiro.txt`.
3. **Voz**: `voz_bruta.mp3` → `python3 $K/scripts/voz.py . --modelo small` → tempos em `falas.txt`. Número falado ("seis metros e vinte e oito") costuma sair com tempo ruim: conferir.
4. **`src/shots.js`**: `CAPTIONS` (1 a 3 palavras, `[início, texto, fim?]`), `FADES` (corte preto no "Mas"), `DURATION`, uma função por cena (2 a 4 s; a do mecanismo é a mais longa) e `SHOTS`.
   `update(t)` depende SÓ de `t` (o render é dividido em partes). Os exemplos do autor estão em `exemplos/shots_original_armadura.js`.
5. **Quadros**: `GL=swiftshader node render.mjs stills 0.5,3,7 st` → olhar TODAS as cenas, começo e fim, antes do render.
6. **Render**: `bash render.sh <duração>` em segundo plano (~6 min para 27 s, em 1080×1920) → `imagem.mp4`.
7. **Som**: `eventos.json` = `{duracao, sons:[{t,nome,vol}]}` (whoosh_ui, swoosh_quick, pop, ding, click, clique, tique, tecla, baque) → `python3 $K/scripts/mixar.py . --musica musica.mp3 --abaixo 8` (música sempre bem audível).

## Peças prontas
- `pessoa()`: `.setPose({junta:[x,y,z], drop})`, `.maos(esq, dir)` (0 aberta, .25 relaxada, 1 fechada), `.setMouth(abertura, sorriso)`, `.rosto({sobr, tris, olhar:[x,y], pisca, aberto})`, `ikArm` para pegar coisas. `bracoGigante(lado, curl)`.
- `objetos.js`: `terra`, `espaco`, `corda` + `Arco`/`LineCurve3`, `campo` (planetinha com grama), `arvore`, `nuvem`, `regua`, `bola`, `carro`, `rolo`, `seta`, `texto(t, altura, {cor, fundo})`.
- Forma orgânica nova: `malha(f, min, max, passo)` em `sdf.js`, com `smin` unindo `elip` e `capsula`. Evitar `makeHuman` do autor em primeiro plano (rosto tosco, mãos soltas).

## Cuidados aprendidos
- O quadro 9:16 é estreito: testar se rótulo, mão e cabeça não saem do quadro no começo e no fim do movimento.
- Legenda ocupa y 950–1030 de 1280: nada importante ali. Rótulo vermelho = `#b80f12` (o tom do render clareia).
- `LatheGeometry`: pontos sempre de baixo para cima, senão a luz inverte.
- Personagem reage em toda cena (sobrancelha, olhar, boca) e sempre há movimento de câmera.
