"""Mix: voz -14 LUFS, música CLARAMENTE audível (padrão 9 dB abaixo da voz, sem ducking), efeitos em cada entrada.
uso: mixar.py mix.json saida.wav  -> {"dur":15.2,"voz":"v.wav","voz_ini":0,"musica":"m.wav","musica_abaixo_db":9,"sons":[[t,"whoosh.mp3",db],...]}"""
import sys, json, subprocess, os, re, numpy as np
j = json.load(open(sys.argv[1])); SR = 48000; N = int(j['dur']*SR); AS = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'assets', 'sons')
def le(p):
    p = p if os.path.exists(p) else os.path.join(AS, p)
    return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-f', 'f32le', '-ac', '2', '-ar', str(SR), '-'], capture_output=True, check=True).stdout, 'float32').reshape(-1, 2).copy()
def lufs(x):
    e = subprocess.run(['ffmpeg', '-hide_banner', '-f', 'f32le', '-ac', '2', '-ar', str(SR), '-i', '-', '-af', 'ebur128', '-f', 'null', '-'], input=x.astype('float32').tobytes(), capture_output=True).stderr.decode()
    return float(re.findall(r'I:\s+(-?[\d.]+) LUFS', e)[-1])
mix = np.zeros((N, 2), 'float32')
def poe(x, t, db=0):
    i = int(t*SR); x = x[:max(0, N-i)]; mix[i:i+len(x)] += x*10**(db/20)
v = le(j['voz']); poe(v, j.get('voz_ini', 0), -14-lufs(v))
if j.get('musica'):
    m = le(j['musica'])[:N]; f = int(.35*SR); m[-f:] *= np.linspace(1, 0, f)[:, None]; poe(m, 0, -14-j.get('musica_abaixo_db', 9)-lufs(m))
for t, s, db in j['sons']:
    x = le(s); x = x/max(1e-6, abs(x).max()); poe(x, t, db)
mix *= 10**((-14-lufs(mix))/20); y = np.tanh(mix*1.02/.89)*.89   # limitador macio
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ac', '2', '-ar', str(SR), '-i', '-', '-c:a', 'pcm_s16le', sys.argv[2]], input=y.astype('float32').tobytes(), check=True); print('mix', lufs(y), 'LUFS pico', abs(y).max())
