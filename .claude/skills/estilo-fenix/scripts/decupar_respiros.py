# Decupagem v4: tira toda pausa/respiro > ~0,13 s e os erros, sem encostar no começo/fim das palavras.
import json, subprocess, numpy as np
P=json.load(open('tools/phrases.json'))
a=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i','aud/voz.mov','-ac','1','-ar','16000','-f','f32le','-'],capture_output=True).stdout,np.float32)
H=160;n=len(a)//H;e=20*np.log10(np.sqrt((a[:n*H].reshape(n,H)**2).mean(1))+1e-9)
ph=[(p['a'],p['b']) for p in P if p['i']!=4]          # frase 4 = o "é" depois do gancho
def ext_end(b):
    k=int(round(b*100)); j=k
    while j<n-1 and e[j]>-42 and j-k<8: j+=1
    return j/100
def ext_start(s):
    k=int(round(s*100)); j=k
    while j>0 and e[j-1]>-42 and k-j<8: j-=1
    return j/100
cuts=[]
for (a0,b0),(a1,b1) in zip(ph,ph[1:]):
    c0=ext_end(b0)+0.04; c1=ext_start(a1)-0.04
    if c1-c0>=0.067: cuts.append([round(c0,3),round(c1,3)])
# erros (conferidos com wav2vec + Whisper isolado)
MAN=[[3.47,3.79],[4.61,5.01],[14.79,15.76]]   # "é" após o gancho | "de mil" (d→d, tropeço) | "você é a porra toda"  (conferido em 5 ms)
allc=sorted(cuts+MAN)
mg=[]
for c in allc:
    if mg and c[0]<=mg[-1][1]+0.07: mg[-1][1]=max(mg[-1][1],c[1])
    else: mg.append(list(c))
LS=(16.999,32.665)   # trecho que será lip-sync (sem corte visível): aceita cortes menores
mg=[c for c in mg if c[1]-c[0]>=(0.05 if LS[0]<c[0]<LS[1] else 0.10)]
segs=[];p=0.0
for x,y in mg: segs.append([round(p,3),round(x,3)]); p=y
segs.append([round(p,3),51.764])
o=0;M=[]
for a_,b_ in segs: M.append([a_,b_,round(o,4)]); o+=b_-a_
json.dump({'segs':M,'dur':o},open('tools/keep_v4.json','w'))
for x,y in mg: print(f"corta {x:6.3f}-{y:6.3f} ({y-x:.2f}s)  máx {e[int(x*100):int(y*100)].max():.0f} dB")
print('cortes',len(mg),'final',round(o,3),'s', round(o*30),'quadros')
