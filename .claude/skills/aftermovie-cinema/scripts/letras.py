"""Letra que mora na cena. Projeta (luz) ou pinta (tinta) o texto na parede do take: herda textura, luz e grao do quadro, mas fica RETA E PARADA na tela (pedido do usuario: nada de letra andando com a camera)
e passa por tras de quem esta na frente. Tipografia da logo: linha FINA espacada + linha FORTE, as duas na mesma largura (Cinzel 400 x 900).
  letras.py foto OUT t ...        confere quadros
  letras.py filme LISTA OUT N     LISTA = arq:quadro:quantos,...  (mesma sintaxe do tela.py)
"""
import sys,os,json,subprocess,numpy as np,cv2; from PIL import Image,ImageDraw,ImageFont; from concurrent.futures import ProcessPoolExecutor as X
P=os.environ.get('PROJETO',os.getcwd()).rstrip('/')+'/'; sys.path[:0]=[P]; W,H,FPS=1920,1080,30; cv2.setNumThreads(1); import plano as pl
C=set(round(x['t0']*FPS) for x in pl.T)      # quadros de corte
from textos import EV      # textos.py do projeto (o da skill e o exemplo)
eo=lambda x:1-(1-np.clip(x,0,1))**3; sm=lambda x:(lambda u:u*u*(3-2*u))(np.clip(x,0,1))
FN={}
def fonte(e,s):
    k=(e,s)
    if k not in FN: f=ImageFont.truetype(P+'fontes/Cinzel.ttf',s); f.set_variation_by_axes([900 if e=='forte' else 400]); FN[k]=f
    return FN[k]
def bloco(linhas,w):
    """linhas justificadas na largura w, coladas como na logo; devolve letras [(mascara,x,y,t)] e altura"""
    out=[]; y=0; hf=None
    med=lambda t,e,s,tr:sum(fonte(e,s).getlength(c)+tr for c in t)-tr
    alt=lambda e,s:-fonte(e,s).getbbox('H',anchor='ls')[1]
    tam=[]; 
    for t,e,_ in linhas: tam.append(int(200*w/med(t,e,200,-3)) if e=='forte' else None)
    caps=[alt('forte',s) for s in tam if s]; ref=min(caps) if caps else w*.16
    for i,(t,e,ti) in enumerate(linhas):
        if e=='forte': s=tam[i]; tr=-3*s/200
        else:
            s=int(ref*.60/.7) if caps else int(200*w/med(t,e,200,20)); L=med(t,e,s,0)
            if L>w*.96: s=int(s*w*.96/L); L=med(t,e,s,0)
            tr=min((w-L)/max(1,len(t)-1),s*.42)      # a fina abre ate encostar nas bordas da forte, sem esgarcar
        cap=alt(e,s); L=med(t,e,s,tr); x=(w-L)/2 if e!='forte' else 0; y+=cap; f=fonte(e,s)
        for k,c in enumerate(t):
            if c!=' ':
                b=f.getbbox(c,anchor='ls'); m=Image.new('L',(b[2]-b[0]+8,b[3]-b[1]+8),0); ImageDraw.Draw(m).text((4-b[0],4-b[1]),c,font=f,fill=255,anchor='ls')
                out.append((np.asarray(m,np.float32)/255,int(x+b[0]-4),int(y+b[1]-4),ti+k*.028,i))
            x+=f.getlength(c)+tr
        y+=int(ref*((.32 if 'Q' in t else .17) if caps else .3))
    return out,y
def guiado(I,p,r=6,e=1e-3):
    b=lambda a:cv2.boxFilter(a,-1,(2*r+1,2*r+1)); mi,mp=b(I),b(p); a=(b(I*p)-mi*mp)/(b(I*I)-mi*mi+e); return np.clip(b(a)*I+b(mp-a*mi),0,1)
