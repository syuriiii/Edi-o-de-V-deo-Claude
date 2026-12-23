---
name: fluxo-rapido
description: Comando único de edição (editar.py) usado por TODAS as skills de cliente (estilo-rb, estilo-serenari, estilo-ingrid-villarraso, estilo-tac, estilo-sin; estilo-fenix só na conferência) para editar com o mínimo de passos e de tokens: preparar (download + cor padrão + transcrição + resumo curto), cortes-auto (tira só silêncio sem cortar fala), decupar (render com sincronia exata + conferência de palavras + voz limpa), finalizar (render no estilo do cliente + conferência + entrega) e conferir (sincronia, volume, fala x legenda, grafia). Use sempre que for editar vídeo de qualquer cliente.
---

# Fluxo rápido (editar.py)

`E=.claude/skills/fluxo-rapido/scripts/editar.py` · clientes: `rb`, `serenari`, `ingrid`, `tac`, `sin`, `fenix` (config em `clientes.json`).
Trabalhe em `~/projetos/<nome>/`. Leia **só os resumos** que cada etapa grava (`resumo.md`, `falas.txt`, `conferencia.md`),
não os logs nem o `mapa.md` inteiro.

1. `bash instalar.sh` (raiz do repo, 1x por conversa).
2. `python3 $E preparar --cliente <c> --fonte "<link do Drive|pasta|arquivos>" --projeto ~/projetos/<nome>`
   → baixa, **converte a cor (conversão padrão, obrigatória)**, transcreve, monta o mapa. Leia `resumo.md`.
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
   `falas.txt` (texto com tempos, para escolher os destaques) e voz limpa.
5. Escreva `trabalho/destaques.json` no formato da skill do cliente (`exemplos/`).
6. `python3 $E finalizar --projeto ... --so-frames 5,20,40` → olhe os PNGs. Depois sem `--so-frames`
   (`--musica trilha.mp3` se tiver trilha; `--extra "..."` para opções da skill, ex.: `--transicoes 12.3,40.1`).
   Ele renderiza, roda a conferência e a **revisão final** (skill `revisao-final`); só copia para `/home/user/entregas/<nome>/`
   se não houver erro aberto. Bloqueou: corrija (ou justifique o que estiver certo) e rode de novo.
   **TAC**: o final é no Remotion (siga o SKILL da TAC) e depois a revisão final: `python3 .claude/skills/revisao-final/scripts/revisar.py <final> --projeto ...`.
   **Sin**: igual à TAC, com `roteiro.json` (SKILL da Sin).
   **Fênix**: pipeline próprio (SKILL da Fênix); só `conferir --cliente fenix --video <criativo>` no fim.
7. Só entregue com `REVISÃO FINAL: LIBERADO ✅`, dizendo ao usuário o que ficou com justificativa.

## Para economizar
- Peça tudo na primeira mensagem: link, cliente, onde começa, o que sai, música sim/não, b-roll (arquivos), nomes.
- Mostre os PNGs (`--so-frames`) antes do render completo. Ajuste depois do render custa um render inteiro.
- Correção de áudio (música, volume, trecho de som) não precisa renderizar a imagem de novo: refaça só a mixagem.
- B-roll: **material do cliente** (arquivo/pasta/link do Drive). Não há mais busca de B-roll no Magnific.
