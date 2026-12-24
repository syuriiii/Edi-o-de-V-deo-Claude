# quadros.py <saida.jpg> [frac...]: um quadro por cena do roteiro (ou nas frações dadas), em folha
import re,subprocess,sys
from pathlib import Path
from PIL import Image,ImageDraw
R=Path.home()/'projetos/retro-fju/remotion';B=30*60/115
import json;L=json.load(open(R/'out/roteiro.json'));fr=[float(x) for x in sys.argv[2:]] or [.85]
q=[(c['id'],int((c['t']+c['d']*x)*B)) for c in L for x in fr]
subprocess.run(['node','render.mjs','stills',','.join(str(f) for _,f in q)],cwd=R,capture_output=True)
n=4;W=Image.new('RGB',(640*n,380*((len(q)+n-1)//n)));D=ImageDraw.Draw(W)
for i,(k,f) in enumerate(q):
    p=R/f'out/f{f:04d}.jpg'
    if p.exists():W.paste(Image.open(p).resize((640,360)),(i%n*640,i//n*380+20))
    D.text((i%n*640+6,i//n*380+3),f'{k} {f}',fill='yellow',font_size=15)
W.save(sys.argv[1],quality=86)
