import json,os
os.chdir('PROJETO_AQUI')
from PIL import Image,ImageDraw
T=json.load(open('rt/src_fotos.json')); g={}
for k,v in T.items(): g.setdefault('/'.join(v['p'][:2]) ,[]).append(k)
for k,v in g.items(): print(k,len(v),' '.join(f"{x}{'v' if T[x]['h']>T[x]['w'] else ''}{T[x]['w']}" for x in v))
L=[(k,x) for k,v in g.items() for x in v]
n=36
for s in range(0,len(L),n):
    o=Image.new('RGB',(9*213,4*178));d=ImageDraw.Draw(o)
    for i,(k,x) in enumerate(L[s:s+n]):
        a=Image.open('rt/public/f/'+x+'.jpg');a.thumbnail((211,164));X,Y=i%9*213,i//9*178;o.paste(a,(X,Y));d.text((X+2,Y+165),x+' '+k[-14:],fill='yellow')
    o.save(f'/tmp/s{s//n}.jpg',quality=88)
