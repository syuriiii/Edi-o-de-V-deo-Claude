---
name: estilo-sin
description: Estilo de edição da Sin Seguros (corretora de seguros; "skill da Sin", "vídeo da Sin", "Sin Seguros", "Sim Seguros"). Mesma lógica da TAC com a identidade preto + amarelo #EBD84D — Reels 9:16 com decupagem sem retakes, legenda CapCut em Staatliches com caixinha amarela, MUITAS legendas de destaque e pills com ícone, motions explicativos em Remotion com as ondas do globo da logo (proteção, comparação, passos, número, barras, lista), efeito sonoro em tudo e assinatura animada da Sin no final. Use quando pedirem vídeo da Sin Seguros ou mandarem bruto dela.
---

# Edição Reels Sin Seguros

Leia o `MANUAL.md` inteiro antes. Trabalhe FORA do repo (`~/projetos/<nome>/`). `K=.claude/skills/estilo-sin` · `E=.claude/skills/fluxo-rapido/scripts/editar.py`

1. `bash instalar.sh` (1x por conversa).
2. `python3 $E preparar --cliente sin --fonte "<link|pasta|arquivos>" --projeto $P` → leia `resumo.md`.
3. Decupagem: leia `decupagem-pro/references/manual_decupagem.md` e escreva `trabalho/cortes.json` (melhor take de cada frase;
   sem retake, bastidor, "ééé", silêncio). O bruto da Sin costuma vir bagunçado: confira também o MANUAL §2.
4. `python3 $E decupar --projeto $P` → leia `falas.txt`; tempos de cada palavra em `trabalho/final/palavras.json`.
5. `bash $K/scripts/preparar_remotion.sh $P/edit $P` → monta o Remotion com `base.mp4` (voz limpa) e `base_dur`.
6. Escreva `$P/edit/src/roteiro.json` (formato no MANUAL §4; exemplo de todas as peças em `exemplos/roteiro_vitrine.json`).
7. Confira quadros antes do render: `npx remotion bundle src/index.ts --out-dir=/tmp/b` e vários
   `npx remotion still /tmp/b Edit out/N.png --frame=N --scale=0.4` em paralelo (`xargs -P4`).
8. `npx remotion render src/index.ts Edit out/edit.mp4`
9. `python3 $K/scripts/legendar.py $P/edit/out/edit.mp4 --palavras $P/trabalho/final/palavras.json --edicao $P/edit/src/roteiro.json
   --saida $P/final/SIN_<tema>.mp4 --so-frames 2,8,15` → olhe os PNGs → rode de novo sem `--so-frames`.
10. `python3 $E conferir --projeto $P --video $P/final/SIN_<tema>.mp4` → leia `conferencia.md` e o checklist do MANUAL §8.
