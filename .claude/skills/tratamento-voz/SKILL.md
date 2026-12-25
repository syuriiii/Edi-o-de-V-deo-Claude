---
name: tratamento-voz
description: Melhora o áudio de fala dos vídeos (qualidade de estúdio) e nivela todas as falas no mesmo volume. Use sempre que a voz estiver baixa, abafada, com ruído/eco ou com takes em volumes diferentes, ou quando pedirem "melhorar o áudio", "limpar a voz", "nivelar as falas". Já roda sozinha no estilo-sin.
---

# Tratamento de voz

```bash
python3 .claude/skills/tratamento-voz/scripts/tratar_voz.py $P/final/decupado.mp4 \
  --cortes $P/final/decupado_relatorio.json --saida $P/audio/voz_tratada.wav
```

Leva ~1 min por minuto de vídeo (na 1ª vez instala o ClearVoice em `~/.venvs/clearvoice`, sem mexer no resto do ambiente).

O que faz, nesta ordem:
1. iguala o volume de cada take (pelo `decupado_relatorio.json`);
2. limpa ruído e sala com **MossFormer2 48 kHz** (ClearVoice, gratuito, roda aqui);
3. aproxima o timbre dos takes (microfone longe x perto);
4. nivela dentro da fala (levanta trecho baixo, segura o alto);
5. cadeia de estúdio: corta grave inútil, tira o abafado, presença e ar, de-esser, compressão leve;
6. deixa todas as falas no mesmo nível, -16 LUFS, pico controlado.

Conferir na saída: diferença entre a fala mais alta e a mais baixa **≤ 1 dB**. Depois, transcrever `voz_tratada.wav` e comparar com o texto: nenhuma palavra pode sumir.
Não rodar em cima de áudio que já tem música.

## Mini respiros (padrão: nenhum respiro audível)

Regra do usuário: cortar o respiro; quando o corte daria pulo feio na imagem, **deixar o vídeo e tirar só o som**.

```bash
T=.claude/skills/tratamento-voz/scripts
python3 $T/respiros.py $P --ver            # só mostra a lista e grava respiros.png (antes|depois de cada corte)
python3 $T/respiros.py $P [--manter-inicio]  # grava cortes.json novo + trabalho/respiros.json
# renderizar de novo o decupado, depois:
python3 $T/tratar_voz.py $P/final/decupado.mp4 --cortes $P/final/decupado_relatorio.json --respiros $P/trabalho/respiros.json --saida $P/audio/voz_tratada.wav
python3 $T/varrer_respiros.py $P --mutar   # 2ª varredura: tira o que sobrou entre palavras, sem tocar em s/f/t
python3 $T/remapear.py $P                  # só se palavras.json e roteiro.json já existiam com os tempos antigos
```

- Precisa de `voz_tratada.wav` e `trabalho/final/palavras.json` antes (rodar 1x o tratamento e o alinhamento).
- `--manter-inicio`: o vídeo começa com ação antes da fala (porta, elevador, andar): a imagem fica, o respiro perde o som.
- Rodar `respiros.py` uma vez só por decupagem; ele usa os tempos do `decupado_relatorio.json` atual.
- Depois, transcrever a voz e comparar com o texto: nenhuma palavra ou "s" pode ter sumido.

## Fala cortada (obrigatório antes do render e da entrega)

Use a skill **`revisao-final`** (`revisar.py`): palavra cortada, voz vazando, silêncio errado e retake, corte por corte, no som final. `auditar_cortes.py` ficou como segunda opinião e **não aceita mais** `cauda_ok`/`inicio_ok` (foi por essa liberação manual que a voz da cliente passou 2 vezes). Transcrição não serve: o Whisper completa a palavra cortada.
Depois do tratamento: `python3 $T/conferir_voz.py $P` (o tratamento não pode ter comido o final de nenhuma fala). Ele também acusa **palavra abafada** no meio da fala (caso real: "ou empresa" saiu 20 dB mais baixo) e trava o render da Sin: conserte com `python3 $T/remendar_voz.py $P <ini> <fim do clipe>` e rode o `preparar_remotion.sh` de novo.

## Áudio enviado à parte (lapela/gravador)
- Costuma ser a gravação corrida do dia: achar cada tomada pela correlação da forma de onda com o som da câmera e conferir o encaixe corte a corte (erro bom: menos de 10 ms; pico fraco ou espalhado = tomada errada).
- **Comparar câmera x áudio enviado fala por fala antes de trocar** (nível, ruído de fundo, agudos). Com duas pessoas, o arquivo pode ser do microfone de só uma delas: usar em cada fala o som do microfone de quem está falando (caso real: Vídeo 1 da Sin, lapela para ela e câmera para ele).
- Gravar a tomada com o som novo em um `.mov` (imagem copiada, som PCM), apontar `trabalho/frases.json` para ele e rodar `revisao-final/scripts/letra/revisao_completa.sh <P> dec`: com som mais limpo aparecem começos de palavra cortados que antes não dava para ver.
