# Manual do estilo Univer Vídeo

Tirado dos arquivos do primeiro vídeo feito neste estilo (entrevistas numa igreja, 9:16, 2:42, dezembro de 2026).

**Situação: ainda sem aprovação final.** O editor pediu para salvar o estilo, mas não comentou o resultado do vídeo.
Quando ele ou o cliente comentar, atualize a seção "Aprovado e reprovado".

## 1. Aprovado e reprovado
**Pedidos do editor (valem como regra)**
- Títulos de destaque suaves, bonitos, animados e bem diagramados, na linha da referência: título condensado, barra e texto pequeno.
- Cuidado com contraste de fonte e peso. Texto nunca no rosto, nunca grande demais, nunca fora da área segura do Instagram.
- Citou uma série → aparece a arte ou cena dela, em tela dividida ou cheia. Falou do Univer → mostrar coisas do Univer.
- Remotion para animações e transições, na identidade do Univer; logo oficial; cartela no final. Zoom in/out liberado.
- Tirar takes errados e repetidos; ficar com as melhores falas; introdução e final certos.
- Duração: mirar uns 2:30, no máximo uns 3:00. Não é regra rígida.
- Legenda sem nenhum erro de digitação. Áudio e trilha de qualidade.

**Reprovado**
- 4 minutos: longo. A mesma pergunta repetida a cada entrevistado cansa; deixe uma vez só.

**Corrigido na revisão interna (não repetir)**
- Título com até 168 px sem limitar a largura: passava da margem. O limite é 830 px de largura.
- Painel fechando e outro abrindo logo depois: a barra do site cruzava o rosto. Agora um painel cobre o outro.
- Dois trechos seguidos da mesma pessoa com enquadramento quase igual: parece pulo. Varie o zoom.

**Em aberto no vídeo de origem**
- Ele foi entregue antes de a skill `revisao-final` ser regra. Rodada depois, ela deu 16 apontamentos, ainda não analisados um a um. Vários caem
  na abertura de painel; outros são possíveis fins de palavra cortados na troca de take. Não use os cortes dele como modelo sem conferir.

## 2. Marca
- Guia oficial: help.univervideo.com/guia-de-marca. Pegue a logo ali; ela não está nesta pasta.
- Escreva sempre "o Univer Vídeo". Slogan: "Conteúdo que faz bem." Não use "!" em texto da marca. A logo não tem acento.
- Nome de série: o título na tela segue o site; a legenda segue o que a pessoa falou. Se forem diferentes, avise o editor.
- Artes das séries e capas: do site oficial, com autorização do cliente. Não guardar no repositório, que é público.

| Uso | Cor |
|---|---|
| Fundo de vinheta, painel e cartela | `#00172b` |
| Degradê dos títulos | `#002845` → `#003154` → `#005FA4` |
| Barra, linha de apoio, brilho | `#4db5ff` |
| 1ª linha do texto pequeno | `#B5D2EF` |
| Botão do site | `#0063ab` |

## 3. Texto (quadro 1080×1920)
Fontes livres (OFL), em `fontes/`: Bebas Neue, Prompt Medium e Prompt SemiBold.

| Elemento | Fonte e tamanho | Posição |
|---|---|---|
| Título | Bebas Neue até 168 px, reduz para caber em 830 px | faixa de 1050 a 1320 |
| Título comprido (daria menos de 112 px) | até 158 px, texto pequeno embaixo | mesma faixa |
| Texto pequeno | Prompt 35 px: 1ª linha Medium azul-gelo, 2ª SemiBold branca | à direita da barra |
| Linha de apoio | Bebas 50 px, azul-claro | embaixo do título |
| Legenda de fala | Prompt SemiBold 50 px, branca com sombra, centralizada | faixa de 1345 a 1525, margens de 125 px |
| Título da série no painel | Bebas até 112 px + Prompt 28 px | faixa de 582 a 752 |

- Barra vertical de 6 px, azul-claro, entre o título e o texto pequeno.
- Título: letra por letra, sobe e entra em foco (16 quadros por letra, 1,15 quadro entre letras). Barra no quadro 9, textos nos quadros 14 e 18.
- Saída em 11 quadros, subindo 26 px.
- Atrás do título entra um degradê azul de baixo para cima, até uns 60% da altura.
- Legenda: palavra por palavra no tempo da fala, até a última palavra. Quebra em pontuação ou perto de 27 letras.
  Se o título já diz a frase inteira, use `hide=True` nele e a legenda some naquele momento.

