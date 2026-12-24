import sys,numpy as np,soundfile as sf
from scipy.signal import stft
def f(p):
    y,sr=sf.read(p,dtype='float32');h=256;F,T,Z=stft(y,sr,nperseg=2048,noverlap=2048-h);A=np.abs(Z);fl=np.maximum(0,np.diff(np.log1p(200*A),axis=1)).sum(0);fl-=np.convolve(fl,np.ones(43)/43,'same');fr=sr/h
    ac=np.correlate(fl,fl,'full')[len(fl)-1:];L=np.arange(len(ac));bp=60*fr/np.maximum(L,1);pr=np.exp(-.5*(np.log2(bp/118)/.6)**2);ok=(bp>65)&(bp<190);k=np.argmax(np.where(ok,ac*pr,-1e9))
    ch=np.zeros(12);
    for i,q in enumerate(F):
        if 60<q<2500:ch[int(round(12*np.log2(q/261.63)))%12]+=(A[i]**.7).mean()
    M=np.array([6.35,2.23,3.48,2.33,4.38,4.09,2.52,5.19,2.39,3.66,2.29,2.88]);m=np.array([6.33,2.68,3.52,5.38,2.6,3.53,2.54,4.75,3.98,2.69,3.34,3.17])
    kk=max([(np.corrcoef(np.roll(M,i),ch)[0,1],i,'maior') for i in range(12)]+[(np.corrcoef(np.roll(m,i),ch)[0,1],i,'menor') for i in range(12)])
    c=(F[:,None]*A).sum()/A.sum();n=len(y)//10;e=[np.sqrt((y[i*n:(i+1)*n]**2).mean()) for i in range(10)];at=(fl>fl.std()*1.5)
    print(f"{p[4:38]:34} {len(y)/sr:6.1f}s bpm {bp[k]:5.1f} f{ac[k]/ac[0]:.2f} {'C C# D D# E F F# G G# A A# B'.split()[kk[1]]:2} {kk[2]} brilho {c:5.0f} en {' '.join('%.2f'%x for x in e)}",flush=True)
for p in sys.argv[1:]:f(p)
