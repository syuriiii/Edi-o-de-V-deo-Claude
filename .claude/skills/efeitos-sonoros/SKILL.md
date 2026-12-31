---
name: efeitos-sonoros
description: Direção sonora de vídeo - entende o roteiro, a emoção, a imagem e o ritmo e decide quando, por que e como usar efeito, com biblioteca local de 237 sons reais e licenciados (whoosh, impacto, riser, queda de grave, coração, drone, foley, ambiente, cômico, emocional, interface), kit profissional de cinema em camadas (cinema.py, "som de cinema", "som nível profissional", "trailer"), mais 19.865 sons CC0 para baixar e um motor que cria som no tamanho exato. Use quando pedirem "efeito sonoro", "sound design", "sonorizar o vídeo", "som na transição", "som cinematográfico", "deixar mais imersivo", "barulho de", ou quando faltar um som que o estilo do cliente não tem.
---

# Direção sonora

**Trailer, manifesto, abertura, motion, imagens rápidas ou "som nível profissional": leia o `CINEMA.md` e use `scripts/cinema.py`** (golpe em camadas, vazio antes, estéreo, kit profissional).

`X=.claude/skills/efeitos-sonoros/scripts/som.py`. **Antes de escolher qualquer som, leia o `DIRECAO.md`.**

## Modo cinema (emoção, fé, história, convite, aftermovie): comece por aqui
O som do **lugar** corre por baixo do vídeo inteiro e costura as cenas; efeito, só para ação que se vê. As 7 regras estão no `DIRECAO.md`.
```
C=.claude/skills/efeitos-sonoros/scripts/cama.py        # plano: P/som/cama.json (modelo: exemplos/cama_vigilia.json)
python3 $C conferir --projeto P --voz som/voz.wav --musica som/musica.wav
python3 $C montar   --projeto P --voz som/voz.wav --musica som/musica.wav --video mudo.mp4 --saida final.mp4
```
Reprova: som do nada (salto brusco sem ação na tela), buraco, troca seca de lugar, ambiente que entra colado no corte e voz coberta.
Escolhe sozinho o pedaço mais firme de cada ambiente (sem buzina nem latido). Preencha `cortes` com os tempos de corte do vídeo.
Lugares: `som.py banco "subway station"` → `baixar`. O fluxo abaixo (`propor`, efeito por palavra) é para motion, humor, venda e tela.

## Ordem de escolha do som
1. **Som do estilo do cliente** (`estilo-*/assets/sons/`): é a identidade dele; sons e volumes do manual sempre ganham desta skill.
2. **Biblioteca** (`biblioteca/`, 77 tipos): sons reais e derivados de reais. `som.py buscar "medo"`.
3. **Índice de 19.865 sons CC0** (termo em inglês): `som.py banco "church bell"` → `som.py baixar ID --projeto P [--um]`.
4. **Motor por código** (`motor/`), só para tamanho exato, 8-bit ou drone. Em teclado, coração e impacto o som real ganhou no teste.
5. Magnific (conector), se nada servir: gasta crédito do usuário.

## Fluxo (depois do vídeo montado, antes da revisão final)
```
python3 $X analisar video.mp4 --palavras trabalho/final/palavras.json --eventos eventos.json --projeto P
python3 $X propor --projeto P --clima serio        # serio | fe | humor | venda | suspense | neutro
   → LEIA o roteiro e reescreva P/som/som.json: tire, troque, acrescente. O rascunho acha palavras; quem entende a história é você.
python3 $X conferir --projeto P                    # reprova excesso, repetição, som sem motivo, som em todo corte
python3 $X montar --projeto P --musica som/musica.wav --musica-pronta --saida final.mp4
```
A música nivelada vem da skill `direcao-musical`. Se o vídeo já tem música misturada, `montar` funciona sem `--musica`, mas os silêncios
intencionais não têm como ser aplicados. `--nivel-cliente -9` usa o volume do manual do cliente. Depois, sempre `revisao-final`.

`eventos.json` = o que acontece na tela, tirado do projeto (Remotion, HyperFrames): `[{"t":3.2,"tipo":"texto|objeto|troca|clique|digita|foto","desc":"título trava"}]`.

`som.json`: `{"t":15.18,"som":"batida_porta_1","porque":"a virada, no silêncio","ganho":0,"dur":1.4,"fade":0.3,"grande_momento":true}` e
`"silencios":[{"ini":13.9,"fim":16.3,"porque":"..."}]`. O `t` é o instante em que o som **marca** (pancada, pico ou fim da subida); o começo é calculado.

## O que o `montar` já resolve
Volume contra a voz medida, sincronia da marca (erro medido no MP4: até 20 ms), reforço de grave para celular, silêncio na música, limitador,
relatório com o nível de cada efeito e a fonte de cada som. Alerta "cobre a fala" ou "quase não se ouve" tem que ser resolvido.

## Regras
- **Todo som tem um porquê** ligado à história, à emoção ou a uma ação visível. Sem isso, sai.
- Mesmo tipo de evento pequeno = mesmo som no vídeo; som forte não se repete entre vídeos (há histórico em `~/projetos/.historico_som.json`).
- Eu não escuto: tudo aqui é medido, não ouvido. Na entrega, diga ao usuário 3 a 5 instantes para ele conferir de fone.
- Som novo aprovado pelo usuário: anote `"favorito": true` no `biblioteca/biblioteca.json`. Reprovado: tire da biblioteca.
- Licenças em `biblioteca/LICENCAS.md` (tudo CC0). Não baixe do site do Freesound por robô: o site proíbe; use o índice.
- Música nunca é gerada; isso é com a `direcao-musical`.

## Motor por código
`M=motor/scripts/sfx.py` ([la-sfx](https://github.com/latentastronaut/la-sfx-skill), MIT; testado em 29/12/2026). Rode na pasta do projeto:
`uv run $M list` · `make whoosh_hit` · `make pop_run times=0.2,0.6` · `check sfx/*.wav` · `lay cues.json`.
O melhor dele é **transformar som real**: `uv run $M fx boom_from porta.wav drop=-12 tail=3` (também `riser_from`, `swell_from`, `whoosh_from`, `drone_from`).
