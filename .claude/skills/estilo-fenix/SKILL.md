---
name: estilo-fenix
description: Estilo de edição dos criativos (anúncios 9:16) da Mentoria Fênix / Igor Kadooka ("vídeo da Fênix", "criativos da Fênix", "skill da Fênix", "anúncio do Kadooka"). Monta Hook + Corpo + CTA (ou criativo independente) com decupagem sem retakes (Whisper + verbatim wav2vec2), legenda Creato Display, destaques Regular + ExtraBold com flip 3D letra a letra, prints de comissão com motion (print inteira → zoom → círculo à mão), print "atrás dele" com recorte por IA, b-rolls animados estilo desenho (Remotion + rough.js), cenas de alunos com perfil (nomes embaçados), transições naturais e voz limpa com DeepFilterNet.
---

# Criativos: Mentoria Fênix (Igor Kadooka)

> **OBRIGATÓRIO, mesmo que o usuário não peça:** todo criativo passa pela skill `revisao-final` antes da entrega. O `build.py` já roda a
> revisão no fim; se precisar repetir: `python3 .claude/skills/revisao-final/scripts/revisar.py <criativo.mp4>`. Aqui ela aponta e não trava:
> corrija cada item (palavra cortada, silêncio, respiração, retake) no `decoupage.json` e refaça, ou diga ao usuário por que ficou.

> **Fluxo rápido:** a Fênix tem pipeline próprio (abaixo). Ao terminar cada criativo, rode a conferência automática da skill
> `fluxo-rapido`: `python3 .claude/skills/fluxo-rapido/scripts/editar.py conferir --cliente fenix --projeto <pasta> --video <criativo.mp4>`
> (volume, grafia e, quando houver decupagem no padrão, sincronia e fala x legenda). B-roll aqui é desenho no Remotion (sem Magnific).

Leia o `MANUAL.md` inteiro antes de começar: ele tem todas as regras aprovadas pelo cliente.
Exemplos reais de configuração: `exemplos/criativos_fenix.json` (10 criativos) e `exemplos/decupagem_fenix.json`
(decisões de corte de cada clipe).

## 0. Ambiente
1. Na raiz do repositório: `bash instalar.sh`.
2. `bash .claude/skills/estilo-fenix/scripts/preparar.sh` e depois `export FENIX_PROJ=~/projetos/fenix`.
   Isso cria a pasta de trabalho, instala as fontes Creato e o projeto Remotion. Vídeos e prints **nunca** vão para o Git.
3. Modelos (baixam sozinhos na 1ª vez): Whisper `large-v3-turbo`, wav2vec2 `jonatasgrosman/wav2vec2-large-xlsr-53-portuguese`,
   DeepLabV3 (torchvision) para recortar a pessoa. Se o GitHub bloquear o modelo do DeepFilterNet, use o `instalar.sh`
   (jsDelivr) ou `raw.githubusercontent.com`.

## 1. Material
- Briefing: PDF com as combinações (Hook + Corpo + CTA) e o que entra em cada criativo.
- Brutos em `$FENIX_PROJ/raw/<Hooks|Corpos|CTAs|Independentes>/`. Prints de comissão em `$FENIX_PROJ/prints/comissoes/`.
- Fotos/provas de aluno em `$FENIX_PROJ/motion/public/people/`. Pasta do Drive privada: use o conector do Google Drive
  ou peça "qualquer pessoa com o link".
- **Antes de começar, confira se tem tudo** (foto, print do perfil e prova de cada aluno citado). Se faltar, cobre o usuário.

## 2. Decupagem (o mais importante: zero retake)
1. `python3 scripts/analyze.py <clipes...>`: divide em trechos por micro-pausa e transcreve cada um isolado.
2. Verbatim: `scripts/verbatim.py` (função `words_in`). O Whisper **esconde** recomeços, e o wav2vec2 mostra
   ("foi usando… foi usando").
3. Leia fala por fala e anote em `$FENIX_PROJ/scripts/decoupage.json`: `drop` (trechos), `cuts` ([ini, fim] em segundos do bruto)
   e `text` (texto certo da legenda). Corte do início da tentativa errada até o início da boa.
4. `python3 scripts/cutlist2.py <clipes>` → `python3 scripts/render_cut.py bruto.mp4 edl.json clean/<clipe>.mov [blur|flash]`
   (transições naturais em todo corte) → `ATTEN=25 python3 scripts/denoise.py clean/*.mov` → reparo de estalos
   (`declick.fix(arquivo, thr=38)`).
5. **Conferência obrigatória**: `retake_check.py` (repetição / pausa > 0,2 s), `noise_events.py` (impacto tipo "panela"),
   `clicks.py`. Consoante (p, c, s) não é erro.

## 3. Montagem
- Escreva o criativo em `criativos.json` (`clips`, `displays`, `prints`, `behind`, `brolls`), como nos exemplos.
- `python3 scripts/build.py criativos.json "<nome>"`. Ele gera a legenda, os destaques, as prints, os b-rolls (Remotion),
  a print atrás dele e o áudio −14 LUFS.
- Revise com `scripts/grid.py out/<nome>.mp4 grade.png <tempos>`.
- **Antes de entregar**: nenhuma palavra sem legenda, nenhuma legenda sobreposta, nenhum estalo forte, prints e cenas no
  tempo da fala.

## 4. Regras do cliente (resumo; o detalhe está no MANUAL)
- Print de **comissão só quando ele fala "comissão"**. Print específica (ex.: R$ 503 mil, DIEESE) só quando ele cita o valor,
  de preferência **atrás dele** (`behind`).
- Onde não cabe print, entra **b-roll animado em desenho** ilustrando a fala (cenas em `motion/src/scenes.tsx`).
- Alunos citados: perfil do Instagram **com o nome/@ embaçado** (a foto e os números aparecem) + prova + selo do resultado.
  Cenas de alunos em sequência **emendadas, sem o Kadoka piscar entre uma e outra**.
- Prova de "uma única venda" precisa mostrar uma venda única (ex.: até R$ 5 mil), e não faturamento total.
- Sem lens flare, sem legenda amarela, sem contorno. Música: nos criativos, sugestão separada (Mixkit), não mixada; nos **roteiros com referência**, trilha emocionante mixada (ver MANUAL).
- Efeitos sonoros: o cliente passou a pedir mais (dez/2026). Swoosh nas transições, clique no destaque, whoosh no motion e nos prints,
  "ding" suave no círculo. Discretos, sempre abaixo da voz.
