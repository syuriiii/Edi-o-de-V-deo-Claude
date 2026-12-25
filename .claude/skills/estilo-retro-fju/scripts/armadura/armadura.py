# veste a camisa oficial da FJU em blocos de pixel ("armadura") por cima da camisa amarela
from base import *
import os,sys
from multiprocessing import Pool
R=json.load(open('rastro.json'));CT=json.load(open('../remotion/src/centros.json'));H,W=720,1280
NAVY,VERM,BRAN,AZUL=[np.array(c[::-1],np.float32) for c in ((30,46,112),(228,30,48),(240,240,248),(38,92,176))]
CREME=np.array([217,240,255],np.float32);N=16.   # blocos por largura de pescoco
_l=cv2.imread('../remotion/public/logo/fju.png',cv2.IMREAD_UNCHANGED);_a=_l[...,3] if _l.shape[2]==4 else _l.max(2);ys,xs=np.where(_a>60);_a=_a[ys.min():ys.max()+1,xs.min():xs.max()+1].astype(np.float32)/255
LW,LX,LY,SUB=.80,.34,.10,4   # logo: largura, x, topo (em larguras de pescoco), subpixels por bloco
lw=int(round(LW*N*SUB));LOGO=cv2.resize(_a,(lw,int(round(lw*_a.shape[0]/_a.shape[1]))),interpolation=cv2.INTER_AREA)>.5
YY,XX=np.mgrid[0:H,0:W].astype(np.float32)
def desenho(u,v):
    """cor da camisa oficial em cada bloco; u,v em larguras de pescoco a partir do V da gola"""
    c=np.tile(NAVY,(len(u),1));au=np.abs(u);e=1/N
    sl=au>1.27+.05*np.clip(v,-1,1);c[sl]=BRAN
    c[(au>1.27+.05*np.clip(v,-1,1)-e)&~sl]=NAVY*.62                                     # costura do ombro
    for i,(x,y) in enumerate(((-1.50,-.10),(-1.72,.06),(-1.48,.16),(-1.70,.32),(-1.46,.42))):    # estrelas da manga
        dx,dy=np.round((u-x)*N),np.round((v-y)*N);c[(np.abs(dx)+np.abs(dy)<=1)]=NAVY
    dx,dy=np.round((u-1.58)*N),np.round((v-.14)*N);d=np.hypot(dx,dy);c[d<4.3]=NAVY;c[d<3.3]=AZUL;c[((np.abs(dx)==2)&(np.abs(dy)<=1))|((np.abs(dx)==1)&(dy==-1))|((dx==0)&(dy==0))]=BRAN        # brasao
    bo=.74+.14*np.clip((v+.75)/.7,0,1);g=(v<-.055)&(au<bo);c[g]=VERM
    c[g&((au>bo-e)|(v>-.055-e))]=BRAN                                                       # gola vermelha com filete branco
    c[(u<.0)&(u>-.23)&(v>-.12)&(v<.10)&(au<.23-.9*np.clip(v,0,1))]=BRAN                     # forro
    c[(u>-.10)&(u<.115)&(v>=.06)&(v<.80)]=VERM;c[(np.abs(u-.005)<e*.6)&(np.abs(v-.21)<e*.6)]=BRAN
    return c
PO={348:[(550,566),(588,598),(622,630),(705,636),(705,680),(560,690),(470,692),(480,680),(530,665),(545,640),(545,600)],
 355:[(462,552),(502,588),(532,616),(622,616),(642,660),(520,680),(400,675),(395,662),(440,648),(456,625),(455,595)],366:[(425,559),(457,588),(492,630),(582,642),(602,680),(480,680),(370,668),(365,660),(405,645),(412,620),(418,590)]}
PO={k:np.array(v,np.float32) for k,v in PO.items()}
def sombra(q,x,y):
    if q<=348:v=R['y1'][348];return PO[348]+[x-v[0],y-v[1]]
    a,z=(348,355) if q<=355 else (355,366);w=(q-a)/(z-a);va,vz=R['y1'][a],R['y1'][z]
    return (PO[a]-va[:2])*(1-w)+(PO[z]-vz[:2])*w+[x,y]
def tapa(b,q,im):
    """furinhos do recorte dentro do cabelo/rosto: devolve a imagem original ali"""
    x0,y0,nw=R[b][q][:3];f=(im[...,3]<200).astype(np.uint8);n,l,st,ce=cv2.connectedComponentsWithStats(f);z=np.zeros((720,1280),np.uint8);c=CT[b][q]
    for i in range(1,n):
        x,y,w,h,a=st[i]
        if a<1500 and x>0 and y>0 and x+w<1280 and y+h<720 and ce[i][1]<y0-.75*nw and abs(ce[i][0]-c)<.75*nw:z[l==i]=1
    im=im.copy()
    if z.any():
        d=cv2.GaussianBlur(cv2.dilate(z,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(17,17))).astype(np.float32),(0,0),1.5)[...,None];o=cv2.imread(f'../remotion/public/fala/{b}/r{q:04d}.jpg').astype(np.float32)
        # so do lado de dentro (longe do fundo de verdade)
        fd=((im[...,3]<200)&(z==0)).astype(np.uint8);d=d*(cv2.distanceTransform(1-fd,cv2.DIST_L2,3)>9)[...,None];im[...,:3]=im[...,:3]*(1-d)+o*d;im[...,3:]=np.maximum(im[...,3:],255*d)
    FUROS[0]=int(z.sum());return im
