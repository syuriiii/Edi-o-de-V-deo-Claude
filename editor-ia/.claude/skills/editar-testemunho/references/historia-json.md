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
  {"cartela": ["eu não aguentava", "mais sofrer"], "dur": 3.2}  // o vídeo "para" e mostra a frase (tela escura, sem voz)
 ],
 "atos": {"S012": "antes", "S030": "luta", "S052": "virada", "S055": "climax", "S060": "depois", "S070": "mensagem"},
 "fotos": [
  {"arq": "IMG-0099.jpg", "s": "S033", "palavra": "rua", "fase": "antes", "dur": 3.6},
  {"arq": "IMG-0108.jpg", "s": "S052", "palavra": "igreja", "fase": "virada"},
  {"arq": "IMG-0113.jpg", "s": "S061", "palavra": "família", "fase": "depois", "estilo": "kenburns"}
 ],
 "destaques": [{"s": "S055", "de": 2, "ate": 6, "linhas": ["a minha vida", "mudou"]}],
 "titulos": [{"s": "S012", "texto": "João da Silva", "tipo": "nome"}, {"s": "S020", "palavra": "2019", "texto": "2019"}],
 "correcoes": {"jesus": "Jesus", "deus": "Deus"},
 "musicas": ["~/projetos/joao/trilha_dor.mp3", "~/projetos/joao/trilha_esperanca.mp3"],   // troca na virada
 // ou por fase, com troca suave (4 s) em cada ato: [{"arq": "suave.mp3", "ato": "antes"}, {"arq": "trevas.mp3", "ato": "luta"},
 //                                                {"arq": "esperanca.mp3", "ato": "virada", "inicio": 0}]
 "pasta_fotos": "~/projetos/joao/fotos",
 "legenda": true
}
```
- `estilo` da foto é opcional: o padrão vem da `fase` (antes → mural, virada → virada, depois → moldura/kenburns).
- Foto que cairia em cima de destaque é encurtada sozinha (ou sai, com aviso).
- Mudou o mapa (`preparar` de novo)? Os IDs podem mudar: a trava `txt` para o render e avisa.
