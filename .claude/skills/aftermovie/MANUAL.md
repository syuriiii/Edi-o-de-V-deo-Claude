# Manual do aftermovie

Feito a partir do aftermovie **Lips Day 2ª Edição** (Dra. Ingrid Villarraso, 81 s, 76 takes, "Royal Flush"),
que passou por 10 versões até a aprovação. Tudo o que deu errado lá virou regra automática no `aftermovie.py`.
As regras fixas de cada cliente (CLAUDE.md e a skill `estilo-<cliente>`) continuam valendo e vêm **antes** destas.

## 1. Quando usar
- Evento, inauguração, workshop, "dia de atendimento", bastidores com muitos takes curtos + uma música: **use esta skill**.
- Vídeo falado com decupagem (cara a cara, retakes): `fluxo-rapido` + skill do cliente, não esta.
- Fala do cliente dentro do aftermovie é normal (abertura dos dias, fechamento): esta skill cuida disso.

## 2. Fluxo (o que cada etapa grava e o que ler)
| etapa | faz | ler |
|---|---|---|
| `musica` | BPM, batidas fortes (grave E ataque), impactos (entrada de seção), pausas, emenda | `trabalho/batidas.txt` |
| `catalogo [--fala]` | data/dia, duração, HDR, trocas de cena internas, folhas com o segundo | `catalogo.md`, `catalogo/pagNN.jpg` |
| `falas --arqs` | voz limpa (DeepFilterNet) + palavras com tempo (Whisper large-v3-turbo) | `falas/falas.txt` |
| `tudo` | rostos → takes → transições → logo → limites das falas → legendas → mix → final → QA → entrega | `qa/qa.md`, `trabalho/limites.txt` |
| `quadros --em ... [--cortes]` | folha de quadros do final (±2 quadros com `--cortes`) | `qa/quadros.png` |
Etapas avulsas (`render 12 13`, `mix`, `compor`, `qa --transcrever`) para ajustes rápidos. O render tem cache por
conteúdo: mudou um take, só ele é refeito (o índice pode mudar à vontade).

## 3. Direção: inteligência de take
**Estrutura que funcionou** (ajuste à música; use os `*` impactos e as pausas do `batidas.txt`):
1. Abertura: logo animada pousando na 1ª batida forte (F01) sobre planos de decoração; sai na batida seguinte.
2. Fala de abertura (início do dia 1) logo depois da logo. B-roll por cima nas batidas fortes é permitido.
3. Montagem do dia 1 crescendo até o **drop** (maior impacto): no drop, o momento mais forte (beijo, abraço, choro,
   resultado). Antes do drop, um take de surpresa/emoção.
4. Ponte falada ("amanhã tem mais") alternando com B-roll nas batidas.
5. **Pausa da música**: um único take emocional longo (sem corte seco no silêncio).
6. Fala do dia 2: **entrada visual exatamente no impacto** de volta da música (`"em": "F48"` e o take começa nele).
7. Montagem do dia 2 (pacientes!), fechamento falado no último impacto, cartela com logo + "2ª Edição" e ~1 s de respiro.

**Escolha dos takes**
- Primeiro a lista da cliente: cada link/arquivo pedido tem de aparecer (confira no fim, item por item).
- **Pacientes em todos os dias**: conte quantas pacientes aparecem por dia no catálogo; o dia 2 da Lips Day ficou
  sem pacientes e a cliente reclamou. Decoração/champanhe só como respiro.
- Melhor momento do clipe: olhe a folha; prefira gesto/reação/resultado, não o começo do clipe.
- Alterne plano aberto e detalhe; não ponha o mesmo clipe em takes vizinhos (parece pulo); não repita o mesmo trecho.
- Take mínimo ~0,3 s (9 quadros). Em 90 BPM, meia batida (0,33 s) funciona em sequência rápida antes do drop.
- Clipes já editados (Storymaker, Com edição, CapCut) têm **troca de cena interna** e às vezes **legenda queimada**:
  o catálogo lista as trocas (o render avisa se o take atravessa uma) e a folha mostra a legenda. Reenquadre com
  `cy`/`cymax` ou troque o take.

## 4. Regras técnicas (já automáticas, não desfaça)
- **Corte = batida forte**. Fim do take sempre por referência (`"F12"`, `"F12+0.333"`, `"B40"`, `"E1"`). A batida já vem
  no quadro mais próximo da média entre o ataque do grave e o ataque de banda larga (fica a ≤1 quadro de ambos).
- **Fala**: o vídeo pode cortar para B-roll na batida durante a fala (é aftermovie), mas o **áudio nunca come palavra**:
  `limites` acha o começo/fim reais (grave E agudo, contra o ruído de fundo do clipe). Configure `ini`/`fim` pelo
  `falas.txt` e confira `trabalho/limites.txt`: ⚠️ = olhar.
- **Rosto centralizado** nas falas: rastreamento quadro a quadro (segue o rosto mais alto e contínuo; ignora reflexo,
  mãos e gente ao fundo). Zoom de fala ≤ 2,1. `"seguir_rosto": false` no take para enquadrar à mão (`cx`, `cy`).
