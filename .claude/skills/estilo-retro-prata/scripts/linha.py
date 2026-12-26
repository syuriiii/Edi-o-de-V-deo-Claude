# monta a linha do tempo inteira: bloco = musica (grade de batidas) + narracao + cenas presas na palavra falada
import json,math
P='PROJETO_AQUI/'; FPS=30
W=json.load(open(P+'narr/palavras.json')); FT=json.load(open(P+'rt/src_fotos.json')); DEP=json.load(open(P+'dep.json')) if __import__('os').path.exists(P+'dep.json') else {}
MUS=json.load(open(P+'musica/blocos.json'))  # id: dict(bpm, c=tempo do refrao no seg, )
D={}; INFO=[]; CORTA_FIM={}; REFRAO={}
fs=lambda s:[x for x in s.split()]
T=lambda a,b,gra,peq=None,pos='be',s=170,**k:dict(a=a,b=b,gra=gra,peq=peq,pos=pos,s=s,**k)
import random,os,subprocess; embaralha=lambda l:random.Random(4).shuffle(l)
le=lambda f,v={}:json.load(open(P+f)) if os.path.exists(P+f) else v
import difflib,re,unicodedata
WV=le('narr/v1/palavras.json')   # so existe quando a narracao foi regravada: leva os tempos antigos para a fala nova
def mapa(n):
    no=lambda t:re.sub('[^a-z0-9]','',unicodedata.normalize('NFD',t.lower()).encode('ascii','ignore').decode()).replace('ide','id')
    a,b=WV[str(n)],W[str(n)]; q=[(0,0)]
    for i,j,k in difflib.SequenceMatcher(None,[no(x[2]) for x in a],[no(x[2]) for x in b],autojunk=False).get_matching_blocks():
        q+=[(a[i+r][0],b[j+r][0]) for r in range(k)]
    q=sorted(dict(q).items()); q.append((q[-1][0]+3,q[-1][1]+3)); X,Y=zip(*q); return lambda t:round(float(np.interp(t,X,Y)),3)
import numpy as np
REGRAVADA=le('narr/v1/regravada.json',[0,11,12])
MAPA={n:mapa(n) for n in range(99) if str(n) in WV and WV[str(n)]!=W.get(str(n)) and n in REGRAVADA}
V1={a['id']:round((a['ref']-a['ini'])*json.load(open(P+'musica/blocos.json'))[a['id']]['bpm']/60) for a in le('audio_v1.json',dict(aud=[]))['aud'] if 'id' in a}  # tempos ate o refrao na v1
S=lambda a,tipo,ent='corta',**k:dict(a=a,tipo=tipo,ent=ent,**k)   # a: numero=segundos da narracao ; 'r8'=batida 8 do respiro ; 'i'=inicio do bloco
B=[]
def bl(id,narr,cor,resp,passa,cenas,textos,**k): B.append(dict(id=id,narr=narr,cor=cor,resp=resp,passa=passa,cenas=cenas,textos=textos,**k))

exec(open(P+'scripts/blocos.py').read())   # o roteiro do video: so esse arquivo muda de um video para outro
TX=le('dcompl/textos.json'); LEG={k:v['leg'] for k,v in TX.items()}; DES={k:v['dest'] for k,v in TX.items()}

ORD=[i[0] for i in INFO]  # mesma ordem da v1
TAGS=globals().get("TAGS",{})
ROS=json.load(open(P+'rostos.json'))
def caixa(x,pos,quadro=False):
    n=len(x['gra']); mx=1660 if pos in('b','c','t') else 1500; w=n*.835*x['s']; sz=x['s']*min(1,mx/w); w=min(w,mx); peq=max(56,sz*.36) if x.get('peq') else 0; h=sz*.95+peq*1.15; wp=len(x.get('peq') or '')*peq*.55; w=max(w,wp)
    X=110 if pos[-1]=='e' else 1810-w if pos[-1]=='d' else 960-w/2; Y=(952-h) if pos[0]=='b' else 128
    return X-10,Y-10,X+w+10,Y+h+10
