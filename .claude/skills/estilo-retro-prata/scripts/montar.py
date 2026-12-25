# junta v1 + navegador (n) + compostos (c) sem perder nem repetir quadro; python3 montar.py checar | enc i | juntar
import sys,json,os,subprocess; sys.path.insert(0,'PROJETO_AQUI/scripts'); import compor as c
P=c.P; L=json.load(open(P+'rt/linha_f.json')); N=L['total']; B={b['id']:b for b in L['blocos']}
S=[None]*N
def poe(a,b,arq,ini):   # quadros a..b saem do arquivo arq, que comeca no quadro ini
    for f in range(a,b): S[f]=(arq,f-ini)
al=B['algo']; r0=al['ini']+al['cenas'][6]['de']; k1=B['vigilia']['ini']-4061; k2=B['atend']['ini']-5649
for a,b,k in[(0,4061,0),(B['vigilia']['ini'],r0,k1),(B['atend']['ini'],B['bairro']['ini'],k2)]:
    for f in range(a,b): q=(f-k)//200*200; S[f]=(f'p/p{q:05d}.mp4',f-k-q)
for t,a,b in c.trechos():
    if t=='C': poe(a,b,f'c/c{a:06d}.mp4',a)
for a,b in json.load(open(P+'render/plano.json'))['nav']+[(1888,2095),(41000,41061),(15391,15431),(34799,34837)]: poe(a,b,f'n/p{a:06d}.mp4',a)
# IntelliMen: 586 quadros novos entram antes do Algo a Mais; o resto da v4 so anda para a frente
X0,X1,XN=5696,5734,586; NV=[]
for a,b in((5696,5901),(5901,6111),(6111,6320)): NV+=[(f'i/p{a:06d}.mp4',f-a) for f in range(a,b)]
S=S[:X0]+NV+S[X1:]; N+=XN; assert len(S)==N==json.load(open(P+'rt/linha.json'))['total']; LIM=[0,3460]+[3460*i+XN for i in range(2,13)]
falta=[i for i in range(N) if S[i] is None]; assert not falta,(len(falta),falta[:3],falta[-3:])
G=[]
for f,(a,i) in enumerate(S):
    if G and G[-1][0]==a and G[-1][2]==i and f not in LIM: G[-1][2]=i+1
    else: G.append([a,i,i+1,f])
nq=12; CH=[[g for g in G if LIM[i]<=g[3]<LIM[i+1]] for i in range(nq)]
m=sys.argv[1]
if m=='checar':
    fs=sorted({g[0] for g in G}); ruim=[]
    for a in fs:
        if not os.path.exists(P+'render/'+a): ruim.append((a,'falta')); continue
        if a[0]!='p': 
            n=int(subprocess.run(['ffprobe','-v','error','-select_streams','v','-show_entries','stream=nb_frames','-of','csv=p=0',P+'render/'+a],capture_output=True,text=True).stdout.strip().strip(',') or 0)
            if n<max(g[2] for g in G if g[0]==a): ruim.append((a,n,max(g[2] for g in G if g[0]==a)))
    print('arquivos',len(fs),'trechos',len(G),'quadros',sum(g[2]-g[1] for g in G),N,'faltando',len(ruim),ruim[:8]); print('prontos:',[i for i in range(nq) if not any(g[0] in {r[0] for r in ruim} for g in CH[i])])
elif m=='enc':
    for i in map(int,sys.argv[2:]):
        g=CH[i]; n=sum(x[2]-x[1] for x in g); inp=[]; fl=''
        for j,x in enumerate(g): inp+=['-threads','1','-i',P+'render/'+x[0]]; fl+=f'[{j}:v]trim=start_frame={x[1]}:end_frame={x[2]},setpts=PTS-STARTPTS,settb=1/30,fps=30,format=yuvj420p[v{j}];'
        fl+=''.join(f'[v{j}]' for j in range(len(g)))+f'concat=n={len(g)}:v=1:a=0,scale=in_range=full:out_range=tv:in_color_matrix=bt601:out_color_matrix=bt709,format=yuv420p[o]'
        o=P+f'render/e/e{i:02d}.mp4'; os.makedirs(P+'render/e',exist_ok=True)
        subprocess.run(['ffmpeg','-nostdin','-y','-v','error',*inp,'-filter_complex',fl,'-map','[o]','-r','30','-threads','2','-c:v','libx264','-preset','fast','-crf','20','-maxrate','9M','-bufsize','18M','-color_range','tv','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',o+'.t.mp4'],check=True); os.rename(o+'.t.mp4',o)
        q=int(subprocess.run(['ffprobe','-v','error','-select_streams','v','-show_entries','stream=nb_frames','-of','csv=p=0',o],capture_output=True,text=True).stdout.strip().strip(',')); print(i,'ok' if q==n else 'ERRO',q,n,flush=True)
elif m=='juntar':
    open(P+'render/j.txt','w').write(''.join(f"file '{P}render/e/e{i:02d}.mp4'\n" for i in range(nq) if CH[i]))
    subprocess.run(['ffmpeg','-nostdin','-y','-v','error','-f','concat','-safe','0','-i',P+'render/j.txt','-i',P+'render/mix.wav','-map','0:v','-map','1:a','-c:v','copy','-c:a','aac','-b:a','256k','-movflags','+faststart',P+'render/RETRO_2026_FJU_BRASILANDIA_v5.mp4'],check=True)
