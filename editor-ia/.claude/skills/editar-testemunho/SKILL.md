---
name: editar-testemunho
description: Edita vídeo de TESTEMUNHO (história de vida com transformação, igreja/depoimento) gravado com 2 câmeras e o mesmo áudio. Separa a fala do protagonista do bastidor, de outras vozes e de quem dita o roteiro; tira retakes sem cortar fala; alterna frente/lateral com zoom; põe as fotos do cliente no momento certo (mural no passado, revelação de cor na virada, moldura clara no depois); legenda, destaques nas viradas de chave e trilha com clímax. Use para "edita esse testemunho", "vídeo de testemunho", "depoimento com duas câmeras".
---

# Editar testemunho

Siga o fluxo do `AGENTS.md`. Esta skill é **a decisão editorial**: escrever `trabalho/historia.json`.
Critérios: `regras/02-decupagem-inteligente.md` e `regras/03-imagem-cor-som.md`. Formato completo do arquivo:
`references/historia-json.md`. Exemplo mínimo: `testes/historia_exemplo.json`.

## 1. Material
- Vídeos (as 2 câmeras) e fotos: pasta do Drive. **Privada?** O conector do Drive não serve para arquivo grande:
  peça "qualquer pessoa com o link" e baixe com `gdown` (pasta) para `~/projetos/<nome>/brutos/`; fotos em `~/projetos/<nome>/fotos/`.
- Referência de estilo (vídeo): 1 grade de quadros nos cortes (ver `regras/05-economia.md`), não assistir inteiro.

## 2. Preparar e ler
`./editar preparar --fonte ~/projetos/<nome>/brutos --projeto ~/projetos/<nome>`
1. `resumo.md`: confira a confiança da sincronia (< 8 = olhe a boca no rascunho). Veja `trabalho/cam*.jpg` e
   defina `cameras.frente` (índice da câmera de frente) e, se o rosto não estiver no centro, `cameras.centro`.
2. Fotos: olhe todas **numa grade só** (`ffmpeg -pattern_type glob -i 'fotos/*.jpg' -vf scale=240:-2,tile=6x4 grade.jpg`)
   e anote o que cada uma mostra (passado difícil? família? igreja? batismo? depois?).
3. `falas.md` inteiro (ou o agente `decupador` se > 400 falas).

## 3. Decidir (o que a IA costuma errar, então pense)
1. **Quem fala**: confie na coluna de voz, mas confirme pelo sentido. "Calma aí, tô falando com ela" pode ser ELE
   (voz P) e mesmo assim é bastidor → sai.
2. **Ditado**: `[DITADO>S…]` = alguém soprou o texto. Sai o ditado; a repetição dele fica (ou a versão espontânea, se existir).
3. **Retake**: entre versões da mesma ideia, fica a completa e fluida; empate → a última.
4. **Arco**: marque em `atos` onde começa cada parte: `antes` → `luta` → `virada` (o instante da mudança) → `climax`
   (a frase mais forte da transformação) → `depois` → `mensagem`. É isso que acelera os cortes, troca a trilha e dispara riser/impacto.
5. **Fotos**: cada foto na fala que a cita (`s` + `palavra`). Passado = `fase: antes` (vira mural); a foto da
   transformação na virada = `fase: virada`; vida nova = `fase: depois`. Não use foto que não tem relação com a fala.
6. **Destaques**: 3–6 frases que viram a história, com as palavras dele: `linhas: [contexto, PALAVRA-CHAVE]`.
7. **Títulos**: `nome` na abertura; ano/lugar quando ele cita.
8. **Trilha**: `./editar musica "emotional piano sad"` e `"cinematic uplifting hope"` → baixe 2 e liste em `musicas`.

## 4. Montar e conferir
`./editar montar --projeto … --rascunho` → leia `conferencia.md` e veja `trabalho/quadros/*.jpg` (uma grade).
Corrija só o `historia.json`. Depois o final (sem `--rascunho`). Resumo ao usuário: bruto → final, o que saiu
(bastidor/ditado/retakes), fotos usadas, ⚠️.
