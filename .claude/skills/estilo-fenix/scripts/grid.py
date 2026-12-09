import os as _os
SKILL = _os.path.dirname(_os.path.abspath(__file__))
PROJ = _os.environ.get('FENIX_PROJ', _os.path.expanduser('~/projetos/fenix'))
import sys,subprocess
f,out=sys.argv[1],sys.argv[2]; ts=[float(x) for x in sys.argv[3:]]
args=[];fl=[]
for i,t in enumerate(ts): args+=['-ss',str(t),'-i',f]; fl.append(f"[{i}:v]scale=270:480,drawtext=fontfile=/root/.fonts/ClashDisplay-Medium.otf:text='{t:.1f}':x=6:y=6:fontsize=22:fontcolor=red[v{i}]")
n=len(ts); cols=8; rows=(n+cols-1)//cols
fc=';'.join(fl)+';'+''.join(f'[v{i}]' for i in range(n))+f"xstack=inputs={n}:layout="+'|'.join(f'{(i%cols)*270}_{(i//cols)*480}' for i in range(n))
subprocess.run(['ffmpeg','-v','error','-y',*args,'-filter_complex',fc,'-frames:v','1',out],check=True)
