"""Narração de rascunho em PT-BR (Piper Faber, local e grátis). uso: voz.py frases.json voz.wav -> [["frase", pausa_depois_s], ...]
Escreva números por extenso. Para entrega, prefira a voz gravada do cliente."""
import sys, json, os, numpy as np, soundfile as sf
try: from piper_tts import PiperVoice, SynthesisConfig
except ImportError: from piper import PiperVoice, SynthesisConfig
v = PiperVoice.load(os.environ.get('VOX_MODELOS', os.path.expanduser('~/.cache/vox'))+'/pt_BR-faber-medium.onnx'); sr = v.config.sample_rate; o = []; t = 0
for f, g in json.load(open(sys.argv[1])):
    a = np.concatenate([c.audio_float_array for c in v.synthesize(f, SynthesisConfig(length_scale=1.0))]); z = np.where(abs(a) > .01)[0]; a = a[max(0, z[0]-500):z[-1]+1500]
    print(f'{t:6.2f}  {f}'); o += [a, np.zeros(int(g*sr), 'float32')]; t += len(a)/sr+g
x = np.concatenate(o); sf.write(sys.argv[2], x/abs(x).max()*.9, sr)
