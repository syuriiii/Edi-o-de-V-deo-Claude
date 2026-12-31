---
name: som-de-cinema
description: Coloca som de cinema em QUALQUER vídeo pronto (fala, Reels, motion, trailer, campanha, vídeo com música já misturada) - entende sozinha os cortes, clarões, telas pretas, rajadas de imagem, pausas e palavras fortes, propõe cada som com o porquê, monta em camadas (vazio, golpe, grave, brilho, cauda) e mede o resultado. Use quando pedirem "coloca som nesse vídeo", "som de cinema", "som profissional", "melhora os efeitos sonoros", "sonoriza", "sound design", "som igual ao do Lightyear" ou quando um vídeo pronto estiver sem impacto no som.
---

# Som de cinema em qualquer vídeo

Padrão aprovado pelo usuário em 30/12/2026 ("o som tá aprovadíssimo"). O motor é o `cinema.py` da `efeitos-sonoros`; o porquê técnico está no `CINEMA.md` dela.
Vídeo de cliente com manual próprio: sons, volumes e música do manual ganham sempre.

```bash
S=.claude/skills/som-de-cinema/scripts/sonorizar.py
python3 .claude/skills/efeitos-sonoros/scripts/cinema.py kit     # 1x por conversa: baixa os 133 sons
python3 $S preparar video.mp4 --projeto ~/projetos/x             # ~1 min por minuto de vídeo
python3 $S propor --projeto ~/projetos/x --clima epico           # rascunho com o porquê de cada som
#   → olhe os quadros e ajuste o cinema.json (passo 3)
python3 $S montar --projeto ~/projetos/x --saida ~/projetos/x/final.mp4
```

## Passos

1. **`preparar`**: tem o projeto? Passe `--voz voz.wav --musica musica.wav` (melhor qualidade) e `--palavras palavras.json`. Só o MP4? Ele separa a voz da música sozinho; as duas somadas são o original exato, então nada se perde.
2. **Leia `leia.md` e abra os `quadros_*.jpg`.** Entenda a história antes de escolher som: onde é a virada, onde é silêncio.
3. **`propor` e depois revise.** O rascunho acerta o TEMPO, não a matéria nem o sentido. Para cada linha:
   - o que se vê ali? Troque `corpo`/`brilho` pela matéria da imagem (porta de metal → metal; tela → digital; flash → obturador). `cinema.py buscar "metal door"` procura em 7.488 sons;
   - `FRACO` no porquê: diga o que o som conta ou apague. O usuário já reclamou de efeito "sem sentido do nada"; a montagem trava enquanto houver um;
   - um só grande momento manda: confira se os golpes `grande` estão nas viradas de verdade;
   - escreva o porquê com o que acontece na cena e apague a chave `"rascunho"`.
4. **`montar`**: trava se houver erro, avisa o que está estranho, mixa e mede. Tem que dar `OK`. Depois, `revisao-final` como em todo vídeo.

## Escolhas

| Perfil | Para | Quanto som |
|---|---|---|
| `discreto` | fala para a câmera, vídeo de cliente, emoção e fé | poucos golpes, 3 dB mais baixos, sem detalhe |
| `medio` | campanha, institucional, Reels com B-roll | golpe a cada ~5 s e detalhe onde há movimento |
| `cheio` | trailer, motion, rajada de imagens | golpes fortes e um detalhe por imagem da rajada |

O perfil vem sugerido pelo ritmo dos cortes; mude com `--perfil`. **Clima** (`--clima`): `epico`, `tenso`, `emocional` (golpe macio, sem metal), `leve` (nada de grave pesado), `digital`.
Cada vídeo começa em outro ponto da lista de sons, e golpe seguinte nunca repete o anterior.

**Música**: `--musica-nova faixa.mp3 --de 24` usa uma faixa pronta (`direcao-musical` escolhe; faixa diferente em cada vídeo da série). Sem isso, a música que já estava no vídeo fica no volume dela (`como_esta`) e só abre o vazio antes dos golpes.
**Trilha que já tem batida**: o `leia.md` lista os instantes. Ali o golpe entra como reforço (`db: -6`), nunca empilhado.

## Quando não funciona bem
- Vídeo que **já tem efeitos sonoros**: eles ficam no fundo separado. Não dá para trocar um por outro sem o projeto; some só onde falta.
- Sem corte e sem palavra forte, ele propõe quase nada. É o certo: não invente som para encher.
- Virada que só existe no sentido da frase (ironia, resposta) ele não acha. Leia a fala e acrescente.
- A medida não ouve. Diga ao usuário quais instantes conferir de fone.

Sons, vídeos e renders ficam fora do Git (licença Sonniss: usar no vídeo pode, repassar o som solto não).
