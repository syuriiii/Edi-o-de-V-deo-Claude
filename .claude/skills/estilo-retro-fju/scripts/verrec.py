# verrec.py saida.jpg bloco ini fim passo : recorte sobre roxo, em folha
import sys
from PIL import Image,ImageDraw
o,b,a,z,p=sys.argv[1],sys.argv[2],*map(int,sys.argv[3:6]);L=list(range(a,z,p));c=7;W=Image.new('RGB',(c*360,((len(L)+c-1)//c)*203),(58,29,138))
for i,q in enumerate(L):
    im=Image.open(f'public/fala/{b}/{q:04d}.webp').convert('RGBA').resize((360,203));W.paste(im,((i%c)*360,i//c*203),im);ImageDraw.Draw(W).text(((i%c)*360+5,i//c*203+5),str(q),fill='white')
W.save(o,quality=85)
