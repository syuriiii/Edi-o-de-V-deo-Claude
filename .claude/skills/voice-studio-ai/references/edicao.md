# Usar a narração na edição

Pasta de saída: `<nome>/` com `<nome>.wav` e `.mp3` (narração completa, 48 kHz, volume final em -16 LUFS), `cenas/`, `trechos/`, `legendas.srt` (blocos curtos, no tempo da palavra), `legendas-por-frase.srt`, `roteiro.txt`, `manifesto.json`; e `tempos.md` ao lado.

- **CapCut**: arraste a narração completa; Texto > Legendas > importar `legendas.srt`. Para mexer em uma cena só, use `cenas/`.
- **Premiere**: importe WAV e SRT; o SRT vira faixa de legenda. **After Effects**: não lê SRT direto; use os tempos do `manifesto.json`.
- **Hyperframes, Remotion e edição por código**: leia o `manifesto.json`. Cada trecho traz início e fim em segundos e em quadros (pelo `fps` do projeto, que se escolhe na tela). A imagem entra no `inicio` do trecho e sai no `inicio` do próximo, para cobrir a pausa.
- **Palavra-chave na tela**: use `palavras` do trecho no manifesto. `medido: true` veio do áudio; `false` foi interpolado entre as vizinhas, então confira se a precisão importar.

Se o tempo do vídeo é fixo, encurte o texto ou mude a pausa (`--pausa 0.2`) antes de acelerar. SRT com tempos obrigatórios: `--tempos-srt`; o que não couber vira aviso.
