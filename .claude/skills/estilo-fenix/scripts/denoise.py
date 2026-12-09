"""AI speech enhancement (DeepFilterNet3) of the clean clips' audio; video is copied untouched
and length is preserved exactly, so subtitles / prints / transitions stay in sync."""
import os as _os
SKILL = _os.path.dirname(_os.path.abspath(__file__))
PROJ = _os.environ.get('FENIX_PROJ', _os.path.expanduser('~/projetos/fenix'))
import sys, types, subprocess, os
import numpy as np, torch
# compatibility shim: deepfilternet imports a torchaudio module removed in newer versions
m = types.ModuleType('torchaudio.backend.common'); m.AudioMetaData = object
sys.modules.setdefault('torchaudio.backend', types.ModuleType('torchaudio.backend'))
sys.modules['torchaudio.backend.common'] = m
from df.enhance import init_df, enhance

torch.set_num_threads(4)
model, state, _ = init_df()          # DeepFilterNet3, 48 kHz
SR = state.sr()

def run(path, atten_lim_db=None):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-f', 'f32le', '-ac', '2', '-ar', str(SR), '-'],
                         capture_output=True).stdout
    a = np.frombuffer(raw, np.float32).reshape(-1, 2).T.copy()
    n = a.shape[1]
    x = torch.from_numpy(a.mean(0, keepdims=True))            # mono voice
    y = enhance(model, state, x, atten_lim_db=atten_lim_db).numpy()[0][:n]
    if len(y) < n: y = np.pad(y, (0, n - len(y)))
    st = np.stack([y, y], 1).astype(np.float32)
    out = path + '.df.mov'
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-i', path, '-f', 'f32le', '-ac', '2', '-ar', str(SR), '-i', '-',
                          '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'pcm_s24le', out], stdin=subprocess.PIPE)
    p.communicate(st.tobytes()); os.replace(out, path)

if __name__ == '__main__':
    lim = float(os.environ.get('ATTEN', 'nan'))
    for f in sys.argv[1:]:
        run(f, None if np.isnan(lim) else lim); print('ok', f.split('/')[-1], flush=True)
