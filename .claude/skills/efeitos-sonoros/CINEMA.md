# Som de cinema em camadas (`scripts/cinema.py`)

**Aprovado pelo usuário em 30/12/2026.** Para aplicar isto em um vídeo pronto sem marcar tudo à mão, use a skill `som-de-cinema`, que gera o `cinema.json` e chama o `cinema.py`.
No `cinema.json`: `"como_esta": true` numa música mantém o volume dela; `golpes_db` e `sons_db` baixam ou sobem todos de uma vez.

Use em trailer, manifesto, abertura, doc, motion e vídeo de imagens rápidas, ou quando pedirem "som nível profissional", "som de cinema".
Fala simples para a câmera continua no `som.py` (um efeito a cada 6 a 12 s). Manual de cliente ganha sempre.

## Por que existe (medido em 30/12/2026)
Referência: Reels da Lightyear Residency (52 s), com a voz separada do resto. Comparado com o que fazíamos:

| | Referência | `som.py` | `cinema.py` |
|---|---|---|---|
| Sons estéreo | largos | 182 de 237 da biblioteca são **mono** | 132 de 133 do kit são estéreo |
| Golpe | várias camadas no mesmo instante | um arquivo só | corpo + grave + brilho + cauda |
| Antes do golpe | o grave some ~0,3 s; fica 8 a 16 dB mais baixo | nada | vazio automático |
| Força do golpe contra a voz | grande 0 a +5 dB; na batida da música, -3 a -5 dB | -5 dB (-7,5 sobre fala) | +2 / -1,5 / -7 dB |
| Agudo dos efeitos (2 a 6 kHz) | escuro: pico 26 dB abaixo da voz | - | escurecido 8 dB (pico 21 abaixo no teste) |
| Lugar | sempre há um fundo entre os golpes | silêncio digital | `camas` |

**A lição:** o golpe parece grande por causa do que falta logo antes dele. Volume não resolve.

## Fluxo
```
C=.claude/skills/efeitos-sonoros/scripts/cinema.py
python3 $C kit                                  # 1x por conversa: 133 sons profissionais (~180 MB) em ~/.cache/sons-pro
python3 $C buscar "water impact"                # kit + índice de 7.488 sons (termo em inglês)
python3 $C baixar 1234 --id onda --funcao golpe # traz do índice
python3 $C montar P/cinema.json --saida P/final.mp4      # ~25 s para 1 min de vídeo; grava P/som/prova.md
```
1. **Olhe os quadros** (folha a 12 por segundo nas partes rápidas) e anote o quadro exato de clarão, corte e entrada de texto.
2. Marque **uma** maior virada, depois os outros golpes grandes (no máximo 1 a cada 8 s), os médios e os detalhes.
3. Escreva o `cinema.json` (modelo: `pro/exemplo.json`), cada som com seu `porque`.
4. `montar` e resolva todo ⚠ da prova. Depois, `revisao-final`.

## `cinema.json`
- `video`, `voz` (só a voz, wav; sem ela usa o áudio do vídeo).
- `musica`: `[{arq, de, ini, fim, db:-11, entra, sai}]`. Pode ter dois trechos: a música **some** num e volta no golpe do outro.
- `camas`: `[{som, ini, fim, db:-20}]`: tom do lugar (sala, torcida, mar, drone). Troca de lugar = troca de cama.
- `golpes`: `{t, tam: grande|medio|pequeno, corpo, grave, brilho, subida, subida_dur, vazio, db, dur, porque}`. Camada pode ser lista. Só `corpo` é obrigatório.
- `sons`: `{t, som, db:-12, marca: ataque|pico|inicio, antes, dur, pan:-1..1, inverte_lados, sala, porque}` para detalhe, whoosh e foley. Aceita ids da `biblioteca/` antiga.
- `vazios`: `[{ini, fim, so:"grave", db}]`: silêncio de propósito fora dos golpes.

## Regras
- **Vazio + subida + golpe + cauda** é uma frase só. Golpe grande sem vazio não existe, salvo no 1º quadro ou no fim de uma rajada.
- `corpo` dá o tamanho, `grave` dá o peso, `brilho` dá a definição. Escolha o brilho pela **matéria da imagem** (metal, vidro, papel, digital, fogo).
- Rajada de imagens: um detalhe diferente por imagem, baixo e alternando os lados; o golpe só na última.
- Tela preta com texto: quase nada. Um ping com sala e o fundo. É a pausa que faz o próximo golpe.
- Som com nota (braam, ping, drone) tem de combinar com o tom da música: o `musica.py analisar` diz o tom; o nome do som traz a nota.
- Em trecho de conversa, golpe só na virada da frase, sem subida ou com subida curta.
- Troque `corpo` e `grave` de um golpe para o outro e de um vídeo para o outro.
- Isto é medido, não ouvido. Na entrega, diga ao usuário os 3 a 5 instantes para conferir de fone.

## Fonte e licença
Pacotes **Sonniss #GameAudioGDC** (2015 a 2026), de estúdios profissionais, baixados do archive.org. Licença lida em 30/12/2026: uso comercial, sem limite de projetos, sem crédito.
**Proibido** vender ou repassar os sons soltos e usar para treinar IA. Por isso **os sons nunca vão para o Git** nem são enviados avulsos: aqui ficam só a lista (`pro/kit.json`) e o índice.
