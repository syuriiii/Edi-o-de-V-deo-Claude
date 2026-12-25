---
name: estilo-sin
description: Estilo de edição da Sin Seguros (corretora de seguros; "skill da Sin", "vídeo da Sin", "Sin Seguros", "Sim Seguros"). Mesma lógica da TAC com a identidade preto + amarelo #EBD84D — Reels 9:16 com decupagem sem retakes, legenda CapCut em Staatliches com caixinha amarela, MUITAS legendas de destaque e pills com ícone, motions explicativos em Remotion com as ondas do globo da logo (proteção, comparação, passos, número, barras, lista), efeito sonoro em tudo e assinatura animada da Sin no final. Use quando pedirem vídeo da Sin Seguros ou mandarem bruto dela.
---

# Edição Reels Sin Seguros

Leia o `MANUAL.md` inteiro antes. Trabalhe FORA do repo (`~/projetos/<nome>/`). `K=.claude/skills/estilo-sin` · `E=.claude/skills/fluxo-rapido/scripts/editar.py`

1. `bash instalar.sh` (1x por conversa).
2. `python3 $E preparar --cliente sin --fonte "<link|pasta|arquivos>" --projeto $P` → leia `resumo.md`.
3. Decupagem: leia a skill `decupagem-profissional` e escreva `trabalho/cortes.json` (melhor take de cada frase;
   sem retake, bastidor, "ééé", silêncio). O bruto da Sin costuma vir bagunçado: confira também o MANUAL §2.
4. `python3 $E decupar --projeto $P` → **auditoria de fala cortada** no fim da saída: o `decupar` já refaz as bordas pelo som; resolva o que sobrar trocando a take ou incluindo a palavra. Resolva também os alertas da conferência e olhe a folha.
5. Texto certo e tempo de cada palavra: escreva `trabalho/textos.txt` (1 linha por trecho de `final/decupado_relatorio.json`, que pode ter mais trechos que o `cortes.json`; confira o texto; número: `zero_oitocentos=0800,`) e rode
   `python3 $K/scripts/alinhar_texto.py $P/final/decupado.mp4 $P/final/decupado_relatorio.json $P/trabalho/textos.txt $P/trabalho/final/palavras.json`
6. Voz e respiros (`T=.claude/skills/tratamento-voz/scripts`; detalhes no SKILL de lá), em segundo plano:
   `tratar_voz.py` → `respiros.py $P` (ou `--so-som`) → refazer decupado/alinhamento se ele cortou → `tratar_voz.py ... --respiros` → `varrer_respiros.py $P --mutar`.
7. `bash $K/scripts/preparar_remotion.sh $P/edit $P` → `base.mp4` (voz tratada) e `base_dur`.
8. Trilha **buscada** (nunca gerada) em `public/sfx/musica.mp3` e `$P/edit/src/roteiro.json` (MANUAL §4; exemplo em `exemplos/roteiro_vitrine.json`).
   `python3 $K/scripts/grupos.py $P` → nenhum grupo piscando (`*0.30*`): inclua a palavra solta no destaque vizinho.
9. Quadros antes do render: `bash $K/scripts/stills.sh $P/edit "72 98 190 ..."` → olhe `edit/st.jpg`.
10. `bash $K/scripts/finalizar.sh $P SIN_<nn>_<tema>` em segundo plano (trava se houver fala cortada; render, legenda, master). Pronto quando existir `$P/ren.ok`.
11. O `finalizar.sh` termina na **revisão final** (skill `revisao-final`): só entregue com `LIBERADO ✅`. Depois, checklist do MANUAL §8. Olhe uma folha de quadros do final.
12. Entrega: só a última versão de cada vídeo; vários vídeos, num zip numerado. Diga o que falta confirmar com a cliente (nomes, números).
