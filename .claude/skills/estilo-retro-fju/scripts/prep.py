import subprocess,numpy as np
from pathlib import Path
from PIL import Image,ImageOps,ImageFilter
from concurrent.futures import ThreadPoolExecutor
R=Path.home()/'projetos/retro-fju';D=R/'drive';P=R/'remotion/public'
(P/'tex').mkdir(exist_ok=True)
rng=np.random.default_rng(7)
B=np.array([[0,2],[3,1]])
for _ in range(2): B=np.block([[4*B,4*B+2],[4*B+3,4*B+1]])
B=(B+.5)/64
hexa=lambda h:np.array([int(h[i:i+2],16) for i in(1,3,5)])
# TV com tela vazada
a=np.array(Image.open(P/'obj/tv.png').convert('RGBA')).astype(np.int32)
g=(a[...,1]>a[...,0]*1.35+25)&(a[...,1]>a[...,2]*1.35+25)
m=Image.fromarray((g*255).astype('uint8')).filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.GaussianBlur(1.2))
ys,xs=np.mgrid[:a.shape[0],:a.shape[1]];jan=(xs>380)&(xs<1665)&(ys>430)&(ys<1430)
al=np.where(jan,a[...,3]*(255-np.array(m))//255,a[...,3])
sp=g&~jan;a[...,1]=np.where(g,(a[...,0]+a[...,2])//2,a[...,1]);a[...,3]=al
Image.fromarray(a.clip(0,255).astype('uint8')).resize((1752,1314),Image.LANCZOS).save(P/'obj/tv.png')
# texturas: grão de papel (3 variações), retícula, linhas de tubo, preenchimento das letras
for k in range(3):
    n=rng.normal(0,1,(540,960));f=np.array(Image.fromarray((rng.random((68,120))*255).astype('uint8')).resize((960,540),Image.BICUBIC))/255-.5
    v=(128+n*26+f*30).clip(0,255).astype('uint8');Image.fromarray(v).save(P/f'tex/grao{k}.png')
risc=np.zeros((1080,1920,4),'uint8')
for _ in range(260):
    x,y=rng.integers(0,1910),rng.integers(0,1070);r=rng.integers(1,4);risc[y:y+r,x:x+rng.integers(1,5)]=[255,240,217,150]
for _ in range(9):
    x=rng.integers(0,1920);y=rng.integers(0,700);h=rng.integers(120,380)
    for j in range(h):
        if rng.random()<.7: risc[y+j,min(1919,x+int(3*np.sin(j/40)))]=[255,240,217,90]
Image.fromarray(risc).save(P/'tex/riscos.png')
def reti(c1,c2,nome,w=900,h=300,s=9):
    y,x=np.mgrid[:h,:w].astype(float);X=(x+y)*.7071;Y=(x-y)*.7071
    d=np.hypot((X%s)-s/2,(Y%s)-s/2)/(s*.72);t=y/h
    mk=(d<(t*1.25-.1))[...,None];Image.fromarray(np.where(mk,hexa(c2),hexa(c1)).astype('uint8')).save(P/f'tex/{nome}.png')
reti('#FFD21F','#FF7A1A','ret_sol');reti('#FF7A1A','#F0298B','ret_fogo');reti('#8AF2F2','#22B4E6','ret_mar');reti('#D7F23C','#7CC61E','ret_help');reti('#FFF0D9','#FFC9A3','ret_creme')
# fotos (h = desvirar selfie espelhada)
F={'help1':('MEGA HELP/IMG-20260922-WA0021.jpg',0),'help2':('MEGA HELP/IMG-20261222-WA0199.jpg',0),'help3':('MEGA HELP/IMG-20260919-WA0017.jpg',0),'help4':('MEGA HELP/IMG-20261222-WA0161.jpg',0),
'dance1':('MEGA DANCE/IMG-20261222-WA0183.jpg',1),'dance2':('MEGA DANCE/IMG-20261222-WA0184.jpg',1),'dance3':('MEGA DANCE/IMG-20261222-WA0188.jpg',0),
'luau1':('LUAL/IMG-20261222-WA0142.jpg',0),'sunset1':('FJU SUNSET/IMG-20261024-WA0037.jpg',1),'sunset2':('FJU SUNSET/IMG-20261024-WA0021.jpg',1),
'olimp1':('OLIMPÍADAS/IMG-20261122-WA0011.jpg',1),'encontro1':('ENCONTRO JOVEM/IMG-20260201-WA0016.jpg',0),'encontro2':('ENCONTRO JOVEM/IMG-20260201-WA0032.jpg',0),'vigilia1':('VIGÍLIAS/IMG-20261222-WA0092.jpg',0),'bairro1':('PÉ NO BAIRRO/IMG-20261222-WA0163.jpg',0)}
for k,(f,h) in F.items():
    i=ImageOps.exif_transpose(Image.open(D/f)).convert('RGB');i=ImageOps.mirror(i) if h else i;i.thumbnail((1400,1100));i.save(P/f'ev/{k}.jpg',quality=90)
for k,f in {'luau':'luau1_0','dance':'megadance2_0','help':'megahelp4_1','sunset':'sunset1_0'}.items():
    Image.open(R/f'oficial/{f}.img').convert('RGB').save(P/f'arte/{k}.jpg',quality=93)
# vídeos: versão tela cheia com laterais em mosaico + versão limpa
V={'vbus2':('MEGA HELP/VID-20260922-WA0006.mp4',4,6),'vhelp':('MEGA HELP/VID-20261223-WA0006.mp4',9.5,6),'vbus':('MEGA HELP/VID-20260920-WA0056.mp4',2,6),'vdance':('MEGA DANCE/VID-20261222-WA0113.mp4',38,6),'vpalco':('MEGA HELP/VID_20260919_121020.mp4',1,6)}
def enc(kv):
    k,(f,s,d)=kv;b=['ffmpeg','-y','-v','error','-ss',str(s),'-t',str(d),'-i',str(D/f)];e=['-an','-r','30','-c:v','libx264','-crf','17','-preset','veryfast','-pix_fmt','yuv420p','-g','15','-threads','2']
    subprocess.run(b+['-filter_complex','[0]scale=48:27:force_original_aspect_ratio=increase:flags=area,crop=48:27,eq=saturation=1.5:brightness=-0.1,scale=1920:1080:flags=neighbor[b];[0]scale=-2:1080:flags=lanczos,unsharp=5:5:0.6[f];[b][f]overlay=(W-w)/2:0']+e+[str(P/f'ev/{k}_cheia.mp4')],check=True)
    subprocess.run(b+['-vf','scale=720:-2:flags=lanczos,unsharp=5:5:0.5']+e+[str(P/f'ev/{k}.mp4')],check=True)
with ThreadPoolExecutor(2) as ex:list(ex.map(enc,V.items()))
# música: fase da batida
x=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',str(R/'musica/space_city.ogg'),'-ac','1','-ar','22050','-f','f32le','-'],capture_output=True).stdout,np.float32)
S=np.abs(np.fft.rfft(x[:len(x)//256*256].reshape(-1,256),axis=1));lo=np.maximum(np.diff(S[:,1:4].sum(1)),0);fr=22050/256
for bpm in(114.5,115,115.5):
    q=60/bpm;c=[lo[np.round((o+np.arange(200)*q)*fr).astype(int).clip(0,len(lo)-1)].sum() for o in np.arange(0,q,.01)];print(bpm,round(float(np.argmax(c))*.01,2),round(float(max(c))))
