from base import *; from base import _m
fe,co,ha,no,pr,ba,os_,re_,mu,am,f=map(w,(.84,1.84,2.98,3.76,4.12,5.22,6.02,7.14,7.88,8.64,9.5)); FIM=w(9.98)+.05
def c1():
    return Cena([F((250,226,170),(240,176,96),(255,240,200)),R((255,250,225),700,.4),
     C(tit('LUAU',900,430),540,kf((-.3,700),(.25,360,mola),(co-.1,360),(co+.1,-500,entra)),2,foco=False),
     C(tit('COMIDA',930,430),540,cai(co-.12,1500,330,.35),2,foco=False,ini=co-.15),
     C(el('violao',560),kf((0,560),(co-.12,540,lim),(co+.12,-700,entra)),kf((-.3,1500),(.35,890,mola),(co-.12,890),(co+.12,700,entra)),1,rot=kf((-.3,20),(.35,7,mola),(co-.12,4),(co+.12,-60,entra)),tremor=.12),
     C(tira('não era festa',92,PAPEL,PRETO,seed=4),540,kf((w(.3),1700),(w(.3)+.35,1190,mola),(co-.1,1190),(co+.15,1800,entra)),.93,rot=-3,foco=False,tremor=.1),
     C(el('tigela',860),540,kf((co-.15,-700),(co+.08,850,entra)),1,esc=kf((co+.08,1.06),(co+.35,1,mola)),rot=kf((co-.15,-14),(co+.08,2,entra)),ini=co-.15,tremor=.08),
     C(tira('Luau era comida.',62,AM,NO,seed=6),540,cai(co+.25,1700,1290),.9,rot=2,foco=False,tremor=.1),PO(0),marca(False)],
     treme(cam(-.4,2.5),[co+.08],26),1,8)
def c2():
    t=w(2.6)
    return Cena([F((16,96,120),(120,206,200),(60,160,170)),C(raios((255,236,160)),540,420,3.4,rot=lambda t:t*5,alfa=.5,foco=False),
     C(tit('HAVAÍ',880,390,(255,236,190)),540,cai(ha-.1,1500,290),2,foco=False),*mar(t,470,((14,128,140),(10,100,122),(6,72,98))),
     C(el('taro',640),kf((t,1500),(t+.6,430,mola)),800,1.05,rot=kf((t,50),(t+.6,-4,mola),(w(6),4,lim)),tremor=.1),
     C(el('tigela',560),760,cai(pr-.08,1900,1010),.95,rot=-3,ini=pr-.1,tremor=.08),
     C(tira('luau = nome do prato',64,PAPEL,PRETO,seed=4),540,1250,.88,rot=-2,escreve=kf((no,0),(pr+.15,1,lim)),ini=no,foco=False,tremor=.08),
     C(tira('servido nos banquetes',50,AM,NO,seed=9),cai(ba-.35,1800,560),610,.86,rot=3,ini=ba-.35,foco=False,tremor=.1),PO(t),marca()],
     treme(cam(t,w(6)),[pr+.1],12),1,7)
def bil(t):
    b=_m.get('bil')
    if b is None:
        b=rasgado(560,620,PAPEL,12); colar(b,aparar(texto('RECEITA DO LUAU',56,VERMELHO,'Anton-Regular.ttf')),310,80); colar(b,risco(500,40,PRETO,3,5),310,130)
        for i,s in enumerate(('música','amigos','fé')): y=215+i*120; cv2.rectangle(b,(70,y-34),(138,y+34),(40,30,30,255),6,cv2.LINE_AA); a=aparar(texto(s,84,PRETO)); colar(b,a,180+a.shape[1]/2,y+(10 if s=='amigos' else 0))
        _m['bil']=b
    b=b.copy()
    for i,q in enumerate((mu,am,f)):
        k=lim((t-q)/.18)
        if k>0:
            y=215+i*120; p=np.array([(78,y-4),(102,y+24),(152,y-52)],float); n=int(2+38*k); X=np.interp(np.linspace(0,2,40)[:n],[0,1,2],p[:,0]); Y=np.interp(np.linspace(0,2,40)[:n],[0,1,2],p[:,1]); cv2.polylines(b,[np.int32(np.c_[X,Y])],False,(*VERMELHO,255),16,cv2.LINE_AA)
    return sombra(b,12,18,18,.5)
def c3():
    t=os_-.15
    return Cena([F((255,190,70),(226,60,110),(255,150,60),5,780,700),R((255,240,190),560,.35),
     C(tit('O NOSSO',940,330,VERMELHO),540,cai(os_+.1,1200,250),2,foco=False),
     C(templo(1150),540,vai(t,1500,690),1.5,foco=False),C(multidao(1650),540,vai(t+.1,1900,1080),1.2,foco=False),
     C(bil,cai(re_-.25,1700,590),930,.95,rot=kf((re_-.25,14),(re_+.2,-3,mola)),ini=re_-.25,foco=False,tremor=.08),
     C(tira('Foto: Universal.org, Luau 2026',26,PAPEL,PRETO,seed=7),270,1392,1,fixa=True,foco=False),PO(t),marca()],cam(t,FIM,-.2,.1),1,6)
quadro=Filme([(c1,0,None),(c2,w(2.72),'papel'),(c3,w(5.95),'vira'),(lambda:final(FIM-.1),FIM,'mergulho')]); DUR=FIM+2.55
if __name__=='__main__': rodar(quadro,DUR,__file__)
