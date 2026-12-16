---
name: decupagem
description: Decupagem inteligente e automática de vídeo falado (Reels/TikTok/anúncio, qualquer cliente) — escolhe os takes sozinha e explica cada decisão. Deixa só a fala principal (voz de fundo e outra pessoa saem), tira retake (fica a última tentativa completa), take com erro falado ("ah, não", "pera", "de novo"), fragmento solto, repetição e gaguejo dentro do take; corta no SOM (take nunca acaba antes da última sílaba, nem começa comendo a primeira); pausa natural não vira corte (sem travada); respiro final ~1 s; e confere o decupado depois do render. Use para "decupar", "tirar erro/retake/repetição", "tirar silêncio", "fala de gente no fundo", "take acabando antes", "travada", ou em qualquer edição de cliente com takes separados (via editar.py decupar-auto).
---

# Decupagem inteligente

Junta o melhor do que já tínhamos e do que há de bom no GitHub:
- **Fênix** (nossa): transcrição verbatim wav2vec2 que pega repetição que o Whisper esconde ("foi usando, foi usando").
- **Serenari** (nossa, aprendida com a cliente): só a fala principal; take até a última sílaba; sem travada; respiro.
- **jump-cut** (MIT): de cada fala repetida fica a **última tentativa completa** (quem regrava, regrava porque errou).
- **herk-edit-kit / cut-mistakes**: marcas faladas de erro ("ah, não", "pera", "corta", "de novo") derrubam o take.
- **ECAPA (speechbrain)**: assinatura de voz — quem não é a pessoa principal sai, mesmo falando alto.

## Uso (pelo fluxo-rapido, o normal)
```
python3 $E decupar-auto --projeto ~/projetos/x [--manter 2:0-1.5] [--excluir 3:4.0-6.2]
# leia trabalho/decupagem/decupagem.md (FICA / SAI + motivo / Avisos)
python3 $E decupar --projeto ~/projetos/x        # render + congela respiro + conferência do decupado
```
Direto: `python3 -I scripts/analisar.py sdr/*.mp4 --saida dir --prompt "Marca, termo raro."`
e `python3 -I scripts/conferir_decupagem.py final/decupado.mp4 --relatorio final/decupado_relatorio.json`.

`--prompt` é CURTO (marca e termos raros; vem do `prompt` em `clientes.json`). Prompt longo faz o Whisper "ouvir" o
prompt em trecho fraco — o script já transcreve de novo sem prompt quando o texto sai parecido com ele.

## Como decide (scripts/analisar.py)
1. **Frases pelo som** (envelope de 10 ms), não pelo Whisper. Cada frase é transcrita **isolada** (falso começo não
   é alisado) e ganha nível (dB) e assinatura de voz.
2. **Só a fala principal**: nível de referência = percentil 60 ponderado por duração; frase 10 dB abaixo = *voz de
   fundo*; semelhança de voz < 0,35 com a pessoa principal = *outra voz*; texto vazio = *sem fala*.
3. **Erro falado** (`MARCAS_ERRO` em `nucleo.py`) derruba a frase e marca a tentativa como abortada.
4. **Tentativas** (blocos) por arquivo; pausa > 1 s separa. Blocos parecidos (LCS difuso de palavras de conteúdo,
   "cumbras" ≈ "compras") formam um grupo de retake → **fica a última completa** (prob ≥ 0,6 e ≥ 85% do texto da
   mais longa). Bloco solto de 1–3 palavras sem fechamento = *fragmento*.
5. **Repetição dentro do take** (verbatim + Whisper): sai o trecho até o recomeço. Só conta como repetição palavra
   igual/quase igual (≥ 0,8 e tamanho parecido; "natal" × "tal" não é), sequência só de conectivos não conta, palavra
   única só se colada ("compras compras").
6. **Corte no som**: começa ~0,04 s antes da 1ª sílaba e termina ~0,08 s depois da cauda audível (segue o "s" que some
   devagar, até 0,3 s). Clipes "exato" (o renderizador não mexe). Pausa ≤ 0,5 s dentro do take fica (evita travada);
   maior vira aviso. Último clipe: respiro de ~1 s (se o arquivo acabar antes, `respiro_congelar` congela o quadro).

## Conferência (scripts/conferir_decupagem.py — roda sozinha no `decupar`)
Ouve o decupado como o cliente: repetição (Whisper + verbatim), erro falado, silêncio > 0,6 s, **voz alta nos 30 ms
antes de um corte** (take acabou antes da fala → ERRO), começo de take já em voz alta, take < 0,5 s, respiro < 0,8 s.
ERRO = não entregar; corrija o `cortes.json` (estenda o `fim` do clipe) e rode `decupar` de novo.

## Regras fixas
- Nunca deixar fala repetida, começo errado, "ah, não", gente no fundo, silêncio do nada, travada.
- Take nunca termina antes da última sílaba; na dúvida, cauda um pouco mais longa (o cliente prefere).
- Revisar o `decupagem.md`: o motivo de cada SAI tem que fazer sentido. Discordou → `--manter`/`--excluir`.
- Teste de referência (Serenari vídeos 3 e 4): o automático tem que repetir as escolhas feitas à mão
  (v3: arq2+arq3+arq5, 16 s; v4: arq0+3+4+5+6, fundo "Estreize"/"Vamos ler, gente"/"Inclusive" fora).
- Melhorou a regra? Ajuste `nucleo.py`/`analisar.py`, rode o teste de referência, commit e push.
