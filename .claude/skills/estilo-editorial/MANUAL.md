# MANUAL: estilo editorial (serif stack)

As medidas vieram de engenharia reversa do vídeo de referência (detalhes, provas e IoU das fontes em
`exemplos/STYLE_referencia.md`). Edição aprovada como modelo: `exemplos/Subida.tsx` ("A Subida").

## 1. Tipografia (não trocar)
| uso | fonte | detalhe |
|---|---|---|
| destaque (hero) | **Playfair Display Italic 800** | tracking −0.075em; largura 36–65% da tela conforme nº de letras; máx. 420px; blur-in + escala 1.05→1; brilho (sweep) depois de pousar |
| frase pequena da pilha | **Radio Canada Big 500**, 62px | tracking −0.01em; palavra a palavra, 2 quadros antes de ser falada |
| legenda corrida | Radio Canada Big 600, 50px | centralizada; um bloco substitui o outro (sem karaokê rolando) |
| pergunta/tema (heavy) | **Schibsted Grotesk 900** | CAIXA ALTA, tracking −0.07em, espaço extra entre palavras ("POR QUÊ?") |
| lista (bloco de notas) | Vollkorn Italic 500 | finale: 1ª palavra em Kalam + resto em Archivo Black |

**Pilha**: linha pequena encostada no topo das minúsculas do destaque, recuada ~10% à direita da tinta. A linha de baixo
termina ~12% antes do fim do destaque e desvia de ascendentes, pingos e acentos. No máximo 2 linhas pequenas antes do
destaque, com ~20 caracteres cada. O `planejar.py` já quebra assim.

## 2. Texto × rosto (regra do cliente ⚠️)
- Na fala, o texto fica **logo abaixo do queixo**, calculado pelo rastreio do rosto + zoom durante **todo** o tempo
  em que aparece. Topo do texto ≥ queixo + 2,5% da altura.
- **Nunca abaixo de 78% da altura** (área da legenda/botões do Reels/TikTok). Se não couber, essa regra vence.
- Nunca acima da metade da tela na fala, para não ir "na cara".
- Em cena sem rosto (papel, HUD, B-roll em janela) o texto vai a 54% da altura. Sobre a montanha (ilustração embaixo), a 33%.
- Tudo isso é automático com `"lugar":"auto"`. Force com `"fala"|"centro"|"alto"|"baixo"` só se precisar.

## 3. Catálogo de cenas (fundos) e quando usar
| cena (`plano.json`) | o que é | combina com |
|---|---|---|
| `fala` | o rosto com zoom (padrão) | gancho, fechamento, emoção, "eu/você" direto |
| `desfoque` | o rosto desfocado e escurecido por trás do texto | frase forte em que a pessoa importa, mas o texto tem que dominar |
| `papel` | papel branco com grade técnica | contraste, virada, pergunta, definição |
| `papel_arcos` | papel com arcos girando | tema, ideia grande, conclusão |
| `hud` | preto com moldura técnica (UNFOLD) | tensão, pergunta, base para B-roll em janela |
| `preto` | preto liso com halo | silêncio, peso, frase curta e dura |
| `lista` | bloco de notas com os itens | enumeração ("relacionamento, amizade, trabalho") |
| `montanha` / `montanha_topo` | ilustração: luz subindo a trilha / topo vazio pulsando | subida, objetivo, conquista / "não está no topo" |
| `luz` | raios de luz de cima e poeira subindo | Deus, fé, coração, entrega |
| B-roll `janela` | clipe ou foto em janela arredondada sobre HUD | lugar, cena, pessoas (o "mostrar") |
| B-roll `split` | clipe em cima e rosto embaixo, legenda em pílula na emenda | ação enquanto a pessoa explica |
| B-roll `tela_cheia` | clipe ou foto na tela toda | momento de impacto, paisagem |

`flashes` (no máx. 2 por vídeo): branco rápido na entrada de uma cena clara depois da fala. `cta`: botão no fim (y 76%).

## 4. Variedade: inteligência, não fórmula ⚠️
O cliente reprovou "sempre preto primeiro, depois o motion branco". Regras:
1. A **escolha da cena vem do conteúdo** (tabela §3), não de uma posição fixa.
2. Nunca o mesmo fundo fora da fala duas vezes seguidas. Nenhum par se repete como padrão (ex.: `hud → papel` duas vezes).
3. Alternar claro e escuro **quando fizer sentido**, não sempre. Duas cenas escuras diferentes seguidas podem.
4. Depois de uma cena fora do rosto, voltar à fala é o mais provável (respiro). O rosto fica na tela ≥ 60% do tempo.
5. O primeiro bloco (gancho) e o último (CTA) ficam no rosto.
6. Nem todo bloco vira pilha: destaque fraco logo depois de outro destaque vira legenda (~40–50% dos blocos são legenda).
7. O `planejar.py --conferir` acusa repetição e fórmula. Ao revisar, troque pela 2ª melhor cena da tabela.

