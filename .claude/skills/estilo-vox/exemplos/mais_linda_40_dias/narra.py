import sys,json,numpy as np,soundfile as sf,os
from kokoro_onnx import Kokoro
k=Kokoro(os.path.expanduser('~/.cache/kokoro/kokoro-v1.0.onnx'),os.path.expanduser('~/.cache/kokoro/voices-v1.0.bin'))
o=[];t=0
for f,g in json.load(open('frases.json')):
    a,sr=k.create(f,voice=os.environ.get('VOZ','pf_dora'),speed=float(os.environ.get('VEL','1.0')),lang='pt-br')
    z=np.where(abs(a)>.012)[0];a=a[max(0,z[0]-400):z[-1]+2400].copy();a[-600:]*=np.linspace(1,0,600)
    print(f'{t:6.2f}-{t+len(a)/sr:6.2f} {f}');o+=[a,np.zeros(int(g*sr),'float32')];t+=len(a)/sr+g
x=np.concatenate(o);sf.write('voz.wav',x/abs(x).max()*.9,sr);print(t)
