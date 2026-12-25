# alinha a voz isolada (cvt/iso_<src>.mp3) ao som original (wav/<src>.wav) e grava limpo/<src>.wav. Uso: alinha.py src1 src2...
import os,sys,subprocess,numpy as np,wave
os.makedirs('limpo',exist_ok=True)
def ld(f): return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-ac','1','-ar','48000','-f','f32le','-'],capture_output=True).stdout,np.float32)
for n in sys.argv[1:]:
    a=ld(f'wav/{n}.wav');b=ld(f'cvt/iso_{n}.mp3');L=min(len(a),len(b),48000*20);N=2**22
    c=np.fft.irfft(np.fft.rfft(b[:L],N)*np.conj(np.fft.rfft(a[:L],N)));k=int(np.argmax(np.abs(c)));k=k-N if k>N//2 else k
    y=b[k:] if k>=0 else np.concatenate([np.zeros(-k,np.float32),b]); y=np.pad(y,(0,max(0,len(a)-len(y))))[:len(a)]
    with wave.open(f'limpo/{n}.wav','w') as w: w.setnchannels(1);w.setsampwidth(2);w.setframerate(48000);w.writeframes((np.clip(y,-1,1)*32767).astype('<i2').tobytes())
    print(n,'atraso ms %.1f'%(k/48),'pol',np.sign(c[k]))
