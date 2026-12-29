import cv2,numpy as np
# mao: rosto e capa com pixels originais (sem IA no rosto), mascara = IA + livro
a=cv2.imread('img/arte.jpg')[540:1560,0:1000];b=cv2.resize(a,(1600,1632),interpolation=cv2.INTER_LANCZOS4);b2=cv2.imread('img/mao2.png').astype('float32')
m=np.zeros(b.shape[:2],'float32');s=1.6;cv2.ellipse(m,(int(632*s),int((770-540)*s)),(int(75*s),int(90*s)),0,0,360,1,-1);m=cv2.GaussianBlur(m,(0,0),14)[...,None]
c=b2*(1-m)+b*m
al=cv2.resize(cv2.imread('rec/mao.png',-1)[...,3],(1600,1632),interpolation=cv2.INTER_CUBIC)
p=np.int32([[393*s,37*s],[873*s,12*s],[888*s,785*s],[371*s,767*s]]);q=np.zeros(al.shape,'uint8');cv2.fillPoly(q,[p],255,cv2.LINE_AA)
cv2.imwrite('rec/maoF.png',np.dstack([c.clip(0,255).astype('uint8'),np.maximum(al,q)]))
k=cv2.imread('rec/clube.png',-1);f=k.shape[0]/880;q=np.zeros(k.shape[:2],'uint8')
cv2.fillPoly(q,[np.int32(np.float32([[96,640],[592,655],[584,836],[70,784]])*f)],255,cv2.LINE_AA);k[...,3]=np.maximum(k[...,3],q)
n,l,st,_=cv2.connectedComponentsWithStats((k[...,3]>90).astype('uint8'));k[...,3]*=cv2.dilate((l==1+np.argmax(st[1:,4])).astype('uint8'),np.ones((5,5)))
cv2.imwrite('rec/clubeF.png',k)
# papel de parede com os icones oficiais da capa
c=cv2.imread('img/capa.png');f=1500/800;teal=np.median(c[250:700,2:14].reshape(-1,3),0);print('teal',teal[::-1])
def col(x0,x1,y0,y1): return c[int(y0*f):int(y1*f),int(x0*f):int(x1*f)]
cs=[col(58,119,134,322),col(474,541,115,440),col(392,446,184,440)]
W,H=1500,2300;w=np.zeros((H,W,3),'float32');w[:]=teal;r=np.random.RandomState(2)
for i,x in enumerate(range(10,W,150)):
    g=cs[i%3];y=-int(r.randint(0,300))
    while y<H:
        h=g.shape[0];y0,y1=max(0,y),min(H,y+h);x1=min(W,x+g.shape[1])
        if y1>y0:
            z=g[y0-y:y1-y,:x1-x].astype('float32');d=np.abs(z-teal).max(2,keepdims=True);ok=(z[...,1:2]>teal[1]-8)&(z[...,2:3]>teal[2]+6);k2=((d-10)/20).clip(0,1)*ok;w[y0:y1,x:x1]=w[y0:y1,x:x1]*(1-k2)+z*k2
        y+=h+24
cv2.imwrite('img/parede.png',w.astype('uint8'))
S=np.full((1000,2100,3),(200,90,255),'uint8')
x=0
for n in('rec/maoF.png','rec/clubeF.png','img/parede.png'):
    b=cv2.imread(n,-1);b=b if b.shape[2]==4 else np.dstack([b,np.full(b.shape[:2],255,'uint8')]);k=min(900/b.shape[0],1);b=cv2.resize(b,None,fx=k,fy=k,interpolation=3);h,ww=b.shape[:2];ww=min(ww,2100-x);b=b[:,:ww];A=b[...,3:]/255.;S[:h,x:x+ww]=S[:h,x:x+ww]*(1-A)+b[...,:3]*A;x+=ww
cv2.imwrite('web/f6.png',S)
