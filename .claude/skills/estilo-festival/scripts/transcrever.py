"""python3 transcrever.py <audio...>  -> texto com o tempo de cada palavra e a confianca"""
import sys
from faster_whisper import WhisperModel
m=WhisperModel('large-v3-turbo',device='cpu',compute_type='int8',cpu_threads=3)
for f in sys.argv[1:]:
    print('=====',f)
    for g in m.transcribe(f,language='pt',word_timestamps=True,condition_on_previous_text=False)[0]:
        print('##',g.text,'|',' '.join(f'{w.word.strip()}[{w.start:.2f}-{w.end:.2f};{w.probability:.2f}]' for w in g.words))
