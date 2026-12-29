---
name: voice-studio-ai
description: Gera narração, locução, diálogo e voz de personagem em português do Brasil com modelos gratuitos no próprio computador (Kokoro, VoxCPM2, Qwen3-TTS, Chatterbox; Edge TTS opcional), escolhe o motor pelo objetivo e entrega áudio completo, áudio por cena, SRT sincronizado e os tempos reais de cada frase para encaixar na edição. Use quando pedirem "gera a narração", "voz de IA", "locução", "narrar esse roteiro", "voz para o vídeo", "clonar minha voz", "diálogo com duas vozes", "criar uma voz", "Voice Studio", "abrir o estúdio de voz", ou quando um vídeo sem gravação (motion, colagem, stickman, 3D, doc) precisar de voz.
---

# Voice Studio AI

Aplicativo em `voice-studio-ai/` na raiz do repositório. Esta skill usa o mesmo servidor da interface, então tudo o que o Claude gera aparece também no Histórico e nos Projetos da tela.

`V=.claude/skills/voice-studio-ai/scripts/vozes.py`

## Fluxo para um vídeo

1. `python3 $V estado`: o que está instalado, a máquina e as vozes do usuário. O servidor abre sozinho.
2. Nada instalado: `python3 $V instalar kokoro` e `python3 $V instalar whisper` (gratuitos, menos de 1 GB de pesos). Os outros são maiores: veja `references/modelos.md` antes.
3. Escreva o roteiro num arquivo **fora do repositório** (`~/projetos/<nome>/roteiro.md`). `# Título` abre uma cena; cada frase vira um trecho; `[pausa]`, `[pausa curta]`, `[pausa longa]` ou `[pausa 1,5s]` fazem silêncio dramático.
4. Gere:
   ```bash
   python3 $V narrar ~/projetos/x/roteiro.md --objetivo documentario --saida ~/projetos/x/voz
   ```
   Sem `--modelo`, o motor é escolhido pelo objetivo e o motivo é mostrado. Diálogo: linhas `ANA: fala` e `--elenco "ANA=Dora,LÉO=Alex"`. Roteiro com mais de uns 10 trechos num modelo lento: rode em segundo plano.
5. Leia `tempos.md` na pasta de saída: número, início, fim e texto de cada trecho, com a porcentagem que o Whisper reconheceu.
6. Trecho com `OUÇA`: `python3 $V refazer PROJETO 4 7 --saida ~/projetos/x/voz`. Só ele muda; os tempos são recalculados.
7. Edite pelos tempos do `manifesto.json` (segundos e quadros), nunca por estimativa: `references/edicao.md`.

Objetivos: `cinema storytelling publicidade documentario animacao anime educativo religioso motivacional conversa dialogo curto`.

## Regras

- **Comercial por padrão.** Trabalho de cliente nunca usa `--pessoal`. Fish Audio S2 Pro é só para pesquisa; o Edge TTS (`--online`) manda o texto para a Microsoft e não tem licença comercial publicada.
- **Só modelos gratuitos.** Nada aqui cobra. Não troque por serviço pago sem o usuário pedir.
- **Clonar voz só com autorização.** O aplicativo exige o nome do dono e a confirmação. Se o pedido for a voz de um famoso ou de alguém que não autorizou, recuse e ofereça criar uma voz original.
- **Não prometa controle que o modelo não tem.** Kokoro só muda velocidade. Veja a tabela em `references/modelos.md`.
- **Porcentagem não é beleza.** Ela diz se as palavras saíram. Nunca apresente como nota de qualidade; quem julga naturalidade é o usuário.
- Nome falado errado: acrescente ao dicionário (tela Modelos, ou `PUT /api/texto/dicionario`). A legenda continua com a grafia certa. "TAC" já sai "Taque".
- Versículo: confira o texto com a fonte antes de gerar.
- Se o vídeo tem manual de cliente, voz e volume do manual valem mais que os daqui. Na mixagem, a narração fica bem à frente da música.
- Áudio, ZIP e projeto nunca vão para o Git.

## Abrir a interface

`bash voice-studio-ai/iniciar.sh` (Windows: `iniciar.bat`) abre `http://127.0.0.1:8765`. Só responde no próprio computador; numa sessão na nuvem o usuário não alcança esse endereço, então entregue os arquivos. `python3 $V fechar` encerra o servidor que o script abriu.

## Se falhar

- Mensagem `ERRO:` já diz o que fazer. Registro: `~/.voice-studio-ai/logs/`.
- Memória cheia: feche outros modelos na tela Modelos ou use o Kokoro.
- Fora deste repositório: aponte `VOICE_STUDIO_APP` para a pasta `voice-studio-ai`.
