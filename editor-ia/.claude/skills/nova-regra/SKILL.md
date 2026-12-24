---
name: nova-regra
description: Registra um pedido ou aprovação de estilo do cliente/usuário ("sempre assim", "ficou bom", "não gostei de X", "muda o padrão") no lugar único certo (perfil, regra, skill ou código), com CHANGELOG, teste e commit. Use sempre que uma preferência deva valer para as próximas edições.
---

# Nova regra

Siga `regras/00-fluxo-de-mudanca.md` à risca:
1. Classifique (número → `perfis/`; critério → skill; gosto fixo → `regras/`; comportamento → `edicao/`).
2. `grep -rn` o assunto. Existe? Altere lá. Nunca duplique.
3. Mude, anote 1 linha no `CHANGELOG.md` com as palavras do cliente entre aspas.
4. `bash testes/rodar.sh` → verde.
5. Commit em português no imperativo + push.
Vale só para este projeto? Então vai no `historia.json` do projeto, não no padrão.