def proj(k,bx,foco,esc=1.1):
    X0,Y0,X1,Y1=bx; W_,H_=X1-X0,Y1-Y0; w,h=FT[k]['w'],FT[k]['h']; e=max(W_/w,H_/h)*esc; fx,fy=foco; ox=X0+(W_-w*max(W_/w,H_/h))*fx; oy=Y0+(H_-h*max(W_/w,H_/h))*fy; cx,cy=(X0+X1)/2,(Y0+Y1)/2; r=[]
    for a,b,c,d in ROS[k]:
        q=[ox+a*w*e/esc,oy+b*h*e/esc,ox+c*w*e/esc,oy+d*h*e/esc]; r.append([cx+(q[0]-cx)*esc,cy+(q[1]-cy)*esc,cx+(q[2]-cx)*esc,cy+(q[3]-cy)*esc])
    return r
def custo(fs_,cx,tela=(0,0,1920,1080)):
    t=0
    for a,b,c,d in fs_:
        A=(c-a)*(d-b); i=max(0,min(c,cx[2])-max(a,cx[0]))*max(0,min(d,cx[3])-max(b,cx[1])); v=max(0,min(c,tela[2])-max(a,tela[0]))*max(0,min(d,tela[3])-max(b,tela[1])); t+=(i/A)*min(3,(A**.5)/70)+(1-v/A)*min(3,(A**.5)/70)*.9*(A>2500)
    return t
def encaixa(c,xs):
    if c.get('fixo'):
        for x in xs: x['pos'],x['s']=c['fixo']; x['quadro']=0
        return
    k=c['foto']; f0=[float(v.strip('%'))/100 for v in c.get('foco','50% 38%').split()]; best=None
    for quadro in(0,1):
        bx=(210,28,1710,756) if quadro else (0,0,1920,1080)
        for y in [i/10 for i in range(0,11)]:
            pr=proj(k,bx,(f0[0],y),1.03 if quadro else 1.1)
            for pos in(('be','bd','b') if quadro else ('be','bd','te','b')):
                cc=0; 
                for x in xs:
                    q=caixa(dict(x,s=min(x['s'],150)) if quadro else x,pos); 
                    if quadro: q=(q[0],q[1]+58,q[2],q[3]+58)
                    cc+=custo(pr,q,bx)
                cc+=abs(y-f0[1])*.05+(.02 if pos in('te','td') else .03 if pos=='b' else 0)+quadro*.45
                if best is None or cc<best[0]: best=(cc,quadro,y,pos)
    cc,quadro,y,pos=best; c['foco']=f"{f0[0]*100:.0f}% {y*100:.0f}%"
    for x in xs: x['pos']=pos; x['s']=min(x['s'],150) if quadro else x['s']; x['quadro']=quadro
    if quadro: c['tipo']='Quadro'; c['tx']=pos
    print('   texto',[x['gra'] for x in xs],'em',k,pos,'QUADRO' if quadro else '',round(cc-quadro*.45,2))
def encaixa_trio(c,xs):
    ks=c['fotos']; n=len(ks); foc=[[float(v.strip('%'))/100 for v in(c.get('focos',[])+['50% 35%']*9)[i].split()] for i in range(n)]
    fs_=[r for i,k in enumerate(ks) for r in proj(k,(i*1920/n,0,(i+1)*1920/n,1080),foc[i],1.12)]; r=[(sum(custo(fs_,caixa(x,p)) for x in xs),p) for p in('b','t')]; pos=min(r)[1]
    for x in xs: x['pos']=pos
    print('   trio',[x['gra'] for x in xs],r)
