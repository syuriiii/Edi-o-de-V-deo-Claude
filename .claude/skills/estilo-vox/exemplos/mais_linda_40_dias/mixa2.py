import json,re,subprocess,numpy as np,soundfile as sf
from scipy.ndimage import maximum_filter1d,uniform_filter1d
SR=48000; j=json.load(open('mix2.json')); N=int(j['dur']*SR); AS='/home/user/Edi-o-de-V-deo-Claude/.claude/skills/estilo-vox/assets/sons/'
def le(p): return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',p if '/' in p or p.endswith('.wav') else AS+p,'-f','f32le','-ac','2','-ar',str(SR),'-'],capture_output=True,check=True).stdout,'float32').reshape(-1,2).copy()
def lufs(x): return float(re.findall(r'I:\s+(-?[\d.]+) LUFS',subprocess.run(['ffmpeg','-hide_banner','-f','f32le','-ac','2','-ar',str(SR),'-i','-','-af','ebur128','-f','null','-'],input=x.astype('float32').tobytes(),capture_output=True).stderr.decode())[-1])
def poe(b,x,t,db=0): i=int(t*SR); x=x[:max(0,N-i)]; b[i:i+len(x)]+=x*10**(db/20)
z=lambda: np.zeros((N,2),'float32'); V,M,F=z(),z(),z()
v=le(j['voz']); poe(V,v,j['voz_ini'],-14-lufs(v))
m=le(j['musica'])[:N]; f=int(.5*SR); m[-f:]*=np.linspace(1,0,f)[:,None]; k=np.arange(len(m))/SR; m*=10**(np.interp(k,[0,14.5,17.4,19],[3,3,0,-.5])/20)[:,None]; poe(M,m,0,-14-j['musica_abaixo_db']-lufs(m))   # começo da faixa é mais fraco: sobe até a virada
for t,s,db in j['sons']: x=le(s); poe(F,x/max(1e-6,abs(x).max()),t,db)
e=np.sqrt(uniform_filter1d((V**2).mean(1).astype('float64'),int(.03*SR)).clip(0)); fala=(maximum_filter1d(e,int(.45*SR))>10**(-36/20)).astype('float32'); fala=uniform_filter1d(fala,int(.22*SR))
M*=10**(-3.5*fala/20)[:,None]; F*=10**(-np.interp(np.arange(N)/SR,[0,17,20],[3,4,6])*fala/20)[:,None]
db=lambda x:20*np.log10(np.sqrt((x**2).mean())+1e-9)
for a,b in ((0,2.98),(3.56,5.2),(5.9,9.7),(10.34,12.9),(13.5,16.4),(17.25,19.9),(20.38,23.1),(23.6,25.4)):
    q=slice(int((a+.3)*SR),int((b+.3)*SR)); print(f'{a:6.2f} voz {db(V[q]):.1f} musica {db(V[q])-db(M[q]):.1f} abaixo, efeitos {db(V[q])-db(F[q]):.1f} abaixo, tudo {db(V[q])-db((M+F)[q]):.1f}')
y=V+M+F; y*=10**((-13.7-lufs(y))/20); y=np.tanh(y*1.02/.86)*.86; print('final',lufs(y),abs(y).max()); sf.write('mix2.wav',y,SR,subtype='PCM_16')
