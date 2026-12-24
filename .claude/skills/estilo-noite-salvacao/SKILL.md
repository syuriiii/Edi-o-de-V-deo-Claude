---
name: estilo-noite-salvacao
description: Motion das artes de frase da Universal "Quarta-feira Noite da Salvação" (navy + creme + dourado, feixe de luz no canto superior direito). Pega a arte pronta (PNG), recorta cada letra da própria arte e conta a frase como mini-história cinematográfica discreta, terminando na arte exata. Use quando mandarem outra arte dessa série ou pedirem "motion da Noite da Salvação", "anima essa frase".
---

# Motion Noite da Salvação

Direção pedida pelo cliente: **sério, discreto, chique, suave**. Nada de colagem, papel, retícula, retrô, quique ou letra girando.
Formato final: **1080x1440**. A 1ª versão ainda espera aprovação dele.

1. Projeto fora do Git: `~/projetos/<nome>/{letras,cine,audio,trabalho}`, com `arte.png` (a arte) e `marca.png` (marca d'água em alta, peça a ele).
   Copie os scripts para `trabalho/` e rode de lá.
2. `letras.py`: recorta cada letra (contorno e cor da arte, sem trocar fonte), junta acento e pingo, limpa o fundo. As faixas de linha
   (`linha()`, valores em px da arte) mudam a cada arte. Olhe `cmp.jpg`: original e remontada têm que ser iguais.
3. Cenas em `cine/`: 1 imagem 9:16 por trecho da frase, no Magnific, com `Cinematic minimal elegant ... deep midnight navy ... one soft warm
   golden beam from the upper right ... upper 60 percent empty`. Pessoa só de costas, símbolos gerais. Movimento: Kling 2.5, 5 s, câmera parada
   (325 créditos cada). Confira todos os quadros: a IA inventou fumaça na cabeça da pessoa; ali ficou a foto com câmera lenta.
4. `motion.py`: cenas, layout (`S1..S4c`) e tempos. `python3 motion.py folha f.jpg 0,1,2 4` para conferir, `render` para o vídeo mudo.
   Letra a letra: foco suave + subida de 26 px, escala sempre uniforme. `cor()` puxa verde e laranja para o dourado da arte.
   Final: a arte completa remontada e parada por 3 s ou mais; marca d'água pequena nas cenas, que cresce até a assinatura.
5. `audio.sh`: trilha pronta (usada: "Romantic Inspiration", FreePD, CC0) com a virada caindo no começo do final, efeitos graves e baixos, -14 LUFS.
6. `revisao-final`: sem narração, os avisos de "silêncio" são esperados.

## Quando vier só a frase ou o versículo (sem arte pronta)

Exemplo completo: `exemplos/mateus-16/` (`prep.py` recorta as peças, `motion.py` anima, `audio.sh` mixa, `seg.py` desenha a margem na folha).
Os caminhos são os do projeto `~/projetos/mateus-16/{img,fontes,trabalho,audio}`; ajuste ao projeto novo.

- **Texto idêntico ao enviado**, palavra e pontuação. Confira juntando os textos das cenas e os da arte final.
- **Fontes** (Google Fonts, as mais próximas da arte): Montserrat 390 (linhas finas, creme), Playfair Display 480 (palavra grande, creme),
  Playfair Display Italic 480 (destaque dourado). Entreletra -0,03 nas serifadas e linhas bem coladas.
- **Camadas**: fundo limpo da arte 1 → feixe de luz → névoa → letras → objeto principal → pessoa/primeiro plano desfocado → poeira.
  A palavra grande nasce de trás do objeto. Cada peça é gerada isolada em fundo preto (ou cinza, se for escura) e recortada.
- Objeto passa de uma cena para a outra (o mundo sobe, fica atrás da mão e pousa na balança): é isso que faz virar história.
- **Margem de segurança do Instagram** (em 1080x1440): texto e marca entre x 80–1000 e y 110–1330. Fora disso só imagem.
  Marca nas cenas em y 1284 (250 px), no final em y 1236 (440 px).
- Entrega: `RS=2` renderiza 2160x2880 (master) e dele sai o 1080x1440; mande também a arte final parada em PNG.

## Arte pronta com cenário (ex.: mar e horizonte): `exemplos/valor-eterno/`

Estilo em camadas aprovado pelo usuário ("amei esse estilo"). Pedido dele: **variar os elementos, não repetir o homem de costas**.

- `prep.py`: a arte é ampliada 4x no Magnific (`images_upscale`, `ultra-sublime`, grain 0), as letras são recortadas dela (fonte 100% igual)
  e o cenário fica limpo, sem texto nem marca.
- `motion.py`: o cenário da arte é o palco do vídeo todo. Mar vivo (ondulação + avanço contínuo), reflexo dos objetos na água, objetos que
  afundam/emergem na linha d'água, areia da ampulheta desenhada quadro a quadro, pó que vira anel, câmera que atravessa o anel, palavra que nasce
  atrás do horizonte. A luz da arte começa apagada e só acende na virada; o final é a arte dele.
- A marca sobe para y 1284 (margem do Instagram), mesmo quando na arte está mais embaixo; avise o usuário.
- Linhas coladas: confira se o pingo do "i" não encosta no "c" de cima (vira "ç").

## Com fotos da reunião: `exemplos/fotos/`

- Fotos no tom da série (navy nas sombras, luz quente), **pele sempre natural**; recorte com `images_remove_background` (3 créditos) só para
  a frase passar entre a parede e a pessoa. Nada de mexer em rosto, corpo ou expressão.
- Falta espaço em cima? A parede some no navy e vira área de texto; não precisa gerar fundo.
- Troca de cena: a foto sai no escuro antes de a outra entrar (nunca dois rostos sobrepostos).
- Não colocar frase de reprovação ("não é de Deus") em cima de membro da igreja; ela fica com quem está pregando.
- **Recorte com cara de recorte foi reprovado** ("tava mal recortada"). Use `prep2.py`: a foto inteira, com a **parede real** dela em penumbra;
  a máscara recua 2 px e a luz da parede é descontada na borda (sem contorno claro nem escuro). Confira as bordas ampliadas antes do render.
