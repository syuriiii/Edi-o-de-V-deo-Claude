import cv2,numpy as np,sys,math,subprocess,os
from PIL import Image,ImageDraw,ImageFont
from multiprocessing import Pool
cv2.setNumThreads(1)
RS=float(os.environ.get('RS','2')); FPS,DUR=24,24.0; W,H=int(1080*RS),int(1440*RS); I='../img/'; FT='../fontes/'
sys.path.insert(0,'.')
def cl(x): return 0. if x<0 else 1. if x>1 else x
def eo(x): return 1-(1-cl(x))**4
def io(x): x=cl(x); return x*x*x*(x*(6*x-15)+10)
def mix(a,b,k): return a+(b-a)*k
def rnd(i,k=0): return (math.sin(i*127.1+k*311.7+7.3)*43758.5453)%1*2-1
def pre(a): a=a.astype(np.float32); a[...,:3]*=a[...,3:]/255; a[...,3]/=255; return a
def mips(a):
    m=[a]
    while min(m[-1].shape[:2])>24 and len(m)<7: m.append(cv2.resize(m[-1],None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA))
    return m
def blit(F,m,cx,cy,sc,rot=0,al=1.,ax=.5,ay=.5,add=False,bri=1.):
    """cx,cy em 1080x1440; sc = px de tela (1080) por px da imagem; escala sempre uniforme"""
    if al<=.004: return
    cx*=RS;cy*=RS;sc*=RS;k=0
    while k+1<len(m) and sc*2**k<.6: k+=1
    a=m[k];h,w=a.shape[:2];q=sc*m[0].shape[1]/w;r=math.radians(rot);c,s=math.cos(r)*q,math.sin(r)*q;px,py=ax*w,ay*h
    co=[(c*(x-px)-s*(y-py)+cx,s*(x-px)+c*(y-py)+cy) for x,y in((0,0),(w,0),(0,h),(w,h))]
    x0=max(int(min(p[0] for p in co))-1,0);x1=min(int(max(p[0] for p in co))+2,W);y0=max(int(min(p[1] for p in co))-1,0);y1=min(int(max(p[1] for p in co))+2,H)
    if x0>=x1 or y0>=y1: return
    M=np.array([[c,-s,cx-c*px+s*py-x0+(c-s)/2-.5],[s,c,cy-s*px-c*py-y0+(s+c)/2-.5]],np.float64)
    b=cv2.warpAffine(a,M,(x1-x0,y1-y0),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT); R=F[y0:y1,x0:x1]
    if add: R+=b[...,:3]*(al*bri)
    else: R*=1-b[...,3:]*al; R+=b[...,:3]*(al*bri)
def im(n,cut=None):
    a=pre(cv2.imread(I+n+'_c.png',-1)); a=a if cut is None else a[cut]; return mips(a)
