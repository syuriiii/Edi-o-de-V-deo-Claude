"""EDL from phrase analysis: keep good phrases, compress every pause >=0.15s to ~0.10s,
drop false starts/noise, apply manual cuts; also emit source-time subtitle words."""
import os as _os
SKILL = _os.path.dirname(_os.path.abspath(__file__))
PROJ = _os.environ.get('FENIX_PROJ', _os.path.expanduser('~/projetos/fenix'))
import json, sys, re
P=PROJ
D=json.load(open(f'{P}/scripts/decoupage.json'))
FIX={'maturinha':'mentoria','maturista':'mentoria','dificuldade':'diferença','copiário':'copiar'}
def words_for(r, override, cuts=()):
    ws=r['words']
    if not ws: return []
    a=max(r['a'],min(w['s'] for w in ws)); b=min(r['b']+0.05,max(w['e'] for w in ws))
    if b-a<0.1: a,b=r['a'],r['b']
    if override is None:
        out=[]
        for w in ws:
            t=w['w']; core=re.sub(r'[^\wÀ-ú]','',t)
            if core in FIX: t=t.replace(core,FIX[core])
            out.append({'w':t,'s':max(a,w['s']),'e':min(b,w['e'])})
        return out
    ivs=[[a,b]]
    for ca,cb in cuts:
        nv=[]
        for x,y in ivs:
            if cb<=x or ca>=y: nv.append([x,y]); continue
            if ca>x: nv.append([x,ca])
            if cb<y: nv.append([cb,y])
        ivs=nv
    L=sum(y-x for x,y in ivs) or 1e-6
    def at(u):  # position u in [0,L] of kept time -> source time
        for x,y in ivs:
            if u<=y-x: return x+u
            u-=y-x
        return ivs[-1][1]
    toks=override.split(); tot=sum(len(t)+1 for t in toks); out=[]; u=0
    for t in toks:
        dd=L*(len(t)+1)/tot; out.append({'w':t,'s':round(at(u+0.001),3),'e':round(at(u+dd*0.92),3)}); u+=dd
    return out
def build(name):
    rows=json.load(open(f'{P}/analysis/{name}.json')); cfg=D.get(name,{})
    drop=set(cfg.get('drop',[])); txt=cfg.get('text',{})
    keep=[r for r in rows if r['k'] not in drop and r['text'].strip() and r['lvl']>=-24]
    segs=[[max(0,r['a']-0.03), r['b']+0.06] for r in keep]
    # phrases closer than 0.15s are continuous speech: merge without cutting
    m=[]
    for s in segs:
        if m and s[0]-m[-1][1] < 0.06: m[-1][1]=max(m[-1][1],s[1])
        else: m.append(list(s))
    for ca,cb in cfg.get('cuts',[]):
        new=[]
        for a,b in m:
            if cb<=a or ca>=b: new.append([a,b]); continue
            if ca>a: new.append([a,ca])
            if cb<b: new.append([cb,b])
        m=new
    m=[[round(a,3),round(b,3)] for a,b in m if b-a>0.05]
    words=[]
    for r in keep:
        r=dict(r)
        for ca,cb in cfg.get('cuts',[]):
            if r['a']<ca<r['b']<=cb+0.3:   # phrase tail was cut: confine its words to what remains
                r['b']=ca; r['words']=[w for w in r['words'] if w['s']<ca]
        ws=words_for(r, txt.get(str(r['k'])), cfg.get('cuts',[]))
        if str(r['k']) not in txt:
            for ca,cb in cfg.get('cuts',[]): ws=[w for w in ws if not (w['s']>=ca-0.02 and w['e']<=cb+0.05)]
        words+=ws
    json.dump(m,open(f'{P}/edl/{name}.json','w'))
    json.dump(words,open(f'{P}/edl/{name}.words.json','w'),ensure_ascii=False)
    orig=rows[-1]['b']; tot=sum(b-a for a,b in m)
    print(f'{name:22s} {len(m):3d} pieces  {tot:5.1f}s  dropped={sorted(drop)}')
if __name__=='__main__':
    for n in sys.argv[1:]: build(n)
