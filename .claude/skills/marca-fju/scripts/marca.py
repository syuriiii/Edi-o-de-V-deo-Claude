#!/usr/bin/env python3
"""Põe a logo da FJU em marca d'água (no estilo do vídeo) e a finalização oficial no final.
uso: marca.py VIDEO SAIDA.mp4 [--estilo papel] [--lugar auto] [--fim oficial] [--passagem abre]
     marca.py VIDEO --provar prova.jpg          -> folha com os estilos no melhor lugar, para escolher olhando"""
import sys,os,argparse,subprocess,json,math,cv2,numpy as np
AQ=os.path.dirname(os.path.abspath(__file__)); AS=os.path.join(AQ,'..','assets'); FIM=os.path.join(AS,'finalizacao_fju.mp4')
ESTILOS=['branca','escura','papel','vidro','dourada','neon','pixel']
def rgb(h): h=h.lstrip('#'); return np.array([int(h[i:i+2],16)/255 for i in(0,2,4)],np.float32)
def info(v):
    j=json.loads(subprocess.run(['ffprobe','-v','error','-show_streams','-show_format','-of','json',v],capture_output=True,text=True,check=True).stdout); s=next(x for x in j['streams'] if x['codec_type']=='video'); a,b=map(int,s['r_frame_rate'].split('/'))
    return int(s['width']),int(s['height']),(a,b),float(s.get('duration') or j['format']['duration']),any(x['codec_type']=='audio' for x in j['streams'])
def ler(v,w,h,fps=None,ss=None):
    c=['ffmpeg','-v','error']+(['-ss',str(ss)] if ss else [])+['-i',v,'-vf',(f'fps={fps},' if fps else '')+f'scale={w}:{h}:in_color_matrix=bt709','-f','rawvideo','-pix_fmt','rgb24','-']; p=subprocess.Popen(c,stdout=subprocess.PIPE,bufsize=w*h*3*2)
    try:
        while True:
            b=p.stdout.read(w*h*3)
            if len(b)<w*h*3: break
            yield np.frombuffer(b,np.uint8).reshape(h,w,3)
    finally:
        if p.poll() is None: p.kill()
        p.stdout.close(); p.wait()
# ---------------- logo vestida no estilo: devolve RGBA float premultiplicado, já com sombra
def mascara(L,arq=None):
    a=cv2.imread(arq or os.path.join(AS,'fju.png'),-1); a=a[...,3] if a.shape[2]==4 else cv2.cvtColor(a,cv2.COLOR_BGR2GRAY); y,x=np.where(a>20); a=a[y.min():y.max()+1,x.min():x.max()+1]
    return cv2.resize(a,(L,round(L*a.shape[0]/a.shape[1])),interpolation=cv2.INTER_AREA).astype(np.float32)/255
def fibra(h,w,s=3):
    g=np.random.default_rng(s); a=sum(cv2.GaussianBlur(g.standard_normal((h,w)).astype(np.float32),(0,0),k)*k for k in(.7,1.6,5)); return a/a.std()