MARCA=mips(pre(cv2.imread('../../noite-salvacao/marca.png',-1)))
BG0=np.load('../../noite-salvacao/letras/fundo.npy').astype(np.float32)[240:1680]; BG=cv2.resize(BG0,(W,H),interpolation=cv2.INTER_CUBIC)
yy,xx=np.mgrid[0:720,0:540].astype(np.float32)*2; ox,oy=1330.,-430.; an=np.arctan2(yy-oy,ox-xx); ds=np.hypot(yy-oy,ox-xx); raio=lambda c,w: np.exp(-((an-c)/w)**2); fall=np.exp(-ds/1500)*np.clip((ds-150)/500,0,1)
OURO=np.array([120,190,232],np.float32)/255
R1=((raio(.93,.10)+.55*raio(1.10,.05))*fall)[...,None]*OURO; R2=((raio(1.02,.05)+.5*raio(.80,.05))*fall)[...,None]*OURO
rg=np.random.default_rng(4); nz=sum(cv2.resize(rg.standard_normal((n,int(n*1.6))).astype(np.float32),(1600,1000),interpolation=cv2.INTER_CUBIC)*a for n,a in((3,1),(6,.6),(12,.35),(25,.18))); nz=cv2.GaussianBlur(np.clip((nz+.2)/2.2,0,1),(0,0),6); bx=np.clip(np.minimum(np.arange(1600),np.arange(1600)[::-1])/300,0,1); by_=np.clip(np.minimum(np.arange(1000),np.arange(1000)[::-1])/330,0,1); nz*=bx*by_[:,None]
NEV=[np.dstack([nz*78,nz*46,nz*24,nz]).astype(np.float32)]
_r=np.hypot(*np.mgrid[-300:301,-300:301]).astype(np.float32); gl=lambda s: np.exp(-(_r/s)**2)
HALO=mips(np.dstack([gl(120)*x for x in(105,170,215,255)]).astype(np.float32)); e_=(np.exp(-_r/42)*.75+gl(30)*1.0)*np.clip((300-_r)/120,0,1); ALMA=mips(np.dstack([e_*x for x in(165,222,250,255)]).astype(np.float32))
d_=np.hypot(*np.mgrid[-16:17,-16:17]); PO=[(np.exp(-(d_/5.)**2)[...,None]*np.array([110,178,220,255])).astype(np.float32)]
_y,_x=np.mgrid[-150:151,-300:301].astype(np.float32); _e=np.exp(-((_x/165)**2+(_y/52)**2)**1.3); ESC=mips(np.dstack([_e*6,_e*3,_e*1,_e]).astype(np.float32))
GR=[cv2.GaussianBlur(rg.standard_normal((H,W)).astype(np.float32),(0,0),.7)*1.6 for _ in range(3)]
# ---------- letras: Montserrat + Playfair Display, uma imagem por letra
CREME=(254,247,235); GOLD=(236,200,128); SS=1.0
FN=dict(s=('mont.ttf',390),g=('playfair.ttf',480),i=('playfairi.ttf',480))
def palavras(txt,f,tam,x,y,cor=CREME,alinha='c',tr=0.):
    """y = linha de base. devolve lista de letras posicionadas (medida real da fonte, com kerning)"""
    q=RS*2; ft=ImageFont.truetype(FT+FN[f][0],int(round(tam*q))); ft.set_variation_by_axes([FN[f][1]]); tr=tr*tam
    adv=[ft.getlength(txt[:i+1])-ft.getlength(txt[i]) for i in range(len(txt))]; tot=ft.getlength(txt)/q+tr*(len(txt)-1); x0=x-tot/2 if alinha=='c' else x; out=[]
    for i,c in enumerate(txt):
        if c==' ': continue
        b=ft.getbbox(c,anchor='ls'); p=int(tam*q*.16)+4; w,h=b[2]-b[0]+2*p,b[3]-b[1]+2*p
        m=Image.new('L',(w,h),0); ImageDraw.Draw(m).text((p-b[0],p-b[1]),c,font=ft,fill=255,anchor='ls'); A=np.asarray(m,np.float32)/255
        col=np.array(cor[::-1],np.float32); g=np.linspace(1.035,.955,h,dtype=np.float32)[:,None,None] if cor==GOLD else 1.; L=mips(np.dstack([np.clip(A[...,None]*col*g,0,255),A]).astype(np.float32))
        z=cv2.resize(A,None,fx=.25,fy=.25,interpolation=cv2.INTER_AREA); n=tam*q*.25; sh=np.zeros(z.shape+(4,),np.float32); sh[...,3]=cv2.GaussianBlur(z,(0,0),max(n*.05,1.2))*.62
        bl=cv2.GaussianBlur(L[2] if len(L)>2 else L[-1],(0,0),max(n*.075,1.5))
        out.append(dict(L=L,s=[sh],b=[bl],x=x0+adv[i]/q+tr*i+(b[0]+b[2])/2/q,y=y+(b[1]+b[3])/2/q,q=1/q,qb=4/q,tam=tam))
    return out
def mostra(F,G,t,t0,st,sai=99.,dsai=.7,sobe=None,dy=0,dx=0):
    k=1-io((t-sai)/dsai)
    if k<=0 or t<t0: return
    Z=[]
    for i,o in enumerate(G):
        u=t-t0-i*st; al=io(u/.75)
        if al<=0: continue
        Z.append((o,o['x']+dx,o['y']+(1-eo(u/1.15))*(sobe if sobe is not None else min(26,o['tam']*.3))-(1-k)*18+dy,al*k,io((u-.05)/.7)))
    for o,x,y,a,n in Z: blit(F,o['s'],x+.018*o['tam'],y+.035*o['tam'],o['qb'],0,a)
    for o,x,y,a,n in Z:
        if n<1: blit(F,o['b'],x,y,o['qb'],0,a*(1-n))
        blit(F,o['L'],x,y,o['q'],0,a*n)

