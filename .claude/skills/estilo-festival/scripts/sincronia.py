"""python3 sincronia.py <audio A> <audio B> [ini fim]  -> quanto A esta atrasado em relacao a B (s), no todo e por trecho.
Uso 1: gravador x camera -> valor de "atraso". Uso 2: voz final x camera, para provar a sincronia."""
import subprocess,sys,numpy as np
def ld(f):return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-vn','-ac','1','-ar','16000','-f','f32le','-'],capture_output=True,check=True).stdout,np.float32).astype(float)
def at(x,y):
    n=2**int(np.ceil(np.log2(len(x)+len(y))));G=np.fft.rfft(x,n)*np.conj(np.fft.rfft(y,n));G/=np.abs(G)+1e-9;c=np.fft.irfft(G,n);k=c.argmax()
    return (k if k<n//2 else k-n)/16000,c.max()/c.std()
a,b=ld(sys.argv[1]),ld(sys.argv[2]);print('geral %.4f s (forca %.0f)'%at(a,b))
for t in range(0,int(len(b)/16000)-3,4):
    d,p=at(a,b[t*16000:(t+4)*16000]);print(f'trecho {t}s: {d-t:.4f} s (forca {p:.0f})')
