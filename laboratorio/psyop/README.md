# Laboratório: 4 testes de estilo inspirados no Psyop (30/12/2026)

Testes de 8,6 a 8,9 s, 1080x1920, 30 fps, 100% por código (canvas, WebGL, three.js no Chromium). **Ainda não aprovados como estilo**:
quando um for aprovado, vira skill própria.

| Teste | Arquivo | Ideia | Referência |
|---|---|---|---|
| Grid | `src/grid.js` | tabuleiro de formas + vídeo P&B + uma cor | Coventry Moves |
| Tipografia 3D | `src/tipo.js` | muro, equalizador, rolos, túnel, cromo líquido | Jamie XX |
| Xerox | `src/xerox.js` | pessoa em alto contraste, rastro colorido, falha digital | Kid LAROI |
| Hipnose | `src/hipno.js` | anéis que saem da silhueta, espiral, fila infinita | Marmite |

## Refazer
1. Projeto fora do Git (`~/projetos/<nome>`): copie esta pasta; `lib/` = three@0.170.0 (`build/three.module.js`) e opentype.js@1.3.4 (`dist/opentype.module.js`), do jsdelivr; `fontes/` = Archivo-900, JetBrainsMono-700, Monocraft-400, ViraisGrotesk-BlackItalic (já estão nas skills).
2. Clipes em `clip/`, recorte da pessoa com `estilo-uchoa/scripts/recortar_pessoa.py`, depois `quadros.sh` e `cut.py`.
3. `node render.mjs grid st 1.2,3.4` = quadros de prova. `bash tudo.sh` = render (um navegador por parte: 4x mais rápido que 4 abas).
4. `bat.py` mede a batida, `som.py` mistura, `monta.sh <teste>` fecha o MP4.

## Aprendido
- Motion blur = média de 2 a 4 subquadros por quadro (`SUB`). Clipe de 24 qps: usar cada quadro a 30 qps (sem tranco).
- Cortes caem no compasso; a música começa um compasso antes da virada. A medição por janela atrasa ~40 ms (já corrigido no `som.py`).
- Cromado precisa de ambiente em degradê com horizonte; em face reta, perturbar a normal ("cromo líquido"), senão fica preto.
- Campo de distância dos anéis em float16: em 8 bits serrilha.

## Material (licença livre do Mixkit, conferida)
Vídeos: 452, 40369, 3622, 44458, 34388, 2291, 4508, 4760, 4401, 4000. Músicas: 130 Tech House vibes, 162 Minimal Techno 01, 369 Need for speed, 133 Dub Techno Groove.
