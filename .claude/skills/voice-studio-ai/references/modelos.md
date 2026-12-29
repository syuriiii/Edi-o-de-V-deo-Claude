# Modelos

| id | Modelo | Licença | Emoção | Vozes | Pesos | RAM sem placa | Placa de vídeo |
|---|---|---|---|---|---|---|---|
| `kokoro` | Kokoro 82M | Apache 2.0: uso comercial liberado | não tem | 3 prontas | 0,3 GB | 2 GB | 1 GB |
| `edge` | Edge TTS | Código LGPL-3.0; vozes da Microsoft: uso comercial sem garantia | não tem | 6 prontas | internet | - | - |
| `chatterbox-ptbr` | Chatterbox V3 Brasil | MIT: uso comercial liberado | expressividade e ritmo | voz padrão, clonagem | 3,2 GB | 7,1 GB | 6 GB |
| `chatterbox-v3` | Chatterbox Multilingual V3 | MIT: uso comercial liberado | expressividade e ritmo | voz padrão, clonagem | 3,2 GB | 7,1 GB | 6 GB |
| `voxcpm2` | VoxCPM2 | Apache 2.0: uso comercial liberado | direção em texto | clonagem, criação por descrição | 5,0 GB | 11,7 GB | 8 GB |
| `qwen-17-custom` | Qwen3-TTS 1.7B Vozes | Apache 2.0: uso comercial liberado | direção em texto | 9 prontas | 4,5 GB | 5,8 GB | 6 GB |
| `qwen-17-design` | Qwen3-TTS 1.7B Criação | Apache 2.0: uso comercial liberado | direção em texto | criação por descrição | 4,5 GB | 5,2 GB | 6 GB |
| `qwen-06-base` | Qwen3-TTS 0.6B Clonagem | Apache 2.0: uso comercial liberado | não tem | clonagem | 2,5 GB | 3,4 GB | 3 GB |
| `qwen-17-base` | Qwen3-TTS 1.7B Clonagem | Apache 2.0: uso comercial liberado | não tem | clonagem | 4,5 GB | 5,5 GB | 6 GB |
| `fish-s2-pro` | Fish Audio S2 Pro | Fish Audio Research License: só uso pessoal ou pesquisa | marcações | voz padrão, clonagem | 11,0 GB | não roda | 24 GB |

Memória de placa de vídeo é estimativa: não houve placa para medir. O Fish Audio S2 Pro está integrado pelo código oficial, mas **nunca gerou áudio aqui**, porque pede placa de 24 GB.

## Medido em 29/12/2026

Mesmo roteiro em todos ("Em 25/12/2026, às 19h30, 2 mulheres voltaram para casa. O Dr. Paulo leu João 3:16 em voz alta. E, pela primeira vez em 10 anos, ninguém teve medo do amanhã."), com direção "esperança", uma geração por modelo, em 4 núcleos Xeon de 2,1 GHz, 16 GB de RAM e sem placa de vídeo.

| Modelo | Voz | Fala | Espera por segundo de fala | Pico de RAM | Palavras reconhecidas | Palavras por minuto |
|---|---|---|---|---|---|---|
| Kokoro 82M | Dora | 14,8 s | 0,3 s | 1,4 GB | 100% | 187 |
| Edge TTS | Francisca | 17,7 s | 1,4 s (internet) | 0,1 GB | 100% | 163 |
| Qwen3-TTS 0.6B Clonagem | voz criada no estúdio | 17,4 s | 2,8 s | 3,1 GB | 100% | 166 |
| Chatterbox V3 Brasil | voz padrão | 12,0 s | 3,6 s | 7,1 GB | 91% | 229 |
| Qwen3-TTS 1.7B Criação | por descrição | 21,0 s | 4,1 s | 4,8 GB | 100% | 137 |
| Qwen3-TTS 1.7B Vozes | Ryan | 24,5 s | 4,7 s | 5,8 GB | 100% | 118 |
| VoxCPM2 | voz criada no estúdio | 17,4 s | 4,8 s | 11,6 GB | 100% | 165 |

A espera inclui abrir o modelo quando ele estava fechado. "Palavras reconhecidas" é o Whisper small ouvindo o resultado: mostra se as palavras saíram, não se a voz é bonita. Uma amostra por modelo é pouco para ordenar os que empataram. O Chatterbox V3 Brasil falou rápido e tropeçou em "vinte e seis" e "capítulo" (85% numa geração, 91% na outra): confira sempre os trechos dele com número.

Com uma frase curta e voz clonada, também passaram com 100% das palavras: Qwen3-TTS 1.7B Clonagem (5,5 GB de pico) e Chatterbox Multilingual V3 (6,5 GB).

## Qual usar

- **Rascunho, volume grande, vídeo curto**: Kokoro. Quase imediato, sem emoção.
- **Narração com emoção ou voz original**: VoxCPM2 ou Qwen 1.7B Criação. Crie a voz uma vez na tela Criar voz e reuse o perfil.
- **Voz clonada autorizada**: VoxCPM2 (com direção) ou Qwen Clonagem 0.6B (mais leve, sem direção).
- **Expressividade sem escrever direção**: Chatterbox V3 Brasil. Põe marca d'água inaudível no áudio e o projeto original não recebe mais manutenção.
- As 9 vozes do Qwen Vozes são de falantes de outros idiomas: podem ter sotaque em português.

Direção em texto funciona melhor em inglês: `calm, intimate, documentary tone`.

## Sotaque brasileiro no Qwen (29/12/2026)

O usuário gostou da qualidade do Qwen e do Chatterbox Multilingual, mas o Qwen soou português de Portugal. O Qwen trata "português" como uma língua só e, na clonagem, **copia o sotaque da amostra**. Medido pelos sons (wav2vec2 de fonemas; voz de Portugal = -0,45, vozes brasileiras = +0,15 a +0,21, uma régua com poucas vozes):

| Como | Sotaque |
|---|---|
| Qwen Clonagem com amostra criada no próprio Qwen | -0,26 (Portugal) |
| Qwen Clonagem com amostra do VoxCPM2 que descendia da anterior | -0,07 a -0,15 |
| Qwen Criação, pedindo sotaque paulistano na descrição | +0,03 a +0,13 |
| **Qwen Clonagem 1.7B ou 0.6B com amostra da voz Alex do Kokoro** | **+0,19 a +0,21** ("noitchi", "djisse") |
| Chatterbox Multilingual, com qualquer amostra | +0,15 a +0,21 |

Receita: gere no Kokoro (`pm_alex`, velocidade 0,9) o texto "Bom dia, gente! Ontem de noite, o Tiago me disse uma verdade: de repente, a vida muda de direção. Eu ri, tive vontade de desistir, mas decidi tentar de novo."; em Clonar voz, use esse áudio com essa transcrição e, como dono, "voz sintética do Kokoro"; narre no Qwen Clonagem. Gravação real e autorizada de um brasileiro também serve de amostra. Não use amostra criada no Qwen.
