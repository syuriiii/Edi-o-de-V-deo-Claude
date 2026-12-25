# respiros nas viradas + tempos novos das palavras + legendas
import json,subprocess,numpy as np,soundfile as sf
subprocess.run('ffmpeg -y -v error -i audio/voz.mp3 -ar 48000 -ac 1 audio/voz0.wav',shell=True,check=True)
x,sr=sf.read('audio/voz0.wav');LEAD=.35;P=[(22.20,.25),(42.24,.80),(55.40,.45)]
out=[np.zeros(int(LEAD*sr))];a=0
def fade(s):
    n=int(.012*sr);s=s.copy();s[:n]*=np.linspace(0,1,n);s[-n:]*=np.linspace(1,0,n);return s
for t,d in P:
    # corta no ponto mais silencioso perto de t
    i=int(t*sr);w=int(.02*sr);best=min(range(i-int(.12*sr),i+int(.12*sr),w//2),key=lambda k:(x[k:k+w]**2).mean());print('corte',best/sr,20*np.log10(np.sqrt((x[best:best+w]**2).mean())+1e-9))
    out+= [fade(x[a:best]),np.zeros(int(d*sr))];a=best
out.append(fade(x[a:]));y=np.concatenate(out);END=LEAD+58.45+sum(d for _,d in P);DUR=round((END+2.3)*30)/30
y=np.concatenate([y,np.zeros(max(0,int(DUR*sr)-len(y)))])[:int(DUR*sr)];sf.write('voz.wav',y,sr)
V=lambda t:t+LEAD+sum(d for p,d in P if t>p)
W=[]
for a,b,w in json.load(open('audio/palavras_ok.json')):
    if w.startswith('-'):W[-1][1]=b;W[-1][2]+=w
    else:W.append([a,b,w])
G='''Você não precisa|destruir uma casa
para transformá-la|em ruínas.
*Basta parar|de cuidar dela.
Primeiro, aparece
uma pequena|rachadura.
Depois,|uma goteira.
A poeira começa
a ocupar|os móveis.
E aquele lugar,
que um dia foi|tão bonito,
aos poucos se torna|irreconhecível.
O curioso é que
ninguém precisou|destruí-lo.
Algo parecido aconteceu|com um jovem.
Ele não acordou|numa manhã
decidido a|abandonar a Deus.
Apenas começou|a adiar
algumas coisas.
*Cinco minutos|de oração.
*Um capítulo|da Bíblia.
*Um domingo|na FJU.
Sempre havia uma
próxima|oportunidade.
Até que um dia|percebeu
o quanto sua|vida espiritual
havia mudado.
Mas existe algo|interessante
sobre uma casa|abandonada.
Mesmo depois de anos,
alguém pode|abrir suas janelas,
retirar a poeira
e começar a|reconstruí-la.
Talvez hoje|seja o dia
de abrir|essas janelas.
*Deus ainda pode
*fazer morada|em você.'''.split('\n')
import re
n=lambda s:re.sub(r'[^\wÀ-ú-]','',s).lower()
R=open('roteiro.txt').read().split();cap=[];i=0
for g in G:
    big=g[0]=='*';L=[]
    for l in g.lstrip('*').split('|'):
        q=[]
        for w in l.split():
            assert n(w)==n(W[i][2]),(w,W[i]);assert w==R[i],(w,R[i]);q.append(dict(w=w,t=round(V(W[i][0]+.001),3),e=round(V(W[i][1]),3)));i+=1
        L.append(q)
    cap.append(dict(big=big,lines=L,a=L[0][0]['t']-.06,e=L[-1][-1]['e']))
assert i==len(W)==len(R),(i,len(W),len(R))
for k,c in enumerate(cap):
    nx=cap[k+1]['a'] if k+1<len(cap) else DUR
    c['b']=min(nx,c['e']+.2)
cap[-1]['b']=DUR+1
json.dump(dict(dur=DUR,lead=LEAD,pausas=P,caps=cap),open('motor/tempo.json','w'),ensure_ascii=False)
print('ok',len(cap),'legendas; duração',DUR,'fala termina',END)
