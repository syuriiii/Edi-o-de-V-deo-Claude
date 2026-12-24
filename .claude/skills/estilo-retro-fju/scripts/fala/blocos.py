import json
# arq 0=virginia 1=yuri ; (ini,fim) = janela em volta das palavras escolhidas; as bordas saem do som
B=[('y1',1,[(0,12.1)]),('v2',0,[(0,11.9)]),('y3',1,[(31.70,45.8)]),('v4',0,[(13.3,24.7)]),('y5',1,[(85.75,106.35)]),('y5b',1,[(113.7,116.65)]),
('v6',0,[(26.1,38.8)]),('y7',1,[(132.8,144.2)]),('v8',0,[(40.7,50.76)]),('v8b',0,[(51.3,54.3)]),('y9',1,[(156.6,184.0)]),('v10',0,[(54.6,67.1)]),('y11',1,[(188.0,195.35)]),('v12',0,[(68.2,69.45)])]
F=json.load(open('trabalho/frases.json'))
pal={}
for f in F['frases']: pal.setdefault(f['arq'],[]).extend(f['palavras'])
cl=[]
for n,a,J in B:
    for i,o in J:
        W=[w for w in sorted(pal[a],key=lambda w:w['ini']) if i-.03<=(w['ini']+min(w['fim'],w['ini']+.4))/2<=o+.03]
        cl.append(dict(arq=a,ini=i,fim=o,nota=n));print(n,' '.join(w['palavra'] if 'palavra' in w else str(w.get('txt') or w.get('w')) for w in W))
json.dump({'config':{'formato':'original','zoom':1},'clipes':cl},open('trabalho/cortes_mao.json','w'),indent=1)
