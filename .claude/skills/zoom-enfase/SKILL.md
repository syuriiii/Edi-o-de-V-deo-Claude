---
name: zoom-enfase
description: Dá zoom na palavra que a pessoa enfatiza (seco), aproxima devagar numa frase forte ou sobe um degrau a cada item de uma lista, mirando o rosto, num vídeo já cortado e sem mexer no áudio. Use quando pedirem "zoom na palavra", "zoom na hora que fala", "dar ênfase", "punch-in", "mais dinâmico", em vídeo sem cliente definido ou quando o usuário pedir. O zoom que esconde corte já é da decupagem.
---

# Zoom na palavra

```
Z=<repo>/.claude/skills/zoom-enfase/scripts/zoom.py
python3 $Z palavras decupado.mp4                        # texto com o tempo de cada palavra
python3 $Z aplicar decupado.mp4 --mapa-texto "soco:muda;aproxima:isso..tudo;lista:corte,cor,som" --saida com_zoom.mp4
```
`palavra#2` = a segunda vez que aparece. Para tempo exato, `dura` ou `zoom` próprios, passe um `mapa.json` (formato no topo do script).

| Movimento | Quando | Padrão |
|---|---|---|
| `soco` | uma palavra que ela carrega na voz | 1,15, entra e sai seco |
| `aproxima` | a frase que é o ponto do vídeo | até 1,08, devagar |
| `lista` | 2 a 4 itens seguidos | +0,06 por item |

- O foco é o rosto, um por cena. Sem rosto ele avisa: use `--foco x,y`.
- O zoom acaba no corte de cena. `--max` (1,2) é o teto; com pouca resolução, baixe.
- Deixe a maior parte do vídeo sem zoom. Ele avisa acima de 50%.
- Rode **depois da decupagem e antes de transição, legenda e destaque** (senão o texto cresce junto).
- **Manual do cliente manda**: TAC proíbe zoom exagerado; Carol é zoom suave; Ingrid e Serenari têm zoom próprio.
- A decupagem já alterna 1,08 nos cortes. Não some os dois na mesma cena.

A ideia dos três movimentos veio de [add-zooms](https://github.com/louisedesadeleer/add-zooms) (MIT). O motor é nosso.
