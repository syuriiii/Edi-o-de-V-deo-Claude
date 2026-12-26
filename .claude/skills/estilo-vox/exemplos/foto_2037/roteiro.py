import os; exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'base.py')).read().replace("os.path.abspath(__file__)","'/root/projetos/foto2037/x'"))
T=dict(im=.3,a37=1.46,voce=3.72,enc=4.0,foto=4.54,ant=5.12,fun=6.14,gav=6.72,rec=8.3,pes=8.94,lem=10.04,conv=10.48,ris=11.58,ate=12.94,ves=13.7,dia=14.26,alg=15.84,ainda=17.9,out=18.84,anos=20.0,pens=22.26,com=23.34,simp=24.28,bora=25.18,ess=27.36,fo2=27.76,nao=28.7,ex=29.46,mas=31.8,voc=32.02,est=32.94,nela=33.18,fla=34.25,d9=35.4,h15=37.92,esp=39.08,luau=41.46,cur=43.18,tarde=44.96,ines=45.56,fim=48.6)
g=globals(); g.update({'t_'+k:v for k,v in T.items()})
LEG=lambda:mao('09/01/2027',120,(52,46,92))
# ---------- 1. 2037: bloco de calendário que folheia dez anos ----------
@memo
def pagina(ano):
    h,l=760,860; a=rgba((250,243,224),h,l,ano%7); a[:150,:,:3]=(a[:150,:,:3]*np.float32((.74,.16,.14))).astype('uint8')
    colar(a,aparar(texto('JANEIRO',86,(250,240,220),ANT,6)),l/2,80); r=ano==2037
    colar(a,titulo(str(ano),760,480,VERMELHO if r else (54,46,50),ano%9,.55),l/2,455); 
    for x in range(90,l,136): cv2.circle(a,(x,22),13,(60,40,34,255),-1,cv2.LINE_AA)
    return a
QV=[.12+1.34*(1-(1-i/10)**.62) for i in range(11)]   # instante em que cada folha vira (acelera e freia em 2037)
QV=[.10,.34,.54,.70,.84,.96,1.07,1.18,1.29,1.40]
def bloco(t):
    n=sum(t>=q for q in QV); a=np.zeros((1240,900,4),'uint8')
    for i in range(5): cv2.rectangle(a,(24+i*2,420+i*5),(876-i*2,1186+i*5),(214-i*12,200-i*12,172-i*12,255),-1)
    colar(a,pagina(2027+min(n,10)),450,800)
    if n and t-QV[n-1]<.16:             # folha subindo e virando
        k=(t-QV[n-1])/.16; p=pagina(2027+n-1); 
        if k<.5: h=max(8,int(760*math.cos(k*math.pi))); q=cv2.resize(p,(860,h),interpolation=cv2.INTER_AREA); q[...,:3]=(q[...,:3]*(1-.35*k)).astype('uint8'); a[420:420+h,20:880]=q
        else: h=max(8,int(420*-math.cos(k*math.pi))); q=rgba((226,214,188),h,860,1); q[...,:3]=(q[...,:3]*.86).astype('uint8'); a[420-h:420,20:880]=q
    return sombra(a,14,24,26,.5)
def c1():
    L=[FP((226,186,128),(104,66,40),3),
       C(rasgado(560,1300,(120,150,150),4),200,420,1.12,rot=-9,foco=False),C(rasgado(420,1200,(214,160,96),6),950,1650,1.12,rot=-7,foco=False),
       C(polf('vazia',330,1,None),985,365,1.06,rot=11,foco=False),C(anexo('telefone',400),130,1690,1.0,rot=-14,tremor=.12,foco=False),C(anexo('taro',280),1010,1400,.95,rot=18,tremor=.12,foco=False),
       C(bloco,540,930,1,rot=kf((0,-3.5),(1.4,-1.2),(3.6,.4)),esc=kf((t_a37,1),(t_a37+.09,1.07),(t_a37+.4,1)),foco=False),
       C(fita(230,66),540,745,.99,rot=-3,foco=False),
       C(mao('imagine que',140,(44,28,26)),385,395,.98,rot=-5,escreve=kf((-.5,0),(.55,1),e=lim),foco=False),C(mao('estamos em...',140,(44,28,26)),430,530,.98,rot=-5,escreve=kf((.5,0),(1.2,1),e=lim),foco=False),
       C(risco2(620,(196,42,34)),540,1490,.97,rot=-1.5,escreve=ap(t_a37+.16,.4),foco=False),
       C(mao('daqui a dez anos',96,(48,30,26)),640,1610,.97,rot=-2,escreve=ap(t_a37+.45,.75),foco=False),
       PO(0,1,.55),LUZ(330,420,.5),MARCA()]
    return Cena(L,treme(kf((0,(-26,30,-.13,-1.1)),(3.7,(16,-14,.10,.5),lim)),[t_a37],13),1,5)
