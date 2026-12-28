import json,soundfile as sf,numpy as np
rel=json.load(open('rel.json'));C={}
for r in rel:
    c=r['clip']
    if c not in C:
        x,s=sf.read(f'dfc/{c}.wav'); n=len(x)//480; C[c]=(20*np.log10(np.sqrt(np.mean(x[:n*480].reshape(-1,480)**2,1))+1e-6),[w for g in json.load(open(f'tx/{c}.json')) for w in g['w']])
    e,W=C[c]; a,b=r['a'],r['b']; p=np.percentile(e[int(a*100):int(b*100)],95)
    f=lambda t:e[max(0,int(t*100)-1):int(t*100)+2].mean()-p if t*100<len(e)-2 else -99
    ant=[w for w in W if w[1]<a][-1:]; pro=[w for w in W if w[2]>b][:1]; pri=[w for w in W if w[2]>a][:1]; ult=[w for w in W if w[1]<b][-1:]
    fa,fb=f(a),f(b); m=lambda t:e[max(0,int(t*100)-25):int(t*100)+25]-p
    if (fa>-16 and a>.1) or (fb>-16 and b*100<len(e)-5): print(r['ini'],c,f"ini {a} [{fa:.0f} dB; ant {ant[0][0] if ant else ''} {ant[0][2] if ant else ''}; 1a {pri[0][0]} {pri[0][1]}; min perto {m(a).min():.0f}]  fim {b} [{fb:.0f} dB; ult {ult[0][0]} {ult[0][2]}; prox {pro[0][0] if pro else ''} {pro[0][1] if pro else ''}; min {m(b).min():.0f}]")
