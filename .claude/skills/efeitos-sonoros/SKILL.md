---
name: efeitos-sonoros
description: Cria efeitos sonoros por código (whoosh, impacto, subida com batida, pop, digitação, contador, clique, disco arranhado, rebobinar, chuva, 8-bit) no tamanho exato do movimento e coloca no quadro certo, sem chave, sem crédito e sem baixar banco. Use quando pedirem "efeito sonoro", "som na transição", "som quando aparece o texto", "barulho de digitação", "sonorizar o vídeo", ou quando faltar um som que o estilo do cliente não tem.
---

# Efeitos sonoros por código

Motor: [la-sfx-skill](https://github.com/latentastronaut/la-sfx-skill) (MIT, commit e62c3e9), copiado em `motor/`.
**Situação (26/12/2026): código lido e lista de sons aberta aqui; a geração de um som ainda não foi testada neste ambiente.**
Na primeira vez, gere um `pop`, rode o `check` e confirme antes de usar em entrega.

## Ordem de escolha
1. **Som que o estilo do cliente já tem** (`estilo-*/assets/sons/`): é a identidade dele, sempre vem primeiro.
2. **Esta skill**: som no tamanho exato, ou que o estilo não tem.
3. **Som real** (vidro, porta, moeda, multidão): o motor não faz bem. Busque com `reverse-edit/scripts/audio_search.py sfx "<termo em inglês>"`.

## Uso (rode na pasta do projeto, nunca no repositório)
```
X=<repo>/.claude/skills/efeitos-sonoros/motor/scripts/sfx.py
uv run $X list --world youtube            # sons prontos por tipo de vídeo (cinematic, ui, 8-bit, cartoon, horror…)
uv run $X list whoosh_hit                 # para que serve e quais ajustes aceita
uv run $X make whoosh_hit                 # algo entra voando e para
uv run $X make riser_hit lead=1.5         # subida, com a batida exatamente em 1,5 s
uv run $X make pop_run times=0.2,0.6,1.0  # um pop por item da lista
uv run $X check sfx/*.wav                 # clipe, corte no começo ou no fim, silêncio sobrando
uv run $X lay cues.json                   # põe cada som no quadro e grava uma trilha só
```
`cues.json`: `{"fps":30,"seconds":42,"cues":[{"file":"sfx/whoosh_hit_v001.wav","frame":96}]}`

## Qual som em cada momento
| Momento | Som |
|---|---|
| Troca de cena com movimento | `whoosh`, com o pico no corte |
| Título entra e trava | `whoosh_hit` |
| Texto ou ícone aparece / desliza | `pop` / `swish_pop` |
| Lista item por item | `pop_run` |
| Número subindo | `count_up` |
| Antes e depois, resultado | `reveal` |
| Gancho, revelação grande | `riser_hit` |
| "Dois dias depois" / "volta" | `time_skip` / `rewind` |

## Regras
- O tempo sai do projeto (quadro do corte, da palavra ou da animação), nunca do olho. Um quadro antes parece certo; um depois parece erro.
- Mesmo tipo de evento = mesmo som no vídeo inteiro. Sem mudança na tela, sem som.
- Volume: vale a regra do manual do cliente. Sem regra: acima da música e abaixo da voz (cerca de -9 dB), e audível no celular.
- Eu não escuto: `check` mede defeito, não gosto. Som novo vai para o usuário ouvir antes de virar padrão do estilo.
- Isto é para efeito. Música continua sendo buscada pronta, nunca gerada.
