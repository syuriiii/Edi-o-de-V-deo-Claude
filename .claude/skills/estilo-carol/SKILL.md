---
name: estilo-carol
description: Estilo de edição dos Reels da Carol Alves (marketing; "vídeo da Carol", "skill da Carol", "estilo Carol"). Reconstruído por engenharia reversa (reverse-edit) de um Reel de referência — legenda pequena branca ao lado do rosto, destaques brancos em CAIXA ALTA Creato Display Medium fixos na composição, que trocam de lado e entram palavra a palavra (pilha/escada), punch-in seco leve e zoom de continuidade suave no rosto, tela dividida com foto em cima e quem fala embaixo (ANTES × AGORA), destaque estilo Ingrid (Creato ExtraBold + Garamond itálica) abaixo dela em alguns momentos, transição com whoosh na troca de take, som de câmera e pop nos destaques, trilha com ducking, entrega 4K + 1080. Sem telas cheias com escrita. Render no Remotion.
---

# Estilo Carol

Leia o `MANUAL.md` inteiro antes de editar. Fluxo:

1. `bash instalar.sh` (raiz do repo).
2. `E=.claude/skills/fluxo-rapido/scripts/editar.py` →
   `python3 $E preparar --cliente carol --fonte "<link Drive>" --projeto ~/projetos/<nome>` (cor padrão + transcrição).
   Se o Drive tiver um vídeo de REFERÊNCIA, tire ele de `brutos/` antes (não é material de corte).
3. Decupagem (manual da `decupagem-profissional`): `trabalho/cortes.json` → `python3 $E decupar --projeto ...`.
   Use `{"arq":N,"ini":..,"fim":..,"exato":true}` sempre que o decupar avisar palavra cortada, e para pular
   um erro no meio da frase (ex.: "Realize o plan…" → retomada certa). Confira o RMS se o Whisper juntar o erro na palavra.
4. Retranscreva o `audio/voz_df.wav` (faster-whisper large-v3-turbo, word_timestamps, sem VAD) → tempos exatos
   e prova de que não sobrou contagem/erro.
5. Projeto Remotion: copie `remotion/` desta skill para `~/projetos/<nome>/remotion`, `npm ci`, copie as fontes de
   `fontes/` para `public/fonts/` (+ `../estilo-ingrid-villarraso/fontes/AppleGaramond-BoldItalic.ttf` para o destaque
   estilo Ingrid), `final/decupado.mp4` e as fotos para `public/`. Qualidade máxima: MANUAL §7 (base 4K + `--scale=2`).
   `python3 scripts/rosto.py --projeto ...` → `src/faces.ts` + SEGS para o `plan.ts`.
6. Escreva o `src/plan.ts` (modelo: `exemplos/plan_virginia.ts`; stills do 1º vídeo em `exemplos/stills_virginia.jpg`): ZOOM, CAPS, HLS, FULLS, CARDS.
7. Stills (`npx remotion still ... --frame=N --scale=0.33`) de TODAS as cenas → corrija → render `--muted`.
8. `python3 scripts/mixar.py --projeto ... --video final/edit_mudo.mp4 --saida final/<nome>.mp4 --musica <trilha>`.
9. `python3 $E conferir --projeto ... --video final/<nome>.mp4` e entregue em `/home/user/entregas/<nome>/`.
