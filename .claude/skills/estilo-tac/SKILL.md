---
name: estilo-tac
description: Estilo de edição da TAC Saúde e Seguros (TAC Corretora, plano de saúde; "skill da TAC", "vídeo da TAC", "vídeo da TAC Saúde"). Edita Reels 9:16 no padrão TAC — legenda estilo CapCut em Staatliches com caixinha roxa #502382, no máximo 2 motions explicativos roxo/branco (Bebas Neue + Inter), B-roll (do cliente ou de bancos gratuitos Mixkit/Coverr com uso comercial) que mostra exatamente o que é falado, efeito sonoro em todo motion, música corporativa e assinatura TAC no final. Use quando pedirem vídeo da TAC, mandarem bruto do corretor da TAC (arquivo ou link do Drive) ou falarem em "padrão TAC".
---

# Edição Reels TAC Saúde e Seguros

> **Modo rápido (padrão, economiza tokens):** use a skill `fluxo-rapido` com `--cliente tac`:
> `preparar` → `cortes-auto` (fala contínua) ou `cortes.json` (retakes) → `decupar` → destaques → `finalizar --so-frames` → `finalizar`.
> TAC: o final é no Remotion (passos abaixo); depois `editar.py conferir --video <final>`. Os passos abaixo continuam valendo como referência e para casos especiais.

0. Ambiente: na raiz do repositório rode `bash instalar.sh` (uma vez por conversa). Trabalhe FORA do repo (`~/projetos/<nome>/`).
1. Leia `MANUAL.md` inteiro antes de começar. Regras com ⚠️ vieram de correções do cliente: nunca quebrar.
2. **COR (obrigatório, primeiro passo):** conversão padrão aprovada, skill `conversao-hdr`:
   `python3 .claude/skills/conversao-hdr/scripts/converter_hdr.py brutos/ --saida sdr/`
   (HLG/Dolby Vision do iPhone → Rec.709, tone mapping hable a 100 nits, `desat=0`, sem LUT, sem filtro por cima).
   Converta ANTES de transcrever e decupar e use só os arquivos de `sdr/` daí em diante.
3. Decupe com a skill `decupagem-profissional` (leia o SKILL.md dela inteiro: catálogo de erros + conferência automática), a partir de `sdr/`:
3. Decupe com `decupagem-pro/` (leia o SKILL.md e `references/manual_decupagem.md` dela), a partir de `sdr/`. **Escolha dos takes: `editar.py decupar-auto` (skill `decupagem`)**; o `decupagem-pro` fica para o render. Preset:
   preset TAC `--formato vertical --zoom 1.08 --max-pausa 0.25 --respiro 0.10`, sem `--legendas`. Só a melhor take de cada frase.
4. Palavras e janelas: `scripts/mapear_palavras.py` (tempos da gravação levados pelos cortes; `--janela` calcula a entrada no
   corte e a saída DENTRO da take, longe de corte).
5. Motions + B-roll + música + SFX + assinatura: `bash scripts/preparar_remotion.sh ~/projetos/<nome>/edit`, edite
   `src/Edit.tsx` (template = vídeo de Natal aprovado; outros cards em `Scenes*.tsx`) e renderize
   `npx remotion render src/index.ts Edit out/edit.mp4`. B-roll: `scripts/broll_preparar.py <arquivo|pasta|link do Drive>
   <segundos> public/broll/bN.mp4` com material do cliente ou de banco gratuito achado com `scripts/broll_stock.py` (MANUAL §7;
   nunca Magnific). Trilha corporativa do Mixkit (MANUAL §8). **No máximo 2 motions por vídeo, contando o CTA.**
   Voz baixa de fundo lendo o roteiro: sai sempre (MANUAL §3, o Whisper pula a fala dele e transcreve a leitura).
   <segundos> public/broll/bN.mp4` com material que o cliente/você mandar (o Magnific foi removido); trilha: pronta da internet com `.claude/skills/fluxo-rapido/scripts/buscar_musica.py --estilo corporate --saida public/sfx/` (nunca gerar, nunca Magnific).
6. Legenda por último: `scripts/legendar.py out/edit.mp4 --palavras ... --sem-legenda <motions>,<final>-99 --so-frames ...`,
   olhe os PNGs, depois rode sem `--so-frames`.
7. **Trava da entrega:** `python3 .claude/skills/revisao-final/scripts/revisar.py <final.mp4> --projeto ~/projetos/<nome>`. Só entregue com
   `LIBERADO ✅`. O `legendar.py` já se recusa a rodar com a decupagem bloqueada.
8. Checklist do MANUAL §11 e transcrição do vídeo final antes de entregar. Grafia: sempre **TAC** (nunca "Taki"/"Tac"), "?" em toda pergunta.
