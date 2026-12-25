# Os 7 formatos aprovados. Rode de dentro da pasta do projeto:
#   python3 <skill>/scripts/formatos.py roteiro.json            -> saida/<nome>.mp4
#   python3 <skill>/scripts/formatos.py roteiro.json 0.5 2 7.3  -> quadros de teste em trabalho/q_*.jpg
# O roteiro diz o formato, os takes e os textos (modelos em exemplos/). Formato novo = funcao nova + linha em FORMATOS.
import sys,os,json; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from core import *
L3=np.array([.114,.587,.299],np.float32); BR=(255,255,255)
def sat(img,k): l=(img@L3)[...,None]; return l+(img-l)*k
def cor(sat_=1.,bgr=(1,1,1)): return lambda img,t: sat(img,sat_)*np.array(bgr,np.float32)
@functools.lru_cache(None)
def rot(tx,st,sz): return sprite(tx,st,sz)
def cenas(R):
    usados={}
    for c in R['cenas']: usados[c['take']]=usados.get(c['take'],0)+1
    rep=[k for k,n in usados.items() if n>1]
    if rep: print('AVISO take repetido no mesmo video:',rep)
    return [Cena(f"takes/{c['take']}.mp4",c['de'],c['ate'],c.get('ini',0),z=c.get('zoom'),ent=c.get('entrada','corte'),dur=c.get('dur',.4),vel=c.get('vel',1),sai=c.get('sai',0)) for c in R['cenas']]
def vin(R):
    v=R.get('vinheta'); return (v.get('arquivo','modelos/vinheta.mp4'),v.get('ini',0),v['t0']) if v else None
def fim_conteudo(R): return R['vinheta']['t0'] if R.get('vinheta') else R['dur']
def palavras(R):
    """[[palavra,inicio,fim],...] do Whisper; o ini de palavra curta com duracao longa vem adiantado: corrige"""
    ws=[(w[0].strip(),w[1],w[2]) for w in json.load(open(R['palavras']))]
    return [(w,max(x,y-(.28+.06*len(w))) if y-x>.7 and len(w)<=7 and w[-1] not in '.,:!?' else x,y) for w,x,y in ws]
def fecha(R,q,textos=(),**k): monta(R['nome'],R['dur'],cenas(R),list(textos),R['audio'],fim=vin(R),com_logo=R.get('logo',True),quadros=q,**k)
# ---- 1 cartao de memoria enchendo
def cartao():
    w,h=640,620; S=2; im=Image.new('RGBA',(w*S,h*S),(0,0,0,0)); d=ImageDraw.Draw(im); c=70*S
    d.rounded_rectangle((0,0,w*S-1,h*S-1),34*S,fill=(24,25,30,238),outline=(92,94,104,255),width=3*S)
    d.polygon([(0,0),(c+30*S,0),(0,c+30*S)],fill=(0,0,0,0)); d.line([(c+30*S,0),(0,c+30*S)],fill=(92,94,104,255),width=4*S)
    for i in range(8):
        x=(118+i*62)*S; d.rounded_rectangle((x,22*S,x+44*S,112*S),7*S,fill=(214,170,72,255)); d.rounded_rectangle((x+6*S,28*S,x+20*S,106*S),5*S,fill=(240,206,120,255))
    return np.asarray(im.resize((w,h),Image.LANCZOS)).astype(np.float32)/255

