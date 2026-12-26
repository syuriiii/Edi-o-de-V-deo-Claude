import glob,numpy as np,cv2,json
from PIL import Image,ImageFilter,ImageOps
P='PROJETO_AQUI/'; O=P+'rt/public/a/'; A='/home/user/Edi-o-de-V-deo-Claude/.claude/skills/estilo-retro-fju/motor/public/'
g=lambda k:glob.glob(P+'drive/**/'+k+'*',recursive=True)[0]
sz={}
for n in 'luau dance help sunset esporte esporte2 heranca encontro_t encontro2 batismo bairro'.split():
    a=Image.open(A+f'arte/{n}.jpg').convert('RGB')
    if n.startswith('esporte'): w_,h_=a.size; a=a.crop((int(w_*.06),int(h_*.5-w_*.88*.2812),int(w_*.94),int(h_*.5+w_*.88*.2812)))
    s=min(2,max(1,1920/a.width)) ; 
    if s>1: a=a.resize((round(a.width*s),round(a.height*s)),Image.LANCZOS).filter(ImageFilter.UnsharpMask(2,70,2))
    a.save(O+n+'.jpg',quality=93); sz[n]=a.size
    b=ImageOps.fit(a,(480,270)).filter(ImageFilter.GaussianBlur(14)).resize((1920,1080),Image.BICUBIC); b=np.asarray(b).astype("f4")*.62
    yy,xx=np.mgrid[0:1080,0:1920]; v=1-.55*np.clip((((xx-960)/1150)**2+((yy-540)/700)**2),0,1); b=b*v[...,None]+np.random.default_rng(1).normal(0,3,(1080,1920,1))
    Image.fromarray(np.clip(b,0,255).astype('u1')).save(O+n+'_bg.jpg',quality=88)
def logo(k,n,m=1600):
    a=Image.open(g(k)).convert('RGBA'); a=a.crop(a.getchannel('A').point(lambda v:255 if v>20 else 0).getbbox()); a.thumbnail((m,m),Image.LANCZOS); a.save(O+n+'.png'); sz[n]=a.size
logo('1cqShb','ide'); logo('1X3aqw','jubileu'); logo('1fK3ow','pej'); logo('1niO_d','universal'); logo('1ReN3A','coracao')
a=Image.open(A+'logo/fju.png').convert('RGBA'); a=a.crop(a.getbbox()); a.thumbnail((1400,900)); a.save(O+'fju.png'); sz['fju']=a.size
a=Image.open(A+'logo/encontro_branco.png').convert('RGBA'); a=a.crop(a.getbbox()); a.thumbnail((1400,900)); a.save(O+'encontro.png'); sz['encontro']=a.size
a=Image.open(g('1qwoXE')).convert('RGB').crop((250,380,830,900)); a.save(O+'anos50.jpg',quality=95); sz['anos50']=a.size
a=Image.open(glob.glob(P+'drive/*RETRO/*_IMG_5425.PNG')[0]).convert('RGB').resize((1920,1080),Image.LANCZOS); a.save(O+'retro.jpg',quality=94)
# fundos escovados do kit, por cor
W,H=2100,1180; rng=np.random.default_rng(7); yy,xx=np.mgrid[0:H,0:W].astype('f4')
n1=cv2.GaussianBlur(rng.normal(0,1,(H*2,W*2)).astype('f4'),(0,0),sigmaX=160,sigmaY=.9); n2=cv2.GaussianBlur(rng.normal(0,1,(H*2,W*2)).astype('f4'),(0,0),sigmaX=60,sigmaY=2.6)
br=n1/n1.std()+.8*n2/n2.std(); M=cv2.getRotationMatrix2D((W,H),9,1); br=cv2.warpAffine(br,M,(W*2,H*2),borderMode=cv2.BORDER_REFLECT)[H//2:H//2+H,W//2:W//2+W]
gr=cv2.GaussianBlur(rng.normal(0,1,(H,W)).astype('f4'),(0,0),.7); gr/=gr.std()
C=dict(azul=(24,72,190),luau=(12,120,170),dance=(120,30,170),help=(20,110,70),sunset=(190,84,20),olimp=(170,22,34),vigilia=(80,36,110),encontro=(170,74,10),algo=(24,60,170),atend=(180,120,10),batismo=(40,120,200),bairro=(20,90,210),ouro=(150,104,34),intelli=(70,92,120),god=(168,58,98))
for k,c in C.items():
    c=np.array(c,'f4'); base=np.array([4,9,30],'f4')*(1 if k in('azul','algo','batismo','bairro') else .7)
    l=np.exp(-(((xx-W*.72)/(W*.5))**2+((yy-H*.9)/(H*.6))**2))*.62+np.exp(-(((xx-W*.12)/(W*.35))**2+((yy-H*.1)/(H*.5))**2))*.3+.05
    im=base+c*l[...,None]; im=im*(1+.2*br[...,None]*(.4+l[...,None]))+gr[...,None]*2.2
    im=np.clip(im,0,255).astype('u1').copy(); ov=im.astype('f4')
    for cx,cy,r in((.12,1.02,300),(.12,1.02,395),(.03,.93,150),(.94,.98,260),(.94,.98,190)):
        m=np.zeros((H,W),'u1'); cv2.circle(m,(int(cx*W),int(cy*H)),r,255,2,cv2.LINE_AA); m=cv2.GaussianBlur(m,(0,0),.8).astype('f4')/255; ov+=m[...,None]*(c*.8+60)
    Image.fromarray(np.clip(ov,0,255).astype('u1')).save(O+f'fundo_{k}.jpg',quality=90)
# tira de filme: 1 modulo (perfuracao) repetivel, 74px alt
h=74; w=86*12; t=np.zeros((h,w,4),'f4'); t[...,:3]=(5,10,30); t[...,3]=250; t[...,:3]+=rng.normal(0,3,(h,w,1))
from PIL import ImageDraw
S=4; m=Image.new('L',(w*S,h*S),0); d=ImageDraw.Draw(m)
for i in range(12): d.rounded_rectangle([(i*86+22)*S,16*S,(i*86+64)*S,58*S],9*S,fill=255)
m=np.asarray(m.resize((w,h),Image.LANCZOS)).astype('f4')[...,None]/255; tex=226+cv2.GaussianBlur(rng.normal(0,1,(h,w)).astype('f4'),(0,0),1)[...,None]*30
col=np.concatenate([tex*np.array([.93,.96,1.0]),np.full((h,w,1),255.)],2); t=t*(1-m)+col*m
Image.fromarray(np.clip(t,0,255).astype('u1'),'RGBA').save(O+'tira.png')
# textura granulada p/ letras prata
q=rng.normal(0,1,(420,900)).astype('f4'); q=cv2.GaussianBlur(q,(0,0),.9); q/=q.std(); al=np.clip(np.abs(q)*26,0,90); co=np.where(q>0,255,40)
Image.fromarray(np.dstack([co,co,np.clip(co+30,0,255),al]).astype('u1'),'RGBA').save(O+'grao.png')
json.dump(sz,open(P+'rt/artes.json','w')); print(sz)
