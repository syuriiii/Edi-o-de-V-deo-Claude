"""Final retake check on a cut clip: verbatim CTC transcript + fuzzy detection of repeated
words / n-grams close together (restarts, stutters) and leftover long pauses."""
import os as _os
SKILL = _os.path.dirname(_os.path.abspath(__file__))
PROJ = _os.environ.get('FENIX_PROJ', _os.path.expanduser('~/projetos/fenix'))
import sys, json, runpy, difflib, re, unicodedata
sys.argv, args = ['x'], sys.argv[1:]
V = runpy.run_path(_os.path.join(SKILL, 'verbatim.py'), run_name='lib')
sys.path.insert(0, SKILL)
from analyze import phrases

def n(w):
    w = unicodedata.normalize('NFKD', w.lower()); return ''.join(c for c in w if c.isalnum())
def sim(a, b): return difflib.SequenceMatcher(None, n(a), n(b)).ratio()
STOP = {'e', 'o', 'a', 'de', 'que', 'um', 'uma', 'pra', 'para', 'se', 'eu', 'no', 'na', 'do', 'da', 'os', 'as', 'em', 'por'}

def check(path):
    audio = V['load'](path); ph, _ = phrases(path, thr=-42, min_gap=0.10)
    ws = []
    for a, b in ph: ws += V['words_in'](audio, max(0, a - 0.05), b + 0.08)
    issues = []
    for i in range(len(ws)):
        for L in (3, 2, 1):
            for j in range(i + L, min(len(ws) - L + 1, i + L + 4)):
                A = [w['w'] for w in ws[i:i + L]]; B = [w['w'] for w in ws[j:j + L]]
                if L == 1 and (n(A[0]) in STOP or len(n(A[0])) < 4): continue
                if all(sim(x, y) >= 0.75 for x, y in zip(A, B)) and ws[j]['s'] - ws[i]['s'] < 3.0:
                    issues.append((ws[i]['s'], ws[j]['s'], ' '.join(A), ' '.join(w['w'] for w in ws[i:j + L])))
    gaps = [(round(ph[k][1], 2), round(ph[k + 1][0] - ph[k][1], 2)) for k in range(len(ph) - 1) if ph[k + 1][0] - ph[k][1] > 0.2]
    seen = set(); out = []
    for s, e, rep, ctx in issues:
        key = round(s, 1)
        if key in seen: continue
        seen.add(key); out.append(f'  REPETIÇÃO? {s:6.2f}s  "{rep}"  em: {ctx}')
    return ' '.join(w['w'] for w in ws), out, gaps

if __name__ == '__main__':
    for p in args:
        txt, iss, gaps = check(p)
        print('=====', p.split('/')[-1]); print('  ', txt)
        for x in iss: print(x)
        if gaps: print('  PAUSAS > 0.2s:', gaps)
        if not iss and not gaps: print('  OK — sem repetição, sem pausa longa')