@memo
def risco2(l,c,esp=16):
    a=np.zeros((90,l,4),'uint8'); x=np.linspace(20,l-20,80); r=np.random.RandomState(3)
    for y0,m in ((32,1),(56,.8)): cv2.polylines(a,[np.int32(np.c_[x[:int(80*m)],y0+np.sin(x[:int(80*m)]/l*6)*7+r.randn(int(80*m))]*8)],False,(*c,255),esp-(m<1)*5,cv2.LINE_AA,3)
    return a
# ---------- 2. gaveta: abre, papéis saem, a polaroid aparece ----------
@memo
def gav():
    a=abrir(f'{P}/img/gaveta.png'); return largura(a,1330)
@memo
def carta(s,l=560,h=400,seed=2):
    a=rasgado(h,l,(232,212,170),seed,5); r=np.random.RandomState(seed)
    for y in range(80,h-60,46):
        x=np.arange(50,l-60-r.randint(0,140),7); p=np.c_[x,y+np.cumsum(r.randn(len(x))*3.4)*.35+np.sin(x*.32+r.rand()*6)*6]; cv2.polylines(a,[np.int32(p*8)],False,(92,74,70,255),2,cv2.LINE_AA,3)
    return sombra(a,8,14,16,.5)
PC=(540,1010)
def c2():
    ab=kf((t_voce-.25,-1750),(t_enc+.55,0,sai)); Y=lambda y:(lambda t:y+ab(t))
    s=t_foto+.05
    L=[C(papelf((92,58,36),(34,20,14),5),540,M,1.25,foco=False),C(gav(),540,Y(900),1,foco=False),
       C(polf('M',560,1,'09/01/2027',74),540,Y(990),1,rot=-5,foco=False),
       C(carta(3,640,470,3),kf((s,500),(s+.85,-330,entrasai)),Y(900),.995,rot=kf((s,-7),(s+.85,-38,entrasai)),foco=False),
       C(carta(4,620,450,4),kf((s+.16,590),(s+1.0,1420,entrasai)),Y(1120),.99,rot=kf((s+.16,9),(s+1.0,41,entrasai)),foco=False),
       C(carta(5,600,430,5),kf((s+.3,530),(s+1.15,-360,entrasai)),kf((t_voce-.25,1030-1750),(t_enc+.55,1030,sai),(s+.3,1030),(s+1.15,1560,entrasai)),.985,rot=kf((s+.3,-2),(s+1.15,-30,entrasai)),foco=False),
       C(tira('uma fotografia antiga',62,seed=4),cai(t_foto+.1,-800,540,.5),400,.97,rot=-2,fim=99,alfa=kf((7.1,1),(7.4,0)),foco=False),
       C(tira('no fundo de uma gaveta',62,(60,40,30),(248,232,200),seed=6),cai(t_fun,1800,540,.5),1600,.97,rot=1.6,alfa=kf((7.1,1),(7.4,0)),foco=False),
       PO(3.5,2,.6),LUZ(260,300,kf((3.5,.2),(5.2,.55))),MARCA()]
    return Cena(L,kf((3.4,(0,0,-.05,0)),(5.6,(0,0,.04,.6),lim),(6.6,(0,10,.13,1.2),lim),(8.0,(0,30,.36,5),entra)),1,3)
# ---------- 3. a lembrança ganha vida ----------
def viva(t):
    k=kf((8.6,1),(9.9,.12),(14.9,.10))(t); return pol(velha(clipe((t-8.2)*.70) if t>8.2 else img9('M'),k),.75,LEG(),1,5)