- **Cor**: HLG/PQ → Rec.709 (hable, desat=0) dentro do render, sem LUT (conversão padrão).
- **Movimento**: zoom suave alternado (entra/sai) nos B-rolls; fala quase parada (push de 3%).
- **Transições** (overlays Vintage Film Leader da Ingrid, IDs 18/05/08/06): o ápice de brilho é calibrado
  automaticamente para cair no quadro do corte. Flash branco: ápice na batida. Use poucas (4–6): drop, entrada de
  fala, fechamento, cartela. Nada aleatório.
- **Música** é a protagonista: nível -17 dBFS RMS no trecho cheio, emenda na batida com crossfade de 12 ms
  (escondida por um corte em `E1`), ducking -9 dB só nas falas, volta 300 ms depois da última sílaba,
  final em -14 LUFS / ≤ -0,5 dBTP, fade de 1,2 s.
- Legenda nas falas: Montserrat Bold 44, branca, sombra, até 3 palavras/20 caracteres, último bloco fica até o fim da fala.

## 5. Erros que já cometemos (e o que impede de novo)
| erro na Lips Day | proteção |
|---|---|
| Fim da fala cortado no meio do "s" de "mais" (Whisper errou o fim em 0,1 s) | `limites`: grave + agudo; QA transcreve o final e confere a última palavra |
| Música voltando em cima da última sílaba ("parece que comeu a palavra") | ducking volta 300 ms depois do fim real |
| "acabou" sumiu: li a pausa entre palavras como parte da palavra | `falas.txt` por frase + `limites` + transcrição no QA |
| Rosto cortado no zoom 2,45 (ela andava) | rastreamento de rosto; zoom de fala ≤ 2,1; QA mede o rosto |
| Legenda queimada do Storymaker aparecendo junto com a nossa | olhar folha; `cymax`; trocar take |
| Dia 2 sem pacientes | contar pacientes por dia no catálogo (§3) |
| Takes renderizados com EDL velho (índice mudou) | cache por conteúdo; concat sempre do EDL atual |
| Overlay de transição 1–2 quadros fora da batida | calibração automática do ápice |
| Batida forte perdida no meio de 82 cortes | QA lista cada F sem troca de take (❌ com a referência a usar) |
| Corte na batida "do ouvido", 20–40 ms fora | batida refinada no quadro; QA mede no áudio do arquivo final |
| Detector de corte enganado pelo flash | QA mede cortes por estrutura (correlação), e no `base.mp4` sem overlays |

## 6. aftermovie.json (referência)
```json
{
 "duracao": 81.0, "lufs": -14, "fade_final": 1.2, "brutos": "brutos",
 "musica": {"arquivo": "audio/musica.mp3", "inicio": 0, "emendas": [[68.059, 97.386]], "nivel_db": -17, "duck_db": -9},
 "falas": [{"arq": "IMG_6754", "ini": 0.62, "fim": 8.30, "em": 9.5},
           {"arq": "copy_39223BD3", "ini": 0.0, "fim": 3.2, "em": "F48"}],
 "takes": [["F01", "IMG_6818", 0.5],
           [11.413, "IMG_6754", "fala", {"z": 1.75}],
           ["F49", "copy_39223BD3", "fala", {"z": 1.6, "cymax": 0.365}],
           [81.0, "copy_129691B4", 11.3, {"cartela": true}]],
 "transicoes": {"em": ["F10", "F24", "F48", "F53"], "ids": "18,05,08,06", "som_db": -12},
 "flashes": ["F01", "F54"],
 "logos": [{"png": "ref/logo.png", "ini": 0, "fim": "F03", "batida": "F01", "texto": "2ª Edição"},
           {"png": "ref/logo.png", "ini": "F54", "fim": 81.0, "batida": "F54+0.45", "texto": "2ª Edição", "saida": false}],
 "legendas": {"tamanho": 44, "y": 1584, "grafia": {"lips day": "Lips Day"}}
}
```
- take = `[fim, arquivo (parte única do nome), src (segundo no clipe) ou "fala", {opções}]`; o início é o fim do anterior.
- opções: `z` (zoom), `cx`/`cy` (centro 0–1), `cymax` (limite p/ esconder legenda queimada embaixo), `cartela`
  (desfoque p/ fundo da logo), `seguir_rosto` (false = manual).
- `falas.em` = onde a fala entra no vídeo; `texto` (opcional) corrige a escrita da legenda com o mesmo nº de palavras.
- `legendas: null` desliga. `logos[].png` = PNG transparente (PDF: `pdftoppm -png -r 300 -singlefile logo.pdf ref/logo`
  e tire o fundo branco).

## 7. Entrega e relatório
- Só entregue com `qa.md` sem ❌ (ou com a explicação de cada item). Mostre à cliente/usuário: batidas fortes com
  troca a ≤1 quadro (n/n, erro médio/máx), ápices, volume, falas inteiras (transcrição), rosto centralizado.
- Declare a limitação: a conferência é medida (áudio, quadros, transcrição); não é assistir/ouvir. Peça um play.
- Decisões a contar: música protagonista com ducking, legendas nas falas, o que foi reenquadrado/trocado e por quê.
