---
name: conversao-hdr
description: Converte vídeos HDR do iPhone/celular (HLG, Dolby Vision, HDR10) para SDR Rec.709 com cor natural, do jeito que fica ao abrir no CapCut e aceitar "converter cor". Use sempre que receber vídeo bruto gravado no iPhone (MOV), antes de editar, quando a cor parecer lavada, estourada ou amarelada em vídeo HDR, ou quando pedirem "conversão padrão", "converter HDR", "cor natural do original".
---

# Conversão HDR → SDR padrão

Receita aprovada pela cliente ("ficou bizarra de bom"): a cor fica **como foi gravada**, só adaptada para
telas comuns e para o Instagram. Sem LUT, sem filtro e sem ajuste de cor por cima.

## Uso
```bash
python3 scripts/converter_hdr.py brutos/ --saida sdr/
```
- Aceita pasta ou arquivos. Converte 3 de cada vez (`--jobs`). Pula o que já existe (use `--forcar` para refazer).
- Resolução: `auto` (padrão) deixa o lado menor com 1080 e mantém a proporção (vertical do iPhone → 1080×1920).
  Para forçar: `--resolucao 1080x1920`.
- Qualidade: `--crf 16` (alta; quanto menor o número, mais qualidade e mais pesado).
- No fim mostra, para cada arquivo, o tipo detectado → SDR, a resolução e se a duração bateu. `CONFERIR` = olhar.

## O que ele faz
1. **Detecta** com ffprobe: `arib-std-b67` = HLG (iPhone; inclui Dolby Vision 8.4 com base HLG),
   `smpte2084` = PQ (HDR10/HDR10+/Dolby Vision 5 e 8.1); o resto é SDR.
2. **Converte** (receita da skill comunitária `ffmpeg-hdr-color`, do damionrashford/media-os):
   `zscale=t=linear:npl=100[:tin=arib-std-b67],format=gbrpf32le,zscale=p=bt709,tonemap=tonemap=hable:desat=0,zscale=t=bt709:m=bt709:r=tv,format=yuv420p`
   - luz linear a 100 nits → primárias BT.2020→BT.709 → tone mapping **hable sem dessaturar** → Rec.709.
3. **Marca** a saída como bt709 (primárias, transferência, matriz, faixa tv), para nenhum app "adivinhar" errado.
4. SDR que já é Rec.709: só redimensiona, sem tocar na cor. SDR com primárias BT.2020: só troca as primárias.
5. Rotação do iPhone já é aplicada; o áudio é mantido (AAC 256k).

## Regras
- Converter **antes** de transcrever e decupar. Use os arquivos de `sdr/` no resto da edição.
- Não aplicar LUT, look ou correção de cor depois, a não ser que a cliente peça. O ponto é a cor original.
- `desat=0` é obrigatório: `desat` > 0 lava a cor.
- Se um take tiver problema que é da gravação (contraluz, rosto escuro), a cor fica como está. Só se a
  cliente pedir: `luz_local.py` do manual RB (clareia o rosto sem halo).

## Alternativas testadas (e por que não são o padrão)
| Método | Resultado |
|---|---|
| hable `desat=2` + LUT "look Drive" | cor lavada (saturação -30%) |
| mobius / reinhard / clip | amarelado nos meios ou estourado |
| BT.2390 (`hdr_bt2390.py --pico 400`, método libplacebo) | natural, mais vivo; boa 2ª opção |
| libplacebo no Vulkan por software (lavapipe) | blocos e manchas (bug do driver); só usar com GPU |
