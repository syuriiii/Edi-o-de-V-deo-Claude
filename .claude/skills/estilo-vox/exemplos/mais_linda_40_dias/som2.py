import json, subprocess, os, numpy as np, soundfile as sf
from scipy.signal import fftconvolve
from roteiro2 import novo, DUR
S='/home/user/Edi-o-de-V-deo-Claude/.claude/skills/efeitos-sonoros/biblioteca/'; os.makedirs('sons2',exist_ok=True)
# voz: corpo e brilho leves + ambiência de sala pequena
subprocess.run(['ffmpeg','-v','error','-y','-i','voz_nova_orig.wav','-af','aresample=48000:resampler=soxr,highpass=f=75,equalizer=f=220:t=q:w=1:g=1.2,equalizer=f=350:t=q:w=1.2:g=-1.5,equalizer=f=4200:t=q:w=1:g=1.5,acompressor=threshold=-20dB:ratio=2:attack=12:release=160','-ac','1','voz_eq.wav'],check=True)
v,sr=sf.read('voz_eq.wav'); r=np.random.RandomState(7); n=int(.55*sr); t=np.arange(n)/sr; v=np.concatenate([v,np.zeros(n)])
out=[]
for c in range(2):
    ir=r.randn(n)*10**(-3*t/.42); ir[:int(.014*sr)]=0
    F=np.fft.rfft(ir); f=np.fft.rfftfreq(n,1/sr); F*=1/(1+(f/5000)**2)*(f/(f+250)); ir=np.fft.irfft(F,n); ir/=np.sqrt((ir**2).sum())
    out.append(v+fftconvolve(v,ir)[:len(v)]*10**(-17/20))
sf.write('voz2.wav',np.stack(out,1)*.7,sr)
def corta(src,ini,dur,nome,fi=.02,fo=.15):
    subprocess.run(['ffmpeg','-v','error','-y','-ss',str(ini),'-t',str(dur),'-i',S+src,'-af',f'afade=t=in:d={fi},afade=t=out:st={dur-fo}:d={fo}','-ar','48000','sons2/'+nome],check=True); return 'sons2/'+nome
def porta():   # armário de verdade abrindo (freesound 402141, CC0)
    subprocess.run(['ffmpeg','-v','error','-y','-i','som/baixados/402141.wav','-af','highpass=f=90,afade=t=out:st=1.0:d=0.5','-ar','48000','sons2/porta.wav'],check=True); return 'sons2/porta.wav'
VIRA=novo(13.88)
subprocess.run(['ffmpeg','-v','error','-y','-ss',str(73.0-VIRA-.02),'-t',str(DUR+3.5),'-i','trilha/dreaming_big_31.mp3','-ar','48000','musica2.wav'],check=True)
j=json.load(open('mix.json')); sons=[]
for t,s,db in j['sons']:
    if s=='click.mp3' and 8.7<t<10: continue            # calendário agora é caneta no papel
    if abs(t-8.32)<.01 or abs(t-4.62)<.01 or abs(t-12.2)<.01: continue   # viram papel, porta e sinos
    sons.append([round(novo(t),3),s,db])
E=lambda t,f,db: sons.append([round(t,3),f,db])
E(novo(4.55),porta(),-13)
E(novo(5.5),corta('suspense/coracao_1.ogg',0,6.0,'coracao.wav',fi=.3,fo=1.2),-15)
E(novo(8.36)-.1,corta('transicao/papel_rasga_2.ogg',.7,1.3,'rasga.wav'),-12)
E(novo(8.75),corta('foley/escrita_2.ogg',.6,1.9,'caneta.wav',fo=.4),-17)
E(novo(12.12)-.2,corta('emocional/brilho_1.ogg',1.6,5.0,'sinos.wav',fi=.1,fo=2),-15)
E(VIRA-2.95,corta('riser/organica_1.ogg',0,3.0,'sobe.wav',fo=.05),-15)
E(VIRA,corta('impacto/boom_2.ogg',0,3.0,'boom.wav',fi=.001,fo=1.5),-12)
E(novo(17.05),corta('transicao/pagina_1.ogg',3.5,1.2,'pagina.wav',fo=.4),-17)
json.dump(dict(dur=round(DUR+3.5,3),voz='voz2.wav',voz_ini=.3,musica='musica2.wav',musica_abaixo_db=7.5,sons=sorted(sons)),open('mix2.json','w'),indent=0)
print('DUR',DUR,'virada',VIRA)
