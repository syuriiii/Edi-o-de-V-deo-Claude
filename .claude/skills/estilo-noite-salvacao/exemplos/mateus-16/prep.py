import cv2,numpy as np
from scipy import ndimage as nd
I='../img/'
def cor(F,q1=.64,hue=37):
    h=cv2.cvtColor((np.clip(F,0,255)/255).astype(np.float32),cv2.COLOR_BGR2HSV); H,S,V=h[...,0],h[...,1],h[...,2]
    H=np.where(H>300,H-360,H); w=H<140; H2=np.where(w,hue+(H-hue)*.2,216+(H-216)*.3); S2=np.where(w,S*q1,S); 
    return cv2.cvtColor(np.dstack([H2,S2,V]).astype(np.float32),cv2.COLOR_HSV2BGR)*255
def salva(n,f,al): cv2.imwrite(I+n+'_c.png',np.dstack([f.clip(0,255),al*255]).astype(np.uint8)); print(n,f.shape)
# penhasco: tira o cinza
a=cv2.imread(I+'penhasco.png').astype(np.float32); bg=cv2.GaussianBlur(a,(0,0),3)[:900].reshape(-1,3); bg=np.median(bg,0); d=np.linalg.norm(a-bg,axis=2)
al=np.clip((d-26)/(95-26),0,1); l,_=nd.label(al<.6); flat=nd.binary_opening(d<16,iterations=5); fl,_n=nd.label(flat); szs=nd.sum(flat,fl,range(1,_n+1)); keep=[i+1 for i in range(_n) if szs[i]>1500]; out=(l==l[5,1400])|(nd.binary_dilation(np.isin(fl,keep),iterations=4)&(al<.6)); near=nd.binary_dilation(out,iterations=4); al=np.where(near,al,1.)
f=np.where(al[...,None]>.05,(a-bg*(1-al[...,None]))/np.maximum(al[...,None],.12),0); f=cor(f); 
# rocha e roupa vao para o navy, contraluz fica dourado
L=f.mean(2,keepdims=True); nav=L*np.array([1.75,1.05,.62]); k=np.clip((L-55)/70,0,1); f=nav*(1-k)+f*k
salva('penhasco',f,al)
a=cv2.imread(I+'terra.png').astype(np.float32); m=(cv2.GaussianBlur(a.max(2),(0,0),2)>22); m=nd.binary_fill_holes(m); l,_=nd.label(m); m=l==l[1440,1440]; col=np.where(m.any(0))[0]; row=np.where(m.any(1))[0]
cx,cy=(col[0]+col[-1])/2,(row[0]+row[-1])/2; r=min(col[-1]-col[0],row[-1]-row[0])/2-14; print('terra',cx,cy,r)
yy,xx=np.mgrid[0:2880,0:2880]; al=np.clip(r-np.hypot(xx-cx,yy-cy)+.5,0,1).astype(np.float32); R=int(r)+4; s=np.s_[int(cy)-R:int(cy)+R,int(cx)-R:int(cx)+R]; salva('terra',cor(a,.8)[s],al[s])
for n in('trave','coluna','prato'):
    a=cv2.imread(I+n+'.png').astype(np.float32); mx=a.max(2); core=mx>26; core=nd.binary_closing(core,iterations=3); core=nd.binary_opening(core,iterations=1)
    if n!='prato': core=nd.binary_fill_holes(core) if n=='coluna' else core
    al=np.maximum(cv2.GaussianBlur(core.astype(np.float32),(0,0),1.),0); al=np.clip((al-.35)/.5,0,1); salva(n,cor(a,.82),al)
a=cv2.imread(I+'mao.png').astype(np.float32); a[:,:,:]=a; 
# mao: tira o clarao do canto e separa mao / areia
f=cor(a,.72); mx=cv2.GaussianBlur(a.max(2),(0,0),2); H,W=mx.shape; yy,xx=np.mgrid[0:H,0:W]
solid=mx>40; solid[1640:]=0; solid[:480]=0
lowm=mx>13; lowm[:560]=0; lowm[1530:]=0
for x in range(0,860):
    q=np.where(lowm[:,x])[0]
    if len(q): top=np.where(mx[:,x]*(np.arange(H)>560)>42)[0]; solid[(top[0] if len(top) else q[0])+4:q[-1]+1,x]=1
solid=nd.binary_closing(solid,iterations=12); solid=nd.binary_fill_holes(solid); solid[:,:860]=nd.median_filter(solid[:,:860].astype(np.uint8),size=(1,61))>0; solid=nd.binary_opening(np.pad(solid,((0,0),(60,0)),mode='edge'),iterations=22)[:,60:]; l,k=nd.label(solid); sz=nd.sum(solid,l,range(1,k+1)); solid=l==1+np.argmax(sz)
al=np.clip((cv2.GaussianBlur(solid.astype(np.float32),(0,0),4)-.35)/.5,0,1).astype(np.float32)*np.clip((1630-yy)/170,0,1); salva('mao',f,al)
sand=f*(1-al[...,None]); sand*=np.clip((yy-900)/300,0,1)[...,None]; cv2.imwrite(I+'areia.png',sand.clip(0,255).astype(np.uint8))
S=np.full((900,2600,3),(110,40,110),np.float32); x=0
for n in('penhasco','terra','trave','coluna','prato','mao'):
    p=cv2.imread(I+n+'_c.png',-1).astype(np.float32); s=min(430/p.shape[1],880/p.shape[0]); p=cv2.resize(p,None,fx=s,fy=s,interpolation=cv2.INTER_AREA); h,w=p.shape[:2]; q=p[...,3:]/255; S[:h,x:x+w]=S[:h,x:x+w]*(1-q)+p[...,:3]*q; x+=433
cv2.imwrite('rec.jpg',S)
