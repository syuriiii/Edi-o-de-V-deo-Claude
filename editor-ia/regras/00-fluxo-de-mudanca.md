# 00: Fluxo de mudança (TODA alteração passa por aqui)

Objetivo: o projeto não regride e não se repete. Cada regra mora em **um** lugar.

## Onde cada coisa mora (nunca em dois lugares)
| Tipo de mudança | Lugar único |
|---|---|
| Número do estilo (volume, zoom, tamanho de plano, respiro, fonte, tempo de foto) | `perfis/padrao.json` (todo mundo) ou `perfis/<tipo>.json` (só aquele tipo) |
| Critério editorial (o que corta, o que fica, onde entra foto) | `.claude/skills/editar-testemunho/` |
| Regra de qualidade / gosto que vale sempre | `regras/0X-*.md` |
| Comportamento (como algo é feito) | um módulo de `edicao/`, nunca uma cópia |
| Grafia de nome/marca | `correcoes` no `historia.json` do projeto; se repetir em 2 projetos → `perfis/` |

## Passo a passo
1. **Pedido**: o cliente/usuário pede ou aprova algo ("ficou bom", "sempre assim", "não gostei de X").
2. **Classificar**: é número (perfil), critério (skill), gosto fixo (regra) ou comportamento (código)? Use a tabela.
3. **Procurar antes de escrever**: `grep -rn "<assunto>" perfis regras .claude edicao`. Se já existe, **altere lá**.
   Proibido criar segunda versão, "_v2", cópia de script ou regra repetida.
4. **Mudar** no lugar único. Código: função pequena, nome em português, sem duplicar o que está em `util.py`.
5. **Registrar** uma linha no `CHANGELOG.md`: data, o quê, por quê (palavras do cliente entre aspas).
6. **Testar**: `bash testes/rodar.sh` (obrigatório se mexeu em `edicao/` ou `perfis/`).
7. **Commit + push**, uma mudança por commit, mensagem em português no imperativo
   (`trilha: respiro antes da virada -30 dB`).

## Proibido
- Copiar um script para "adaptar" a outro cliente (era o problema do repositório antigo: 4 cópias da decupagem).
- Regra que só existe na conversa. Se não foi para o arquivo, não existe na próxima sessão.
- Mudar o padrão global por pedido de um projeto só → use o `historia.json` do projeto.
