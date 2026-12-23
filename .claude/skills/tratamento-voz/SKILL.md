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

`python3 $T/auditar_cortes.py $P` compara cada corte com o áudio **bruto** e aponta palavra que acaba ou começa pela metade, e voz apagada junto com respiro. Transcrição não serve para isso: o Whisper completa a palavra cortada ("contrata…" vira "contratação").
Para cada aviso: ouvir o trecho no bruto, esticar `fim`/`ini` em `cortes.json`, renderizar o decupado e auditar de novo. Se o que vem depois é respiração ou outra tentativa da fala, marcar o clipe com `"cauda_ok": "motivo"` (ou `"inicio_ok"`). Sala com gente conversando ao fundo gera muitos avisos: confira pelo volume quadro a quadro, um por um; no meio deles costuma haver corte de verdade.
Depois do tratamento: `python3 $T/conferir_voz.py $P` (o tratamento não pode ter comido o final de nenhuma fala). Ele também acusa **palavra abafada** no meio da fala (caso real: "ou empresa" saiu 20 dB mais baixo) e trava o render da Sin: conserte com `python3 $T/remendar_voz.py $P <ini> <fim do clipe>` e rode o `preparar_remotion.sh` de novo.
