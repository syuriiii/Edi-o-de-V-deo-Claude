# Edição de vídeos — Studio RB

- Vídeos da cliente Studio RB (estúdio de beleza): use a skill **`estilo-rb`** (`.claude/skills/estilo-rb/`).
  Leia o `SKILL.md` e o `MANUAL.md` dela inteiros antes de editar.
- Vídeos do Serenari Spa: use a skill **`estilo-serenari`** (`.claude/skills/estilo-serenari/`). Leia o `SKILL.md` e o `MANUAL.md` dela inteiros antes de editar.
- Vídeos da Dra. Ingrid Villarraso: use a skill **`estilo-ingrid-villarraso`** (`.claude/skills/estilo-ingrid-villarraso/`).
  Leia o `SKILL.md` e o `MANUAL.md` dela inteiros antes de editar.
- Começo de cada conversa: `bash instalar.sh` (ffmpeg, Whisper, DeepFilterNet).
- **Edição de qualquer cliente: use o comando único da skill `fluxo-rapido`** (`editar.py preparar → cortes → decupar → finalizar`, com conferência automática). Leia só os resumos que ele grava. Uma conversa nova por vídeo economiza tokens.
- B-roll: só material enviado pelo cliente (arquivo/pasta/link do Drive). Não usar busca de B-roll no Magnific.
- Vídeo do iPhone (HDR): skill **`conversao-hdr`** antes de decupar (já está no fluxo do manual).
- Trabalhe fora do repositório (ex.: `~/projetos/<nome>/`): vídeos, áudios e renders **nunca** vão para o Git.
- Quando a cliente aprovar uma mudança de estilo, atualize o `MANUAL.md`/scripts da skill aqui e faça commit e push,
  para a próxima conversa já sair com o padrão novo.
- Regras fixas: "estúdio" se escreve sempre **Studio** ("Studio RB" / "STUDIO RB"); cor = conversão padrão, sem LUT;
  música -15 dB com ducking leve, começando cheia no 1º quadro; ~1 s de respiro no final.
- Vídeos da TAC Saúde e Seguros (TAC Corretora): use a skill **`estilo-tac`** (`.claude/skills/estilo-tac/`). Leia o `SKILL.md` e o `MANUAL.md` dela inteiros antes de editar.
  Regras fixas da TAC (as de cima são da RB): marca sempre **TAC**; "?" em toda pergunta; cor = conversão padrão, sem LUT;
  música corporativa em volume 0,12; todo motion com efeito sonoro; assinatura TAC no final.
- Criativos/anúncios da Mentoria Fênix (Igor Kadooka): use a skill **`estilo-fenix`** (`.claude/skills/estilo-fenix/`). Leia o `SKILL.md` e o `MANUAL.md` dela inteiros antes de editar.
  Regras fixas da Fênix: print de comissão só quando ele fala "comissão"; zero retake (conferir com o verbatim); nomes/@ de aluno embaçados.
- Cortes com headline do João Victor (print em cima + headline vermelha + vídeo embaixo): use a skill **`estilo-headline`** (`.claude/skills/estilo-headline/`), cliente `headline` no `editar.py`. Leia o `SKILL.md` e o `MANUAL.md` dela inteiros antes de editar.
  Regras fixas: headline e legenda em **Bebas Neue** (headline encorpada, com sombrinha, caixa vermelha arredondada); gancho (melhor frase, polêmica/contraintuitiva) no começo em P&B, começando no silêncio; acelerar 1,2x (máx. 1,3x); zero pausa/respiro/erro/repetição/sílaba picotada; fim em frase completa; português da legenda conferido; música viral da pasta do cliente começando no ponto viral (`musica.py`).
