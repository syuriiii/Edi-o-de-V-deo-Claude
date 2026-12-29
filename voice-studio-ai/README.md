# Voice Studio AI

Estúdio de vozes em português do Brasil que roda no seu computador, com modelos gratuitos. Narração, vozes originais, clonagem autorizada, diálogos, lote e projetos com áudio por cena, legenda SRT e tempos reais para a edição.

## Abrir

Precisa de **FFmpeg** e **uv** (os dois gratuitos).

| Sistema | Antes | Abrir |
|---|---|---|
| Windows 10/11 | `winget install Gyan.FFmpeg astral-sh.uv` | duplo clique em `iniciar.bat` |
| macOS | `brew install ffmpeg uv` | `./iniciar.sh` |
| Linux | `sudo apt install ffmpeg` | `./iniciar.sh` |

O navegador abre em `http://127.0.0.1:8765`. Na primeira vez, vá em **Modelos** e instale o Kokoro (voz) e o Whisper (confere a fala e sincroniza a legenda). Cada cartão mostra licença, tamanho, memória e se roda na sua máquina antes de baixar.

Testado no Ubuntu 24.04 sem placa de vídeo. O `iniciar.bat`, o macOS e a aceleração por placa NVIDIA ou Apple foram escritos, mas ainda não testados.

## Onde ficam as coisas

Tudo em `~/.voice-studio-ai` (mude com a variável `VOICE_STUDIO_HOME`): `models/` pesos, `venvs/` um ambiente isolado por família de modelo, `data/` vozes, projetos e histórico, `logs/`. Para fazer cópia de segurança, copie `data/`. Para desinstalar, apague a pasta.

## Como funciona

```
frontend/   React; o dist/ já vem compilado, não precisa de Node
backend/vsa/       FastAPI: catálogo, instalador, fila, texto, emoção, áudio, legenda, projetos
backend/workers/   um adaptador por modelo, cada um em processo e ambiente próprios
tests/      testes automáticos e testes com geração real
```

- O modelo parado há 10 minutos fecha sozinho e devolve a memória. Antes de abrir outro, o estúdio fecha o que for preciso para caber.
- O mesmo pedido (texto, voz, ajustes e semente) reaproveita o áudio pronto.
- A tela só mostra os controles que o modelo tem. A **velocidade no tratamento** é do FFmpeg, não do modelo.
- O servidor só aceita conexões do próprio computador. Só o Edge TTS envia texto para fora, e ele nunca é escolhido sozinho sem você permitir.

**Novo modelo:** crie `backend/workers/<nome>_worker.py` com `carregar` e `gerar`, e uma entrada em `backend/vsa/catalogo.py` com licença, controles e arquivos.

## Testar

```bash
PY=~/.voice-studio-ai/venvs/app/bin/python
uv pip install --python $PY pytest httpx
$PY -m pytest tests                 # texto, legenda, áudio, API; não usa modelo
$PY tests/teste_projeto.py          # instala, gera, monta, confere ZIP e sincronização
$PY tests/teste_real.py             # mesmo roteiro em todos os modelos instalados
```

Os dois últimos precisam do estúdio aberto. Resultados e escolha de modelo: [`modelos.md`](../.claude/skills/voice-studio-ai/references/modelos.md). O que foi pesquisado e as licenças: [`AUDITORIA.md`](AUDITORIA.md).
