import cv2, numpy as np, subprocess, sys
from estilos import *
modo=sys.argv[1]; TC=1.92; FPS=30; DUR=TC*12; N=round(DUR*FPS)
NOM=[x for x in ['Filme de anime','Colagem de jornal','Um contra todos','Desenho “Dia 1”','Cidade de brinquedo','Quadrinho neon','Rabisco no Paint','Corrida neon','Caderno animado','Floresta pintada']]
COR=[hexa(c) for c in ('#4aa3ff','#ffc814','#ff2a2a','#ff8d72','#a9d8ff','#ff2f9a','#e9edf5','#19c6ff','#6d7dff','#a6d95a')]
C=[]
for k in range(10):
    v=cv2.VideoCapture(f'clipes/{k+1:02d}.mp4'); C.append(v)
cache={}
def quadro(k,f):
    key=(k,f%72)
    if key not in cache:
        cache.clear() if len(cache)>4 else None; v=C[k]
        if int(v.get(1))!=f%72: v.set(1,f%72)
        cache[key]=v.read()[1]
    return cache[key]
CW,CH,CX,CY=756,1344,300,350
mc=caixa(CW,CH,34,(255,255,255))[...,3:]/255
def halo(c,x,y,w,h,s=60): m=np.zeros((H//4,W//4),F32); cv2.rectangle(m,(x//4,y//4),((x+w)//4,(y+h)//4),1.,-1); return cv2.resize(cv2.GaussianBlur(m,(0,0),s/4),(W,H))[...,None]*c
HL=[halo(c,CX,CY,CW,CH)*.42 for c in COR]; BG=np.zeros((H,W,3),F32)+np.array([20,13,11],F32)
def T(s,f,t,c): return txt(s,f,t,c,pad=10)
def linhas(s): 
    p=s.split(' '); return [s] if len(s)<11 else [' '.join(p[:-1]),p[-1]] if len(p)<4 else [' '.join(p[:2]),' '.join(p[2:])]
lista=[[ [T(l,'Inter-700' if b else 'Inter-500',33,(255,255,255) if b else (150,140,136)) for l in linhas(n)] for n in NOM] for b in (0,1)]
num=[[T(str(i+1),'Inter-700',33,tuple(map(float,COR[i])) if b else (92,84,80)) for i in range(10)] for b in (0,1)]
tit=T('10 estilos de animação','Inter-700',80,(255,255,255)); tit=cv2.resize(tit,None,fx=min(1,1000/tit.shape[1]),fy=min(1,1000/tit.shape[1])); sub=T('Pra onde ele está correndo?','PlayfairDisplay-MediumItalic',58,(20,200,255))
f1=T('Qual combina com','Inter-700',88,(255,255,255)); f2=T('o seu próximo vídeo?','PlayfairDisplay-MediumItalic',96,(20,200,255))
def varre(a,b,u,w):       # luz que varre e troca a cena
    x=(np.arange(w,dtype=F32)[None,:,None]-(u*1.3-.15)*w)/(w*.05); m=1/(1+np.exp(np.clip(x*3,-30,30))); return a*(1-m)+b*m+np.exp(-x*x)*np.array([255,250,240],F32)*.95
def cena(f,w,h):
    t=f/FPS; k=min(9,int(t/TC+1e-6)); f0=int(np.ceil(k*TC*FPS-1e-6)); l=f-f0; g=lambda k,n:cv2.resize(quadro(k,n),(w,h),interpolation=cv2.INTER_AREA).astype(F32) if w!=W else quadro(k,n).astype(F32)
    b=g(k,l)
    if k and l<6: a=g(k-1,l+58); b=varre(a,b,(l+.6)/6,w)
    return k,l,b
GW,GH=196,348; gm=caixa(GW,GH,16,(255,255,255))[...,3:]/255
gn=[[T(l,'Inter-500',25,(205,198,194)) for l in linhas(n)] for n in NOM]
def final(f):
    l=f-int(np.ceil(10*TC*FPS)); d=BG.copy(); d+=halo(np.array([20,150,220],F32),200,820,680,220,150)*.35
    for k in range(10):
        c,r=k%5,k//5; u=suave((l+2-k*.7)/6); 
        if u<=0: continue
        X,Y=22+c*(GW+14),int((330 if r==0 else 1130)+50*(1-u)); q=cv2.resize(quadro2(k,l+k*5),(GW,GH),interpolation=cv2.INTER_AREA).astype(F32); z=d[Y:Y+GH,X:X+GW]; d[Y:Y+GH,X:X+GW]=z*(1-gm*u)+q*gm*u
        por(d,num[1][k],X-4,Y+GH+4,u); [por(d,a,X-4,Y+GH+44+i*30,u) for i,a in enumerate(gn[k])]
    u=suave((l-4)/9); por(d,f1,540-f1.shape[1]/2,838+30*(1-u),u); u=suave((l-9)/9); por(d,f2,540-f2.shape[1]/2,940+30*(1-u),u); return d
G2={}
def quadro2(k,f):
    if not G2:
        for q in range(10): v=cv2.VideoCapture(f'clipes/{q+1:02d}.mp4'); G2[q]=[cv2.resize(v.read()[1],(GW*2,GH*2),interpolation=cv2.INTER_AREA) for _ in range(72)]
    return G2[k][f%72]
def frame(f):
    if f/FPS>=10*TC-1e-6: 
        d=final(f); l=f-int(np.ceil(10*TC*FPS)); return d*min(1,(l+1)/4)+np.exp(-l*.9)*np.array([70,90,110],F32)*(l<8)
    if modo=='cheia': return cena(f,W,H)[2]
    k,l,b=cena(f,CW,CH); d=BG.copy(); u=min(1,(l+1)/6); d+=HL[k]*u+(HL[k-1]*(1-u) if k else 0)
    p=.0; d[CY:CY+CH,CX:CX+CW]=d[CY:CY+CH,CX:CX+CW]*(1-mc)+b*mc
    por(d,tit,540-tit.shape[1]/2,118); por(d,sub,540-sub.shape[1]/2,220)
    for i in range(10):
        Y=CY+14+i*133; at=i==k; por(d,num[int(at)][i],16 if i<9 else 8,Y)
        if at: cv2.rectangle(d,(0,Y+6),(7,Y+50+(38 if len(lista[1][i])>1 else 0)),tuple(map(float,COR[i])),-1)
        if i<k or at: o=suave((l+1)/5) if at else 1; [por(d,a,56+(1-o)*-24,Y+j*39,o) for j,a in enumerate(lista[int(at)][i])]
    return d
if modo=='prova':
    for f in (20,300,520,578,590,660): cv2.imwrite(f'prova/m{f:03d}.jpg',np.clip(frame(f),0,255).astype(np.uint8))
else:
    a,b=int(sys.argv[2]),min(N,int(sys.argv[3])); p=subprocess.Popen(f'ffmpeg -v error -y -f rawvideo -pix_fmt bgr24 -s {W}x{H} -r 30 -i - -vf scale=out_color_matrix=bt709:out_range=tv,format=yuv420p -c:v libx264 -preset medium -crf 16 -colorspace bt709 -color_primaries bt709 -color_trc bt709 mudo_{modo}_{a:03d}.mp4'.split(),stdin=subprocess.PIPE)
    for f in range(a,b): p.stdin.write(np.clip(frame(f),0,255).astype(np.uint8).tobytes())
    p.stdin.close(); p.wait()
