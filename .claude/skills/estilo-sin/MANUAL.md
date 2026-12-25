# Manual de Edição: Reels Sin Seguros

Base: estilo da TAC (`estilo-tac/MANUAL.md`), com outra identidade visual. ⚠️ = pedido do cliente.
**Status:** padrão dos vídeos 1, 5, 6, 7 e 8 (dez/2026), com os ajustes pedidos pela cliente (letras de destaque menores, nenhuma fala cortada).
⚠️ A cliente final é **muito exigente**: confira cada corte, palavra e enquadramento antes de entregar.

## 1. Identidade ⚠️
- Preto `#0A0A09`, amarelo **`#EBD84D`** (cor enviada pelo cliente), branco. Nada de roxo.
- Logo em vetor: `remotion/src/logo.ts` e `assets/logo_sin.svg` (tirada de um print; trocar pelo arquivo original se ele mandar).
- Linguagem dos motions: as **faixas onduladas do globo** (fundo que corre, transição que varre a tela, sublinhado, assinatura).
- Dois temas: `escuro` (padrão) e `amarelo` (impacto: número e CTA). Alterne para o vídeo não ficar repetido.
- Escreve-se **Sin Seguros**. O Whisper erra ("Sim", "Cin"): corrija no `palavras.json` só onde for a marca. Não crie troca
  automática de "sim" → "Sin", porque "sim" também é palavra comum.

## 2. Decupagem e cor ⚠️
- Cor: conversão padrão (`conversao-hdr`), sem LUT. O `editar.py preparar` já faz.
- Vale tudo do MANUAL da TAC §3: melhor take completa, zero retake, sem bastidor nem leitura fora do microfone, ritmo
  `--max-pausa 0.25 --respiro 0.10 --zoom 1.08`; retranscrever trecho com voz e sem texto; ouvir/ler o resultado final inteiro.
- ⚠️ **Retakes:** o bruto tem muito erro. Em geral a **última versão** da fala é a melhor: comece por ela e só troque se estiver incompleta, com tropeço ou pior que outra.
- ⚠️ **Zoom do bruto:** pode vir com zoom ou enquadramento diferente entre os clipes. Compare um quadro de cada take escolhida e iguale o
  tamanho e a posição do rosto antes de aplicar o zoom alternado; o zoom nunca corta a cabeça nem dá salto estranho.
- Zoom de ênfase: peça `zoom` no roteiro (lento, ou `"modo":"seco"` para punch-in na palavra forte).

## 3. Legenda de fala (`scripts/legendar.py`)
- Igual à TAC (Staatliches, caixa alta, 1 a 3 palavras, 78% da altura, caixinha desliza em 0,10 s).
- ⚠️ Caixinha **amarela** passa atrás; a letra fica **sempre branca** com contorno e sombra (igual CapCut), inclusive dentro da caixinha.
- "?" em toda pergunta. ⚠️ **Nunca some durante a fala**: em motion e onda ela só desce; sai apenas a palavra que o destaque já mostra (`--edicao roteiro.json`).

## 4. `roteiro.json` (tudo em segundos da base; `at` = momento em que a palavra é falada)
Campos gerais: `base`, `base_dur`, `rosto_y` (centro do zoom, 0 a 1), `musica` `{"arq":"trilha.mp3","vol":0.30}`, `assinatura_frase`, `itens`.
Os efeitos sonoros e as ondas de transição entram sozinhos.

| `t` | O que é | Campos |
|---|---|---|
| `destaque` | frase forte sobre a fala, 1 a 3 linhas | `linhas:[{txt,at,cor: branco/amarelo/caixa}]`, `anim: sobe/carimbo/onda/varre` (sem ele, alterna), `y` |
| `pill` | etiqueta com ícone, junto com a legenda | `txt`, `icone`, `lado: esq/centro/dir`, `y`, `tema: amarelo/escuro` |
| `zoom` | zoom na fala | `forca`, `modo:"seco"` |
| `broll` | clipe em `public/broll/` | `src`, `fx`, `fy`, `janela:true` |
| `protecao` | o bem no centro, anéis fecham e os riscos batem e voltam | `icone`, `fechaAt`, `riscos[]` (até 4) |
| `comparar` | SEM x COM | `esq`/`dir`: `{titulo,icone,at,itens[]}`; `ok:true/false` no item força ✓ ou ✕ |
| `passos` | caminho em S (3 ou 4) | `itens[]` com `icone` |
| `numero` | contagem com anel | `valor`, `prefixo`, `sufixo`, `casas`, `caixa`, `at`, `caixaAt` |
| `barras` | comparação de grandeza | `itens:[{txt,valor,rotulo,at,forte}]` |
| `predio` | hospital que acende um andar por estrutura citada (até 4, de baixo para cima) | `itens[]` com `icone` |
| `celular` | conversa: cada pedido do cliente entra e ganha ✓ (até 4) | `itens[]` com `icone`, `nome` |
| `lista` | checklist com ícones (até 5) | `itens[]` com `icone` |
| `cta` | chamada final, termina em `base_dur` | `titulo`, `icone`, `botao`, `botaoAt` |

