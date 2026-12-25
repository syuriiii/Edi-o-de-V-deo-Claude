import cv2,numpy as np,json
from scipy import ndimage as nd
A=cv2.imread('../arte.png').astype(np.float32); H,W=A.shape[:2]
bgm=cv2.morphologyEx(A.astype(np.uint8),cv2.MORPH_OPEN,np.ones((61,61),np.uint8)).astype(np.float32)
d=(A-bgm).max(2); m=d>70; l,k=nd.label(m,np.ones((3,3))); ob=nd.find_objects(l); sz=nd.sum(m,l,range(1,k+1))
C=[]
for i in range(k):
    if sz[i]<6: continue
    y,x=ob[i]; C.append(dict(ids=[i+1],x0=x.start,x1=x.stop,y0=y.start,y1=y.stop))
def linha(c):
    y=(c['y0']+c['y1'])/2
    for n,a,b in (('l1',225,310),('l2',320,499.5),('l3',499,712),('l4',713,792),('l5',805,867),('l6',868,1020),('logo',1200,1448)):
        if n=='l3' and c['y0']<495: continue
        if a<=y<=b and not(n=='l2' and c['y0']>=495): return n
    return '?'
for c in C:c['l']=linha(c)
# junta pingo/acento a letra de baixo (textos) e tudo que se sobrepoe na vertical
for ln in ('l1','l2','l3','l4','l5','l6'):
    g=[c for c in C if c['l']==ln]; g.sort(key=lambda c:-(c['y1']-c['y0'])*(c['x1']-c['x0']))
    for c in g:
        if c.get('dead'): continue
        for e in g:
            if e is c or e.get('dead'): continue
            ov=min(c['x1'],e['x1'])-max(c['x0'],e['x0'])
            if ov>.6*(e['x1']-e['x0']) and e['y1']<=c['y0']+6 and (e['x1']-e['x0'])<60:
                c['ids']+=e['ids']; e['dead']=1
                for q,f in (('x0',min),('y0',min),('x1',max),('y1',max)): c[q]=f(c[q],e[q])
C=[c for c in C if not c.get('dead')]
S=4; out=[]
fgmask=nd.binary_dilation(m,iterations=2)
for c in C:
    p=5; x0,y0,x1,y1=max(c['x0']-p,0),max(c['y0']-p,0),min(c['x1']+p,W),min(c['y1']+p,H)
    me=nd.binary_dilation(np.isin(l[y0:y1,x0:x1],c['ids']),iterations=2)&~(nd.binary_dilation((l[y0:y1,x0:x1]>0)&~np.isin(l[y0:y1,x0:x1],c['ids']),iterations=1))
    a=A[y0:y1,x0:x1]; b=bgm[y0:y1,x0:x1]; v=(a-b).max(2)*me
    core=np.isin(l[y0:y1,x0:x1],c['ids'])
    if c['l']=='logo': fg=cv2.dilate(v,np.ones((5,5))); fg=np.maximum(cv2.GaussianBlur(fg,(0,0),2),60)
    else: fg=np.full_like(v,np.percentile(v[core],80))
    al=np.clip(v/fg,0,1)
    u=cv2.resize(al,None,fx=S,fy=S,interpolation=cv2.INTER_CUBIC); u=cv2.GaussianBlur(u,(0,0),1.1); t=np.clip((u-.5)/.22+.5,0,1); al4=t*t*(3-2*t)
    if c['l']=='logo' and c['x0']<360: v=nd.binary_fill_holes(core).astype(np.float32); u=cv2.GaussianBlur(cv2.resize(cv2.GaussianBlur(v,(0,0),.7),None,fx=S,fy=S,interpolation=cv2.INTER_CUBIC),(0,0),1.1); t=np.clip((u-.5)/.22+.5,0,1); al4=t*t*(3-2*t); fg=np.ones_like(v)
    # cor: espalha a cor do miolo para fora
    nuc=(v/fg>.85)&core
    if nuc.sum()<4:nuc=core
    ii=nd.distance_transform_edt(~nuc,return_distances=False,return_indices=True); col=a[ii[0],ii[1]]; col=col if c['x0']<360 and c['l']=='logo' else cv2.GaussianBlur(col,(0,0),.8); col4=cv2.resize(col,None,fx=S,fy=S,interpolation=cv2.INTER_CUBIC)
    n=f"{len(out):03d}"; cv2.imwrite(f'../letras/{n}.png',np.dstack([col4.clip(0,255),al4*255]).astype(np.uint8))
    out.append(dict(n=n,l=c['l'],cx=(x0+x1)/2,cy=(y0+y1)/2,x0=c['x0'],x1=c['x1'],y0=c['y0'],y1=c['y1']))
json.dump(out,open('../letras/letras.json','w'))
from collections import Counter; print(Counter(o['l'] for o in out))
for ln in ('l1','l2','l3','l4','l5','l6'): print(ln,[(o['n'],o['x0'],o['x1']) for o in sorted([o for o in out if o['l']==ln],key=lambda o:o['x0'])])
print([o for o in out if o['l'] in('?',)], [(o['n'],o['x0'],o['x1'],o['y0'],o['y1']) for o in out if o['l']=='logo'])
# fundo limpo 1080x1920
mk=nd.binary_dilation(m,iterations=15)
q=8; sk=cv2.resize(mk.astype(np.float32),(W//q,H//q),interpolation=cv2.INTER_AREA)>.02
ww=(~mk).astype(np.float32); sm=cv2.resize(A*ww[...,None],(W//q,H//q),interpolation=cv2.INTER_AREA)/np.maximum(cv2.resize(ww,(W//q,H//q),interpolation=cv2.INTER_AREA),1e-3)[...,None]
wgt=(~sk).astype(np.float32); f0=cv2.GaussianBlur(sm*wgt[...,None],(0,0),12)/(cv2.GaussianBlur(wgt,(0,0),12)[...,None]+1e-6)
sm=np.where(sk[...,None],f0,sm)
for _ in range(6000):
    P_=np.pad(sm,((1,1),(1,1),(0,0)),'edge'); av=(P_[:-2,1:-1]+P_[2:,1:-1]+P_[1:-1,:-2]+P_[1:-1,2:])/4; sm=np.where(sk[...,None],av,sm)
sm=cv2.GaussianBlur(sm,(0,0),1.2)
low=cv2.resize(sm,(1080,1440),interpolation=cv2.INTER_CUBIC)
F=np.zeros((1920,1080,3),np.float32); F[240:1680]=low; F[1680:]=low[-3:].mean(0)
xs=np.arange(1080)
for y in range(240):
    dd=240-y; F[y]=low[2,np.clip(xs-0+0*dd-int(dd*1.25)*-1,0,1079)] if False else low[2,np.clip(xs-int(dd*1.25),0,1079)]
np.save('../letras/fundo.npy',F); cv2.imwrite('fundo.jpg',F)
# remontagem x arte
R=low.copy(); s=1080/W
R=cv2.resize(low,(W*2,H*2)); 
for o in out:
    L=cv2.imread(f"../letras/{o['n']}.png",-1).astype(np.float32); L=cv2.resize(L,None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA); h,w=L.shape[:2]; X,Y=round(o['cx']*2-w/2),round(o['cy']*2-h/2); al=L[...,3:]/255; R[Y:Y+h,X:X+w]=R[Y:Y+h,X:X+w]*(1-al)+L[...,:3]*al
cv2.imwrite('cmp.jpg',np.hstack([cv2.resize(A,(W*2,H*2),interpolation=cv2.INTER_CUBIC),R])[400:2700])
