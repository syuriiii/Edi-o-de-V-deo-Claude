"""python3 voz.py ENTRADA.wav SAIDA.wav [ENTRADA2 SAIDA2 ...]"""
# voz ruim -> voz de filme: (demucs antes) + DeepFilterNet leve + EQ de presenca + compressor + nivel
import sys,numpy as np,soundfile as sf,torch,subprocess
import os; sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..','audio-profissional','scripts'))
import restaurar as r; from df.enhance import enhance,init_df
torch.set_num_threads(3); m,st,_=init_df(r._df_dir(),log_level='ERROR')
for e,s in zip(sys.argv[1::2],sys.argv[2::2]):
    y,_=sf.read(e,dtype='float32'); y=y if y.ndim==1 else y.mean(1)
    z=enhance(m,st,torch.from_numpy(y.copy())[None],pad=True)[0].numpy(); n=min(len(y),len(z)); sf.write('/tmp/_l.wav',.6*z[:n]+.4*y[:n],48000)
    subprocess.run(['ffmpeg','-v','error','-y','-i','/tmp/_l.wav','-af','highpass=f=85,equalizer=f=280:t=q:w=1:g=-3,equalizer=f=3200:t=q:w=0.9:g=4,treble=g=4:f=7500,deesser=i=0.35,acompressor=threshold=-22dB:ratio=3:attack=8:release=140:makeup=2,loudnorm=I=-16:TP=-2:LRA=7','-ar','48000','-ac','1',s],check=True)
