# nivel.py: voz x trilha+efeitos por cena da fase nova (dB RMS)
import json,sys,numpy as np,soundfile as sf
R='/root/projetos/retro-fju/remotion/';M=json.load(open(R+'out/mix.json'));x,sr=sf.read(R+sys.argv[1]);x=x.mean(1);C=json.load(open(R+'out/cenas.json'))
db=lambda y:round(20*np.log10(np.sqrt((y**2).mean())+1e-6),1)
for n,a,b in C:
    if int(sys.argv[2])<=a<int(sys.argv[3]):print(n,db(x[a*1600:b*1600]),end=' | ')
print();print([m for m in M['mus'] if m['em']>4000],[v for v in M['voz'] if v['em']>4200][:4],'pico',abs(x).max())