Motions aceitam `kicker`, `titulo` e `tema`. Ícones: escudo, carro, casa, vida, familia, dinheiro, documento, relogio, alerta,
celular, empresa, conversa, saude, viagem, subir, mapa (novo ícone = traços em `ICONES`, `Base.tsx`).

## 5. Quantidade e escolha ⚠️
- **Muito destaque (em quantidade, não em tamanho: letra ~1/3 menor que a TAC):** um a cada 4 a 6 s de fala, em toda frase forte (dor, promessa, número, virada). O cliente reclamou de pouco.
- **Pills:** 2 a 4 por vídeo, quando ele cita um produto, bem ou conceito.
- **Motions de tela cheia:** ⚠️ poucos, 1 a 3, **só nos momentos cruciais** em que ajudam a **explicar**. No resto, a pessoa falando. Não se limitar a texto: prefira `protecao`, `comparar`, `passos`,
  `barras`, `numero` a `lista`. Se nenhum modelo mostrar bem a ideia, crie uma cena nova em `Cenas.tsx`.
- Nunca duas peças ao mesmo tempo, exceto `zoom`. Destaque não cobre o rosto (ajuste `y`).
- Texto e números dos cards: **só o que foi falado**. Nada de preço, cobertura ou promessa inventada.
- Entrada e saída de motion/B-roll: regra da TAC §7 (entrar no corte; sair dentro da take, longe de corte).
- B-roll: só material enviado pelo cliente.

- **Transições:** onda amarela só na entrada e saída de motion e no final.
- **Entre falas, o corte tem que sumir** (pedido da cliente: "não parecer que foi cortado"): item `corte` em toda emenda que aparece na tela. Ele aproxima até o corte e solta depois.
  `{"t":"corte","de":<segundo do corte>,"ate":<de+0.6>,"forca":0.07}`; onde a posição da pessoa pula muito, ou a frase termina, some `"filme":1..4` e `"forca":0.10`
  (film burn do pack da TAC recolorido no amarelo da Sin, com som). 1 a 3 film burns por vídeo, nunca colados. Nunca o lilás da TAC.
- **Tela dividida** com foto real em cima e a pessoa embaixo: `{"t":"split","de","ate","foto":"x.jpg","fx","fy","alt":900,"corta":330,"credito","entra":true}` (sem `entra` já começa aberta).
  Destaque/pill durante o split: `y` ~1500/1470. **Fotos em tela cheia** com itens: `fotos` (`kicker`,`titulo`,`fotos:[{foto,fx,anda,at}]`,`itens[]`,`credito`). Arquivos em `public/fotos/`.
  Foto de lugar (hospital) = foto real, do site oficial ou com licença; anotar a fonte e avisar o editor. Nunca foto de outro prédio.
- **Caixa amarela nunca aparece vazia** e a sombra dos destaques não pisca entre dois seguidos (já no código). Pill citada em sequência fica até a próxima entrar.

## 6. Som
- Todo motion, destaque e pill tem efeito (automático). Voz limpa e em -15 LUFS na base.
- ⚠️ **Música nunca baixa** (reclamação do editor): tem que ser ouvida com clareza sob a voz, sem atrapalhar a fala. Normalize a trilha
  (`ffmpeg -i trilha -af loudnorm=I=-14:TP=-1.5 -ar 48000 public/sfx/musica.mp3`) e use `vol` 0,30 (uns 8 a 10 dB abaixo da voz);
  suba até 0,32 se ainda sumir. Começa cheia e cresce sozinha na assinatura. Confira o nível na mixagem final.
- **Estilo da trilha:** escolha pelo assunto do vídeo, sem perguntar, até o editor dizer outra coisa.
- **Música: buscar, nunca gerar** (gerar trilha no Magnific gasta a cota do editor): `python3 .claude/skills/estilo-sin/scripts/audio_search.py music "<clima>"` (busca do Magnific) ou música da internet com licença livre para uso comercial (anote a fonte). Se a busca der erro 401, avise o editor.

## 7. Final ⚠️
- CTA (`cta`) → onda amarela → **assinatura**: as 5 faixas entram pelos lados, formam o globo e o nome abre (100 quadros).

