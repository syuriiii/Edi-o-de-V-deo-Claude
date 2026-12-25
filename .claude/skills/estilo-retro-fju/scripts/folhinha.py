# folhinha.py saida.jpg f1 f2 ... : junta out/fNNNN.jpg em folha de 4 colunas
import sys
from PIL import Image,ImageDraw
L=[int(x) for x in sys.argv[2:]];n=(len(L)+3)//4;W=Image.new('RGB',(4*640,n*360))
for i,q in enumerate(L):
    im=Image.open(f'out/f{q:04d}.jpg').resize((640,360));ImageDraw.Draw(im).text((8,340),str(q),fill='white');W.paste(im,((i%4)*640,i//4*360))
W.save(sys.argv[1],quality=88)
