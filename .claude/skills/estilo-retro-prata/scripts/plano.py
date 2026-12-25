import sys,json; sys.path.insert(0,'PROJETO_AQUI/scripts'); import compor as c
L=json.load(open(c.P+'rt/linha.json')); B={b['id']:b for b in L['blocos']}
R=[(s,e) for k,s,e in c.trechos() if k=='R']; al=B['algo']; r0=al['ini']+al['cenas'][6]['de']
F=[(280,870),(B['consag']['ini']-20,B['vigilia']['ini']+18),(r0,B['atend']['ini']+18),(B['bairro']['ini']-20,c.F0)]+R+[(B['final']['ini'],L['total'])]
G=[]
for s,e in sorted(F):
    if G and s<=G[-1][1]: G[-1][1]=max(e,G[-1][1])
    else: G.append([s,e])
o=[]
for s,e in G:
    k=max(1,round((e-s)/170)); q=[s+round((e-s)*i/k) for i in range(k+1)]; o+=[(a,b) for a,b in zip(q,q[1:])]
json.dump(dict(nav=o),open(c.P+'render/plano.json','w')); print(len(o),sum(b-a for a,b in o),'F0',c.F0)
open('/tmp/pa.txt','w').write(','.join(f'{a}-{b-1}' for a,b in o[::2])); open('/tmp/pb.txt','w').write(','.join(f'{a}-{b-1}' for a,b in reversed(o[1::2])))