## 4. Cenas gráficas
- **Série** (`serie`): painel de cima com 850 px de altura e borda em arco, como o horizonte da logo. Arte grande ao fundo e 3 cenas de
  episódio (314×177) em película. A pessoa desce (`DY`, de 300 a 560 px) para o rosto ficar abaixo do painel. Entra 0,15 a 0,3 s antes do nome.
- **Fita** (`fita`): capas correndo no alto, com a logo. Use na primeira vez que se fala da plataforma.
- **Site** (`site`): painel com barra de busca digitando "univervideo.com". Com `OP['mesa']=True` e `rm/public/mesa.mp4` (8 s ou mais), mostra
  um vídeo do material; sem isso, a parede de capas.
- **Capas** (`posters`): parede de capas em perspectiva com título.
- **Vinheta** (72 quadros): parede de capas, logo abrindo do centro e slogan. Vem depois da introdução.
- **Cartela final** (150 quadros): logo, slogan, botão com o site e "Acesse e crie sua conta gratuita".
- **Transição** entre seções: três arcos (azul-claro, azul, azul-escuro) varrem de baixo para cima; o corte fica no quadro 13 de 38.

## 5. Ritmo e imagem
- Ordem: introdução → vinheta → entrevistas → encerramento da repórter → cartela.
- Zoom contínuo de 4,5% por trecho, alternando para dentro e para fora, mais 5,5% quando entra título.
- Enquadramento varia de 1,0 a 1,9 entre trechos do mesmo take.
- Pausa interna acima de 0,42 s vira uns 0,24 s. Entre seções há folga de 0,27 s antes e 0,30 s depois da fala, para a transição não cobrir voz.
- Cor: HDR do iPhone para SDR (hable, desat 0), sem LUT; nitidez leve 0,3. O `seg.sh` só serve para HLG. Sem desfoque de fundo.

## 6. Som
- Voz: isolada, realinhada ao original e nivelada fala por fala; depois equalização, de-esser e compressão leve (valores em `audio.py`).
- Música: -17,5 dB na fala e -8 dB fora dela, aplicados ao arquivo. No vídeo de origem ficou uns 8,5 dB abaixo da voz: audível, sem cobrir.
  O número depende da música; confira a medida que o `mix.py` mostra.
- Entrega em -14 LUFS, pico -1,5 dB. A música some nos últimos 0,8 s.
- Efeitos (vêm das skills `estilo-serenari` e `estilo-rb`): whoosh na transição (-15), subida nos títulos (-22), swoosh e brilho nos painéis
  (-18 e -24), pop na digitação (-30), brilho na vinheta e na cartela (-18).

## 7. Checklist
- [ ] Nenhuma fala repetida; mesma pergunta só uma vez; de 2:30 a 3:00.
- [ ] Cada resposta combina com a pergunta que ficou antes dela depois dos cortes.
- [ ] Legenda igual à fala, incluindo a primeira palavra de trecho aparado. Nomes próprios conferidos.
- [ ] `rosto.py` sem alerta, ou alerta olhado no quadro (ele usa retângulos aproximados e quadros a cada 0,5 s).
- [ ] Texto dentro de 125 px de cada lado, legível e com contraste.
- [ ] Nenhum destaque com menos de 0,9 s.
- [ ] `revisao-final` rodada.

## 8. Teste desta pasta
Os scripts foram rodados numa pasta limpa com o material do vídeo de origem: plano, legenda, destaques, base, som, detector de rosto e quadros de
prova saíram certos. O `render.sh` foi testado só num trecho de 4 s. O `alinha.py` rodou com um arquivo e o `conferir.py` com o vídeo inteiro.

## 9. O que não está nesta pasta
- **Repositório público:** ficaram fora vídeos, voz, música, transcrições, textos das falas, logo, capas e artes das séries.
- **Música do vídeo de origem:** foi gerada. A regra atual do repositório é buscar, nunca gerar.
- **Exemplos** (`exemplos/`): inventados, só mostram o formato.
- **Trailers:** YouTube e Instagram bloquearam o acesso. Foram usadas artes paradas com movimento; se o cliente mandar cenas, é preciso
  adaptar o componente `Serie`, que hoje só aceita imagem.
- **Detector de rosto:** baixe `face_detection_yunet_2023mar.onnx` do opencv_zoo e salve como `yunet.onnx` na pasta do projeto.
