# AGENTS.md: editor-ia

Instruções para qualquer agente (Claude Code, Codex, Cursor…). **Este arquivo é a fonte única.**
`CLAUDE.md` só aponta para cá. Se algo aqui contradiz outro arquivo, vale este, e o outro deve ser corrigido.

## O que é
Edição de vídeo por IA com um **comando único** (`./editar`). Foco inicial: **testemunho**
(história de vida com transformação, gravado com 2 câmeras e o mesmo áudio).
A parte mecânica (sincronizar, transcrever, cortar, renderizar, mixar, conferir) é código.
A parte editorial (o que é história e o que é bastidor, a ordem, onde entram as fotos, quais são as viradas) é do agente, e fica num arquivo só: `trabalho/historia.json`.

## Fluxo (obrigatório e sempre nesta ordem)
```
bash instalar.sh                                              # 1x por sessão
./editar preparar --fonte <vídeos|pasta> --projeto ~/projetos/<nome>
#  → lê: resumo.md (câmeras/sincronia) e falas.md (uma linha por fala). Mais nada.
#  → escreve: trabalho/historia.json   (skill editar-testemunho)
./editar montar --projeto ~/projetos/<nome> --rascunho        # olhar trabalho/quadros/*.jpg + conferencia.md
./editar montar --projeto ~/projetos/<nome>                   # final → ~/entregas/<nome>/
```
Só entregue com `conferencia.md` = **tudo certo ✅**, ou explicando ao usuário cada ⚠️.

## Mapa
| Pasta | O que tem |
|---|---|
| `edicao/` | o código (pacote Python). Um módulo por assunto, sem duplicar função: `util` (base), `multicam`, `transcrever`, `falantes`, `montagem`, `cameras`, `fotos`, `legenda`, `trilha`, `render`, `conferencia`, `cli` |
| `perfis/` | números do estilo: `padrao.json` (global) + `<tipo>.json` (só o que muda) |
| `regras/` | as regras, numeradas. **Leia `00` antes de mudar qualquer coisa** |
| `.claude/skills/` | `editar-testemunho` (decisão editorial), `nova-regra` (como registrar um pedido do cliente) |
| `.claude/agents/` | `decupador` (lê o falas.md longo e propõe a história), `revisor` (confere o render) |
| `.claude/commands/` | `/editar`, `/aprovar` |
| `assets/` | fontes e efeitos sonoros versionados (pequenos) |
| `testes/` | `rodar.sh`: teste ponta a ponta sintético (~1 min) |

## Regras que nunca mudam (detalhes em `regras/`)
1. **Áudio é o mestre.** Uma linha do tempo só, a do áudio mestre. As câmeras só emprestam a imagem: nunca dessincroniza e nunca embaralha a fala.
2. **Nunca cortar fala.** Nada de comer começo ou fim de palavra: as bordas são estendidas pela energia real do áudio. Se a conferência acusar, corrija. Não ignore.
3. **Zero erro na história**: sai bastidor, outra voz, ditado (alguém lendo o roteiro para ele), retake, hesitação solta.
4. **Todo corte muda o plano** (ângulo e/ou zoom). Jump cut aparente é erro.
5. **Cor = conversão padrão** (HDR→SDR Rec.709, hable desat=0), sem LUT e sem look.
6. **Material visual do cliente primeiro** (vídeos e fotos enviados). B-roll curto de banco grátis só onde falta imagem para explicar a fala (regras/03). Fundos das telas podem ser gerados (sem pessoas). Trilha e efeitos: catálogo licenciado.
7. **Vídeos, áudios e renders nunca vão para o Git.** Trabalhe em `~/projetos/<nome>/`.
8. **Mudança de estilo passa pelo fluxo de mudança** (`regras/00-fluxo-de-mudanca.md`): perfil/regra → CHANGELOG → `testes/rodar.sh` → commit.

## Economia de tokens
- Leia só `resumo.md`, `falas.md`, `conferencia.md` e os quadros em `trabalho/quadros/`. Nunca leia JSON grande, log ou transcrição bruta.
- `falas.md` muito longo (> 400 falas): delegue ao agente `decupador` e leia só a proposta dele.
- Ajuste pequeno = editar `historia.json` e rodar `montar` de novo (o preparo não se repete).
- Uma conversa por vídeo.
