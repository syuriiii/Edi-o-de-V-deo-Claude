"""python3 cortar.py <pasta do projeto>  -> quadros 1080x1920 do video ja cortado (projeto.json: video, cortes, quadros)"""
import json,os,subprocess,sys
d=sys.argv[1];P=json.load(open(d+'/projeto.json'));c=P['cortes'];fps=P.get('fps',30);n=len(c)
f=f'fps={fps},split={n}'+''.join(f'[a{i}]' for i in range(n))+';'
f+=''.join(f'[a{i}]trim={a}:{b},setpts=PTS-STARTPTS[b{i}];' for i,(a,b) in enumerate(c))
f+=''.join(f'[b{i}]' for i in range(n))+f'concat=n={n}:v=1,scale=1080:1920:flags=lanczos,unsharp=5:5:0.45:3:3:0,eq=contrast=1.03:saturation=1.05'
q=os.path.join(d,P['quadros']);os.makedirs(q,exist_ok=True)
if os.listdir(q):sys.exit(f'{q} ja tem arquivos: use uma pasta nova em "quadros"')
subprocess.run(['ffmpeg','-v','error','-i',os.path.join(d,P['video']),'-vf',f,'-q:v','2',q+'/%04d.jpg'],check=True)
t=0
for a,b in c:print(f'video {a:.2f}-{b:.2f} -> final {t:.2f}-{t+b-a:.2f}  (final = video - {a-t:.2f})');t+=b-a
print(len(os.listdir(q)),'quadros')
