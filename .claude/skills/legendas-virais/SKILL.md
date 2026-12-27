---
name: legendas-virais
description: Pack profissional de 26 legendas animadas com nome (Neon Pincel, Escada, Lilás Cascata, Carmim, Azul Veloz, Roxo Gigante, Rosa Sussurro, Brasa, Amarelo Manchete, Placar, Ciano Assinatura...), tiradas quadro a quadro do anúncio Legendas Express. Transcreve, escolhe a palavra-chave, mistura fontes (grotesca pesada + serifa itálica + fina), sincroniza cada linha com a fala, mede o fundo do vídeo e corrige a cor, e entrega MP4 ou camada transparente para CapCut/Premiere. Use quando pedirem "legenda animada", "legenda viral", "legenda do Instagram", "legenda braba", "coloca a legenda <nome>", "legenda com contraste de fonte", "Legendas Express", ou legenda em vídeo sem estilo de cliente definido.
---

# Legendas Virais

Se o vídeo é de um cliente com skill própria, a legenda do manual dele vale mais. Só troque por esta se o usuário pedir.
Vídeo HDR de iPhone: passe antes por `conversao-hdr` (o script recusa e avisa).

## Uso

```bash
L=.claude/skills/legendas-virais/scripts/legendar.py
bash .claude/skills/legendas-virais/scripts/fontes.sh     # 1x por conversa: fontes que não ficam no Git
python3 $L lista                                          # nomes, clima e combos
python3 $L roteiro video.mp4 --combo viral                # ou --modelo "roxo gigante"
#   -> leia e CORRIJA video_legenda/roteiro.txt
python3 $L previa video.mp4                               # -> video_legenda/previa.jpg: OLHE
python3 $L render video.mp4 --saida final.mp4             # ou --transparente (.mov com alfa)
python3 $L mostruario amostra.mp4 --texto "seu *texto* aqui" [modelos]
```

## Escolha

- O usuário disse um nome ou apelido: `--modelo`. Disse o clima: `--combo` (negocios, viral, elegante, feminino, dinheiro, emocao, jovem, tech, podcast).
- Não disse nada: escolha o combo pelo assunto e conte qual foi. Um vídeo usa **1 combo**, não um desfile dos 26.
- O combo já alterna: legenda **base** (frase branca) nas falas de ligação e **destaque** (3 fontes + cor) nas falas fortes.

## Revisão do roteiro (é aqui que a legenda fica inteligente)

Uma linha = uma legenda: `modelo cor=#hex y=0.6 x=0.5 tam=1.1 | texto com a *palavra-chave*`. O script dá o primeiro palpite; você lê a fala e decide:

1. Português, nomes próprios e números. Corrigir a palavra não perde o tempo dela.
2. A chave é a palavra que **carrega o sentido** (promessa, número, dor, virada), nunca artigo ou verbo de ligação. Número vai com o que ele conta: `*3 segundos*`.
3. A linha termina onde a ideia termina. De 3 a 7 palavras. Não deixe sobra de uma palavra fraca sozinha.
4. Destaque só onde há peso. Duas falas fortes seguidas: varie o modelo dentro do combo.

## Contraste automático

Cada legenda mede o pedaço do vídeo atrás dela: cor que some é clareada dentro da mesma família; pé de degradê escuro sobe; a sombra é dosada por brilho e textura; em fundo claro o branco vira tinta escura. `--sempre-branca` desliga essa última parte (use em cliente que exige legenda branca). A altura vem do queixo da pessoa e o bloco nunca passa de 82% da tela (botões do Instagram).

## Antes de entregar

Olhe a `previa.jpg` inteira: rosto livre, nada ilegível, português. No vídeo pronto, veja alguns quadros da entrada. Depois siga a `revisao-final`.

## Fontes e licença

A serifa itálica (Relationship of Mélodrame) é **só para uso pessoal**. Em anúncio ou vídeo de cliente: comprar a licença, ou rodar com `SO_LIVRES=1` na frente do comando, que troca as fontes baixadas por reservas livres. Avise o usuário na entrega. `fontes/baixadas/` nunca vai para o Git (repositório público).

Medidas, movimento e fonte de cada modelo: [`CATALOGO.md`](CATALOGO.md). Folha com todos: `folha.jpg`.
