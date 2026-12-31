#!/usr/bin/env python3
"""Fala ruim (celular longe, salao, som de igreja) -> fala limpa, sem perder palavra.

  python3 voz_maxima.py GRAVACAO.wav PASTA [--de 6 --ate 18.2] [--texto "o que ele fala"]

Rode na gravacao INTEIRA (o Sidon precisa de contexto); --de/--ate so escolhem o trecho medido.
1. limpa de 5 jeitos (bruto, sem musica, DeepFilter, sem musica + DeepFilter, sem musica + MossFormer2)
2. reconstroi cada um com o Sidon (reconstruir.py)
3. da nota de voz (DNSMOS, 1 a 5) e transcreve cada um; com --texto, mostra quantas palavras bateram
Escolha frase a frase: palavras certas primeiro, nota depois. As saidas *_sid.wav tem o mesmo timbre e o mesmo tempo do bruto,
entao da para emendar a frase de uma com a de outra no silencio. Palavra que nenhuma acerta: junta.py (devolve a vogal da voz real).
"""
import argparse,difflib,os,re,subprocess,sys,urllib.request
import numpy as np,soundfile as sf
K=os.path.dirname(os.path.abspath(__file__)); C=os.path.expanduser('~/.cache/voz_maxima'); os.makedirs(C,exist_ok=True)
VM=os.path.expanduser('~/.venvs/moss')
def ff(f,sr,a=0,b=None): return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-ss',str(a),'-i',f,*(['-t',str(b-a)] if b else []),'-ac','1','-ar',str(sr),'-f','f32le','-'],capture_output=True,check=True).stdout,np.float32).copy()
def nota(f,a,b,_s=[]):
    import onnxruntime as o
    m=f'{C}/dnsmos.onnx'
    if not os.path.exists(m): urllib.request.urlretrieve('https://raw.githubusercontent.com/microsoft/DNS-Challenge/master/DNSMOS/DNSMOS/sig_bak_ovr.onnx',m)
    if not _s: _s.append(o.InferenceSession(m,providers=['CPUExecutionProvider']))
    x=ff(f,16000,a,b); x=x/(abs(x).max()+1e-9)*.7; N=144160
    while len(x)<N: x=np.r_[x,x]
    v=np.mean([_s[0].run(None,{'input_1':x[i:i+N][None]})[0][0] for i in range(0,len(x)-N+1,16000)],0)
    return [float(np.polyval(c,k)) for c,k in zip(([-0.08397278,1.22083953,0.0052439],[-0.13166888,1.60915514,-0.39604546],[-0.06766283,1.11546468,0.04602535]),v)]
MOSS='''import os,sys,numpy as np,soundfile as sf
os.makedirs(os.path.expanduser('~/.cache/clearvoice'),exist_ok=True); os.chdir(os.path.expanduser('~/.cache/clearvoice'))
from clearvoice import ClearVoice
y=ClearVoice(task='speech_enhancement',model_names=['MossFormer2_SE_48K'])(input_path=sys.argv[1],online_write=False)
sf.write(sys.argv[2],np.asarray(y,np.float32).squeeze(),48000)'''
def moss(e,s):   # venv proprio: o clearvoice briga com o numpy do sistema
    if not os.path.exists(VM+'/ok'):
        subprocess.run([sys.executable,'-m','venv','--system-site-packages',VM],check=True); P=VM+'/bin/pip'
        subprocess.run([P,'-q','install','--no-deps','clearvoice'],check=True); subprocess.run([P,'-q','install','yamlargparse','rotary_embedding_torch','torchinfo','pydub','python_speech_features','gdown','librosa'],check=True); open(VM+'/ok','w').close()
    subprocess.run([VM+'/bin/python','-W','ignore','-c',MOSS,os.path.abspath(e),os.path.abspath(s)],check=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
def main():
    p=argparse.ArgumentParser(); p.add_argument('entrada'); p.add_argument('pasta'); p.add_argument('--de',type=float,default=0); p.add_argument('--ate',type=float); p.add_argument('--texto',default=''); a=p.parse_args()
    sys.path.insert(0,K); import torch,restaurar as r; from df.enhance import enhance,init_df
    os.makedirs(a.pasta,exist_ok=True); f=lambda n:f'{a.pasta}/{n}.wav'; y=ff(a.entrada,48000); sf.write(f('bruto'),y,48000)
    subprocess.run([sys.executable,K+'/separar_musica.py',f('bruto'),'--saida',a.pasta+'/sep'],check=True); d=ff(a.pasta+'/sep/voz.wav',48000)[:len(y)]; sf.write(f('sep'),d,48000)
    m,st,_=init_df(r._df_dir(),log_level='ERROR'); torch.set_num_threads(4)
    for n,x in(('df',y),('sepdf',d)): sf.write(f(n),enhance(m,st,torch.from_numpy(x.copy())[None],pad=True)[0].numpy()[:len(x)],48000)
    moss(f('sep'),f('sepmoss')); L=['bruto','sep','df','sepdf','sepmoss']
    subprocess.run([sys.executable,K+'/reconstruir.py',*[z for n in L for z in(f(n),f(n+'_sid'))]],check=True)
    from faster_whisper import WhisperModel
    w=WhisperModel('large-v3-turbo',device='cpu',compute_type='int8'); pal=lambda s:re.findall(r'\w+',s.lower()); alvo=pal(a.texto)
    for n in ['bruto','sepdf','sepmoss']+[k+'_sid' for k in L]:
        x=ff(f(n),16000,a.de,a.ate); t=' '.join(s.text.strip() for s in w.transcribe(x/(abs(x).max()+1e-9)*.8,language='pt')[0]); q=nota(f(n),a.de,a.ate); ok=sum(b.size for b in difflib.SequenceMatcher(None,alvo,pal(t),autojunk=False).get_matching_blocks())
        print(f"{n:12s} voz {q[0]:.1f} fundo {q[1]:.1f} geral {q[2]:.1f}"+(f"  palavras {ok}/{len(alvo)}" if alvo else '')+f"  | {t}",flush=True)
if __name__=='__main__': main()
