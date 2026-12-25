---
name: revisao-final
description: Revisão final OBRIGATÓRIA de todo vídeo, de qualquer cliente, antes de renderizar e entregar. Confere corte por corte, no som final, letra por letra - palavra cortada no começo/fim, voz de quem sopra o texto vazando na emenda, silêncio errado, retake/frase repetida, "s" final sumido - e corrige os cortes sozinha. Use em toda edição e quando pedirem "revisar o vídeo", "palavra cortada", "voz vazando", "silêncio errado", "erro de decupagem", "retake".
---

# Revisão final (todo vídeo, todo cliente)

Existe porque a mesma reclamação voltou várias vezes: legenda "consultas" e áudio "consult", voz da cliente na emenda, buraco de silêncio.
**Regra: nada é entregue sem `PROBLEMAS: 0`.** O `editar.py finalizar` e o `estilo-sin/scripts/finalizar.sh` não renderizam com erro.

```
python3 .claude/skills/fluxo-rapido/scripts/editar.py revisar --projeto <P>      # qualquer cliente: acha, corrige, refaz e revisa de novo
bash .claude/skills/revisao-final/scripts/revisao_completa.sh <P>                # Sin/TAC com roteiro.json: idem + voz tratada + base do Remotion (tempos do roteiro vão juntos)
python3 .claude/skills/revisao-final/scripts/revisar.py <P> [--audio X] [--ajustar] [--tudo]   # só o relatório
```

## O que ele acusa e como resolver
| Aviso | O que é | Conserto |
|---|---|---|
| FIM/COMEÇO CORTADO | a palavra continua no bruto depois do corte | automático (`corrigir.py`) |
| VOZ VAZANDO | letras fora do texto na borda: quem sopra a fala, ou começo de outra tentativa | automático; se a pessoa fala **em cima** da palavra, trocar a tomada |
| SILÊNCIO | buraco de 0,26 s ou mais na emenda ou no meio da fala | automático (deixa 0,16 s) |
| «s» FINAL SUMIDO | o tratamento de voz comeu o "s" | `firmar_voz.py` (já roda no `revisao_completa.sh`) |
| FINAL INCOMPLETO | a última palavra do corte não termina no som entregue (caso real: "abrangên" de "abrangência"; o "cia" tinha sido confundido com outra voz) | aumentar o `fim` do clipe até a palavra acabar e refazer (`revisao_completa.sh <P> dec`) |
| LEGENDA sem áudio / A MAIS no áudio | texto não bate com o som, gaguejo, alguém falando junto | ouvir o trecho: outra tomada ou corrigir o texto |
| REPETIDO | mesma frase duas vezes | se for retake, ficar com a última boa; se for repetição do roteiro, manter |
| VOZ COM A BOCA FECHADA | a pessoa não mexe a boca e tem voz: é quem está atrás da câmera ditando o texto (caso real: frase inteira do João era a Carol) | trocar pela repetição da própria pessoa, logo depois no bruto; sonzinho curto sai com `boca.py <P> --calar` |

Imagem (também obrigatório):
- **Flash na transição**: `estilo-sin/scripts/emendas.py` encosta a transição no corte (roda dentro do `preparar_remotion.sh`); nunca aparece outro take por milissegundos.
- **Fim sem congelar**: o vídeo termina com imagem real do bruto debaixo da transição; se a pessoa vira o rosto, escolher o trecho com `"cauda": {"ini", "fim"}` no `cortes.json`.
- **Take torto**: `~/.venvs/boca/bin/python scripts/endireitar.py entrada.mp4 saida.mp4 --de A --ate B` deixa portas e paredes retas.
- Não terminar com take sem sentido ou mal enquadrado: acaba na última fala boa e entra a assinatura.

Abertura sem fala e logo da parede no fim não contam como silêncio (ficam sem som de voz).

## Regras
- Whisper **não serve** para conferir corte: ele completa a palavra cortada. Aqui quem ouve é o wav2vec2 (letra por letra).
- Não existe liberar aviso "no olho". Só com `"prova": "motivo com as letras ouvidas"` no clipe do `cortes.json`; o relatório continua mostrando o aviso como REVISTO À MÃO, e isso tem que ser dito ao editor na entrega.
- Pausa sem fala que o **editor pediu** (ex.: sorriso só com música): `"pausa_pedida": [{"de", "ate", "motivo"}]` no `cortes.json`, em segundos do vídeo final e só no trecho exato. Nunca usar para silêncio que ninguém pediu.
- Frase que o roteiro repete de propósito (não é retake): `"roteiro_repete": {"frase acusada": "motivo"}` na raiz do `cortes.json`; continua aparecendo como REVISTO À MÃO.
- Depois do conserto, revisar **de novo no som final** (o conserto também pode errar).
- Conferir também a imagem: um quadro de cada destaque, legenda igual à fala.
- Fênix e colagem (pipeline próprio): montar `final/decupado_relatorio.json`, `trabalho/frases.json` (arquivos) e `trabalho/final/palavras.json` e rodar `revisar.py --audio <voz final>`.
- **Rode `boca.py <P>` SEMPRE antes do `revisar.py`** (o `revisao_completa.sh` já faz). Sem a pasta `trabalho/boca`, a voz de quem sopra o texto passa com "PROBLEMAS: 0" (aconteceu em 4 vídeos da Sin).
- **Fim do corte com voz de outra pessoa colada** (menos de 0,2 s, o revisor não pega): compare tom e boca nos últimos 0,16 s; tom que pula de ~180 para ~240 Hz com a boca fechada = cortar ali.
