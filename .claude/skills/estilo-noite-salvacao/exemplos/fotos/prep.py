import cv2,numpy as np
from scipy import ndimage as nd
I='../img/'
def tom(a,g=.92,q=.26):
    a=a.astype(np.float32); L=a@np.array([.114,.587,.299],np.float32); L=L[...,None]; a=L+(a-L)*.95; w=(1-np.clip(L/170,0,1))**1.4*q
    a=a*(1-w)+L*np.array([1.75,1.02,.62],np.float32)*w; h=np.clip((L-90)/130,0,1); a=a*(1+h*np.array([-.13,-.01,.05],np.float32)); return np.clip(a*g,0,255)
def recorte(n,er=2,g=.92,q=.26):
    m=cv2.imread(I+n+'m.png',-1); o=cv2.imread(I+n+'.jpg').astype(np.float32); al=m[...,3].astype(np.float32)/255
    l,k=nd.label(al>.4); sz=nd.sum(al>.4,l,range(1,k+1)); ok=nd.binary_dilation(l==1+np.argmax(sz),iterations=5); al*=ok
    al=cv2.erode(al,np.ones((3,3)),iterations=er); al=cv2.GaussianBlur(al,(0,0),1.0); core=nd.binary_erosion(al>.98,iterations=4); ii=nd.distance_transform_edt(~core,return_distances=False,return_indices=True); viz=cv2.GaussianBlur(o[ii[0],ii[1]],(0,0),2); k=np.clip((al-.6)/.4,0,1)[...,None]; o=viz*(1-k)+o*k
    c=tom(o,g,q); H,W=al.shape; yy,xx=np.mgrid[0:H,0:W].astype(np.float32); luz=.80+.34*np.clip(.5*xx/W+.75*(1-yy/H),0,1); c=c*luz[...,None]
    cv2.imwrite(I+n+'_c.png',np.dstack([c.clip(0,255),al*255]).astype(np.uint8)); return al
recorte('A',g=.97); recorte('F',g=1.0); recorte('E',g=1.34,q=.08)
def cena(n,topo,desv,g):   # foto inteira, tom da serie, topo e lados somem no navy
    a=cv2.imread(I+n+'.jpg'); c=tom(a,g,.42 if n=='D' else .75); H,W=c.shape[:2]; L=c.mean(2,keepdims=True); hi=np.clip((L-120)/90,0,1)*np.clip(1-np.arange(H)/H*1.1,0,1)[:,None,None]; c=c*(1-.72*hi); k=np.clip((np.arange(H)-topo)/desv,0,1); k=k*k*(3-2*k)
    al=np.repeat(k[:,None],W,1).astype(np.float32); cv2.imwrite(I+n+'_c.png' if n!='E' else I+'Ef_c.png',np.dstack([c.clip(0,255),al*255]).astype(np.uint8))
cena('D',10,430,.86); cena('E',0,620,.46)
# Biblia
a=cv2.imread(I+'biblia.png').astype(np.float32); m=cv2.GaussianBlur(a.max(2),(0,0),2)>15; m=nd.binary_fill_holes(nd.binary_closing(m,iterations=8)); l,k=nd.label(m); m=l==1+np.argmax(nd.sum(m,l,range(1,k+1))); al=np.clip((cv2.GaussianBlur(m.astype(np.float32),(0,0),2)-.4)/.5,0,1)
h=cv2.cvtColor((a/255).astype(np.float32),cv2.COLOR_BGR2HSV); h[...,0]=37+(h[...,0]-37)*.25; h[...,1]*=.72; c=cv2.cvtColor(h,cv2.COLOR_HSV2BGR)*255*.9; cv2.imwrite(I+'biblia_c.png',np.dstack([c.clip(0,255),al*255]).astype(np.uint8)); y,x=np.where(m); print('biblia',x.min(),x.max(),y.min(),y.max())
# parede real da foto do Bispo (F): espelhada para cima para dar espaco a frase
a=cv2.imread(I+'F.jpg').astype(np.float32); al=cv2.imread(I+'F_c.png',-1)[...,3]; UP=560
mk=nd.binary_dilation(al>8,iterations=20); mk[1200:,:950]=1; ii=nd.distance_transform_edt(mk,return_distances=False,return_indices=True); f_=cv2.GaussianBlur(a[ii[0],ii[1]],(0,0),45); w_=cv2.GaussianBlur(mk.astype(np.float32),(0,0),6)[...,None]; w_=np.where(mk[...,None],1,w_); a=a*(1-w_)+f_*w_
par=np.concatenate([a[1:UP+1][::-1],a],0); H,W=par.shape[:2]; yy,xx=np.mgrid[0:H,0:W].astype(np.float32); luz=np.exp(-(((xx-1720)/900)**2+((yy-300)/900)**2)); g=.27+.27*luz; L=par.mean(2,keepdims=True)
esc=L*np.array([.60,.80,.98],np.float32); esc=esc+(par-L)*.6; esc=esc*g[...,None]; esc=esc*(1-.35*(1-luz[...,None]))+np.array([30,14,6],np.float32)*(1-luz[...,None])*.75
k=np.clip(yy/260,0,1); k=k*k*(3-2*k); cv2.imwrite(I+'Fp_c.png',np.dstack([esc.clip(0,255),k*255]).astype(np.uint8))