@memo
def balao(l,h,c=(250,244,228),seed=1):
    a=np.zeros((h+90,l+40,4),'uint8'); cv2.ellipse(a,((l+40)//2,h//2+14),(l//2,h//2),0,0,360,(*c,255),-1,cv2.LINE_AA); cv2.fillPoly(a,[np.int32([[l*.62,h*.86],[l*.80,h*.80],[l*.86,h+74]])],(*c,255),cv2.LINE_AA)
    r=np.random.RandomState(seed)
    for i in range(3): x=np.linspace(l*.24,l*(.80-.12*(i==2)),40)+20; cv2.polylines(a,[np.int32(np.c_[x,h*(.34+.17*i)+14+np.sin(x*.12+i)*6+r.randn(40)]*8)],False,(70,58,70,255),7,cv2.LINE_AA,3)
    return sombra(a,6,10,12,.4)
def c3():
    L=[FP((214,176,124),(98,62,40),7),
       C(rasgado(760,1500,(98,128,130),8),640,1590,1.14,rot=-6,foco=False),C(carta(7,900,700,7),140,360,1.1,rot=-14,foco=False),
       C(viva,540,kf((8.0,PC[1]-46),(t_lem-.15,PC[1]-46),(t_lem+.55,775,entrasai)),1,rot=kf((8.0,0),(t_lem,-1.2),(15.5,1.0)),esc=kf((7.9,.90),(t_lem-.15,.93),(t_lem+.55,.86,entrasai)),foco=False),
       C(fita(250,70),540,kf((7.9,-300),(8.0,-300),(8.35,410,sai),(t_lem-.15,410),(t_lem+.55,268,entrasai)),.99,rot=3,foco=False),
       C(mao('você reconhece cada um...',98,(48,30,26)),540,270,.97,rot=-2,escreve=ap(t_rec,.9),alfa=kf((t_lem-.3,1),(t_lem,0)),foco=False),
       C(polf('eles',400,.35,'as conversas',84),cai(t_conv-.12,-500,285,.55),1560,.93,rot=kf((t_conv-.12,-30),(t_conv+.5,-7,mola)),tremor=.1,foco=False),
       C(balao(280,170),245,455,.95,rot=-3,esc=est(t_conv+.38),tremor=.25,foco=False),
       C(polf('elas',400,.35,'as risadas',84,seed=6),cai(t_ris-.12,1600,800,.55),1570,.91,rot=kf((t_ris-.12,30),(t_ris+.5,6,mola)),tremor=.1,foco=False),
       *[C(sombra(mao('ha'+'ha'*(i==2),s,(255,255,255),REE),3,5,5,.6),x,y,.95,rot=r,esc=est(t_ris+.3+.16*i,.3),tremor=.5,seed=i,foco=False) for i,(x,y,r,s) in enumerate(((610,590,-12,130),(715,525,4,155),(850,470,8,140)))],
       PO(8,3,.6),LUZ(300,330,.5),
       C(anel(236,380,(196,42,34),13,2),452,843,.985,rot=-4,escreve=ap(t_ate+.1,.5),foco=False),
       C(tira('até a roupa daquele dia',56,seed=9),cai(t_ves-.25,1700,540,.45),1392,1,rot=-2,fixa=True,foco=False),MARCAE()]
    return Cena(L,kf((7.9,(0,0,0,0)),(t_ate-.25,(8,-10,.06,.4),lim),(t_ate+.6,(-26,-60,.12,-.8),entrasai),(15.9,(-34,-72,.17,-1.4),lim)),1,3)
# ---------- 4. página do álbum: quem ficou, quem se afastou ----------
G=[('o',.115,.29,.21),('f',.258,.335,.20),('f',.372,.355,.20),('o',.66,.375,.20),('f',.775,.375,.21),('o',.905,.40,.19)]
def rosto(i): _,x,y,s=G[i]; s*=1.25; x0=min(max(x-s/2,0),1-s); return (x0,y-s*.42,s)
def vai_pb(i,t0,l=348):
    a0,a1=polf('M',l,.3,None,rec=rosto(i),seed=i+3),polf('M',l,.55,None,rec=rosto(i),seed=i+3,cinza=1)
    def f(t):
        k=suave((t-t0)/.8); return a0 if k<=0 else a1 if k>=1 else cv2.addWeighted(a0,1-k,a1,k,0)
    return f
@memo
def marcafoto(l=386,h=450):    # o lugar vazio que a foto deixa no papel
    a=np.zeros((h+40,l+40,4),'uint8'); cv2.rectangle(a,(20,20),(l+20,h+20),(255,240,206,120),-1); a=cv2.GaussianBlur(a,(0,0),3)
    return a
def c4():
    PX=[(250,610),(545,570),(832,625),(250,1165),(545,1215),(832,1170)]; ordem=[1,0,2,3,4,5]; R=[-6,3,5,4,-3,-5]
    L=[C(papelf((120,84,58),(52,32,24),11),540,M,1.3,foco=False),C(sombra(rgba((226,204,162),1680,1080,9),16,24,30,.6),540,900,1.05,rot=-.6,foco=False)]
    f=[0,1,0,1,0,1]                       # posição -> 1 = se afasta
    quem=[1,0,2,3,4,5]; ro=[0,1,2,0,1,2]; n=0
    ficam,saem=[],[]
    for p,(x,y) in enumerate(PX):
        i=quem[p]; t0=15.35+.09*p
        if G[i][0]=='f': ficam+=[(p,i,x,y,t0)]
        else: saem+=[(p,i,x,y,t0)]
    for q,(p,i,x,y,t0) in enumerate(saem):
        s=t_out+.55+.42*q; dx=(-260,-420,420)[q]; dy=(-900,900,900)[q]
        L+=[C(marcafoto(),x,y,1.0,rot=R[p],alfa=ap(s,.3),foco=False),
            C(vai_pb(i,t_out-.1+.12*q),kf((t0,x),(s,x),(s+1.7,x+dx,entra)),kf((t0,y+900),(t0+.5,y,sai),(s,y),(s+1.7,y+dy,entra)),.985,rot=kf((s,R[p]),(s+1.7,R[p]+(-40,-50,46)[q],entra)),alfa=kf((s+.9,1),(s+1.7,.0)),foco=False),
            C(fita(150,50),x+6,kf((t0,y-1100),(t0+.45,y-206,sai)),.98,rot=R[p]+4,alfa=kf((s+.1,1),(s+.5,.35)),foco=False)]
    for q,(p,i,x,y,t0) in enumerate(ficam):
        b=t_ainda-.35+.22*q
        L+=[C(polf('M',348,.3,None,rec=rosto(i),seed=i+3),x,kf((t0,y+900),(t0+.5,y,sai)),.98,rot=R[p],esc=kf((b,1),(b+.14,1.09),(b+.45,1.03)),foco=False),
            C(fita(150,50),x+6,kf((t0,y-1100),(t0+.45,y-206,sai)),.975,rot=R[p]-4,foco=False),
            C(anel(384,440,(196,42,34),9,q+2),x,y,.972,rot=R[p],escreve=ap(b,.4),foco=False)]
    L+=[C(tira('algumas você ainda vê',58,seed=12),cai(t_alg,-800,540,.5),285,1,fixa=True,rot=-1.6,alfa=kf((t_out-.2,1),(t_out+.1,0)),foco=False),
        C(tira('outras... faz anos',62,(66,52,56),(240,228,206),seed=14),cai(t_out+.05,1800,540,.5),285,1,fixa=True,rot=1.4,foco=False),
        C(mao('a gente se perde de vista',92,(66,42,34)),540,1570,.96,rot=-2,escreve=ap(t_anos-.1,.95),foco=False),
        PO(15.3,4,.6),LUZ(540,700,kf((15,.5),(t_out,.45),(t_out+1.4,.16))),MARCAE()]
    return Cena(L,kf((15.2,(0,-30,-.16,-.8)),(16.3,(0,0,0,0),sai),(22.4,(10,16,.10,.8),lim)),1,3)
# ---------- 5. volta no tempo: "Bora comigo?" ----------
@memo
def tela_cel():
    m=cv2.imread(f'{P}/tmp/mao_cel_tela.png',0); return cv2.GaussianBlur(cv2.dilate(m,np.ones((5,5))),(0,0),1)
@memo
def cel_base(): return abrir(f'{P}/rec/mao_cel_ok.png')
@memo
def bolha(l,h,c,ponta=True,lado=-1):
    a=np.zeros((h+30,l+40,4),'uint8'); r=38
    cv2.rectangle(a,(20+r,10),(20+l-r,10+h),(*c,255),-1); cv2.rectangle(a,(20,10+r),(20+l,10+h-r),(*c,255),-1)
    for x in (20+r,20+l-r):
        for y in (10+r,10+h-r): cv2.circle(a,(x,y),r,(*c,255),-1,cv2.LINE_AA)
    cv2.fillPoly(a,[np.int32([[20,h-50],[20,h+10],[0,h+24],[60,h+8]] if lado<0 else [[20+l,h-50],[20+l,h+10],[40+l,h+24],[l-20,h+8]])],(*c,255),cv2.LINE_AA); return a
INS='/home/user/Edi-o-de-V-deo-Claude/.claude/skills/estilo-retro-motion/x'
SANS=None
for d in ('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',): SANS=d
def celular(t):
    a=cel_base().copy(); S=2; U=np.zeros((878*S,412*S,4),'uint8'); U[...,:3]=(38,24,60); U[...,3]=255
    U[...,:3]=(np.float32((52,26,84))*(1-np.linspace(0,1,878*S)[:,None,None])+np.float32((150,40,104))*np.linspace(0,1,878*S)[:,None,None]).astype('uint8')
    U[:150,:,:3]=(28,18,44); cv2.circle(U,(96,100),34,(255,150,70,255),-1,cv2.LINE_AA); colar(U,_tx('R',40,(40,20,50)),96,100); colar(U,_tx('Rafa',40,(255,255,255)),208,86); colar(U,_tx('online',24,(200,186,220)),196,126)
    colar(U,_tx('9 de janeiro de 2027',26,(226,210,236)),412,206)
    for t0,y,s,l,la in ((23.1,310,'Oi!',170,-1),(23.5,430,'Opa, fala!',300,1)):
        k=mola((t-t0)/.3) if t>t0 else 0
        if k>0: b=bolha(l,84,(255,255,255) if la<0 else (255,206,90),True,la).copy(); colar(b,_tx(s,36,(40,24,54)),b.shape[1]/2,52); colar(U,b,24+l/2+20 if la<0 else 800-l/2-20,y,lim(k))
    if 24.0<t<t_bora:                     # digitando...
        b=bolha(190,96,(255,255,255)).copy()
        for i in range(3): cv2.circle(b,(70+i*45,int(58-12*max(0,math.sin((t*7-i*.8))))),12,(130,110,150,255),-1,cv2.LINE_AA)
        colar(U,b,150,600)
    if t>=t_bora:
        k=mola((t-t_bora)/.34); e=max(.05,.35+.65*k); b=_bora(); b=cv2.resize(b,None,fx=e,fy=e,interpolation=cv2.INTER_AREA); colar(U,b,24+b.shape[1]/2,560+b.shape[0]/2)
    u=cv2.resize(U,(412,878),interpolation=cv2.INTER_AREA); m=tela_cel()[46:46+878,178:178+412].astype('float32')[...,None]/255
    r=a[46:924,178:590]; r[...,:3]=(r[...,:3]*(1-m)+u[...,:3]*m).astype('uint8'); return a
@memo
def _tx(s,tam,c): return aparar(texto(s,tam,c,SANS),0)
@memo
def _bora():
    b=bolha(720,330,(255,255,255)).copy(); colar(b,_tx('Bora',124,(196,30,120)),b.shape[1]/2-110,110); colar(b,_tx('comigo?',124,(196,30,120)),b.shape[1]/2,248); return b
def anoback(t):
    k=lim((t-22.3)/.8); return aparar_ano(int(round(2037-10*entrasai(k,2))))
@memo
def aparar_ano(n): return tit(str(n),470,200,(255,206,90) if n>2027 else (255,255,255),n%5)
def c5():
    L=[C(degrade((40,18,70),(120,34,104),(226,104,60),5),540,M,1.3,foco=False),C(raios((255,170,90)),540,980,1.28,rot=lambda t:-(t-22)*26*(1-suave((t-23.2)/.8))-t*3,alfa=.22,foco=False),
       C(celular,555,kf((22.0,2600),(22.9,1290,sai)),1,rot=kf((22,14),(22.9,-2,sai),(26.8,1)),esc=1.5,foco=False),
       C(anoback,540,275,1,fixa=True,rot=lambda t:-3+2*math.sin(t*3),esc=kf((22.2,.001),(22.5,1,mola)),alfa=kf((23.3,1),(23.45,0)),foco=False),
       C(tira('tudo começou com um simples...',54,seed=16),cai(t_com+.02,-800,540,.45),290,1,fixa=True,alfa=kf((26.3,1),(26.6,0)),rot=-1.5,foco=False),
       PO(22,5,.5),LUZ(540,900,.32,(255,150,120)),MARCA()]
    return Cena(L,treme(kf((21.9,(0,0,-.1,0)),(t_simp,(0,0,.02,.3),lim),(t_bora+.05,(-20,-40,.10,0),entrasai),(26.3,(-24,-60,.15,-.6),lim),(26.95,(-6,-60,.50,-1.5),entra)),[t_bora],8),1,3)
# ---------- 6. a foto que ainda não existe / o lugar é seu ----------
RX,RY,RW,RH=179,137,1170,1183; EM=.70    # tela da polaroid no recorte da mão
@memo
def mao_f():
    a=abrir(f'{P}/rec/mao_foto_ok.png'); return largura(a,int(1520*EM))
@memo
def quimica():     # foto que não revelou: névoa clara
    n=900; m=ruido(n,n,230,5)*.6+ruido(n,n,80,6)*.4; y=np.linspace(0,1,n)[:,None]; a=np.float32((226,218,200))*(1-.10*m[...,None])-np.float32((10,14,24))*y[...,None]; return a.clip(0,255).astype('uint8')
@memo
def masc(): return cv2.GaussianBlur(cv2.resize(cv2.imread(f'{P}/rec/M.png',-1)[...,3],(900,900),interpolation=cv2.INTER_AREA),(0,0),1.2).astype('float32')[...,None]/255
@memo
def tracejado(q):
    """contorno tracejado: 'eles' (amigos) ou 'voce' (lugar vago)"""
    a=np.zeros((900,900,4),'uint8')
    if q=='eles': cs,_=cv2.findContours((cv2.GaussianBlur(masc()[...,0],(0,0),5)>.5).astype('uint8'),cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE)
    else: cs=[np.int32(voce_forma(q=='voce2')).reshape(-1,1,2)]
    for c in cs:
        p=c[:,0]
        if len(p)<200: continue
        d=np.r_[0,np.cumsum(np.hypot(*np.diff(p,axis=0).T))]; passo=30 if q=='eles' else 34
        for s in np.arange(0,d[-1],passo): i,j=np.searchsorted(d,[s,s+passo*.58]); w=p[i:j+1]; w=w[(w>4).all(1)&(w<895).all(1)]; \
            cv2.polylines(a,[np.int32(w)],False,(255,250,236,255) if q=='eles' else (255,214,40,255),5 if q=='eles' else 8,cv2.LINE_AA) if len(w)>1 else None
    if q=='eles': z=np.zeros((900,900),'uint8'); cv2.fillPoly(z,[np.int32(voce_forma(False))],255); a[...,3][cv2.dilate(z,np.ones((13,13)))>0]=0
    return a
@memo
def voce_forma(atras):
    m=np.zeros((900,900),'uint8'); cx=468; cv2.ellipse(m,(cx,338),(43,55),0,0,360,255,-1); cv2.rectangle(m,(cx-20,380),(cx+20,425),255,-1); cv2.ellipse(m,(cx,478),(88,66),0,180,360,255,-1); cv2.rectangle(m,(cx-88,476),(cx+88,690),255,-1); cv2.rectangle(m,(cx-62,680),(cx+62,899),255,-1)
    m=(cv2.GaussianBlur(m,(0,0),7)>128).astype('uint8')*255
    if atras: m[(masc()[...,0]>.4)&(np.arange(900)[:,None]>392)]=0
    m=(cv2.GaussianBlur(m,(0,0),3)>128).astype('uint8'); c,_=cv2.findContours(m,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE); return max(c,key=len)[:,0]
@memo
def voce_cheio(at):
    a=np.zeros((900,900,4),'uint8'); a[...,:3]=(255,226,120); cv2.fillPoly(a,[np.int32(voce_forma(at))],(255,226,120,255),cv2.LINE_AA); return a
def conteudo(t):
    q=quimica()
    if t<31.2:
        viv=velha(clipe(1.2+(t-26.4)*.6),.34); vz=velha(img9('vazia'),.55)
        k1=suave((t-28.2)/.75); k2=suave((t-28.75)/.8)          # pessoas somem, depois a paisagem
        a=viv.astype('float32')*(1-k1)+vz*k1; return (a*(1-k2)+q*k2).clip(0,255).astype('uint8')
    k0=suave((t-31.55)/1.0); viv=lim((t-32.95)/.9); ge=suave((t-32.95)/.75)
    pais=velha(img9('vazia'),.75*(1-suave((t-32.6)/1.0))).astype('float32'); a=q*(1-k0)+pais*k0
    if ge>0: a=a*(1-ge)+clipe(1.0+(t-32.9)*.8).astype('float32')*ge
    a=a.clip(0,255).astype('uint8'); b=np.dstack([a,np.full((900,900),255,'uint8')])
    d1=suave((t-31.7)/.5)*(1-ge)
    if d1>0: colar(b,tracejado('eles'),450,450,d1)
    d2=suave((t-t_voc)/.35)
    if d2>0:
        for at,v in ((False,1-ge),(True,ge)):
            if v>0: colar(b,voce_cheio(at),450,450,v*d2*(.45+.16*math.sin(t*6))); colar(b,tracejado('voce2' if at else 'voce'),450,450,d2*v)
    return b[...,:3]
def segura(t):
    a=mao_f().copy(); x,y,w_,h_=[int(round(v*EM)) for v in (RX,RY,RW,RH)]; x-=2;y-=2;w_+=5;h_+=4
    a[y:y+h_,x:x+w_,:3]=cv2.resize(conteudo(t),(w_,h_),interpolation=cv2.INTER_AREA if w_<900 else cv2.INTER_LINEAR)
    k=1-suave((t-28.9)/.8) if t<31 else suave((t-33.4)/.7)
    if k>0: L=mao('09/01/2027',80,(52,46,92)).copy(); w=L.shape[1]; L[...,3]=L[...,3]*(k if t<31 else ((k*w*1.05-np.arange(w))/18).clip(0,1)); colar(a,L,272,1000)
    return sombra_r(a,'mao',16,24,26,.55)
def digita(s,t0,tam=92,c=(58,46,50),v=.075):
    base=aparar(texto(s,tam,c,MAQ),0); f=fonte(MAQ,tam); cw=base.shape[1]/len(s)
    def g(t):
        n=int(max(0,min(len(s),(t-t0)/v))); a=base.copy(); a[:,int(n*cw)+2:,3]=0; return a
    return g
def branco(t): a=np.empty((60,60,4),'uint8'); a[:]=(255,250,238,255); return a
def c6():
    fz=kf((t_mas-.3,0),(t_nela+.6,1))
    L=[C(papelf((92,58,48),(24,14,20),13,(.5,.35)),540,M,1.3,foco=False),
       C(degrade((84,20,110),(224,60,110),(255,170,60),6),540,M,1.3,alfa=kf((t_est,0),(t_nela+.6,1)),foco=False),C(raios((255,214,110)),540,800,1.28,rot=lambda t:t*7,alfa=kf((t_est,0),(t_nela+.6,.4)),foco=False),
       LUZ(540,760,kf((26,.3),(29,.34),(30,.18),(31.8,.2),(33.5,.5)),(255,196,140)),
       C(segura,570,kf((26.3,1500),(27.3,1210,sai)),1,rot=kf((26.3,7),(27.3,-1.5,sai),(31.4,.6),(34.6,-1.0)),esc=1,foco=False),
       C(tira('essa fotografia...',64,seed=18),cai(t_ess,-800,540,.5),272,1,fixa=True,rot=-1.6,alfa=kf((30.9,1),(31.3,0)),foco=False),
       C(digita('ainda não',t_nao,104),540,640,.985,rot=-1,alfa=kf((31.1,1),(31.5,0)),foco=False),C(digita('existe.',t_ex,150,(178,34,30)),540,775,.985,rot=-1,alfa=kf((31.1,1),(31.5,0)),foco=False),
       C(tira('mas você pode estar nela',62,AM,(50,20,60),seed=20),cai(t_mas-.05,1800,540,.5),272,1,fixa=True,rot=1.3,foco=False),
       C(sombra(mao('você!',165,(255,226,50)),4,6,7,.75),845,530,.97,rot=-6,esc=est(t_voc+.35,.35),tremor=.3,foco=False),
       C(sombra(cv2.flip(seta(165,110,(255,226,50),12,-.25),1),3,5,6,.7),700,655,.97,rot=-12,escreve=None,alfa=ap(t_voc+.55,.2),tremor=.3,foco=False),
       PO(26.4,6,.5),MARCA(),C(branco,540,M,1,esc=40,fixa=True,foco=False,alfa=kf((t_fla,0),(t_fla+.06,1),(35.2,1)),ini=t_fla)]
    return Cena(L,kf((26.2,(0,0,-.12,0)),(27.4,(0,0,0,0),sai),(30.9,(0,-20,.07,.3),lim),(t_mas,(0,-20,.03,.2),entrasai),(t_nela,(4,-30,.06,-.3),entrasai),(34.8,(6,-34,.09,-.5),lim)),1,3)
# ---------- 7. identidade do evento: data, hora, lugar ----------
@memo
def folha9():
    h,l=700,760; a=rgba((255,248,230),h,l,3); a[:150,:,:3]=MG; colar(a,aparar(texto('JANEIRO DE 2027',84,(255,255,255),ANT,2)),l/2,78); colar(a,titulo('9',330,430,(104,20,160),4,.4),l/2-150,410); colar(a,aparar(texto('SÁB',150,LA,ANT)),l/2+175,350); colar(a,aparar(texto('15H',150,MG,ANT)),l/2+175,520)
    for x in range(80,l,120): cv2.circle(a,(x,20),12,(70,10,60,255),-1,cv2.LINE_AA)
    return sombra(a,14,24,26,.5)
@memo
def onda(c,seed=0,h=1200):
    l=1750; x=np.arange(l); a=rgba(c,h,l,seed+20); y=60+34*np.sin(x/l*2*math.pi*(3+seed*.7)+seed*1.9); a[...,3]=((np.arange(h)[:,None]-y[None]).clip(0,1)*255); return sombra(a,0,-8,16,.4)
def c7():
    t0=34.3
    L=[C(degrade((74,18,120),(228,50,120),(255,176,50),8),540,M,1.35,foco=False),C(raios((255,206,90)),540,1000,1.32,rot=lambda t:t*6,alfa=.38,foco=False),
       C(polf('M',560,0,'09/01/2027',100),kf((t0,540),(t_d9-.1,540),(t_d9+.5,190,entrasai)),kf((t0,900),(t_d9-.1,900),(t_d9+.5,470,entrasai),(t_esp,470),(t_esp+.5,-500,entra)),1.04,rot=kf((t0,-3),(t_d9+.5,-12),(41.5,-9)),esc=kf((t0,1.35),(t_d9-.1,1.42),(t_d9+.5,.72,entrasai)),foco=False),
       C(templo(1130),540,kf((t_esp-.1,2700),(t_esp+.75,985,sai)),1.08,foco=False),
       C(onda(MG,1),kf((t0,500),(41.6,580),e=lim),kf((t0,2900),(t_esp,2900),(t_esp+.7,2080,sai)),1.0,foco=False),C(multidao(1750,(1.0,.72,.80)),540,kf((t_esp+.1,2500),(t_esp+.85,1640,sai)),.98,foco=False),
       C(folha9(),kf((t_d9-.15,540),(t_esp-.1,540)),kf((t_d9-.15,-700),(t_d9+.35,1010,mola),(t_esp-.15,1010),(t_esp+.45,455,entrasai)),.97,rot=kf((t_d9-.15,16),(t_d9+.35,-3,mola),(t_esp+.4,2)),esc=kf((t_esp-.15,1.12),(t_esp+.45,.56,entrasai)),foco=False),
       C(anel(330,210,(255,40,40),13,3),715,1165,.95,rot=-3,escreve=ap(t_h15,.4),alfa=kf((t_esp-.25,1),(t_esp-.1,0)),foco=False),
       C(mao('às 15 horas',130,(255,255,255)),540,1540,.95,rot=-3,escreve=ap(t_h15,.6),alfa=kf((t_esp-.2,1),(t_esp,0)),foco=False),
       C(tira('ESPLANADA DO',74,CR,NO,ANT,21),cai(t_esp+.1,-900,540,.45),1290,.95,rot=-1.5,foco=False),C(tira('TEMPLO DE SALOMÃO',92,AM,NO,ANT,22),cai(39.75,2000,540,.45),1420,.94,rot=1,foco=False),
       PO(34.2,7,.8),MARCA(),C(branco,540,M,1,esc=40,fixa=True,foco=False,alfa=kf((34.42,1),(34.95,0,sai)))]
    return Cena(L,treme(kf((34.2,(0,0,-.06,0)),(t_esp-.1,(0,0,.05,.5),lim),(t_esp+.8,(0,0,0,0),entrasai),(41.5,(0,-10,.09,-.4),lim)),[t_d9+.2],12),1,3)
# ---------- 8. final ----------
def c8():
    t0=41.15; n=t_luau-.1
    L=[C(degrade((40,8,84),(216,44,120),(255,150,50),9),540,M,1.4,foco=False),C(raios((255,196,80)),540,660,1.36,rot=lambda t:t*6,alfa=.42,foco=False),
       C(templo(1240,(1.0,.66,.62)),540,kf((t0,1900),(t0+.8,1390,sai)),1.18,foco=False,alfa=.95),
       C(multidao(1750,(.62,.42,.78)),540,kf((t0+.05,2400),(t0+.85,1800,sai)),1.05,foco=False),
       C(polf('M',330,0,None),kf((t0,-400),(t0+.9,215,sai)),1660,.98,rot=-9,tremor=.08,foco=False),C(polf('elas',300,0,None,seed=6),kf((t0+.1,1500),(t0+1.0,870,sai)),1670,.98,rot=8,tremor=.08,foco=False),
       C(sombra(largura(aparar(abrir(f'{EV}/rec/logo_c.png')),930),0,14,26,.55),540,620,1,esc=est(n,.5),foco=False),
       C(sombra(mao('Uma tarde',160,(255,255,255)),4,7,8,.6),370,985,.95,rot=-4,escreve=ap(t_tarde,.45),foco=False),C(tit('INESQUECÍVEL',880,180,AM,3,.35),540,1125,.94,rot=-2,esc=bate(t_ines),ini=t_ines,foco=False),
       C(tira('SÁBADO · 9 DE JANEIRO DE 2027 · 15H',60,CR,NO,ANT,23,960),cai(46.0,-900,540,.45),1330,.93,rot=-1.4,foco=False),
       C(tira('ESPLANADA DO TEMPLO DE SALOMÃO',60,AM,NO,ANT,24,960),cai(46.2,2000,540,.45),1450,.93,rot=1.1,foco=False),
       PO(41,8,.8)]
    return Cena(L,treme(kf((41.0,(0,0,-.16,0)),(42.0,(0,0,0,0),sai),(48.8,(0,-12,.07,-.5),lim)),[n+.15,t_ines+.18],11),1,3)
SEQ=[(c1,0,None),(c2,3.62,'desce'),(c3,8.0,'funde'),(c4,15.45,'papel'),(c5,22.0,'rebobina'),(c6,26.75,'zoom'),(c7,34.42,'corte'),(c8,41.2,'onda')]
D={'desce':.62,'funde':.34,'papel':.7,'rebobina':.56,'zoom':.5,'corte':0,'onda':.7}
_c={}
def cena(i,t):
    if i not in _c: _c[i]=SEQ[i][0]()
    return pinta(_c[i],t)
@memo
def _folhao(n,cs):
    h=3000; a=rgba(cs[n],h,1300,n+3); X=np.arange(1300); r=np.random.RandomState(n); y=70+cv2.resize(r.randn(1,60).astype('float32'),(1300,1),interpolation=cv2.INTER_LINEAR)[0]*13; yy=np.arange(h)[:,None]; a[...,3]=np.minimum((yy-y[None]).clip(0,1),(h-80-y[None]-yy).clip(0,1))*255; return sombra(a,0,-10,18,.4)
def quadro(t):
    for i in range(1,len(SEQ)):
        _,a,tr=SEQ[i]; d=D[tr]
        if not d: continue
        k=(t-(a-d/2))/d
        if not 0<=k<1: continue
        if tr=='funde': return cena(i-1,t)*(1-suave(k))+cena(i,t)*suave(k)
        if tr=='desce':                       # a câmera desce da mesa para a gaveta
            e=entrasai(k,3); y=int(H*e); q=np.zeros((H,W,3),'float32'); A,B=cena(i-1,t),cena(i,t); q[:H-y]=A[y:]; q[H-y:]=B[:y]; n=int(70*math.sin(math.pi*k)); return cv2.blur(q,(1,n)) if n>2 else q
        if tr=='rebobina':                    # chicote para trás, com faixas de fita rebobinando
            e=entrasai(k,3); x=int(W*e); q=np.zeros((H,W,3),'float32'); A,B=cena(i-1,t),cena(i,t); q[:,x:]=A[:,:W-x]; q[:,:x]=B[:,W-x:]; n=int(120*math.sin(math.pi*k)); return cv2.blur(q,(n,1)) if n>2 else q
        if tr=='zoom':
            z=1+entra(k,2)*1.2; q=cena(i-1,t); A=np.float32([[z,0,540*(1-z)],[0,z,900*(1-z)]]); q=cv2.warpAffine(q,A,(W,H)); u=suave((k-.45)/.5); return q if u<=0 else q*(1-u)+cena(i,t)*u
        cs=((232,212,170),(120,150,150),(196,42,34),(226,204,162)) if tr=='papel' else (AM,LA,MG,RX_)
        q=cena(i-1 if k<.5 else i,t)
        for n in range(4): _desenha(q,C(_folhao(n,cs),540,M+(1-2*lim(k*1.18-.06*n))*2500,1,fixa=True,foco=False),t,(0,0,0,0),1,0)
        return q
    return cena(max(i for i,c in enumerate(SEQ) if t>=c[1] or i==0),t)
RX_=(104,20,160)
if __name__=='__main__':
    if sys.argv[1]=='folha': folha(quadro,[float(x) for x in sys.argv[3].split(',')],sys.argv[2],int(os.environ.get('LG',300)),6)
    else: render(os.path.abspath(__file__),float(sys.argv[4]),sys.argv[2],None,int(os.environ.get('PROCS',2)),float(sys.argv[3]))
