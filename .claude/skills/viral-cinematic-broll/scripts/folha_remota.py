# uso: folha_remota.py URL start end n out.jpg  -> grabs n frames remotely, tiles 6 cols with timestamps
import sys,subprocess,os,tempfile
from PIL import Image,ImageDraw,ImageFont
url,a,b,n,out=sys.argv[1],float(sys.argv[2]),float(sys.argv[3]),int(sys.argv[4]),sys.argv[5]
td=tempfile.mkdtemp(); ims=[]
from concurrent.futures import ThreadPoolExecutor
def grab(k):
    t=a+(b-a)*k/max(1,n-1); p=f"{td}/{k}.jpg"
    subprocess.run(["ffmpeg","-v","error","-y","-ss",str(t),"-i",url,"-frames:v","1","-vf","scale=240:-2",p])
    return t,p
with ThreadPoolExecutor(8) as ex: res=list(ex.map(grab,range(n)))
FONTE=os.path.join(os.path.dirname(os.path.abspath(__file__)),"..","..","estilo-fenix","fontes","CreatoDisplay-Medium.otf")
f=ImageFont.truetype(FONTE,16) if os.path.exists(FONTE) else ImageFont.load_default()
W,H=240,180; cols=6; rows=(n+cols-1)//cols; S=Image.new("RGB",(W*cols,H*rows))
d=ImageDraw.Draw(S)
for k,(t,p) in enumerate(res):
    x,y=(k%cols)*W,(k//cols)*H
    if os.path.exists(p): S.paste(Image.open(p).resize((W,H)),(x,y))
    d.rectangle([x,y,x+70,y+18],fill="black"); d.text((x+3,y+1),f"{int(t//60)}:{t%60:04.1f}",font=f,fill="yellow")
S.save(out,quality=85)
