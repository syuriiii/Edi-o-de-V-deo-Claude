# monta os trechos calmos dos testemunhos sem navegador: placa do mapa (ciclo de 300 q.) + video da pessoa + legenda
import json,sys,subprocess,numpy as np,cv2,os
P='PROJETO_AQUI/'; W,H=1920,1080
B=[b for b in json.load(open(P+'rt/linha.json'))['blocos'] if b['id']=='ide'][0]; C=[c for c in B['cenas'] if c['tipo']=='Ide'][0]; F0=B['ini']+C['de']; IT=C['itens']; TAG=195
def trechos():  # (tipo, ini, fim) em quadros absolutos; R=navegador, C=composto
    r=[]; ult=F0
    for i,x in enumerate(IT):
        a=x['de']; q=[(a-10-0,a+TAG+16)]+[(a+d['de']-2,a+d['ate']+4) for d in x['dest']]+[(a+x['dur']-6,a+x['dur']+10)]
        for s,e in q:
            s,e=s+F0,e+F0
            if r and s-r[-1][1]<20: r[-1][1]=max(e,r[-1][1])
            else: r.append([s,e])
    r[0][0]=B['ini']+C['de']; r[-1][1]=B['fim']; o=[]
    for i,(s,e) in enumerate(r):
        o.append(('R',s,e)); 
        if i+1<len(r): o.append(('C',e,r[i+1][0]))
    return o
def masc(w,h,r=52,k=8):
    m=np.zeros((h*k,w*k),'u1'); r*=k; cv2.rectangle(m,(r,0),(w*k-r-1,h*k-1),255,-1); cv2.rectangle(m,(0,r),(w*k-1,h*k-r-1),255,-1)
    for x,y in((r,r),(w*k-r-1,r),(r,h*k-r-1),(w*k-r-1,h*k-r-1)): cv2.circle(m,(x,y),r,255,-1)
    return cv2.resize(m,(w,h),interpolation=cv2.INTER_AREA).astype('f4')/255
def le(cmd,w,h): return subprocess.Popen(['ffmpeg','-v','error',*cmd,'-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE,bufsize=w*h*3)
def pessoa(n):
    i=[x['n'] for x in IT].index(n); x=IT[i]; w,h,L,T=x['W'],x['H'],x['L'],x['T']; todos=[t for t in trechos() if t[0]=='C' and F0+x['de']<=t[1]<F0+x['de']+x['dur']]
    fa=[t for t in todos if not os.path.exists(P+f'render/c/c{t[1]:06d}.mp4')]
    if not fa: return
    p=le(['-i',P+f'render/placa/{n}.mp4'],W,H); pl=np.frombuffer(p.stdout.read(),'u1').reshape(-1,H,W,3); assert len(pl)==300,len(pl)
    m=masc(w,h)[...,None]; k=[sum(len(y['leg']) for y in IT[:i])+j for j in range(len(x['leg']))]; lg=[]
    for j,l in zip(k,x['leg']):
        a=cv2.imread(P+f'render/leg/{j:04d}.png',-1); ys,xs=np.where(a[...,3]>0); bx=(xs.min(),ys.min(),xs.max()+1,ys.max()+1); q=a[bx[1]:bx[3],bx[0]:bx[2]].astype('f4'); lg.append((l['de'],l['ate'],bx,q[...,2::-1],q[...,3:]/255))
    for _,s,e in fa:
        o=P+f'render/c/c{s:06d}.mp4'; v0=s-F0-x['de']+4; v=le(['-ss',f'{max(0,v0-.5)/30:.5f}','-i',P+f'rt/public/v/{n}.mp4','-frames:v',str(e-s)],w,h)
        z=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','30','-i','-','-vf','scale=out_range=full:out_color_matrix=bt601,format=yuvj420p','-c:v','libx264','-preset','veryfast','-crf','15','-threads','2',o+'.t.mp4'],stdin=subprocess.PIPE)
        for f in range(s,e):
            b=v.stdout.read(w*h*3); g=np.frombuffer(b,'u1').reshape(h,w,3) if len(b)==w*h*3 else g
            fr=pl[(f-F0)%300].copy(); R=fr[T:T+h,L:L+w]; R[52:-52]=g[52:-52]
            for y in(slice(0,52),slice(h-52,h)): R[y]=(R[y]*(1-m[y])+g[y]*m[y]+.5).astype('u1')
            t=f-F0-x['de']
            for a,c,(x0,y0,x1,y1),q,al in lg:
                if a<=t<c: A=al*min(1,(t-a)/3); D=fr[y0:y1,x0:x1]; D[:]=(D*(1-A)+q*A+.5).astype('u1')
            z.stdin.write(fr.tobytes())
        z.stdin.close(); assert z.wait()==0; v.stdout.close(); v.wait(); os.rename(o+'.t.mp4',o)
    print(n,'ok',sum(t[2]-t[1] for t in fa),flush=True)
if __name__=='__main__':
    t=trechos()
    if sys.argv[1]=='lista': print(len(t),'navegador',sum(b-a for k,a,b in t if k=='R'),'composto',sum(b-a for k,a,b in t if k=='C')); print(t[:12])
    else:
        os.makedirs(P+'render/c',exist_ok=True)
        for n in sys.argv[1:]: pessoa(n)
