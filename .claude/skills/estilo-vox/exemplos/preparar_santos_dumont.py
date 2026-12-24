import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'scripts'))  # rodar dentro da pasta do projeto (img/ e rec/)
from vox import *
# nuvens: matte por "quanto é azul"
def nuvem(f,x0,y0,x1,y1,n,lo,hi):
    a=abrir(f)[y0:y1,x0:x1].astype('float32'); r,b=a[...,0],a[...,2]
    m=((r/np.maximum(b,1)-lo)/(hi-lo)).clip(0,1); a[...,3]=cv2.GaussianBlur(m,(0,0),1.5)*255
    a=maior_pedaco(a.astype('uint8')); a=aparar(a); a=pb(a,1.1,18,(1,.99,.97)); cv2.imwrite(f'rec/{n}.png',cv2.cvtColor(a,cv2.COLOR_RGBA2BGRA)); print(n,a.shape)
nuvem('img/nuvA.jpg',60,80,620,500,'n1',.62,.8)
nuvem('img/nuvA.jpg',760,240,1120,470,'n2',.62,.8)
nuvem('img/nuvA.jpg',580,430,1000,640,'n3',.66,.84)
nuvem('img/nuvC.jpg',330,40,1700,640,'n4',.6,.8)
# retrato: completa o ombro esquerdo (preto no preto) com polígono
a=abrir('rec/sd.png'); h,w=a.shape[:2]; k=h/640
a[:int(262*k),:int(165*k),3][a[:int(262*k),:int(165*k),:3].mean(2)<95]=0; a=maior_pedaco(a); m=a[...,3].copy()
m[:int(262*k),:int(165*k)][a[:int(262*k),:int(165*k),:3].mean(2)<95]=0
z=np.zeros((h,w),'uint8'); cv2.fillPoly(z,[np.int32(np.array([[222,455],[190,492],[120,540],[60,585],[20,640],[300,640],[240,480]])*k)],255); z=cv2.GaussianBlur(z,(0,0),3)
q=np.zeros((h,w),'uint8'); cv2.fillPoly(q,[np.int32(np.array([[50,268],[75,292],[105,318],[140,335],[175,335],[175,240],[120,235]])*k)],255); m=np.maximum(m,cv2.GaussianBlur(q,(0,0),2)); m[int(235*k):int(275*k),:int(47*k)]=0; a[...,3]=np.maximum(m,z); a=maior_pedaco(a); cv2.imwrite('rec/sd2.png',cv2.cvtColor(a,cv2.COLOR_RGBA2BGRA))

# palácio da Expo 1900: tira o céu por preenchimento a partir do topo
a=abrir('img/expo.jpg'); g=cv2.GaussianBlur(a[...,:3],(0,0),2.5); h,w=g.shape[:2]; z=np.zeros((h+2,w+2),'uint8')
for x in range(10,w,60):
    if z[4,x+1]==0: cv2.floodFill(g.copy(),z,(x,3),0,(3,3,3),(3,3,3),4|cv2.FLOODFILL_MASK_ONLY|(255<<8))
m=255-z[1:-1,1:-1]; m=cv2.morphologyEx(m,cv2.MORPH_OPEN,np.ones((5,5))); a[...,3]=cv2.GaussianBlur(m,(0,0),1.2); a=maior_pedaco(a); cv2.imwrite('rec/expo.png',cv2.cvtColor(a,cv2.COLOR_RGBA2BGRA))
