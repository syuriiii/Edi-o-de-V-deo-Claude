"""Phrase-level analysis for decoupage: split raw clip into speech phrases on micro-pauses,
transcribe each phrase in isolation (so false starts / restarts are NOT smoothed away),
flag likely errors, and dump a table for manual review."""
import os as _os
SKILL = _os.path.dirname(_os.path.abspath(__file__))
PROJ = _os.environ.get('FENIX_PROJ', _os.path.expanduser('~/projetos/fenix'))
import sys, json, subprocess, re, unicodedata
import numpy as np
sys.path.insert(0, SKILL)
from env import env
from faster_whisper import WhisperModel

FR = 0.02
def norm(s):
    s = unicodedata.normalize('NFKD', s.lower()); s = ''.join(c for c in s if not unicodedata.combining(c))
    return re.findall(r'[a-z0-9]+', s)

def phrases(path, thr=-42, min_gap=0.10):
    e = env(path); sp = e >= thr; n = len(e)
    segs = []; i = 0
    while i < n:
        if sp[i]:
            j = i
            while j < n and sp[j]: j += 1
            segs.append([i * FR, j * FR]); i = j
        else: i += 1
    out = []
    for a, b in segs:
        if out and a - out[-1][1] < min_gap: out[-1][1] = b
        else: out.append([a, b])
    return [p for p in out if p[1] - p[0] >= 0.08], e

def main(path, name, model):
    ph, e = phrases(path)
    au = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-ac', '1', '-ar', '16000', '-f', 'f32le', '-'],
                                      capture_output=True).stdout, np.float32)
    rows = []
    for k, (a, b) in enumerate(ph):
        txt, words = '', []
        if b - a >= 0.2:
            seg = au[int(max(0, a - 0.05) * 16000):int((b + 0.05) * 16000)]
            seg = np.concatenate([np.zeros(4000, np.float32), seg, np.zeros(4000, np.float32)])
            ss, _ = model.transcribe(seg, language='pt', beam_size=5, condition_on_previous_text=False,
                                     word_timestamps=True, vad_filter=False)
            for s in ss:
                for w in s.words:
                    if w.probability > 0.15:
                        words.append({'w': w.word.strip(), 's': round(a - 0.05 + w.start - 0.25, 3),
                                      'e': round(a - 0.05 + w.end - 0.25, 3), 'p': round(w.probability, 2)})
            txt = ' '.join(w['w'] for w in words)
        lvl = float(np.percentile(e[int(a / FR):max(int(a / FR) + 1, int(b / FR))], 90))
        rows.append({'k': k, 'a': round(a, 2), 'b': round(b, 2), 'lvl': round(lvl, 1), 'text': txt, 'words': words})
    # automatic flags
    for i, r in enumerate(rows):
        f = []
        t = norm(r['text'])
        if not t: f.append('SEM-FALA')
        nxt = next((x for x in rows[i + 1:i + 3] if norm(x['text'])), None)
        if t and nxt:
            n2 = norm(nxt['text'])
            k = 0
            while k < min(len(t), len(n2)) and t[k] == n2[k]: k += 1
            if k >= 2 or (k >= 1 and len(t) <= 2): f.append(f'RECOMECO?({k})')
            else:
                win = set(n2[:len(t) + 3]); ov = sum(1 for x in t if x in win) / len(t)
                if ov >= 0.6 and len(t) >= 2: f.append(f'REFORMULA?({ov:.0%})')
            if r['text'].rstrip().endswith('...'): f.append('TRUNCADA')
            tail = t[-3:]
            if len(t) >= 2 and ' '.join(tail[-2:]) in ' '.join(n2[:4]): f.append('REPETE-FIM?')
        for j in range(len(t) - 1):
            for L in (1, 2, 3):
                if j + 2 * L <= len(t) and t[j:j + L] == t[j + L:j + 2 * L] and len(''.join(t[j:j+L])) > 1:
                    f.append(f'GAGUEIRA?({" ".join(t[j:j+L])})')
        if r['words'] and min(w['p'] for w in r['words']) < 0.4: f.append('BAIXA-CONF')
        r['flags'] = sorted(set(f))
    json.dump(rows, open(f'{PROJ}/analysis/{name}.json', 'w'), ensure_ascii=False, indent=1)
    prev = 0
    for r in rows:
        print(f"{r['k']:3d} {r['a']:6.2f}-{r['b']:6.2f} gap{r['a'] - prev:5.2f} {r['lvl']:6.1f}dB | {r['text']}"
              + (f"   <<{','.join(r['flags'])}" if r['flags'] else ''))
        prev = r['b']

if __name__ == '__main__':
    m = WhisperModel('large-v3-turbo', device='cpu', compute_type='int8', download_root='/home/user/models')
    for p in sys.argv[1:]:
        name = p.split('/')[-1][:-4]; print('=====', name); main(p, name, m)
