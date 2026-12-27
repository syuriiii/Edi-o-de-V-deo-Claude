import json,wave,numpy as np,subprocess
R='/root/projetos/retro-fju/remotion/';m=json.load(open(R+'out/mix.json'));S=16000;o=np.zeros(int(m['T']/30*S)+S,np.float32)
for v in m['voz']:
    a=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f"{R}public/voz/{v['b']}.wav",'-ac','1','-ar',str(S),'-f','f32le','-'],capture_output=True).stdout,np.float32)
    p=a[int(v['de']/30*S):int(v['ate']/30*S)];i=int(v['em']/30*S);o[i:i+len(p)]+=p
from faster_whisper import WhisperModel
import sys
w=WhisperModel(sys.argv[1] if len(sys.argv)>1 else 'medium',device='cpu',compute_type='int8',cpu_threads=4)
P=[]
# blocos contiguos
B=[]
for v in m['voz']:
    a,b=v['em']/30,(v['em']+v['ate']-v['de'])/30
    if B and a-B[-1][1]<.05:B[-1][1]=b
    else:B.append([a,b])
for a,b in B:
    s,_=w.transcribe(o[int(a*S):int(b*S)],language='pt',word_timestamps=True,beam_size=5,condition_on_previous_text=False,initial_prompt='Retrospectiva FJU. Yuri, Virginia, Luau, Mega Dance, Mega Help, FJU Sunset, FJU Night, society.')
    for x in s:
        for k in x.words:P.append([round(a+k.start,2),round(a+k.end,2),k.word.strip()])
    print(round(a,1),round(b,1),' '.join(f"{p[2]}@{p[0]}" for p in P if p[0]>=a-.01),flush=True)
json.dump(P,open('pal.json','w'),ensure_ascii=False)
