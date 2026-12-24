#!/usr/bin/env python3
"""Tratamento abafou palavra (conferir_voz.py avisou)? Troca a fala inteira pela versão DeepFilterNet (audio/voz_df.wav), nivelada com o resto.
Uso: remendar_voz.py <projeto> <ini> <fim> (tempos do decupado, do começo ao fim do clipe) → depois preparar_remotion.sh de novo. Precisa de: pip install soundfile"""
import sys,subprocess,numpy as np,soundfile as sf,shutil,os
P=sys.argv[1].rstrip("/")+"/audio/";a,b=float(sys.argv[2]),float(sys.argv[3])
if not os.path.exists(P+"voz_tratada_orig.wav"): shutil.copy(P+"voz_tratada.wav",P+"voz_tratada_orig.wav")
x,sr=sf.read(P+"voz_tratada.wav",always_2d=True)
subprocess.run(["ffmpeg","-v","error","-y","-ss",str(a),"-t",str(b-a),"-i",P+"voz_df.wav","-af",f"highpass=f=80,volume=14dB,acompressor=threshold=-22dB:ratio=3:attack=5:release=80,aresample={sr}","-ac",str(x.shape[1]),P+"remendo.wav"],check=True)
y,_=sf.read(P+"remendo.wav",always_2d=True);i=int(a*sr);n=min(len(y),len(x)-i);y=y[:n]
f=lambda z:np.array([np.sqrt((z[k:k+sr//50]**2).mean()) for k in range(0,len(z)-sr//50,sr//50)])
al=np.percentile(f(x),85);y=y*al/np.percentile(f(y),85);y=np.tanh(y/.8)*.8 if abs(y).max()>.8 else y
e=int(.01*sr);w=np.ones(n);w[:e]=np.linspace(0,1,e);w[-e:]=np.linspace(1,0,e);w=w[:,None]
x[i:i+n]=x[i:i+n]*(1-w)+y*w;sf.write(P+"voz_tratada.wav",x,sr,subtype="PCM_24");print("remendado",a,b,"pico",abs(y).max().round(2))
