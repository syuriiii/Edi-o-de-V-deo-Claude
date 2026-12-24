"""python limpar_voz.py <entrada.wav 48k mono> <saida.wav>  -> MossFormer2 48 kHz (github.com/modelscope/ClearerVoice-Studio)
Rode com o python do ambiente que a skill tratamento-voz instala (~/.venvs/clearvoice/bin/python)."""
import sys
from clearvoice import ClearVoice
c=ClearVoice(task='speech_enhancement',model_names=['MossFormer2_SE_48K'])
c.write(c(input_path=sys.argv[1],online_write=False),output_path=sys.argv[2])
