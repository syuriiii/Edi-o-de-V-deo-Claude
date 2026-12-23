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
- **Música: buscar, nunca gerar** (gerar trilha no Magnific gasta a cota do editor): `python3 .claude/skills/estilo-sin/scripts/audio_search.py music "<clima>"` (busca do Magnific) ou música da internet com licença livre para uso comercial (anote a fonte). Se a busca der erro 401, avise o editor.
- **Revisão final obrigatória em TODO vídeo, de qualquer cliente** (skill `revisao-final`): `editar.py revisar --projeto <P>` tem que dar "PROBLEMAS: 0"
  antes do render e da entrega: sem palavra cortada, sem voz de quem sopra o texto na emenda, sem silêncio errado, sem retake. Não liberar aviso "no olho".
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
- Vídeos da Sin Seguros: use a skill **`estilo-sin`** (`.claude/skills/estilo-sin/`). Leia o `SKILL.md` e o `MANUAL.md` dela inteiros antes de editar.
  Regras fixas da Sin: mesma lógica da TAC em preto + amarelo `#EBD84D`; bastante legenda de destaque e pills; motions que explicam (não só texto);
  música escolhida pelo tema do vídeo e **nunca baixa** (`vol` 0,30); legenda de fala sempre visível e sempre branca com sombra; voz sempre pela skill `tratamento-voz`; assinatura animada da Sin no final.
- Vídeo narrado no **estilo colagem documental 2.5D** (referência "Work with us", história do elevador): use a skill **`estilo-colagem`** (`.claude/skills/estilo-colagem/`). Leia o `SKILL.md` e o `MANUAL.md` dela inteiros antes de montar.
  Aqui as ilustrações podem ser geradas no Magnific (não é busca de B-roll); material do cliente tem prioridade.
