# testemunhos INTEIROS: corta so o silencio das pontas, recorta a janela no tamanho exato (sem escala no navegador)
import subprocess,glob,json,sys
from concurrent.futures import ThreadPoolExecutor
P='PROJETO_AQUI/'
V=(606,56,712,968); H_=(396,128,1128,826)
D=dict(cinthya=('19ZG9g',V,1.0,59.3),cristopher=('1LJvmX',None,0,156.3),bianca=('17Getk',(606,56,712,806),.35,48.66),mateus=('1587o8',H_,1.75,196.4),samuel=('1T2Dx3',H_,0,112.6),
 elizabeth=('1BuQu_',V,0,77.75),renato=('1n90JN',V,.2,210.75),felipe=('1oFL6x',V,0,100.25),thiago=('19nU1W',H_,.75,82.05))
AV=4  # quadros de adiantamento: a janela entra 4 quadros antes da voz (boca e voz juntas)
def tam(w,h):
    if h>w: H=750; W=H*w/h; cx=1395
    else: H=min(710,980*h/w); W=H*w/h; cx=1380
    W,H=round(W/2)*2,round(H/2)*2; return W,H,cx-W//2,104
def go(n):
    k,cr,a,b=D[n]; p=glob.glob(P+'drive/**/'+k+'*',recursive=True)[0]; w,h=(cr[2],cr[3]) if cr else (1200,720); W,H,L,T=tam(w,h)
    base=f'crop={cr[2]}:{cr[3]}:{cr[0]}:{cr[1]}' if cr else 'crop=600:360:0:0'
    z=1.045; W2,H2=round(W*z/2)*2,round(H*z/2)*2
    a0=max(0,a-AV/30); falta=AV-round((a-a0)*30); d=b-a
    vf=f"trim=start={a0:.4f}:end={b+.4:.4f},setpts=PTS-STARTPTS,fps=30,{base},scale={W2}:{H2}:flags=lanczos,crop={W}:{H}:{(W2-W)//2}:0{',unsharp=5:5:0.5' if not cr else ''},setsar=1,tpad=start={falta}:start_mode=clone:stop=30:stop_mode=clone,trim=end_frame={AV+round(d*30)+14},format=yuv420p"
    if '-a' not in sys.argv: subprocess.run(['ffmpeg','-v','error','-y','-i',p,'-an','-vf',vf,'-c:v','libx264','-crf','12','-preset','fast','-g','15','-threads','2','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-color_range','tv',P+f'rt/public/v/{n}.mp4'],check=True)
    subprocess.run(['ffmpeg','-v','error','-y','-i',P+f'dcompl/{n}.wav','-af',f'atrim={a:.4f}:{b:.4f},asetpts=PTS-STARTPTS','-ac','1','-ar','48000',P+f'dep_{n}.wav'],check=True)
    return n,dict(k=k,W=W,H=H,L=L,T=T,dur=round(d,3),a=a,b=b)
if __name__=='__main__':
    with ThreadPoolExecutor(2) as ex: R=dict(ex.map(go,D))
    json.dump(R,open(P+'dep.json','w')); print({k:(v['dur'],v['W'],v['H']) for k,v in R.items()})
