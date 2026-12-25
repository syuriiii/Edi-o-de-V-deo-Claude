# Mundo de blocos em código (A9 sem vídeo de IA)

Motor próprio em three.js: tudo é cubo de verdade, com sombra, oclusão nos cantos e estado de abandono bloco a bloco.
Primeiro vídeo feito com ele: "A casa abandonada" (1080×1920, 30 fps, 62,6 s, 21 cenas). Sem gastar crédito com vídeo.

## Arquivos
- `src/vox.js`: malha de blocos. Cada bloco tem cor boa (`c`) e cor velha (`b`), o momento da troca (`t`, 0 a 1) e o modo
  (`m`: 0 fixo, 1 aparece, 2 cai, 3 balança, 4 folha). `U.uD` de 0 a 1 envelhece o cenário; voltar para 0 reconstrói.
- `src/boy.js`: personagem articulado (braço e perna por alvo de mão e pé, caminhada sem deslizar, piscada, respiração).
- `src/ext.js` casa e jardim · `src/room.js` sala (trinca, goteira, poeira, janela, livro, celular) · `src/sets2.js` quarto com despertador e fachada da FJU com a logo oficial.
- `src/shots.js`: as cenas, com o tempo da fala original (`V(t)` converte para o tempo final).
- `src/main.js`: cor, brilho, legenda branca com sombra e passagem em blocos (`tr`).
- `voz.py` respiros, tempos e legendas · `mix.py` música, efeitos e volume · `render.sh` render em 4 partes · `see.sh` folha de quadros · `fecha.sh` junta imagem e som.

## Como usar em outro roteiro
1. Copiar a pasta para `~/projetos/<nome>/motor` (os `.py` e o `render.sh` ficam um nível acima) e rodar `npm i --ignore-scripts three@0.169.0 @fontsource/poppins`.
2. Copiar `estilo-retro-fju/motor/public/logo/fju.png` para `motor/assets/`. Trocar o caminho do projeto no `render.sh` e no `see.sh`.
3. Voz (gravação ou `audio_tts`), transcrever com tempo por palavra em `audio/palavras.json`, ajustar pausas e legendas no `voz.py`.
4. Escrever cenas novas no `shots.js`. Não repetir as cenas da casa; reaproveitar o motor, o personagem e os cenários que servirem.
5. Conferir com `see.sh` antes do render completo (cerca de 0,8 s por quadro em cada uma das 4 partes, uns 7 min para 1 min de vídeo).

## Aprendido
- Cabeça grande: afastar a câmera, senão o rosto tapa a janela, o livro ou a logo. Nada importante abaixo de 70% da altura (legenda).
- Mão preta na frente do rosto parece boca: levar o braço para o lado.
- Desgaste por mancha (`dec`), não por bloco solto, que vira camuflagem.
- Com `faster-whisper`, usar `av==16.1.0`: a versão mais nova falha em `metadata_errors`.
- O tempo por palavra do Whisper adianta a palavra depois de pausa (até 0,5 s). Corrigir pelo silêncio real do áudio (`silencedetect`) e salvar em `audio/palavras_ok.json`, que é o que o `voz.py` lê.
- Efeito em cima do começo de uma palavra come a palavra: transcrever a mixagem pronta e comparar com o roteiro; baixar o efeito onde divergir.
- Cena de costas: o personagem precisa de cabelo na nuca (já está no `boy.js`).
- Sons do primeiro vídeo: gerados no Magnific (`audio_sfx_generate`, 5 créditos por segundo). Músicas: Mixkit, "Silent Descent" (tensão) e "A New Life" (virada), de Eugenio Mininni.
