#!/usr/bin/env python3
"""produzir.py roteiro.json [--prova]   monta o vídeo cena por cena (sem som) em video_mudo.mp4; --prova grava só folha.jpg
roteiro: {"cores":{"pele":"9c6240","camisa":"ffc21a","calca":"2c4a78","cachecol":"e23a2e"}, "cenas":[{"estilo":"jornal","acao":"andar","dur":2.4,"textos":{...}}]}"""
import json, sys, os, subprocess, concurrent.futures as cf, hashlib, shutil
E={'anime':1,'jornal':2,'plateia':3,'dia1':4,'cidade':5,'quadrinho':6,'paint':7,'corrida':8,'caderno':9,'floresta':10}; ACOES='correr andar parado falar comemorar orar triste'.split()
CAMADA={2:'j_titulo',4:'c_hud c_placa',6:'q_grito',8:'v_led',9:'n_texto'}
CHAVES={1:[],2:['jornal','etiqueta'],3:[],4:['placar','placa'],5:['balao'],6:['grito'],7:['rabisco'],8:['led','corredor','marca','rival1','rival2'],9:['caderno'],10:[]}
R=json.load(open(sys.argv[1])); prova='--prova' in sys.argv; C=R['cenas']; cores='&'.join(f'{k}={v.lstrip("#")}' for k,v in R.get('cores',{}).items())
def sh(c,**e):
    r=subprocess.run(c,shell=True,capture_output=True,text=True,env={**os.environ,**{k:str(v) for k,v in e.items()}}); x=r.stdout+r.stderr
    if r.returncode or 'ERR' in x: sys.exit(f'falhou: {c}\n{x[-1500:]}')
for i,c in enumerate(C):
    c['n']=E.get(c['estilo']) or sys.exit(f"cena {i+1}: estilo '{c['estilo']}' não existe. Use: {', '.join(E)}"); c.setdefault('acao','correr'); c.setdefault('dur',2.4)
    if c['acao'] not in ACOES: sys.exit(f"cena {i+1}: ação '{c['acao']}' não existe. Use: {', '.join(ACOES)}")
    m=set(c.get('textos',{}))-set(CHAVES[c['n']])
    if m: sys.exit(f"cena {i+1} ({c['estilo']}): texto {sorted(m)} não existe neste estilo. Use: {CHAVES[c['n']] or 'nenhum'}")
# 1) personagem: só refaz se a ação faltar ou a cor mudar
if (open('passes/cores.txt').read() if os.path.exists('passes/cores.txt') else None)!=cores:
    for d in ACOES: [shutil.rmtree(f'{p}/{d}',ignore_errors=True) for p in ('passes','cidade')]
    os.makedirs('passes',exist_ok=True)
    sh('node passes.mjs 18 1 alb id nor luz beleza palco pista',ACAO='correr',CORES=cores,EXTRA=1); open('passes/cores.txt','w').write(cores)
falta=lambda p,n:len(os.listdir(p))<n if os.path.exists(p) else True
J=[('node passes.mjs 18 1 alb id nor luz beleza palco pista',a) for a in {c['acao'] for c in C} if falta(f'passes/{a}',127)]
J+=[(f'node cidade.mjs {k} {k+24} 1',a) for a in {c['acao'] for c in C if c['n']==5} if falta(f'cidade/{a}',72) for k in (0,24,48)]
with cf.ThreadPoolExecutor(3) as ex: list(ex.map(lambda j:sh(j[0],ACAO=j[1],CORES=cores),J))
if not os.path.exists('camadas/f_frente.png'): sh('node camadas.mjs')
# 2) cenas
os.makedirs('cenas',exist_ok=True); t=0; ini=[]
for c in C: a=round(t*30); t+=c['dur']; c['nf']=round(t*30)-a; ini.append(a/30)
def faz(ic):
    i,c=ic; d=f'cenas/{i+1:02d}'; c['camadas']=''; c['cores']=R.get('cores',{})
    if c.get('textos') and c['n'] in CAMADA: c['camadas']=d; sh(f"node camadas.mjs {CAMADA[c['n']]}",TEXTOS=json.dumps(c['textos']),SAIDA=d)
    json.dump(c,open(d+'.json','w'),ensure_ascii=False); k=hashlib.md5((json.dumps(c,sort_keys=True)+cores+open('estilos.py').read()).encode()).hexdigest()
    if prova: sh(f"python3 estilos.py {c['n']} {c['nf']//2}",CENA=d+'.json',PROVA=d+'.jpg'); return
    if os.path.exists(d+'.mp4') and os.path.exists(d+'.md5') and open(d+'.md5').read()==k: return
    sh(f"python3 estilos.py {c['n']}",CENA=d+'.json',SAIDA=d+'.mp4',NF=c['nf']); open(d+'.md5','w').write(k)
with cf.ThreadPoolExecutor(4) as ex: list(ex.map(faz,enumerate(C)))
if prova: sh(f"montage {' '.join(f'cenas/{i+1:02d}.jpg' for i in range(len(C)))} -tile 5x -geometry 380x+4+4 folha.jpg"); print('folha.jpg')
else:
    open('cenas/lista.txt','w').write(''.join(f'file {i+1:02d}.mp4\n' for i in range(len(C)))); sh('ffmpeg -v error -y -f concat -safe 0 -i cenas/lista.txt -c copy video_mudo.mp4')
    print('video_mudo.mp4'); [print(f'  {a:6.2f}s  {c["estilo"]} · {c["acao"]}') for a,c in zip(ini,C)]
