"""Recorta só FJU da logo oficial (branca, transparente), amplia 6x com borda limpa e cria a face retrô em blocos."""
import sys,numpy as np
from pathlib import Path
from PIL import Image,ImageFilter
P=Path.home()/'projetos/retro-fju/remotion/public/logo';P.mkdir(exist_ok=True)
a=Image.open(sys.argv[1]).convert('RGBA').getchannel('A').crop((0,0,519,182))
q=Image.new('L',(531,194));q.paste(a,(6,6));a=q.resize((531*6,194*6),Image.BICUBIC).filter(ImageFilter.GaussianBlur(3))
v=np.clip((np.array(a)/255-.5)*5+.5,0,1);b=Image.new('RGBA',a.size,(255,255,255,0));b.putalpha(Image.fromarray((v*255).astype('uint8')));b.save(P/'fju.png')
W,H=1062,388;m=np.array(b.getchannel('A').resize((W,H),Image.LANCZOS))/255.
y,x=np.mgrid[:H,:W];c=32;rng=np.random.default_rng(5)
cor=np.where((y<H*.36)[...,None],[255,255,250],np.where((y<H*.72)[...,None],[255,240,217],[255,205,190])).astype(float)
t=rng.random((H//c+2,W//c+2))[y//c,x//c];cor*=(.955+.06*t)[...,None]
e=5;cl=((x%c)<e)|((y%c)<e);es=((x%c)>=c-e)|((y%c)>=c-e);cor=np.where(cl[...,None],cor*.35+np.array([255,255,255])*.65,cor);cor=np.where(es[...,None],cor*.72+np.array([210,60,130])*.28,cor)
n=rng.random((H//4+1,W//4+1))[y//4,x//4];cor=np.where((n>.985)[...,None],[240,150,170],cor)
i=np.dstack([cor.clip(0,255),m*255]).astype('uint8');Image.fromarray(i).save(P/'face.png')
for nm,k in(('magenta',(240,41,139)),('vinho',(110,18,120)),('noite',(20,11,51))):
    z=np.zeros((H,W,4),'uint8');z[...,:3]=k;mm=Image.fromarray((m*255).astype('uint8'))
    if nm=='noite':mm=mm.filter(ImageFilter.MaxFilter(13))
    z[...,3]=np.array(mm);Image.fromarray(z).save(P/f'{nm}.png')
