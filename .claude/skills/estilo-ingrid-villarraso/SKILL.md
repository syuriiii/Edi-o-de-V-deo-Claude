---
name: estilo-ingrid-villarraso
description: Estilo de edição da Dra. Ingrid Villarraso (@dra.ingridvillarraso, harmonização/lábios, evento "Lips Day"); use quando pedirem "vídeo da Ingrid", "vídeo da Dra. Ingrid", "skill da Ingrid" ou "no estilo da Ingrid Villarraso". Edita Reels 9:16 com decupagem dinâmica, destaques em Creato Display ExtraBold + Apple Garamond Bold Italic (linhas coladas, sombra 3D realista entre as camadas), legenda normal em Montserrat Bold, zoom in/out por take, transições Vintage Film Leader e click em cada destaque.
---

# Edição Reels: Dra. Ingrid Villarraso

> **OBRIGATÓRIO, mesmo que o usuário não peça:** cortes pela skill `decupagem-profissional` e entrega só pela skill `revisao-final`.
> Só entregue com `REVISÃO FINAL: LIBERADO ✅`. O `editar.py finalizar` já faz isso; se renderizar direto pelo `scripts/legendar.py`
> (casos especiais), decupe pelo `editar.py decupar` e no fim rode `python3 .claude/skills/revisao-final/scripts/revisar.py <final.mp4> --projeto <pasta>`.

> **Modo rápido (padrão, economiza tokens):** use a skill `fluxo-rapido` com `--cliente ingrid`:
> `preparar` → `cortes-auto` (fala contínua) ou `cortes.json` (retakes) → `decupar` → destaques → `finalizar --so-frames` → `finalizar`.
> finalizar → render no estilo + conferência + entrega. Os passos abaixo continuam valendo como referência e para casos especiais.

0. Ambiente: na raiz do repositório rode `bash instalar.sh` (uma vez por conversa). Trabalhe fora do repo
   (ex.: `~/projetos/ingrid-<tema>/`): vídeos, áudios e renders **nunca** vão para o Git.
1. Leia o `MANUAL.md` inteiro antes de começar. Ele tem as medidas, as animações, as regras dos destaques, o fluxo com os comandos e o checklist.
2. **COR (OBRIGATÓRIO, antes de transcrever e decupar)**, com a conversão padrão (skill `conversao-hdr`):
   `python3 .claude/skills/conversao-hdr/scripts/converter_hdr.py brutos/ --saida sdr/`
   HLG/Dolby Vision do iPhone → Rec.709, tone mapping hable a 100 nits, desat=0, **sem LUT e sem filtro por cima**.
   Depois disso, use **só os arquivos de `sdr/`**.
3. Decupe com `decupagem-profissional/`: tire silêncios, erros e repetições e deixe dinâmico.
3. Decupe com `decupagem-pro/`: tire silêncios, erros e repetições e deixe dinâmico. **Escolha dos takes: `editar.py decupar-auto` (skill `decupagem`)**; o `decupagem-pro` fica para o render.
   Use `--max-pausa 0.30 --respiro 0.12 --zoom 1 --formato vertical`, sem `--legendas`. O zoom do estilo é feito pelo `legendar.py`.
   No final, deixe ~0,5 s de respiro: nunca termine seco nem com silêncio longo.
4. Transcreva o decupado, escolha os destaques (1 por ideia, de 2 linhas C+G ou 1 linha G) e escreva
   `destaques.json` no formato de `exemplos/destaques_lipsday.json`.
5. Confira com `scripts/legendar.py ... --so-frames` (e `--fundo-preto` para avaliar só as animações) antes do render.
6. Transições: `scripts/transicoes.py` (overlays 18/06/08/05, pico no corte, com o som do overlay). Voz: `scripts/limpar_voz.py`.
7. Render final: `scripts/legendar.py --relatorio --leak --voz [--musica]`. SFX automáticos: click na Creato, pop-whoosh na Garamond e `sfx_extra` contextual (ex.: "clica na bio" → `clique_bio`).
8. **Sem logo** (a cliente não usa). B-roll, tela dividida ou tela cheia **só quando ela pedir** (`scripts/broll.py`).
9. **Aftermovie do evento** (Lips Day etc., takes no ritmo da música): skill `aftermovie` (usa as transições e a legenda deste estilo).
10. Grafia: "Dra. Ingrid Villarraso", "Lips Day" (2 palavras, iniciais maiúsculas), "stories" (minúsculo).
