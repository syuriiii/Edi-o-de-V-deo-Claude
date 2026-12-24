"""Transcreve a fala com tempo por palavra (Whisper large-v3, CPU int8).
Uso: python3 transcrever.py <projeto>   ->  <projeto>/trabalho/palavras.json
Espera <projeto>/bruto.mp4."""
import sys,os,json,subprocess,numpy as np
from faster_whisper import WhisperModel
P=sys.argv[1]; T=os.path.join(P,"trabalho"); os.makedirs(T,exist_ok=True)
wav=os.path.join(T,"audio.wav")
subprocess.run(["ffmpeg","-v","error","-y","-i",os.path.join(P,"bruto.mp4"),"-ac","1","-ar","16000","-f","s16le",wav],check=True)
a=np.fromfile(wav,np.int16).astype(np.float32)/32768   # passa o áudio já decodificado (evita bug do av.open)
m=WhisperModel("large-v3",device="cpu",compute_type="int8",cpu_threads=os.cpu_count() or 4)
segs,_=m.transcribe(a,language="pt",word_timestamps=True,vad_filter=True,beam_size=5)
out=[]
for s in segs:
    out.append({"start":s.start,"end":s.end,"text":s.text,"words":[{"w":w.word,"s":w.start,"e":w.end} for w in s.words]})
    print(f"[{s.start:6.2f}-{s.end:6.2f}] {s.text}",flush=True)
json.dump(out,open(os.path.join(T,"palavras.json"),"w"),ensure_ascii=False,indent=1)
