---
name: decupagem-profissional
description: Decupagem profissional de vídeo falado para TODOS os clientes (TAC, Studio RB, Serenari, Ingrid, Fênix) — escolher a melhor take, cortar sem comer palavra e sem silêncio, tirar retake/travada/gaguejo/voz de fundo, endireitar take torto, zoom e enquadramento proporcionais e pareados, sem pessoa ou bagunça no fundo, imagem nítida — com CONFERÊNCIA AUTOMÁTICA antes de entregar. Use sempre que for decupar, cortar, "tirar os erros", montar pelo roteiro, revisar decupagem ou quando o cliente reclamar de corte, zoom, take torto ou fundo.
---

# Decupagem profissional

Todo vídeo de cliente passa por aqui, antes do estilo do cliente (legenda, motions, música).
As regras abaixo vêm dos erros que a cliente já apontou: **cada uma é obrigatória**.
O `editar.py` (skill `fluxo-rapido`) usa estes scripts e roda a conferência sozinho depois do `decupar`.

`D=.claude/skills/decupagem-profissional/scripts` · projeto em `~/projetos/<nome>/` (nunca no repositório).

## Fluxo

1. **Preparar** (`editar.py preparar ...`): baixa, converte a cor, transcreve, monta `mapa.md`/`resumo.md`.
2. Se a cliente mandou roteiro/texto, salve em `trabalho/roteiro.txt` (a conferência compara a fala com ele).
   **Escolher as takes** pelo `resumo.md` + `references/manual_decupagem.md` (melhor take: completa → fluida →
   fiel → clara → concisa → mais recente).
3. **Olhar os takes antes de decidir** (1 imagem, barato):
   `python3 $D/medir_inclinacao.py takes <brutos dos takes candidatos> --folha ~/projetos/<n>/takes.jpg` → olhe a folha.
   Descarte já aqui o take com pessoa/bagunça no fundo ou muito torto (> 4,5°), se houver outro bom.
4. **Escrever `trabalho/cortes.json`** pelos IDs das frases (`{"frase": "F012"}`; `rot/zx/cx/cy` quando precisar). **Não calcule tempo
   de corte:** o `decupar` passa tudo pelo `consertar_cortes.py`, que refaz cada borda pela voz (palavra inteira, sem silêncio nem
   respiração). No clipe: `"manter_pausa": true` mantém uma pausa que deve ficar; `"fixo_ini"/"fixo_fim"` só para borda pedida pelo usuário.
5. **Decupar** (`editar.py decupar --projeto ...`): renderiza e roda **`conferir_decupagem.py`** →
   `conferencia_decupagem.md` + `folha_decupagem.jpg`.
6. **Resolver TODO alerta** (corrigir ou justificar por escrito) e **olhar a folha** (1 quadro por trecho).
   Repetir 4→6 até limpar. Só então seguir para o estilo do cliente.
7. **Depois do render final**: skill **`revisao-final`** (`revisar.py`), que bloqueia a entrega. Antigo: conferir o final de novo (`conferir_decupagem.py` aceita `--video`, mas os cards/B-roll
   do cliente cobrem trechos: o que importa é o que aparece) + transcrição do final lida inteira.

## Catálogo de erros (o que a cliente já reclamou → como evitar)

