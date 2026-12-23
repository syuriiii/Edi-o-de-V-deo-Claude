# Edição de vídeos — Studio RB

- Vídeos da cliente Studio RB (estúdio de beleza): use a skill **`estilo-rb`** (`.claude/skills/estilo-rb/`).
  Leia o `SKILL.md` e o `MANUAL.md` dela inteiros antes de editar.
- Vídeos do Serenari Spa: use a skill **`estilo-serenari`** (`.claude/skills/estilo-serenari/`). Leia o `SKILL.md` e o `MANUAL.md` dela inteiros antes de editar.
- Vídeos da Dra. Ingrid Villarraso: use a skill **`estilo-ingrid-villarraso`** (`.claude/skills/estilo-ingrid-villarraso/`).
  Leia o `SKILL.md` e o `MANUAL.md` dela inteiros antes de editar.
- Começo de cada conversa: `bash instalar.sh` (ffmpeg, Whisper, DeepFilterNet).
- **Decupagem de qualquer cliente: skill `decupagem-profissional`** (leia o `SKILL.md` inteiro: catálogo de erros que as
  clientes já apontaram + conferência automática `conferir_decupagem.py`). Nenhum vídeo sai com alerta da conferência
  sem correção ou justificativa, nem sem olhar a folha de contato.
- **Entrega de qualquer vídeo: skill `revisao-final`.** Só envie vídeo com `REVISÃO FINAL: LIBERADO ✅` (o `finalizar` já roda;
  na TAC e em vídeo avulso, rode `revisar.py`). Escolha só as frases: o tempo de cada corte é refeito pelo som, sozinho, no `decupar`.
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
  música corporativa em volume 0,12; todo motion com efeito sonoro; assinatura TAC no final;
  enquadramento sempre reto e proporcional, sem zoom exagerado, sem pessoa ou bagunça no fundo (troque o take, não dê zoom);
  cortes conferidos pelo áudio (fim de palavra inteiro, sem silêncio); voz de IA escreve "Taque" (MANUAL 2.1).
- Criativos/anúncios da Mentoria Fênix (Igor Kadooka): use a skill **`estilo-fenix`** (`.claude/skills/estilo-fenix/`). Leia o `SKILL.md` e o `MANUAL.md` dela inteiros antes de editar.
  Regras fixas da Fênix: print de comissão só quando ele fala "comissão"; zero retake (conferir com o verbatim); nomes/@ de aluno embaçados.
