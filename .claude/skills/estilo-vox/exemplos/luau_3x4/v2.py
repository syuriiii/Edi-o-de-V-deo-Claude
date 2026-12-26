from base import *; from base import _m
le,to,se,sa,ja,di,na,fj,e27,cai_,d9,nv,ed,lu=map(w,(1.14,1.78,2.16,2.48,3.18,3.94,4.12,5.04,6.44,7.44,7.78,7.94,9.12,9.48)); FIM=w(9.05)
def c1():
    return Cena([F((250,214,140),(236,150,60),(255,236,180)),R((255,250,225),760,.4),
     C(tit('TÁ NA LEI',930,420),540,kf((-.3,900),(.3,330,mola)),2,foco=False),
     C(el('lei',900),540,kf((-.2,1700),(.4,930,mola)),1,rot=kf((-.2,-16),(.4,-3,mola)),esc=kf((le-.1,1),(le,1.09,entra),(le+.3,1,mola)),tremor=.1),
     C(tira('Lei nº 14.616, de 2023',66,PAPEL,PRETO,seed=4),540,1300,.92,rot=-2,esc=bate(le),alfa=kf((le,0),(le+.08,1)),ini=le,foco=False,tremor=.08),PO(0),marca(False)],
     treme(cam(-.4,w(1.9)),[le+.05,le+.2],24),1,8)
def cal(t):
    b=_m.get('cal')
    if b is None:
        b=rasgado(900,980,PAPEL,12); cv2.rectangle(b,(24,24),(956,190),(*VERMELHO,255),-1); colar(b,aparar(texto('JANEIRO 2027',120,(255,248,235),'Anton-Regular.ttf')),490,107)
        for i,s in enumerate('DSTQQSS'): colar(b,aparar(texto(s,54,VERMELHO if i==6 else CINZA_,'Anton-Regular.ttf')),110+i*127,250)
        for d in range(1,32): p=d+4; colar(b,aparar(texto(str(d),64,PRETO,'Anton-Regular.ttf')),110+(p%7)*127,345+(p//7)*92)
        _m['cal']=b
    b=b.copy(); k=lim((t-sa+.05)/.35)
    if k>0:
        a=np.linspace(-1.9,4.75,90)[:max(2,int(90*k))]; q=np.linspace(1.04,.94,90)[:len(a)]
        cv2.polylines(b,[np.int32(np.c_[872+np.cos(a)*72*q,437+np.sin(a)*54*q])],False,(*VERMELHO,255),13,cv2.LINE_AA)
    return sombra(b,12,18,20,.5)
CINZA_=(110,104,98)
def c2():
    t=w(1.55); z=e27+.1
    return Cena([F((70,18,120),(190,20,120),(220,50,140),5,780,700),R((255,120,190),700,.3),
     C(cal,kf((z,540),(z+.6,-262,entrasai)),kf((t,1700),(t+.55,650,mola),(di-.1,650),(di+.35,570,entrasai),(z,570),(z+.6,745,entrasai)),1,rot=kf((t,12),(t+.55,-2,mola),(z,-2),(z+.6,0)),esc=kf((di-.1,1),(di+.35,.9,entrasai),(z,.9),(z+.6,2.1,entrasai)),foco=False,tremor=.06),
     C(tira('2º sábado, todo ano',58,AM,NO,seed=6),kf((se,1700),(se+.4,560,mola),(di-.15,560),(di+.15,1800,entra)),1190,.9,rot=2,ini=se,fim=di+.2,foco=False,tremor=.1),
     C(tit('DIA NACIONAL DA',930,165,AM),540,kf((di,1700),(di+.4,1105,mola),(z,1105),(z+.35,1800,entra)),.88,ini=di,foco=False),
     C(sombra(fju(440),6,10,10,.4),540,kf((fj-.1,1800),(fj+.3,1280,mola),(z,1280),(z+.35,1900,entra)),.88,ini=fj-.1,foco=False),PO(t),marca()],
     treme(cam(t,z+.8,-.2,.04),[fj+.1],10),1,7)
def c3():
    t=cai_-.25
    return Cena([F((255,190,40),(244,96,30),(255,214,90),5,780,640),R((255,246,190),560,.5),
     C(largura(fundo_sol(),900),540,vai(t,1200,560),2.6,rot=lambda t:t*4,foco=False),
     C(tit('9',600,740),540,500,1.8,esc=bate(d9+.1,1,.22),ini=d9+.1,foco=False),
     C(templo(1150),540,vai(t+.1,1700,1030),1.3,foco=False),C(multidao(1650),540,vai(t+.2,1900,1420),1.1,foco=False),
     C(tira('SÁBADO',90,MG,(255,255,255),'Anton-Regular.ttf',4),cai(d9+.4,-600,250),800,.93,rot=-4,ini=d9+.4,foco=False),
     C(tira('JANEIRO',90,AM,NO,'Anton-Regular.ttf',6),cai(d9+.55,1700,830),800,.93,rot=3,ini=d9+.55,foco=False),PO(t),marca()],
     treme(cam(t,FIM,-.15,.1),[d9+.3],26),1,6)
@memo
def fundo_sol():
    a=np.zeros((900,900,4),'uint8'); p=[]
    for i in range(48): r=430 if i%2 else 350; g=i*math.pi/24; p.append((450+r*math.cos(g),450+r*math.sin(g)))
    cv2.fillPoly(a,[np.int32(p)],(255,236,120,255),cv2.LINE_AA); return sombra(a,8,12,14,.3)
quadro=Filme([(c1,0,None),(c2,w(1.9),'vira'),(c3,cai_-.1,'mergulho'),(lambda:final(FIM),FIM+.1,'papel')]); DUR=FIM+2.8
if __name__=='__main__': rodar(quadro,DUR,__file__)
