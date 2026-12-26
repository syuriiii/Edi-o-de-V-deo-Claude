from base import *; from base import _m
ma,lo,ag,en,ou,fo,mm,lu,re_,br,a26,a27,sf,vc=map(w,(.52,.96,1.74,2.5,2.92,3.54,4.3,4.94,5.12,6.02,6.68,8.28,9.64,10.02)); FIM=w(10.75)
def c1():
    v=kf((en,0),(ou+.1,1,entrasai)); est_=el('maraca',900)
    return Cena([F((90,190,226),(236,240,214),(170,224,238),5,780,640),R((255,255,240),700,.45),
     C(tit('MARACANÃ',930,400),540,kf((-.3,700),(.3,330,mola),(en,330),(ou+.1,250,entrasai)),2,foco=False),
     C(est_,lambda t:540-0*v(t),lambda t:(kf((-.3,1600),(.4,860,mola))(t))-190*v(t),1.1,esc=lambda t:1-.22*v(t),rot=-2,tremor=.08),
     C(est_,kf((ou-.2,1700),(ou+.2,540,mola)),1025,1.02,esc=.78,rot=2,ini=ou-.2,tremor=.08),
     C(tira('78.838 lugares',62,PAPEL,PRETO,seed=4),540,lambda t:cai(lo,1700,1230)(t)+600*v(t),.92,rot=-2,ini=lo,fim=ou+.2,foco=False,tremor=.1),
     C(tira('+ 1 Maracanã',84,AM,NO,'Anton-Regular.ttf',6),540,1235,.95,rot=-2,esc=bate(ou+.15),alfa=kf((ou+.15,0),(ou+.22,1)),ini=ou+.15,foco=False),PO(0),marca(False)],
     treme(cam(-.4,mm-.2),[ou+.15],24),1,8)
def num(t):
    n=int(160*sai((t-lu)/(br-lu),3)); k=f'{n}'
    if ('n',k) not in _m: _m[('n',k)]=sombra(colar(np.zeros((420,1000,4),'uint8'),aparar(texto(k+' MIL'+('+' if n==160 else ''),300,(255,206,20),'Anton-Regular.ttf')),500,210),8,12,8,.75)
    return _m[('n',k)]
def c2():
    t=mm-.35
    return Cena([F((50,12,100),(170,10,110),(200,40,130),5,780,600),R((255,120,190),500,.35),
     C(foto('luau1.jpg',1000,(0,0,1,1)),540,kf((t,1700),(t+.6,835,mola)),1.1,rot=kf((t,10),(t+.6,-1.5,mola)),esc=kf((t,.95),(a27,1.0,lim)),foco=False),
     C(tira('Luau 2026',74,PAPEL,PRETO,seed=4),cai(mm+.05,-600,320),178,.92,rot=-3,ini=mm+.05,foco=False,tremor=.1),
     C(num,540,372,1,ini=lu-.05,esc=kf((lu-.05,.6),(lu+.25,.9,sai),(br-.05,.9),(br+.05,1,sai),(br+.3,.9,mola)),foco=False),
     C(tira('só no Brasil',84,AM,NO,seed=6),cai(br,1700,540),1222,.95,rot=2,ini=br,foco=False,tremor=.1),
     C(tira('Fonte e foto: Universal.org (todas as cidades somadas)',28,PAPEL,PRETO,seed=7),540,1398,1,fixa=True,foco=False),PO(t),marca()],
     treme(cam(t,a27),[br+.05],22),1,7)
@memo
def vaga():
    m=np.zeros((900,700),'uint8'); cv2.ellipse(m,(350,215),(135,165),0,0,360,255,-1,cv2.LINE_AA); cv2.rectangle(m,(290,340),(410,470),255,-1); cv2.ellipse(m,(350,900),(310,480),0,180,360,255,-1,cv2.LINE_AA)
    a=rgba(AM,900,700,9); a[...,3]=m; colar(a,aparar(texto('VOCÊ',170,VERMELHO,'Anton-Regular.ttf')),350,612); return sombra(recorte(a,16),12,14,22,.55)
def c3():
    t=a27-.25
    return Cena([F((255,190,70),(226,60,110),(255,150,60),5,780,700),R((255,240,190),600,.4),
     C(tit('SÓ FALTA',960,360),540,cai(sf-.15,1300,290),2,ini=sf-.15,foco=False),
     C(tit('2027',900,420),540,kf((t,1300),(a27+.25,330,mola),(sf-.2,330),(sf+.05,-500,entra)),2,fim=sf+.1,foco=False),
     C(templo(1150),540,vai(t,1500,760),1.6,foco=False),C(multidao(1700),540,vai(t+.1,1900,1130),1.25,foco=False),
     C(vaga(),540,cai(vc-.2,1900,925,.36),1,ini=vc-.2,tremor=.1),C(multidao(2300),500,vai(t+.15,2100,1650),.92,foco=False),PO(t),marca(False)],
     treme(cam(t,FIM,-.18,.12),[vc+.05],22),1,6)
quadro=Filme([(c1,0,None),(c2,mm-.15,'vira'),(c3,a27-.05,'papel'),(lambda:final(FIM-.05),FIM+.05,'mergulho')]); DUR=FIM+2.5
if __name__=='__main__': rodar(quadro,DUR,__file__)
