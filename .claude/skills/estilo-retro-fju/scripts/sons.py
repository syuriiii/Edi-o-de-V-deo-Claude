import numpy as np,wave
from pathlib import Path
P=Path.home()/'projetos/retro-fju/remotion/public/sfx';sr=44100;rng=np.random.default_rng(3)
t=lambda d:np.arange(int(sr*d))/sr
def sq(f,d,duty=.5):
    f=np.broadcast_to(f,t(d).shape);ph=np.cumsum(f)/sr%1;return np.where(ph<duty,1.,-1.)
def tri(f,d): 
    f=np.broadcast_to(f,t(d).shape);ph=np.cumsum(f)/sr%1;return np.round((4*np.abs(ph-.5)-1)*8)/8
def ru(d,rate):
    r=np.broadcast_to(rate,t(d).shape);i=np.cumsum(r/sr).astype(int);return rng.choice([-1.,1.],i.max()+1)[i]
ev=lambda d,k:np.exp(-t(d)*k)
def lp(x,a=.35):
    n=int(1/a)*2+1;return np.convolve(x,np.hanning(n+2)[1:-1]/np.hanning(n+2).sum(),'same')
def sv(n,x,g=.8):
    x=lp(x);x=x/np.abs(x).max()*g;x[-200:]*=np.linspace(1,0,200)
    with wave.open(str(P/f'{n}.wav'),'wb') as w:w.setparams((1,2,sr,0,'NONE',''));w.writeframes((x*32767).astype('<i2').tobytes())
def soma(*p):
    n=max(int(a*sr)+len(b) for a,b in p);o=np.zeros(n)
    for a,b in p:o[int(a*sr):int(a*sr)+len(b)]+=b
    return o
baque=lambda d=.28,f=150,k=14:tri(f*np.exp(-t(d)*18)+42,d)*ev(d,k)
sv('ficha',soma((0,sq(988,.08,.25)*.6),(.08,sq(1319,.5,.25)*ev(.5,7)*.6),(0,baque()*.8)))
sv('liga',soma((0,baque(.5,90,7)*1.4),(.02,ru(.35,9000)*ev(.35,9)*.5),(.05,sq(np.linspace(60,900,int(sr*.4)),.4,.5)*ev(.4,6)*.25)))
sv('bloco',soma((0,baque(.13,260,30)),(0,ru(.05,6000)*ev(.05,60)*.5)))
sv('encaixa',soma((0,baque(.45,190,8)*1.5),(0,ru(.3,3500)*ev(.3,14)*.6),(.03,sq(523,.07,.25)*.25),(.1,sq(784,.25,.25)*ev(.25,12)*.25)))
sv('passa',ru(.42,np.concatenate([np.linspace(1500,16000,int(sr*.2)),np.linspace(16000,900,int(sr*.42)-int(sr*.2))]))*np.sin(np.pi*t(.42)/.42)**1.5+0)
sv('chiado',ru(.3,20000)*(.6+.4*sq(37,.3))*np.minimum(1,(.3-t(.3))*12))
sv('tecla',soma((0,sq(1480,.022,.25)*.6),(0,ru(.02,9000)*.4)),.5)
sv('escolhe',soma((0,sq(660,.05,.25)*.5),(.05,sq(880,.05,.25)*.5),(.1,sq(1320,.22,.125)*ev(.22,14)*.5),(0,baque(.2,170,16))))
sv('fase',soma(*[(i*.075,sq(f,.09 if i<5 else .55,.25)*(1 if i<5 else ev(.55,6))*.5) for i,f in enumerate((392,523,659,784,659,1047))],(0,baque(.3)),(.375,baque(.5,160,7)*1.2)))
sv('zoom',soma((0,sq(np.geomspace(70,1100,int(sr*.55)),.55,.5)*np.linspace(.2,1,int(sr*.55))*.4),(0,ru(.55,np.geomspace(800,15000,int(sr*.55)))*np.linspace(0,.8,int(sr*.55))**2),(.5,baque(.5,170,7)*1.6)))
sv('impacto',soma((0,baque(.8,210,5)*1.6),(0,ru(.5,2500)*ev(.5,9)*.7)))
sv('desliga',soma((0,sq(np.geomspace(1400,45,int(sr*.35)),.35,.5)*.5),(.3,baque(.35,80,10)),(0,ru(.2,12000)*ev(.2,15)*.4)))