## 5. Zoom (gramática)
- Base 1.18 com empurrão lento (2% a cada 10 s), sempre com o rosto travado no ponto certo, sem mostrar borda.
- **Punch-in seco** (2 quadros) de 1.30–1.40 no destaque em fala, começando ~0,9 s antes da palavra.
- **Abertura** 1.08 (zoom out suave) em legenda e respiro. Push lento (1.40 em ~2 s) em frase emocional longa.
- Não repetir a mesma escala em seguida. O planejador sorteia entre 1.30, 1.34 e 1.38.

## 6. B-roll: sempre 100% ligado à fala
- Concreto → mostrar **exatamente** a coisa: "topo dessas subidas" = pessoa sozinha no cume; "dando o seu melhor" = treino
  ou estudo com esforço; "encontro jovem" = jovens do próprio evento (foto do cliente).
- Abstrato → motion próprio (`luz`, `montanha`) ou rosto. Nada de imagem genérica "bonita" que não diz nada.
- Fonte: cliente primeiro, depois banco grátis (Mixkit, via `broll_buscar.py`, termo de 1 palavra em inglês). Escolha **vendo
  a folha de miniaturas**, nunca às cegas.
- Cor: `broll_preparar.sh` iguala ao rosto (grade_match, 0.6). Se a cor ficar estranha (céu rosa), use força 0.4.
- Enquadramento: `foco` (focus_point.py) põe o assunto no centro da janela. Pessoa no terço esquerdo → `foco.x ≈ 0.33`.
- Foto: aceita direto (.jpg/.png): o Remotion aplica Ken Burns (zoom 1.04→1.14 + deriva lateral leve).
- Contexto: evangélico → sem iconografia católica, de outras religiões ou de corpo exposto.

- **Motion branco com vídeo no meio** (aprovado no vídeo da Ceia Solidária): cena `papel`/`papel_arcos` + B-roll `janela`
  no mesmo intervalo. O texto por cima fica branco (está sobre o vídeo). Prefira **vídeo** do cliente aqui, não foto.
- **Split**: confira num quadro se o rosto da pessoa embaixo está inteiro e natural (olhos ~42% da metade de baixo).
- **Fala que só anuncia imagens** ("vocês vão ver uns flashes do evento"): corte a frase na decupagem e feche com a
  despedida no rosto ("Deus abençoe"): o B-roll já mostrou o evento.

- **Corte seco entre cenas (regra do cliente ⚠️)**: cena/B-roll entra e sai em corte seco, sem fade. Nunca pode
  aparecer "1 quadro" do rosto entre duas cenas fora da fala, nem a cena sair antes de a frase acabar. A troca é
  no começo da palavra que abre o bloco seguinte. Padrão no renderizador (`corte.seco`); `"cortes_secos": false` no
  plano volta o fade antigo. Confira com 3 quadros (−1, 0, +1) em cada troca antes do render.

## 7. Cor e som
- Base: conversão padrão (HDR → SDR) da `conversao-hdr`. Vinheta leve e gradiente embaixo para o texto branco ler (já no Speaker).
- Sem música por padrão (o cliente pediu "foca na edição"). Se pedirem: trilha de **aftermovie inspiracional/cinematográfica**
  no fundo. **Prefira a trilha que o cliente mandar** (a da Mixkit, "Drawing the Sky", foi reprovada). Nível aprovado:
  música ~9–10 dB abaixo da voz em LUFS (voz −17,6 → música −27), ducking leve (sidechaincompress threshold 0.05,
  ratio 2), cheia no 1º quadro, fade de ~2 s no fim, depois loudnorm −14 LUFS. Troca de música = só refazer a mixagem
  (vídeo com `-c:v copy`), sem renderizar de novo. Confira que `conferir` continua com fala × legenda 100%.
- Voz: use a voz limpa do `decupar` (`audio/voz_df.wav`) no `base.mp4`. Render final: `--crf=14 --x264-preset=slow --audio-bitrate=256k`.
- SFX opcional e discreto: whoosh na entrada de cena fora do rosto, nunca em todo corte.

## 8. Checklist antes de entregar
- [ ] `planejar.py --conferir`: tudo certo ✅ (toda palavra na tela, sem sobreposição, sem fórmula, arquivos ok).
- [ ] Quadro de cada cena olhado: texto abaixo do queixo e acima de 78%, sem tocar o rosto.
- [ ] Destaques são as palavras-chave da ideia, com grafia certa ("?" em pergunta, nomes com maiúscula).
- [ ] Cada B-roll mostra o que está sendo dito naquele segundo, com cor igual ao rosto.
- [ ] `editar.py conferir`: sincronia, volume e fala × legenda ok.
- [ ] Resumo para o cliente: cenas usadas, fonte de cada B-roll e o que ficou duvidoso.
