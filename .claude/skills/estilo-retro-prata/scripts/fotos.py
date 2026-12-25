import json,os
from PIL import Image,ImageOps,ImageFilter
import pillow_heif; pillow_heif.register_heif_opener()
I=json.load(open('PROJETO_AQUI/idx.json')); O='PROJETO_AQUI/rt/public/f/'
FLIP='''1XIWTv 1oiFgR 1-HA2W 1UvPaJ 1U0bJn 1kU1Xv 1yEkl6 11PKqb 1EsMZs 1FBTsx 1U-EJB 1VZZet 1aDs5i 1lwqMz 1o96Qh 1z8Wot
1CBNto 1HuVrC 1TlYSB 1akitK 1lgP2G 1nvdxL 1TVVUc 1dBQdE 1inzrn 1qHfgF 1qRgQC 1r9OqT 1sGfvV 1ta4Gs 1ec65y 11eIFJ 1pTzBk
11Dsbl 1I1hHj 1MPNoJ 1h16bq 1h3KaZ 1mttLc 1qspXN 1wllG3 1xtzjn 1Oj3eS'''.split()
def go(k,p):
    a=ImageOps.exif_transpose(Image.open(p)).convert('RGB')
    if 'BATISMOS' in p: a=a.crop((612,56,1330,1022))
    if k=='1pNs9T': a=a.crop((0,0,1170,690))
    if k=='12X5RE': a=a.crop((44,220,676,1060))
    if k in FLIP: a=ImageOps.mirror(a)
    m=2300 if a.width>a.height else 1700
    s=min(1.6,m/max(a.size)); a=a.resize((round(a.width*s),round(a.height*s)),Image.LANCZOS)
    if s>1: a=a.filter(ImageFilter.UnsharpMask(1.6,60,2))
    a.save(O+k.replace('-','_')+'.jpg',quality=90); return a.size
if __name__=='__main__':
    T={}
    for k,p in I.items():
        if any(x in p for x in('LOGO','ARTES','RETRO','/ARTE/')): continue
        w,h=go(k,p); T[k.replace('-','_')]=dict(w=w,h=h,p=p.split('/drive/')[1].split('/')[0:3])
    json.dump(T,open('PROJETO_AQUI/rt/src_fotos.json','w'),ensure_ascii=False); print(len(T))
