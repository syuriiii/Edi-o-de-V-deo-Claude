import os,json,subprocess,sys,importlib
from concurrent.futures import ThreadPoolExecutor
R='/home/user/Edi-o-de-V-deo-Claude/'; K=R+'editor-ia/assets/sons/cinema/'; SE=R+'.claude/skills/estilo-serenari/assets/sons/'
IG,WC,PA,RA,SW,VG,T1,T2=[K+x+'.mp3' for x in ('impacto_grave','whoosh_cinema','papel','rabisco','swell','vento_grave','tecla_1','tecla_2')]
I1,I2,I3,B1,B3,S1,S2=[SE+x+'.mp3' for x in ('impacto_1','impacto_2','impacto_3','brilho_1','brilho_3','sobe_1','sobe_2')]
import numpy as np
def pico(p,maxi=2.2):   # corta o silêncio/subida: devolve wav que começa ~.25 s antes do pico
    o=os.path.abspath('tmp/fx_'+p.split('/')[-1][:-4]+'.wav'); x=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',p,'-f','f32le','-ac','1','-ar','8000','-'],capture_output=True).stdout,'float32')
    e=np.convolve(abs(x),np.ones(200)/200,'same'); k=e.argmax()/8000; a=max(0,k-.25)
    subprocess.run(['ffmpeg','-v','error','-y','-ss',str(a),'-t',str(maxi),'-i',p,'-af',f'afade=t=in:d=0.03,afade=t=out:st={maxi-.7:.2f}:d=0.7','-ar','48000','-ac','2',o]); return o,k-a
fx={}
def S(l):
    r=[]
    for t,p,db in l:
        if p not in fx: fx[p]=pico(p)
        o,k=fx[p]; r.append([max(0,t-k),o,db])
    return r
V=[importlib.import_module(f'v{i}') for i in range(1,6)]; v1,v2,v3,v4,v5=V
def fim(F): return [(F,WC,-9),(F+.15,IG,-7),(F+.5,PA,-11),(F+.75,PA,-13),(F+.95,B1,-13)]
L=[[(.1,WC,-11),(.55,PA,-11),(v1.co+.08,IG,-6),(v1.co+.4,PA,-12),(2.48,WC,-8),(v1.ha,I2,-11),(v1.pr+.02,I3,-13),(v1.no+.1,RA,-14),(v1.ba-.1,PA,-11),(5.3,WC,-9),(v1.re_,PA,-10),(v1.mu+.1,RA,-9),(v1.am+.1,RA,-9)]+fim(v1.FIM),
 [(.1,S1,-12),(v2.le+.05,IG,-5),(v2.le+.2,I3,-9),(1.77,WC,-9),(v2.sa+.15,RA,-8),(v2.se+.2,PA,-12),(v2.di+.15,I2,-10),(v2.fj+.1,I1,-8),(v2.e27+.45,VG,-10),(v2.d9+.3,IG,-5),(v2.d9+.6,PA,-10),(v2.d9+.75,PA,-11)]+fim(v2.FIM+.1),
 [(.1,VG,-9),(.35,I2,-10),(v3.lo+.2,PA,-11),(v3.ou,WC,-10),(v3.ou+.2,IG,-6),(v3.mm-.15,WC,-9),(v3.mm+.2,PA,-11),(v3.lu+.4,S2,-13),(v3.br+.05,IG,-7),(v3.a27-.05,S1,-10),(v3.a27+.25,I3,-9),(v3.sf,PA,-11),(v3.vc,IG,-6)]+fim(v3.FIM+.05),
 [(.1,I3,-9),(1.0,T2,-13),(v4.sc+.1,WC,-12),(v4.sc+.72,I1,-7),(v4.sk+.1,PA,-10),(v4.sk+.37,I1,-7),(v4.ns+.05,WC,-9),(v4.ns+.2,PA,-12),(v4.fj+.2,IG,-6),(v4.e27-.1,S2,-11),(v4.cq+.18,IG,-5),(v4.cq+.5,B3,-13),(v4.an+.1,PA,-9)]+[(v4.e27+.08*i,T1,-19) for i in range(7)]+fim(v4.FIM+.05),
 [(.35,VG,-7),(.5,I2,-11),(v5.bm,PA,-9),(v5.an,WC,-6),(v5.q15+.15,I1,-10)]+[(v5.an+.35+.349*i,T2,-15) for i in range(4)]+[(v5.ol-.05,S1,-10),(v5.on,VG,-11),(v5.te+.1,IG,-5),(v5.sa+.15,I3,-10),(v5.ea+.2,WC,-10),(v5.ea+.3,I2,-9)]+fim(v5.FIM+.05)]
M=[('Heroic_Adventure',3),('Strength_of_the_Titans',1),('Epic_Blockbuster_2',1),('Inspiration',2.4),('New_Hero_in_Town',18)]
MX=R+'.claude/skills/estilo-vox/scripts/mixar.py'
def um(i):
    m,a=M[i]; d=V[i].DUR; subprocess.run(['ffmpeg','-v','error','-y','-ss',str(a),'-t',str(d),'-i',f'mus/{m}.mp3','-ar','48000','-ac','2',f'mus/m{i+1}.wav'])
    n=int(d*30)/30; json.dump(dict(dur=n,voz=f'voz/r{i+1}.wav',voz_ini=.12,musica=f'mus/m{i+1}.wav',musica_abaixo_db=7.5,sons=J[i]),open(f'mix{i+1}.json','w'))
    return i+1,m,subprocess.run([sys.executable,MX,f'mix{i+1}.json',f'mix{i+1}.wav'],capture_output=True,text=True)
J=[S(l) for l in L]
for r in ThreadPoolExecutor(3).map(um,range(5)): print(r[0],r[1],r[2].stdout,r[2].stderr[-300:])
