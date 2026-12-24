# Take inteiro, sem corte, sem zoom e sem desfoque: reduz para 1080x1920, 30 fps, e trata a cor.
# uso: python3 preparar_takes.py takes.json [nome ...]
# takes.json: {"nome":{"arquivo":"bruto/x.mp4","exposicao":1.05,"teto":0.4,"folga":false}}
#   exposicao .95-1.2 (contraluz pede mais) | teto 0-.55 = escurece a parte de cima (teto/lampada) | folga = 1200x2132, para zoom leve
import sys,json,subprocess,os,functools,numpy as np,cv2
cv2.setNumThreads(1)
@functools.lru_cache(None)
def tab(exp,stock):
    v=np.arange(256,dtype=np.float32)/255; L=np.zeros((256,1,3),np.float32)
    x=v*exp*(.96 if stock else 1.0); x=np.where(x>.8,.8+(x-.8)*.7,x); q=x*x*(3-2*np.clip(x,0,1)); x=x*.5+q*.5
    sh=(1-x)**3; hi=np.clip(x,0,1)**1.3
    for c,(s0,h0) in enumerate(((.014,-.066),(.006,-.008),(-.006,.026))): L[:,0,c]=np.clip(x+s0*sh+h0*hi,0,1)
    return L
def grade(f,exp,stock):
    g=cv2.LUT(f,tab(exp,stock)); k=.90 if stock else .96; w=np.array([.114,.587,.299],np.float32)
    return np.clip(cv2.transform(g,(np.eye(3)*k+(1-k)*w[None]).astype(np.float32)),0,1)
def run(n,c):
    W,H=(1200,2132) if c.get('folga') else (1080,1920); exp,topo=c.get('exposicao',1.05),c.get('teto',.3); os.makedirs('takes',exist_ok=True); out=f'takes/{n}.mp4'; tmp=f'takes/{n}.tmp.mp4'
    vf=f'scale={W}:{H}:force_original_aspect_ratio=increase:flags=lanczos,crop={W}:{H},fps=30,unsharp=5:5:0.35:5:5:0'
    p=subprocess.Popen(['ffmpeg','-v','error','-threads','2','-i',c['arquivo'],'-an','-vf',vf,'-f','rawvideo','-pix_fmt','bgr24','-'],stdout=subprocess.PIPE)
    e=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r','30','-i','-','-c:v','libx264','-preset','veryfast','-crf','10','-g','10','-pix_fmt','yuv420p','-vf','scale=out_color_matrix=bt709','-colorspace','bt709','-threads','2',tmp],stdin=subprocess.PIPE)
    yy,xx=np.mgrid[0:H,0:W].astype(np.float32); v=1-.26*np.clip((xx/W-.5)**2/.5+(yy/H-.45)**2/.5,0,1)**1.3
    v=(v*(1-topo*np.clip(1-yy/H/.42,0,1)**1.1))[...,None]; L=np.array([.114,.587,.299],np.float32); q_=0
    while True:
        b=p.stdout.read(W*H*3)
        if len(b)<W*H*3: break
        g=grade(np.frombuffer(b,np.uint8).reshape(H,W,3),exp,False); q_+=1
        q=cv2.resize(g,(135,240),interpolation=cv2.INTER_AREA); bl=cv2.GaussianBlur(np.clip(q@L-.72,0,1),(0,0),6); g=g+cv2.resize(bl,(W,H))[...,None]*np.array([.18,.24,.28],np.float32)
        e.stdin.write((np.clip(g*v,0,1)*255+.5).astype(np.uint8).tobytes())
    e.stdin.close(); e.wait()
    if not q_: sys.exit(f'{n}: nenhum quadro lido de {c["arquivo"]}')
    os.rename(tmp,out); print(n,round(q_/30,2),'s')
if __name__=='__main__':
    T=json.load(open(sys.argv[1]))
    for n in sys.argv[2:] or T: run(n,T[n])