FA=im('A'); FF=im('F'); FE=im('E'); FEF=im('Ef'); FD=im('D'); FP=im('Fp'); BI=im('biblia')
_y,_x=np.mgrid[-150:151,-300:301].astype(np.float32); _e=np.exp(-((_x/165)**2+(_y/52)**2)**1.3); ESC=mips(np.dstack([_e*6,_e*3,_e*1,_e]).astype(np.float32))
V='Não importa o quanto a pessoa conheça a Bíblia, se não a pratica, não é de Deus.'
C1=[palavras('Não importa','g',168,540,330,tr=-.025)]
C2=[palavras('o quanto','s',88,540,205),palavras('a pessoa','g',215,540,400,tr=-.03)]
C3=[palavras('conheça','s',88,540,205),palavras('a Bíblia,','g',235,540,430,tr=-.03)]
C4=[palavras('se não','s',88,540,205),palavras('a pratica,','i',225,540,410,GOLD,tr=-.03)]
C5=[palavras('não é','s',88,540,195),palavras('de Deus.','i',240,540,400,GOLD,tr=-.03)]
T2,T3,T4,T5,T6=3.6,7.3,11.2,14.9,18.5
FIM=[(palavras('Não importa o quanto a pessoa','s',57,540,180),T6+.55,.028),(palavras('conheça a Bíblia,','g',122,540,308,tr=-.025),T6+1.05,.045),(palavras('se não a pratica,','s',57,540,402),T6+1.6,.035),(palavras('não é de Deus.','i',150,540,548,GOLD,tr=-.025),T6+2.0,.06)]
def ent(t,t0,t1,d=.75): return io((t-t0+.08)/d)*(1-io((t-t1+.62)/.7))
yb=np.clip((np.arange(H)/RS-1060)/330,0,1); yb=(yb*yb*(3-2*yb))[:,None,None].astype(np.float32); NAVY=np.array([26,11,4],np.float32)
def poeira(F,t,n,x0,x1,y0,y1,vy,a,s0=.2,s1=.5):
    for i in range(n):
        u=(rnd(i,11)*.5+.5+t*.006*rnd(i,12))%1; v=(rnd(i,13)*.5+.5+t*vy*(1+rnd(i,15)*.5))%1; e=min(1,v*6,(1-v)*6); blit(F,PO,mix(x0,x1,u),mix(y0,y1,v),s0+s1*abs(rnd(i,16))**2,0,a*e*(.65+.35*math.sin(t*1.1+i*2)),add=True)
