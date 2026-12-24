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
>
> **Padrão atual (vídeo da reserva, aprovado) — ordem:**
> 1. `preparar` → 2. `scripts/endireitar.py ~/projetos/<nome>` (takes tortos; conferir `endireitar.png`)
> 3. `scripts/margens.py ~/projetos/<nome>` → `cortes.json` com margem pela **energia do som** (início −0,10 s, fim +0,25 s depois da voz), sem bastidor ("Foi."),
>    takes longos divididos nas pausas (punch-in), e fim de take sem ela olhando para cima/parada (conferir quadros)
> 4. `decupar` → 5. voz: **VEED Clean Speech** (Magnific `audio_clean_speech`) só se `scripts/comparar_voz.py` mostrar
>    que não distorce → copiar para `audio/voz_df.wav` 6. destaques (máscara e 1ª letra maiúscula já automáticas)
> 7. `finalizar --musica <trilha>` (padrão -1 dB = ~6 dB abaixo da voz, ducking 1.5, começa no trecho cheio contínuo; efeitos -9 dB (whoosh na máscara, audível acima da música); efeito sonoro em todo destaque)
> Detalhes e porquês: MANUAL §3.4, §4.2, §5, §5.2, §5.3, §7.

0. Ambiente: na raiz do repositório rode `bash instalar.sh` (uma vez por conversa).
1. Leia `MANUAL.md` inteiro antes de começar: ele tem as medidas, as regras dos destaques e o fluxo.
2. Decupe com a skill `decupagem-profissional/` (leia `decupagem-profissional/SKILL.md` e `decupagem-profissional/references/manual_decupagem.md`).
2. Decupe com a skill `decupagem-pro/` (leia `decupagem-pro/SKILL.md` e `decupagem-pro/references/manual_decupagem.md`). **Escolha dos takes: `editar.py decupar-auto` (skill `decupagem`)**; o `decupagem-pro` fica para o render.
   Preset Reels: `--max-pausa 0.30 --respiro 0.12 --zoom 1.10`, `--formato vertical`, **sem `--legendas`**.
3. Transcreva o decupado, escolha os destaques (gancho, benefício, urgência, CTA, um por ideia)
   e escreva `destaques.json` no formato de `exemplos/destaques_referencia.json`.
4. Confira com `scripts/legendar.py ... --so-frames` e olhe os PNGs antes do render final.
5. Antes da decupagem: `scripts/converter_hdr.py brutos/ --saida sdr/` (conversão padrão aprovada: hable 100 nits, desat=0, sem LUT; skill `conversao-hdr`). Depois da decupagem: `scripts/limpar_voz.py` (DeepFilterNet3).
6. Trilha (sem voz): da internet (Mixkit) com `fluxo-rapido/scripts/buscar_trilha.py` (MANUAL §5.3), **nunca gerada no Magnific**. Efeitos: `assets/sons/`. Transições: `scripts/lightleak.py`.
6. Trilha (sem voz): pronta da internet com `.claude/skills/fluxo-rapido/scripts/buscar_musica.py` (nunca gerar/Magnific). Efeitos: `assets/sons/`. Transições: `scripts/lightleak.py`.
7. Final com ~1 s de respiro depois da última palavra (MANUAL §5). Render final com `scripts/legendar.py --voz --musica --sons --leak` (sem `--transicoes`: transição não leva som). Rode o checklist do §7 e transcreva o final com large-v3-turbo.
8. Grafia fixa: "estúdio" é sempre **"Studio"** na legenda e nos destaques ("Studio RB" / "STUDIO RB"). Rosto escuro em contraluz ou luminária estourada: `scripts/luz_local.py` em todos os takes.
9. A logo oficial é `assets/logo.png` (padrão do script).
