import cv2,numpy as np,json,glob
def le(b,q):return cv2.imread(f'orig/{b}/{q:04d}.webp',cv2.IMREAD_UNCHANGED).astype(np.float32)   # BGRA
def camisa(im):
    im=cv2.GaussianBlur(im,(0,0),.8);B,G,R,A=[im[...,i] for i in range(4)];d=G/(R+1)
    k=np.clip((d-.51)/.05,0,1)*np.clip((.80-d)/.06,0,1)*np.clip((.30-B/(R+1))/.12,0,1)*np.clip((R-70)/35,0,1)*(A/255)
    m=(k>.5).astype(np.uint8);m=cv2.morphologyEx(m,cv2.MORPH_OPEN,np.ones((3,3),np.uint8));n,l,st,_=cv2.connectedComponentsWithStats(m)
    ok=st[:,4]>1200;ok[0]=False
    if n>1:ok[1+st[1:,4].argmax()]=True
    m=ok[l].astype(np.uint8)
    # vincos escuros e sombra debaixo da gola: ilhas pequenas cercadas de camisa
    nao=((m==0)&(A>40)).astype(np.uint8);n,l,st,_=cv2.connectedComponentsWithStats(nao,connectivity=4);H,W=m.shape
    for i in range(1,n):
        x,y,w,h,a=st[i]
        if a<5000 and y>250:
            z=(l[y:y+h,x:x+w]==i).astype(np.uint8);z=cv2.copyMakeBorder(z,3,3,3,3,cv2.BORDER_CONSTANT);an=(cv2.dilate(z,np.ones((5,5),np.uint8))-z)>0
            Y,X=np.where(an);Y=Y+y-3;X=X+x-3;v=(Y>=0)&(Y<H)&(X>=0)&(X<W)
            if m[Y[v],X[v]].mean()>.8:m[l==i]=1;k[l==i]=1
    k=np.where(m>0,np.maximum(k,.0),k*cv2.dilate(m,np.ones((7,7),np.uint8)));return k,m
def marcos(m,cx):
    """V da gola e largura do pescoco: contorno de cima da camisa perto da cabeca"""
    H,W=m.shape;x0,x1=max(0,int(cx-170)),min(W,int(cx+170));s=m[:,x0:x1];top=np.where(s.any(0),s.argmax(0),H).astype(np.float32)
    top=cv2.medianBlur(top.reshape(1,-1).astype(np.float32),5).ravel();c=np.arange(x0,x1)
    w=np.exp(-((c-cx)/110.)**2);i=int(np.argmax(top*np.where(np.abs(c-cx)<110,1,0)));vy=top[i];pl=np.where(np.abs(top-vy)<=3)[0];pl=pl[np.abs(pl-i)<25];vx=c[pl].mean()
    e=int(vx-x0);L=top[:e];D=top[e:]
    if len(L)<20 or len(D)<20:return None
    # subida ate a crista da gola dos dois lados
    a=max(0,e-140);li=a+int(np.argmin(top[a:e]+.35*np.abs(c[a:e]-vx)));z=min(len(top),e+140);ri=e+int(np.argmin(top[e:z]+.35*np.abs(c[e:z]-vx)))
    return vx,vy,c[li],top[li],c[ri],top[ri]
