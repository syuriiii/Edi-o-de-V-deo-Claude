import subprocess,sys
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from PIL import Image,ImageOps,ImageDraw
R=Path.home()/'projetos/retro-fju'; D=R/'drive'
def quadros(p):
    if p.suffix.lower() in('.mp4','.mov'):
        d=float(subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',str(p)],capture_output=True,text=True).stdout or 0)
        out=[]
        for k in(.15,.5,.85):
            r=subprocess.run(['ffmpeg','-v','error','-ss',str(d*k),'-i',str(p),'-frames:v','1','-vf','scale=-2:300','-f','image2pipe','-c:v','png','-'],capture_output=True,timeout=40).stdout
            if r:
                import io; out.append(Image.open(io.BytesIO(r)).convert('RGB'))
        return p,out,f'{d:.0f}s'
    im=Image.open(p); im.draft('RGB',(800,800)); im=ImageOps.exif_transpose(im).convert('RGB'); s=im.size
    im.thumbnail((400,300)); return p,[im],f'{s[0]}x{s[1]}'
fs=sorted(p for q in ('VIGÍLIAS','PÉ NO BAIRRO') for p in (D/q).rglob('*') if p.suffix.lower() in('.mp4','.mov','.jpg','.jpeg','.png'))
with ThreadPoolExecutor(4) as ex: res=list(ex.map(quadros,fs))
g={}
for p,q,t in res: g.setdefault(str(p.parent.relative_to(D)).replace('/','__'),[]).append((p,q,t))
for n,l in g.items():
    W=1500;x=y=0;rows=[];
    im=Image.new('RGB',(W,330*len(l)),'black');dr=ImageDraw.Draw(im)
    for p,q,t in l:
        w=max(sum(i.width for i in q),190)+8
        if x+w>W:x=0;y+=325
        dr.text((x+2,y),f'{p.name} {t}',fill='yellow');k=x
        for i in q: im.paste(i,(k,y+14));k+=i.width
        x+=w
    im.crop((0,0,W,y+325)).save(R/'folhas'/f'{n}.jpg',quality=82);print(n,len(l),y+325)
