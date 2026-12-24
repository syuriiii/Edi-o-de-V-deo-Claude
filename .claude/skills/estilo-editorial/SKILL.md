---
name: estilo-editorial
description: Estilo de edição "editorial serif" (vídeo "A Subida" / Encontro Jovem FJU; "estilo editorial", "estilo da referência serif", "igual ao A Subida", "skill editorial"). Reels 9:16 de fala com destaque em pilha (frase pequena em Radio Canada Big + palavra grande em Playfair Display Italic com blur-in e brilho), legenda palavra a palavra, zoom in/out no rosto, texto sempre logo abaixo do queixo, cenas variadas escolhidas pelo conteúdo (papel com grade/arcos, HUD escuro, preto, rosto desfocado, bloco de notas para listas, montanha/luz animadas, B-roll em janela/split/tela cheia, fotos com movimento). Use quando pedirem vídeo nesse estilo ou mandarem bruto (arquivo/link do Drive) para editar "no estilo editorial".
---

# Estilo editorial (serif stack): edição inteligente, sem fórmula

Leia o `MANUAL.md` inteiro antes de editar. A parte mecânica fica com os scripts. **As decisões de sentido são suas**:
qual palavra destacar, que imagem mostra o que é dito e onde a cena muda.

`E=.claude/skills/fluxo-rapido/scripts/editar.py` · `K=.claude/skills/estilo-editorial` · trabalhe em `~/projetos/<nome>/`.

## 1. Decupagem (inteligência da decupagem-profissional)
1. `bash instalar.sh` (raiz do repo, 1x por conversa).
2. `python3 $E preparar --cliente editorial --fonte "<link|pasta|arquivos>" --projeto ~/projetos/<nome>` → leia `resumo.md`.
   A cor passa pela conversão padrão (vídeo de iPhone/HDR, skill `conversao-hdr`).
3. Cortes, seguindo `decupagem-profissional/SKILL.md` e `decupagem-profissional/references/manual_decupagem.md`:
   - gravação com retakes: `trabalho/cortes.json` com a **melhor take de cada frase** (completa > fluida > energia > recente),
     sem falso começo, sem "ééé", nunca cortando no meio de palavra;
   - fala contínua: `python3 $E cortes-auto --projeto ...` (tira só silêncio).
4. `python3 $E decupar --projeto ...` → `final/decupado.mp4` + `trabalho/final/palavras.json` + `falas.txt`.

## 2. Plano da edição (a inteligência deste estilo)
5. Rascunho automático (ritmo + variedade):
   `python3 $K/scripts/planejar.py trabalho/final/palavras.json --saida trabalho/plano.json [--broll trabalho/broll.json] [--cta "Texto"]`
   Ele divide a fala em blocos de uma ideia, classifica cada bloco (pergunta, lista, destaque, legenda), sorteia o fundo
   pelo **conteúdo** com penalidade para repetição e padrão. Cada vídeo sai diferente, e rodar de novo dá o mesmo resultado.
   A semente muda com `--semente N`.
6. **Leia `trabalho/plano.md` e revise o sentido** em `plano.json` (MANUAL §3–§6):
   - o destaque (`"k":"hero"`) é a palavra que carrega a ideia? Troque se não for. Nome/tema vira `heavy` em CAIXA ALTA.
   - cada trecho **concreto** (lugar, ação, objeto, pessoa) pede B-roll que mostre **exatamente** aquilo: veja §B-roll.
   - trecho **abstrato** (fé, propósito, sentimento) pede motion (`luz`, `montanha`, `papel_arcos`, `desfoque`) ou só o rosto.
   - o gancho (primeiros 2–3 s) e o fechamento ficam no rosto.
7. Confira: `python3 $K/scripts/planejar.py --conferir trabalho/plano.json --palavras trabalho/final/palavras.json --public edit/public`.
   Ele verifica se toda palavra falada aparece na tela, se há texto sobreposto, fundo repetido ou padrão de fórmula,
   tempo fora do rosto e arquivos faltando. Só siga com "tudo certo ✅".

## 3. B-roll (sempre com sentido)
8. Ordem de preferência: **material do cliente** (arquivo, pasta ou link do Drive) → **fotos do cliente** (ganham movimento
   Ken Burns sozinhas) → banco grátis `python3 $K/scripts/broll_buscar.py "mountain" "prayer" --saida trabalho/broll_busca`
   (leia as folhas `folha_*.jpg` e escolha **olhando**; depois `--baixar <id> --como ...`) → motion próprio (`luz`, `montanha`).
   Respeite o contexto do criador (igreja evangélica → sem terço, santos ou outras religiões; marca → sem concorrente).
9. Cada clipe: `bash $K/scripts/broll_preparar.sh <origem> <ini> <dur> edit/public/broll/bN.mp4 edit/public/base.mp4 <t_rosto>`
   (corta, iguala a cor com o rosto e imprime o `foco` para pôr no plano). Liste em `broll.json` com `tags` (palavras que
   ele ilustra) e rode o planejador de novo, ou escreva direto em `plano.json` (`"broll":[...]`).

## 4. Render
10. `bash $K/scripts/preparar_remotion.sh ~/projetos/<nome>/edit final/decupado.mp4 trabalho/plano.json`
    (copia o projeto, põe a base, rastreia o rosto → `src/rosto.json`, copia o plano). Para atualizar só o plano, rode de novo.
11. Quadros de conferência **antes** do render completo (1 por cena): `npx remotion still src/index.ts Edit q_T.png --frame=<T*30> --scale=0.5`.
    Olhe: texto fora do rosto e dentro da área segura? Fonte certa? B-roll mostra o que é dito?
12. `npx remotion render src/index.ts Edit out/final.mp4` → `python3 $E conferir --projeto ... --video edit/out/final.mp4`.
    Entregue com o resumo: cenas usadas, B-rolls (fonte) e o que ficou duvidoso.

Música: só se pedirem (`"musica":{"arq":"sfx/trilha.mp3","vol":0.12}`). SFX opcional (`"sfx":[{"arq","em","vol"}]`).
Quando o cliente aprovar uma mudança de estilo, atualize `MANUAL.md`/scripts aqui e faça commit e push.
