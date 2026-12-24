---
name: estilo-festival
description: Estilo do vídeo do Festinal no Society (chamada de evento, futebol, FJU, galera, convite) - Reels 9:16 com legenda 3D em que as letras levantam uma a uma e a câmera avança e atravessa o texto, palavra-chave em amarelo neon, serif itálica dourada, legenda normal pequena amarela, bola 3D voando na câmera para tapar o corte, efeitos sonoros e arte oficial no final com fogos. Use quando pedirem "estilo do festival", "estilo Festinal", "igual ao vídeo do Festinal", "legenda 3D que vem perto", "transição da bola", "vídeo de convite do evento" ou "chamada do campeonato".
---

# Estilo Festival (Festinal no Society)

Leia o `MANUAL.md` inteiro antes. Trabalhe FORA do repo: `P=~/projetos/<nome>` · `K=.claude/skills/estilo-festival`.
Tudo do vídeo fica em **um** arquivo, `$P/projeto.json` (modelo: `exemplos/projeto.exemplo.json`; caminhos relativos a `$P`).

1. `bash instalar.sh` (1x por conversa). Copie bruto, áudio do gravador (se houver), artes e sons para `$P`.
2. **Sincronia**, se o áudio veio separado: `python3 $K/scripts/sincronia.py gravador.m4a bruto.mp4` → `audio.atraso`. O valor tem que ser igual em todos os trechos.
3. `python3 $K/scripts/transcrever.py <áudio>` → tempos das palavras. Data, número e nome: confira nas duas gravações; se divergir, avise o usuário.
4. Escolha os cortes (skill `decupagem-profissional` + MANUAL §2), preencha `cortes` e rode `python3 $K/scripts/cortar.py $P`. Ele imprime a conta "final = vídeo − X" para passar os tempos das palavras para o vídeo cortado.
5. **Voz**: `ffmpeg -i gravador.m4a -ac 1 -ar 48000 $P/voz_original.wav` e `limpar_voz.py` com o Python do ambiente da skill `tratamento-voz` (`~/.venvs/clearvoice/bin/python`; se não existir, rode a instalação de lá).
6. Preencha `destaques`, `normais`, `transicoes`, `objetos`, `setas`. `node $K/scripts/render.js $P --medir` → só siga com `ok` (ou sobreposição que você olhou e aceitou).
7. Quadros antes do render: `node $K/scripts/render.js $P $P/teste 0 2.5 8.5 ...` → olhe com Read. Nada em cima de rosto.
8. `python3 $K/scripts/mixar.py $P` (som) e `node $K/scripts/render.js $P $P/out all` (~1 min por 30 s de vídeo).
9. `bash $K/scripts/montar.sh $P $P/out $P/final.mp4`.
10. Checklist do MANUAL §8 e skill `revisao-final` (`revisar.py final.mp4`) antes de entregar.

**Ajuste depois de pronto:** só som → refaça `mixar.py` e `montar.sh`. Só um trecho da imagem → `render.js $P $P/out 595-881` e `montar.sh`.