FUROS=[0]
def veste(b,q,est,prog=None):
    I0=tapa(b,q,le(b,q));k,m=camisa(I0);corte=max(0,int(np.argmax(m.any(1)))-40);T_=I0.copy();im=I0[corte:];k=k[corte:];m=m[corte:];x0,y0,nw,an,gi,gl=R[b][q];bs=nw/N;A=im[...,3];H,W=A.shape;xx,yy=XX[corte:],YY[corte:]
    # sombra escura debaixo da gola tambem e camisa
    esc=(im[...,2]<135)&(A>200)&(np.cumsum(m,0)>5)&(np.abs(yy-y0)<.55*nw)&(np.abs(xx-x0)<1.1*nw)&(im[...,0]<60)
    esc=cv2.morphologyEx(esc.astype(np.uint8),cv2.MORPH_OPEN,np.ones((3,3),np.uint8));m=m|esc;k=np.maximum(k,cv2.GaussianBlur(esc.astype(np.float32),(0,0),.8))
    gr0=im[...,1]/(im[...,2]+1);br0=im[...,0]/(im[...,2]+1);d0=cv2.distanceTransform(1-m,cv2.DIST_L2,3)
    bot=((gr0>.5)&(br0<.42)&(d0<12)&(yy>y0-.1*nw)&(A>200)).astype(np.uint8);m=m|bot;k=np.maximum(k,bot)
    if b=='y1' and q>=328:                                 # gola na sombra: cor igual a da pele, entao vai por contorno
        po=sombra(q,x0,y0)-[0,corte];z=np.zeros((H,W),np.uint8);cv2.fillPoly(z,[po.round().astype(np.int32)],1);z&=(A>200).astype(np.uint8);m=m|z;k=np.maximum(k,cv2.GaussianBlur(z.astype(np.float32),(0,0),.8))
    fora=(A<128).astype(np.uint8);df=cv2.distanceTransform(1-fora,cv2.DIST_L2,3)
    cre=(A>0)&(df<11)&(np.abs(im[...,:3]-CREME).max(2)<46)|((A>0)&(A<250)&(df<4))                     # contorno antigo
    dm=cv2.distanceTransform(1-m,cv2.DIST_L2,5);gr=im[...,1]/(im[...,2]+1)
    corpo=((A>200)&(m==0)&~cre&~((dm<6)&(df<16)&(gr>.57))).astype(np.uint8);corpo=cv2.morphologyEx(corpo,cv2.MORPH_OPEN,np.ones((3,3),np.uint8))
    dc=cv2.distanceTransform(1-corpo,cv2.DIST_L2,5)
    dono=(dm<=dc)&(dm<16)                                # pixels de borda que pertencem a camisa
    t=np.radians(an);ca,sa=np.cos(t),np.sin(t);dx,dy=xx-x0,yy-y0;U=(dx*ca+dy*sa)/bs;V=(-dx*sa+dy*ca)/bs;U+=.5
    iu,iv=np.floor(U).astype(int),np.floor(V).astype(int);u0,v0=-60,-40;nu,nv=120,90;ok=(iu>=u0)&(iu<u0+nu)&(iv>=v0)&(iv<v0+nv);ID=np.where(ok,(iv-v0)*nu+iu-u0,0)
    F=lambda w:np.bincount(ID.ravel(),weights=(w*ok).ravel().astype(np.float64),minlength=nu*nv)
    ar=F(np.ones((H,W)))+1e-6;ms=F(m);cob=ms/ar;ds=F(dono*(m==0)*(A>0)*cre)/ar;cp=F(corpo)/ar
    df_=cv2.distanceTransform(((1-fora)|(m>0)).astype(np.uint8),cv2.DIST_L2,5);lum=np.where(ms>3,F(im[...,2]*m)/np.maximum(ms,1),0)
    ant=est.get('lig');lim=np.where(ant,.36,.5) if ant is not None else .5
    lig=(cob>lim)|((cob>.10)&(cp>.12)&(cob+cp>.55))       # contra pele o bloco fica por baixo
    est['lig']=lig;L=est.get('lum');L=lum if L is None else np.where((L>0)&(lum>0),L*.45+lum*.55,np.maximum(lum,0));est['lum']=L
    L=np.where(L>0,L,200);vol=F(np.clip(df_/(.30*nw),0,1)*m)/np.maximum(ms,1);lu=np.clip((L-95)/150,0,1)*(.45+.55*np.sqrt(vol));lu=np.round(lu*5)/5
    cu=(np.arange(nu*nv)%nu+u0)/N;cv_=(np.arange(nu*nv)//nu+v0+.5)/N;cu=np.where(cu>0,cu*gi,cu*gl);C=desenho(cu,cv_)
    C=C*(.50+.58*lu)[:,None]
    au=np.abs(cu);jun=(au>1.30)&((np.arange(nu*nv)//nu+v0)%6==0);C=C*np.where(jun,.78,1)[:,None]   # placas da manga
    ru=np.random.RandomState(7).rand(nu*nv);C=C*(.96+.08*ru)[:,None]
    br=((cu*1.1+cv_)-((q%150)/150*7-3.2));C=C+(255-C)*(np.clip(1-np.abs(br)/.16,0,1)*.42*(np.abs(br)<.16))[:,None]   # brilho que varre a armadura
    cor=C[ID];fu,fv=U-iu,V-iv;bev=max(.11,1.25/bs)
    cl=((fu<bev)|(fv<bev))&~((fu>1-bev)|(fv>1-bev));es=(fu>1-bev)|(fv>1-bev)
    cla=cor.max(2,keepdims=True)>185;cor=np.where(cl[...,None],cor+(255-cor)*np.where(cla,.35,.22),cor);cor=np.where(es[...,None],cor*np.where(cla,.80,.60),cor)
    # logo em pixels menores, em relevo
    lu_,lv_=np.floor((U/N-LX/gi)*N*SUB*gi).astype(int),np.floor((V/N-LY)*N*SUB).astype(int)
    def lg(a,b_):o=(a>=0)&(a<LOGO.shape[1])&(b_>=0)&(b_<LOGO.shape[0]);z=np.zeros((H,W),bool);z[o]=LOGO[b_[o],a[o]];return z
    G=lg(lu_,lv_);S_=lg(lu_-1,lv_-1)&~G;som=(.62+.42*lu)[ID];cor=np.where(S_[...,None],np.array([40,14,8],np.float32),cor);cor=np.where(G[...,None],np.array([252,250,248],np.float32)*som[...,None],cor)
    ka0=cv2.dilate(m,np.ones((9,9),np.uint8)).astype(np.float32);arm=lig[ID]&ok
    arm|=(m>0)&(cv2.distanceTransform((1-fora),cv2.DIST_L2,3)>bs*1.2)            # nada de amarelo no miolo
    arm|=(ka0>.02)&(corpo>0)&(dm<7)
    # corpo por cima (pele, maos) com borda macia; amarelo residual some
    ka=cv2.GaussianBlur(cv2.dilate(m,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(5,5))).astype(np.float32),(0,0),.9);rgb=im[...,:3]
    rest=(~dono)&(A>0)                                    # tudo que nao e da camisa, com o contorno original
    base=np.where(rest,A/255,0)
    a=arm.astype(np.float32);a=cv2.GaussianBlur(a,(0,0),.55)
    out=np.zeros((H,W,3),np.float32)+CREME;al=np.zeros((H,W),np.float32)
    cont=cv2.GaussianBlur(cv2.dilate(a,cv2.getStructuringElement(cv2.MORPH_RECT,(11,11))),(0,0),.6);al=np.maximum(al,cont)
    out=out*(1-a[...,None])+cor*a[...,None]
    z=base*np.where(corpo>0,1-ka,np.where(cre,(1-a),1-a*.0));z=np.where(cre&(cont>.5)&(corpo==0),0,z)
    out=out*(1-z[...,None])+rgb*z[...,None];al=np.maximum(al,base*(z>0))
    r=np.dstack([out,al*255])
    if prog is not None:                                  # blocos chegando de baixo para cima, com clarao
        hh=np.random.RandomState(3).rand(nu*nv);lim=((np.arange(nu*nv)//nu+v0)/N);lim=np.clip((.75-lim)/1.7,0,1)*.62+hh*.22;d=(prog-lim)[ID];on=(d>0)&(ok);fl=np.clip(1-d/.16,0,1)*on*arm
        r[...,:3]+=(255-r[...,:3])*(fl*.9)[...,None];r=np.where((on|(~arm&(prog>.95)))[...,None],r,im)
    T_[corte:]=r;return T_.clip(0,255).astype(np.uint8)
if __name__=='__main__':
    L=[('y1',300),('y1',340),('y3',100),('y3',300),('y5',60),('y5',300),('y7',100),('y7',250),('y9',50),('y9',350),('y9',600),('y11',150)];w=[]
    import time;t=time.time()
    for b,q in L:
        o=veste(b,q,{}).astype(np.float32);a=o[...,3:]/255;f=o[...,:3]*a+np.array([120,60,50])*(1-a);w.append(f)
    print((time.time()-t)/len(L),'s/quadro');S='/tmp/claude-0/s/280603444542/scratchpad/'
    cv2.imwrite(S+'t2.jpg',cv2.resize(np.vstack([np.hstack(w[i:i+3]) for i in range(0,12,3)]),(2400,1800),interpolation=cv2.INTER_AREA));cv2.imwrite(S+'t3.jpg',np.hstack([w[4],w[10]])[300:])