def quadro(t):
    F=BG*.66; tr=sum(math.exp(-((t-x)/.55)**2) for x in(T2,T3,T4,T5)); lz=mix(.35,.82,io((t-.2)/2.6))+.22*tr
    F+=cv2.resize((R1*(1+.08*math.sin(t*1.1))+R2*(.7+.3*math.sin(t*.8+2)))*(lz*150),(W,H),interpolation=cv2.INTER_LINEAR)
    for i,(x,y,a) in enumerate(((300,980,.5),(860,1100,.55))): blit(F,NEV,x+t*(7 if i else -5),y,1.6,0,a,add=True)
    # 1 bispo ensinando
    a=(1-io((t-T2+.62)/.7)) if t<T2+1 else 0
    if a>0:
        u=t/T2; s=.90*(1+.045*u); blit(F,HALO,520,760,2.6,0,.13*a,add=True); mostra(F,C1[0],t,.45,.085,T2-.65,sobe=70); blit(F,FA,430-10*u,800,s,0,a*io((t+.35)/.8),500/1568,740/2352)
    # 2 pessoas ouvindo
    a=ent(t,T2,T3)
    if a>0:
        u=(t-T2)/(T3-T2); s=.735*(1+.04*u); blit(F,FD,560-46*u,1010+14*(1-a),s,0,a,1268/2352,.5); mostra(F,C2[0],t,T2+.55,.05,T3-.7); mostra(F,C2[1],t,T2+.95,.08,T3-.65)
    # 3 a Biblia: a palavra nasce de tras dela
    a=ent(t,T3,T4)
    if a>0:
        u=(t-T3)/(T4-T3); e=eo((t-T3+.4)/2.2); y=930+(1-e)*110+7*math.sin(t*1.1); blit(F,HALO,560,820,3.2,0,.22*a,add=True); mostra(F,C3[0],t,T3+.6,.05,T4-.7); mostra(F,C3[1],t,T3+1.0,.09,T4-.65,sobe=230)
        blit(F,BI,540,y,.300*(1+.05*u),.5*math.sin(t*.7),a,.5,.47); poeira(F,t,46,250,860,300,900,-.10,.75*a,.22,.7)
    # 4 maos abertas
    a=ent(t,T4,T5)
    if a>0:
        u=(t-T4)/(T5-.65); s=.56*(1+.035*u); X=566; Y=1050+12*(1-a); blit(F,FEF,X-10*u,Y,s*1.02,0,a,.5,.5); mostra(F,C4[0],t,T4+.55,.055,T5-.7); mostra(F,C4[1],t,T4+.95,.085,T5-.4); blit(F,HALO,880,700,2.0,0,.12*a,add=True); blit(F,FE,X+14*u,Y,s,0,a,.5,.5); poeira(F,t,22,120,620,620,1150,-.07,.6*a)
    # 5 bispo orando -> 6 frase inteira
    a=io((t-T5+.08)/.8)
    if a>0:
        k=io((t-T6+.2)/2.2); u=t-T5; s=mix(.88,.735,k)*(1+.006*u); X=mix(545,555,k); Yb=mix(1500,1496,k); blit(F,FP,X,Yb,s,0,a,1035/2352,1.); F+=cv2.resize((R1+R2*.7)*(62*a),(W,H),interpolation=cv2.INTER_LINEAR)
        mostra(F,C5[0],t,T5+.5,.07,T6-.4); mostra(F,C5[1],t,T5+.95,.10,T6-.3)
        for G,t0,st in FIM: mostra(F,G,t,t0,st,sobe=16)
        blit(F,FF,X,Yb,s,0,a,1035/2352,1.)
    poeira(F,t,26,60,1020,60,1200,.012,.34)
    F*=1-.93*yb; F+=NAVY*.93*yb
    k=io((t-T6-.3)/1.8); blit(F,ESC,540,1284,1.1,0,(.5+.3*ent(t,T2,T3))*io((t-.2)/1)); blit(F,MARCA,540,mix(1284,1262,k),mix(250,430,k)/2125,0,mix(.85*io((t-.2)/1),1,k))
    t9=T6+3.6
    if t9<t<t9+1.6:
        p=(t-t9)/1.6; y0,y1=int(1190*RS),int(1335*RS); Yy,Xx=np.mgrid[y0:y1,0:W].astype(np.float32)/RS; r=np.exp(-(((Xx-(500+330*p))+(Yy-1262)*.5)/25)**2)[...,None]; R=F[y0:y1]; R+=R*r*np.clip((R[...,2:3]-90)/90,0,1)*np.clip((R[...,1:2]-55)/50,0,1)*.5*math.sin(math.pi*p)
    return F
def frame(i): A=quadro(i/FPS)*io((i/FPS+.8)/1.1); return np.clip(A+GR[i%3][...,None],0,255).astype(np.uint8)
def lote(a):
    i0,i1,f=a; p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-c:v','libx264','-threads','1','-crf','15','-preset','fast','-pix_fmt','yuv420p','-vf','scale=out_color_matrix=bt709:out_range=tv','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',f],stdin=subprocess.PIPE)
    for i in range(i0,i1): p.stdin.write(frame(i).tobytes())
    p.stdin.close(); p.wait(); return f
if __name__=='__main__':
    if sys.argv[1]=='folha':
        ts=[float(x) for x in sys.argv[3].split(',')]; n=int(sys.argv[4])
        with Pool(4) as p: fs=p.map(frame,[int(t*FPS) for t in ts],chunksize=1)
        fs=[cv2.resize(f,(480,640),interpolation=cv2.INTER_AREA) for f in fs]
        for f,t in zip(fs,ts): cv2.putText(f,f'{t}',(8,24),0,.6,(80,255,80),2)
        while len(fs)%n: fs.append(fs[0]*0)
        cv2.imwrite(sys.argv[2],np.vstack([np.hstack(fs[i:i+n]) for i in range(0,len(fs),n)]))
    else:
        N=int(DUR*FPS); b=[(i,min(i+28,N),f'p{i:04d}.mp4') for i in range(0,N,28)]
        with Pool(4) as p: r=p.map(lote,b,chunksize=1)
        open('l.txt','w').write(''.join(f"file '{f}'\n" for f in r)); subprocess.run(['ffmpeg','-v','error','-y','-f','concat','-i','l.txt','-c','copy','../mudo.mp4'],check=True); print('pronto')
