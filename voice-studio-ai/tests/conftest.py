import os
import sys
import tempfile
from pathlib import Path

# casa separada: os testes nunca tocam nas vozes e nos projetos de verdade
os.environ["VOICE_STUDIO_HOME"] = tempfile.mkdtemp(prefix="vsa-teste-")
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "backend"))
