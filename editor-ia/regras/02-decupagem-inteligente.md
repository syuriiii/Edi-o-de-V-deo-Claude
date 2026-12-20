# 02: Decupagem inteligente (testemunho)

A IA erra aqui quando confia só no texto. Use as **duas** pistas que o `falas.md` traz:

| Pista | Onde aparece | Leitura |
|---|---|---|
| Voz | coluna `P` / `O` / `?` | P = protagonista (tom e nível aprendidos do monólogo); O = outra pessoa (mais longe do microfone ou outro tom) |
| Texto | `[BASTIDOR]`, `[DITADO>Sxxx]`, `[REPETE_DITADO<Sxxx]`, `[RETAKE>Sxxx]`, `[PERGUNTA]`, `[HESITACAO]` | marcações automáticas; o agente confirma |

## Sai sempre
- Organização da gravação: "já vamos?", "tá tão cedo", "deu certo aí?", "pode começar", "olha pra câmera", "de novo".
- Conversa paralela, inclusive DELE ("calma aí, tô falando com ela aqui ainda", "oi, tudo bem, dona?").
- Ditado: alguém lê/sopra o roteiro e ele repete → sai quem ditou; fica a fala dele (se soar lida demais e houver
  outra versão espontânea da mesma ideia, fica a espontânea).
- Pergunta do entrevistador (a resposta dele precisa se sustentar sozinha; se não, use `de` para começar no ponto certo).
- Retake: fica a versão **completa e fluida**; empate → a última.
- Hesitação solta, falso começo, repetição interna ("eu fui, eu fui lá" → `pular`).

## Fica sempre
- A história inteira dele, mesmo longa. Emoção real (choro, riso, voz embargada) e a pausa antes de uma frase forte.
- Detalhe concreto (nome de lugar, idade, ano): é o que dá verdade ao testemunho.

## Dúvida (`?`)
Leia as falas vizinhas. Se continua em dúvida, pergunte ao usuário citando o ID e o tempo: não chute.

## Ordem
Cronológica da vida dele (não da gravação). Permitido abrir com 1 frase forte do clímax como gancho (cold open)
e depois voltar ao começo. Nunca montar frase com pedaço de outra (só frase inteira ou `de`/`ate` em pausa).
