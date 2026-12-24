# legenda revisada à mão: textos.json = {id do trecho: texto certo}; o tempo de cada palavra vem da transcrição
import json,re,difflib,unicodedata
P=json.load(open('trabalho/plano.json'))
T=json.load(open('textos.json'))
def nz(t): return re.sub(r'[^a-z0-9]','',''.join(c for c in unicodedata.normalize('NFKD',t.lower()) if not unicodedata.combining(c)))
NAO_QUEBRA=set(json.load(open('cortes.json')).get('nao_quebrar',[]))  # palavras que não podem ficar no fim da linha (1ª parte de nome próprio)
pal=[];leg=[]
for i,s in enumerate(P['segs']):
    if 'ini' not in s: continue
    W=[w for w in json.load(open(f"trabalho/{s['src']}.json"))['palavras'] if s['ini']-.6<=w['ini']<s['fim']]
    if s['id'] not in T: print('FALTA texto do trecho',s['id'],'| ouvido:',' '.join(w['w'] for w in W)); continue
    R=T[s['id']].split(); a=[nz(x) for x in R]; b=[nz(w['w']) for w in W]; t=[None]*len(R)
    for m in difflib.SequenceMatcher(None,a,b,autojunk=False).get_matching_blocks():
        for k in range(m.size): t[m.a+k]=W[m.b+k]['ini']
    kn=[(-1,s['ini'])]+[(k,x) for k,x in enumerate(t) if x is not None]+[(len(R),s['fim'])]
    for (k0,x0),(k1,x1) in zip(kn,kn[1:]):
        for k in range(k0+1,k1): t[k]=x0+(x1-x0)*(k-k0)/(k1-k0)
    miss=[R[k] for k in range(len(R)) if a[k] not in b]
    if miss: print('seg',i,'sem par:',miss)
    t=[min(max(x,s['ini']+.02),s['fim']-.1) for x in t]
    for k in range(1,len(t)): t[k]=max(t[k],t[k-1]+.03)
    q=[s['t0']/30+x-s['vini'] for x in t]; fimseg=s['t0']/30+s['fim']-s['vini']
    ws=[dict(w=R[k],t=round(q[k],3),seg=s['id']) for k in range(len(R))]; pal+=ws
    # blocos curtos: quebra em pontuação ou ~27 letras
    cur=[]; blocos=[]
    for k,w in enumerate(ws):
        cur.append(w); L=len(' '.join(x['w'] for x in cur)); nx=ws[k+1]['w'] if k+1<len(ws) else ''
        curto=nz(w['w']) in ('o','a','e','de','da','do','que','na','no','as','para','pra','com','em','se','um','uma','ao','mais','ate','univer')
        junto=nz(w['w'])=='univer' and nz(nx).startswith('video') or nz(w['w']) in NAO_QUEBRA
        if not nx or not junto and (re.search(r'[.?!:]$',w['w']) and not w['w'].endswith('...') or (w['w'][-1]==',' and L>=16) or L+1+len(nx)>34 or (L>=24 and not curto)): blocos.append(cur);cur=[]
    # não deixa bloco de 1 palavra curta sozinho
    k=1
    while k<len(blocos):
        if len(blocos[k])==1 and not re.search(r'[.?!]$',blocos[k-1][-1]['w']) and len(' '.join(x['w'] for x in blocos[k-1]+blocos[k]))<=40: blocos[k-1]+=blocos.pop(k)
        else: k+=1
    for k,bk in enumerate(blocos): leg.append(dict(seg=s['id'],ini=bk[0]['t'],fim=round(blocos[k+1][0]['t'] if k+1<len(blocos) else fimseg+.05,3),ws=bk))
json.dump(dict(palavras=pal,blocos=leg),open('trabalho/legendas.json','w'),ensure_ascii=False)
if __name__=='__main__':
    for b in leg: print('%s|%.2f-%.2f|%s'%(b['seg'],b['ini'],b['fim'],' '.join(w['w'] for w in b['ws'])))
