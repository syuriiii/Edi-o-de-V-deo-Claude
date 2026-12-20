# 01: Padrão de qualidade (checagem antes de toda entrega)

A conferência automática (`conferencia.md`) cobre os itens marcados com 🤖. Os outros você olha nos quadros.

## Som
- 🤖 Nenhuma fala cortada no início ou no fim (bordas pela energia do áudio, não pelo Whisper).
- 🤖 Duração do vídeo = linha do tempo (imagem e som com o mesmo nº de quadros).
- 🤖 −14 LUFS, pico ≤ −1 dBTP. Voz limpa (DeepFilterNet limitado a 25 dB) + EQ de presença + compressor leve.
- Trilha nunca disputa com a voz. Começa cheia no 1º quadro. ~1 s de respiro de imagem no final, com fade da trilha.
- Sem estalo nos cortes (micro-fade de 6 ms já aplicado).

## Imagem
- 🤖 Todo corte muda ângulo e/ou zoom. 🤖 Nenhum plano < 1,6 s.
- Cor: conversão padrão (sem LUT). Câmera com imagem ruim (preta, borrada, tampada) é evitada automaticamente.
- Zoom digital máximo 1,20 (acima disso perde nitidez em 1080p de origem).
- Rosto livre: legenda e títulos nunca sobre olhos e boca.

## Conteúdo
- 🤖 Sem bastidor, sem outra voz, sem ditado, sem retake, sem frase repetida.
- A história se entende sozinha para quem não estava lá (começo, luta, virada, depois, mensagem).
- Abertura forte nos primeiros 5 s (gancho). Final limpo, na mensagem, sem "é isso, tchau".
- 🤖 Foto nunca em cima de destaque. Foto entra no momento exato em que ele fala daquilo.

## Entrega
- `~/entregas/<nome>/<nome>_final.mp4`. Resumo curto ao usuário: duração bruta → final, o que saiu, ⚠️ restantes.
