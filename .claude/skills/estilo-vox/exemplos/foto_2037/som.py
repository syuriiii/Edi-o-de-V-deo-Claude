import os,sys,json,subprocess,numpy as np
R='/home/user/Edi-o-de-V-deo-Claude/'; K=R+'editor-ia/assets/sons/cinema/'; SE=R+'.claude/skills/estilo-serenari/assets/sons/'; X=os.path.abspath('sfx')+'/'
IG,WC,PA,RA,SW,VG,T1,T2=[K+x+'.mp3' for x in ('impacto_grave','whoosh_cinema','papel','rabisco','swell','vento_grave','tecla_1','tecla_2')]
I1,I2,I3,B1,B3,S1,S2=[SE+x+'.mp3' for x in ('impacto_1','impacto_2','impacto_3','brilho_1','brilho_3','sobe_1','sobe_2')]
GA,CA,RI,FO=[X+x+'.mp3' for x in ('gaveta','camera','risada','folhas')]
def le(p,sr=48000): return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',p,'-f','f32le','-ac','2','-ar',str(sr),'-'],capture_output=True,check=True).stdout,'f4').reshape(-1,2).copy()
def grava(x,o): subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ac','2','-ar','48000','-i','-','-c:a','pcm_s16le',o],input=x.astype('f4').tobytes(),check=True)
def pico(p,maxi=2.2):
    o=os.path.abspath('tmp/fx_'+p.split('/')[-1][:-4]+'.wav'); x=le(p); e=np.convolve(abs(x).mean(1)[::8],np.ones(150)/150,'same'); k=e.argmax()/6000
    a=max(0,k-.25); maxi=min(maxi,len(x)/48000-a); y=x[int(a*48000):int((a+maxi)*48000)]; n=len(y); f=min(int(.7*48000),n//2); y[-f:]*=np.linspace(1,0,f)[:,None]; y[:1400]*=np.linspace(0,1,1400)[:,None]; grava(y,o); return o,k-a
fx={}
def S(l):
    r=[]
    for t,p,db in l:
        if p in (GA,CA,RI,FO): r.append([max(0,t),p,db]); continue
        if p not in fx: fx[p]=pico(p)
        o,k=fx[p]; r.append([max(0,t-k),o,db])
    return r
L=[(.02,FO,-7),(1.46,IG,-6),(1.75,RA,-13),(2.2,RA,-14),(3.62,WC,-10),(3.85,GA,-6),(4.75,PA,-9),(5.0,PA,-11),(5.2,PA,-12),(6.3,PA,-14),(7.75,SW,-12),(8.9,B1,-14),(8.4,RA,-16),(10.6,PA,-9),(10.95,I2,-16),(11.75,PA,-9),(11.75,RI,-12),(13.2,RA,-10),(13.7,PA,-12),
 (15.45,WC,-10),(15.7,PA,-11),(16.0,PA,-13),(17.65,RA,-11),(17.95,RA,-13),(18.95,VG,-7),(19.7,PA,-13),(20.2,PA,-19),(21.3,PA,-15),(20.0,RA,-21),(22.0,WC,-8),(22.3,FO,-11),(23.15,I3,-12),(23.4,PA,-13),(23.15,T1,-13),(23.55,T1,-13),(25.2,I1,-8),(26.75,WC,-9),
 (28.5,VG,-7)]+[(28.7+.075*i,(T1,T2)[i%2],-15) for i in range(9) if i!=5]+[(29.46+.075*i,(T1,T2)[i%2],-13) for i in range(7)]+[(30.02,IG,-6),(31.95,PA,-12),(32.3,B1,-13),(32.35,RA,-18),(33.75,S1,-17),(34.17,CA,-3),
 (35.55,IG,-6),(35.4,WC,-12),(38.1,RA,-11),(39.1,WC,-10),(39.35,I2,-10),(39.95,PA,-10),(41.2,WC,-7),(41.5,IG,-5),(41.8,B3,-13),(45.15,RA,-13),(45.75,I1,-6),(46.15,PA,-11),(46.35,PA,-12)]
DUR=48.6; INI=float(sys.argv[1])
m=le('mus/discover_587.mp3')[int(INI*48000):]; m=m[:int(DUR*48000)]
# nível: levanta os trechos suaves (música nunca baixa) e abre espaço no vazio de "ainda não existe"
h=4800; e=10*np.log10((m[:len(m)//h*h].reshape(-1,h,2)**2).mean((1,2))+1e-9); tt=(np.arange(len(e))+.5)*.1; e=np.convolve(np.pad(e,15,'edge'),np.ones(31)/31,'valid'); ref=np.percentile(e,85); g=np.clip((ref-e)*.72,0,14)
g+=np.interp(tt,[0,28.4,29.2,31.2,32.6,33.6,34.3],[0,0,-9,-9,-3,0,0]); m*=10**(np.interp(np.arange(len(m))/48000,tt,g)/20)[:,None]
grava(m,'tmp/musica.wav'); print(' '.join(f'{v:.0f}' for v in (e+g)[::10]))
json.dump(dict(dur=DUR,voz='voz/n48.wav',voz_ini=0,musica='tmp/musica.wav',musica_abaixo_db=7,sons=S(L)),open('mix.json','w'))
v=le('voz/n.wav'); grava(v[:int(DUR*48000)],'voz/n48.wav')
print(subprocess.run([sys.executable,R+'.claude/skills/estilo-vox/scripts/mixar.py','mix.json','mix.wav'],capture_output=True,text=True))
