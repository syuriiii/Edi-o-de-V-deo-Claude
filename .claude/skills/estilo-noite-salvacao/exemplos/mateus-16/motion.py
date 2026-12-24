import cv2,numpy as np,sys,math,subprocess,os
from PIL import Image,ImageDraw,ImageFont
from multiprocessing import Pool
cv2.setNumThreads(1)
RS=float(os.environ.get('RS','2')); FPS,DUR=24,28.0; W,H=int(1080*RS),int(1440*RS); I='../img/'; FT='../fontes/'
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
# ---------- pecas
PEN=im('penhasco'); TER=im('terra'); TRV=im('trave'); COL=im('coluna'); PRA=pre(cv2.imread(I+'prato_c.png',-1)); MAO=im('mao')
yy,xx=np.mgrid[0:2048,0:1536].astype(np.float32); arco=1590+80*np.sqrt(np.clip(1-((xx-766)/548)**2,0,1)); fr=np.clip((yy-arco+3)/3,0,1)[...,None]; PFR=mips(PRA*fr); PRA=mips(PRA)
_p=cv2.resize(PEN[0],None,fx=.25,fy=.25,interpolation=cv2.INTER_AREA)[330:]; FRENTE=mips(cv2.GaussianBlur(np.pad(_p,((60,0),(0,0),(0,0))),(0,0),9)*np.array([.28,.28,.28,1],np.float32))
AR=cv2.imread(I+'areia.png').astype(np.float32); AR=cv2.resize(AR,(1091,1457),interpolation=cv2.INTER_AREA)   # areia em 1080
Y0=770; env=cv2.GaussianBlur(AR.max(2),(0,0),sigmaX=5,sigmaY=60); tx=AR[Y0:]; tx=np.concatenate([tx[::-1],tx,tx[::-1]],0); nh=1457-Y0
def areia(t):
    o=AR.copy(); T=1.5; v=210.
    A=0
    for ph in(0.,.5):
        u=(t/T+ph)%1; w=1-abs(2*u-1); d=u*T*v; M=np.array([[1,0,0],[0,1,-nh+d]],np.float32); A=A+cv2.warpAffine(tx,M,(1091,nh),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)*w
    e=env[Y0:,:,None]; ea=cv2.GaussianBlur(A.max(2),(0,0),sigmaX=5,sigmaY=60)[...,None]; A=A*np.clip(e/(ea+6),0,1.4); k=np.clip(np.arange(nh)/90,0,1)[:,None,None]; o[Y0:]=o[Y0:]*(1-k)+A*k; return o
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
C1=[palavras('Pois que aproveita','s',84,540,190),palavras('ao homem','g',182,540,375,tr=-.025)]
C2=[palavras('ganhar','s',88,540,188),palavras('o mundo','g',198,540,366,tr=-.03),palavras('inteiro,','g',198,540,545,tr=-.03)]
C3=[palavras('se perder a sua','s',88,540,192),palavras('alma?','i',290,540,448,GOLD,tr=-.03)]
C4=[palavras('Ou que dará o homem','s',74,540,186),palavras('em recompensa','s',74,540,274),palavras('da sua alma?','i',158,540,436,GOLD,tr=-.025)]
X=106; FIM=[(palavras('Pois que aproveita ao homem','s',59,X,168,alinha='e'),19.75,.028),(palavras('ganhar','s',59,X,240,alinha='e'),20.35,.035),
 (palavras('o mundo','g',182,X-4,398,alinha='e',tr=-.03),20.55,.06),(palavras('inteiro,','g',182,X-4,558,alinha='e',tr=-.03),20.9,.06),
 (palavras('se perder a','s',59,X,650,alinha='e'),21.35,.035),(palavras('sua alma?','i',142,X-4,772,GOLD,alinha='e',tr=-.02),21.6,.06),
 (palavras('Ou que dará o homem em','s',59,X,866,alinha='e'),22.1,.028),(palavras('recompensa da','s',59,X,938,alinha='e'),22.6,.032),(palavras('sua alma?','i',142,X-4,1060,GOLD,alinha='e',tr=-.02),22.95,.06),
 (palavras('Mateus 16:26','s',40,X+2,1130,GOLD,alinha='e',tr=.09),23.6,.03)]
