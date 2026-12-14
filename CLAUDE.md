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
- Reels da Carol Alves (marketing): use a skill **`estilo-carol`** (`.claude/skills/estilo-carol/`). Leia o `SKILL.md` e o `MANUAL.md` dela inteiros antes de editar.
  Regras fixas da Carol: Creato Display Medium (destaque BRANCO em caixa alta + legenda branca minúscula ao lado do rosto, texto fixo na composição e dentro da margem; zoom suave; SEM telas cheias com escrita/cards; tela dividida mostra ela + a foto; destaque estilo Ingrid em alguns momentos); som de câmera nos destaques e whoosh na troca de take; corte medido pelo som (nunca cortar fim de palavra), final sem congelar; entrega 4K + 1080 num .zip; vídeo de REFERÊNCIA do Drive não entra no corte.
