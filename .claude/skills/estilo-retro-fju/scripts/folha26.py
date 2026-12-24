# folha26.py saida.jpg t_ini t_fim [frações]  -> quadros de cada cena, com nome e quadro
import json,subprocess,sys
from pathlib import Path
from PIL import Image,ImageDraw
R=Path.home()/'projetos/retro-fju/remotion';o,a,b=sys.argv[1],float(sys.argv[2])*30,float(sys.argv[3])*30;fr=[float(x) for x in sys.argv[4:]] or [.45,.9]
q=[(c[0],int(c[1]+(c[2]-c[1])*x)) for c in json.load(open(R/'out/cenas.json')) if a<=c[1]<b for x in fr]
r=subprocess.run(['node','render.mjs','stills',','.join(str(f) for _,f in q)],cwd=R,capture_output=True,text=True);print(r.stderr[-600:] if r.returncode else 'ok')
n=5;W=Image.new('RGB',(512*n,306*((len(q)+n-1)//n)));D=ImageDraw.Draw(W)
for i,(k,f) in enumerate(q):
    p=R/f'out/f{f:04d}.jpg'
    if p.exists():W.paste(Image.open(p).resize((508,286)),(i%n*512,i//n*306+18))
    D.text((i%n*512+6,i//n*306+2),f'{k} {f}',fill='yellow',font_size=14)
W.save(o,quality=88)
