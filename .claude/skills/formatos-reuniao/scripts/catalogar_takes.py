# Olha todos os takes brutos e grava trabalho/takes.json (duracao, luz, movimento, nitidez, usado_em) + folhas trabalho/takes_N.jpg.
# uso: python3 catalogar_takes.py bruto/            | marcar uso: python3 catalogar_takes.py --usado roteiro.json
import sys,os,json,glob,cv2,numpy as np
C='trabalho/takes.json'; os.makedirs('trabalho',exist_ok=True); B=json.load(open(C)) if os.path.exists(C) else {}
if sys.argv[1]=='--usado':
    R=json.load(open(sys.argv[2]))
    for c in R['cenas']:
        t=B.setdefault(c['take'],{}); u=t.setdefault('usado_em',[])
        if R['nome'] not in u: u.append(R['nome'])
    json.dump(B,open(C,'w'),ensure_ascii=False,indent=1); print('sem uso ainda:',[k for k,v in B.items() if not v.get('usado_em')]); sys.exit()
A=sorted(f for f in glob.glob(sys.argv[1]+'/**/*',recursive=True) if f.lower().endswith(('.mp4','.mov','.m4v'))); lin=[]
for f in A:
    n=os.path.splitext(os.path.basename(f))[0]; c=cv2.VideoCapture(f); N=int(c.get(7)); fps=c.get(5) or 30; q=[]
    for k in range(5):
        c.set(1,int(N*(.08+.21*k))); ok,g=c.read()
        if not ok: continue
        g2=c.read()[1]; q.append((g,g2 if g2 is not None else g))
    if not q: print('nao abriu',f); continue
    p=lambda x:cv2.resize(cv2.cvtColor(x,6),(270,480)).astype(np.float32)
    a=B.setdefault(n,{}); a.update(arquivo=f,duracao=round(N/fps,2),tamanho=[q[0][0].shape[1],q[0][0].shape[0]],luz=round(float(np.mean([p(x).mean() for x,_ in q]))/255,2),movimento=round(float(np.mean([np.abs(p(x)-p(y)).mean() for x,y in q])),1),nitidez=round(float(np.median([cv2.Laplacian(p(x),5).var() for x,_ in q]))))
    a.setdefault('assunto',''); a.setdefault('emocao',''); a.setdefault('evitar',''); a.setdefault('usado_em',[])
    m=[]
    for x,_ in q:
        s=320/x.shape[0]; y=cv2.resize(x,(int(x.shape[1]*s),320)); y=y[:,max(0,(y.shape[1]-180)//2):][:,:180]; m.append(cv2.copyMakeBorder(y,0,0,0,180-y.shape[1],0))
    while len(m)<5: m.append(np.zeros((320,180,3),np.uint8))
    m=np.hstack(m); cv2.putText(m,f'{n[-22:]} {a["duracao"]}s',(6,20),0,.55,(0,0,0),4); cv2.putText(m,f'{n[-22:]} {a["duracao"]}s',(6,20),0,.55,(255,255,255),1); lin.append(m)
json.dump(B,open(C,'w'),ensure_ascii=False,indent=1)
for i in range(0,len(lin),8):
    g=lin[i:i+8]; g+= [np.zeros_like(g[0])]*(len(g)%2); cv2.imwrite(f'trabalho/takes_{i//8+1}.jpg',np.vstack([np.hstack(g[j:j+2]) for j in range(0,len(g),2)]))
print(len(lin),'takes; olhe trabalho/takes_*.jpg e preencha assunto, emocao e evitar em',C)
