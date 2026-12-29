import json,re,difflib,unicodedata,subprocess,sys,numpy as np,soundfile as sf
from edl import EDL,MUS; from elenco import E
SR=48000;FPS=30
def rd(f): return sf.read(f,dtype='float32')[0]
C={};W={}
def clip(c):
    if c not in C:
        d,o=rd(f'dfc/{c}.wav'),rd(f'w48/{c}.wav'); n=min(len(d),len(o)); d,o=d[:n],o[:n]; h=480
        env=20*np.log10(np.sqrt(np.mean(d[:n//h*h].reshape(-1,h)**2,1))+1e-7); C[c]=(d,o,np.convolve(env,np.ones(3)/3,'same')); W[c]=[w for g in json.load(open(f'tx/{c}.json')) for w in g['w']]
    return C[c]
norm=lambda s:re.sub(r'[^a-z0-9]','',unicodedata.normalize('NFD',s.lower()).encode('ascii','ignore').decode())
def borda(c,a,b,junta):
    d,o,e=clip(c); ant=max([w[2] for w in W[c] if w[1]<a-.03],default=0); pro=min([w[1] for w in W[c] if w[1]>=b-.03],default=1e9); q=lambda i,j:(max(0,i)+int(np.argmin(e[max(0,i):max(max(0,i)+1,j)])))/100
    if a<.1: a2=max(0,a)
    else: a2=q(int(max(a-.16,min(ant,a-.02))*100),int((a+.02)*100))
    b2=b if junta else min(q(int((b)*100),int(min(b+.24,max(pro,b+.02))*100)),len(d)/SR)
    return a2,b2
def alinha(c,txt,a,b):
    toks=txt.split(); ws=[w for w in W[c] if w[2]>a-.05 and w[1]<b+.05]
    m=difflib.SequenceMatcher(None,[norm(t) for t in toks],[norm(w[0]) for w in ws],autojunk=False); T=[None]*len(toks)
    for i,j,n in m.get_matching_blocks():
        for k in range(n): T[i+k]=[ws[j+k][1],ws[j+k][2]]
    i=0
    while i<len(T):
        if T[i] is None:
            j=i
            while j<len(T) and T[j] is None: j+=1
            t0=T[i-1][1] if i else a; t1=T[j][0] if j<len(T) else b
            if t1-t0<.08*(j-i): t1=t0+.08*(j-i)
            for k in range(i,j): T[k]=[t0+(t1-t0)*(k-i)/(j-i),t0+(t1-t0)*(k-i+1)/(j-i)]
            i=j
        else: i+=1
    return [(t,x[0],x[1]) for t,x in zip(toks,T)]
def fad(x,i=.012,o=.05):
    x=x.copy(); a,b=int(i*SR),int(o*SR); x[:a]*=np.linspace(0,1,a); x[-b:]*=np.linspace(1,0,b); return x
planos=[];leg=[];sfx=[];mus=[];voz=[];amb=[];t=0.0;rel=[]
def cam(p,at):
    cs=[dict(tipo="futebol",cena=p["cena"],elenco=[E[k] for k in p["el"]],at=at,x=540,y=p["y"],w=p["w"])] if p["cena"] else []
    for y,ps in p["linhas"]:
        cs.append(dict(tipo="linha",at=at,x=540,y=y,max=900,palavras=[{**{k:v for k,v in q.items() if k!="dt" and v is not None},"at":at+q["dt"]} for q in ps]))
    return cs
def papel(p,a,b):
    planos.append(dict(tipo="papel",de=a,ate=b,camadas=cam(p,a)))
    if p["sfx"]: sfx.append((p["sfx"],a,p["vol"]))
    for _,ps in p["linhas"]:
        for q in ps:
            if q["dt"]>0 : sfx.append(("pop",a+q["dt"],-5))
def video(c,vin,a,b,zoom=1,y=.5,vel=1,x=.5):
    if isinstance(zoom,tuple): zoom,x,y=zoom
    planos.append(dict(tipo="fala",de=a,ate=b,take={"src":f"hd/{c}.mp4","in":round(vin,3),"zoom":zoom,"x":x,"y":y,"vel":vel}))
def mural(m,a,b,sync=None):
    import copy
    cam=copy.deepcopy(m["cam"])
    for c in cam:
        c["at"]=round(a+c.get("at",0),3)
        if c.get("take")=="sync": c["take"]=dict(src=sync[0],**{"in":round(sync[1],3)})
        elif isinstance(c.get("take"),dict) and "png" in c["take"]: c["src"]=c.pop("take")["png"]
    p=dict(tipo="mural",de=a,ate=b,fundo=m["fundo"],cor=m["cor"],camadas=cam,**{k:v for k,v in m["x"].items() if k!="trm"})
    if "trm" in m["x"]: p["treme"]=round(a+m["x"]["trm"],3)
    if m["sobre"]: p["take"]=dict(src=sync[0],**{"in":round(sync[1],3)})
    if m["congela"]: p["congela"]=m["congela"]
    planos.append(p); sfx.extend((n,a+d,g) for n,d,g in m["som"])
R=lambda x:round(x*FPS)/FPS
for s in EDL:
    if isinstance(s,str): mus.append((s,t)); continue
    if s["t"]=="F": planos.append(dict(tipo="fim",de=t,ate=t+s["d"],logo="fju.png",frase=s.get("frase","até a próxima!"),elenco=[E[e] for e in s["elenco"]] if "elenco" in s else list(E.values())[:3])); sfx+= [("apito",t,0),("pop",t+.35,0),("torcida",t+.4,-3)]; t+=s["d"]; continue
    if s["t"]=="PM": mural(s["m"],t,R(t+s["d"])); t=R(t+s["d"]); continue
    if s["t"]=="P":
        papel(s,t,R(t+s["d"])); sfx+=[(n,t+dt,g) for n,dt,g in s["extra"]]; t=R(t+s["d"]); continue
    c=s["clip"]
    if c=="lento":
        video(c,0,t,R(t+s["b"]),s["zoom"],s["y"]); sfx+=[(n,t+x,g) for n,x,g in s["sfx"]]; t=R(t+s["b"]); continue
    d,o,e=clip(c)
    if s["t"]=="L":
        dur=R((s["b"]-s["a"])/s["vel"]); video(c,s["a"],t,t+dur,s["zoom"],s["y"],s["vel"])
        if s["amb"]: amb.append((o[int(s["a"]*SR):int(s["b"]*SR)],t,s["amb"],True))
        sfx+=[(n,t+(x-s["a"])/s["vel"],g) for n,x,g in s["sfx"]]; t=R(t+dur); continue
    a,b=s["exato"] or borda(c,s["a"],s["b"],s["junta"]); fala=R(b-a); b=min(a+fala,len(d)/SR)
    tr=[[a,b]]
    if not s["sinc"]:                                             # aperta pausa > 0,30 s para 0,17 s
        ee=e[int(a*100):int(b*100)]; q=ee<np.percentile(ee,95)-24; i=0
        while i<len(q):
            if q[i]:
                j=i
                while j<len(q) and q[j]: j+=1
                if j-i>30 and i>5 and j<len(q)-2: tr[-1][1]=a+(i+10)/100; tr.append([a+(j-7)/100,b])
                i=j
            i+=1
    fala=sum(y-x for x,y in tr); fim=R(t+fala+s["tail"])
    def mapa(x):
        ac=0
        for p,q_ in tr:
            if x<=q_: return t+ac+max(0,x-p)
            ac+=q_-p
        return t+ac
    f=lambda x:min(max(mapa(x) if x<=b else t+x-a,t),fim)
    junta_=lambda z:np.concatenate([fad(z[int(p*SR):int(q_*SR)],.006,.012) for p,q_ in tr]); seg=junta_(d); g=junta_(o)
    r=np.sqrt(np.mean(seg[:len(seg)//480*480].reshape(-1,480)**2,1)); alto=r[r>np.percentile(r,95)*.2]; gan=min(10**(-21/20)/(np.sqrt(np.mean(alto**2))+1e-6),6)
    voz.append((seg*gan,t)); amb.append((g*gan,t,s["amb"],False))
    pal=alinha(c,s["txt"],a,b); rel.append(dict(ini=round(t,2),fim=round(t+fala,2),clip=c,a=round(a,2),b=round(b,2),tr=[[round(p,2),round(z,2)] for p,z in tr],txt=s["txt"],ganho_db=round(20*np.log10(gan),1)))
    cur=t; esc=[]
    for v in sorted(s["vis"],key=lambda v:v["a"]):
        x,y=R(f(v["a"])),(fim if v["b"]>90 else R(f(v["b"])))
        if x>cur+.01: video(c,a+cur-t,cur,x,s["zoom"])
        if v["k"]=="papel":
            papel(v,x,y)
            if not v["leg"]: esc.append((x,y))
        elif v["k"]=="mural":
            mural(v,x,y,(f"hd/{c}.mp4",a+x-t))
            if not v["leg"]: esc.append((x,y))
        elif v["k"]=="zoom": video(c,a+x-t,x,y,v["zoom"],v["y"],1,v["x"])
        else: video(v["clip"],v["vin"],x,y,v["zoom"],v["y"],1,v["x"])
        cur=y
    if cur<fim-.01: video(c,a+cur-t,cur,fim,s["zoom"])
    sfx+=[(n,f(x),q) for n,x,q in s["sfx"]]
    gr=[]
    for w,x,y in pal:
        x,y=mapa(max(x,a)),mapa(min(y,b))
        if gr and len(gr[-1]["p"])<3 and len(" ".join(gr[-1]["p"]+[w]))<=15 and not re.search(r'[.!?,]$',gr[-1]["p"][-1]) and x-gr[-1]["ate"]<.35: gr[-1]["p"].append(w); gr[-1]["ate"]=y
        else: gr.append(dict(de=x,ate=y,p=[w]))
    for i,q in enumerate(gr):
        nx=gr[i+1]["de"] if i+1<len(gr) else fim; q["ate"]=nx if nx-q["ate"]<.5 else min(q["ate"]+.35,nx); q["ate"]=max(q["ate"],q["de"]+.2)
        if i+1<len(gr) and gr[i+1]["de"]<q["ate"]: gr[i+1]["de"]=q["ate"]
        if not any(x-.02<=q["de"]<y or x+.05<q["ate"]<=y for x,y in esc): leg.append(dict(de=round(q["de"],3),ate=round(q["ate"],3),w=re.sub(r'[.,]+$','',' '.join(q["p"])) if not ' '.join(q["p"]).endswith('...') else ' '.join(q["p"])))
    t=fim
import os
if os.path.exists('tirar.json'):                 # intervalos [ini,fim) em quadros, tirados depois de tudo montado
    for x,y in sorted(json.load(open('tirar.json')),reverse=True):
        x,y=x/FPS,y/FPS; D=y-x; dentro=lambda q:x-.01<=q<y-.01; an=lambda q:q-D if q>=y-.01 else q
        for l in (planos,leg):
            l[:]=[p for p in l if not dentro(p["de"])]
            for p in l:
                p["de"],p["ate"]=an(p["de"]),an(p["ate"])
                for c in p.get("camadas",[]):
                    c["at"]=an(c["at"])
                    for w in c.get("palavras",[]): w["at"]=an(w["at"])
        rel[:]=[r for r in rel if not dentro(r["ini"])]
        for r in rel: r["ini"],r["fim"]=an(r["ini"]),an(r["fim"])
        sfx[:]=[(n,an(q),g) for n,q,g in sfx if not dentro(q)]; mus[:]=[(n,an(q)) for n,q in mus]
        voz[:]=[(s_,an(q)) for s_,q in voz if not dentro(q)]; amb[:]=[(s_,an(q),k,z) for s_,q,k,z in amb if not dentro(q)]; t-=D
for n,q,g in sfx:
    if n=="MUDO": mus.append((n,q))
sfx=[z for z in sfx if z[0]!="MUDO"]; mus.sort(key=lambda z:z[1])
DUR=t; N=int(DUR*SR)+SR
V=np.zeros(N,'f4');A=np.zeros(N,'f4');S=np.zeros(N,'f4');Mu=np.zeros(N,'f4')
def poe(B,x,at): i=int(at*SR); x=x[:max(0,N-i)]; B[i:i+len(x)]+=x
for x,at in voz: poe(V,fad(x),at)
for x,at,k,lance in amb:
    x=fad(x,.02,.12)
    if lance: x=x*(10**(-25/20)/(np.sqrt(np.mean(x**2))+1e-6)); k=1
    poe(A,x*k,at)
sf.write('voz_bruta.wav',V,SR); sf.write('amb.wav',A,SR)
def mp3(f):
    r=subprocess.run(['ffmpeg','-v','error','-i',f,'-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout; return np.frombuffer(r,'f4').copy()
LIM=dict(grilo=1.5,sino=1.6,trombone=1.6,piano_falha=2.2,risada_palma=2.2,torcida_grito=1.6,metal=.6,camera=.6,whoosh=.7,whoosh2=.7,trovao=2.6,torcida=2.6,torcida_curta=2.2,fanfarra=2.8,disco=1.1,falha_xilofone=2.6,passarinho=1.6,queda=1.1,brilho=1.8,conquista=1.8,chute2=.7,pop=.4)
for n,at,g in sfx:
    x=mp3(f'sfx/{n}.mp3'); k=np.argmax(np.abs(x)>.02*np.abs(x).max()); x=x[k:k+int(LIM.get(n,3)*SR)]
    r=np.sqrt(np.convolve(x**2,np.ones(4800)/4800,'same').max()); poe(S,fad(x*(10**((-27+g)/20)/r),.002,.15 if len(x)>SR else .03),at)
for i,(m,at) in enumerate(mus):
    if MUS[m] is None: continue
    n,ini=MUS[m]; fimm=mus[i+1][1] if i+1<len(mus) else DUR+.6; x=mp3(f'musica/{n}.mp3')[int(ini*SR):]; k=int((fimm-at)*SR)
    corpo=x[:-int(6*SR)]
    if len(corpo)<k: x=np.concatenate([corpo]*(k//len(corpo)+1))
    x=x[:k]; x*=10**(-26/20)/np.sqrt(np.mean(x[np.abs(x)>1e-4]**2)); poe(Mu,fad(x,.05,.06 if i+1<len(mus) else 1.2),at)
sf.write('sfx.wav',S,SR); sf.write('mus.wav',Mu,SR)
json.dump(rel,open('rel.json','w'),ensure_ascii=False,indent=0)
json.dump({"roteiro":dict(fps=FPS,dur=round(DUR,3),planos=planos,legendas=leg,marca="fju.png")},open('rot/video.json','w'),ensure_ascii=False)
pp=sum(p['ate']-p['de'] for p in planos if p['tipo']!='fala'); print('dur',round(DUR,1),'planos',len(planos),'papel %',round(100*pp/DUR),'legendas',len(leg)); print([(m,round(x,1)) for m,x in mus])
for i in range(len(planos)-1): assert abs(planos[i]['ate']-planos[i+1]['de'])<.02,(i,planos[i],planos[i+1])
for r in rel: print(r['ini'],r['fim'],r['clip'],r['a'],r['b'],len(r['tr']),r['txt'][:46])
