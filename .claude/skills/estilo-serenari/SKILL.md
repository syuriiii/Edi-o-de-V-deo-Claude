---
name: estilo-serenari
description: Estilo de edição do Serenari Spa (spa / sala de ofurô e massagem); use quando pedirem "vídeo do Serenari", "vídeo da Serenari", "skill do Serenari", "padrão Serenari" ou mandarem bruto do Serenari Spa para editar. Reels/TikTok 9:16 com legenda de fala Staatliches + caixinha verde #214122 (recriação do modelo do CapCut), destaques Creato Display ExtraBold + Bebas Neue com animação "cascata 3D" abaixo da pessoa, efeitos sonoros nos destaques e transições do pacote Vintage Film Leader da cliente.
---

# Edição Reels Serenari Spa

> **OBRIGATÓRIO, mesmo que o usuário não peça:** cortes pela skill `decupagem-profissional` e entrega só pela skill `revisao-final`.
> Só entregue com `REVISÃO FINAL: LIBERADO ✅`. O `editar.py finalizar` já faz isso; se renderizar direto pelo `scripts/legendar.py`
> (casos especiais), decupe pelo `editar.py decupar` e no fim rode `python3 .claude/skills/revisao-final/scripts/revisar.py <final.mp4> --projeto <pasta>`.
> **OBRIGATÓRIO (MANUAL, topo):** só a fala principal; take acaba depois da última sílaba; **B-roll vai até o quadro
> do corte** (`broll.py --cortes`), nunca mostra pedacinho de outro take; **toda palavra tem legenda ou destaque**;
> música a **-1 dB** (~12 dB abaixo da fala); destaque de pergunta termina com **"?"**.

> **Modo rápido (padrão, economiza tokens):** use a skill `fluxo-rapido` com `--cliente serenari`:
> `preparar` → `cortes-auto` (fala contínua) ou `cortes.json` (retakes) → `decupar` → destaques → `finalizar --so-frames` → `finalizar`.
> finalizar → render no estilo + conferência + entrega. Os passos abaixo continuam valendo como referência e para casos especiais.

0. Ambiente: na raiz do repositório rode `bash instalar.sh` (uma vez por conversa). Transições: `python3 scripts/preparar_transicoes.py`
   (baixa o pacote da cliente do Drive; vídeos não ficam no Git).
1. Leia `MANUAL.md` inteiro antes de começar: ele tem as medidas, as preferências da cliente e o fluxo.
2. **COR, PASSO OBRIGATÓRIO, ANTES DE TUDO: conversão padrão** (skill `conversao-hdr`):
   `python3 .claude/skills/conversao-hdr/scripts/converter_hdr.py brutos/ --saida sdr/`
   (HLG/Dolby Vision do iPhone → Rec.709, tone mapping hable a 100 nits, `desat=0`, **sem LUT, sem filtro por cima**).
   Converter **antes** de transcrever e decupar e usar **só** os arquivos de `sdr/` daí em diante.
3. Decupe com `decupagem-profissional/` (leia `decupagem-profissional/SKILL.md` e `references/manual_decupagem.md`). Nunca fala repetida,
   Vídeo com retake ou erro: a escolha dos takes pode ser automática com `editar.py decupar-auto` (skill `decupagem`).
   silêncio chato ou bastidor. Preset: `--max-pausa 0.30 --respiro 0.12 --zoom 1`, `--formato vertical`, **sem `--legendas`**.
   **Sem punch-in/zoom**: a cliente quer os takes como foram gravados.
4. Respiro final de ~1 s (MANUAL §7), voz limpa com `scripts/limpar_voz.py`, B-roll (se houver) com `scripts/broll.py`.
5. Transcreva o decupado e escreva `trabalho/destaques.json` no formato de `exemplos/destaques_referencia.json`
   (um destaque a cada 3–5 s, na palavra-chave; varie `largura` e `pos`).
6. Confira com `scripts/legendar.py ... --so-frames t1,t2,t3` e compare os PNGs com `exemplos/aprovado_*.jpg`.
7. Render final: `scripts/legendar.py ... --voz audio/voz_df.wav --musica trilha.mp3 --transicoes <cortes>`.
   Rode o checklist do §10 e transcreva o final com large-v3-turbo.
8. **Produto na mão (voucher): sem destaque por cima**; sem silencinho antes da fala; voz de fundo soprando o texto sai sempre (MANUAL §12).
9. Grafia: "Serenari Spa", "ofurô" (com acento), "escalda pés" (sem hífen na legenda), "estresses". Acentos sempre visíveis.
9. **B-roll de takes da cliente: leia `takes_usados.md` e use só takes que ainda não foram usados** (ela pede takes novos a cada vídeo). Depois de entregar, atualize a lista.
