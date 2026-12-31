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
| Efeitos sonoros | suggest-sfx (hassancs91), nome aproximado | clipwing real-sfx, latentastronaut/la-sfx-skill | **Instalada a la-sfx** (`efeitos-sonoros`) | suggest-sfx usa chave paga; real-sfx precisa de uma biblioteca de sons própria; a la-sfx gera sem chave | Testado em 29/12/2026: gera certo; som real ganhou em coração, impacto e teclado |
| Som de cinema | Sonniss #GameAudioGDC (archive.org) | FSD50K/Freesound (o que tínhamos) | **Instalada** (`efeitos-sonoros/scripts/cinema.py`, 30/12/2026) | Estúdio profissional, uso comercial sem crédito; 132 de 133 sons do kit em estéreo, contra 55 de 237 da nossa biblioteca. Não pode ir para o Git nem treinar IA | Testado (medido, não ouvido) |
| Limpar áudio | Audacity MCP | - | **Fica a nossa** (`audio-profissional`, `tratamento-voz`) | Precisa do Audacity aberto num computador, não roda na nuvem e não funciona no Audacity 4 | Código |
| Salvar fala muito ruim (longe, eco, ventilador) | Sidon (sarulab-speech) | VEED Clean Speech e ElevenLabs Isolate (Magnific) | **Sidon** (`audio-profissional/scripts/reconstruir.py`) | Recria a voz, grátis e roda aqui. Os do Magnific gastam crédito (150 e 300 por 75 s, estimado) e não foram testados neste caso; 31/12/2026: limpar com MossFormer2 antes dá mais palavra certa (`voz_maxima.py`; nota DNSMOS 1,1 → 3,5) | MIT |
| Legenda animada | Legendas Express (site pago) | tscaps (`legenda-premium`, repo legendas-animadas) | **Criada a nossa** (`legendas-virais`, 27/12/2026) | Refeita só pelos vídeos públicos do site: 26 modelos com nome, contraste medido no vídeo e saída transparente. O tscaps não mistura fonte e tamanho na mesma legenda como o anúncio | Testado |

## Auditoria de 29/12/2026 (18 projetos)

Máquina: 4 núcleos, 15 GB, sem placa de vídeo. "Testado" = rodou aqui; "Código" = só leitura. PESQ vai de 1 a 4,5; "ouvido" é a nota do modelo CLAP, não de gente.

| Projeto | Licença | Decisão | O que ficou ou por que não | Base |
|---|---|---|---|---|
| Barty-Bart/motion-graphics | MIT, sons CC0 | **Adaptar** | Sons CC0 na nossa biblioteca. O script põe som por categoria fixa e apagou a narração do vídeo de teste (é feito para motion mudo) | Testado |
| Mxx0b10/claude-add-sound-skill | MIT | **Adaptar ideias** | Alinhar pela marca do som, máximo de 3 juntos, histórico entre vídeos. Sem sons; detecção de batida F 0,343 | Testado em parte |
| MichaelBarney (free-audio) | MIT | Descartar | Busca no Openverse em 0,3 s, mas só 10 por dia sem cadastro; nosso índice local não tem limite | Testado |
| NullumNomen/sound-skills | sem licença | **Descartar** | Raspa o Freesound (o site proíbe) e instrui o agente a oferecer versão paga | Testado |
| bryllim/fun-sfx | código MIT, sons sem direito claro | **Descartar** | Sons de meme e jogo sem licença comprovada | Código |
| SonyResearch/MMAudio | código MIT, pesos **sem uso comercial** | **Descartar** | 8,3 GB e 50 a 142 s por som; não ganhou com folga em nada | Testado |
| nemock/audio-cleanup | MIT | Descartar | PESQ 1,47 contra 1,85 da nossa limpeza; tirar zumbido antes não ajudou | Testado |
| guia-matthieu/clawfu sound-design-film | MIT (segundo a busca) | **Adaptar ideias** | Princípios de Walter Murch: som que se sente sem notar, poucas camadas. Virou o "modo cinema" da `efeitos-sonoros` | Só a página pública lida |
| calesthio/sound-design-foley e badgids/sound-design | não conferida / Apache-2.0 | **Adaptar ideias** | Separar ambiente, foley, efeito e silêncio, com distância e sala de cada som. Dependem de som gerado por IA; a nossa usa som real | Só a página pública lida |
| jarrodwatts/launch-film (sound) | não conferida | Descartar para emoção | Som em todo movimento (352 em 39 s): serve a filme de produto, é o oposto do que o usuário pediu | Só a página pública lida |
| tonnpa/vocal-separation | sem licença | **Adaptar** pelo Demucs original (MIT) | Voz com música: PESQ 1,16 → 2,92 (`separar_musica.py`) | Testado |
| ThePlasmak/whisperx | MIT | **Adaptar a técnica** | 23 ms contra 32 ms da nossa, com quase o dobro da memória. A nossa passou a valer para todos os clientes | Testado |
| OpenMontage | AGPL | Só ideias | Batida igual à do nosso aftermovie antigo; não copiar código | Testado em parte |
| AEON-7/aeon-music-video | MIT | Descartar | Efeito reativo à batida, estética psicodélica; mesma detecção do librosa | Código |
| matt-j-penny/free-b-roll | sem licença | Descartar | Não anda sem chave; a nossa `broll-viral` faz mais | Testado (parou na chave) |
| AliRash3ed/Rotodraft | MIT | Descartar | Clipe fixo de 3 s, depende de IA paga | Código |
| WhiteTowerAI/cut-as-code | MIT | Descartar | Pede aprovação a cada etapa e chave do Pexels | Código |
| melvynx/video-agent-skills | MIT | Descartar | Ideia guardada: acervo do B-roll do próprio cliente | Código |
| mrrajrumel/motion-skill | MIT | Descartar | Tempo de palavra estimado (~0,2 s); o nosso é medido | Código |
| rtadewald/agent-video-editor | sem licença | Só ideias | Trilha diferente das últimas e reprovar whoosh em toda troca viraram regra nossa | Código |
| assafkip/claude-video-editor | proíbe revenda | Descartar | Exige ElevenLabs | Código |
| *CPJKU/beat_this* (fora da lista) | MIT | **Instalado** | Batida F 0,987 contra 0,902; 6 de 6 BPM | Testado |
| *FSD50K* (fora da lista) | sons CC0 | **Instalado** (índice) | 19.865 sons reais com rótulo humano | Testado |
| *HyperFrames* (fora da lista) | - | Compatível | Vídeo de 33,6 s renderizado em 67 s e sonorizado aqui | Testado |
| appariciojunior/video-editor-skills | CC BY-NC (proíbe uso em serviço pago) | Descartar | Nada foi aproveitado, por causa da licença; usa DaVinci e Epidemic Sound (pago) | Licença e textos de som e ritmo |
| atomcut/soundexpert, dungnotnull/sound-design-foley-assistant | MIT / sem licença | A avaliar | Os dois do GitHub mais próximos do que queremos (som de cinema e foley) | Só a descrição: abrir o código foi bloqueado na sessão de 30/12/2026 |

Lista grande para procurar mais: https://github.com/zhuyansen/awesome-claude-video-skills
