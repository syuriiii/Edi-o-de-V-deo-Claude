"""Verbatim (acoustic CTC) transcription with word timestamps. Unlike Whisper it does not
smooth disfluencies, so repeated words / restarts ("foi usando, foi usando") show up."""
import os as _os
SKILL = _os.path.dirname(_os.path.abspath(__file__))
PROJ = _os.environ.get('FENIX_PROJ', _os.path.expanduser('~/projetos/fenix'))
import sys, json, subprocess
import numpy as np, torch
from transformers import Wav2Vec2ForCTC, Wav2Vec2Processor

MID = 'jonatasgrosman/wav2vec2-large-xlsr-53-portuguese'
torch.set_num_threads(4)
proc = Wav2Vec2Processor.from_pretrained(MID, cache_dir='/home/user/models')
model = Wav2Vec2ForCTC.from_pretrained(MID, cache_dir='/home/user/models').eval()

def load(path):
    return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-ac', '1', '-ar', '16000', '-f', 'f32le', '-'],
                                        capture_output=True).stdout, np.float32)

def words_in(audio, a, b):
    seg = audio[int(a * 16000):int(b * 16000)]
    if len(seg) < 3200: return []
    inp = proc(seg, sampling_rate=16000, return_tensors='pt')
    with torch.no_grad(): logits = model(inp.input_values).logits[0]
    ids = logits.argmax(-1).numpy()
    tok = proc.tokenizer; blank = tok.pad_token_id; delim = tok.word_delimiter_token_id if hasattr(tok, 'word_delimiter_token_id') else None
    stride = len(seg) / 16000 / len(ids)
    words, cur, cs, ce, prev = [], '', None, None, None
    for i, t in enumerate(ids):
        if t == prev:
            if t not in (blank, delim) and cur: ce = i
            continue
        prev = t
        if t == blank: continue
        ch = tok.convert_ids_to_tokens(int(t))
        if ch == '|' or t == delim:
            if cur: words.append((cur, a + cs * stride, a + (ce + 1) * stride)); cur = ''
            continue
        if not cur: cs = i
        cur += ch; ce = i
    if cur: words.append((cur, a + cs * stride, a + (ce + 1) * stride))
    return [{'w': w, 's': round(s, 3), 'e': round(e, 3)} for w, s, e in words]

if __name__ == '__main__':
    path, phrases_json, out = sys.argv[1:4]
    audio = load(path); rows = json.load(open(phrases_json)); res = []
    for r in rows:
        ws = words_in(audio, max(0, r['a'] - 0.05), r['b'] + 0.08)
        res.append({'k': r['k'], 'a': r['a'], 'b': r['b'], 'whisper': r['text'], 'verbatim': ws})
        print(f"{r['k']:3d} {r['a']:6.2f}-{r['b']:6.2f} | {' '.join(w['w'] for w in ws)}")
    json.dump(res, open(out, 'w'), ensure_ascii=False, indent=1)
