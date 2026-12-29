import json
P=json.load(open('rot/video3.json'))['roteiro']['planos']; f=lambda x:round(x*30); G=[]
for p in P:
    if p['tipo']=='mural' or p.get('empurra'):
        a,b=f(p['de']),(f(p['ate'])-1 if p['tipo']=='mural' else f(p['de'])+7)
        if G and G[-1][1]==a-1: G[-1][1]=b
        else: G.append([a,b])
json.dump(G,open('trechos.json','w')); print(G,sum(b-a+1 for a,b in G),'quadros')
