# mixar.py saida.wav -> mixagem inteira a partir de out/mix.json (voz na frente, trilha por cena com abaixamento sob a fala, efeitos)
import json,sys,numpy as np,soundfile as sf,subprocess
from scipy.signal import butter,sosfilt,resample_poly
R='/root/projetos/retro-fju/remotion/';M=json.load(open(R+'out/mix.json'));SR=48000;FQ=1600;T=M['T']*FQ
def le(p):
    x,s=sf.read(p,always_2d=True)
    if s!=SR:x=resample_poly(x,SR,s,axis=0)
    return np.repeat(x,2,1) if x.shape[1]==1 else x[:,:2]
db=lambda v:10**(v/20)
voz=np.zeros((T,2));fala=np.zeros(T)
for v in M['voz']:
    x=le(R+f"public/voz/{v['b']}.wav")[v['de']*FQ:v['ate']*FQ].copy();a=v['em']*FQ;k=np.linspace(0,1,240)[:,None]
    if v['de']>0:x[:240]*=k
    x[-240:]*=k[::-1];voz[a:a+len(x)]+=x;fala[a:a+len(x)]=1
# compressão leve da voz + presença
env=np.sqrt(np.convolve((voz[:,0]**2),np.ones(1200)/1200,'same'))+1e-6;L=20*np.log10(env);g=-np.maximum(0,L+17)*.35;g=np.convolve(g,np.ones(960)/960,'same');voz*=db(g+2.5)[:,None]
hp=butter(2,85,'high',fs=SR,output='sos');voz=sosfilt(hp,voz,axis=0);pr=sosfilt(butter(1,[2500,6000],'band',fs=SR,output='sos'),voz,axis=0);voz=voz+.22*pr
# envelope do abaixamento: desce em 0,2 s, volta em 0,5 s
dk=np.zeros(T//160);f=fala[::160];y=0
for i in range(len(dk)):
    j=f[min(len(f)-1,i+50)] if i<len(f) else 0;t=max(f[i],j);y+=(t-y)*(.06 if t>y else .018);dk[i]=y
dk=np.interp(np.arange(T),np.arange(len(dk))*160,dk)
CHEIA,SOB=float(sys.argv[2]) if len(sys.argv)>2 else -3,float(sys.argv[3]) if len(sys.argv)>3 else -11.5
mus=np.zeros((T,2));U=M['mus']
for i,m in enumerate(U):
    x=le(R+f"public/mus/{m['m']}.wav");a=m['em']*FQ;z=(U[i+1]['em']*FQ if i+1<len(U) else T);fi=0 if i==0 else 9600;fo=14400 if i+1<len(U) else 0;a0=a-fi//2;n=z-a0+fo;n=min(n,T-a0)
    if len(x)<n:print('trilha curta',m['m'],len(x)/SR,n/SR);x=np.concatenate([x]*(n//len(x)+1))
    x=x[:n].copy()*m.get('g',1)
    if fi:x[:fi]*=np.linspace(0,1,fi)[:,None]
    if fo:x[-fo:]*=np.cos(np.linspace(0,np.pi/2,fo))[:,None]
    mus[a0:a0+n]+=x
k=np.ones(T);k[-36*FQ:]=np.interp(np.arange(36*FQ),[0,28*FQ,36*FQ],[1,0,0]);mus*=(db(CHEIA+(SOB-CHEIA)*dk)*k)[:,None]
sfx=np.zeros((T,2));C={}
for c in M['cenas']:
    d=(c['fim']-c['ini'])/30;L=[tuple(s) for s in c['som']]
    if c['sai']:L.append((d-.2,'passa',.45) if c['sai']!='chiado' else (d-.08,'chiado',.4))
    for t,n,v in L:
        if n not in C:C[n]=le(R+f'public/sfx/{n}.wav')
        a=max(0,round((c['ini']/30+t)*SR));x=C[n][:min(6*SR,T-a)].copy()*v;fim=c['fim']*FQ-a
        if n in('galera','mar','passos','agua','chuva','risos','vortice','cortina','onda','queda','real_tv','real_fita'):
            q=np.arange(len(x));x*=(np.interp(q,[0,9600 if n!='passos' else 1],[0,1])*np.interp(q,[fim-6000,fim+9000],[1,0]))[:,None]
        sfx[a:a+len(x)]+=x*(1-.68*dk[a:a+len(x)])[:,None]
o=voz*1.0+mus+sfx*.8
sf.write('/tmp/mix_b.wav',o*.5,SR,subtype='FLOAT')
r=subprocess.run(['ffmpeg','-hide_banner','-i','/tmp/mix_b.wav','-af','loudnorm=print_format=json','-f','null','-'],capture_output=True,text=True).stderr;i=float(json.loads(r[r.rindex('{'):])['input_i'])
subprocess.run(['ffmpeg','-v','error','-y','-i','/tmp/mix_b.wav','-af',f'volume={-14-i}dB,aresample=192000,alimiter=limit=0.84:attack=3:release=80:level=0,aresample=48000','-c:a','pcm_s24le',sys.argv[1]],check=True)
# medição: voz x (música+efeitos) enquanto se fala, por bloco
rms=lambda x:10*np.log10((x**2).mean()+1e-12)
for v in M['voz']:
    a,z=v['em']*FQ,(v['em']+v['ate']-v['de'])*FQ;V=voz[a:z,0];q=np.sqrt(np.convolve(V**2,np.ones(2400)/2400,'same'));s=q>db(-32);print(v['b'],v['de'],'voz %.1f'%rms(V[s]),'música %.1f'%rms(mus[a:z][s]),'efeitos %.1f'%rms(sfx[a:z][s]*.8),'-> voz acima %.1f dB'%(rms(V[s])-rms((mus+sfx*.8)[a:z][s])))
s=dk<.1;print('trechos sem fala: música %.1f'%rms(mus[s]))
