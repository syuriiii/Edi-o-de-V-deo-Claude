# editor-ia

Edição de vídeo por IA (Claude Code) com um comando único. Primeiro formato: **testemunho com 2 câmeras**.

```
bash instalar.sh
./editar preparar --fonte ~/projetos/joao/brutos --projeto ~/projetos/joao
# Claude lê resumo.md + falas.md e escreve trabalho/historia.json
./editar montar --projeto ~/projetos/joao --rascunho
./editar montar --projeto ~/projetos/joao
```

Como pedir numa conversa nova: `/editar <link do Drive> joao` (ou "Edita esse testemunho: <link>").
Para tornar um pedido do cliente padrão: `/aprovar <o que ele pediu>`.

| | |
|---|---|
| Instruções para agentes | [AGENTS.md](AGENTS.md) |
| Regras (qualidade, decupagem, visual/som, linguagem, economia) | [regras/](regras/) |
| Fluxo de mudança (como qualquer alteração entra) | [regras/00-fluxo-de-mudanca.md](regras/00-fluxo-de-mudanca.md) |
| Formato do historia.json | [.claude/skills/editar-testemunho/references/historia-json.md](.claude/skills/editar-testemunho/references/historia-json.md) |
| Teste | `bash testes/rodar.sh` |

## Como funciona
1. **multicam**: acha o atraso entre as câmeras pelo som (precisão de 1/16000 s) e elege o áudio mais limpo como mestre.
2. **falantes**: separa o protagonista das outras vozes (tom + distância do microfone) e marca bastidor, ditado e retake.
3. **montagem**: a história escolhida vira pedaços do áudio mestre com bordas estendidas pela energia real (não come fala).
4. **cameras**: frente/lateral + zoom por ato; todo corte troca o plano.
5. **fotos / legenda / trilha**: mural, revelação de cor na virada, moldura; legenda + destaques; trilha com clímax.
6. **render + conferencia**: um encode só, quadro exato; checklist automático.