| # | Erro | Como pegar | Como resolver |
|---|---|---|---|
| 1 | **Fim de palavra cortado** ("empres", "habito", "ajud") | `conferir`: FIM DE PALAVRA CORTADO / S-chiado. O Whisper marca o fim cedo: **nunca confie só nele** | `ajustar_cortes.py` estende pelo áudio; se a palavra é fraca (vogal final baixa), +0,1 s e voz com compressor |
| 2 | **Início de palavra cortado** | INÍCIO CORTADO | recue o `ini` até a energia começar |
| 3 | **Silêncio / respiração longa** (> 0,4–0,5 s) | SILÊNCIO/RESPIRO LONGO (pelo áudio; o Whisper esconde pausas) | corte a pausa (`--gap` do ajustar_cortes) ou divida o clipe |
| 4 | **Travada / gaguejo** ("que que", palavra arrastada, ele trava e respira) | GAGUEJO, PALAVRA ARRASTADA, transcrição do decupado | corte na pausa em que ele "trava"; ou use outra take da frase |
| 5 | **Retake que vazou** (frase dita 2x, igual ou reformulada) | RETAKE REPETIDO (mesmas palavras) e RETAKE REFORMULADO? (frase parecida, mesma conclusão, em até 15 s) | fique só com a melhor (manual, seção 2) |
| 5b | **Começo falso** ("Hoje eu… hoje a gente vai") | COMEÇO FALSO? (fragmento de 1–4 palavras + recomeço igual). O Whisper às vezes engole o fragmento: ouça os inícios | corte o fragmento, comece no recomeço |
| 5c | **Fala errada** (número, nome, valor, palavra trocada; frase do roteiro que ficou de fora) | FORA DO ROTEIRO — só se houver `trabalho/roteiro.txt` (salve ali o texto que a cliente mandou). Sem roteiro: leia a transcrição final inteira | use a take em que ele fala certo; se nenhuma, avise a cliente (não invente com voz de IA sem pedir) |
| 6 | **Voz de fundo** (produção lendo o texto, alguém fora do microfone) | VOZ DE FUNDO?, FIM: SOM BAIXO DEPOIS DO CORTE | corte antes; nunca use frase que só existe na voz da produção |
| 7 | **Take torto** | `medir_inclinacao.py projeto` (trecho a trecho: aplicado × original — o mesmo take pode mudar de inclinação; TAC 8A take 7: −1,8° no começo, 0° no fim) e TORTO? na conferência, com imagem de prova | `rot` = ângulo medido no ORIGINAL, no clipe quando os trechos do take diferem; |ângulo| < 0,7° deixa; > 4,5° troque o take. Câmera na mão que entorta aos poucos: `curva` |
| 8 | **Correção errada de torto** (girou para o lado errado / pegou borda do braço) | TORTO? no resultado depois de aplicar `rot` | sempre confira a imagem `torto_trechoN.jpg`: esquerda = como está, direita = girado. Fica o lado com parede/porta paralela à grade |
| 9 | **Zoom para esconder bagunça/pessoa** (fica desproporcional, "parte de cima" enorme) | ZOOM EXAGERADO (zx > 1,15) | **troque o take**; se não houver, cubra o trecho com card/B-roll do cliente. Recorte leve (≤ 1,15) só para tirar borda |
| 10 | **Enquadramento despareado** (um take aberto colado num muito fechado) | ENQUADRAMENTO DESPAREADO (tamanho do rosto 1,45x+) | iguale com `zx` leve ou escolha takes de enquadramento parecido; punch-in de jump cut ≤ 1,10 |
| 11 | **Cabeça baixa / cortada** | CABEÇA BAIXA / CABEÇA CORTADA | `cy` (0 = topo): rosto no terço de cima, com folga acima da cabeça |
| 12 | **Pessoa ou bagunça no fundo** (gente sentada, árvore de Natal, bolsa, monitor de outra pessoa) | **folha de contato** — não dá para medir: OLHE | troque o take; se todos têm, cubra com card/B-roll; avise o cliente |
| 13 | **Imagem embaçada** ("embaçada como já informado", TAC 8A) | BORRADO? (nitidez < 45% do quadro convertido) — mas ela não vê a perda da conversão 4K→1080: compare com o bruto | **bruto 4K + take com rotação/zoom → converta esses takes em 4K** (`converter_hdr.py <brutos> --saida sdr4k --resolucao 2160x3840 --jobs 2`; 4 jobs em 4K estoura a memória) e aponte `frases.json` (`arquivo`) para eles: o renderizador gira/recorta no 4K e só reduz para 1080 no fim. Depois: menos zoom; o renderizador aplica nitidez acima de 1,04 |
| 14 | **Canto preto** (rotação com recorte deslocado) | CANTO PRETO | o renderizador limita o deslocamento; se aparecer, tire `cx/cy` extremos |
| 15 | **Imagem congelada / glitch** | IMAGEM CONGELADA | take acabou antes do corte: encurte o `fim` |
| 16 | **Motion/B-roll/tela dividida sobrando no take seguinte** | (estilo do cliente) | sai no corte, coberto pela transição; nada entra antes da fala que o chama |
| 17 | **Legenda em cima do rosto** (tela dividida) | quadro do final | suba o rosto no painel de baixo (`faceShift`) ou mude a legenda de lugar no trecho |
| 18 | **Texto de card/motion cortado** ("cortando a palavra inteiro": frase maior que a caixinha) | quadro do final no fim da animação | fonte que se ajusta ao comprimento (CheckRow da TAC já faz); texto longo → frase mais curta |
| 19 | **Som falha e fica fora da boca nos últimos ~3 s** (buraco de 60–90 ms do `loudnorm`) | FALHA NO SOM / sincronia | já corrigido em todos os renders; em render novo use `apad=pad_dur=1,loudnorm=…,asetpts=N/SR/TB,atrim=end=<dur>` |
| 20 | **Final seco** (sem ~1 s depois da última palavra; TAC não: vem a assinatura) | FINAL SECO | o `decupar` já põe; se o bruto acaba antes, avise o usuário |

