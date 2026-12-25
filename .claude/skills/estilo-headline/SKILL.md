---
name: estilo-headline
description: Estilo de edição "corte com headline" pedido pelo João Victor ("skill da headline", "corte com headline vermelha", "modelo do shopping é coisa de pobre", "print em cima e vídeo embaixo"). Reels 9:16 de corte de fala/reunião/podcast — em cima a PRINT (quadro congelado do melhor take) com a headline em Bebas Neue branca numa caixa vermelha; embaixo o vídeo; começa pelo melhor GANCHO da fala (em preto e branco) e depois segue as falas normais; acelerado 1,2x; sem pausa, respiro, erro ou sílaba picotada; legenda Bebas Neue 1–3 palavras; música viral e dinâmica.
---

# Corte com headline (João Victor)

Leia o `MANUAL.md` inteiro antes de editar (é curto). A edição é simples: o trabalho está na **decupagem sem erro** e na
**escolha do gancho + headline**. Economize crédito: leia só `resumo.md`, `falas.txt` e `conferencia.md`.

## Fluxo (comando único da skill `fluxo-rapido`, cliente `headline`)
`E=.claude/skills/fluxo-rapido/scripts/editar.py` · trabalhe em `~/projetos/<nome>/`.

1. `bash instalar.sh` (1x por conversa).
2. `python3 $E preparar --cliente headline --fonte "<link do Drive|arquivo>" --projeto ~/projetos/<nome>` → leia `resumo.md`.
3. **Decupagem** (`trabalho/cortes.json`, manual §2):
   - escolha o **gancho**: a frase mais polêmica / contraintuitiva / de convicção forte (o melhor take dela) e coloque
     esse(s) clipe(s) **primeiro**;
   - depois as falas na ordem, do começo **limpo** da primeira frase completa até o fim da última frase completa;
   - fora: frase picotada no início/fim do bruto, retakes, erros, gaguejadas, pausas e respiros.
   - Dúvida de retake escondido? Verbatim da Fênix: `.claude/skills/estilo-fenix/scripts/verbatim.py` (wav2vec2).
4. `python3 $E decupar --projeto ...` → confira o aviso de palavra cortada e leia `falas.txt`.
   **Obrigatório**: verbatim nos 6 s iniciais e finais do decupado (MANUAL §2: sem "E" solto, sem palavra repetida,
   última palavra inteira). Corrija o português da legenda (`"correcoes"`, MANUAL §2b).
5. `trabalho/destaques.json` (tempos do **decupado**, do `falas.txt`) — ver `exemplos/destaques.json`:
   `headline` (2 linhas, "|" quebra), `print` (quadro do melhor take para a print de cima), `gancho_fim`
   (fim do gancho = fim do P&B; pegue no `decupado_relatorio.json`: fim do 1º trecho do gancho), opcionais `print_y`, `video_y`, `velocidade` (1,2 padrão; 1,3 máx.), `musica_db`.
6. Bruto horizontal: o `montar.py` reenquadra seguindo o orador e **alterna com os mentorados na mesa** (MANUAL §4b/§4c).
   Print de cima **aberta** (`"print_largo": true`): quadro do `final/decupado.mp4` com orador + mentorados juntos.
7. Música: pasta de músicas virais do cliente (Drive `1aECBwgsGlCtfJVlOVUfD_y4QxhMHjq4j`) →
   `~/projetos/musicas/` (gdown `download_folder`). `python3 .claude/skills/estilo-headline/scripts/musica.py ~/projetos/musicas`
   dá o ponto viral de cada uma; escolha pelo clima e ponha `"musica_ini"` e `"musica_db"` no destaques.json.
8. `python3 $E finalizar --projeto ... --musica ~/projetos/<nome>/trilha.mp3 --so-frames 1,6,15` → olhe os PNGs
   (headline legível, rosto bem enquadrado em cima e embaixo, legenda fora do rosto). Depois sem `--so-frames`.
9. Leia `conferencia.md` e entregue (`/home/user/entregas/<nome>/`). Mande junto o texto da headline e o gancho escolhido.

Ritmo: o cliente pede **2 vídeos por dia** (pode entregar mais de uma vez). Uma conversa por vídeo economiza tokens.

## Checklist anti-erro (tudo que o cliente já reprovou — conferir em TODO vídeo)
1. **Gancho começa no silêncio**: nada de "E"/sílaba de outra palavra no 1º quadro. Ache o vale com
   `python3 scripts/vale.py <bruto sdr> <tempo>` e use clipe `{"arq":0,"ini":..,"fim":..,"exato":true}`.
   Sem silêncio antes da frase → monte o gancho com 2 pedaços que começam limpos.
2. **Sem repetição audível** ("gente gente", "MAS MAS"): comece depois da repetição; `"pular": [[i,j]]` tira palavras.
3. **Fim = frase completa, última sílaba inteira**, terminando num vale (`vale.py`). Bruto acaba no meio da palavra →
   termine na frase completa anterior. O cliente escolhe o fim? Corte exatamente ali, sem nada depois.
4. **Verbatim** (wav2vec2) nos 6 s iniciais e finais do `decupado.mp4` antes de finalizar.
5. **Português da legenda**: leia a legenda inteira; nomes (Gouvea, Ramondino) e termos ("numa call") via
   `"correcoes"`. Legenda até a última palavra (vídeo 2 já saiu sem legenda no fim).
6. **Headline**: Bebas encorpada, sombrinha, caixa vermelha arredondada — confira no PNG do `--so-frames`.
7. **Bruto horizontal**: embaixo alterna orador (~5 s) e mentorados na mesa (~2 s), os DOIS mentorados no quadro;
   em cima print aberta com orador + mentorados, ninguém atrás da headline. Olhe quadros dentro dos contraplanos.
8. **Música** viral da pasta, começando no ponto viral (`musica.py`), cheia no 1º quadro.
9. `conferencia.md` = "tudo certo ✅" (−14 LUFS, sincronia, fala x legenda).

Exemplos reais aprovados: `exemplos/cortes_corte0N.json` (decupagem com gancho em clipes exatos, `de`/`ate`/`pular`)
e `exemplos/destaques_corte0N.json`.
