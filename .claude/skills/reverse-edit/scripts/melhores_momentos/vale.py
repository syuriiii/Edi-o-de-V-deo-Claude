# para cada fala: nível a cada 20 ms perto das duas pontas (0 = fala cheia)
import json,soundfile as sf,numpy as np
for r in json.load(open('rel.json')):
    x,s=sf.read(f"dfc/{r['clip']}.wav"); h=960; e=20*np.log10(np.sqrt(np.mean(x[:len(x)//h*h].reshape(-1,h)**2,1))+1e-6)
    a,b=r['a'],r['b']; p=np.percentile(e[int(a*50):int(b*50)+1],95); f=lambda t:' '.join(f"{v-p:.0f}" for v in e[max(0,int((t-.3)*50)):int((t+.4)*50)])
    print(r['clip'],r['txt'][:22],'| INI',round(a-.3,2),f(a),'| FIM',round(b-.3,2),f(b))