def f_cartao(R,q):
    B=R.get('batida',.4667); Z=.68; K=cartao(); K=cv2.resize(K,None,fx=Z,fy=Z,interpolation=cv2.INTER_AREA); h,w=K.shape[:2]; YC=R.get('y',1180); TC=R.get('cheio_em',4.67)
    tx=[(l['t'],'x' if l.get('forte') else 'n',l.get('tam',42 if l.get('forte') else 25),l['em']) for l in R['linhas']]; r1,r2=R.get('rotulos',['ARMAZENAMENTO','MEMÓRIA CHEIA'])
    def ex(img,t):
        n=int(t/B); p=1+.03*(1-ease((t-n*B)/.22)); s=(.75+.25*ease(t/.3))*p
        M=np.float32([[s,0,540-s*w/2],[0,s,YC-s*h/2]]); A=cv2.warpAffine(K,M,(W,H)); a=A[...,3:]
        img*=1-cv2.GaussianBlur(a[...,0],(0,0),16)[...,None]*.45; img*=1-a; img+=A[...,2::-1]*a; yy=YC-h/2+103
        for tt,st,sz,ti in tx:
            yy+=sz*1.12
            if t>=ti: e=ease((t-ti)/.3); a_,sh,c=spr_blur(tt,st,sz,BR,round((1-e)*6)); cola(img,a_,sh*0,c,540-larg(tt,st,sz)/2-PAD,yy-(PAD+sz*1.05),1,e)
            yy+=15
        u=min(1,.06+.94*(t/TC)**.9); cheio=u>=1; by=YC+h/2-46; x0,x1=372,708; q_=lambda *p:tuple(int(k*8) for k in p)
        cv2.line(img,q_(x0,by),q_(x1,by),(.30,.29,.28),14,cv2.LINE_AA,3); cb=(.27,.30,.98) if u>.86 else (.36,.78,1.)
        cv2.line(img,q_(x0,by),q_(x0+(x1-x0)*u,by),cb,14,cv2.LINE_AA,3)
        if not cheio or int((t-TC)*6)%2==0 or t>TC+.6:
            l=r2 if cheio else r1; r=f'{int(u*100)}%'
            for z,xx in((l,x0-4),(r,x1+4-larg(r,'n',21))): a_,sh,c=rot(z,'n',21); cola(img,a_,sh*0,c if not cheio else np.array([.42,.45,1.],np.float32),xx-PAD,by-24-(PAD+21*1.05),1,1)
    fecha(R,q,extra=ex,pp=0)
# ---- 2 legenda viral: palavra falada em amarelo
class Viral:
    """bloco de 1 linha (2-3 palavras), contorno preto; palavra falada em amarelo, com brilho e salto"""
    atras=False
    def __init__(s,t0,t1,ws,y,sz=128):
        s.t0,s.t1=t0,t1; txt=[w for w,_,_ in ws]; e=lambda k:k*.29
        while sum(larg(w,'b',sz) for w in txt)+e(sz)*(len(txt)-1)>900: sz-=2
        x=540-(sum(larg(w,'b',sz) for w in txt)+e(sz)*(len(txt)-1))/2; s.it=[]
        for i,(w,a,b) in enumerate(ws): s.it.append((w,sz,x-PAD,y+sz*.35-(PAD+sz*1.05),a if i else t0,ws[i+1][1] if i+1<len(ws) else 1e9)); x+=larg(w,'b',sz)+e(sz)
    def desenha(s,img,t):
        if not s.t0<=t<s.t1: return
        d=t-s.t0; z=ease(d/.13); g0=.80+.26*z-.06*io((d-.13)/.12); o=min(1,z*1.6,(s.t1-t)/.07)
        for w,sz,x,y,a,b in sorted(s.it,key=lambda q:q[4]<=t<q[5]):
            at=a<=t<b; k=1.0; cor=(255,255,255)
            if at: p=ease((t-a)/.10); k=1+.12*p-.06*io((t-a-.10)/.14); cor=(255,236,20)
            m,sh,c=sprite(w,'b',sz,cor); out=contorno(w,sz); gx=540+(x+m.shape[1]/2-540)*g0-m.shape[1]/2
            cola(img,sh,sh*0,np.array([0,0,0],np.float32),gx,y,g0*k,o*.55)
            if at: cola(img,brilho(w,sz)*.62,sh*0,np.array([.10,.80,1.],np.float32),gx,y,g0*k,o)
            cola(img,out,sh*0,np.array([.02,.02,.02],np.float32),gx,y,g0*k,o); cola(img,m,sh*0,c,gx,y,g0*k,o)
