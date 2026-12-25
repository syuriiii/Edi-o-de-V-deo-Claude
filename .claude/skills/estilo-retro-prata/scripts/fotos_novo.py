# todas as fotos do cliente -> f/ (grande), m/ (mosaico), src_fotos.json. Chave = 6 letras (inicio do nome do arquivo do Drive ou hash).
# ajustes.json opcional: {"chave":{"espelha":1,"corta":[x0,y0,x1,y1]}}   (selfie com letra ao contrario = espelha)
import json,os,re,hashlib,glob
from PIL import Image,ImageOps,ImageFilter
try: import pillow_heif; pillow_heif.register_heif_opener()
except ImportError: pass
from concurrent.futures import ProcessPoolExecutor
P='PROJETO_AQUI/'; O=P+'rt/public/'; AJ=json.load(open(P+'ajustes.json')) if os.path.exists(P+'ajustes.json') else {}
def chave(p): b=os.path.basename(p); m=re.match(r'([A-Za-z0-9_-]{6})_',b); return (m.group(1) if m else 'x'+hashlib.md5(p.encode()).hexdigest()[:5]).replace('-','_')
def go(p):
    k=chave(p); j=AJ.get(k,{}); a=ImageOps.exif_transpose(Image.open(p)).convert('RGB')
    if 'corta' in j: a=a.crop(j['corta'])
    if j.get('espelha'): a=ImageOps.mirror(a)
    s=min(1.6,(2300 if a.width>a.height else 1700)/max(a.size)); a=a.resize((round(a.width*s),round(a.height*s)),Image.LANCZOS)
    if s>1: a=a.filter(ImageFilter.UnsharpMask(1.6,60,2))
    a.save(O+f'f/{k}.jpg',quality=90); w,h=a.size; a.thumbnail((1000,1000),Image.LANCZOS); a.save(O+f'm/{k}.jpg',quality=88); q=p.split('/drive/')[1].split('/'); return k,dict(w=w,h=h,p=(q+['',''])[:3])
if __name__=='__main__':
    for d in 'fmravs': os.makedirs(O+d,exist_ok=True)
    fs=sorted(f for f in glob.glob(P+'drive/**/*',recursive=True) if f.lower().endswith(('.jpg','.jpeg','.png','.heic','.webp')) and not re.search(r'(?<![A-Z])(ARTES?|LOGOS?)(?![A-Z])',f.split('/drive/')[1].upper()))
    with ProcessPoolExecutor(3) as e: T=dict(e.map(go,fs))
    json.dump(T,open(P+'rt/src_fotos.json','w'),ensure_ascii=False); print(len(fs),'fotos',len(T),'chaves'); assert len(T)==len(fs),'duas fotos com a mesma chave: renomeie uma'
