# material da estrutura completa. h = desvirar selfie espelhada
import subprocess
from pathlib import Path
from PIL import Image,ImageOps
from concurrent.futures import ThreadPoolExecutor
R=Path.home()/'projetos/retro-fju';D=R/'drive';P=R/'remotion/public'
F={'luau2':('LUAL/IMG-20260110-WA0034.jpg',0),'luau3':('LUAL/IMG-20260110-WA0014.jpg',1),
'encontro3':('ENCONTRO JOVEM/IMG-20260118-WA0052.jpg',0),'encontro4':('ENCONTRO JOVEM/IMG-20260208-WA0032.jpg',0),'encontro5':('ENCONTRO JOVEM/IMG-20260201-WA0054.jpg',0),'encontro6':('ENCONTRO JOVEM/IMG-20260104-WA0137.jpg',0),
'algo1':('ALGO A MAIS/IMG-20260112-WA0063.jpg',0),'algo2':('ALGO A MAIS/IMG-20261222-WA0030.jpg',0),
'olimp2':('OLIMPÍADAS/IMG-20261222-WA0133.jpg',1),'olimp3':('OLIMPÍADAS/IMG-20261222-WA0091.jpg',0),'olimp4':('OLIMPÍADAS/IMG-20261222-WA0128.jpg',0),
'batismo1':('BATISMOS/IMG-20260910-WA0079.jpg',0),'batismo2':('BATISMOS/IMG-20261222-WA0202.jpg',0),
'sunset3':('FJU SUNSET/IMG-20261222-WA0121.jpg',1),'sunset4':('FJU SUNSET/IMG-20261024-WA0020.jpg',1),
'vigilia2':('VIGÍLIAS/IMG-20261222-WA0102.jpg',1),'vigilia3':('VIGÍLIAS/IMG-20261114-WA0023.jpg',1),'vigilia4':('VIGÍLIAS/IMG-20261222-WA0087.jpg',1),
'bairro2':('PÉ NO BAIRRO/IMG-20261222-WA0176.jpg',1),'bairro3':('PÉ NO BAIRRO/IMG-20261222-WA0164.jpg',0)}
for k,(f,h) in F.items():
    i=ImageOps.exif_transpose(Image.open(D/f)).convert('RGB');i=ImageOps.mirror(i) if h else i;i.thumbnail((1600,1200));i.save(P/f'ev/{k}.jpg',quality=90)
Image.open(R/'oficial/v2/i/esp2_0.img').convert('RGB').save(P/'arte/esporte.jpg',quality=94)
Image.open(R/'oficial/heranca_telao.png').convert('RGB').save(P/'arte/heranca.jpg',quality=94)
V={'vluau1':('LUAL/VID-20260110-WA0071.mp4',5,6,0),'vluau2':('LUAL/VID-20260110-WA0072.mp4',7,6,0),
'vmasc':('OLIMPÍADAS/VID-20261122-WA0014.mp4',8,6,0),'vol1':('OLIMPÍADAS/VID-20261122-WA0015.mp4',3,6,0),'vol2':('OLIMPÍADAS/VID-20261222-WA0107.mp4',13.5,3.5,0),'vol3':('OLIMPÍADAS/VID-20261222-WA0106.mp4',0,6,0),
'vdance2':('MEGA DANCE/VID-20261222-WA0114.mp4',20,6,0),'vdance3':('MEGA DANCE/VID-20261222-WA0112.mp4',1,6,0),
'vvig1':('VIGÍLIAS/VID-20261114-WA0073.mp4',2,6,1),'vvig2':('VIGÍLIAS/VID-20261114-WA0083.mp4',10.5,6,0),'vvig3':('VIGÍLIAS/VID-20261114-WA0078.mp4',2,6,0),
'vb1':('PÉ NO BAIRRO/VID-20261212-WA0085.mp4',0,6,0),'vb2':('PÉ NO BAIRRO/VID-20261212-WA0084.mp4',2.5,6,0),'vb3':('PÉ NO BAIRRO/VID-20261212-WA0087.mp4',5,6,0)}
def enc(kv):
    k,(f,s,d,h)=kv
    subprocess.run(['ffmpeg','-y','-v','error','-ss',str(s),'-t',str(d),'-i',str(D/f),'-an','-r','30','-vf',("hflip," if h else '')+("scale=-2:1080" if k=='vmasc' else "scale=720:-2")+":flags=lanczos,unsharp=5:5:0.5",'-c:v','libx264','-crf','17','-preset','veryfast','-pix_fmt','yuv420p','-g','15','-threads','2',str(P/f'ev/{k}.mp4')],check=True)
with ThreadPoolExecutor(3) as e:list(e.map(enc,V.items()))