@functools.lru_cache(200)
def contorno(w,sz): return cv2.GaussianBlur(cv2.dilate(sprite(w,'b',sz)[0],cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(13,13))),(0,0),.8)
@functools.lru_cache(200)
def brilho(w,sz): return np.clip(cv2.GaussianBlur(sprite(w,'b',sz)[0],(0,0),20)*1.2,0,1)
def f_viral(R,q):
    ws=palavras(R); Y=R.get('y',1215); F0=fim_conteudo(R); out=[]; i=0
    for b in R['blocos']:
        tx,z=(b['t'],b.get('tam',190)) if isinstance(b,dict) else (b,132); P=tx.upper().split()
        if i+len(P)>len(ws): sys.exit(f'blocos tem mais palavras que a fala (parou em "{tx}")')
        out.append(([(w,max(0,ws[i+j][1]-.03),ws[i+j][2]) for j,w in enumerate(P)],z)); i+=len(P)
    if i!=len(ws): sys.exit(f'blocos tem {i} palavras e a fala tem {len(ws)}: nenhuma palavra pode ficar sem legenda')
    X=[Viral(P[0][1],min(out[k+1][0][0][1],P[-1][2]+.8) if k+1<len(out) else F0-.04,P,Y,z) for k,(P,z) in enumerate(out)]
    fecha(R,q,X,faixa=[(0,F0,Y,.38)],pp=0)
# ---- 3 duas barras de volume em pe
@functools.lru_cache(None)
def pilula(w=156,h=516,r=62):
    im=Image.new('L',(w*3,h*3),0); ImageDraw.Draw(im).rounded_rectangle((0,0,w*3-1,h*3-1),r*3,fill=255); return np.asarray(im.resize((w,h),Image.LANCZOS)).astype(np.float32)/255
@functools.lru_cache(None)
def icone(mudo):
    S=4; im=Image.new('L',(80*S,60*S),0); d=ImageDraw.Draw(im); d.polygon([(6*S,22*S),(17*S,22*S),(31*S,9*S),(31*S,51*S),(17*S,38*S),(6*S,38*S)],fill=255)
    if mudo: d.line((44*S,20*S,64*S,40*S),fill=255,width=5*S); d.line((64*S,20*S,44*S,40*S),fill=255,width=5*S)
    else:
        for r in (12,23): d.arc(((36-r)*S,(30-r)*S,(36+r)*S,(30+r)*S),-48,48,fill=255,width=5*S)
    return np.asarray(im.resize((80,60),Image.LANCZOS)).astype(np.float32)/255
def coluna(img,x,yc,v,op):
    m=pilula(); h,w=m.shape; y=int(yc-h/2); r=img[y:y+h,x:x+w]; bg=cv2.GaussianBlur(r,(0,0),14)*.45+.05
    A=m[...,None]*op; n=bg.copy(); lim=h*(1-v); yy=np.clip(np.arange(h,dtype=np.float32)-lim+.5,0,1)[:,None,None]; yy=yy*(v>.006); n=n*(1-yy)+yy*.985
    ic=icone(v<.015)[...,None]; iy=h-92; ix=(w-80)//2; na=yy[iy:iy+60]; cor=.42*na+.95*(1-na); n[iy:iy+60,ix:ix+80]=n[iy:iy+60,ix:ix+80]*(1-ic)+cor*ic
    r[:]=r*(1-A)+n*A
def cap(img,tx,x,y,sz,op,lado): 
    a,sh,c=rot(tx,'e',sz); w=larg(tx,'e',sz); cola(img,a,sh,c,(x-w if lado=='d' else x)-PAD,y-(PAD+sz*1.05),1,op)