def vestir(estilo,L,arq=None):
    e=max(1,L/240); m=mascara(L,arq); P=int(26*e); m=cv2.copyMakeBorder(m,P,P,P,P,cv2.BORDER_CONSTANT); h,w=m.shape; B=lambda x,s:cv2.GaussianBlur(x,(0,0),s*e); mv=lambda x,dx,dy:cv2.warpAffine(x,np.float32([[1,0,dx*e],[0,1,dy*e]]),(w,h))
    somb=np.clip(B(mv(m,0,2),4)*.55+B(m,1.4)*.25,0,1); c=np.ones((h,w,3),np.float32); op=.86; brilho=None
    if estilo.startswith('cor:'): c[:]=rgb(estilo[4:])
    elif estilo=='escura': c[:]=rgb('#0b1a6b'); somb=np.clip(B(m,5)*.35,0,1)*0; op=.9
    elif estilo=='papel':
        c[:]=rgb('#fbf3e2'); c*=1+fibra(h,w)[...,None]*.03; luz=np.clip(m-mv(m,.8,1.2),0,1)[...,None]; esc=np.clip(m-mv(m,-.8,-1.3),0,1)[...,None]; c=c*(1+luz*.12)*(1-esc*.34); somb=np.clip(B(mv(m,4,5.5),3.2)*.62+B(mv(m,1.5,2),1.1)*.3,0,1); op=.97
    elif estilo=='vidro': op=.5; b=np.clip(m-cv2.erode(m,np.ones((3,3)),iterations=max(1,round(e))),0,1); c[:]=1; m=m*(.55+.45*b); somb=B(m,3)*.35
    elif estilo=='dourada':
        y=np.linspace(0,1,h)[:,None]; x=np.linspace(0,1,w)[None]; k=.5+.5*np.sin((y*1.3+x*.7)*6.2+.6); c=(rgb('#a8741f')*(1-k[...,None])+rgb('#ffe9a8')*k[...,None]); op=.95
    elif estilo=='neon': c[:]=rgb('#fff0f8'); brilho=(np.clip(B(m,3)*.9+B(m,9)*.8,0,1),rgb('#ff3fa4')); somb=B(m,8)*.35; op=1
    elif estilo=='pixel':
        q=max(3,round(4*e)); s=cv2.resize(m,(w//q,h//q),interpolation=cv2.INTER_AREA); s=(s>.5).astype(np.float32); hh=np.linspace(0,1,s.shape[0])[:,None]; cc=np.where((hh<.42)[...,None],rgb('#fff6d8'),np.where((hh<.6)[...,None],rgb('#ffd84a'),rgb('#ff7a3c')))*np.ones((*s.shape,1),np.float32)
        m=cv2.resize(s,(w,h),interpolation=cv2.INTER_NEAREST); c=cv2.resize(cc.astype(np.float32),(w,h),interpolation=cv2.INTER_NEAREST); somb=mv(m,q/e,q/e)*.8; op=.95
    a=m*op; A=a+(1-a)*somb*op; o=np.dstack([np.clip(c,0,1)*a[...,None],A])
    if brilho is not None: g,cr=brilho; o[...,:3]+=g[...,None]*cr*(1-a[...,None])*.75; o[...,3]=np.maximum(o[...,3],g*.35*(1-a)+a)
    return o.astype(np.float32),P
# ---------------- olhar o vídeo e escolher o canto
LUG={'cima-esq':(0,0),'cima':(.5,0),'cima-dir':(1,0),'meio-esq':(0,.36),'meio-dir':(1,.36),'baixo-esq':(0,1),'baixo':(.5,1),'baixo-dir':(1,1)}
def caixa(lug,W,H,L,lh):
    fx,fy=LUG[lug]; v=H>W; mx=int(W*(.06 if v else .035)); t=int(H*(.072 if v else .05)); b=int(H*(.205 if v else .06)); return int(mx+fx*(W-2*mx-L)),int(t+fy*(H-t-b-lh))
def escolher(qs,W,H,L,lh,ignorar=()):
    fc=cv2.CascadeClassifier(cv2.data.haarcascades+'haarcascade_frontalface_default.xml'); rs=[]
    grs=[cv2.cvtColor(q,cv2.COLOR_RGB2GRAY) for q in qs]; fa=[fc.detectMultiScale(cv2.resize(g,None,fx=.5,fy=.5),1.15,5,minSize=(48,48)) for g in grs]
    pref={'cima-esq':0,'cima-dir':1,'cima':3,'baixo':9,'baixo-esq':9,'baixo-dir':12,'meio-esq':14,'meio-dir':16}
    for l in LUG:
        x,y=caixa(l,W,H,L,lh); d=[];cl=[];r=0
        for g,f in zip(grs,fa):
            z=g[max(0,y-14):y+lh+14,max(0,x-14):x+L+14].astype(np.float32); d.append(np.abs(cv2.Sobel(z,cv2.CV_32F,1,0)).mean()+np.abs(cv2.Sobel(z,cv2.CV_32F,0,1)).mean()); cl.append(z.mean()/255)
            r+=any(x<2*(a+c) and 2*a<x+L and y<2*(b+e) and 2*b<y+lh for a,b,c,e in f)
        n=np.mean(d)*.6+np.percentile(d,85)*.6+pref[l]+60*r/len(qs); rs.append((n,l,x,y,float(np.mean(cl)),float(np.percentile(cl,90)),r))
    rs.sort(); return rs
def carimba(q,o,x,y,op=1.,rot=0.,esc=1.,extra=0.):
    if op<=.003: return q
    h,w=o.shape[:2]
    if rot or esc!=1: M=cv2.getRotationMatrix2D((w/2,h/2),rot,esc); o=cv2.warpAffine(o,M,(w,h))
    X0,Y0=max(0,x),max(0,y); X1,Y1=min(q.shape[1],x+w),min(q.shape[0],y+h); o=o[Y0-y:Y1-y,X0-x:X1-x]*op; z=q[Y0:Y1,X0:X1].astype(np.float32)/255
    if extra>0: s=cv2.GaussianBlur(o[...,3],(0,0),9)[...,None]; z=z*(1-s*extra)
    z=z*(1-o[...,3:])+o[...,:3]; q=q.copy(); q[Y0:Y1,X0:X1]=(np.clip(z,0,1)*255+.5).astype(np.uint8); return q
# ---------------- finalização
def abertura(f):                                   # forma branca que abre no fundo azul -> máscara
    g=f[...,1].astype(np.uint8); m=(cv2.GaussianBlur(g,(0,0),1)>58).astype(np.uint8); cs,_=cv2.findContours(m,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE); o=np.zeros(g.shape,np.uint8)
    if cs: cv2.fillPoly(o,[cv2.convexHull(max(cs,key=cv2.contourArea))],255,cv2.LINE_AA)
    return cv2.erode(o,np.ones((3,3))).astype(np.float32)/255
def main():
    ap=argparse.ArgumentParser(); A=ap.add_argument; A('video'); A('saida',nargs='?'); A('--estilo',default='auto',help='auto|'+'|'.join(ESTILOS)+'|cor:#RRGGBB'); A('--logo',help='outra imagem de logo (PNG transparente)'); A('--lugar',default='auto',help='auto|'+'|'.join(LUG)); A('--tamanho',type=float,default=0,help='largura da logo / largura do vídeo (0 = padrão)')
    A('--esconder',default='',help='trechos sem a marca: 26-29.5,45.4-46.5'); A('--fim',default='oficial',choices=['oficial','nenhum']); A('--passagem',default='abre',choices=['abre','papel','luz','corte']); A('--sem-marca',action='store_true'); A('--cortar',type=float,help='segundo em que o vídeo termina e entra a finalização'); A('--provar'); A('--crf',type=int,default=18); o=ap.parse_args()
    W,H,(fa,fb),D,som=info(o.video); fps=fa/fb; L=int(W*(o.tamanho or (.205 if H>W else .11))); lh=mascara(L,o.logo).shape[0]
    n=36; qs=list(ler(o.video,W,H,fps=n/D))[:n]; rk=escolher(qs,W,H,L,lh)
    for r in rk[:4]: print(f'  lugar {r[1]:9s} nota {r[0]:5.1f} (menor = mais limpo)  claridade {r[4]:.2f}'+(f'  ROSTO em {r[6]}/{len(qs)} quadros' if r[6] else ''))
    r=rk[0] if o.lugar=='auto' else next(z for z in rk if z[1]==o.lugar); lug,x,y,cl=r[1],r[2],r[3],r[4]; est=o.estilo
    if est=='auto': est='escura' if cl>.72 else 'branca'
    if est=='escura' and cl<.35: print('  AVISO: fundo escuro nesse canto; a marca escura some -> use branca, papel, dourada ou neon')
    if est in('branca','vidro') and cl>.72: print('  AVISO: fundo claro nesse canto; a marca branca pode sumir -> use escura, papel ou outro lugar')
    print(f'marca: estilo {est}, {lug} ({x},{y}), {L}px')
    if o.provar:
        q=[qs[int(len(qs)*k)] for k in(.08,.3,.55,.85)]; ls=[]
        for e in ESTILOS:
            lo,P=vestir(e,L,o.logo); im=[cv2.resize(carimba(a,lo,x-P,y-P),(W*480//H if H>W else 480,480 if H>W else 480*H//W),interpolation=cv2.INTER_AREA) for a in q]; l=np.hstack(im); l=l.copy(); cv2.putText(l,e,(8,l.shape[0]-12),0,.8,(255,255,0),2); ls.append(l)
        cv2.imwrite(o.provar,cv2.cvtColor(np.vstack([np.hstack(ls[i:i+2]+([np.zeros_like(ls[0])] if len(ls[i:i+2])<2 else [])) for i in range(0,len(ls),2)]),cv2.COLOR_RGB2BGR),[1,88]); print('prova ->',o.provar); return
    if not o.saida: sys.exit('faltou a SAIDA')
    lo,P=vestir(est,L,o.logo); esco=[tuple(map(float,z.split('-'))) for z in o.esconder.split(',') if z]
    corte=o.cortar or D
    if o.fim=='oficial' and not o.cortar:           # se o vídeo já apaga no preto, a finalização entra antes de apagar
        ul=[float(f.mean()) for f in ler(o.video,W//8//2*2,H//8//2*2,ss=max(0,D-1.5))]; ref=np.median(ul[:max(3,len(ul)//3)])
        if len(ul)>8 and ul[-1]<ref*.35 and ref>12: i=max(k for k,v in enumerate(ul) if v>=ref*.94); corte=D-(len(ul)-1-i)/fps; print(f'o vídeo apaga no fim: a finalização entra em {corte:.2f}s, antes de escurecer')
    N=round(corte*fps); FF=[]; FM=[]
    if o.fim=='oficial':
        fw,fh=(W,round(W*1920/1080)) if W/H<=1080/1920+.001 else (round(H*1080/1920),H)
        for f in ler(FIM,1080,1920):
            FF.append(f)
        FM=[abertura(f) for f in FF[:8]]+[None]*(len(FF)-8); dur=len(FF)/24; NF=round(dur*fps)
    largo=W/H>1080/1920+.001
    if largo and FF:                                # 4:5, 1:1, 16:9: continua o fundo cinza para os lados, sem tarja
        fh=round(H*(1.3 if W>=H else 1.12)); fw=round(fh*1080/1920); Y=round(fh*(.56 if W>=H else .53)-H/2); X=(W-fw)//2; e=fh/1920
        ref=cv2.GaussianBlur(FF[5].astype(np.float32),(0,0),8).mean(2)[::12,48:1032:12]; ys,xs=np.mgrid[0:1920:12,48:1032:12].astype(np.float32); ok=(ys<800)|(ys>1320); best=None   # acha o centro e o formato do degrade
        for kx in np.arange(.5,1.65,.1):
            for cy in range(780,1100,40):
                r=np.hypot((xs-540)*kx,ys-cy)[ok]; b=(r/24).astype(int); n=np.bincount(b); v=np.bincount(b,ref[ok])/np.maximum(n,1); er=float(((ref[ok]-v[b])**2).mean())
                if best is None or er<best[0]: best=(er,kx,cy,v,n)
        _,kx,cy,v,n=best; rs=np.arange(len(v))*24+12.; rs,v=rs[n>3],v[n>3]; topo=ref[~ok].max(); rs=np.r_[0,rs]; v=np.r_[max(topo,v[0]),v]; v=np.convolve(np.pad(v,3,mode='edge'),np.ones(7)/7,'valid'); inc=(v[-1]-v[-12])/(rs[-1]-rs[-12]); ex=np.arange(1,120)*40.; rs2=np.r_[rs,rs[-1]+ex]; v2=np.r_[v,v[-1]+inc*260*(1-np.exp(-ex/260))]
        yy,xx_=np.mgrid[0:H,0:W].astype(np.float32); rr=np.hypot((xx_-W/2)*kx,yy+Y-cy*e)/e; bg=np.interp(rr,rs2,np.clip(v2,40,255)); bg=np.repeat(bg[...,None],3,2).astype(np.float32)
        u=np.clip(np.minimum(np.arange(fw),np.arange(fw)[::-1])/(fw*.16)-.12,0,1); pena=(u*u*(3-2*u))[None,:,None].astype(np.float32)
    def quadro_fim(i):
        f=FF[max(i,5) if largo else i]
        if (W,H)==(1080,1920): return f
        z=cv2.resize(f,(fw,fh),interpolation=cv2.INTER_AREA if fw<1080 else cv2.INTER_CUBIC)
        if not largo: q=np.zeros((H,W,3),np.uint8); q[:]=z[-1,-1]; Y0=(H-fh)//2; q[max(0,Y0):Y0+fh]=z[max(0,-Y0):max(0,-Y0)+H]; return q
        b=bg.copy(); a0=max(0,X); c0=max(0,-X); lw=min(W-a0,fw-c0); zz=z[Y:Y+H]; fx=max(4,int(fw*.04))      # a luz da arte pulsa: as laterais acompanham quadro a quadro
        for lado_,ce in((0,int(fw*.13)),(1,int(fw*.87))):
            cx_=min(W-fx-1,max(fx,X+ce)); r_=np.median(zz[:,ce-fx:ce+fx].mean(2),1)/np.maximum(bg[:,cx_,0],1); r_=cv2.GaussianBlur(np.clip(r_,.93,1.7).astype(np.float32)[:,None],(0,0),H*.07)[:,0]; di=(cx_-np.arange(W)) if lado_==0 else (np.arange(W)-cx_); me=(np.arange(W)<W/2) if lado_==0 else (np.arange(W)>=W/2)
            g_=1+(r_[:,None]-1)*np.exp(-np.maximum(di,0)/(fw*.75))[None]; b[:,me]*=g_[:,me,None].astype(np.float32)
        p_=pena[:,c0:c0+lw]; b[:,a0:a0+lw]=b[:,a0:a0+lw]*(1-p_)+z[Y:Y+H,c0:c0+lw]*p_; return (b+.5).clip(0,255).astype(np.uint8)
    def forma(k):                                   # retangulo arredondado crescendo (fora do 9:16)
        m=np.zeros((H,W),np.uint8); w_,h_=int(W*k*1.12),int(H*k*1.12); r_=int(min(w_,h_)*.22*(1.12-k)); x0,y0,x1,y1=(W-w_)//2,(H-h_)//2,(W+w_)//2,(H+h_)//2; r_=max(1,r_)
        cv2.rectangle(m,(x0+r_,y0),(x1-r_,y1),255,-1); cv2.rectangle(m,(x0,y0+r_),(x1,y1-r_),255,-1); [cv2.circle(m,c,r_,255,-1,cv2.LINE_AA) for c in((x0+r_,y0+r_),(x1-r_,y0+r_),(x0+r_,y1-r_),(x1-r_,y1-r_))]; return m.astype(np.float32)/255
    tmp=o.saida+'.v.mp4'; pr=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',f'{fa}/{fb}','-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv','-c:v','libx264','-preset','medium','-crf',str(o.crf),'-maxrate','16M','-bufsize','32M','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',tmp],stdin=subprocess.PIPE)
    ult=None
    for i,q in enumerate(ler(o.video,W,H)):
        if i>=N: break
        t=i/fps
        if not o.sem_marca:
            k=min(1,max(0,(t-.35)/.45)); k=1-(1-k)**3
            v=1.
            for a,b in esco: v=min(v,min(1,max(0,a-t)/.25) if t<a else (min(1,(t-b)/.25) if t>b else 0))
            tt=math.floor(t*12)/12; rot=.7*math.sin(tt*1.6) if est=='papel' else 0; esc=(1.25-.25*k) if est=='papel' else 1
            z=q[y:y+lh,x:x+L]; c=float(z.mean())/255; ex=max(0,min(.5,(c-.55)*1.6)) if est not in('escura',) else 0; q=carimba(q,lo,x-P,y-P,k*v,rot,esc,ex)
        ult=q; pr.stdin.write(q.tobytes())
    if o.fim=='oficial':
        g=np.random.default_rng(3); yy=np.arange(H); br=(np.interp(yy,np.arange(0,H+30,26),g.uniform(-16,16,len(np.arange(0,H+30,26))))+np.interp(yy,np.arange(0,H+9,7),g.uniform(-5,5,len(np.arange(0,H+9,7)))))[:,None]; xx=np.arange(W,dtype=np.float32)[None]; at={'papel':8}.get(o.passagem,0)
        for j in range(NF+0):
            tj=j/fps; i=min(len(FF)-1,int(tj*24+1e-6)); f=quadro_fim(i)
            if o.passagem=='abre' and (i<8 if not largo else tj<.36):
                m=cv2.resize(FM[i],(W,H)) if not largo else forma(min(1,.06+(tj/.33)**1.6)); s=cv2.GaussianBlur(m,(0,0),26); s=np.clip(np.roll(s,14,0),0,1)[...,None]*.5; m=m[...,None]; f=(ult*(1-s)*(1-m)+f*m+.5).astype(np.uint8)
            elif o.passagem=='papel' and tj<.5:
                f=quadro_fim(max(i,4)); u=tj/.5; u=u*u*(3-2*u); b=W*1.16-u*W*1.4+br; m=np.clip(xx-b,0,1)[...,None]; lip=np.clip(b+44-xx,0,1)[...,None]*m; sh=np.clip(1-(b-xx)/110,0,1)[...,None]**2*(1-m)*.6; f=(ult*(1-sh)*(1-m)+(f*(1-lip)+rgb('#f3e8d2')*255*lip)*m+.5).clip(0,255).astype(np.uint8)
            elif o.passagem=='luz' and tj<.4: k=1-abs(tj-.16)/.24; b=ult if tj<.16 else quadro_fim(max(i,5)); f=(b*(1-max(0,k))+np.float32([255,250,236])*max(0,k)).astype(np.uint8)
            elif i<5: f=quadro_fim(5)
            pr.stdin.write(np.ascontiguousarray(f).tobytes())
    pr.stdin.close(); assert pr.wait()==0; T=(N+(NF if o.fim=='oficial' else 0))/fps
    # som: o da finalização entra na mesma força do vídeo; se o áudio do vídeo passar da imagem, ele segue por baixo
    def lufs(v): 
        s=subprocess.run(['ffmpeg','-hide_banner','-nostats','-i',v,'-af','ebur128','-f','null','-'],capture_output=True,text=True).stderr; return float([l for l in s.splitlines() if l.strip().startswith('I:')][-1].split()[1])
    ent=['-i',tmp]; 
    if o.fim=='oficial':
        al=max(-24,lufs(o.video)) if som else -16; G=al-1.5-lufs(FIM); com=max(0,T-corte)
        fc=(f"[1:a]aresample=48000,atrim=0:{T},afade=t=out:st={max(0,T-1.1)}:d=1.1,apad[a];" if som else f"anullsrc=r=48000:cl=stereo[a];")+f"[2:a]aresample=48000,volume={G:.1f}dB,adelay={int(corte*1000)}:all=1,apad[b];[a][b]amix=inputs=2:normalize=0:duration=longest,alimiter=limit=0.82:level=false,atrim=0:{T}[o]"
        ent+=['-i',o.video,'-i',FIM]; mp=['-filter_complex',fc,'-map','0:v','-map','[o]','-c:a','aac','-b:a','256k']
    else: ent+=['-i',o.video]; mp=['-map','0:v','-map','1:a?','-c:a','copy']
    subprocess.run(['ffmpeg','-v','error','-y',*ent,*mp,'-c:v','copy','-t',f'{T:.3f}','-movflags','+faststart',o.saida],check=True); os.remove(tmp); print(f'pronto: {o.saida}  {T:.2f}s'+(f' (finalização em {corte:.2f}s)' if o.fim=='oficial' else ''))
if __name__=='__main__': main()
