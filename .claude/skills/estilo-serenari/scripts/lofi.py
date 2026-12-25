"""Trilha lo-fi sintetizada (sem direitos): piano elétrico, baixo, bateria swing, vinil. --natal: guizos + celesta (Jingle Bells, domínio público)."""
import numpy as np, sys, wave
SR=44100; BPM=78; natal='--natal' in sys.argv; out=sys.argv[1]; dur=float(sys.argv[2])
beat=60/BPM; bar=4*beat; N=int(SR*(dur+2)); mix=np.zeros((N,2))
rng=np.random.default_rng(3)
def nf(m): return 440*2**((m-69)/12)
def add(sig,t,pan=0.0,g=1.0):
    i=int(t*SR); 
    if i>=N: return
    s=sig[:N-i]*g; mix[i:i+len(s),0]+=s*(1-pan)/1; mix[i:i+len(s),1]+=s*(1+pan)/1
def epiano(m,d,vel=0.25):
    t=np.arange(int(SR*(d+1.2)))/SR; f=nf(m)
    env=np.exp(-t*2.2)*(1-np.exp(-t*300)); rel=np.clip((d+1.2-t)/1.2,0,1)
    s=(np.sin(2*np.pi*f*t)+0.35*np.sin(2*np.pi*2*f*t)*np.exp(-t*4)+0.12*np.sin(2*np.pi*3.01*f*t)*np.exp(-t*7)
       +0.25*np.sin(2*np.pi*f*1.003*t))
    return s*env*rel*vel*(1+0.15*np.sin(2*np.pi*4.5*t))
def bass(m,d):
    t=np.arange(int(SR*d))/SR; f=nf(m)
    return (np.sin(2*np.pi*f*t)+0.2*np.sin(2*np.pi*2*f*t))*np.exp(-t*1.2)*(1-np.exp(-t*200))*np.clip((d-t)/0.05,0,1)*0.32
def kick():
    t=np.arange(int(SR*0.35))/SR; f=50+70*np.exp(-t*30)
    return np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t*9)*0.55
def snare():
    t=np.arange(int(SR*0.25))/SR; n=rng.standard_normal(len(t))
    n=np.convolve(n,np.ones(6)/6,'same')
    return (n*np.exp(-t*18)*0.25+np.sin(2*np.pi*190*t)*np.exp(-t*25)*0.12)
def hat(g=0.05):
    t=np.arange(int(SR*0.06))/SR; n=rng.standard_normal(len(t)); n=n-np.convolve(n,np.ones(4)/4,'same')
    return n*np.exp(-t*70)*g
def bell(m,d=1.6,g=0.12):  # celesta
    t=np.arange(int(SR*d))/SR; f=nf(m)
    return (np.sin(2*np.pi*f*t)+0.4*np.sin(2*np.pi*4*f*t)*np.exp(-t*6))*np.exp(-t*3)*(1-np.exp(-t*500))*g
def jingle(g=0.05):
    t=np.arange(int(SR*0.18))/SR; n=rng.standard_normal(len(t)); n=n-np.convolve(n,np.ones(3)/3,'same')
    s=sum(np.sin(2*np.pi*fr*t) for fr in (5200,6800,8100,9400))*0.15
    return (n*0.6+s)*np.exp(-t*22)*g
if natal:   # F | Bb | F | C7 ...  (Jingle Bells)
    prog=[[53,57,60,64],[58,62,65,69],[53,57,60,64],[48,55,58,64],[53,57,60,64],[58,62,65,69],[55,58,62,65],[48,55,58,64]]
    roots=[41,46,41,36,41,46,43,36]
    # melodia Jingle Bells (refrão), em semínimas: (nota, batidas)
    mel=[(69,1),(69,1),(69,2),(69,1),(69,1),(69,2),(69,1),(72,1),(65,1.5),(67,.5),(69,4),
         (70,1),(70,1),(70,1.5),(70,.5),(70,1),(69,1),(69,1),(69,.5),(69,.5),(69,1),(67,1),(67,1),(69,1),(67,2),(72,2)]
else:       # Gm9 C13 Fmaj9 Dm9
    prog=[[55,58,62,65,69],[52,58,62,64,69],[53,57,60,64,67],[50,53,57,60,64]]*2
    roots=[43,36,41,38]*2
    mel=[]
nb=int(dur/bar)+2
for b in range(nb):
    t0=b*bar; ch=prog[b%len(prog)]
    for k,m in enumerate(ch): add(epiano(m,bar*0.95,0.11),t0+k*0.012,pan=(k-2)*0.15)
    add(epiano(ch[-1]+12,beat*0.5,0.05),t0+2.5*beat,0.3)
    add(bass(roots[b%len(roots)],beat*1.8),t0); add(bass(roots[b%len(roots)]+7,beat*1.5),t0+2.5*beat)
    if b>=1 or not natal:
        for q in range(4):
            if q in (0,): add(kick(),t0+q*beat)
            if q==2: add(kick(),t0+(q+0.5)*beat,g=0.7)
            if q in (1,3): add(snare(),t0+q*beat)
        for e in range(8):
            sw=0.58 if e%2 else 0.0
            add(hat(0.05 if e%2 else 0.07),t0+(e//2+ (sw if e%2 else 0))*beat,pan=0.3)
            if natal: add(jingle(0.035 if e%2 else 0.05),t0+(e//2+(sw if e%2 else 0))*beat,pan=-0.3)
if natal:
    t=bar*1
    while t<dur:
        for m,d in mel:
            if t>=dur: break
            add(bell(m+12,d*beat+1.0),t,pan=0.1); t+=d*beat
        t+=bar*2
# vinil
crk=np.zeros(N); idx=rng.integers(0,N,int(dur*25)); crk[idx]=rng.uniform(-1,1,len(idx))*0.25
crk=np.convolve(crk,np.exp(-np.arange(40)/6),'same'); hiss=np.convolve(rng.standard_normal(N),np.ones(20)/20,'same')*0.01
mix[:,0]+=crk+hiss; mix[:,1]+=crk+hiss
# lo-fi: passa-baixa suave (média móvel em cascata), saturação, fade
for _ in range(2): mix=np.stack([np.convolve(mix[:,c],np.ones(5)/5,'same') for c in range(2)],1)
mix=np.tanh(mix*1.4)/1.4
mix=mix[:int(SR*dur)]; fo=int(SR*2); mix[-fo:]*=np.linspace(1,0,fo)[:,None]
mix/=np.abs(mix).max()/0.8
w=wave.open(out,'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix*32767).astype(np.int16).tobytes()); w.close()
print(out)