V='Pois que aproveita ao homem ganhar o mundo inteiro, se perder a sua alma? Ou que dará o homem em recompensa da sua alma? Mateus 16:26'
T2,T3,T4,T5=4.7,9.6,14.35,19.2
SOMB=(1-.40*np.clip(1-(yy-60)/760,0,1)); 
def quadro(t):
    f5=io((t-T5)/1.6); F=BG*mix(.62,1,f5)
    # luz (canto superior direito, a mesma da arte)
    lz=mix(.30,.85,io((t-.6)/3.2)); lz=mix(lz,.55,io((t-T3)/1)); lz=mix(lz,.8,io((t-T4)/1.5)); lz*=1-f5
    if t>24: lz+=.09*(.5-.5*math.cos((t-24)*1.2))
    if lz>.01: F+=cv2.resize((R1*(1+.08*math.sin(t*1.1))+R2*(.7+.3*math.sin(t*.8+2)))*(lz*150),(W,H),interpolation=cv2.INTER_LINEAR)
    c3=io((t-T3+.35)/1.5); c4=io((t-T4+.35)/1.5); z=1+.05*cl(t/T3)   # camera
    # nevoa em profundidade
    for i,(x,y,s,a) in enumerate(((300,980,1.0,.55),(860,1150,1.2,.6))): blit(F,NEV,x+t*(7 if i else -5),y+c3*260,s*1.5,0,a*(1-f5)*(1-.6*c4),add=True)
    # cartela 2 fica ATRAS do planeta: as letras nascem de tras dele
    mostra(F,C1[0],t,.35,.05,T2-.45,dx=-t*1.5); mostra(F,C1[1],t,1.25,.08,T2-.4,dx=-t*1.5)
    # planeta
    e2=eo((t-T2+.5)/3.4); pv=(210+(-330)*0); 
    ang=8.5*(io((t-16.6)/2.2))-1.1*math.exp(-max(t-18.6,0)*1.3)*math.sin(max(t-18.6,0)*3.2)*io((t-18.6)/.3)
    a=math.radians(ang); BX,BY=540,600+(1-c4)*620; ARM=330*.87; L_=(BX-ARM*math.cos(a),BY-ARM*math.sin(a)+20); R_=(BX+ARM*math.cos(a),BY+ARM*math.sin(a)+20); PS=.285*.87; dp=(1590-187)*PS
    if t>T2-.6 and f5<1:
        x,y,d=670,mix(2060,1185,e2),1120*z; x=mix(x,760,c3);y=mix(y,1330,c3);d=mix(d,1250,c3)
        xs,ys=L_[0]+.6*math.sin(t*.9),L_[1]+dp-54; k=io((t-T4+.2)/1.9); x=mix(x,xs,k);y=mix(y,ys,k);d=math.exp(mix(math.log(d),math.log(186),k)); br=mix(1,.42,c3); br=mix(br,1.05,k); 
        if k<.98: blit(F,HALO,x+d*.30,y-d*.30,d/300,0,.42*br*(1-k)*(1-f5),add=True)
        plan=(x,y,d/2678,-6+t*.55,br)
    else: plan=None
    if t<T3+1: 
        mostra(F,C2[0],t,T2+.75,.06,T3-.4,dy=-c3*60); mostra(F,C2[1],t,T2+1.15,.10,T3-.35,sobe=230,dy=-c3*60); mostra(F,C2[2],t,T2+1.85,.09,T3-.3,sobe=190,dy=-c3*60)
    if t>T4-.4 and f5<1:   # balanca: coluna, prato de tras, planeta/alma, frente do prato, braco
        A=c4*(1-f5); blit(F,HALO,540,1200+(1-c4)*620,1.9,0,.10*A,add=True); blit(F,COL,540,BY,.283*.87,0,A,.5,150/2688)
        for P in(L_,R_): blit(F,PRA,P[0],P[1],PS,.35*math.sin(t*.9),A,766/1536,187/2048)
    if plan: blit(F,TER,plan[0],plan[1],plan[2],plan[3],1-f5,bri=plan[4])
    if t>T4-.4:
        s1=io((t-15.7)/1.3); pul=1+.05*math.sin(t*2.1); vx=io((t-T5-.0)/2.3); ax_,ay_=R_[0],R_[1]+dp-45-(1-s1)*150
        sx=mix(ax_,1150,vx);sy=mix(ay_,-60,vx**1.0)-150*math.sin(math.pi*vx)*.3; 
        blit(F,ALMA,sx,sy,1.05*pul,0,s1*(1-io((t-T5-1.7)/.7)),add=True)
    if t>T4-.4 and f5<1:
        A=c4*(1-f5)
        for P in(L_,R_): blit(F,PFR,P[0],P[1],PS,.35*math.sin(t*.9),A,766/1536,187/2048)
        blit(F,TRV,BX,BY,.379*.87,ang,A,1018/2048,490/1024)
    # penhasco + rocha desfocada na frente
    if t<T3+1.4:
        s=.434*z; blit(F,PEN,338-14*t/5,1235+c3*1250,s,0,1-io((c3-.7)/.3),918/2880,2120/2880)
        blit(F,FRENTE,560-t*16,1500+c3*1300-10*t/5,2.3,0,1-io((c3-.7)/.3),.5,.15)
    # letras de "alma?" ficam atras da mao
    mostra(F,C3[0],t,T3+.75,.045,T4-.4); mostra(F,C3[1],t,T3+1.35,.12,T4-.35)
    if T3-.4<t<T4+1.2:
        e=eo((t-T3+.35)/2.4); q=io((t-T4+.35)/1.3); x=-30-(1-e)*1000-q*760-6*math.cos(t*.7); y=360+(1-e)*60+q*120+5*math.sin(t*.8); A=io((t-T3+.35)/.3)*(1-q)
        blit(F,MAO,x,y,.44,0,A,0,0); blit(F,[np.dstack([areia(t),np.zeros((1457,1091),np.float32)])],x,y,1.0,0,A*1.05,0,0,add=True)
        for i in range(34):   # graos perto da lente
            u=(rnd(i,3)*.5+.5+t*(.22+.12*abs(rnd(i,4))))%1; blit(F,PO,x+560+rnd(i,5)*330+14*math.sin(t+i),y+640+u*520,.35+.75*abs(rnd(i,6))**2,0,A*(1-u)*.55,add=True)
    # poeira na luz
    if f5<1:
        for i in range(34):
            u=(rnd(i,11)*.5+.5+t*.006*(1+rnd(i,12)*.5))%1; v=(rnd(i,13)*.5+.5+t*.012*(1+rnd(i,15)*.5))%1; blit(F,PO,960-u*430-v*330,v*1150,.2+.3*abs(rnd(i,16)),0,(1-f5)*(.3+.28*math.sin(t*.9+i*2)),add=True)
    mostra(F,C4[0],t,T4+.7,.04,T5-.35); mostra(F,C4[1],t,T4+1.45,.045,T5-.3); mostra(F,C4[2],t,T4+2.3,.075,T5-.25)
    for G,t0,st in FIM: mostra(F,G,t,t0,st,sobe=14)
    k=io((t-19.7)/1.9); b0=int(1190*RS); g=(.5*(1-k)*np.clip((np.arange(H-b0)/RS)/120,0,1))[:,None,None]; F[b0:]*=1-g
    blit(F,ESC,540,1284,1.,0,.72*(1-k)*io((t-.2)/1))
    blit(F,MARCA,540,mix(1284,1236,k),mix(250,440,k)/2125,0,mix(.8*io((t-.2)/1),1,k))
    if 24.3<t<26:
        p=(t-24.3)/1.7; y0,y1=int(1165*RS),int(1310*RS); Yy,Xx=np.mgrid[y0:y1,0:W].astype(np.float32)/RS; r=np.exp(-(((Xx-(500+330*p))+(Yy-1236)*.5)/26)**2)[...,None]; R=F[y0:y1]; R+=R*r*np.clip((R[...,2:3]-90)/90,0,1)*np.clip((R[...,1:2]-55)/50,0,1)*.55*math.sin(math.pi*p)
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
