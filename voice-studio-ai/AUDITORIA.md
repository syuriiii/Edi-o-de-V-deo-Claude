# Pesquisa, auditoria e licenças

Consulta em dezembro de 2026. Todo repositório foi baixado para fora do projeto. **Nenhum script de terceiro foi executado**; o estúdio usa as bibliotecas oficiais em ambientes isolados e código próprio. A leitura completa cobriu os arquivos citados abaixo; o resto passou por busca de padrões de risco (baixar e executar, `eval`, apagar pastas, envio de dados, chaves).

## Modelos

| Projeto | Licença | Situação |
|---|---|---|
| [Kokoro](https://github.com/hexgrad/kokoro) | Apache 2.0 | Integrado e testado |
| [VoxCPM2](https://github.com/OpenBMB/VoxCPM) | Apache 2.0 | Integrado e testado |
| [Qwen3-TTS](https://github.com/QwenLM/Qwen3-TTS) | Apache 2.0 | Integrado e testado |
| [Chatterbox](https://github.com/resemble-ai/chatterbox) | MIT | Integrado e testado. Marca d'água PerTh em todo áudio. Projeto sem manutenção desde agosto de 2026 |
| [Fish Audio S2 Pro](https://github.com/fishaudio/fish-speech) | Fish Audio Research License: uso comercial exige contrato | Integrado, **sem teste de geração**: pede placa de 24 GB |
| [edge-tts](https://github.com/rany2/edge-tts) | LGPL-3.0 no código; o serviço é da Microsoft | Integrado e testado. On-line, sem licença comercial publicada para esse uso |
| [faster-whisper](https://github.com/SYSTRAN/faster-whisper) | MIT | Confere a fala e mede o tempo das palavras |

## Skills de terceiros

| Skill | O que se achou | Decisão |
|---|---|---|
| lisniuse/edge-tts (`67f127e`) | Instalador de dependências simples, sem risco aparente | Não usada: a biblioteca oficial faz o mesmo |
| itsskofficial/demoforge (`ef502a7`) | Bom guia de amostra para clonagem | Aproveitada a orientação de duração e transcrição da amostra |
| ruashots/fish-s2-skill (`fbaa855`) | Depende do ComfyUI; traz medições úteis | Não usada: o adaptador fala direto com o código oficial |
| jeffrichley/cli-me (`cb7ed9c`) | Lista de problemas conhecidos | Só leitura |
| NoizAI/skills (`da31cc8`) | Manda texto e áudio para a nuvem do noiz.ai, com chave | Recusada |
| dandebar/codex-tts (`d4019aa`) | Mistura Qwen local com OpenAI e ElevenLabs, que são pagos | Recusada |
| openlark/skills (`d558f6d`) | Instruções para o VoxCPM, sem script | Só leitura |

## Cuidados do estúdio

- Pesos baixados do repositório oficial em revisão fixa, com o tamanho de cada arquivo conferido.
- Clonagem exige nome do dono e declaração de autorização, guardados no perfil. É uma declaração: o programa não tem como verificar quem é a pessoa.
- Projeto marcado como comercial recusa modelo só de pesquisa.
- As vozes clonadas e criadas herdam a licença do modelo; o direito sobre a voz continua sendo da pessoa.
