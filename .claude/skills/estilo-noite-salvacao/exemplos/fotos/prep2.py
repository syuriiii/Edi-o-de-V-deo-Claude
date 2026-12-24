# foto INTEIRA, sem recorte: a mascara so controla a luz (pessoa clara, parede em penumbra com brilho suave em volta)
import cv2,numpy as np
from scipy import ndimage as nd
import re
src=open('prep.py').read(); exec(src[:src.index('def recorte')])
def inteira(n,UP,g,q,tinta,gw,brilho,cen,fade,sol,T):
    o=cv2.imread(I+n+'.jpg').astype(np.float32); al=cv2.imread(I+n+'m.png',-1)[...,3].astype(np.float32)/255; l,k=nd.label(al>.3); ok=nd.binary_dilation(l==1+np.argmax(nd.sum(al>.3,l,range(1,k+1))),iterations=4); al=al*ok
    # parede sem a pessoa (preenche por vizinhanca)
    mk=nd.binary_dilation(al>.03,iterations=10); w=(~mk).astype(np.float32); fundo=o*w[...,None]; den=w.copy(); est=np.zeros_like(o); peso=np.zeros_like(w)
    for sg in(12,40,120,300):
        r=.25; a_=cv2.GaussianBlur(cv2.resize(fundo,None,fx=r,fy=r,interpolation=cv2.INTER_AREA),(0,0),sg*r); b_=cv2.GaussianBlur(cv2.resize(den,None,fx=r,fy=r,interpolation=cv2.INTER_AREA),(0,0),sg*r); f=cv2.resize(a_/np.maximum(b_,1e-4)[...,None],(o.shape[1],o.shape[0])); c=np.clip(cv2.resize(b_,(o.shape[1],o.shape[0]))*6,0,1)*(1-peso); est+=f*c[...,None]; peso+=c
    est/=np.maximum(peso,1e-3)[...,None]; B=o*w[...,None]+est*(1-w[...,None]); lw=cv2.GaussianBlur(w,(0,0),5)[...,None]; B=np.where(mk[...,None],est,o*lw+est*(1-lw))
    # borda: recua 2 px e desconta a luz da parede (sem contorno claro)
    a2=cv2.GaussianBlur(cv2.erode(al,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(5,5)) if n!='E' else np.ones((3,3),np.uint8)),(0,0),1.1)
    p=np.clip(o-(1-a2)[...,None]*est,0,255)/np.maximum(a2,.15)[...,None]; core=a2>.97; core=nd.binary_erosion(core,iterations=2); ii=nd.distance_transform_edt(~core,return_distances=False,return_indices=True); viz=cv2.GaussianBlur(o[ii[0],ii[1]],(0,0),1.5); kk=np.clip((a2-.75)/.25,0,1)[...,None]; p=viz*(1-kk)+p*kk
    if UP: o=np.concatenate([o[1:UP+1][::-1],o],0); B=np.concatenate([B[1:UP+1][::-1],B],0); p=np.concatenate([p[:1].repeat(UP,0),p],0); a2=np.concatenate([np.zeros((UP,a2.shape[1]),np.float32),a2],0)
    H,W=a2.shape; yy,xx=np.mgrid[0:H,0:W].astype(np.float32); luz=np.exp(-(((xx-sol[0])/(W*.5))**2+((yy-sol[1])/(H*.45))**2)); gl=np.exp(-(((xx-cen[0])/(W*.30))**2+((yy-cen[1]-UP)/(H*.34))**2)); gm=(gw+gw*.8*luz+brilho*gl)[...,None]
    L=B.mean(2,keepdims=True); par=(L*np.array(tinta,np.float32)+(B-L)*.7)*gm; pes=tom(p,g,q)*(.84+.22*np.clip(.5*xx/W+.7*(1-yy/H),0,1))[...,None]; c=par*(1-a2[...,None])+pes*a2[...,None]
    k=np.clip(yy/fade,0,1) if fade else np.ones((H,W),np.float32); k=k*k*(3-2*k); cv2.imwrite(I+n+'i_c.png',np.dstack([c.clip(0,255),k*255]).astype(np.uint8)); print(n,c.shape)
from multiprocessing import Process
P=[('F',560,1.0,.2,(.66,.82,.96),.22,.20,(1050,900),0,(1750,250),42),('A',420,.97,.2,(.70,.84,.96),.22,.18,(520,900),0,(1250,200),42),('E',0,1.30,.08,(1.25,1.0,.80),.34,.08,(1200,800),520,(1700,0),20)]
ps=[Process(target=inteira,args=x) for x in P]; [x.start() for x in ps]; [x.join() for x in ps]