## 8. Checklist
- [ ] ⚠️ `auditar_cortes.py $P` = "nenhuma fala cortada" (fim de TODA fala inteiro, inclusive "-ção", "-s", "-dade"). Sem isso não entrega.
- [ ] Fala final lida inteira: sem retake, palavra cortada ou repetição. "?" nas perguntas. "Sin Seguros" certo.
- [ ] Destaques suficientes, sem cobrir o rosto. Motions explicam a fala e batem com a palavra.
- [ ] Quadros conferidos antes do render. Música do estilo pedido. Assinatura no final.
- [ ] `conferencia.md` ok. Nada de vídeo, áudio ou render no Git.

## Regras do feedback do Vídeo 1 (valem para todos)

- **Legenda de fala nunca some:** aparece em toda palavra falada, inclusive durante motions, ondas e no fim (aí ela só desce um pouco). Só sai a palavra que o destaque já mostra. O destaque deve ter a frase falada inteira do trecho, para não sobrar palavra solta; o `legendar.py` avisa os grupos que "piscam rápido".
- **Letra sempre branca com contorno e sombra**, igual ao CapCut: a caixinha amarela passa atrás e não muda a cor da letra.
- **Transição final só depois da última palavra:** a base ganha 0,5 s de respiro no `preparar_remotion.sh`; estender o último destaque até o novo `base_dur`.
- **Áudio:** sempre a skill `tratamento-voz` (o `preparar_remotion.sh` já roda) e, depois da legenda, `scripts/masterizar.sh <edit> <video>` (-14 LUFS, pico -1). Música `vol` 0,30.
- **Texto da legenda:** escrever `trabalho/textos.txt` (1 linha por clipe, conferido de ouvido) e rodar `scripts/alinhar_texto.py`, que dá o tempo exato de cada palavra.
- **Sem mini respiros:** nem no começo, nem antes de cada fala, nem entre frases. Rodar `respiros.py` e `varrer_respiros.py` (skill `tratamento-voz`): corta onde não aparece na imagem, senão deixa o vídeo e tira só o som. Se o começo tem uma entrada boa (ex.: saindo do elevador), manter a imagem e tirar só o respiro.
- **Letras de destaque menores (pedido da cliente):** cerca de 1/3 menores que na TAC. Já está no `Sobre.tsx` (`ESCALA` 0,68 e `TETO` 132 px); o `max` do roteiro continua igual. Não aumentar.
- **Logo na parede:** se a pessoa mostra a logo no fim, deixar ela mostrar limpa (sem destaque em cima) e só depois entrar a assinatura.
- **Nenhuma legenda pisca:** o `legendar.py` junta grupo de menos de 0,4 s com o vizinho ("ANTES DE APRESENTAR UM") e a legenda entra 0,1 s antes da voz.
- O fps do bruto é mantido (24 fica 24).
- Cuidado com a **voz do ponto** (alguém soprando a fala, uns 15 dB mais baixa): cortar pelo volume, não pela transcrição.
- **Fala nunca cortada:** o corte entra só depois do último som da palavra (o "-ção" tem ~0,1 s de silêncio antes do "ão"; não confundir com fim). Folga de ~0,05 s. Para ajustar cortes de um vídeo já montado: mudar `cortes.json`, renderizar o decupado e rodar `tratamento-voz/scripts/reposicionar.py $P <relatorio_antigo.json>`, que leva legenda, respiros e roteiro para os tempos novos.
- **"s" final longo e baixinho:** medir pela faixa de 4 a 11 kHz onde o "s" termina e cortar só depois. Pelo volume geral o corte entra cedo e come o "s" ("solicitações", "detalhes", "comerciais").
- **Destaque embaixo (`y` acima de 1500):** ele tem que sumir antes de a legenda seguinte entrar. Terminar ~0,15 s antes da próxima palavra e olhar o quadro da troca.
- **Projeto novo (sem `antes_revisao/`):** rodar decupar + `alinhar_texto.py` + `revisao_completa.sh <video> voz`. O modo `dec` é só para vídeo já montado.
- **Rebarba da caixa do destaque:** antes da hora a linha fica com opacidade 0 (`Sobre.tsx`); só o recorte deixava uma linha amarela fina à esquerda. A caixa e o texto abrem juntos, nunca caixa vazia.
- **Fim do vídeo contínuo:** a cauda leva o mesmo zoom do último take e, se o bruto acabar antes, o corte recua (`preparar_remotion.sh` já faz). Sem pulo e sem câmera lenta antes da assinatura.
- **Cena por cima da fala vai até o corte:** nunca deixar a pessoa aparecer por menos de ~0,8 s entre a cena (b-roll, motion) e o próximo take.
- **Sombra atrás do destaque:** entra e sai em ~0,5 s com curva macia, começa antes e acaba depois do texto, e é uma só entre destaques seguidos (`Edit.tsx`/`Sobre.tsx`). Vídeo antigo: copiar o `remotion/src` atual (menos o `roteiro.json`) antes de renderizar.