def f_volume(R,q):
    F0=fim_conteudo(R); t0,t1=R.get('troca',[.9,2.9]); tp=R.get('pergunta_em',5.1); mv=lambda t:io((t-t0)/(t1-t0)); (e1,e2),(d1,d2)=R['esquerda'],R['direita']; P1,P2=R['pergunta']
    def tom(img,t):
        k=mv(t); img=sat(img,.12+.95*k)*(.62+.38*k); return img*(np.array([1.12,1.0,.90],np.float32)*(1-k)+np.array([.95,1.0,1.04],np.float32)*k)
    def ex(img,t):
        o=min(1,max(0,(tp-.4-t)/.4)); k=mv(t); an=t<t0+.3; wob=.012*math.sin(t*23)*(1-k)*an
        if o>0:
            coluna(img,368,1130,max(0,min(1,1-k+wob-.012*an)),o); coluna(img,556,1130,k,o)
            cap(img,e1,344,1118,60,o*(1-.62*k),'d'); cap(img,e2,344,1180,60,o*(1-.62*k),'d'); cap(img,d1,736,1118,60,o*(.38+.62*k),'e'); cap(img,d2,736,1184,68,o*(.38+.62*k),'e')
        if t>=tp-.1:
            of=min(1,(F0-t)/.25)
            for tx,sz,y,ti in ((P1,176,1130,tp),(P2,78,1240,tp+.9)):
                while larg(tx,'e',sz)>930: sz-=2
                x=540-larg(tx,'e',sz)/2; f=font('e',sz)
                for i,ch in enumerate(tx):
                    e=ease((t-ti-i*.07)/.55)
                    if e>0 and ch!=' ': a,sh,c=spr_blur(ch,'e',sz,BR,round((1-e)*10)); cola(img,a,sh,c,x-PAD+(1-e)*26,y-(PAD+sz*1.05),1,e*of)
                    x+=f.getlength(tx[i:i+2])-f.getlength(tx[i+1:i+2]) if i+1<len(tx) else 0
    fecha(R,q,extra=ex,tom=tom,faixa=[(tp-.1,F0,1160,.45)],pp=0)
# ---- 4 frase em balao
def balao(LN,WL,HL):
    BW,BH=640,650; tot=sum(HL); y=0; M=[]
    S=np.mgrid[0:BH,0:BW].astype(np.float32); v=S[0]/BH*2-1; u=S[1]/BW*2-1
    vs=v/np.sqrt(np.clip(1-.30*u*u,.05,1)); us=u/np.sqrt(np.clip(1-.16*v*v,.05,1)); mx=((us+1)/2*BW).astype(np.float32); my=((vs+1)/2*BH).astype(np.float32)
    f=font('g',150)
    for l,wl,hl in zip(LN,WL,HL):
        hh=BH*hl/tot; tw=f.getlength(l); x=0
        for w in l.split():
            im=Image.new('L',(int(tw)+40,176),0); ImageDraw.Draw(im).text((20+x,130),w,font=f,fill=255,anchor='ls'); x+=f.getlength(w+' ')
            a=cv2.resize(np.asarray(im),(int(BW*wl*.98),int(hh*1.16)),interpolation=cv2.INTER_AREA).astype(np.float32)/255
            F_=np.zeros((BH,BW),np.float32); x0=(BW-a.shape[1])//2; y0=max(0,int(y-hh*.08)); h2=min(a.shape[0],BH-y0); F_[y0:y0+h2,x0:x0+a.shape[1]]=a[:h2]
            M.append(np.pad(cv2.remap(F_,mx,my,cv2.INTER_CUBIC,borderValue=0).clip(0,1),60))
        y+=hh
    return M
