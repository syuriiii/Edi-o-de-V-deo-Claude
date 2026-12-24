import cv2,numpy as np,sys,math,subprocess,os
from multiprocessing import Pool
cv2.setNumThreads(1)
RS=float(os.environ.get('RS','2')); FPS,DUR=24,24.5; W,H=int(1080*RS),int(1440*RS); I='../img/'
def cl(x): return 0. if x<0 else 1. if x>1 else x
def eo(x): return 1-(1-cl(x))**4
def io(x): x=cl(x); return x*x*x*(x*(6*x-15)+10)
def mix(a,b,k): return a+(b-a)*k
def rnd(i,k=0): return (math.sin(i*127.1+k*311.7+7.3)*43758.5453)%1*2-1
def pre(a): a=a.astype(np.float32); a[...,:3]*=a[...,3:]/255; a[...,3]/=255; return a
def mips(a):
    m=[a]
    while min(m[-1].shape[:2])>24 and len(m)<7: m.append(cv2.resize(m[-1],None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA))
    return m
def blit(F,m,cx,cy,sc,rot=0,al=1.,ax=.5,ay=.5,add=False,bri=1.,c0=0,c1=None):
    """cx,cy em 1080x1440; sc = px de tela (1080) por px da imagem; escala sempre uniforme"""
    if al<=.004: return
    cx*=RS;cy*=RS;W=F.shape[1];H=F.shape[0];lo=int(c0*RS);hi=H if c1 is None else min(int(c1*RS),H);sc*=RS;k=0
    while k+1<len(m) and sc*2**k<.6: k+=1
    a=m[k];h,w=a.shape[:2];q=sc*m[0].shape[1]/w;r=math.radians(rot);c,s=math.cos(r)*q,math.sin(r)*q;px,py=ax*w,ay*h
    co=[(c*(x-px)-s*(y-py)+cx,s*(x-px)+c*(y-py)+cy) for x,y in((0,0),(w,0),(0,h),(w,h))]
    x0=max(int(min(p[0] for p in co))-1,0);x1=min(int(max(p[0] for p in co))+2,W);y0=max(int(min(p[1] for p in co))-1,lo);y1=min(int(max(p[1] for p in co))+2,hi)
    if x0>=x1 or y0>=y1: return
    M=np.array([[c,-s,cx-c*px+s*py-x0+(c-s)/2-.5],[s,c,cy-s*px-c*py-y0+(s+c)/2-.5]],np.float64)
    b=cv2.warpAffine(a,M,(x1-x0,y1-y0),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT); R=F[y0:y1,x0:x1]
    if add: R+=b[...,:3]*(al*bri)
    else: R*=1-b[...,3:]*al; R+=b[...,:3]*(al*bri)
def im(n,cut=None):
    a=pre(cv2.imread(I+n+'_c.png',-1)); a=a if cut is None else a[cut]; return mips(a)
def mostra(F,G,t,t0,st,sai=99.,dsai=.7,sobe=None,dy=0,dx=0):
    k=1-io((t-sai)/dsai)
    if k<=0 or t<t0: return
    Z=[]
    for i,o in enumerate(G):
        u=t-t0-i*st; al=io(u/.75)
        if al<=0: continue
        Z.append((o,o['x']+dx,o['y']+(1-eo(u/1.15))*(sobe if sobe is not None else min(26,o['tam']*.3))-(1-k)*18+dy,al*k,io((u-.05)/.7)))
    for o,x,y,a,n in Z: blit(F,o['s'],x+.018*o['tam'],y+.035*o['tam'],o['qb'],0,a)
    for o,x,y,a,n in Z:
        if n<1: blit(F,o['b'],x,y,o['qb'],0,a*(1-n))
        blit(F,o['L'],x,y,o['q'],0,a*n)

from scipy import ndimage as nd
def cor(F,q=.7,hue=37):
    h=cv2.cvtColor((np.clip(F,0,255)/255).astype(np.float32),cv2.COLOR_BGR2HSV); H_,S,V=h[...,0],h[...,1],h[...,2]; H_=np.where(H_>300,H_-360,H_); w=H_<140
    return cv2.cvtColor(np.dstack([np.where(w,hue+(H_-hue)*.2,216+(H_-216)*.3),np.where(w,S*q,S*.9),V]).astype(np.float32),cv2.COLOR_HSV2BGR)*255
