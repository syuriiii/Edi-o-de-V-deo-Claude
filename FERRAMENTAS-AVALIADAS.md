# Ferramentas de fora já avaliadas

Consulte antes de baixar skill nova. Avaliação de 26/12/2026, a partir do vídeo "10 plugins do Claude para editar".
"Código" = decidido lendo o código dos dois, sem rodar lado a lado. "Testado" = rodou aqui.

| Função | Citada no vídeo | Também olhada | Decisão | Por quê | Base |
|---|---|---|---|---|---|
| Tirar erro e silêncio | browser-use/video-use | social-media-skills/video-editing-skill | **Fica a nossa** (`decupagem`) | Video Use exige chave paga da ElevenLabs e deixa a escolha do retake para o agente. A outra só conhece "refazer" em inglês e não separa voz de fundo. A nossa tem marcas de erro em português, compara tentativas e reconhece a voz principal | Código |
| Baixar referência | yt-dlp | - | **Instalado** (`instalar.sh`, `reverse-edit/scripts/analyze.sh <link>`) | YouTube testado. Instagram costuma exigir login: pedir o arquivo | Testado |
| Copiar estilo | reverse-engineer (kevinbadi/open-edits) | kelano86/reverse-video | **Fica a nossa** (`reverse-edit`) | A nossa também acha a fonte e reconstrói em Remotion. A do kelano86 mede mais coisa (texto na tela, câmera, tipo de som): é a candidata se um dia faltar medição | Código |
| Zoom na palavra | louisedesadeleer/add-zooms | - | **Criada a nossa** (`zoom-enfase`) | Não tínhamos. A de fora mira ponto fixo e depende de escrever o mapa por tempo; a nossa mira o rosto, acha a palavra e respeita o corte | Testado (a nossa) |
| Achar e baixar B-roll | louisedesadeleer/b-roll-finder | engenheirodevideo/get-brolls, resqsenpai/b-roll-finder, viktorkav/skills | **Criada a nossa** (`broll-viral`) | O usuário liberou material com direito autoral (26/12/2026). get-brolls (AGPL) é a mais completa, mas exige aprovação e registro de direitos a cada corte; resqsenpai não tem licença para copiar; as outras são só YouTube. A nossa junta pesquisa em 5 fontes, folha, corte vertical e encaixe na palavra | Testado (a nossa); as outras, código |
| Motion | Remotion | - | **Já temos** (`remotion-best-practices`) | - | - |
| Transições | GL Transitions | scriptituk/xfade-easing | **Instalada** (`transicoes-gl`) | 499 transições; a alternativa pede recompilar o ffmpeg ou fica lenta | Testado |
| Igualar cor | isaacrowntree/color-grade-ai | - | **Fica a nossa** (`reverse-edit/scripts/grade_match.py`, `conversao-hdr`) | RB e TAC são sem LUT, e o caso do dia a dia é iPhone HDR, que já temos. Vale voltar nela se chegar gravação em log (Sony, Canon) | Código |
| Efeitos sonoros | suggest-sfx (hassancs91), nome aproximado | clipwing real-sfx, latentastronaut/la-sfx-skill | **Instalada a la-sfx** (`efeitos-sonoros`) | suggest-sfx usa chave paga; real-sfx precisa de uma biblioteca de sons própria; a la-sfx gera sem chave | Código; falta testar a geração |
| Limpar áudio | Audacity MCP | - | **Fica a nossa** (`audio-profissional`, `tratamento-voz`) | Precisa do Audacity aberto num computador, não roda na nuvem e não funciona no Audacity 4 | Código |
| Legenda animada | Legendas Express (site pago) | tscaps (`legenda-premium`, repo legendas-animadas) | **Criada a nossa** (`legendas-virais`, 27/12/2026) | Refeita só pelos vídeos públicos do site: 26 modelos com nome, contraste medido no vídeo e saída transparente. O tscaps não mistura fonte e tamanho na mesma legenda como o anúncio | Testado |
| Voz de IA e narração | NoizAI/skills, dandebar/codex-tts, lisniuse/edge-tts, ruashots/fish-s2-skill | Kokoro, VoxCPM2, Qwen3-TTS, Chatterbox, Fish S2 Pro, Edge TTS (oficiais) | **Criada a nossa** (`voice-studio-ai`, 29/12/2026) | As de fora mandam o áudio para nuvem com chave, usam serviço pago ou cobrem um modelo só. A nossa roda os modelos oficiais no computador e entrega SRT e tempos. Detalhes em `voice-studio-ai/AUDITORIA.md` | Testado (menos o Fish, que pede placa de 24 GB) |

Lista grande para procurar mais: https://github.com/zhuyansen/awesome-claude-video-skills
