---
name: audio-profissional
description: Professional Audio Restoration — restaura a voz de gravações ruins (celular, ruído, chiado, eco, voz abafada) com IA de código aberto (MossFormer2_SE_48K do ClearerVoice-Studio, DeepFilterNet3; Resemble-Enhance opcional em GPU), preservando timbre, emoção, respirações, finais de frase e sincronia labial, com EQ/compressão suaves e loudness -14 LUFS / -1 dBTP. Analisa antes de tratar, valida original x tratado (palavras via Whisper, sincronia, timbre, artefato metálico, finais de frase) e volta para o original se a IA prejudicar a naturalidade. Use ao "melhorar o áudio", "deixar áudio profissional/de estúdio", "tirar ruído/eco/chiado", "voz abafada", ou antes de mixar trilha em qualquer edição de vídeo.
---

# Professional Audio Restoration (`audio-profissional`)

Skill **executável**: roda os modelos e entrega o áudio (ou o vídeo com o áudio trocado). Não altera a imagem
(vídeo copiado com `-c:v copy`) nem a duração (sincronia conferida amostra a amostra).

## Instalar (1x por conversa)
```bash
bash .claude/skills/audio-profissional/instalar.sh          # CPU (cloud padrão)
bash .claude/skills/audio-profissional/instalar.sh --gpu    # se houver CUDA
```
Pesos: MossFormer2 vem do HuggingFace na 1ª execução; o DeepFilterNet3 também (espelho `fal/DeepFilterNet3`),
porque o zip do GitHub costuma ser bloqueado no ambiente cloud.

## Usar
```bash
S=.claude/skills/audio-profissional/scripts/restaurar.py
python3 $S voz.wav --saida voz_pro.wav                 # áudio
python3 $S bruto.mp4 --saida bruto_audio_pro.mp4       # vídeo: só o áudio muda
python3 $S voz.wav --saida x.wav --so-analisar         # só o diagnóstico
```
Opções: `--motor auto|mossformer2|deepfilter|resemble|nenhum` · `--wet auto|0..1` · `--lufs -14` · `--tp -1` ·
`--dispositivo auto|cpu|cuda` · `--sem-validacao-fala` (pula o Whisper, mais rápido).

Saídas: o arquivo pedido + `*_relatorio.md` (análise, decisão, cada tentativa validada) + `*_AB.wav`
(4 s original → 4 s tratado, alternando, com nível casado) para ouvir antes de entregar.

## Áudio que os filtros não salvam: `reconstruir.py` (Sidon)
Celular longe, eco, som de ventilador: limpar mais só abafa. O Sidon (aberto, MIT, sem chave) **recria** a fala limpa.
```bash
python3 .claude/skills/audio-profissional/scripts/reconstruir.py bruto.wav r1.wav bruto_mossformer.wav r2.wav
```
- Rode na gravação **inteira, antes dos cortes** (precisa de contexto), em 2 ou 3 entradas (bruto, limpo pelo MossFormer2, a soma dos dois), e fique com a melhor **frase a frase**.
- Como recria, pode trocar som de palavra. Sempre: comparar com o texto certo, misturar por baixo a voz real (~20 %; ~60 % na frase em que ele enrola) e conferir tom e timbre contra o original.
- Master leve depois (sem reforço forte de agudo: a voz já volta com brilho).
- Caso real (fala no altar gravada de longe): fundo 8 dB mais baixo que na limpeza anterior, trechos que ninguém entendia ficaram legíveis, mesmo tom de voz.

## O que ele faz
1. **Analisa**: piso de ruído, SNR, rolloff/agudos (voz abafada), RT60 aproximado nas pausas (eco), clipping, sibilância.
2. **Escolhe** o motor: ruído pesado ou eco → `mossformer2` (MossFormer2_SE_48K, full-band 48 kHz, mais forte);
   ruído moderado → `deepfilter` (DeepFilterNet3, mais leve, preserva mais o timbre); gravação limpa → `nenhum` (só master).
   Se um motor falhar, tenta o outro. `resemble` (Resemble-Enhance: denoise + recuperação de banda) é opcional,
   para Python ≤3.11 com GPU (`pip install resemble-enhance`).
3. **Mistura wet/dry** (0,65–0,9 conforme a SNR): mantém um pouco do original para não soar robótico e não comer respiração.
4. **Masteriza**: passa-alta 70 Hz, −2 dB em 250 Hz (lama), presença 3,4 kHz (+2, ou +3,5 se abafado), ar 9,5 kHz,
   de-esser se houver sibilância, compressão 2:1 suave, loudnorm em 2 passadas (−14 LUFS, −1 dBTP) + limiter.
5. **Valida original × tratado** (ambos masterizados igual):
   - sincronia: atraso ≤ 10 ms (corrige automaticamente o atraso do modelo);
   - fala: transcrição Whisper dos dois; fidelidade ≥ 95 % das palavras (nada comido);
   - finais de frase/respirações: energia dos 150 ms finais de cada trecho não pode cair > 14 dB;
   - timbre: LTAS em 1/3 de oitava (200 Hz–5 kHz) com desvio ≤ 9 dB;
   - metálico/artificial: planura espectral da voz não pode despencar (< 35 % da original).
   Reprovou → refaz com wet ×0,7, depois ×0,45; se ainda reprovar, **mantém o original** (só a master).
6. Mede o resultado final (LUFS/pico) e grava o relatório.

## Na edição de vídeo (fluxo-rapido / skills de cliente)
Rode na **voz montada** (depois da decupagem, antes de mixar a música):
`python3 $S trabalho/voz_bruta.wav --saida trabalho/voz.wav` e use `voz.wav` na mixagem (música por baixo com ducking).
Tempo no CPU: MossFormer2 ≈ 6 × a duração do áudio; DeepFilterNet3 ≈ 0,3 ×. Para vídeo longo sem GPU, prefira
`--motor deepfilter`.

Referências estudadas: ClearerVoice-Studio (modelscope), DeepFilterNet (Rikorose), resemble-enhance (resemble-ai).

## Voz no máximo num comando: `voz_maxima.py`
Limpa de 5 jeitos, reconstrói cada um (Sidon), dá nota (DNSMOS, 1 a 5) e conta as palavras certas:
```bash
python3 .claude/skills/audio-profissional/scripts/voz_maxima.py gravacao.wav pasta --de 6 --ate 18.2 --texto "o que ele fala"
```
- Limpar antes de reconstruir (MossFormer2 → Sidon) foi o que acertou mais palavras no salão da igreja: nota 3,5 (bruto 1,1).
- As saídas `*_sid.wav` têm o mesmo timbre e tempo: emende a melhor de cada frase no silêncio. Palavra que nenhuma acerta: `junta.py` (forma da voz real por cima, sem trazer o ruído).
- Desconfie da transcrição do bruto: ela "conserta" e engole sílaba. No teste, o "parra" da reconstruída era "Pai, lá" de verdade.
- Isto substitui misturar 20 a 60 % da gravação real por baixo quando a gravação é ruim: o ruído volta junto.