def f_balao(R,q):
    LN=R['linhas']; n=len(LN); u=[(2*i-(n-1))/max(n-1,1) for i in range(n)]
    WL=R.get('larguras') or ([.70,.90,1,1,.86,.56] if n==6 else [1-.38*abs(v)**2.2 for v in u]); HL=R.get('alturas') or ([.72,.95,1.12,1.12,.95,.80] if n==6 else [1.12-.36*v*v for v in u])
    M=balao(LN,WL,HL); t0=[R.get('entra_em',.7)+i*.27 for i in range(len(M))]; h,w=M[0].shape; F0=fim_conteudo(R); X,Y0=540-w//2,R.get('y',560)-h//2; creme=np.array([.74,.95,1.],np.float32); hal=cv2.GaussianBlur(np.max(M,0),(0,0),26)
    def ex(img,t):
        o=min(1,(F0-t)/.25); a=np.zeros((h,w),np.float32)
        for m,ti in zip(M,t0):
            e=io((t-ti)/.7)
            if e>0: b=round((1-e)*10); a=np.maximum(a,(cv2.GaussianBlur(m,(0,0),b) if b else m)*e)
        k=io((t-t0[-1]-.5)/1.2); r=img[Y0:Y0+h,X:X+w]; g=cv2.GaussianBlur(a,(0,0),18)
        r*=1-(g*.55*o)[...,None]; r+=(hal*k*.34*o)[...,None]*np.array([.30,.72,1.],np.float32)*(1+.15*math.sin(t*2.2)); r*=1-(a*o)[...,None]; r+=(a*o)[...,None]*creme
    yy=np.arange(H,dtype=np.float32)/H; esc=(.30+.62*np.clip((yy-.42)/.22,0,1)**1.2)[:,None,None]
    def tom(img,t): l=img@L3; q_=np.clip((l-.25)/.6,0,1)[...,None]; return sat(img,.78)*esc*(np.array([1.30,.98,.80],np.float32)*(1-q_)+q_)*.92
    fecha(R,q,extra=ex,tom=tom)
# ---- 5 letra fina x negrito
def misto(t0,t1,y,linhas,sz=62,passo=.10,maxw=930):
    """'palavra' fina, '*palavra' forte"""
    class M_: atras=False
    m=M_(); it=[]; t=t0+.12; yy=y-(len(linhas)-1)*sz*1.28/2+sz*.36
    for L in linhas:
        k=sz*(1 if L[0]!='~' else .9); k=int(k); P=[(p.lstrip('*'),'x' if p[0]=='*' else 'l') for p in L.lstrip('~').split()]; e=lambda k:k*.27
        while sum(larg(p,s,k) for p,s in P)+e(k)*(len(P)-1)>maxw: k-=1
        x=540-(sum(larg(p,s,k) for p,s in P)+e(k)*(len(P)-1))/2
        for p,s in P: it.append((p,s,k,x-PAD,yy-(PAD+k*1.05),t)); x+=larg(p,s,k)+e(k); t+=passo
        yy+=sz*1.28
    def d(img,t):
        if not t0<=t<t1: return
        o=min(1,(t1-t)/.2)
        for p,s,k,x,y_,ti in it:
            z=ease((t-ti)/.45)
            if t>=ti: a,sh,c=spr_blur(p,s,k,(255,255,255),round((1-z)*7)); cola(img,a,np.clip(sh*1.2,0,1),c,x+(1-z)*18,y_,1,z*o)
    m.desenha=d; m.t0,m.t1=t0,t1; return m
