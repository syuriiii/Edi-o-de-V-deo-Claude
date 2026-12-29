import os
from pathlib import Path

VERSAO = "1.0.0"
CASA = Path(os.environ.get("VOICE_STUDIO_HOME", Path.home() / ".voice-studio-ai")).expanduser()
RAIZ = Path(__file__).resolve().parents[2]
OPERARIOS = RAIZ / "backend" / "workers"
DIST = RAIZ / "frontend" / "dist"
MODELOS, AMBIENTES, DADOS, LOGS = CASA / "models", CASA / "venvs", CASA / "data", CASA / "logs"
CACHE, REFERENCIAS, PROJETOS = DADOS / "cache", DADOS / "referencias", DADOS / "projetos"
TAXA = 48000                 # taxa de trabalho e de entrega (padrão de vídeo)
OCIOSO_MIN = int(os.environ.get("VOICE_STUDIO_OCIOSO_MIN", "10"))
for _p in (MODELOS, AMBIENTES, CACHE, REFERENCIAS, PROJETOS, LOGS):
    _p.mkdir(parents=True, exist_ok=True)
