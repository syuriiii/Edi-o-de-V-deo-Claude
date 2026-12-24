---
name: estilo-rb
description: Estilo de edição da Studio RB (estúdio de beleza; "skill da Studio RB", "vídeo da RB"). Edita Reels/TikTok 9:16 no padrão visual RB (logo RB fixa embaixo, legenda normal em Montserrat Light e destaques em Montserrat ExtraBold com 2 linhas coladas). Use quando o usuário mandar vídeo bruto (arquivo ou link do Google Drive) para editar "no padrão", "igual ao vídeo de referência", "com as legendas RB" ou "do jeito do manual".
---

# Edição Reels RB

> **OBRIGATÓRIO, mesmo que o usuário não peça:** cortes pela skill `decupagem-profissional` e entrega só pela skill `revisao-final`.
> Só entregue com `REVISÃO FINAL: LIBERADO ✅`. O `editar.py finalizar` já faz isso; se renderizar direto pelo `scripts/legendar.py`
> (casos especiais), decupe pelo `editar.py decupar` e no fim rode `python3 .claude/skills/revisao-final/scripts/revisar.py <final.mp4> --projeto <pasta>`.

> **Modo rápido (padrão, economiza tokens):** use a skill `fluxo-rapido` com `--cliente rb`:
> `preparar` → `cortes-auto` (fala contínua) ou `cortes.json` (retakes) → `decupar` → destaques → `finalizar --so-frames` → `finalizar`.
> finalizar → render no estilo + conferência + entrega. Os passos abaixo continuam valendo como referência e para casos especiais.

0. Ambiente: na raiz do repositório rode `bash instalar.sh` (uma vez por conversa).
1. Leia `MANUAL.md` inteiro antes de começar: ele tem as medidas, as regras dos destaques e o fluxo.
2. Decupe com a skill `decupagem-profissional/` (leia `decupagem-profissional/SKILL.md` e `decupagem-profissional/references/manual_decupagem.md`).
   Preset Reels: `--max-pausa 0.30 --respiro 0.12 --zoom 1.10`, `--formato vertical`, **sem `--legendas`**.
3. Transcreva o decupado, escolha os destaques (gancho, benefício, urgência, CTA, um por ideia)
   e escreva `destaques.json` no formato de `exemplos/destaques_referencia.json`.
4. Confira com `scripts/legendar.py ... --so-frames` e olhe os PNGs antes do render final.
5. Antes da decupagem: `scripts/converter_hdr.py brutos/ --saida sdr/` (conversão padrão aprovada: hable 100 nits, desat=0, sem LUT; skill `conversao-hdr`). Depois da decupagem: `scripts/limpar_voz.py` (DeepFilterNet3).
6. Trilha (sem voz): da internet (Mixkit) com `fluxo-rapido/scripts/buscar_trilha.py` (MANUAL §5.3), **nunca gerada no Magnific**. Efeitos: `assets/sons/`. Transições: `scripts/lightleak.py`.
7. Final com ~1 s de respiro depois da última palavra (MANUAL §5). Render final com `scripts/legendar.py --voz --musica --sons --leak` (sem `--transicoes`: transição não leva som). Rode o checklist do §7 e transcreva o final com large-v3-turbo.
8. Grafia fixa: "estúdio" é sempre **"Studio"** na legenda e nos destaques ("Studio RB" / "STUDIO RB"). Rosto escuro em contraluz ou luminária estourada: `scripts/luz_local.py` em todos os takes.
9. A logo oficial é `assets/logo.png` (padrão do script).