def f_misto(R,q):
    Y=R.get('y',1215); X=[misto(x['de'],x['ate'],x.get('y',Y),x['linhas'],x.get('tam',62),x.get('passo',.10)) for x in R['textos']]; vira=R.get('virada')
    def ex(img,t):   # virada de numero, ex.: 2026 -> 2027 (so o ultimo digito rola)
        if not vira or not vira['de']<=t<vira['ate']: return
        a_,b_=vira['numeros']; sz=250; o=min(1,(t-vira['de'])/.3,(vira['ate']-t)/.2); k=io((t-vira['de']-.8)/.7); wd=larg('0','x',sz); x=540-len(a_)*wd/2; y=vira.get('y',1080)
        for ch in a_[:-1]: a,sh,c=rot(ch,'x',sz); cola(img,a,sh,c,x+(wd-larg(ch,'x',sz))/2-PAD,y-(PAD+sz*1.05),1,o); x+=wd
        lay=img.copy()
        for ch,dy in((a_[-1],-k*200),(b_[-1],(1-k)*200)): a,sh,c=rot(ch,'x',sz); cola(lay,a,sh*(1-abs(dy)/200),c,x+(wd-larg(ch,'x',sz))/2-PAD,y+dy-(PAD+sz*1.05),1,o)
        yy=np.arange(H,dtype=np.float32); m=(np.clip((yy-(y-215))/40,0,1)*np.clip((y+45-yy)/40,0,1))[:,None,None]; x0=int(x-30); img[:,x0:]=img[:,x0:]*(1-m)+lay[:,x0:]*m
    fecha(R,q,X,extra=ex,tom=cor(1.10,(.93,1.0,1.05)),faixa=[(x['de'],x['ate'],x.get('y',Y),.42 if x.get('y',Y)>900 else .55) for x in R['textos']],pp=0)
# ---- 6 pausa: uma frase por take, entrando e saindo do preto
def livre(t0,t1,y,linhas,passo=.13,tam=None,**k):
    """'*linha' = destaque italico grande; '~linha' = miuda espacada; resto = normal"""
    L=[];t=t0+.1
    for ln in linhas:
        st={'*':'h','~':'m'}.get(ln[0],'p'); P=[]
        for w in ln.lstrip('*~').split(): P.append((w,st,t)); t+=passo
        L.append(P)
    return Texto(t0,t1,y,L,tam,**k)
def f_pausa(R,q):
    Y=R.get('y',1190); F0=fim_conteudo(R)
    fecha(R,q,[livre(x['de'],x['ate'],Y,x['linhas'],.26,saida=.35) for x in R['textos']],faixa=[(0,F0,Y,.42)])
# ---- 7 mensagem falada: legenda em blocos com uma linha de destaque
def legenda(ws,blocos,fim_max,y=1190,tam=None):
    """blocos: 'linha|*linha destaque'. Consome as palavras em ordem; confere quantidade."""
    ws=[(w,max(a,b-(.28+.06*len(w))) if b-a>.7 and len(w)<=7 and w[-1] not in '.,:' else a,b) for w,a,b in ws]
    out=[];i=0;ini=[]
    for b in blocos:
        L=[];t0=None
        for ln in b.split('|'):
            st='h' if ln[0]=='*' else 'p'; R=[]
            for w in ln.lstrip('*').split():
                t=max(0,ws[i][1]-.04); t0=t if t0 is None else t0; R.append((w,st,t)); i+=1
            L.append(R)
        ini.append((t0,L,ws[i-1][2]))
    assert i==len(ws),(i,len(ws))
    for k,(t0,L,e) in enumerate(ini):
        t1=ini[k+1][0] if k+1<len(ini) else fim_max
        out.append(Texto(max(0,t0-.02),t1,y,L,tam,saida=.10))
    return out
def livre(t0,t1,y,linhas,passo=.13,tam=None,**k):
    L=[];t=t0+.1
    for ln in linhas:
        st={'*':'h','#':'k','~':'m'}.get(ln[0],'p'); R=[]
        for w in ln.lstrip('*#~').split(): R.append((w,st,t)); t+=passo
        L.append(R)
    return Texto(t0,t1,y,L,tam,**k)
def f_mensagem(R,q):
    Y=R.get('y',1190); F0=fim_conteudo(R); fecha(R,q,legenda(palavras(R),R['blocos'],F0-.05,y=Y),faixa=[(0,F0,Y,.45)])
FORMATOS=dict(cartao=f_cartao,viral=f_viral,volume=f_volume,balao=f_balao,misto=f_misto,pausa=f_pausa,mensagem=f_mensagem)
if __name__=='__main__':
    R=json.load(open(sys.argv[1])); FORMATOS[R['formato']](R,[float(x) for x in sys.argv[2:]] or None)
