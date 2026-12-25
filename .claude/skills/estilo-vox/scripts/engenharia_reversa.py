"""Disseca um vídeo de referência (qualquer estilo). uso: engenharia_reversa.py ref.mp4 pasta_saida [--recorte L:A:X:Y]
Gera: geral.png (2 qps), detalhe_NN.png (6 qps, 3 s por folha), falas.txt (tempo de cada palavra), resumo.md (ficha técnica, cortes, loudness, cores).
--recorte: quando a animação está dentro de uma moldura (mockup de editor, celular), isola só a janela dela nas folhas de detalhe."""
import sys, subprocess, json, os, re, cv2, numpy as np
from concurrent.futures import ThreadPoolExecutor
v, out = sys.argv[1:3]; crop = f"crop={sys.argv[sys.argv.index('--recorte')+1]}," if '--recorte' in sys.argv else ''; os.makedirs(out, exist_ok=True)
sh = lambda *c: subprocess.run(c, capture_output=True, text=True)
inf = json.loads(sh('ffprobe', '-v', 'error', '-show_streams', '-show_format', '-of', 'json', v).stdout); vs = next(s for s in inf['streams'] if s['codec_type'] == 'video'); dur = float(inf['format']['duration'])
def folha(ini, d, fps, w, tile, nome, c):
    sh('ffmpeg', '-v', 'error', '-y', '-ss', str(ini), '-t', str(d), '-i', v, '-vf', f"{c}fps={fps},scale={w}:-2,drawtext=text='{ini}+%{{pts\\:flt}}':x=4:y=4:fontsize=18:fontcolor=yellow:box=1:boxcolor=black,tile={tile}", '-frames:v', '1', os.path.join(out, nome))
def falas():
    from faster_whisper import WhisperModel
    seg, i = WhisperModel('small', device='cpu', compute_type='int8').transcribe(v, word_timestamps=True)
    open(os.path.join(out, 'falas.txt'), 'w').write(f'idioma: {i.language}\n'+'\n'.join(' '.join(f'{w.word.strip()}@{w.start:.2f}' for w in s.words) for s in seg))
with ThreadPoolExecutor(3) as ex:
    J = [ex.submit(folha, 0, dur, 2, 216, f'10x{int(dur*2)//10+1}', 'geral.png', '')]+[ex.submit(folha, i*3, 3, 6, 340, '6x3', f'detalhe_{i:02d}.png', crop) for i in range(int(np.ceil(dur/3)))]
    if any(s['codec_type'] == 'audio' for s in inf['streams']): J.append(ex.submit(falas))
    [j.result() for j in J]
cap = cv2.VideoCapture(v); ant = None; mov = []; px = []; n = 0; fps = eval(vs['r_frame_rate'])
while True:
    ok, f = cap.read()
    if not ok: break
    g = cv2.resize(f, (90, 160)).astype('float32')
    if ant is not None: mov.append((n/fps, float(np.abs(g-ant).mean())))
    if n % 15 == 0: px.append(g.reshape(-1, 3))
    ant = g; n += 1
m = np.array([x[1] for x in mov]); lim = m.mean()+2.2*m.std(); pic = [mov[i][0] for i in range(1, len(m)-1) if m[i] > lim and m[i] >= m[i-1] and m[i] >= m[i+1]]
_, l, c = cv2.kmeans(np.concatenate(px), 8, None, (3, 20, 1), 2, cv2.KMEANS_PP_CENTERS); q = np.bincount(l.ravel(), minlength=8)/len(l)
lu = re.findall(r'I:\s+(-?[\d.]+) LUFS', sh('ffmpeg', '-hide_banner', '-nostats', '-i', v, '-af', 'ebur128', '-f', 'null', '-').stderr)
open(os.path.join(out, 'resumo.md'), 'w').write(f"# {os.path.basename(v)}\n- {vs['width']}x{vs['height']} · {fps:g} fps · {dur:.2f} s · {lu[-1] if lu else 'sem áudio'} LUFS\n- Picos de movimento (cortes/transições): {', '.join(f'{t:.2f}' for t in pic)}\n- Cores: {', '.join('#%02x%02x%02x %d%%' % (int(c[i][2]), int(c[i][1]), int(c[i][0]), q[i]*100) for i in np.argsort(-q))}\n")
print(open(os.path.join(out, 'resumo.md')).read())
