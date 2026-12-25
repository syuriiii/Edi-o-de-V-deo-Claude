import subprocess,numpy as np,glob,json,re
P='PROJETO_AQUI/'
V=(606,56,712,968); H_=(396,128,1128,826)
D=[('cinthya','19ZG9g',V,[(.9,9.75)]),('cristopher','1LJvmX',None,[(111.0,116.75)]),('bianca','17Getk',(606,56,712,806),[(.3,8.6)]),('mateus','1587o8',H_,[(177.0,182.25)]),
('samuel','1T2Dx3',H_,[(76.1,85.3)]),('elizabeth','1BuQu_',V,[(3.0,9.55)]),('renato','1n90JN',V,[(161.7,170.0)]),('felipe','1oFL6x',V,[(89.9,94.05)]),('thiago','19nU1W',H_,[(75.0,82.6)])]

CUT=dict(cinthya=[(1.0,9.53)],cristopher=[(111.02,116.6)],bianca=[(.64,8.68)],mateus=[(176.85,182.24)],samuel=[(74.76,79.17),(79.53,84.98)],elizabeth=[(2.91,9.33)],renato=[(161.62,165.62),(166.44,170.17)],felipe=[(89.92,93.92)],thiago=[(74.85,82.37)])
import sys
from concurrent.futures import ThreadPoolExecutor
def go(d):
    n,k,cr,_=d; p=glob.glob(P+'drive/**/'+k+'*',recursive=True)[0]; fv=[];fa=[]; C=CUT[n]; base=(f'crop={cr[2]}:{cr[3]}:{cr[0]}:{cr[1]}' if cr else 'crop=600:360:0:0,scale=1200:720:flags=lanczos,unsharp=5:5:0.6'); w,h=(cr[2],cr[3]) if cr else (1200,720)
    a0=max(0,C[0][0]-3); cmd=['ffmpeg','-v','error','-y','-ss',str(a0),'-t',str(C[-1][1]-a0+2),'-i',p]
    f=''
    for i,(a,b) in enumerate(C):
        e=b+(.4 if i==len(C)-1 else 0); z=f',crop=iw/1.1:ih/1.1:(iw-iw/1.1)/2:(ih-ih/1.1)*.3,scale={w}:{h}:flags=lanczos' if i%2 else ''
        f+=f'[0:v]trim={a-a0:.3f}:{e-a0:.3f},setpts=PTS-STARTPTS,fps=30,{base}{z},setsar=1[v{i}];[0:a]atrim={a-a0:.3f}:{b-a0:.3f},asetpts=PTS-STARTPTS,afade=t=in:d=0.012,afade=t=out:st={b-a-.03:.3f}:d=0.03[a{i}];'
    N=len(C); f+=''.join(f'[v{i}]' for i in range(N))+f'concat=n={N}:v=1:a=0,format=yuv420p[v];'+''.join(f'[a{i}]' for i in range(N))+f'concat=n={N}:v=0:a=1[a]'
    subprocess.run(cmd+['-filter_complex',f,'-map','[v]','-c:v','libx264','-crf','14','-preset','fast','-g','15',P+f'rt/public/v/{n}.mp4','-map','[a]','-ac','1','-ar','48000',P+f'dep_{n}.wav'],check=True)
    return n,dict(k=k,w=w,h=h,dur=round(sum(b-a for a,b in C),3),cut=C)
with ThreadPoolExecutor(3) as ex: R=dict(ex.map(go,D))
json.dump(R,open(P+'dep.json','w')); print({k:v['dur'] for k,v in R.items()})
