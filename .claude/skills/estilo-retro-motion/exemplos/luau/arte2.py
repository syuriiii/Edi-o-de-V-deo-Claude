import cv2, numpy as np, sys, calendar
from PIL import Image, ImageDraw, ImageFont, ImageFilter
R=np.random.default_rng(9)
# ---- logo com a moldura neon + icone
a=cv2.imread('gen/logo.png'); al=cv2.imread('cut/logo.png',-1)[...,3].astype('f4')
m=np.zeros(al.shape,'uint8')
cv2.polylines(m,[np.int32([(165,240),(95,262),(48,300),(34,345),(48,400),(100,520),(200,745),(290,920),(335,985),(400,1015),(480,1012),(900,985),(1290,955),(1555,935)])],False,255,30,cv2.LINE_AA)
cv2.line(m,(435,212),(655,178),255,26,cv2.LINE_AA)
for p,q in [((1587,335),(1570,380)),((1640,368),(1608,408)),((1640,432),(1682,427))]: cv2.line(m,p,q,255,30,cv2.LINE_AA)
m=cv2.GaussianBlur(m,(0,0),5).astype('f4')
A=np.maximum(al,m*1.15).clip(0,255).astype('uint8'); L=np.dstack([a,A]); cv2.imwrite('img/logo.png',cv2.resize(L,(1290,810),interpolation=cv2.INTER_AREA))
k=np.zeros(al.shape,'uint8'); cv2.fillPoly(k,[np.int32([(1365,372),(1420,372),(1620,452),(1648,480),(1650,520),(1600,680),(1570,710),(1530,718),(1465,690),(1372,755),(1345,740),(1335,665),(1268,628),(1250,590),(1262,540),(1318,405)])],255,cv2.LINE_AA)
k=cv2.GaussianBlur(k,(0,0),9); k=((k.astype('f4')-110)*8).clip(0,255).astype('uint8'); I=np.dstack([a,k])[360:770,1235:1665]; cv2.imwrite('img/curtida.png',cv2.resize(I,None,fx=2,fy=2,interpolation=cv2.INTER_CUBIC))
# ---- fundos de papel (1400x1900)
W,H=1400,1900; y,x=np.mgrid[:H,:W].astype('f4')
hexa=lambda h:np.float32([int(h[i:i+2],16) for i in (1,3,5)])
fib=cv2.GaussianBlur(R.normal(0,1,(H,W)).astype('f4'),(0,0),1.2); fib/=fib.std(); man=cv2.GaussianBlur(R.normal(0,1,(H//8+1,W//8+1)).astype('f4'),(0,0),9); man=cv2.resize(man/man.std(),(W,H))
def papel(c): return (c*(1+.022*fib+.028*man)[...,None]).clip(0,255)
def grad(ps):
    t=y/H; o=np.zeros((H,W,3),'f4')
    for c in range(3): o[...,c]=np.interp(t,[p[0] for p in ps],[hexa(p[1])[c] for p in ps])
    return o
def pontos(o,cor,forca,p=9,inv=False):  # reticula que cresce para a borda
    d=(np.cos((x+y)*np.pi/p/1.414)*np.cos((x-y)*np.pi/p/1.414)+1)/2; r=np.hypot(x-W/2,y-H*.45)/1000; r=(1-r if inv else r)*forca
    k=((r-(1-d))*5).clip(0,1)[...,None]*.55; return o*(1-k)+hexa(cor)*k
def raios(o,cor,n,cx=.5,cy=.46,f=.5):
    an=np.arctan2(y-H*cy,x-W*cx); k=(np.sin(an*n)*14).clip(-1,1)*.5+.5; fd=(np.hypot(x-W*cx,y-H*cy)/500).clip(0,1); k=(k*f*fd)[...,None]; return o*(1-k)+hexa(cor)*k
def sv(n,o): cv2.imwrite(f'img/{n}.jpg',papel(o)[...,::-1],[1,93])
sv('f_magenta',pontos(raios(grad([(0,'#C4008B'),(1,'#7900B8')]),'#F500AD',13,f=.75),'#3a0560',.75))
sv('f_sol',pontos(raios(grad([(0,'#7900B8'),(.35,'#E0007F'),(.62,'#FF5A2A'),(.85,'#FFB300'),(1,'#FFC400')]),'#FFD500',15,cy=.62,f=.28),'#5a0a80',.6))
sv('f_amarelo',pontos(raios(grad([(0,'#FFC400'),(1,'#FF8500')]),'#FFD935',14,f=.8),'#E0480A',.7))
g=grad([(0,'#4A0B86'),(1,'#19052F')]); q=((np.abs((x%88)-44)>42.6)|(np.abs((y%88)-44)>42.6)); g=np.where(q[...,None],g*.78+hexa('#C04BFF')*.22,g); sv('f_grade',pontos(g,'#0d0220',.7))
n=grad([(0,'#14042B'),(.6,'#4A0B7A'),(1,'#A3107F')])
st=np.zeros((H,W),'f4')
for _ in range(260): cv2.circle(st,(int(R.integers(W)),int(R.integers(H*.8))),int(R.choice([1,1,2,3])),float(R.uniform(.4,1)),-1,cv2.LINE_AA)
sv('f_noite',n+st[...,None]*hexa('#FFE9C0')*.8)
# ---- pecas desenhadas
F=lambda p,s,ax=None:(lambda f:(f.set_variation_by_axes(ax) if ax else None,f)[1])(ImageFont.truetype(p,s))
EXO=lambda s:F('fontes/exo.ttf',s,[850])
# folha de calendario janeiro/2027
C=Image.new('RGBA',(980,1010),(0,0,0,0)); d=ImageDraw.Draw(C); d.rounded_rectangle((0,0,979,1009),14,fill='#FBF3E4'); d.rounded_rectangle((0,0,979,220),14,fill='#E3007E'); d.rectangle((0,180,979,220),fill='#E3007E')
d.text((490,112),'JANEIRO 2027',font=EXO(112),fill='#FFF8F5',anchor='mm')
for i,s in enumerate('DSTQQSS'): d.text((85+i*135,280),s,font=EXO(56),fill='#7900B8',anchor='mm')
for r,w in enumerate(calendar.Calendar(6).monthdayscalendar(2027,1)):
    for i,v in enumerate(w):
        if v: d.text((85+i*135,385+r*108),str(v),font=EXO(66),fill='#E3007E' if v==9 else '#2b1240',anchor='mm')
        if v==9: print('9 de janeiro: coluna',i,'(6=sabado), linha',r, 'pos',85+i*135,385+r*108)
C.save('img/calendario.png')
# circulo a mao
def risco(sz,pts,cor,w):
    s=Image.new('RGBA',(sz[0]*2,sz[1]*2),(0,0,0,0)); dd=ImageDraw.Draw(s)
    for i,(px,py) in enumerate(pts): r=w*(1+.28*np.sin(i/23)); dd.ellipse((px*2-r,py*2-r,px*2+r,py*2+r),fill=cor)
    return s.resize(sz,Image.LANCZOS)
t=np.linspace(-.5,2*np.pi+.25,1400); risco((400,340),[(190+(142+5*u)*np.cos(u),170+(122+6*u)*np.sin(u+.12)*(.93+.012*u)) for u in t],'#FF084F',11).save('img/circulo.png')
L=[(60+330*u,60+330*u+14*np.sin(u*5)) for u in np.linspace(0,1,700)]+[(395-335*u,55+335*u+12*np.sin(u*4)) for u in np.linspace(0,1,700)]; risco((450,450),L,'#FF084F',22).save('img/xis.png')
# pino de mapa
P=Image.new('RGBA',(520,700),(0,0,0,0)); d=ImageDraw.Draw(P)
for g,c in ((0,'#F6EEE2'),(16,'#FF084F')):
    r=240-g; d.ellipse((260-r,250-r,260+r,250+r),fill=c); d.polygon([(260-r*.86,250+r*.51),(260+r*.86,250+r*.51),(260,690-g*2.2)],fill=c)
d.ellipse((160,150,360,350),fill='#FFF8F5'); P.save('img/pino.png')
# caminho tracejado
T=Image.new('RGBA',(1100,1500),(0,0,0,0)); d=ImageDraw.Draw(T); u=np.linspace(0,1,2600); X=550+360*np.sin(u*6.6+.4); Y=1480-1460*u; s=np.r_[0,np.cumsum(np.hypot(np.diff(X),np.diff(Y)))]
for i in range(len(u)):
    if s[i]%96<56: d.ellipse((X[i]-11,Y[i]-11,X[i]+11,Y[i]+11),fill='#FFD500')
T.save('img/rota.png')
# polaroid com lugar vazio
P=Image.new('RGBA',(760,900),(0,0,0,0)); d=ImageDraw.Draw(P); d.rounded_rectangle((0,0,759,899),8,fill='#FBF6EC'); ft=Image.open('img/entrada26.jpg').convert('L').convert('RGB'); ft=ft.crop((250,300,250+676,300+676)); ft=Image.blend(ft,Image.new('RGB',ft.size,'#4A0B86'),.45); P.paste(ft,(42,42))
M=Image.new('L',(1520,1800),0); e=ImageDraw.Draw(M); e.ellipse((560,330,960,810),fill=255); e.rounded_rectangle((360,860,1160,1760),330,fill=255); M=M.crop((84,84,1436,1436)).resize((676,676),Image.LANCZOS)
P.paste('#FBF6EC',(42,42),M); cm=np.array(M); cs,_=cv2.findContours((cm>128).astype('uint8'),cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE)
for c in cs:
    for i,p in enumerate(c[:,0]):
        if i%46<26 and 4<p[0]<672 and 4<p[1]<670: d.ellipse((42+p[0]-5,42+p[1]-5,42+p[0]+5,42+p[1]+5),fill='#F500AD')
d.text((380,808),'LUAU 2026',font=EXO(74),fill='#2b1240',anchor='mm'); P.save('img/polaroid.png')
# pincelada
B=np.zeros((230,1000),'f4')
for i in range(46):
    yy=22+i*4.1; x0=20+R.uniform(0,70)+abs(i-23)*1.2; x1=980-R.uniform(0,80)-abs(i-23); cv2.line(B,(int(x0),int(yy+6)),(int(x1),int(yy-6)),1.,8,cv2.LINE_AA)
for n,c in (('pinc_magenta','#F500AD'),('pinc_roxa','#5A0A98')): cv2.imwrite(f'img/{n}.png',np.dstack([np.full((230,1000,3),hexa(c)[::-1]),B.clip(0,1)*255]).astype('uint8'))
# marca d'agua: logo oficial FJU branca
f=Image.open('/home/user/Edi-o-de-V-deo-Claude/.claude/skills/estilo-retro-fju/motor/public/logo/fju.png').convert('RGBA'); f=f.crop(f.getbbox()); f.thumbnail((500,500)); f.save('img/fju.png'); print('fju',f.size,np.array(f)[np.array(f)[...,3]>200][:,:3].mean(0))
