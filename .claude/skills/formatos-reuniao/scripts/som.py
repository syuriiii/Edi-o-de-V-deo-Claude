# Pecas de som usadas nos 7 videos. Importe num script do projeto: from som import *
import numpy as np,subprocess
SR=48000
VOZ="highpass=f=85,equalizer=f=210:t=q:w=1:g=-4.5,equalizer=f=450:t=q:w=1.2:g=-2,equalizer=f=3200:t=q:w=1:g=4.5,highshelf=f=7500:g=4,agate=threshold=0.012:ratio=3:attack=5:release=180:range=0.12,acompressor=threshold=0.09:ratio=3:attack=8:release=140:makeup=2.2,deesser=i=0.3,loudnorm=I=-16:TP=-2:LRA=7"
def rd(f): return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-ac','2','-ar','48000','-f','f32le','-'],capture_output=True).stdout,np.float32).reshape(-1,2).copy()
def fit(x,d): n=int(d*SR); return np.pad(x,((0,max(0,n-len(x))),(0,0)))[:n]
def fade(x,i=0,o=0):
    if i: n=int(i*SR); x[:n]*=np.linspace(0,1,n)[:,None]**1.3
    if o: n=int(o*SR); x[-n:]*=np.linspace(1,0,n)[:,None]**1.3
    return x
def put(b,x,t,g=1): a=int(t*SR); n=min(len(x),len(b)-a); b[a:a+n]+=x[:n]*g
def env(pts,n):
    """volume em dB ao longo do tempo: [(segundo,dB),...]"""
    t=np.arange(n)/SR; return np.interp(t,[p[0] for p in pts],[10**(p[1]/20) for p in pts])[:,None].astype(np.float32)
def trata_voz(ent,sai): subprocess.run(['ffmpeg','-v','error','-y','-i',ent,'-ac','1','-af',VOZ,'-ar','48000',sai],check=True)
def ducking(v,m,livre=-1.5,baixa=-5.5):
    """musica livre a -1,5 dB; desce mais 5,5 dB (total -7) so enquanto ha voz"""
    a=np.abs(v).max(1); s=np.sqrt(np.convolve(a[::48]**2,np.ones(300)/300,'same')); D=np.clip(s/.06,0,1)[::10]; D=np.convolve(D,np.hanning(50)/np.hanning(50).sum(),'same'); D=np.interp(np.arange(len(v)),np.arange(len(D))*480,D)
    return v+m*10**((livre+baixa*D)/20)[:,None]
def emenda(m,e,volta,f=.05):
    """encurta/prolonga: no segundo e, volta 'volta' segundos (multiplo da batida) com fusao de f s"""
    n=int(f*SR); E=int(e*SR); j=E-int(volta*SR); k=np.linspace(0,1,n)[:,None]; return np.concatenate([m[:E-n],m[E-n:E]*(1-k)+m[j-n:j]*k,m[j:]])
def grava(f,x,I=-14):
    p=subprocess.run(['ffmpeg','-hide_banner','-f','f32le','-ar','48000','-ac','2','-i','-','-af','ebur128','-f','null','-'],input=x.astype(np.float32).tobytes(),capture_output=True).stderr.decode(); L=float(p.rsplit('I:',1)[1].split()[0]); x=x*10**((I-L)/20)
    subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar','48000','-ac','2','-i','-','-af','aresample=192000,alimiter=limit=0.84:level=0:attack=3:release=80,aresample=48000','-c:a','pcm_s24le',f],input=x.astype(np.float32).tobytes(),check=True); print(f,round(len(x)/SR,2),'s')
