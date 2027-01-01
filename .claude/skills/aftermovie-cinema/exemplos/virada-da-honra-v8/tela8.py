# acabamento: a trama de LED do estilo doc-led em tudo, menos na historia (la so grao e vinheta)
import os,sys,subprocess,numpy as np,cv2; from concurrent.futures import ProcessPoolExecutor as X
W,H,FPS=1920,1080,30; TARJA=106; cv2.setNumThreads(1)
yy,xx=np.mgrid[0:H,0:W].astype(np.float32); R=np.hypot((xx-W/2)/(W/2),(yy-H/2)/(H/2))/1.414; BO=(np.clip((R-.52)/.48,0,1)**1.4)[...,None]
_l=lambda n,d:np.clip(np.cos(2*np.pi*(np.arange(n)+d)/4.6),0,1)**1.6
LED=np.stack([1-(1-_l(H,d)[:,None])*(1-_l(W,d)[None,:]) for d in(-.25,0,.25)],2).astype(np.float32)
# copia de cinema: brilho quente em volta da luz (halacao), sombra puxando pro azul da arte e luz pro cobre, ombro macio no branco. Igual no filme inteiro: e o que costura take, foto e motion
HAL=np.array([.26,.40,.62],np.float32); _x=np.linspace(0,1,256,dtype=np.float32); _s=(1-_x)**2.2; _a=_x**1.6*(1-_x)*4
COPIA=[np.clip((_x+.10*(_x-.5)*4*_x*(1-_x)+a*_s+b*_a)*255,0,255).astype(np.float32) for a,b in((.030,-.030),(.010,.004),(.000,.030))]
def copia(F): return np.stack([np.interp(F[...,c],np.arange(256),COPIA[c]).astype(np.float32) for c in range(3)],2)
def tela(q,i):   # v8: m = quadro equivalente na v7 (o comeco cresceu 693 quadros e a oracao 678)
    m=i if i<281 else 600 if i<1552 else i-693 if i<2747 else 2264 if i<3563 else i-1207 if i<4055 else 600 if i<4710 else i-1862
    if 1150<=m<1525: q=q.copy(); q[:TARJA]=0; q[H-TARJA:]=0   # a luz da passagem nao vaza na tarja
    j=m if m<858 else 1200 if m<1732 else m-164 if m<2473 else m-211   # v7: o video ganhou 164 quadros na historia e 47 na roda; as faixas abaixo seguem o tempo antigo
    t=j/FPS; k=1. if t<8.58 else 0.   # trama de LED so na abertura (o ano la fora). A igreja entra limpa: a qualidade do take fica como veio
    ig=(8.58<=t<28.08) or (54.9<=t<62.94) or (66.99<=t<73.07); q0=.35 if ig else 1.; v=min(max((i-1490)/50,0),1) if i<1552 else 0; v=v*v*(3-2*v); q0+=(1-q0)*v; hg=(.30+.70*v) if ig else 1; gr=(1.4+v) if ig else 2.4   # a volta no tempo leva a cor da igreja ate a da historia aos poucos; em cima dos takes a copia de cinema entra leve: nada de preset
    F=q.astype(np.float32); p=cv2.resize(q,(W//4,H//4),interpolation=cv2.INTER_AREA); F=F*(1-BO*.8*k)+cv2.resize(cv2.GaussianBlur(p,(0,0),1.5),(W,H))*BO*.8*k
    h=cv2.resize(cv2.GaussianBlur(cv2.subtract(p,(165,165,165)),(0,0),7),(W,H)); F+=h.astype(np.float32)*HAL*hg
    if k>0:
        for c,s in((0,-1),(2,1)): e=1+s*.0013*k; F[...,c]=cv2.warpAffine(F[...,c],np.float32([[e,0,W/2*(1-e)+s*.7*k],[0,e,H/2*(1-e)]]),(W,H),borderMode=cv2.BORDER_REPLICATE)
        L=np.clip(F,0,255).mean(2,keepdims=True)/255; F*=1+k*(.12-(.34-.20*L)*LED)
    F=np.clip(F,0,255); F=F+(copia(F)-F)*q0
    if 1150<=m<1525: F[:TARJA]=0; F[H-TARJA:]=0
    n=np.random.default_rng(i).normal(0,gr,(H//2,W//2)).astype(np.float32); return np.clip(F+cv2.resize(n,(W,H))[...,None],0,255).astype(np.uint8)
def ped(a):
    e,s,x,y,k,z=a; o=f'{s}.{k}.mp4'; r=subprocess.Popen(['ffmpeg','-v','error','-ss',str(z/FPS),'-i',e,'-frames:v',str(y-x),'-vf','scale=in_range=auto:out_range=pc','-f','rawvideo','-pix_fmt','bgr24','-'],stdout=subprocess.PIPE); w=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r','30','-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv','-c:v','libx264','-preset','veryfast','-crf','17','-threads','1','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',o],stdin=subprocess.PIPE)
    for i in range(x,y):
        b=r.stdout.read(W*H*3)
        if len(b)<W*H*3: break
        w.stdin.write(tela(np.frombuffer(b,np.uint8).reshape(H,W,3),i).tobytes())
    w.stdin.close(); w.wait(); return o
if __name__=='__main__':
    if sys.argv[1]=='foto':
        for a in sys.argv[2:]: i=int(a.split('/')[-1].split('.')[0]); cv2.imwrite(a,tela(cv2.imread(a),i))
    else:
        # ENTRADA.mp4 SAIDA.mp4 N   ou   lista "arquivo:primeiro_quadro:quantos,..." no lugar da entrada (junta trechos refeitos sem perder qualidade)
        e,s,n=sys.argv[1],sys.argv[2],int(sys.argv[3]); L=[(e,0,n)] if ':' not in e else [(f,int(a),int(b)) for f,a,b in (x.rsplit(':',2) for x in e.split(','))]
        assert sum(x[2] for x in L)==n,'os trechos nao somam N'
        J=[]; o=0
        for f,a,b in L:
            for q in range(0,b,350): m=min(350,b-q); J.append((f,s,o,o+m,len(J),a+q)); o+=m
        with X(4) as ex: l=list(ex.map(ped,J))
        open(s+'.txt','w').write(''.join(f"file '{os.path.abspath(o)}'\n" for o in l)); subprocess.run(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i',s+'.txt','-c','copy',s],check=True)
