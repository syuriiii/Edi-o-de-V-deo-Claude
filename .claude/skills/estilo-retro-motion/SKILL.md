---
name: estilo-retro-motion
description: Vídeo 9:16 de história/curiosidade 100% em motion retrô, sem gravação (engenharia reversa do vídeo da escova de dentes / EarnEdits) - recortes em camadas com câmera, polaroid, papel rasgado, faixa vermelha, letreiro neon, serifa itálica e transições com motion blur, tudo no tempo da locução. Use quando pedirem "vídeo retrô", "motion retrô", "estilo da escova de dentes", "igual ao do Lego", "história de marca", "texto em cacos", "história em cacos", "vídeo igual ao de referência retrô", "vídeo de curiosidade/história em motion" ou mandarem um tema/roteiro/narração para virar vídeo nesse estilo.
---

# Estilo retrô motion

Leia o `MANUAL.md` inteiro antes de montar. São 2 referências: escova de dentes (seção 1) e bloquinhos/Lego, com texto em cacos (seção 6). Você escreve só o `roteiro.json`; o motor faz animação, efeitos sonoros e mixagem.

1. `bash instalar.sh` (1x por conversa). Trabalhe em `~/projetos/<nome>/` com `img/` e `som/` (nunca no Git).
2. **Texto**: 25-40 s, frases curtas, na estrutura da seção 1 do manual. Confira os fatos históricos.
3. **Voz**: gravação do usuário ou voz do Magnific. Depois:
   `python3 scripts/apertar.py som/voz.mp3 som/voz.wav` e `python3 scripts/transcrever.py som/voz.wav palavras.json`.
   Leia as palavras e corrija a grafia no `palavras.json` (sem mexer nos tempos).
4. **Imagens** (seção 4 do manual): recortes PNG transparentes + fundos 9:16.
5. **`roteiro.json`**: estilo não é fórmula: leia o roteiro e escolha as cenas pelo conteúdo (seção 7 do manual). Rode `scripts/conferir_variedade.py`. Para a sintaxe, veja `exemplos/roteiro_postit.json` (escova) ou `exemplos/roteiro_blocos.json` (bloquinhos). Tempos por palavra: `"@palavra"`.
6. **Conferir barato**: `python3 scripts/render.py roteiro.json --stills 1,2.5,4` → olhar `stills.jpg` (1 instante parado por cena + 1 em cada transição). Corrigir tudo aqui antes de renderizar.
7. **Final**: `python3 scripts/render.py roteiro.json` → `final.mp4`. O 1º render leva alguns minutos (rode em segundo plano); depois só as cenas alteradas são refeitas. `--rapido` = prévia 540x960.
8. Conferir o MP4: folha de quadros, transcrever o `final.mp4` (fala clara sobre a música) e volume perto de -14 LUFS.
