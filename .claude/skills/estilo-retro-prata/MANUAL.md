# Manual: Retrô prata (FJU Brasilândia, 2026)

## Visual
- Letras: Archivo Variable 900 expandida, prata 3D com grão e brilho que atravessa; lateral na cor do evento. Ouro só para Deus, vida nova, 2027 e os estados do Ide.
- Frase pequena em Montserrat Light com play vermelho, colada em cima da palavra forte.
- Tira de filme em cima e embaixo nas telas de arte/frase; círculos finos; poeira dourada; fundo escovado.
- Cor por evento: luau turquesa, dance roxo, help verde, sunset laranja, olimpíadas vermelho, vigília violeta, atendimentos ocre, batismo azul claro.
- Logo oficial da FJU com a pomba na capa; nunca "FJU" em fonte solta no lugar dela.

## Cada evento
1. Passagem própria (queima, feixe dourado, faixas, obturador, íris, play, chicote).
2. Arte oficial entra em 3D e bate quando o nome é falado.
3. Fotos com um destaque por ideia da fala; número grande contando, com foto dentro das letras.
4. Depois da fala entra o refrão com voz: mural com a arte no meio, leque, rolo de filme ou giro 3D.

## Regras que evitam retrabalho
- Texto nunca sobre rosto: `rostos.py` mede e `linha.py` escolhe o canto; se nada servir, a foto vira quadro e o texto fica embaixo.
- `cabe()` mede a palavra e diminui o que passaria da margem.
- Texto atrás da pessoa: no máximo ~31% de cada letra coberta (`recorta()`).
- Foto parada em tela cheia até ~3 s; nunca repetir a mesma entrada em seguida.
- Sem foto/vídeo do assunto: não entra nem é falado.
- Números e datas só com fonte conferida (universal.org).
- Foto com menos de ~1900 px: usar em quadro, mural ou tira, não em tela cheia.

## Som
- Uma música da Banda FJU por evento, escolhida pelo tema; instrumental sob a narração, com voz no refrão.
- Voz -15 LUFS, música 10 dB abaixo medida trecho por trecho, refrão no mesmo nível do vídeo (-14 LUFS, pico -1,3).
- Efeitos cinemáticos: vento na troca, impacto grave na arte e no título, câmera em cada foto, clique no rolo, brilho no ouro. O `linha.py` gera a lista sozinho.
- Depoimentos: DeepFilterNet com limite de 15 dB (com 24 o fim de "almas" ficou menos claro).

## Tropeços
- `birefnet-portrait` estoura a memória; usar `birefnet-general-lite`.
- Render em swangle: ~50 s a cada 200 quadros com 4 núcleos; não rodar outra coisa pesada junto.
- Mudou `src/`, `linha.json` ou `public/`: refazer o `pacote` antes de renderizar.
