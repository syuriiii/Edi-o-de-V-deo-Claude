import sys,json; sys.path.insert(0,'/root/projetos/noite-da-honra/motor8'); import plano as p
R=json.load(open('/root/projetos/noite-da-honra/v9/giro.json')); D={}
for x in p.T:
    g=R.get(f"{x['t0']:.2f}")
    if g and not x.get('tri') and abs(g[0])>.6 and g[1]>300: D[f"{x['a'][-10:-4]}@{x['i']}"]=round(max(-2.6,min(2.6,g[0]*.9)),2)
json.dump(D,open('/root/projetos/noite-da-honra/v9/prumo.json','w'),indent=0); print(D)
