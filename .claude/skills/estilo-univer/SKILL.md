---
name: estilo-univer
description: Estilo de edição do Univer Vídeo (plataforma de streaming cristã; "vídeo do Univer", "vídeo do Univervídeo", "skill do Univer", "estilo Univer", "no padrão do Univer Vídeo", "entrevista do Univer", "igual ao vídeo da Catedral"). Entrevistas e povo fala 9:16 com decupagem de vários takes, títulos Bebas Neue | Prompt em 2 pesos com degradê azul, legenda de fala Prompt branca, painel superior em arco com a arte da série quando alguém a cita, vinheta com a logo, transição de horizontes azuis, site sendo digitado e cartela final. Motor em Remotion.
---

# Estilo Univer Vídeo

Leia o `MANUAL.md` inteiro antes de editar. Trabalhe em `~/projetos/<nome>/`; vídeo, voz, música e render nunca vão para o Git.
`K=<raiz do repositório>/.claude/skills/estilo-univer` (caminho completo). **Todos os comandos rodam dentro da pasta do projeto.**

1. Na raiz do repositório: `bash instalar.sh`. Skills `decupagem-profissional` e `tratamento-voz`: leia antes de escolher as falas.
2. **Material:** brutos em `brutos/<src>.MOV`; transcrição por palavra em `trabalho/<src>.json`, no formato `{"palavras":[{"w","ini","fim"}]}`.
3. **Voz:** som original em `wav/<src>.wav`, voz isolada em `cvt/iso_<src>.mp3`; `python3 $K/scripts/alinha.py <src>...` grava `limpo/<src>.wav`.
4. **Cortes:** escreva `cortes.json` (modelo em `exemplos/`) e rode `python3 $K/scripts/plano.py`.
5. **Legenda:** escreva `textos.json` (texto certo por trecho, revisado à mão) e rode `python3 $K/scripts/legendas.py`. Ele avisa trecho sem texto.
6. **Motor:** `bash $K/scripts/preparar_motor.sh`. Ponha em `rm/public/` a logo (`img/logo.png`), as capas (`img/`) e as artes das séries (`sr/`).
7. **Destaques:** escreva `roteiro.py` (modelo em `exemplos/`) e rode `python3 $K/scripts/destaques.py`.
8. **Vídeo base:** `python3 $K/scripts/lista_seg.py | xargs -P3 -L1 bash $K/scripts/seg.sh` e depois `python3 $K/scripts/monta.py`.
9. **Som:** `python3 $K/scripts/audio.py` e `python3 $K/scripts/mix.py` (precisa de `musica.mp3`; música se busca, não se gera).
10. **Prova:** `mkdir -p st; cd rm; node stills.mjs 4.5 12 31 ...` → `st/*.jpg`. Um quadro por destaque, com o texto já completo. Olhe todos.
    `python3 $K/scripts/rosto.py` acusa texto ou painel em cima de rosto.
11. **Render:** `bash $K/scripts/render.sh final.mp4`; depois `python3 $K/scripts/conferir.py final.mp4` (legenda × áudio).
12. **Obrigatório antes de entregar:** `python3 .claude/skills/revisao-final/scripts/revisar.py final.mp4` (skill `revisao-final`).

Mudou `cortes.json`? Refaça do passo 4 em diante: os números dos trechos mudam.
