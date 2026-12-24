---
name: fluxo-rapido
description: Comando único de edição (editar.py) usado por TODAS as skills de cliente (estilo-rb, estilo-serenari, estilo-ingrid-villarraso, estilo-tac, estilo-sin; estilo-fenix só na conferência) para editar com o mínimo de passos e de tokens: preparar (download + cor padrão + transcrição + resumo curto), cortes-auto (tira só silêncio sem cortar fala), decupar (render com sincronia exata + conferência de palavras + voz limpa), finalizar (render no estilo do cliente + conferência + entrega) e conferir (sincronia, volume, fala x legenda, grafia). Use sempre que for editar vídeo de qualquer cliente.
description: Comando único de edição (editar.py) usado por TODAS as skills de cliente (estilo-rb, estilo-serenari, estilo-ingrid-villarraso, estilo-tac, estilo-headline; estilo-fenix só na conferência) para editar com o mínimo de passos e de tokens: preparar (download + cor padrão + transcrição + resumo curto), cortes-auto (tira só silêncio sem cortar fala), decupar (render com sincronia exata + conferência de palavras + voz limpa), finalizar (render no estilo do cliente + conferência + entrega) e conferir (sincronia, volume, fala x legenda, grafia). Use sempre que for editar vídeo de qualquer cliente.
description: Comando único de edição (editar.py) usado por TODAS as skills de cliente (estilo-rb, estilo-serenari, estilo-ingrid-villarraso, estilo-tac; estilo-fenix só na conferência) para editar com o mínimo de passos e de tokens: preparar (download + cor padrão + transcrição + resumo curto), cortes-auto (tira só silêncio sem cortar fala), decupar-auto (decupagem inteligente: retake, erro, voz de fundo, repetição), decupar (render com sincronia exata + conferência de palavras + voz limpa), finalizar (render no estilo do cliente + conferência + entrega) e conferir (sincronia, volume, fala x legenda, grafia). Use sempre que for editar vídeo de qualquer cliente.
---

# Fluxo rápido (editar.py)

`E=.claude/skills/fluxo-rapido/scripts/editar.py` · clientes: `rb`, `serenari`, `ingrid`, `tac`, `sin`, `fenix` (config em `clientes.json`).
`E=.claude/skills/fluxo-rapido/scripts/editar.py` · clientes: `rb`, `serenari`, `ingrid`, `tac`, `fenix`, `headline` (config em `clientes.json`).
`E=.claude/skills/fluxo-rapido/scripts/editar.py` · clientes: `rb`, `serenari`, `ingrid`, `tac`, `fenix`, `editorial` (config em `clientes.json`).
Trabalhe em `~/projetos/<nome>/`. Leia **só os resumos** que cada etapa grava (`resumo.md`, `falas.txt`, `conferencia.md`),
não os logs nem o `mapa.md` inteiro.

1. `bash instalar.sh` (raiz do repo, 1x por conversa).
2. `python3 $E preparar --cliente <c> --fonte "<link do Drive|pasta|arquivos>" --projeto ~/projetos/<nome>`
   → baixa, **converte a cor (conversão padrão, obrigatória)**, transcreve, monta o mapa. Leia `resumo.md`.
   **🔈VOZ BAIXA** = voz de quem lê o roteiro fora de câmera: nunca use; use a repetição da apresentadora.
   **🗣 fala sem transcrição** = take que o Whisper pulou: transcreva o trecho isolado e use clipe manual `exato`.
3. Cortes (a parte editorial):
   - **Fala contínua / "manter todas as falas"** (discurso, depoimento, evento):
     `python3 $E cortes-auto --projeto ... [--inicio S] [--excluir a-b,c-d] [--manter a-b]`
     Corta só o que não é voz (detecção de voz + começo de cada palavra garantido). `--excluir`: bastidor, fala pedida
     pelo cliente para sair, barulho. `--manter`: momento sem fala que deve ficar (abraço, aplauso).
   - **Gravação com retakes/roteiro**: escreva `trabalho/cortes.json` pelos IDs do `resumo.md` (melhor take de cada frase,
     manual da decupagem). Clipe manual preciso: `{"arq":0,"ini":..,"fim":..,"exato":true}`.
   **Só escolha as frases; não ajuste tempo de corte.** O `decupar` refaz cada borda pelo som (palavra inteira, sem silêncio nem respiração).
4. `python3 $E decupar --projeto ...` → conserto automático dos cortes, 4K automático nos takes com rotação/zoom, decupado
   sincronizado, conferência da decupagem (resolva cada alerta e olhe a folha),
   - **Gravação com retakes/roteiro**: escolha a melhor take de cada frase pelo `resumo.md` e escreva `trabalho/spans.json`
     (`[{"arq":0,"de":2.3,"ate":7.0}]`); depois `python3 scripts/cortes_precisos.py <projeto> trabalho/spans.json` gera o
     `cortes.json` cortando pela voz principal (sem sílaba comida, sem pausa > 0,2 s, sem voz de fundo/contagem).
