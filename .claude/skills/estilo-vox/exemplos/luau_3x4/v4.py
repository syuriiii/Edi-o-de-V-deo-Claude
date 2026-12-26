from base import *; from base import _m
sc,cl,sk,ns,fj,e27,sao,cq,an,co,ea,lu=map(w,(2.3,2.55,3.32,4.24,5.04,6.38,7.0,7.52,8.04,9.22,9.76,10.26)); FIM=w(9.15)
@memo
def listras():
    a=fundo((238,206,150),(222,170,104),None,3).copy()
    yy,xx=np.mgrid[0:2100,0:1560].astype('float32'); r=np.hypot(xx-250,yy-1500)
    for i,c in enumerate(((120,52,30),(196,78,30),(232,140,40),(246,190,80))): m=(np.abs(r-(620+i*95))<47); a[m,:3]=(np.float32(c)*tex_papel(2100,1560,4)[m][:,None]).clip(0,255)
    return a
@memo
def celular():
    a=np.zeros((620,330,4),'uint8'); 
    def rr(x0,y0,x1,y1,r,c): 
        cv2.rectangle(a,(x0+r,y0),(x1-r,y1),c,-1); cv2.rectangle(a,(x0,y0+r),(x1,y1-r),c,-1); [cv2.circle(a,p,r,c,-1,cv2.LINE_AA) for p in ((x0+r,y0+r),(x1-r,y0+r),(x0+r,y1-r),(x1-r,y1-r))]
    rr(6,6,324,614,46,(30,26,34,255)); rr(24,24,306,596,32,(120,40,170,255)); rr(110,38,220,62,12,(30,26,34,255))
    for i in range(3):
        for j in range(4): rr(52+i*82,120+j*100,112+i*82,180+j*100,14,((255,206,20,255),(255,128,20,255),(240,240,240,255))[(i+j)%3])
    return sombra(recorte(a,12),10,14,16,.5)
@memo
def curtida():
    a=np.zeros((460,560,4),'uint8'); m=np.zeros((460,560),'uint8'); cv2.rectangle(m,(50,20),(510,340),255,-1); m=cv2.GaussianBlur(m,(0,0),22); m=((m>127)*255).astype('uint8'); cv2.fillPoly(m,[np.array([(210,330),(280,430),(350,330)])],255)
    m=cv2.GaussianBlur(m,(0,0),1.2); a[...,:3]=VERMELHO; a[...,3]=m; t=np.linspace(0,2*math.pi,200); x=16*np.sin(t)**3; y=-(13*np.cos(t)-5*np.cos(2*t)-2*np.cos(3*t)-np.cos(4*t)); cv2.fillPoly(a,[np.int32(np.c_[280+x*7.2,175+y*7.2])],(255,248,240,255),cv2.LINE_AA)
    return sombra(recorte(a,12),10,14,16,.5)
@memo
def xis(l=420,c=VERMELHO):
    a=np.zeros((l,l,4),'uint8'); [cv2.line(a,p,q,(*c,255),40,cv2.LINE_AA) for p,q in (((40,40),(l-40,l-40)),((l-40,40),(40,l-40)))]; return sombra(a,5,8,8,.4)
def c1():
    return Cena([C(listras(),540,M,4,foco=False),
     C(tit('1977',980,460),540,kf((-.3,900),(.3,330,mola)),2,foco=False),
     C(el('telefone',860),540,kf((-.2,1700),(.4,890,mola)),1.1,rot=lambda t:-3+(math.sin(t*55)*2.6 if .95<t<1.75 else 0),tremor=.08),
     C(celular(),kf((sc-.05,1500),(sc+.35,790,mola)),1000,.95,rot=kf((sc-.05,40),(sc+.35,9,mola)),ini=sc-.05),
     C(xis(),790,1000,.94,esc=bate(sc+.55,.95),ini=sc+.55,foco=False),
     C(curtida(),kf((sk-.05,-500),(sk+.35,300,mola)),1090,.92,rot=kf((sk-.05,-40),(sk+.35,-7,mola)),ini=sk-.05),
     C(xis(420,NO),290,1070,.91,esc=bate(sk+.2,.9),ini=sk+.2,foco=False),PO(0),marca(False)],
     treme(cam(-.4,ns),[sc+.72,sk+.37],18),1,8)
def c2():
    t=ns-.25
    return Cena([F((30,40,120),(200,20,120),(110,60,180),5,780,560),R((255,200,120),480,.35),
     C(tira('Nasce a',80,PAPEL,PRETO,seed=4),cai(t+.15,-500,250),150,1,rot=-3,foco=False,tremor=.1),
     C(sombra(fju(900),10,16,14,.5),540,360,1.8,esc=bate(fj,1,.25),ini=fj,foco=False),
     C(foto('luau2.jpg',960,(0,.22,1,1)),540,kf((t,1800),(t+.6,890,mola)),1.1,rot=kf((t,-12),(t+.6,2,mola)),foco=False),
     C(tira('a galera no Luau 2026',56,AM,NO,seed=6),cai(fj+.45,1700,600),1230,.93,rot=-2,ini=fj+.45,foco=False,tremor=.1),
     C(tira('Foto: Universal.org',28,PAPEL,PRETO,seed=7),230,1392,1,fixa=True,foco=False),PO(t)],
     treme(cam(t,e27),[fj+.2],20),1,7)
def ano(t):
    n=1977+int(round(50*entrasai((t-e27)/(sao-e27+.1),2)))
    if ('a',n) not in _m: _m[('a',n)]=sombra(aparar(titulo(str(n),620,230,(255,248,235),2,.5)),6,10,10,.4)
    return _m[('a',n)]
@memo
def conf(i):
    c=(AM,MG,(255,248,235),RX,TE)[i%5]; return sombra(rasgado(46+i%3*16,30+i%4*9,c,i+1),3,5,5,.35)
def c3():
    t=e27-.25; r=np.random.RandomState(5); L=[]
    for i in range(26):
        x,v,q,g=r.randint(30,1050),r.uniform(420,760),r.uniform(0,.5),r.uniform(-200,200)
        L.append(C(conf(i),lambda t,x=x,i=i:x+math.sin(t*3+i)*26,lambda t,v=v,q=q:-80+(t-cq-q)*v,.95-.006*i,rot=lambda t,g=g:t*g,ini=cq+q,foco=False))
    return Cena([F((255,120,30),(214,10,90),(255,170,50),5,780,700),R((255,236,170),640,.45),
     C(tit('50',900,860,(255,214,40)),540,560,1.6,esc=bate(cq,1,.24),ini=cq,foco=False),
     C(ano,540,kf((t,700),(cq-.1,700),(cq+.2,1240,entrasai)),1,esc=kf((cq-.1,1.45),(cq+.2,.8,entrasai)),foco=False),
     C(tira('ANOS',150,PAPEL,VERMELHO,'Anton-Regular.ttf',4),540,cai(an-.1,1800,1010),.95,rot=-3,ini=an-.1,foco=False,tremor=.1),*L,PO(t),marca()],
     treme(cam(t,FIM,-.2,.1),[cq+.18],30),1,6)
quadro=Filme([(c1,0,None),(c2,ns+.05,'papel'),(c3,e27-.1,'mergulho'),(lambda:final(FIM-.05),FIM+.05,'vira')]); DUR=FIM+2.9
if __name__=='__main__': rodar(quadro,DUR,__file__)
