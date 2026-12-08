# Edição de vídeos — Studio RB

- Vídeos da cliente Studio RB (estúdio de beleza): use a skill **`estilo-rb`** (`.claude/skills/estilo-rb/`).
  Leia o `SKILL.md` e o `MANUAL.md` dela inteiros antes de editar.
- Vídeos do Serenari Spa: use a skill **`estilo-serenari`** (`.claude/skills/estilo-serenari/`). Leia o `SKILL.md` e o `MANUAL.md` dela inteiros antes de editar.
- Vídeos da Dra. Ingrid Villarraso: use a skill **`estilo-ingrid-villarraso`** (`.claude/skills/estilo-ingrid-villarraso/`).
  Leia o `SKILL.md` e o `MANUAL.md` dela inteiros antes de editar.
- Começo de cada conversa: `bash instalar.sh` (ffmpeg, Whisper, DeepFilterNet).
- Vídeo do iPhone (HDR): skill **`conversao-hdr`** antes de decupar (já está no fluxo do manual).
- Trabalhe fora do repositório (ex.: `~/projetos/<nome>/`): vídeos, áudios e renders **nunca** vão para o Git.
- Quando a cliente aprovar uma mudança de estilo, atualize o `MANUAL.md`/scripts da skill aqui e faça commit e push,
  para a próxima conversa já sair com o padrão novo.
- Regras fixas: "estúdio" se escreve sempre **Studio** ("Studio RB" / "STUDIO RB"); cor = conversão padrão, sem LUT;
  música -15 dB com ducking leve, começando cheia no 1º quadro; ~1 s de respiro no final.
- Vídeos da TAC Saúde e Seguros (TAC Corretora): use a skill **`estilo-tac`** (`.claude/skills/estilo-tac/`). Leia o `SKILL.md` e o `MANUAL.md` dela inteiros antes de editar.
  Regras fixas da TAC (as de cima são da RB): marca sempre **TAC**; "?" em toda pergunta; cor = conversão padrão, sem LUT;
  música corporativa em volume 0,12; todo motion com efeito sonoro; assinatura TAC no final.
- **Edição reversa / refazer vídeo a partir de referência** (cliente manda link dos brutos + vídeo de referência):
  use a skill **`edicao-reversa`** e **RECONSTRUA** o vídeo sobre os brutos (`rebuild.py`). A referência serve só para
  aprender cortes, tempos, zoom e textos; nunca componha em cima dela. Textos (legendas e destaques) sempre novos, com
  animação; transição de papel = pacote da cliente; troca entre cenas = "combinar" suave (mix de ~0,3 s), nada travado;
  aplique só as alterações pedidas e **revise o português** das legendas (ex.: "desvenda", concordância).