4. `python3 $E decupar --projeto ...` → decupado com som/imagem sincronizados, aviso se alguma palavra foi cortada,
   `falas.txt` (texto com tempos, para escolher os destaques) e voz limpa.
   Leia os avisos: **fim de palavra cortado** ("s" final: estenda o `fim` do clipe) e palavra cortada no começo.
   **Take torto?** Olhe a parede/logo nos quadros. Se estiver torto: `python3 $(dirname $E)/endireitar.py --projeto ...
   --ref <arq>:<s de um quadro reto> --area <só parede>` (`--so-medir` primeiro). O alerta de sincronia nos trechos
   girados é falso.
   - **Gravação com retakes/roteiro / takes separados (PADRÃO)**: `python3 $E decupar-auto --projeto ... [--manter 2:0-1.5] [--excluir 3:4-6]`
     → skill **`decupagem`**: só a fala principal (voz de fundo e outra pessoa saem), retake → fica a última tentativa
     completa, erro falado ("ah, não", "pera") e fragmento saem, repetição/gaguejo dentro do take sai, take começa e
     termina NO SOM (nunca antes da última sílaba), pausa natural não vira corte (sem travada). Leia
     `trabalho/decupagem/decupagem.md` (FICA / SAI com o motivo / avisos) e só mexa se discordar (`--manter`/`--excluir`
     ou editando `trabalho/cortes.json`; clipe manual: `{"arq":0,"ini":..,"fim":..,"exato":true}`).
   congela o último quadro se faltar respiro, `falas.txt` (texto com tempos, para escolher os destaques), voz limpa e a
   **conferência da decupagem** (ouve o decupado de novo: repetição, erro falado, silêncio estranho, sílaba comida no
   corte, respiro). Com ERRO, corrija o `cortes.json` e rode `decupar` de novo antes de seguir.
5. Escreva `trabalho/destaques.json` no formato da skill do cliente (`exemplos/`).
6. `python3 $E finalizar --projeto ... --so-frames 5,20,40` → olhe os PNGs. Depois sem `--so-frames`
   (`--musica trilha.mp3` se tiver trilha; `--extra "..."` para opções da skill, ex.: `--transicoes 12.3,40.1`).
   Ele renderiza, roda a conferência e a **revisão final** (skill `revisao-final`); só copia para `/home/user/entregas/<nome>/`
   se não houver erro aberto. Bloqueou: corrija (ou justifique o que estiver certo) e rode de novo.
   **TAC**: o final é no Remotion (siga o SKILL da TAC) e depois a revisão final: `python3 .claude/skills/revisao-final/scripts/revisar.py <final> --projeto ...`.
   **Sin**: igual à TAC, com `roteiro.json` (SKILL da Sin).
   (música: **pronta da internet**, `python3 $(dirname $E)/buscar_musica.py --estilo lofi --saida ~/projetos/<nome>/trilha`
   → `--musica <faixa> --extra "--musica-ini <entra cheia em>"`; nunca gerar, nunca Magnific; `--extra "..."` para opções da skill, ex.: `--transicoes 12.3,40.1`).
   Ele renderiza, roda a conferência e copia para `/home/user/entregas/<nome>/`.
   **TAC**: o final é no Remotion (siga o SKILL da TAC) e depois `python3 $E conferir --projeto ... --video <final>`.
   **Editorial**: final no Remotion pelo `plano.json` (SKILL do estilo-editorial) e depois `conferir --video <final>`.
   **Fênix**: pipeline próprio (SKILL da Fênix); só `conferir --cliente fenix --video <criativo>` no fim.
7. Só entregue com `REVISÃO FINAL: LIBERADO ✅`, dizendo ao usuário o que ficou com justificativa.

## Para economizar
- Peça tudo na primeira mensagem: link, cliente, onde começa, o que sai, música sim/não, b-roll (arquivos), nomes.
- Mostre os PNGs (`--so-frames`) antes do render completo. Ajuste depois do render custa um render inteiro.
- Correção de áudio (música, volume, trecho de som) não precisa renderizar a imagem de novo: refaça só a mixagem.
- Música: da internet (Mixkit, licença livre) com `scripts/buscar_trilha.py listar|conferir`. **Não gerar trilha no Magnific.**
- B-roll: **material do cliente** (arquivo/pasta/link do Drive). Não há mais busca de B-roll no Magnific.

## Erros que a cliente já reprovou (vale para todo cliente)
- Voz de quem lê o roteiro fora de quadro no lugar da pessoa em quadro (frase dita 2× no take: a 1ª costuma ser a leitura).
- Voz de fundo ("1, 2, 3", "beleza, gente", um "e" solto) no começo do clipe.
- Começo/fim de palavra comido (deixe 0,10–0,15 s antes do ataque; confira o fim com o Whisper se usar `fim_max`).
- "Estalo": frase do mesmo take picada em 2 clipes por pausa curta (< 0,6 s).
- Mini silêncios > 0,22 s; take de erro emendado para "completar" frase.
- Legenda engolindo a palavra depois do destaque; pergunta sem "?".
- B-roll com fade ou saindo antes da frase acabar (fica até o próximo take); vídeo congelado no final.
- Pico acima de -1 dB (o `finalizar` agora corrige sozinho).
Detalhes e como evitar: `estilo-serenari/MANUAL.md` §3, §4, §7, §8, §9.
- Corte em cima da palavra: `cortes_precisos.py` já deixa 0,15 s antes / 0,30 s depois; confira com `conferir_bordas.py <projeto>`.
- Item citado sem o B-roll dele (escalda pés, massagem em dupla…): peça/procure o material antes de trocar por outro.
- B-roll: material do cliente (arquivo/pasta/link do Drive) ou bancos gratuitos com uso comercial (`estilo-tac/scripts/broll_stock.py`: Mixkit Free License, Coverr). **Nunca Magnific.**
