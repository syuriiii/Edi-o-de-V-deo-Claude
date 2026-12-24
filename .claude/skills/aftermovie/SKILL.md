---
name: aftermovie
description: Aftermovie / vídeo de evento / recap 9:16 cortado NO RITMO da música ("deu a batida forte, trocou o take"), para qualquer cliente (ex.: Lips Day da Dra. Ingrid). Use quando pedirem "aftermovie", "after movie", "vídeo do evento", "recap", "highlight", "trocar take na batida", "editar no ritmo da música" ou mandarem muitos takes + uma música. Detecta as batidas fortes, cataloga os takes (dia, troca de cena interna), encaixa falas sem comer palavra, centraliza o rosto, aplica cor padrão, transições/flash no quadro da batida, logo animada e mede tudo no arquivo final.
---

# Aftermovie no ritmo (aftermovie.py)

`A=.claude/skills/aftermovie/scripts/aftermovie.py` · projeto em `~/projetos/<nome>/` (vídeos/renders **nunca** no Git).
**Leia o `MANUAL.md` inteiro na 1ª vez** (direção de takes + erros que já cometemos). Depois leia só os resumos abaixo.

0. `bash instalar.sh` (raiz) **e** `bash .claude/skills/aftermovie/scripts/instalar.sh` (1x por conversa).
1. Brutos em `brutos/` (Drive: `gdown --folder`), música em `audio/musica.mp3`. Crie `aftermovie.json` (modelo:
   `exemplos/aftermovie_lipsday.json`) com `duracao` e `musica`.
2. `python3 $A musica --projeto P [--sugerir-emenda 80]` → leia **`trabalho/batidas.txt`** (F01… = batidas fortes,
   `*` = impacto, pausas). Se a música for longa, copie a emenda sugerida para `musica.emendas` e rode de novo.
3. `python3 $A catalogo --projeto P [--fala]` (~1 s por segundo de vídeo 4K; rode em segundo plano) → leia **`catalogo.md`**
   e olhe `catalogo/pagNN.jpg`. Anote: pedidos da cliente, pacientes por dia, legenda queimada, troca de cena interna.
4. `python3 $A falas --projeto P --arqs IMG_1,IMG_2` → leia **`falas/falas.txt`**; escolha frases completas
   (começos do dia 1/dia 2, fechamento) e ponha em `falas` (`em` = batida de impacto, ex. `"F48"`).
5. Escreva `takes` no `aftermovie.json`: cada fim de take = **referência de batida** (`"F12"`), nunca número solto;
   fala = `"fala"` no src (sincroniza sozinho). Transições, flashes, logos, legendas: ver MANUAL §6.
6. `python3 $A tudo --projeto P` → rosto, takes (cache), transições, logo, legendas, mix, final, **QA** e entrega em
   `/home/user/entregas/<nome>/`. Leia **`qa/qa.md`** e **`trabalho/limites.txt`**. Corrija só o que tiver ❌/⚠️.
7. Olhe: `python3 $A quadros --projeto P --em F24,F48 --cortes` (cortes sob transição) e `--em 10,46,53,74` (falas).
8. Entregue com o relatório (MANUAL §7). Se a cliente aprovar um padrão novo, atualize o MANUAL e faça commit/push.