def recorte(q,ev,ant,i):
    """1 = gente na frente. 'parede': aprende a cor da parede (retangulos) x gente (retangulos) por GrabCut; 'ceu': claro = ceu; 'png': recorte pronto"""
    m=ev.get('mat')
    if not m: return None
    if m=='png': a=cv2.imread(P+f'rm/public/take/pessoa/{i}.png',-1); return a[...,3].astype(np.float32)/255 if a is not None else ant
    g=cv2.cvtColor(q,cv2.COLOR_BGR2GRAY).astype(np.float32)/255
    if m=='ceu': a,b=ev['ceu']; return 1-sm((cv2.GaussianBlur(g,(0,0),1.2)-a)/(b-a))
    s=cv2.resize(q,(480,270),interpolation=cv2.INTER_AREA); k=np.full((270,480),cv2.GC_PR_FGD,np.uint8); R=lambda r:np.s_[r[1]//4:r[3]//4,r[0]//4:r[2]//4]
    if ant is not None: z=cv2.resize(ant,(480,270)); k[z<.5]=cv2.GC_PR_BGD
    for r in ev['parede']: k[R(r)]=cv2.GC_PR_BGD if ant is None else k[R(r)]; 
    for r in ev['parede']:
        x0,y0,x1,y1=r; dx,dy=(x1-x0)//4,(y1-y0)//4; k[R((x0+dx,y0+dy,x1-dx,y1-dy))]=cv2.GC_BGD
    for r in ev['gente']: k[R(r)]=cv2.GC_FGD
    cv2.grabCut(s,k,None,np.zeros((1,65)),np.zeros((1,65)),4 if ant is None else 2,cv2.GC_INIT_WITH_MASK); f=((k==1)|(k==3)).astype(np.uint8); f=cv2.morphologyEx(f,cv2.MORPH_OPEN,np.ones((3,3),np.uint8))
    n,l,st,_=cv2.connectedComponentsWithStats(f)
    for j in range(1,n):
        if st[j,4]<500: f[l==j]=0
    f=cv2.morphologyEx(f,cv2.MORPH_CLOSE,np.ones((5,5),np.uint8)); G=cv2.resize(g,(960,540),interpolation=cv2.INTER_AREA); a=guiado(G,cv2.resize(f.astype(np.float32),(960,540)),7,4e-4); a=cv2.resize(np.clip((a-.25)/.5,0,1),(W,H)); return a if ant is None else ant*.35+a*.65
def anda(p0,p1,mt,M):
    k=None if mt is None else (cv2.resize(mt,(960,540))<.25).astype(np.uint8)*255; v=cv2.goodFeaturesToTrack(p0,160,.004,14,mask=k)
    if v is None or len(v)<10: v=cv2.goodFeaturesToTrack(p0,160,.004,14)
    if v is None or len(v)<10: return M
    n,s,_=cv2.calcOpticalFlowPyrLK(p0,p1,v,None,winSize=(25,25)); o=s[:,0]==1
    if o.sum()<8: return M
    T,_=cv2.estimateAffinePartial2D(v[o]*2,n[o]*2,ransacReprojThreshold=1.5)
    if T is None or abs(np.hypot(T[0,0],T[1,0])-1)>.03 or np.abs(T[:,2]).max()>90: return M
    return np.vstack([T,[0,0,1]])@M
_X,_Y=np.meshgrid(np.arange(W,dtype=np.float32),np.arange(H,dtype=np.float32))
def brilho(ev,t):
    a=max(l[3] for l in ev['L'])+ev.get('luz_em',.12); u=(t-a)/.75
    if not 0<u<1: return 1.
    c=ev['x']-200+(ev['w']+400)*u; return (1+1.5*np.sin(np.pi*u)*np.exp(-((_X+_Y*.35-ev['y']*.35-c)/85)**2))[...,None]
def poe(q,ev,mt,M,t):
    F=(q.astype(np.float32)/255)**2.2; out=F; m=np.zeros((H,W),np.float32)
    for c,x,y,ti,_ in ev['L']:
        e=eo((t-ti)/.22)
        if e<=0: continue
        h,w=c.shape; d=int(round((1-e)*h*ev.get('sobe',.55))); c=c[:h-d] if d else c; h=h-d; x+=ev['x']; y+=ev['y']+d; X0,Y0,X1,Y1=max(x,0),max(y,0),min(x+w,W),min(y+h,H)
        if X1<=X0 or Y1<=Y0: continue
        k=c[Y0-y:Y1-y,X0-x:X1-x]*e; m[Y0:Y1,X0:X1]=np.maximum(m[Y0:Y1,X0:X1],k)
    if m.max()<=0: return q
    s=ev.get('desf',.7); m=cv2.warpAffine(m,M[:2],(W,H)) if M is not None else m; m=cv2.GaussianBlur(m,(0,0),s)
    if 'sai' in ev: m*=1-sm((t-ev['sai'])/.2)
    g=F.mean(2); lo=cv2.GaussianBlur(cv2.resize(g,(W//4,H//4)),(0,0),5); lo=cv2.resize(lo,(W,H)); tx=np.clip((g+.004)/(lo+.004),.35,1.9)**ev.get('tex',1.3)      # relevo da parede
    if 'foco' in ev: fx,fy,r=ev['foco']; yy,xx=np.mgrid[0:H,0:W].astype(np.float32); m=m*(.18+.95*np.exp(-np.hypot(xx-fx,yy-fy)/r))
    op=m if mt is None else m*(1-mt); cor=np.float32(ev.get('cor',(.62,.84,1.)))    # BGR da luz
    if ev['modo']=='luz':
        alvo=ev.get('alvo',.86); base=np.clip(tx,0,1.6)[...,None]*cor*alvo*brilho(ev,t)*(.55+.45*np.clip(lo/max(1e-4,np.percentile(lo[m>.3],70) if (m>.3).any() else .1),0,1.4))[...,None]
        k=ev.get('op',.88); out=F*(1-op[...,None]*k)+base*op[...,None]*k
        hal=cv2.resize(cv2.GaussianBlur(cv2.resize(op,(W//8,H//8)),(0,0),9),(W,H))[...,None]; out=out*(1+hal*ev.get('halo',.9)*cor)+hal*cor*.012           # a luz da palavra espalha na parede
        if mt is not None: out+=(cv2.GaussianBlur(mt,(0,0),9)*mt*(1-mt)*4)[...,None]*hal*cor*.10
    else:
        k=ev.get('op',.82); ti=np.float32(ev.get('tinta',(.20,.10,.05))); out=F*(1-op[...,None]*k*np.clip(2-tx,.55,1)[...,None]*(1-ti))
    return (np.clip(out,0,1)**(1/2.2)*255+.5).astype(np.uint8)
for ev in EV: ev['L'],ev['alt']=bloco(ev['linhas'],ev['w'])
def ancora(ev,Ms):
    """a letra fica no lugar escolhido no MEIO do take; se a camera treme demais, ela desliza e nao sai da margem"""
    I=np.linalg.inv(Ms[int(len(Ms)*ev.get('anc',.5))]); o=[]; d=[]
    for M in Ms:
        T=M@I; q=T@np.float64([[ev['x'],ev['x']+ev['w'],ev['x'],ev['x']+ev['w']],[ev['y']]*2+[ev['y']+ev['alt']]*2,[1]*4]); a,b=q[0].min(),q[0].max(); c,e=q[1].min(),q[1].max()
        my=ev.get('my',44); d.append([max(0,54-a)-max(0,b-1866),max(0,my-c)-max(0,e-(1080-my))]); o.append(T)
    d=np.float64(d); n=len(d); k=np.ones(9)/9; d=np.stack([np.convolve(np.r_[[d[0,z]]*4,d[:,z],[d[-1,z]]*4],k,'valid') for z in(0,1)],1)
    for T,x in zip(o,d): T[:2,2]+=x
    return o
def trecho(ler,a,b):
    """gera (i,quadro) de a ate b; mascara e rastreio recomecam em cada corte"""
    buf=[]
    def solta():
        for n,ev in enumerate(EV):
            K=[z for z in buf if n in z[2]]; g=[]
            for z in K+[None]:
                if g and (z is None or z[0] in C):
                    for y,T in zip(g,ancora(ev,[y[2][n][2] for y in g]) if ev.get('anda') else [None]*len(g)): y[1]=poe(y[1],ev,y[2][n][1],T,y[0]/FPS+1e-6)
                    g=[]
                if z is not None: g.append(z)
        for z in buf: yield z[0],z[1]
        buf.clear()
    for i in range(a,b):
        q=ler(i); t=i/FPS+1e-6; st={}; p=None
        for n,ev in enumerate(EV):
            if not ev['a']<=t<ev['b']: continue
            z=buf[-1][2].get(n) if buf else None
            if p is None: p=cv2.resize(cv2.cvtColor(q,cv2.COLOR_BGR2GRAY),(960,540),interpolation=cv2.INTER_AREA)
            if z is None or i in C: mt=recorte(q,ev,None,i); M=np.eye(3)
            else: mt=recorte(q,ev,z[1],i); M=anda(z[0],p,mt,z[2]) if ev.get('anda') else z[2]
            st[n]=(p,mt,M)
        if not st:
            yield from solta(); yield i,q
        else:
            if i in C: yield from solta()
            buf.append([i,q,st])
    yield from solta()
def abre(f,z,n): return subprocess.Popen(['ffmpeg','-v','error','-ss',f'{z/FPS:.5f}','-i',f,'-frames:v',str(n),'-vf','scale=in_range=auto:out_range=pc','-f','rawvideo','-pix_fmt','bgr24','-'],stdout=subprocess.PIPE)
def ped(a):
    L,x,y,o=a; w=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r','30','-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv','-c:v','libx264','-preset','veryfast','-crf','12','-g','15','-threads','1','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',o],stdin=subprocess.PIPE)
    def fl():
        p=0
        for f,z,n in L:
            u,v=max(x,p),min(y,p+n)
            if v>u:
                r=abre(f,z+u-p,v-u)
                for _ in range(v-u): yield np.frombuffer(r.stdout.read(W*H*3),np.uint8).reshape(H,W,3)
            p+=n
    g=fl()
    for _,q in trecho(lambda i:next(g),x,y): w.stdin.write(q.tobytes())
    w.stdin.close(); w.wait(); return o
if __name__=='__main__':
    L=[(f,int(a),int(b)) for f,a,b in (x.rsplit(':',2) for x in sys.argv[2].split(','))]
    if sys.argv[1]=='foto':
        def um(t,L=L):
            i=int(round(t*FPS)); c=max([k for k in C if k<=i]); c=max(c,min([int(np.ceil(e['a']*FPS)) for e in EV if e['a']<=t<e['b']]+[i])); fi=min([int(np.ceil(e['b']*FPS)) for e in EV if e['a']<=t<e['b']]+[i+1]); fi=min([fi]+[k for k in C if k>i]); o=f'{sys.argv[3]}/{i:04d}.png'; ped((L,c,fi,o[:-4]+'.mp4')); subprocess.run(['ffmpeg','-v','error','-y','-i',o[:-4]+'.mp4','-vf',f'select=eq(n\\,{i-c})','-frames:v','1','-update','1',o]); return o
        from concurrent.futures import ThreadPoolExecutor as Y
        os.makedirs(sys.argv[3],exist_ok=True)
        with Y(4) as e: list(e.map(um,map(float,sys.argv[4:])))
    else:
        o,n=sys.argv[3],int(sys.argv[4]); assert sum(x[2] for x in L)==n,(sum(x[2] for x in L),n); K=[0]                    # blocos comecam num corte, para a mascara nao quebrar no meio
        for c in sorted(C):
            if c-K[-1]>150: K.append(c)
        K.append(n); J=[(L,a,b,f'{o}.{k}.mp4') for k,(a,b) in enumerate(zip(K,K[1:]))]
        with X(4) as e: l=list(e.map(ped,J))
        open(o+'.txt','w').write(''.join(f"file '{os.path.abspath(z)}'\n" for z in l)); subprocess.run(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i',o+'.txt','-c','copy',o],check=True)
