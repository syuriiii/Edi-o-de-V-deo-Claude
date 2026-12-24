import json,wave,numpy as np
# rodar dentro da pasta do projeto. Lê cortes.json (formato em exemplos/cortes.json) e grava trabalho/plano.json
J=json.load(open('cortes.json'));C=[(c['src'],c['ini'],c['fim'],c['cam'],c['sec']) for c in J['cortes']];ABRE=J.get('vinheta_depois_de')
SR=48000;FPS=30
def rd(n):
    w=wave.open(f'limpo/{n}.wav');return np.frombuffer(w.readframes(w.getnframes()),'<i2').astype(np.float32)/32768
A={n:rd(n) for n in {c[0] for c in C}}
def rms(x,h=480):
    m=len(x)//h;return np.sqrt((x[:m*h].reshape(m,h)**2).mean(1)+1e-10)   # 10 ms
E={n:20*np.log10(rms(x)) for n,x in A.items()}
def pal(n): return json.load(open(f'trabalho/{n}.json'))['palavras']
segs=[]
for i,(n,a,b,cam,sec) in enumerate(C):
    e=E[n]; T=np.percentile(e,95)-32
    W=pal(n); prox=[w['ini'] for w in W if w['ini']>=b-0.02]; ant=[w['fim'] for w in W if w['fim']<=a+0.02]
    # início: 1o som depois de a-0.15, com folga de 60 ms; fim: último som antes do próximo
    lo=max(0,a-0.18); hi=min(len(e)/100-.01,b+0.28,(prox[0]+0.03) if prox else 1e9)
    k0,k1=int(lo*100),int(hi*100)
    j=int(np.argmin(e[k0:int(a*100)+6]))+k0 if a>0.05 else 0
    v=[k for k in range(j,k1) if e[k]>T]
    ini=max(0,(v[0]-7)/100); 
    q=max(int(b*100)-12,0); m=int(np.argmin(e[q:k1]))+q if k1>q else k1
    vv=[k for k in range(j,m) if e[k]>T]; fim=min((vv[-1]+12)/100,hi+.1)
    # pausas internas > 0.42 s viram ~0.24 s
    parts=[];st=ini;k=v[0];last=v[0]
    for k in vv:
        if k-last>42:
            parts.append((st,(last+13)/100)); st=(k-11)/100
        last=k
    parts.append((st,fim))
    for p,(x,y) in enumerate(parts): segs.append(dict(src=n,ini=x,fim=y,cam=cam,sec=sec,clip=i,p=p))
# cortes vizinhos no mesmo take: emenda no ponto mais silencioso, sem repetir áudio
for x,y in zip(segs,segs[1:]):
    if x['src']==y['src'] and 0<x['fim']-y['ini']<1:
        k0,k1=int(y['ini']*100),int(x['fim']*100)+1; m=(k0+int(np.argmin(E[x['src']][k0:k1])))/100; x['fim']=m; y['ini']=m
# ajuste fino à mão: [src,'i' ou 'f',tempo que o plano achou,tempo certo]
HARD={(n,c,v):nv for n,c,v,nv in J.get('ajustes',[])}
for s in segs:
    for k,c in (('ini','i'),('fim','f')):
        for (n,cc,v),nv in HARD.items():
            if n==s['src'] and cc==c and abs(s[k]-v)<.03: s[k]=nv; print('hard',n,nv)
# folgas entre seções (transição) + vinheta e cartela final
out=[];t=0
for k,s in enumerate(segs):
    s['id']=f"{s['clip']}" if s['p']==0 else f"{s['clip']}.{s['p']}"
    new=k==0 or segs[k-1]['sec']!=s['sec']; end=k==len(segs)-1 or segs[k+1]['sec']!=s['sec']
    h=0.27 if new and k else 0; h=min(h,s['ini']); tl=0.30 if end else 0; dmax=len(A[s['src']])/SR
    tl=min(tl,max(0,dmax-0.05-s['fim']))
    nf=round((s['fim']-s['ini']+h+tl)*FPS); s.update(t0=t,nf=nf,vini=s['ini']-h,h=h,tl=tl); t+=nf; out.append(s)
    if end and s['sec']==ABRE: out.append(dict(src='VINHETA',t0=t,nf=72,sec='vinheta'));t+=72
out.append(dict(src='FIM',t0=t,nf=150,sec='fim'));t+=150
json.dump(dict(total=t,segs=out),open('trabalho/plano.json','w'),indent=0)
print('total %.1fs'%(t/FPS),len(out)); 
for s in out: print(s.get('id','-'),s['src'],s['sec'],'%.2f'%(s['t0']/30),*( ['%.2f-%.2f'%(s['ini'],s['fim'])] if 'ini' in s else []),sep=' ',end=' | ')
