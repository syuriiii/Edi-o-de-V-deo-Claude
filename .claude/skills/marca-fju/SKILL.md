---
name: marca-fju
description: Coloca a logo oficial da FJU (com a pomba) em marca d'água e a finalização oficial ("Juntos & Misturados", @oficialfju) no final de qualquer vídeo, no estilo que o usuário pedir (papel, branca, escura, vidro, dourada, neon, pixel ou uma cor). Olha o vídeo e escolhe o canto mais limpo, sem cobrir rosto; também acha e recorta só a logo da FJU de uma arte ou imagem. Use quando pedirem "coloca a logo da FJU", "marca d'água da FJU", "finalização da FJU", "vinheta da FJU no final", "recorta a logo da FJU" ou "coloca a marca no estilo X".
---

# Marca d'água e finalização da FJU

Serve para vídeo pronto, de qualquer estilo e formato (9:16, 4:5, 1:1, 16:9). Precisa de ffmpeg, numpy e OpenCV (`bash instalar.sh`).

`M=.claude/skills/marca-fju/scripts`

## Passo a passo
1. **Olhe antes.** `python3 $M/marca.py video.mp4 --provar prova.jpg` mostra os estilos no canto escolhido. Abra a prova.
2. **Escolha o estilo**: o que o usuário pediu; se não pediu, o que combina com o vídeo (tabela).
3. **Aplique**: `python3 $M/marca.py video.mp4 saida.mp4 --estilo papel`
4. **Confira** uma folha de quadros do vídeo inteiro. Use `--esconder 26-29.5,45-46` nos trechos em que:
   - a logo da FJU já aparece na cena (faixa, arte, camisa): nunca duas ao mesmo tempo;
   - a marca cobre texto, relógio de celular ou rosto, ou passa um objeto claro atrás dela.
5. Rode a skill `revisao-final` e entregue. Trabalhe fora do repositório.

| Estilo | Quando |
|---|---|
| `branca` | fala, reunião, evento (padrão do `auto`) |
| `escura` | fundo claro no canto (o `auto` troca sozinho) |
| `papel` | diorama, colagem, Vox, papel rasgado |
| `vidro` | bem discreta, vídeo sério |
| `dourada` | cinema, noite, solenidade |
| `neon` | festa, luau, noite jovem |
| `pixel` | Retro FJU, videogame |
| `cor:#RRGGBB` | cor da arte do evento |

Estilo novo: acrescente um `elif` em `vestir()`. Muda só material e cor; **a forma da logo é sempre a oficial**.

## Opções
- `--lugar auto|cima-esq|cima|cima-dir|meio-esq|meio-dir|baixo-esq|baixo|baixo-dir`; `--tamanho 0.2` (largura da logo ÷ largura do vídeo).
- `--passagem abre` (padrão: a forma branca da vinheta abre em cima da última cena), `papel` (folha rasgada), `luz` (clarão), `corte`.
- `--fim nenhum` só põe a marca; `--sem-marca` só põe a finalização; `--cortar 69.3` escolhe onde o vídeo termina.
- Vídeo que apaga no preto: a finalização entra sozinha antes de escurecer.
- Música que continua por baixo da finalização: mande o vídeo com o áudio ~3,5 s mais longo que a imagem.
- `--logo outra.png`: outra logo em PNG transparente.

## Recortar a logo de uma imagem
`python3 $M/recortar_logo.py arte.jpg logo.png` acha a logo, mede a cor e redesenha em alta com a forma oficial.
`--original` recorta os pixels da própria imagem. Nota abaixo de 0,60 = não achou com segurança (não tem logo, ou está em 3D/torta): olhe a imagem; não invente.

## Regras fixas
- Só **FJU com a pomba**, sem "NORTE SP" (o arquivo completo está em `assets/fju_norte_sp.png`, para quando pedirem).
- Nunca escrever "FJU" em fonte solta no lugar da logo.
- **A finalização é sempre a última coisa do vídeo**, com o som dela no volume do vídeo, sem grão, filtro ou marca por cima.
- `assets/finalizacao_fju.mp4` é a vinheta enviada pelo usuário (464x848), ampliada para 1080x1920 com Real-ESRGAN. Se ele mandar o original em alta, troque o arquivo.
