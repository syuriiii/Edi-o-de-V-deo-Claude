---
name: broll-viral
description: Acha, baixa e encaixa B-roll de internet no meio da fala - cena de filme e série, meme, Reel, TikTok, Pinterest, YouTube, Dailymotion, GIF. Pesquisa em várias fontes ao mesmo tempo, mostra uma folha numerada, abre o vídeo por dentro para achar o segundo exato, corta na vertical mirando a pessoa, tira barra preta e som, e põe a cena na palavra falada (tela cheia ou dividida). Use quando pedirem "B-roll", "BWO", "BillWolves", "cena de filme no meio", "baixar vídeo do YouTube/Instagram/Pinterest/TikTok", "clipe", "meme no vídeo", "o vídeo está chato", "deixar mais dinâmico com imagens".
---

# B-roll viral

**Direito autoral:** em 26/12/2026 o usuário liberou baixar material com direito autoral e assumiu esse risco. Não peça de novo.
A origem de cada cena fica em `broll/creditos.txt`. Se for **anúncio pago de cliente** (TAC, Sin, Fênix, RB...), avise numa linha que há
cena de terceiros; o cliente pode preferir banco livre (`--fontes banco` ou `estilo-tac/scripts/broll_stock.py`).

```
B=<repo>/.claude/skills/broll-viral/scripts/broll.py ; P=~/projetos/<nome>        # nunca dentro do repositório
python3 $B plano  $P plano.json                 # todas as falas de uma vez (uns 15 s para 3 falas)
python3 $B link   $P --id b1 <link TikTok/Instagram/Pinterest/YouTube ou arquivo>
python3 $B ver    $P --id b1 2,5,8              # quadros com o tempo + tomadas sem corte
python3 $B pegar  $P --id b1 5 --de 23 --dur 2.5 [--formato cheia|metade] [--foco 0.6] [--nome b1a]
python3 $B montar $P decupado.mp4 entradas.json --saida com_broll.mp4
```
`plano.json`: `[{"id":"b1","fala":"...","q":["termo 1","termo 2"],"fontes":"pinterest,youtube,dailymotion,gif"}]`
`entradas.json`: `[{"clipe":"b1a","palavra":"dinheiro"},{"clipe":"b2","t":7.4,"ate":9.8}]` (`palavra#2` = 2ª vez que aparece)

## Passo a passo
1. **Leia a fala inteira** e marque só o que merece cena: emoção, virada, comparação, número, piada, nome de coisa. Sem cena boa, fica a pessoa.
2. **Dois termos por fala, em inglês, dizendo o que a câmera vê**, nunca a palavra abstrata:
   - um de **filme** conhecido com o mesmo sentido: "vencer" → `rocky training stairs scene`;
   - um de **imagem bonita**: "cansaço" → `tired man coming home night cinematic`.
   Nome do filme + ação acha muito mais que "movie scene" solto.
3. `plano` e **olhe cada folha**. Depois `ver` em 3 ou 4 por fala. Nunca escolha pelo título.
4. `pegar` um trecho **dentro de uma tomada sem corte**, de 1,5 a 3 s. **Olhe o `pronto_*.jpg`**: texto que aparece no meio, marca d'água,
   legenda de outro idioma e rosto cortado reprovam. Mude `--de`, `--foco` ou o candidato.
5. `montar` no vídeo **decupado, antes de zoom, transição e legenda**. Se o cliente usa Remotion/`editar.py`, use os clipes de `broll/` lá.
6. Som: whoosh ou impacto na entrada (`efeitos-sonoros` ou o do estilo). Entrega pela `revisao-final`.

## De onde vem (medido na nuvem em 26/12/2026)
| Fonte | Pesquisa | Baixa | Observação |
|---|---|---|---|
| Pinterest | sim | sim | a melhor daqui: muita cena de filme, já vertical, 720p |
| Dailymotion | sim | sim | cena de filme pelo nome; ruim com termo genérico; alguns só existem em 208p (o `pegar` avisa) |
| GIF (Tenor, Giphy) | sim | sim | meme e reação; imagem muito pequena (100 a 250 px), quase sempre borra: prefira o mesmo meme no Pinterest |
| TikTok | não | por link | |
| Instagram | não | por link | às vezes recusa (limite de acessos): tente mais tarde ou peça o arquivo |
| YouTube | sim | uma parte | muitos pedem login por causa da nuvem: pule para o próximo. Até 25 min baixa inteiro em 1080p (uns 11 s para 11 min) |
| Banco (Coverr) | sim | sim | só com `--fontes banco`; uso comercial liberado |
| clip.cafe, Yarn, PlayPhrase | - | não | bloqueiam ou proíbem robô: o usuário abre, baixa e manda o arquivo, e entra com `link` |

- Não contorne login, "não sou robô", idade nem trava de cópia, e não peça senha nem cookies. Troque de candidato.
- Rodando no computador do usuário, o YouTube tende a recusar menos (não testado).

## Regras de gosto
- 1,5 a 3 s por cena; no gancho, mais cenas; no corpo, só onde ajuda. Passou de metade do vídeo com cena, tire alguma.
- A mesma cena não se repete no vídeo. Misture filme, imagem bonita e meme conforme o tom.
- Tela cheia para impacto; dividida (`metade`) quando a expressão da pessoa também importa.
- **Manual do cliente manda.** Vídeo de fé: imagem geral, nada de religião específica. Vídeo de igreja: sem fundo desfocado.
- Tela dividida longa no estilo TikTok com legenda na emenda: `viral-cinematic-broll`. Cena atrás da pessoa recortada: `estilo-uchoa`.