def flip(m): return [np.ascontiguousarray(a[::-1]) for a in m]
# diamante
a=cv2.imread(I+'diamante.png').astype(np.float32); m=nd.binary_fill_holes(nd.binary_closing(cv2.GaussianBlur(a.max(2),(0,0),2)>16,iterations=9)); l_,n_=nd.label(m); m=l_==1+np.argmax(nd.sum(m,l_,range(1,n_+1))); yy_,xx_=np.where(m); DB=(xx_.min(),xx_.max(),yy_.min(),yy_.max())
al=np.clip((cv2.GaussianBlur(m.astype(np.float32),(0,0),2)-.4)/.5,0,1); DIA=mips(np.dstack([cor(a,.6)*al[...,None],al]).astype(np.float32)); DIAF=flip(DIA)
# anel
a=cv2.imread(I+'anel.png').astype(np.float32); m=a.max(2)>24; yy_,xx_=np.where(m); AC=((xx_.min()+xx_.max())/2,(yy_.min()+yy_.max())/2); AR_=(xx_.max()-xx_.min())/2; m=nd.binary_closing(m,iterations=5)
al=np.clip((cv2.GaussianBlur(m.astype(np.float32),(0,0),1.6)-.4)/.5,0,1); r_=np.dstack([cor(a,.78)*al[...,None],al]).astype(np.float32); ANE=mips(r_)
_g=np.mgrid[0:r_.shape[0]//2,0:r_.shape[1]//2].astype(np.float32); ANG=(np.arctan2(_g[1]-AC[0]/2,-(_g[0]-AC[1]/2))/(2*math.pi))%1   # 0 no topo, sentido horario
# ampulheta em meia resolucao: latao (solido) + vidro (luz somada) + areia desenhada
a=cv2.resize(cv2.imread(I+'ampulheta.png').astype(np.float32),(1240,1656),interpolation=cv2.INTER_AREA); u=.2717*2
P=np.array([(103,100),(115,120),(140,144),(170,157),(215,162),(260,154),(300,132),(340,97),(380,52),(405,29),(425,17),(445,29),(470,58),(510,99),(550,130),(600,152),(650,161),(700,155),(740,130),(768,95)],float)
_yy=np.arange(80,800,.5); _hh=nd.gaussian_filter1d(np.interp(_yy,P[:,0],P[:,1]),14); pf=lambda v: np.interp(v,_yy,_hh); ys=np.arange(1656); hw=np.where((ys*u>104)&(ys*u<766),pf(np.clip(ys*u,104,766))/u,0); CXA=(1136-800)/u; gx=np.arange(1240)-CXA
dentro=np.abs(gx)[None]<hw[:,None]-2; lat=np.zeros((1656,1240),bool); lum=cv2.GaussianBlur(a.max(2),(0,0),1.2); lat[:int(104/u)]=lum[:int(104/u)]>20; lat[int(764/u):]=lum[int(764/u):]>20
for x0,x1 in((938,974),(1298,1336)): lat[int(88/u):int(790/u),int((x0-800)/u):int((x1-800)/u)]|=(lum>20)[int(88/u):int(790/u),int((x0-800)/u):int((x1-800)/u)]
lat&=~dentro; lat=nd.binary_closing(lat,iterations=3)&~dentro; _h=nd.binary_fill_holes(lat); _h[int(99/u):int(771/u)]=(lat&(cv2.GaussianBlur(a.max(2),(0,0),1.5)>15))[int(99/u):int(771/u)]; lat=_h&~dentro; latA=cv2.GaussianBlur(lat.astype(np.float32),(0,0),.8)
ac=cor(a,.8); LAT=np.dstack([ac*latA[...,None],latA]).astype(np.float32); VID=np.dstack([ac*(1-latA[...,None])*np.clip((lum-9)/14,0,1)[...,None],np.zeros((1656,1240))]).astype(np.float32); VID[...,3]=dentro*.10
rs=np.random.default_rng(9); tex=(cv2.GaussianBlur(rs.standard_normal((1656,1240)).astype(np.float32),(0,0),.9)*2.2); som=np.clip(1-.62*(np.abs(gx)[None]/np.maximum(hw[:,None],1))**3,0,1)*(1+.18*np.clip(gx/250,-1,1))[None]
AREIA=(np.array([104,172,222],np.float32)*(np.clip(.80+.16*tex,.3,1.35)*som)[...,None]).astype(np.float32); yn=int(425/u); yb=int(757/u); hi_=np.clip(hw-9,0,None)
topo=[(L,(np.clip(hi_[L:yn],0,None)**2).sum()) for L in range(int(185/u),yn+1,3)]; V0=topo[0][1]
def monte(ap):  # volume do cone
    y=np.arange(yn,yb); r=np.minimum(hi_[yn:yb],np.clip((y-ap)/.5,0,None)); return (r**2).sum()
base_=[(ap,monte(ap)) for ap in range(yn+40,yb+1,3)]
def ampulheta(p,t):
    v=V0*(1-p); Lt=min(topo,key=lambda q:abs(q[1]-v))[0]; ap=min(base_,key=lambda q:abs(q[1]-V0*p*1.0))[0]; Y=np.arange(1656)[:,None]; G=np.abs(gx)[None]; inn=G<hi_[:,None]
    fun=26*np.exp(-(G/46)**2)*min(1,p*8)*(1-p); s1=(Y>Lt+fun)&(Y<yn+6)&inn; s2=(Y>ap+G*.5)&(Y<yb)&inn; S=(s1|s2) if p<.995 else s2
    S=S.astype(np.float32)
    if p<.985:
        w=3.6+.7*np.sin(np.arange(1656)*.05-t*30); f=np.clip(w[:,None]-G+1,0,1)*((Y>yn-30)&(Y<ap+4)); S=np.maximum(S,f*np.clip(.75+.35*np.roll(tex,int(t*1500)%1656,0),0,1))
    S=cv2.GaussianBlur(S,(0,0),.7)[...,None]; o=np.dstack([AREIA*S,S]).astype(np.float32); o=o*(1-VID[...,3:])+VID; o[...,:3]+=0; return o*(1-LAT[...,3:])+LAT
DISS=cv2.GaussianBlur(rs.random((1656,1240)).astype(np.float32),(0,0),1.6); DISS=np.clip((DISS-.5)/.36+.5,0,1)*.55+(np.arange(1656,dtype=np.float32)/1656)[:,None]*.45
MARCA=mips(pre(cv2.imread('../../noite-salvacao/marca.png',-1)))
d_=np.hypot(*np.mgrid[-16:17,-16:17]); PO=[(np.exp(-(d_/5.)**2)[...,None]*np.array([110,178,220,255])).astype(np.float32)]
_r=np.hypot(*np.mgrid[-300:301,-300:301]).astype(np.float32); HALO=mips((np.exp(-(_r/120)**2)[...,None]*np.array([95,160,215,0])).astype(np.float32))
_y,_x=np.mgrid[-150:151,-300:301].astype(np.float32); RISCO=mips(((np.exp(-(_x/130)**2-(np.abs(_y)/7)**1.2)+.35*np.exp(-(_x/110)**2-(_y/45)**2))[...,None]*np.array([120,190,240,0])*np.clip((300-np.abs(_x))/80,0,1)[...,None]).astype(np.float32))
rg=np.random.default_rng(4); GR=[cv2.GaussianBlur(rg.standard_normal((H,W)).astype(np.float32),(0,0),.7)*1.5 for _ in range(3)]
# ---------- mar e ceu da propria arte
BG=np.load('../letras/fundo.npy').astype(np.float32); BG=cv2.resize(BG,(W,H),interpolation=cv2.INTER_AREA) if W!=2160 else BG
b_,g_,r__=BG[...,0],BG[...,1],BG[...,2]; q=np.clip((r__-.42*b_)/26,0,1); ESCU=np.dstack([b_*(1-.45*q),np.minimum(g_,b_*mix(1,.6,q))*(1-.45*q),np.minimum(r__,b_*mix(1,.32,q))*(1-.45*q)]).astype(np.float32)
HX=lambda x: 871+12.5*((x-540)/540)**2
_xs=(np.arange(W)+.5)/RS; _ys=(np.arange(H)+.5)/RS; MARM=np.clip((_ys[:,None]-HX(_xs)[None]-1.2)/1.6,0,1)[...,None].astype(np.float32); Y1=int(868*RS)
hh,ww=(H-Y1)//4+1,W//4; my,mx=np.mgrid[0:hh,0:ww].astype(np.float32); my=868+(my*4+2)/RS; mx=(mx*4+2)/RS; dep=np.clip(my-871,0,None)
def mar(P0,t,ph):
    out=0; iz=1/(dep+14)
    dx=(dep*.030)*np.sin(900*iz*1.0+mx*.006*60*iz*14-t*1.5)+dep*.012*np.sin(mx*.03+t*.9+dep*.05); dy=dep*.022*np.sin(2600*iz+mx*.011+t*1.9)+dep*.013*np.sin(mx*.021-t*1.3+dep*.09)
    for k in(0.,.5):
        f=(ph+k)%1; s=1.26**(f-.5) if False else 1.26**f; w=1-abs(2*f-1); X=540+(mx-540)/s+dx; Y=np.maximum(871+(my-871)/s+dy,871+0*my)
        X=cv2.resize((X*RS-.5).astype(np.float32),(W,H-Y1),interpolation=cv2.INTER_LINEAR); Y=cv2.resize((Y*RS-.5).astype(np.float32),(W,H-Y1),interpolation=cv2.INTER_LINEAR); out=out+cv2.remap(P0,X,Y,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)*w
    return out
def reflexo(F,yb,des,forca,t,alt=430):
    """des(G) desenha a peca ja espelhada num quadro preto; aqui ela ondula e some com a distancia"""
    y0=int(yb*RS); y1=min(int((yb+alt)*RS),H); G=np.zeros((H,W,3),np.float32); des(G); g=G[y0:y1]; n=y1-y0; d=np.arange(n)/RS
    v_=np.sqrt(d+4); sh=(.6+d*.030)*np.sin(v_*3.1-t*2.4)+(.4+d*.022)*np.sin(v_*5.3+t*1.8); X,Y=np.meshgrid(np.arange(W,dtype=np.float32),np.arange(n,dtype=np.float32)); X+=(sh*RS)[:,None].astype(np.float32)
    g=cv2.remap(g,X,Y,cv2.INTER_LINEAR); g=cv2.GaussianBlur(g,(0,0),sigmaX=1.2*RS,sigmaY=2.6*RS); fa=np.exp(-d/(alt*.34))*np.clip((alt-d)/90,0,1)*(.86+.14*np.sin(v_*4.1-t*2.2)); F[y0:y1]+=g*(fa*forca)[:,None,None].astype(np.float32)
def ondas(F,x,yb,t0,t,forca,n=3):
    u=t-t0
    if not 0<u<4: return
    y0,y1=int((yb-70)*RS),min(int((yb+110)*RS),H); Yy,Xx=np.mgrid[y0:y1:4,0:W:4].astype(np.float32)/RS; r=np.hypot(Xx-x,(Yy-yb)*4.6); A=0
    for k in range(n):
        v=u-k*.45
        if v>0: A=A+np.exp(-((r-60-v*190)/(9+v*7))**2)*math.exp(-v*1.1)*min(1,v*4)
    if isinstance(A,int): return
    F[y0:y1]+=cv2.resize((A[...,None]*np.array([120,165,195],np.float32)*forca).astype(np.float32),(W,y1-y0),interpolation=cv2.INTER_LINEAR)
# ---------- letras recortadas da arte
import json
LT=json.load(open('../letras/letras.json')); BASE={0:497.5,1:577.5,2:658.5}
for o in LT: o['L']=mips(pre(cv2.imread(f"../letras/{o['n']}.png",-1)))
def grupo(ln,i0,i1,esc,cx,yb):
    g=[o for o in LT if o['l']==ln][i0:i1]; c=(g[0]['x0']+g[-1]['x1'])/2; out=[]
    for o in g:
        q=o['q']*esc; A=o['L'][0][...,3]; f=max(1,int(round(1/(q*RS)*2))); z=o['L'][min(2,len(o['L'])-1)]; qz=q*o['L'][0].shape[1]/z.shape[1]; tam=62*esc if ln==0 else 95*esc
        zp=np.pad(z,((24,24),(24,24),(0,0))); s=np.zeros_like(zp); s[...,3]=cv2.GaussianBlur(zp[...,3],(0,0),max(tam*.05/qz,1.2))*.6
        out.append(dict(L=o['L'],s=[s],b=[cv2.GaussianBlur(zp,(0,0),max(tam*.045/qz,1.5))],x=cx+(o['x']-c)*esc,y=yb+(o['y']-BASE[ln])*esc,q=q,qb=qz,tam=tam))
    return out
G1=[grupo(0,0,4,1.9,540,215),grupo(0,4,10,4.0,540,395)]
G2=[grupo(0,10,16,4.0,540,300)]
G3=[grupo(1,0,3,1.95,520,552),grupo(1,3,8,1.95,540,704),grupo(1,8,11,1.95,545,856)]
CA=[o for o in LT if o['l']==2]; cxa=(CA[0]['x0']+CA[-1]['x1'])/2; G4=grupo(2,0,7,1.,cxa,BASE[2])
F1=grupo(0,0,16,1.,([o for o in LT if o['l']==0][0]['x0']+[o for o in LT if o['l']==0][-1]['x1'])/2,BASE[0]); L1_=[o for o in LT if o['l']==1]; F2=grupo(1,0,11,1.,(L1_[0]['x0']+L1_[-1]['x1'])/2,BASE[1])
T2,T3,T4,T5=4.6,9.3,13.6,17.6
pr=np.random.default_rng(21); NP=300; PT=np.column_stack([pr.random((NP,6))])
RAN=338; RX,RY=540,690
def fase(t): return .30+t*.075+.62*io((t-T4+.5)/3.2)
def quadro(t):
    # luz do horizonte: comeca apagada e abre do centro para as pontas quando atravessa o anel
    ab=io((t-T4+.25)/2.6); lar=mix(150,1000,ab)+40*math.sin(t*.7)*(1-ab); e=mix(.34+.10*io((t-T3)/2),1,ab)*np.clip((lar-np.abs(_xs-540))/mix(300,240,ab)+.0,0,1); e=np.clip(e*e*(3-2*e)*1.0 if ab<1 else e,0,1)
    e=np.maximum(e,ab*np.clip((mix(0,1300,ab)-np.abs(_xs-540))/300,0,1))[None,:,None].astype(np.float32); LUZ=ESCU+(BG-ESCU)*e
    z=1+.05*(1-io(t/ (T5+1))); 
    if z>1.0005: M=np.array([[z,0,(1-z)*540*RS],[0,z,(1-z)*871*RS]],np.float64); F=cv2.warpAffine(LUZ[:Y1+int(30*RS)],M,(W,Y1+int(30*RS)),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT); F=np.concatenate([F,LUZ[Y1+int(30*RS):]],0)
    else: F=LUZ.copy()
    S=mar(LUZ,t,fase(t)); mk=MARM[Y1:]; F[Y1:]=F[Y1:]*(1-mk)+S*mk; F*=mix(.80,1,io(t/1.2))
    p=io((t-T4)/1.6)*(1-.55*io((t-T4-.9)/1.5))*(1-io((t-T4-2.6)/2.4)); blit(F,RISCO,540,871,2.4+1.2*p,0,.25*e[0,W//2,0]+1.0*p,add=True); blit(F,HALO,540,850,1.6+p,0,.10+.35*p,add=True)
    # 1 diamante
    if t<T2+1.4:
        yb=985; s=640/(DB[1]-DB[0]); dcx,dcy=(DB[0]+DB[1])/2/2880,(DB[2]+DB[3])/2/2880; alt=(DB[3]-DB[2])*s; en=eo((t-.1)/2.0); sa=max(0.,(t-T2+.55)/1.25); sa=sa*sa*sa*0+io(sa); y=yb-alt/2-14+5*math.sin(t*1.3)+(1-en)*30+sa*(alt+60); A=io((t-.05)/1.1); rt=1.3*math.sin(t*.7)
        blit(F,HALO,540,y-40,2.2,0,.20*A*(1-sa),add=True)
        mostra(F,G1[0],t,.7,.09,T2-.35); mostra(F,G1[1],t,1.25,.10,T2-.3,sobe=60)
        reflexo(F,yb,lambda G: blit(G,DIAF,540,2*yb-y,s,-rt,A,dcx,1-dcy),.50,t,380); ondas(F,540,yb,.9,t,.16); ondas(F,540,yb,T2-.2,t,.30)
        blit(F,DIA,540,y,s,rt,A,dcx,dcy,c1=yb)
        for x_,y_,w_ in((-190,-128,0.),(60,-20,1.7),(228,-86,3.1)):   # brilhos discretos nas facetas
            br=max(0,math.sin(t*1.5+w_))**14*A*(1-sa)
            if br>.02 and y+y_<yb: blit(F,HALO,540+x_,y+y_,.16,0,1.6*br,add=True); blit(F,RISCO,540+x_,y+y_,.18,0,1.1*br,add=True)
    # 2 ampulheta
    if T2+.55<t<T3+1.8:
        yb=1130; S_=.94; hs=780/(1530-85); en=eo((t-T2-.6)/2.0); alt=780; y=yb-alt/2-6+(1-en)*(alt+30); pz=.12+.88*cl((t-T2-.4)/(T3-T2-.75)); im_=ampulheta(pz,t); dz=io((t-T3+.15)/1.7)
        if dz>0: k=np.clip((DISS+.35-dz*1.36)/.35,0,1)[...,None]; im_=im_*k.astype(np.float32)
        mostra(F,G2[0],t,T2+1.3,.11,T3-.35,sobe=150)
        ay=(85+1530)/2/1656; reflexo(F,yb,lambda G: blit(G,[np.ascontiguousarray(im_[::-1])],540,2*yb-y,hs,0,1,CXA/1240,1-ay),.42*(1-dz),t,300); ondas(F,540,yb,T2+.6,t,.30)
        blit(F,HALO,540,y,3.0,0,.10*en*(1-dz),add=True); blit(F,[im_],540,y,hs,0,1,CXA/1240,ay,c1=yb)
    # 3 anel: o po de ouro fecha o circulo
    sw=io((t-T3-.4)/2.3); ps=io((t-T4+.75)/2.1); 
    if t>T3-.3 and ps<1:
        esc=math.exp(mix(0,math.log(4.6),ps)); R_=RAN*esc*(1+.012*math.sin(t*.8)); cx,cy=540,mix(RY,800,ps)+4*math.sin(t*1.1); s=R_/AR_; A=1-io((ps-.62)/.38); yb=1075
        if sw<1: k=np.clip((sw*1.03-ANG)/.02,0,1)*np.clip(ANG/.045+max(0,(sw-.93)/.07),0,1); R=ANE[1]*k[...,None].astype(np.float32); m_=[R]; q_=s*2
        else: m_=ANE; q_=s
        ax,ay=AC[0]/2880,AC[1]/2880
        if ps<.5: reflexo(F,yb,lambda G: blit(G,[np.ascontiguousarray(m_[min(1,len(m_)-1)][::-1])],cx,2*yb-cy,s*2880/m_[min(1,len(m_)-1)].shape[1],0,A,ax,1-ay),.40*(1-ps*2),t,330)
        for G,t0,st in((G3[0],T3+1.15,.09),(G3[1],T3+1.5,.09),(G3[2],T3+2.0,.10)): mostra(F,G,t,t0,st,T4-.45,.55)
        blit(F,HALO,cx,cy,R_/110,0,.10*A*sw,add=True); blit(F,m_,cx,cy,q_,0,A,ax,ay)
        for i in range(NP):
            a_,b_1,c_,d1,e1,f1=PT[i]; ta=T3+.55+a_*1.9; u=(t-(ta-1.5-.5*b_1))/(1.5+.5*b_1)
            if t<T3-.25 or not 0<u<1.35: continue
            th=2*math.pi*a_; tx,ty=cx+math.sin(th)*R_*.955,cy-math.cos(th)*R_*.955; sx,sy=540+(c_-.5)*380,390+d1*700; k=io(u); x=mix(sx,tx,k)+math.sin(k*math.pi)*(e1-.5)*260; y=mix(sy,ty,k)-math.sin(k*math.pi)*90*f1; blit(F,PO,x,y,.28+.75*b_1**3,0,min(1,u*5)*(1-cl((u-1)/.35))*.95,add=True)
        if 0<sw<1: th=2*math.pi*sw; hx,hy=cx+math.sin(th)*R_*.955,cy-math.cos(th)*R_*.955; w=min(1,sw*8,(1-sw)*8); blit(F,HALO,hx,hy,.30,0,1.1*w,add=True); blit(F,RISCO,hx,hy,.30,0,.9*w,add=True)
    # 4 "acabar?" nasce atras do horizonte e depois vira a arte
    if t>T4:
        k=io((t-T5)/2.0); e4=2.62; sc=math.exp(mix(math.log(e4),0,k)); X0=mix(540,cxa,k); Y0=mix(866,BASE[2],k); D=[]
        for i,o in enumerate(G4):
            u=eo((t-T4-.55-i*.13)/1.7); al=io((t-T4-.55-i*.13)/.35); D.append((o,X0+(o['x']-cxa)*sc,Y0+(o['y']-BASE[2])*sc+(1-u)*235,al))
        corte=mix(871.5,1440,io((k-.0)/.12)) if k>0 else 871.5
        if k<1:
            def esp(G):
                for o,x,y,al in D: blit(G,[np.ascontiguousarray(o['L'][1][::-1])],x,2*873-y,o['q']*sc*o['L'][0].shape[1]/o['L'][1].shape[1],0,al)
            reflexo(F,873,esp,.46*(1-io(k/.45)),t,300)
        for o,x,y,al in D: blit(F,o['s'],x+1.5*sc,y+3*sc,o['qb']*sc,0,al*k,c1=corte)
        for o,x,y,al in D: blit(F,o['L'],x,y,o['q']*sc,0,al,c1=corte)
        mostra(F,F1,t,T5+1.0,.045,sobe=14); mostra(F,F2,t,T5+1.75,.06,sobe=14)
    # poeira
    for i in range(26):
        x=(rnd(i,11)*.5+.5+t*.006*rnd(i,12))%1; y=(rnd(i,13)*.5+.5-t*.010*(1+rnd(i,15)*.5))%1; blit(F,PO,x*1080,y*1180,.16+.26*abs(rnd(i,16)),0,.22+.2*math.sin(t*.9+i*2),add=True)
    k=io((t-T5-.6)/1.9); blit(F,MARCA,540,1284,mix(250,318,k)/2125,0,mix(.85*io((t-.2)/1),1,k))
    t9=T5+4.1
    if t9<t<t9+1.7:
        p=(t-t9)/1.7; y0,y1=int(1225*RS),int(1345*RS); Yy,Xx=np.mgrid[y0:y1,0:W].astype(np.float32)/RS; r=np.exp(-(((Xx-(510+240*p))+(Yy-1284)*.5)/20)**2)[...,None]; R=F[y0:y1]; R+=R*r*np.clip((R[...,2:3]-90)/90,0,1)*np.clip((R[...,1:2]-55)/50,0,1)*.5*math.sin(math.pi*p)
    return F
def frame(i): A=quadro(i/FPS)*io((i/FPS+.8)/1.1); return np.clip(A+GR[i%3][...,None],0,255).astype(np.uint8)
def lote(a):
    i0,i1,f=a; p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-c:v','libx264','-threads','1','-crf','15','-preset','fast','-pix_fmt','yuv420p','-vf','scale=out_color_matrix=bt709:out_range=tv','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',f],stdin=subprocess.PIPE)
    for i in range(i0,i1): p.stdin.write(frame(i).tobytes())
    p.stdin.close(); p.wait(); return f
if __name__=='__main__':
    if sys.argv[1]=='folha':
        ts=[float(x) for x in sys.argv[3].split(',')]; n=int(sys.argv[4])
        with Pool(4) as p: fs=p.map(frame,[int(t*FPS) for t in ts],chunksize=1)
        fs=[cv2.resize(f,(480,640),interpolation=cv2.INTER_AREA) for f in fs]
        for f,t in zip(fs,ts): cv2.putText(f,f'{t}',(8,24),0,.6,(80,255,80),2)
        while len(fs)%n: fs.append(fs[0]*0)
        cv2.imwrite(sys.argv[2],np.vstack([np.hstack(fs[i:i+n]) for i in range(0,len(fs),n)]))
    else:
        N=int(DUR*FPS); b=[(i,min(i+28,N),f'p{i:04d}.mp4') for i in range(0,N,28)]
        with Pool(4) as p: r=p.map(lote,b,chunksize=1)
        open('l.txt','w').write(''.join(f"file '{f}'\n" for f in r)); subprocess.run(['ffmpeg','-v','error','-y','-f','concat','-i','l.txt','-c','copy','../mudo.mp4'],check=True); print('pronto')