### Regras fixas de enquadramento (todo cliente)
- Sempre reto e proporcional; rosto no terço de cima; mesmo "tamanho de plano" entre takes vizinhos.
- Zoom não esconde nada. Pessoa/bagunça → outro take → card/B-roll → avisar. Nunca zoom > 1,15 no take.
- Rotação corrige o take, não o fundo: rot = ângulo medido no **original**, conferido na imagem de prova.

### Regras fixas de corte (todo cliente)
- Corte conferido pelo **áudio**: palavra inteira (S, A, O, E finais), sem silêncio > 0,5 s, sem voz de fundo.
- Zero retake e zero travada no vídeo final (confira com a transcrição do decupado).
- Respiro curto entre frases (0,12–0,30 s); ~1 s de respiro no final do vídeo.

## Scripts

| script | para quê |
|---|---|
| `consertar_cortes.py` (automático no `decupar`) | refaz toda borda pela voz (`fala.py`) e tira silêncio/respiração |
| `liberar_decupagem.py <proj> [--modelo]` | trava: sem alerta aberto e com a folha olhada |
| `ajustar_cortes.py <proj> [cortes_mao.json]` | (antigo) cortes à mão ajustados pelo volume |
| `medir_inclinacao.py takes|projeto|curva` | inclinação dos takes (folha), auditoria aplicado × original, curva para câmera na mão |
| `conferir_decupagem.py <proj> [--video] [--sil 0.5] [--roteiro f] [--so-fala]` | conferência automática (áudio + fala + imagem + folha); `--so-fala` = só fala/áudio, em segundos |
| `renderizar.py` | render do decupado: `rot` (número ou curva `[[t,graus],...]`), `zx/cx/cy` por take (config) ou por clipe |
| `transcrever.py`, `preparar_decupagem.py`, `baixar_drive.py` | preparação (o `editar.py preparar` chama) |

Formato de `cortes.json` (o renderizador aceita os dois tipos de clipe, na ordem do vídeo final):
```json
{"config": {"formato": "vertical", "rot": {"3": -2.1}, "zx": {"15": 1.1}, "cx": {"15": 0.7}, "cy": {"15": 0.35}},
 "clipes": [
  {"frase": "F012", "texto": "Hoje eu vou", "de": 3, "pular": [[5, 6]], "nota": "R2 sem o 'então'"},
  {"arq": 3, "ini": 3.64, "fim": 9.61, "exato": true, "rot": [[3.6, -2.0], [9.6, -3.5]]}
 ]}
```
`texto` = primeiras palavras da frase (trava contra ID trocado). `de/ate/pular` = índices de palavras.
`rot/zx/cx/cy` no `config` valem para o take inteiro; no clipe, só para ele. Opções: `renderizar.py --help`.

`renderizar.py` grava em `decupado_relatorio.json` o `zx/cx/cy/rot` de cada trecho (a conferência usa).
Dependências: ffmpeg, numpy, pillow, faster-whisper, opencv-python-headless < 5 (`instalar.sh` instala).

## Quando a cliente reclamar de algo novo
Acrescente a linha no catálogo acima (erro → como pegar → como resolver) e, se der para medir, a checagem no
`conferir_decupagem.py`. Commit + push. A próxima conversa já sai sabendo.
