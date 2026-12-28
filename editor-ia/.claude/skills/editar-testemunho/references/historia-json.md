# historia.json: formato completo

```json
{
 "nome": "joao-testemunho",
 "formato": "16:9",                       // "16:9" | "9:16" | "auto" (segue a câmera mestre)
 "cameras": {"frente": 0, "centro": {"1": [0.45, 0.42]}},   // centro = ponto do rosto (0–1) por câmera
 "sequencia": [                           // ORDEM FINAL da história
  {"s": "S012", "txt": "eu nasci em"},             // fala inteira; txt = 1as palavras (trava contra ID errado)
  {"s": "S014-S019", "txt": "minha mãe"},          // intervalo de falas seguidas
  {"s": "S031", "de": 3, "ate": 12, "txt": "eu fui"},   // só as palavras 3..12 da fala
  {"s": "S040", "pular": [[2, 4]], "txt": "e aí"},      // tira as palavras 2..4 (repetição interna)
  {"t": [812.4, 818.9]},                           // trecho manual em segundos do áudio mestre
  {"s": "S057", "de": 18, "txt": "minha", "ato": "virada"},  // "ato" no item: divide uma fala no ponto exato da virada
  {"cartela": ["eu não aguentava", "mais sofrer"], "dur": 3.6},  // tela de frase datilografada na parede da galeria (sem voz)
  {"cartela": ["", "até que um dia..."], "traco": false},       // sem traço vermelho (frase de passagem); "tom": "trevas"|"luz" força o tom
 ],
 "atos": {"S012": "antes", "S030": "luta", "S052": "virada", "S055": "climax", "S060": "depois", "S070": "mensagem"},
 "fotos": [
  {"arq": "IMG-0099.jpg", "s": "S033", "palavra": "rua", "fase": "antes", "dur": 3.4, "rotulo": "a rua"},  // rótulo datilografado ao lado do quadro
  {"arq": "IMG-0113.jpg", "s": "S061", "palavra": "família", "fase": "depois", "rotulo": "a família"},
  {"video": "9680.mp4", "s": "S011", "palavra": "depressivo", "dur": 2.6, "ss": 2.0, "fase": "antes"}  // B-roll curto (pasta_broll)
 ],
 "destaques": [{"s": "S055", "de": 2, "ate": 6, "linhas": ["a minha vida", "mudou"]}],
 "titulos": [{"s": "S012", "texto": "João da Silva", "tipo": "nome"}, {"s": "S020", "palavra": "2019", "texto": "2019"}],
 "correcoes": {"jesus": "Jesus", "deus": "Deus"},
 "musicas": ["~/projetos/joao/trilha_tensao.mp3", {"arq": "~/projetos/joao/trilha_transformacao.mp3", "ato": "virada", "loop": false}],
 // ou por fase, com troca suave (4 s) em cada ato: [{"arq": "suave.mp3", "ato": "antes"}, {"arq": "trevas.mp3", "ato": "luta"},
 //                                                {"arq": "esperanca.mp3", "ato": "virada", "inicio": 0}]
 "pasta_fotos": "~/projetos/joao/fotos",
 "pasta_broll": "~/projetos/joao/broll",
 "transicoes": {"pasta": "~/projetos/joao/transicoes", "abertura": [13], "trevas": [7, 2, 18], "virada": [11], "luz": [19, 8]},
   // nº = "Transição -N.mp4" da pasta do cliente (ou nome do arquivo); entram na entrada/saída de cada tela de frase
 "galeria": {"trevas": ["~/projetos/joao/fundos/galeria_escura1.png"], "luz": ["~/projetos/joao/fundos/galeria_clara1.png"]},
 "legenda": true,
 "trilha_db": -3,
 "trilha_atos": {"climax": -5, "depois": -3},   // ajuste fino por ato, somado ao trilha_db    // música mais baixa (−) ou mais alta (+) em todos os atos; ajuste rápido: montar --so-audio
 "exposicao": 1.0,   // gravação escura demais: sobe os meios-tons só nas câmeras dele (0,5 leve … 1,5 forte); omitir = original
 // segunda pessoa (mãe, pai…): vídeo próprio, transcrita sozinha (mae_transcricao.json ao lado do vídeo)
 "fontes": {"mae": {"video": "~/projetos/joao/mae/mae.mp4", "centro": [0.5, 0.42]}}
}
```
Itens da outra pessoa na `sequencia` (índices de palavras da transcrição DELA; ela é decupada com o áudio dela):
`{"mae": [10, 47], "pular": [[14, 15]], "respiro_antes": 0.3}` · `{"mae": [356, 386], "comeca": 154.03, "conferido": true}`
- `comeca`: início exato (s) medido no áudio quando o Whisper errou o começo; `conferido`: a borda foi ouvida/transcrita
  sozinha (fala colada sem silêncio: corte no limite vogal→consoante). `respiro_antes`: respiro antes da 1ª fala dela.
- Título dela: `{"item": 3, "texto": "Vânia", "tipo": "nome"}`, `{"item": 3, "texto": "mãe do Fernando", "atraso": 1.4}`.
- Câmera única: alterna aberto/fechado a cada corte, com push lento. Voz igualada à dele automaticamente.
- Toda foto vira quadro na **galeria** (regras/03): `fase` antes → parede escura com luminária; virada/depois → parede
  branca com sol. Paredes: gere no Magnific (prompt em regras/03: sala de museu vazia, lambris, luminária de quadro /
  parede branca com sol da janela; sem pessoas, sem texto) e liste em `"galeria"`.
- Abertura: frase forte → tela-título (ex.: `["do vazio", "à paz"]`) → ele começa a história. Nunca "Olá, meu nome é…";
  o nome entra datilografado (`titulos` tipo nome) sobre ele, não sobre foto.
- Foto que cairia em cima de destaque é encurtada sozinha (ou sai, com aviso).
- Mudou o mapa (`preparar` de novo)? Os IDs podem mudar: a trava `txt` para o render e avisa.
