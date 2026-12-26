# musicas que o cliente mandou: monta o trecho inteiro (entrada cantada -> base sob a fala -> refrao cantado), ja separado em voz e base
import subprocess,numpy as np,soundfile as sf,json,os
P='PROJETO_AQUI/'; R=48000; Q=P+'musica/dm_n/htdemucs/'
def le(f): return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-ac','2','-ar',str(R),'-f','f32le','-'],capture_output=True,check=True).stdout,'f4').reshape(-1,2).copy()
def porta(v,js,f=.09):   # deixa a voz passar so nas janelas js
    t=np.arange(len(v))/R; g=np.zeros(len(v))
    for a,b in js: g=np.maximum(g,np.clip((t-a)/f,0,1)*np.clip((b-t)/f,0,1))
    return (v*g[:,None]).astype('f4')
def grava(id,I,V,bpm,c,**k):
    d=P+f'musica/dm/htdemucs/{id}/'; os.makedirs(d,exist_ok=True); n=min(len(I),len(V)); sf.write(d+'no_vocals.wav',I[:n],R,subtype='FLOAT'); sf.write(d+'vocals.wav',V[:n],R,subtype='FLOAT')
    J=P+'musica/blocos.json'; B=json.load(open(J)); B[id]=dict(bpm=bpm,c=c,ok=1,pronta=1,**k); json.dump(B,open(J,'w'),indent=0); print(id,'dura',round(n/R,2),'refrao em',c)
PRE=.45   # meia batida antes, para a emenda com o bloco anterior
z=np.zeros((int(PRE*R),2),'f4')
# MEGA DANCE: a faixa corrida; base da versao completa (mais limpa), voz da versao de 30 s
V=le(Q+'md30/vocals.wav'); I=le(Q+'aud/no_vocals.wav')[int(.368*R):]; I=I[:len(V)+2*R]; V=np.concatenate([V,np.zeros((2*R,2),'f4')])
V=porta(V,[(-1,2.52),(23.2,99)]); grava('danca',np.concatenate([z,I]),np.concatenate([z,V]),75.0,round(24.0+PRE,4),entra=4.2)
# MEGA HELP: 32 tempos (12,632 s) x2 + a frase "falta alguma peca que alguem me diz"
v=le(Q+'mh30/vocals.wav'); b=le(Q+'mh30/no_vocals.wav'); L=32*60/152; n=int(L*R); x=int(.03*R)
def volta(y,k,fim):   # emenda na batida
    o=np.zeros((int((k*L+fim)*R)+R,2),'f4')
    for i in range(k+1):
        q=y[:n+x].copy() if i<k else y[:int(fim*R)].copy(); 
        if i: q[:x]*=np.linspace(0,1,x)[:,None]
        if i<k: q[-x:]*=np.linspace(1,0,x)[:,None]
        o[int(round(i*L*R)):int(round(i*L*R))+len(q)]+=q
    return o
I=volta(b,2,15.2); V=volta(v,2,15.2); V=porta(V,[(-1,5.40),(2*L+5.36,2*L+15.15)]); grava('ajuda',np.concatenate([z,I]),np.concatenate([z,V]),76.0,round(2*L+L/2+PRE,4))
