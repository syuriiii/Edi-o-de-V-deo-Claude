---
name: estilo-motion
description: Vídeo 100% motion graphics 9:16 (sem filmagem) no estilo "tech claro" tirado por engenharia reversa de um Reels de referência — fundo papel com pontos, legenda grande palavra por palavra, destaque em serifa itálica roxa com caixa de seleção, janelas de app/terminal, leque de cartões 3D, contador, adesivos inclinados, cursor, efeitos sonoros em cada ação. Use quando pedirem "vídeo em motion", "estilo motion", "motion nesse estilo", "igual ao vídeo do Zack D Films/Claude Code", "vídeo só com animação", ou inserções de motion nesse visual.
---

# Estilo Motion (tech claro)

Vídeo inteiro feito em código: roteiro → voz → `video.js` → render → mixagem. Leia o `MANUAL.md` antes (regras do estilo).
`K=.claude/skills/estilo-motion` · trabalhe em `~/projetos/<nome>/` (nunca no Git).

1. **Ambiente**: `bash instalar.sh` (raiz do repo, 1x). Para as mini cenas 3D: `cd ~/projetos/<nome> && npm i three`.
2. **Roteiro**: `roteiro.txt`, uma frase por linha, 60–90 palavras (20–30 s). Nada de número/resultado inventado.
3. **Voz**: gravação do cliente ou TTS (Magnific `audio_tts`, `eleven_v4`; demo = voz Vinícius Cordeiro, id 1281). Salve em `voz_bruta.mp3` e rode
   `python3 $K/scripts/voz.py ~/projetos/<nome> --modelo small` → encurta pausas, alinha com o roteiro e grava `falas.txt`
   (`palavra[índice|segundo]`). Se der AVISOS, confira: ou a voz errou, ou o roteiro.
4. **Mídia** em `midia/`: imagem, `.mp4` (vira sequência sozinho) ou pasta de quadros. Material do cliente primeiro.
   Sem material: `node $K/motor/mini3d.mjs ~/projetos/<nome> globo,barras,celular,foguete,casa,cadeado` (cenas próprias em
   `motor/cenas3d.js`; crie outras lá, do tema do vídeo, no mesmo padrão: função que monta e devolve `f => quadro`, f de 0 a 1 em loop).
5. **`video.js`**: parta de `exemplos/demo/video.js`. Troca de cena a cada frase; todo elemento entra numa palavra (`w(índice)`).
6. **Conferir antes**: `node $K/motor/render.mjs ~/projetos/<nome> --frames 0,1.5,4,...` → olhe os PNGs de `frames/` (2–3 por cena).
7. **Render**: `node $K/motor/render.mjs ~/projetos/<nome>` (~70 s para 25 s de vídeo) → `imagem.mp4` + `eventos.json`.
8. **Mixagem**: `python3 $K/scripts/mixar.py ~/projetos/<nome> --musica musica.mp3` → `final.mp4`. Mudou só som? Repita só este passo.
9. Entregue depois de olhar o vídeo pronto (transições inclusive) e de ouvir/transcrever a mixagem.

## API do video.js (tela 1080×1920; x,y = canto, exceto onde diz centro)
- `M.legendas("grupo | grupo com *destaque* | ...")`: roteiro INTEIRO, igual ao `roteiro.txt` (erra se divergir).
- `M.marcas([...])`: textinhos apagados do fundo. `M.cena(índice, c => {...})`: cena começa nessa palavra.
- `w(i, atraso)`: segundo em que a palavra i é dita. `M.fim`: duração.
- `c.janela({x,y,w,h,titulo,escura,in})` → `.linha(html,t,'ok|mut|lil|cor')`, `.digita(html,t,dur)`
- `c.leque({x,y (centro),w,h,passo,angulo,midias,in,jaAberto})` · `c.cartao({x,y,w,h,midia,legenda,rot,check,anim,de,flutua,in})`
- `c.palco({x,y,w,h,itens:[{midia,t,nome,legenda}]})`: cartão grande que troca de conteúdo
- `c.contador({x,y,w,h,titulo,de,ate,prefixo,sufixo,casas,t0,t1,in})` · `c.onda({x,y,w,h,nome,cor,t0,t1,in})` · `c.progresso({x,y,w,t0,t1,in})`
- `c.adesivo({x,y (centro),texto,cor:'verde',tam,rot,in})` · `c.pilula({x,y (centro),texto,cor:'escura|clara|cor|verde',in})` · `c.etiqueta({x,y,texto,in})`
- `c.selecao({x,y,w,h,fundo,in})` · `c.cursor([{t,x,y}...],[cliques])` · `c.chips({x,y,w,itens,ativo,t,in})` · `c.check(x,y,t)`
- `c.el({x,y,w,h,html,css,cls,anim:'sobe|pop|lado|fade',in,out})`: qualquer outra coisa · `c.on(t => ...)`: animação livre · `c.digita(el,html,t,dur)`
- Os efeitos sonoros entram sozinhos; extra: `M.som(t,'pop',vol)`.
- Cor da marca: no topo do `video.js`, `document.documentElement.style.setProperty('--cor', '#...')` (também `--cor2` texto, `--cor3` sombra do adesivo, `--clara`).
