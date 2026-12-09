import os as _os
SKILL = _os.path.dirname(_os.path.abspath(__file__))
PROJ = _os.environ.get('FENIX_PROJ', _os.path.expanduser('~/projetos/fenix'))
import json
def mapped(name):
    keep=json.load(open(f'{PROJ}/edl/{name}.json'))
    ws=json.load(open(f'{PROJ}/edl/{name}.words.json'))
    out=[]; offs=[]; t=0
    for a,b in keep: offs.append(t); t+=b-a
    for w in ws:
        best=None
        for (a,b),o in zip(keep,offs):
            ov=min(b,w['e']+0.03)-max(a,w['s']-0.03)
            if ov>0.02 and (best is None or ov>best[0]): best=(ov,a,b,o)
        if best:
            _,a,b,o=best; s=max(a,w['s']); e=min(b,w['e'])
            out.append({'w':w['w'].strip(),'s':round(s-a+o,3),'e':round(e-a+o,3)})
    return out, t
