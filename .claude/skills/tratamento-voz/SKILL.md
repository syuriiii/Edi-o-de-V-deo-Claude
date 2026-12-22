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
