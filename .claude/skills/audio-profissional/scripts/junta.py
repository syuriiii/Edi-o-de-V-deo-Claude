#!/usr/bin/env python3
"""Devolve a vogal da voz REAL a uma frase em que o Sidon errou, sem trazer o ruido de volta.

  python3 junta.py RECONSTRUIDA.wav REAL_LIMPA.wav SAIDA.wav DE ATE [forca=0.35]

Media geometrica dos dois espectros: onde o Sidon e silencio, o ruido some; onde ha voz, a forma real corrige a palavra.
Fora de DE..ATE sai a reconstruida. Teste 0.35, 0.5 e 0.7 com mais de uma REAL (df, sepdf, sepmoss) e transcreva cada uma.
"""
import sys,numpy as np,soundfile as sf
from scipy.signal import stft,istft
def alinha(S,R,sr):
    e=lambda x:np.convolve(np.abs(x),np.ones(sr//100)/(sr//100),'same')[::sr//1000]; a,b=e(S),e(R); a=a-a.mean(); b=b-b.mean(); L=range(-30,31)
    return (int(np.argmax([(a[max(0,d):len(a)+min(0,d)]*b[max(0,-d):len(b)-max(0,d)]).sum() for d in L]))-30)*(sr//1000)
def junta(S,R,forca,sr=48000):
    al=lambda x:x/(np.sqrt(np.mean(x[abs(x)>.02*abs(x).max()]**2))+1e-9)*.08; g=np.sqrt(np.mean(S[abs(S)>.02*abs(S).max()]**2))/.08; S=np.roll(S,-alinha(S,R,sr)); k=dict(fs=sr,nperseg=1536,noverlap=1152); A=stft(al(S),**k)[2]; B=stft(al(R),**k)[2]
    M=(np.abs(A)+1e-7)**(1-forca)*np.minimum(np.abs(B)+1e-7,np.abs(A)*8+1e-5)**forca; return istft(M*np.exp(1j*np.angle(A if forca<.6 else B)),**k)[1][:len(S)].astype(np.float32)*g
if __name__=='__main__':
    if len(sys.argv)<6: sys.exit(__doc__)
    S,sr=sf.read(sys.argv[1],dtype='float32'); R,s2=sf.read(sys.argv[2],dtype='float32'); assert sr==s2; n=min(len(S),len(R)); S,R=S[:n],R[:n]; a,b=int(float(sys.argv[4])*sr),min(n,int(float(sys.argv[5])*sr)); y=junta(S[a:b],R[a:b],float(sys.argv[6]) if len(sys.argv)>6 else .35,sr)
    r=np.minimum(1,np.minimum(np.arange(b-a),np.arange(b-a)[::-1])/(.02*sr)); S[a:b]=S[a:b]*(1-r)+y*r; sf.write(sys.argv[3],S,sr)
