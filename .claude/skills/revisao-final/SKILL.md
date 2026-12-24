---
name: revisao-final
description: Revisão final e trava de entrega de TODO vídeo, de qualquer cliente (TAC, Sin, Studio RB, Serenari, Ingrid, Fênix). Confere o vídeo pronto por medição (não por leitura) e BLOQUEIA a entrega com palavra cortada, silêncio ou respiração, retake, gaguejo, B-roll/motion que sobra no take seguinte ou termina antes do corte, apresentador piscando, texto em cima do rosto, take torto, zoom exagerado, imagem mole/congelada/preta, volume ou grafia errada. Use sempre antes de entregar um vídeo, quando pedirem "revisa", "finaliza", "confere", "vê se tem erro", ou quando o usuário mandar um vídeo pronto (mesmo feito em outra conversa) para achar os erros.
---

# Revisão final

**Nenhum vídeo vai para o usuário sem `REVISÃO FINAL: LIBERADO ✅`.** Não envie arquivo (SendUserFile, zip, cópia manual para
`entregas/`) que não tenha passado. Não diga que conferiu se o comando não rodou. Se algo ficou com justificativa, conte ao usuário.

`R=.claude/skills/revisao-final/scripts/revisar.py`

| Situação | Comando |
|---|---|
| RB, Serenari, Ingrid | nada a fazer: `editar.py finalizar` já chama a revisão e só copia para `entregas/` se liberar |
| **TAC** (depois do Remotion, da legenda e do volume) | `python3 $R <final.mp4> --projeto ~/projetos/<nome>` |
| **Sin** | nada a fazer: o `finalizar.sh` dela já chama |
| Fênix e vídeo pronto sem projeto | `python3 $R <video.mp4>` (só aponta os erros, com o tempo; para consertar precisa do bruto) |

## Quem garante o quê
1. **Conserto automático dos cortes** (`consertar_cortes.py`, dentro do `editar.py decupar`): você escolhe *quais frases* ficam; o
   programa acha no som onde a voz começa e termina, inclui consoante e sílaba final, e tira silêncio e respiração. Não ajuste
   tempo de corte pela transcrição: o Whisper erra até 0,5 s ou mais. Não escreva tempo à mão para "garantir".
2. **Conferência do corte** (`conferir_decupagem.py`) e **trava** (`liberar_decupagem.py`).
3. **Conferência do final** (`conferir_final.py`): compara o vídeo pronto com o decupado quadro a quadro e cruza cada entrada e
   saída de B-roll/motion com os cortes. Grava `folha_final.jpg`.
4. **Conferência geral** (`editar.py conferir`): volume, sincronia, fala × legenda, grafia do cliente.

## Quando bloquear
- **Corrija primeiro.** O tempo e o que fazer estão em cada linha.
  - `FALA EMENDADA NO CORTE`: a palavra está grudada em outra que ficou fora. Troque a take ou inclua a palavra.
  - `SILÊNCIO/RESPIRAÇÃO`: some no conserto automático. Se tirar soa pior (emoção, abraço, respiro que faz parte), ponha
    `"manter_pausa": true` no clipe e justifique.
  - `SOBRA NO TAKE SEGUINTE` / `TERMINA ANTES` / `PISCA…`: leve a entrada/saída do B-roll para o corte indicado.
- **Justificar é exceção**, em `trabalho/justificativas.json` (`{"id do alerta": "o que você olhou/mediu e por que está certo"}`).
  Nunca justifique em lote, nem para passar mais rápido. Claude não escuta: não escreva "ouvi"; escreva o que mediu, e na dúvida pergunte.
- `folha` e `folha_final`: abra as duas imagens com Read e escreva o que viu.

## O que NÃO dá para medir (olhe na folha e leia o texto)
Pessoa ou bagunça no fundo · texto cortado dentro de card · B-roll que não combina com a frase · legenda sobre o rosto em tela
dividida · fala errada que não se repete (com `trabalho/roteiro.txt` o programa compara) · "?" em pergunta · qual take tem mais energia.

## Erro novo apontado por cliente
Acrescente a checagem no script que cabe (ou a linha acima, se não der para medir), teste num vídeo com o erro e num sem, commit e push.

## Revisão letra por letra (caso difícil)
Voz de quem sopra o texto vazando, "s" final sumido, palavra que não termina ou retake teimoso: leia `REVISAO_LETRA.md` e use
`editar.py revisar --projeto <P>` (corrige os cortes sozinho) ou `scripts/letra/revisao_completa.sh <P>` (Sin e estilos com Remotion).
Ela complementa a trava acima, não substitui.
