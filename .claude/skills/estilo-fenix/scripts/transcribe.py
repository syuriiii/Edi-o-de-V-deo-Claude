import os as _os
SKILL = _os.path.dirname(_os.path.abspath(__file__))
PROJ = _os.environ.get('FENIX_PROJ', _os.path.expanduser('~/projetos/fenix'))
import sys, json, os, glob, subprocess
import numpy as np
from faster_whisper import WhisperModel
m = WhisperModel('large-v3-turbo', device='cpu', compute_type='int8', download_root='/home/user/models', cpu_threads=4)
files = sys.argv[1:]
for f in files:
    name = os.path.splitext(os.path.basename(f))[0]
    out = f'{PROJ}/trans/{name}.json'
    if os.path.exists(out): continue
    audio = np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-ac','1','-ar','16000','-f','f32le','-'],capture_output=True,check=True).stdout, np.float32)
    segs, info = m.transcribe(audio, language='pt', word_timestamps=True, vad_filter=False, beam_size=5,
                              condition_on_previous_text=False)
    data = []
    for s in segs:
        data.append({'start': s.start, 'end': s.end, 'text': s.text,
                     'words': [{'w': w.word, 's': w.start, 'e': w.end, 'p': w.probability} for w in s.words]})
    json.dump(data, open(out, 'w'), ensure_ascii=False, indent=1)
    print('done', name, flush=True)
