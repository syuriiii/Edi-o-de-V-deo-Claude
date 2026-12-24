"""Melhora voz gravada no celular: tira ruído (DeepFilterNet3), corta grave de mesa, tira caixa, dá presença, controla S,
comprime e normaliza. uso: melhorar_voz.py entrada saida.wav [limite_dB=24]. Duração idêntica (não perde a sincronia)."""
import sys, types, subprocess, numpy as np, torch
m = types.ModuleType('torchaudio.backend.common'); m.AudioMetaData = object
sys.modules.setdefault('torchaudio.backend', types.ModuleType('torchaudio.backend')); sys.modules['torchaudio.backend.common'] = m
from df.enhance import init_df, enhance
mod, st, _ = init_df(log_level='ERROR'); SR = st.sr()
a = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', sys.argv[1], '-f', 'f32le', '-ac', '1', '-ar', str(SR), '-'], capture_output=True, check=True).stdout, 'float32').copy(); n = len(a)
a *= .5/max(1e-6, abs(a).max())
y = enhance(mod, st, torch.from_numpy(a)[None], atten_lim_db=float(sys.argv[3]) if len(sys.argv) > 3 else 24).numpy()[0][:n]; y = np.pad(y, (0, n-len(y)))
F = 'highpass=f=75,equalizer=f=170:t=q:w=1:g=2,equalizer=f=380:t=q:w=1.2:g=-2.5,equalizer=f=3200:t=q:w=1.1:g=2.5,treble=g=2:f=9000,deesser=i=.35:m=.5:f=.5,acompressor=threshold=-26dB:ratio=3:attack=8:release=140:makeup=4,acompressor=threshold=-14dB:ratio=4:attack=2:release=60,loudnorm=I=-16:TP=-2:LRA=6,aresample=48000'
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ac', '1', '-ar', str(SR), '-i', '-', '-af', F, '-c:a', 'pcm_s16le', sys.argv[2]], input=y.astype('float32').tobytes(), check=True)
