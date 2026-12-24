import json,numpy as np,wave,subprocess
SR=48000;D=json.load(open('rm/src/dados.json'));N=D['total']*1600
def ld(f): return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-ac','2','-ar','48000','-f','f32le','-'],capture_output=True).stdout,np.float32).reshape(-1,2)
v=ld('base/voz.wav')[:N];v=np.pad(v,((0,N-len(v)),(0,0)))
m=ld('musica.mp3'); r=np.sqrt((m[:len(m)//480*480].reshape(-1,960)**2).mean(1)); fim=(np.where(r>.02)[0][-1]+1)*480
ini=max(0,fim-N+int(.6*SR)); mu=m[ini:ini+N]; mu=np.pad(mu,((0,N-len(mu)),(0,0))); print('música entra em %.1fs'%(ini/SR))
# ducking: sobe nas passagens sem fala (vinheta, transições, final)
h=1600;e=np.abs(v[:,0]).reshape(-1,h).max(1); at=(e>.02).astype(float)
fala=np.array([at[max(0,i-9):i+16].max() for i in range(len(at))]); g=np.where(fala>0,-17.5,-8.0)
for i in range(1,len(g)): g[i]=g[i-1]+np.clip(g[i]-g[i-1],-1.4,.6)
gg=np.interp(np.arange(N),np.arange(len(g))*h,g); fd=np.ones(N); fd[-int(.8*SR):]=np.linspace(1,0,int(.8*SR)); mu=mu*(10**(gg/20)*fd)[:,None]
s=np.zeros((N,2),np.float32)
import os
SK=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..')  # sons já guardados nas skills serenari e rb
def som(n):
    for d in ('estilo-serenari','estilo-rb'):
        p=f'{SK}/{d}/assets/sons/{n}.mp3'
        if os.path.exists(p): return p
    raise SystemExit('som não encontrado: '+n)
def fx(n,t,db):
    x=ld(som(n)); x=x/max(1e-6,np.abs(x).max())*10**(db/20); o=max(0,int(t*SR)); x=x[:N-o]; s[o:o+len(x)]+=x
for t in D['trans']: fx('whoosh',t/30-.42,-15)
for i,q in enumerate(D['H']):
    if q['tipo']=='titulo': fx(['sobe_1','sobe_2','sobe_3'][i%3],q['a']-.05,-22)
    elif q['tipo']=='serie': fx('swoosh_up',q['a']-.05,-18); fx('brilho_%d'%(i%3+1),q['a']+.45,-24)
    else: fx('swoosh_up',q['a']-.05,-18)
    if q['tipo']=='site':
        for k in range(8): fx('pop',q['dig']+k*.11,-30)
    
V=[x for x in D['segs'] if x['sec'] in('vinheta','fim')]
for x in V: fx('brilho_1',x['t0']/30+.35,-18)
y=v*1.0+mu+s
w=wave.open('base/mix_pre.wav','w');w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes((np.clip(y,-1,1)*32767).astype('<i2').tobytes());w.close()
for n,x in (('voz',v),('mus',mu)):
    k=fala.repeat(h)>0; print(n,'na fala %.1f dB'%(20*np.log10(np.sqrt((x[k]**2).mean()))))
j=subprocess.run(['ffmpeg','-hide_banner','-i','base/mix_pre.wav','-af','loudnorm=I=-14:TP=-1.5:LRA=8:print_format=json','-f','null','-'],capture_output=True,text=True).stderr; j=json.loads(j[j.rindex('{'):])
subprocess.run(['ffmpeg','-v','error','-y','-i','base/mix_pre.wav','-af',f"loudnorm=I=-14:TP=-1.5:LRA=8:measured_I={j['input_i']}:measured_TP={j['input_tp']}:measured_LRA={j['input_lra']}:measured_thresh={j['input_thresh']}:offset={j['target_offset']}",'-ar','48000','base/mix.wav'],check=True)