import numpy as np
from PIL import Image
def recorta(c):
    a=np.asarray(Image.open(P+f"rt/public/r/{c['foto']}.png").getchannel('A').resize((FT[c['foto']]['w']//4,FT[c['foto']]['h']//4))).astype('f4')/255
    n=len(c['txt']); s=min(c.get('s',300),1660/(n*.835)); w=n*.835*s; ty=c['y']+(s*.24*1.1 if c.get('peq') else 0); fy=float(c.get('foco','50% 30%').split()[1].strip('%'))/100
    h,W_=a.shape; e=1920/W_*1.17; oy=(1080-h*e)*fy; best=None; hit=None
    for dy in range(-200,1000,20):
        y0,y1=(ty-oy-dy)/e,(ty+s-oy-dy)/e; x0,x1=((960-w/2)-960)/e+W_/2,((960+w/2)-960)/e+W_/2
        z=np.zeros((60,200)); yy=np.linspace(y0,y1,60).astype(int); xx=np.linspace(x0,x1,200).astype(int); ok=(yy>=0)&(yy<h); z[ok]=a[yy[ok]][:,np.clip(xx,0,W_-1)]
        if z.mean()<=.2 and max(q.mean() for q in np.array_split(z,n,1))<=.31: hit=dy; break
    c['dy']=hit if hit is not None else 600; print('   recorte',c['foto'],c['txt'],'desce',hit,'pe em',round(oy+(hit or 0)+h*e))
fala=lambda n:W[str(n)][-1][1]+.45   # fim da ultima palavra + folga
OUT=[];t=INTRO=9.72 if os.path.exists(P+'rt/public/v/intro.mp4') else 0;AUD=[];SFX=[];n=0;SALTOS=[]
for q,b in enumerate(B):
    if b['narr'] in MAPA:
        g=MAPA[b['narr']]; nn=lambda v:'n'+str(g(float(v[1:]))) if isinstance(v,str) and v[0]=='n' else v
        for c in b['cenas']:
            if isinstance(c['a'],(int,float)): c['a']=g(c['a'])
            for z in('h','t1','t2','clique','ini'):
                if z in c: c[z]=nn(c[z]) if isinstance(c[z],str) else g(c[z])
            for l in c.get('linhas',[]): l['t']=nn(l['t'])
        for x in b['textos']: x['a'],x['b']=g(x['a']),g(x['b'])
    m=MUS[b['id']]; bt=60/m['bpm']; d=D.get(b['narr']) or fala(b['narr']); dep=0
    if b['id']=='ide': dep=sum(DEP[i[0]]['dur']+.6 for i in INFO)+.5
    k=math.ceil((d+.75+dep)/bt/2)*2          # tempos ate o refrao (multiplo de 2)
    if b['id'] not in('ide',): 
        while (k%4): k+=1
        if k*bt-d-.25>2.2: k-=2
    if b['id']=='abertura': k=max(k,24)
    if b['id'] in V1 and b['id'] not in('ide','bairro','final'): k=V1[b['id']]
    k=REFRAO.get(b['id'],k)
    if b['id']=='ide': m['c']=k*bt+m['c']
    if b['id']=='verso': m['c']=MUS['passou']['c']+(12+k)*bt
    n0=k*bt-d-.25-dep-globals().get('ADI',{}).get(b['id'],0); fimb=k+(b.get('fimr') or b['resp']); L=fimb*bt; EX=0
    if b['id']=='algo': EX=678/FPS; SALTOS.append([round((t+(k+8)*bt+3)*FPS),678,0])
    if b['id'] in('consag','intelli'): EX=math.ceil(L*FPS)/FPS-L; SALTOS.append([round((t+(k+1.6)*bt)*FPS),round((L+EX)*FPS),1500])
    L+=EX
    fr=lambda s:round((t+s)*FPS)
    f0=fr(0); f1=fr(L); beats=[i*bt for i in range((k+8 if b['id']=='algo' else fimb)+1)]
    def an(a):
        if a=='i': return 0
        if isinstance(a,str): return (k+float(a[1:]))*bt
        s=n0+a; h=min((i*bt/2 for i in range(2*fimb)),key=lambda x:abs(x-s)); return h if abs(h-s)<.13 else s
    cs=[]
    for i,c in enumerate(b['cenas']): c=dict(c); c['st0']=an(c.pop('a')); cs.append(c)
    tx=[]
    for x in b['textos']:
        x=dict(x); x['_a']=x['a']; x['a'],x['b']=n0+x['a'],n0+x['b']; tx.append(x)
    for i,c in enumerate(cs):
        e=cs[i+1]['st0'] if i+1<len(cs) else L; xs=[x for x in tx if c['st0']-.15<=(x['a']+x['b'])/2<e]
        if c['tipo']=='Recorte': recorta(c)
        if xs and (c['tipo']=='Cheia' or c.get('fixo')): encaixa(c,xs)
        elif xs and c['tipo']=='Trio': encaixa_trio(c,xs)
        elif xs and c['tipo'] in('Rolo','Pilha','Giro','VideoCheio') and xs[0]['pos']!='c': c['tx']=1
    outc=[]
    for i,c in enumerate(cs):
        e=cs[i+1]['st0'] if i+1<len(cs) else L; ini=fr(c['st0'])-f0; fim=fr(e)-f0; sob=0 if i+1>=len(cs) else (round((n0+cs[i+1]['h_'])*FPS)-fim+2 if cs[i+1].get('sobre') else 12)
        rel=lambda x: (round((n0+float(x[1:]))*FPS)-ini if x[0]=='n' else int(x[1:])) if isinstance(x,str) else round((n0+x)*FPS)-ini
        c['cor']=c.get('cor',b['cor'])
        for kk in('h','clique','t1','t2','ini'):
            if kk in c and not(kk=='h' and c['tipo'] not in('Arte','Hoje','Final')): c[kk]=max(rel(c[kk]),0 if kk=='ini' else 5)
        if 'linhas' in c: c['linhas']=[dict(l,t=max(1,rel(l['t'])),**{q:(rel(l[q]) if not isinstance(l[q],list) else [rel(z) for z in l[q]]) for q in('ate','tg','ts','apaga') if q in l}) for l in c['linhas']]
        if 'likes' in c: c['likes']=[dict(l,t=rel(l['t'])) for l in c['likes']]
        if 'T' in c: c['T']={a:rel(v) for a,v in c['T'].items()}
        if 'vai' in c: c['vai']=rel(c['vai'])
        for qt,qn,qg in c.pop('sons',[]): SFX.append((t+c['st0']+rel(qt)/FPS,qn,qg))
        c['b']=[round(x*FPS)-ini for x in beats if ini-1<=x*FPS<fim-3]
        if c['tipo']=='Ide':
            x0=n0+d+.3; it=[]
            for nome,N,E_,uf,z,s in sorted(INFO,key=lambda i:ORD.index(i[0])):
                de=round(x0*FPS)-ini; x1=(de+ini)/FPS; Q=DEP[nome]; du=Q['dur']; AUD.append(dict(n=nome,t=round(f0/FPS+x1,4))); it.append(dict(n=nome,nome=N,estado=E_,tag=TAGS[nome],uf=uf,z=z,s=s,de=de,dur=round(du*FPS)-CORTA_FIM.get(nome,0),W=Q['W'],H=Q['H'],L=Q['L'],T=Q['T'],leg=[dict(de=round(a*FPS),ate=round(z_*FPS),t=tt) for a,z_,tt in LEG[nome]],dest=[dict(de=round(a*FPS),ate=round(z_*FPS),p=p_,g=g_,o=o_) for a,z_,p_,g_,o_ in DES[nome]])); SFX.append((t+x0-.3,'whoosh',-10)); SFX.append((t+x0+.18,'ouro',-14)); SFX+=[(t+x0+a+.1,'whoosh',-17) for a,*_ in DES[nome]]+[(t+x0+a+.2,'ouro',-21) for a,*_ in DES[nome]]; x0+=du+.6
            c['itens']=it
        c['de']=ini; c['dur']=fim-ini+sob; c['d']=fim-ini; outc.append(c); T0=t+c['st0']
        if c['tipo']=='Video' and c['src']=='algo': AUD.append(dict(video='algo',t=(f0+ini)/FPS,fim=t+L))
        # som de cada coisa
        ty=c['tipo']; nb=c['b']
        if i and c['ent']!='corta': SFX.append((T0-.12,'whoosh',-13 if ty!='Cheia' else -14))
        if ty in('Cheia','Quadro','VideoCheio','Recorte'): SFX.append((T0+.03,'foto',-13))
        if ty=='Arte': SFX+=[(T0+c['h']/FPS-.5,'whoosh',-9),(T0+c['h']/FPS,'impacto',-6 if not c.get('rap') else -10)]
        if ty in('Numero','Recorte','Logo'): SFX.append((T0+(.28 if ty=='Logo' else 0 if ty=='Numero' else .1),'impacto',-9))
        if ty=='Artes' and c.get('rap'): SFX+=[(T0+(2+i_*c['rap'])/FPS,'foto',-15) for i_ in range(0,len(c['lista']),1 if c['rap']>3 else 4)]
        elif ty in('Multi','Trio','Artes','Pilha','Giro'): SFX+=[(T0+x/FPS,'foto',-14) for x in (sorted(nb+[(p+q)/2 for p,q in zip(nb,nb[1:])]) if ty in('Multi','Artes') else nb)[:len(c.get('fotos',c.get('lista',[])))]]
        if ty=='Rolo': SFX+=[(T0+x/FPS,'click',-14) for x in nb]+[(T0,'projetor',-20)]
        if ty=='Dilema': SFX+=[(T0+c['t2']/FPS,'impacto',-5)]
        if ty=='DaPlay': SFX+=[(T0+c['clique']/FPS,'click',-3),(T0+c['clique']/FPS+.02,'impacto',-12)]
        if ty in('Frase',): SFX+=[(T0+l['t']/FPS,'impacto',-8) for l in c['linhas'] if l.get('g')]
        if ty=='Capa': SFX+=[(T0,'impacto',-4),(T0+.3,'ouro',-9)]
        if ty in('Logo','Capa'): SFX.append((T0+.4,'ouro',-12))
    for x in tx: x['de']=max(0,round(x['a']*FPS)-2); x['ate']=round(x['b']*FPS); SFX.append((t+x['a'],'click2',-15)); [x.pop(q) for q in('a','b','_a')]
    
    OUT.append(dict(id=b['id'],cor=b['cor'],ini=f0,fim=f1,cenas=outc,textos=tx,passa=b['passa'],pf=[p for c in outc for p in c.get('fotos',[])][:7]))
    AUD.append(dict(narr=b['narr'],id=b['id'],t=round(t+n0,3),ini=t,ref=t+k*bt,fim=t+L,c=m['c'],resp=b['resp'],dep=dep))
    SFX.append((t-.35,'whoosh',-6)); SFX.append((t-.02,'impacto',-7))
    if b['id']=='batismo': SFX.append((t+n0+3.3,'agua',-9))
    if b.get('ris') or b['id'] in('abertura','dance','final','olimp','help','vigilia'): SFX.append((t+k*bt-2.9,'riser',-15))
    if b['id']!='ide': SFX.append((t+k*bt,'impacto',-8))
    print(b['id'],'ini',round(t,2),'narr+',round(n0,2),'refrao',round(t+k*bt,2),'fim',round(t+L,2),'| seg',round(m['c']-k*bt,2),'->',round(m['c']-k*bt+L,2)); t+=L
VIN=4.7 if os.path.exists(P+'rt/public/v/vinheta.mp4') else 0   # finalizacao oficial da FJU, depois do final
json.dump(dict(fps=FPS,vin=round(VIN*FPS),total=round(t*FPS),intro=round(INTRO*FPS),saltos=SALTOS,blocos=OUT),open(P+'rt/linha.json','w'),ensure_ascii=False)
json.dump(dict(aud=AUD,sfx=sorted(SFX),dur=t+VIN,vin=t if VIN else 0),open(P+'audio.json','w'),ensure_ascii=False)
us=set(p for b in OUT for c in b['cenas'] for p in c.get('fotos',[])+([c['foto']] if c.get('foto') else [])); print('total',round(t,1),'s; fotos usadas',len(us),'de',len(FT),'faltando',[p for p in us if p not in FT]); 
print('nao usadas:',' '.join(p+':'+FT[p]['p'][1 if FT[p]['p'][0]=='EVENTOS' else 0][:9] for p in FT if p not in us))
