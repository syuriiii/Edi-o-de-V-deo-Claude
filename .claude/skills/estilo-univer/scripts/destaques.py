# destaques na tela. Lê roteiro.py do projeto (modelo: exemplos/roteiro.py) + legendas/plano e grava rm/src/dados.json
import json,re,unicodedata
def nz(t): return re.sub(r'[^a-z0-9]','',''.join(c for c in unicodedata.normalize('NFKD',t.lower()) if not unicodedata.combining(c)))
L=json.load(open('trabalho/legendas.json'));P=json.load(open('trabalho/plano.json'));S=P['segs'];W=L['palavras'];I={s.get('id'):s for s in S}
H=[];DY={};CAPAS=[];OP={'mesa':False}
# tempo em que a palavra w é dita no trecho id (n = qual ocorrência, d = deslocamento em s)
def at(id,w,n=0,d=0):
    t=[x['t'] for x in W if x['seg']==str(id) and nz(x['w'])==nz(w)]
    if len(t)<=n: raise SystemExit(f'"{w}" não está no trecho {id}')
    return t[n]+d
def fs(id,d=0): s=I[str(id)]; return s['t0']/30+s['fim']-s['vini']+d   # fim da fala do trecho
def h(a,b,big,small,sub='',hide=False,**k): H.append(dict(tipo='titulo',a=a,b=b,big=big,small=small,sub=sub,hide=hide,**k))
def serie(a,b,big,imgs,small=('Disponível no','Univer Vídeo'),**k): H.append(dict(tipo='serie',a=a,b=b,big=big,small=list(small),imgs=imgs,**k))
def fita(a,b): H.append(dict(tipo='fita',a=a,b=b))
def site(a,b,dig): H.append(dict(tipo='site',a=a,b=b,dig=dig))
def posters(a,b,big,small): H.append(dict(tipo='posters',a=a,b=b,big=big,small=small))
exec(compile(open('roteiro.py').read(),'roteiro.py','exec'))
H.sort(key=lambda x:x['a'])
for x,y in zip(H,H[1:]):
    if x['tipo']=='site' and y['tipo']=='posters': x['b']=y['a']+.75; x['hold']=True; continue   # um painel cobre o outro, sem fechar no meio
    if x['b']>y['a']-.1: x['b']=y['a']-.12
for x in H: assert x['b']-x['a']>.9,('destaque curto demais',x)
trans=[S[i]['t0'] for i in range(1,len(S)) if S[i]['sec']!=S[i-1]['sec']]
segs=[dict(t0=s['t0'],nf=s['nf'],sec=s['sec'],dy=DY.get(s.get('id'),0)) for s in S]
json.dump(dict(total=P['total'],segs=segs,trans=trans,H=H,blocos=L['blocos'],capas=CAPAS,mesa=OP['mesa']),open('rm/src/dados.json','w'),ensure_ascii=False)
for x in H: print('%.2f-%.2f (%.1fs) %s %s %s'%(x['a'],x['b'],x['b']-x['a'],x['tipo'],x.get('big',''),x.get('small','')))
