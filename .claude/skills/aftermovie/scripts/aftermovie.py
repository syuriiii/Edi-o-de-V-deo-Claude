#!/usr/bin/env python3
"""Aftermovie 9:16 no ritmo da música: "deu a batida forte, trocou o take".

Um comando, várias etapas; tudo lê/grava na pasta do projeto (fora do repo) e no arquivo aftermovie.json.
  A=.claude/skills/aftermovie/scripts/aftermovie.py ; P=~/projetos/<nome>
  python3 $A musica    --projeto $P [--sugerir-emenda 80]   -> trabalho/batidas.txt (F01.. = batidas fortes)
  python3 $A catalogo  --projeto $P [--fala]                -> catalogo.md + catalogo/pagNN.jpg (folhas com tempo)
  python3 $A falas     --projeto $P --arqs IMG_1,IMG_2      -> falas/falas.txt (frases com tempo), voz limpa
  python3 $A tudo      --projeto $P                         -> rostos, takes, transições, legendas, mix, final, QA
  python3 $A quadros   --projeto $P --em 9.5,28.03 [--cortes]  -> qa/quadros.png para olhar
Etapas avulsas: rostos, render [k ...], transicoes, legendas, logo, mix, compor, qa.
Leia só: trabalho/batidas.txt, catalogo.md, falas/falas.txt, trabalho/limites.txt, qa/qa.md e as imagens pedidas.
"""
import os, sys
VENV = '/root/venv-aftermovie'
if sys.prefix != VENV and os.path.exists(f'{VENV}/bin/python') and not os.environ.get('AFTER_SEM_VENV'):
    os.execv(f'{VENV}/bin/python', [f'{VENV}/bin/python', os.path.abspath(__file__)] + sys.argv[1:])
import argparse, json, glob, hashlib, re, shutil, subprocess, concurrent.futures as cf
import numpy as np

SKILL = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REPO = os.path.abspath(os.path.join(SKILL, '..', '..', '..'))
INGRID = os.path.join(REPO, '.claude', 'skills', 'estilo-ingrid-villarraso')
FONTES = os.path.join(INGRID, 'fontes')
PY_SISTEMA = os.environ.get('AFTER_PY_SISTEMA') or ('/usr/local/bin/python3' if os.path.exists('/usr/local/bin/python3') else 'python3')
HLG = ("setparams=color_primaries=bt2020:color_trc=arib-std-b67:colorspace=bt2020nc:range=tv,zscale=t=linear:npl=100,"
       "format=gbrpf32le,zscale=p=bt709,tonemap=tonemap=hable:desat=0,zscale=t=bt709:m=bt709:r=tv")
PQ = ("setparams=color_primaries=bt2020:color_trc=smpte2084:colorspace=bt2020nc:range=tv,zscale=t=linear:npl=100,"
      "format=gbrpf32le,zscale=p=bt709,tonemap=tonemap=hable:desat=0,zscale=t=bt709:m=bt709:r=tv")
VIDEO_EXT = ('.mov', '.mp4', '.m4v')


def run(cmd, **k):
    return subprocess.run(cmd, capture_output=True, text=True, **k)


def sh_ok(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode: raise SystemExit(f"ERRO: {' '.join(map(str, cmd[:6]))}...\n{r.stderr[-800:]}")
    return r


def probe(f, entries, stream=True):
    a = ['ffprobe', '-v', 'error'] + (['-select_streams', 'v:0'] if stream else []) + ['-show_entries', entries, '-of', 'json', f]
    return json.loads(run(a).stdout or '{}')


def db(x):
    return 20 * np.log10(np.sqrt(np.mean(np.square(x))) + 1e-12)


# ----------------------------------------------------------------------------------------------- projeto
class Proj:
    def __init__(s, d):
        s.d = os.path.abspath(os.path.expanduser(d))
        for sub in ('trabalho', 'takes', 'qa', 'final', 'audio', 'falas', 'legendas', 'catalogo', 'motion'):
            os.makedirs(s.p(sub), exist_ok=True)
        cf_ = s.p('aftermovie.json')
        s.cfg = json.load(open(cf_)) if os.path.exists(cf_) else {}
        s.fps = s.cfg.get('fps', 30); s.W = s.cfg.get('largura', 1080); s.H = s.cfg.get('altura', 1920)
        s._beats = None

    def p(s, *a):
        return os.path.join(s.d, *a)

    @property
    def dur(s):
        return float(s.tempo(s.cfg['duracao']))

    @property
    def beats(s):
        if s._beats is None:
            f = s.p('trabalho', 'beats.json')
            if not os.path.exists(f): raise SystemExit('rode primeiro: musica')
            s._beats = json.load(open(f))
        return s._beats

    def q(s, t):                       # quantiza no quadro
        return round(float(t) * s.fps) / s.fps

    def tempo(s, x):
        """número | 'F7' (7ª batida forte, quadro refinado) | 'B12' (batida da grade) | 'E1' (emenda) [+/-seg]"""
        if isinstance(x, (int, float)): return s.q(x)
        m = re.fullmatch(r'\s*([FBE])(\d+)\s*([+-]\s*[\d.]+)?\s*', str(x))
        if not m: raise SystemExit(f'tempo inválido: {x!r}')
        lista = {'F': 'fortes', 'B': 'grade', 'E': 'emendas_video'}[m.group(1)]
        L = s.beats[lista]; i = int(m.group(2)) - 1
        if not 0 <= i < len(L): raise SystemExit(f'{x}: só existem {len(L)} ({lista})')
        t = L[i]['t'] if isinstance(L[i], dict) else L[i]
        return s.q(t + (float(m.group(3).replace(' ', '')) if m.group(3) else 0))

    def arquivo(s, nome):
        pasta = s.p(s.cfg.get('brutos', 'brutos'))
        c = [f for f in sorted(glob.glob(os.path.join(pasta, '**', '*'), recursive=True))
             if f.lower().endswith(VIDEO_EXT) and nome in os.path.basename(f)]
        if len(c) > 1:
            ex = [f for f in c if os.path.splitext(os.path.basename(f))[0].endswith(nome)]
            c = ex or c
        if len(c) != 1: raise SystemExit(f'arquivo {nome!r}: {len(c)} encontrados {[os.path.basename(x) for x in c][:5]}')
        return c[0]

    def base(s, nome):
        return os.path.splitext(os.path.basename(s.arquivo(nome)))[0]

    def falas(s):
        lim = {}
        f = s.p('trabalho', 'limites.json')
        if os.path.exists(f): lim = json.load(open(f))
        out = []
        for i, fl in enumerate(s.cfg.get('falas', [])):
            ini, fim = float(fl['ini']), float(fl['fim'])
            em = s.tempo(fl['em']) if 'em' in fl else None
            L = lim.get(f"{fl['arq']}|{ini}|{fim}", {})
            out.append(dict(i=i, arq=fl['arq'], ini=ini, fim=fim, em=em, a=L.get('a', ini), b=L.get('b', fim),
                            texto=fl.get('texto')))
        return out

    def takes(s):
        falas = s.falas(); out = []; ini = 0.0
        for k, t in enumerate(s.cfg['takes']):
            if isinstance(t, list):
                d = dict(ate=t[0], arq=t[1], src=t[2]); d.update(t[3] if len(t) > 3 else {})
            else:
                d = dict(t)
            fim = s.tempo(d.pop('ate')); d['ini'], d['fim'] = ini, fim
            if fim <= ini + 0.5 / s.fps: raise SystemExit(f'take {k} ({d["arq"]}) termina em {fim} <= início {ini}')
            if d['src'] == 'fala':
                cand = [f for f in falas if f['arq'] == d['arq'] and f['em'] is not None]
                ov = lambda f: min(fim, f['em'] + f['fim'] - f['ini']) - max(ini, f['em'])
                if not cand or max(ov(f) for f in cand) <= 0:
                    raise SystemExit(f'take {k} ({d["arq"]}, {ini:.3f}-{fim:.3f}) marcado "fala" sem fala dele nesse trecho')
                f = max(cand, key=ov)
                d['src'] = round(ini - f['em'] + f['ini'], 4); d['fala'] = True
            d['src'] = float(d['src']); out.append(d); ini = fim
        if abs(ini - s.dur) > 0.5 / s.fps: print(f'AVISO: takes terminam em {ini:.3f}, duração configurada {s.dur:.3f}')
        return out


# ----------------------------------------------------------------------------------------------- música
def cmd_musica(P, a):
    import librosa
    mc = P.cfg.get('musica', {}); arq = P.p(mc.get('arquivo', 'audio/musica.mp3'))
    y, sr = librosa.load(arq, sr=22050, mono=True); hop = 128; dur_m = len(y) / sr
    tempo, bts = librosa.beat.beat_track(y=y, sr=sr, hop_length=512, units='time', tightness=200)
    tempo = float(np.atleast_1d(tempo)[0])
    try:    # beat_this acerta mais (teste de 28/12/2026: F 0,987 x 0,902 do librosa, e não confunde 72 com 144 BPM)
        from beat_this.inference import Audio2Beats
        b2, _ = Audio2Beats(checkpoint_path='final0', device='cpu', dbn=False)(y, sr); b2 = np.asarray(b2)
        if len(b2) > 16: bts = b2; tempo = 60 / float(np.median((b2[16:] - b2[:-16]) / 16))
    except Exception as e: print(f'(beat_this indisponível, usando librosa: {str(e)[:60]})')
    S = np.abs(librosa.stft(y, n_fft=2048, hop_length=hop)); fr = librosa.fft_frequencies(sr=sr, n_fft=2048)
    low = np.log1p(S[(fr >= 30) & (fr <= 150)].sum(0)); lf = np.maximum(0, np.diff(low, prepend=low[0]))
    oe = librosa.onset.onset_strength(y=y, sr=sr, hop_length=hop)
    n = min(len(lf), len(oe)); lf, oe = lf[:n], oe[:n]
    t = librosa.frames_to_time(np.arange(n), sr=sr, hop_length=hop)
    lfn = lf / (np.percentile(lf, 99) + 1e-9); oen = oe / (np.percentile(oe, 99) + 1e-9)
    rms = librosa.feature.rms(y=y, hop_length=hop)[0][:n]; rdb = 20 * np.log10(rms + 1e-9)
    on = librosa.onset.onset_detect(onset_envelope=oe, sr=sr, hop_length=hop, units='time', backtrack=False)
    win = lambda arr, c, w: arr[np.searchsorted(t, c - w):np.searchsorted(t, c + w) + 1]
    lim_g, lim_o = mc.get('limiar_grave', 0.85), mc.get('limiar_onset', 0.75)
    ev = []
    for o in on:
        g, b = float(win(lfn, o, 0.035).max()), float(win(oen, o, 0.035).max())
        antes = float(np.mean(win(rdb, o - 0.55, 0.45))); depois = float(np.mean(win(rdb, o + 0.55, 0.45)))
        # instante refinado: média do ataque do grave e do ataque de banda larga (cada um a < 1 quadro do corte)
        i0, i1 = np.searchsorted(t, o - 0.04), np.searchsorted(t, o + 0.04) + 1
        ta = t[i0 + int(np.argmax(lf[i0:i1]))]; tb = t[i0 + int(np.argmax(oe[i0:i1]))]
        ev.append(dict(t=float(o), ref=float((ta + tb) / 2), g=g, o=b, salto=depois - antes))
    p50, p75 = np.percentile(rdb, 50), np.percentile(rdb, 75)
    cand = []
    for e in ev:
        tipo = None
        if e['g'] >= lim_g and e['o'] >= lim_o: tipo = 'forte'
        # impacto = entrada de seção/drop: salto grande PARA um trecho com volume de verdade (não vale na intro baixinha)
        depois = float(np.mean(win(rdb, e['t'] + 0.55, 0.45)))
        if e['salto'] >= 15 and depois >= p50 - 7 and (e['g'] >= 0.6 or e['o'] >= 0.9): tipo = 'impacto'
        if tipo: cand.append(dict(e, tipo=tipo, nota=e['g'] + e['o'] + (2 if tipo == 'impacto' else 0)))
    fortes = []          # ataques a < 0,18 s viram um só: fica o mais forte (ex.: anacruse antes do golpe)
    for e in cand:
        if fortes and e['ref'] - fortes[-1]['ref'] < 0.18:
            if e['nota'] > fortes[-1]['nota']: fortes[-1] = e
        else: fortes.append(e)
    # pausas da música (respiro: lugar de take emocional, sem corte seco): >= 1 s bem abaixo do trecho cheio
    seg = [float(np.mean(rdb[(t >= s) & (t < s + 0.5)])) for s in np.arange(0, dur_m - 0.5, 0.5)]
    pausas = []
    for i, v in enumerate(seg):
        if v < p75 - 14:
            if pausas and abs(pausas[-1][1] - i * 0.5) < 0.01: pausas[-1][1] = i * 0.5 + 0.5
            else: pausas.append([i * 0.5, i * 0.5 + 0.5])
    cheio = next((i * 0.5 for i, v in enumerate(seg) if v >= p75 - 3), 0)      # intro baixinha não é pausa
    pausas = [x for x in pausas if x[1] - x[0] >= 1.0 and x[0] > cheio and x[1] < dur_m - 2]
    # linha do tempo do vídeo: início e emendas
    ini_m = float(mc.get('inicio', 0.0)); emendas = sorted(mc.get('emendas', []))

    def vt(tm):
        if tm < ini_m: return None
        d = ini_m
        for sai, entra in emendas:
            if sai <= tm < entra: return None
            if tm >= entra: d += entra - sai
        return tm - d
    F, G = [], []
    for e in fortes:
        v = vt(e['ref'])
        if v is not None: F.append(dict(t=P.q(v), quadro=round(v * P.fps), t_musica=round(e['ref'], 3), tipo=e['tipo'],
                                        grave=round(e['g'], 2), onset=round(e['o'], 2)))
    for b in bts:
        v = vt(float(b))
        if v is not None: G.append(P.q(v))
    E = []
    for sai, entra in emendas:
        v = vt(sai - 1e-6); E.append(P.q(v) if v is not None else None)
    for i, f in enumerate(F): f['id'] = f'F{i + 1:02d}'
    out = dict(musica=os.path.basename(arq), bpm=round(tempo, 2), periodo=round(60 / tempo, 4), dur_musica=round(dur_m, 3),
               inicio=ini_m, emendas=emendas, emendas_video=E, fps=P.fps, fortes=F, grade=G,
               pausas_video=[[round(vt(a_) or 0, 2), round(vt(b_) or 0, 2)] for a_, b_ in pausas if vt(a_) is not None],
               regra='forte = grave>=%.2f e onset>=%.2f; impacto = salto de volume >=6 dB; t = quadro mais próximo da média '
                     '(ataque do grave, ataque de banda larga)' % (lim_g, lim_o))
    json.dump(out, open(P.p('trabalho', 'beats.json'), 'w'), indent=1, ensure_ascii=False)
    dv = (dur_m - ini_m - sum(b_ - a_ for a_, b_ in emendas))
    L = [f"{out['musica']} | {tempo:.1f} BPM (batida {60 / tempo:.4f} s) | música no vídeo: {dv:.2f} s | {len(F)} fortes",
         'Referência nos takes: "F07" = batida forte 7, "B12" = batida 12 da grade, "E1" = emenda 1.', '']
    for i in range(0, len(F), 6):
        L.append('  '.join(f"{f['id']} {f['t']:.3f}{'*' if f['tipo'] == 'impacto' else ''}" for f in F[i:i + 6]))
    L.append('* = impacto (entrada de seção/drop): bom para fala entrar, transição ou momento-chave.')
    if out['pausas_video']: L.append('Pausas da música (take emocional, sem corte seco): ' + ', '.join(f'{a_:.2f}-{b_:.2f}' for a_, b_ in out['pausas_video']))
    if E: L.append('Emendas no vídeo (corte obrigatório): ' + ', '.join(f'E{i + 1} {e:.3f}' for i, e in enumerate(E) if e is not None))
    if a.sugerir_emenda:
        L += ['', f'Sugestões de emenda para ~{a.sugerir_emenda:.0f} s (saída→entrada na música, mesma fase do compasso):']
        L += sugerir_emenda(y, sr, bts, dur_m, a.sugerir_emenda)
    open(P.p('trabalho', 'batidas.txt'), 'w').write('\n'.join(L) + '\n'); print('\n'.join(L))


def sugerir_emenda(y, sr, bts, dur_m, alvo):
    import librosa
    hop = 512; fb = librosa.time_to_frames(bts, sr=sr, hop_length=hop)
    ch = librosa.util.sync(librosa.feature.chroma_cqt(y=y, sr=sr, hop_length=hop), fb)
    mf = librosa.util.sync(librosa.feature.mfcc(y=y, sr=sr, hop_length=hop, n_mfcc=13), fb)
    Fm = np.vstack([ch / (np.linalg.norm(ch, axis=0) + 1e-9), mf / (np.linalg.norm(mf, axis=0) + 1e-9)])
    res = []
    for i in range(4, len(bts) - 4):
        for j in range(i + 8, len(bts) - 4):
            if (j - i) % 4: continue
            nd = dur_m - (bts[j] - bts[i])
            if abs(nd - alvo) > 1.5: continue
            a_ = Fm[:, i - 3:i + 1].ravel(); b_ = Fm[:, j - 3:j + 1].ravel()
            c_ = Fm[:, i:i + 3].ravel(); d_ = Fm[:, j:j + 3].ravel()
            sim = (a_ @ b_ / (np.linalg.norm(a_) * np.linalg.norm(b_) + 1e-9) + c_ @ d_ / (np.linalg.norm(c_) * np.linalg.norm(d_) + 1e-9)) / 2
            res.append((sim, bts[i], bts[j], nd))
    res.sort(reverse=True)
    return [f'  sai {s:.3f} → entra {e:.3f} (dura {d:.1f} s, semelhança {m:.2f})  "emendas": [[{s:.3f}, {e:.3f}]]'
            for m, s, e, d in res[:5]] or ['  nenhuma combinação nessa duração']


# ----------------------------------------------------------------------------------------------- catálogo
def cortes_de_quadros(fr, fps, lim=0.12):
    """Troca de cena dentro de um clipe já editado (histograma + pixels, limiar adaptativo). fr: (n, H, W, 3)."""
    if len(fr) < 3: return []
    W, H = fr.shape[2], fr.shape[1]; fr = fr.astype(np.float32)
    hs = np.array([np.concatenate([np.histogram(x[..., c], 32, (0, 256))[0] for c in range(3)]) / (W * H) for x in fr])
    sc = np.abs(np.diff(hs, axis=0)).sum(1) / 6 * 0.5 + np.abs(np.diff(fr, axis=0)).mean((1, 2, 3)) / 255 * 2
    cs = []
    for i in range(len(sc)):
        loc = np.median(np.r_[sc[max(0, i - 6):i], sc[i + 1:i + 7]])
        if sc[i] > max(lim, 3.5 * loc) and (not cs or i + 1 - cs[-1] > 2): cs.append(i + 1)
    return [round(c / fps, 3) for c in cs]


def cor_ff(f):
    trc = probe(f, 'stream=color_transfer').get('streams', [{}])[0].get('color_transfer', '')
    return (HLG if trc == 'arib-std-b67' else PQ if trc == 'smpte2084' else ''), trc


def analisar_clipe(f, saida, rotulo, ncol=12):
    """UMA decodificação por clipe: quadros pequenos para achar troca de cena + miniaturas (com a cor padrão) para a
    folha. Devolve (duração, trocas de cena internas)."""
    from PIL import Image, ImageDraw, ImageFont
    dur = float(probe(f, 'format=duration', False).get('format', {}).get('duration', 0) or 0)
    rr = probe(f, 'stream=r_frame_rate').get('streams', [{}])[0].get('r_frame_rate', '30/1')
    n_, d_ = map(int, rr.split('/')); fps = n_ / d_ if d_ else 30
    passo = max(1.0, dur / 24); cor, _ = cor_ff(f); W, H = 72, 128
    tmp = saida + '_mini'; shutil.rmtree(tmp, ignore_errors=True); os.makedirs(tmp)
    fc = (f"[0:v]split[a][b];[a]scale={W}:{H},format=rgb24[c];"
          f"[b]fps=1/{passo:.3f}:start_time=0.3,scale=108:192:force_original_aspect_ratio=increase,crop=108:192{(',' + cor) if cor else ''},format=rgb24[d]")
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', f, '-filter_complex', fc, '-map', '[c]', '-f', 'rawvideo', 'pipe:1',
                          '-map', '[d]', '-frames:v', '48', os.path.join(tmp, '%03d.png')], capture_output=True).stdout
    fr = np.frombuffer(raw, np.uint8); fr = fr[:fr.size // (W * H * 3) * W * H * 3].reshape(-1, H, W, 3)
    cortes = cortes_de_quadros(fr, fps)
    fn = ImageFont.truetype(os.path.join(FONTES, 'Montserrat-Bold.ttf'), 15); ims = []
    for k, png in enumerate(sorted(glob.glob(os.path.join(tmp, '*.png')))):
        im = Image.open(png).convert('RGB'); d = ImageDraw.Draw(im)
        d.text((3, 2), f'{0.3 + k * passo:.1f}', font=fn, fill='yellow', stroke_width=2, stroke_fill='black'); ims.append(im)
    shutil.rmtree(tmp, ignore_errors=True)
    rows = max(1, (len(ims) + ncol - 1) // ncol)
    sh = Image.new('RGB', (108 * ncol, 192 * rows + 20), 'black'); ImageDraw.Draw(sh).text((4, 1), rotulo, font=fn, fill='white')
    for i, im in enumerate(ims): sh.paste(im, ((i % ncol) * 108, 20 + (i // ncol) * 192))
    sh.save(saida, quality=78); return dur, cortes


def cmd_catalogo(P, a):
    from PIL import Image
    pasta = P.p(P.cfg.get('brutos', 'brutos'))
    fs = sorted(f for f in glob.glob(os.path.join(pasta, '**', '*'), recursive=True) if f.lower().endswith(VIDEO_EXT))
    if not fs: raise SystemExit(f'nenhum vídeo em {pasta}')
    cat_f = P.p('trabalho', 'catalogo.json'); cat = json.load(open(cat_f)) if os.path.exists(cat_f) else {}

    def um(item):
        i, f = item; b = os.path.splitext(os.path.basename(f))[0]
        if b in cat and os.path.exists(P.p('catalogo', f'{i:03d}.jpg')): return b, cat[b]
        tg = probe(f, 'format_tags=com.apple.quicktime.creationdate,creation_time', False).get('format', {}).get('tags', {})
        data = tg.get('com.apple.quicktime.creationdate') or tg.get('creation_time') or ''
        _, trc = cor_ff(f)
        dur, cortes = analisar_clipe(f, P.p('catalogo', f'{i:03d}.jpg'), f'{i:03d} {b[:40]}')
        return b, dict(i=i, arquivo=os.path.relpath(f, P.d), data=data[:19], dur=round(dur, 2),
                       hdr={'arib-std-b67': 'HLG', 'smpte2084': 'PQ'}.get(trc, 'SDR'), cortes_internos=cortes)
    with cf.ThreadPoolExecutor(4) as ex:
        for b, v in ex.map(um, list(enumerate(fs))): cat[b] = v
    if a.fala:
        lista = [P.p(v['arquivo']) for v in cat.values() if 'fala' not in v]
        if lista:
            res = whisper_json(lista, modelo='small', palavras=False)
            for v in cat.values():
                r = res.get(P.p(v['arquivo']))
                if r is not None: v['fala'] = ' '.join(x[2] for x in r if x[3] < 0.6)[:90]
    json.dump(cat, open(cat_f, 'w'), indent=1, ensure_ascii=False)
    dias = sorted({v['data'][:10] for v in cat.values() if v['data']}); dia = {d: k + 1 for k, d in enumerate(dias)}
    itens = sorted(cat.items(), key=lambda kv: kv[1]['i'])
    L = [f'{len(itens)} clipes | dias: ' + ', '.join(f'{d} = dia {k}' for d, k in dia.items()),
         'nº | arquivo | dia hora | dur | cor | cortes internos (não cortar em cima) | fala']
    for b, v in itens:
        ci = v['cortes_internos']; ci = (f'{len(ci)}: ' + ' '.join(map(str, ci[:8])) + (' …' if len(ci) > 8 else '')) if ci else '-'
        L.append(f"{v['i']:03d} | {b} | {dia.get(v['data'][:10], '?')} {v['data'][11:16]} | {v['dur']:.1f}s | {v['hdr']} | {ci} | {v.get('fala', '')}")
    # páginas de folhas (8 clipes por página) para olhar
    for pg in range(0, len(itens), 8):
        ims = [Image.open(P.p('catalogo', f"{v['i']:03d}.jpg")) for _, v in itens[pg:pg + 8]]
        sh = Image.new('RGB', (max(i.width for i in ims), sum(i.height for i in ims)))
        y_ = 0
        for im in ims: sh.paste(im, (0, y_)); y_ += im.height
        sh.save(P.p('catalogo', f'pag{pg // 8:02d}.jpg'), quality=75)
    L.append(f'\nFolhas: catalogo/pag00.jpg … pag{(len(itens) - 1) // 8:02d}.jpg (8 clipes cada; número amarelo = segundo do clipe).')
    open(P.p('catalogo.md'), 'w').write('\n'.join(L) + '\n'); print('\n'.join(L[:3]), f'\n… catalogo.md ({len(L)} linhas)')


# ----------------------------------------------------------------------------------------------- falas
def whisper_json(arqs, modelo='large-v3-turbo', palavras=True):
    """Roda o Whisper no Python do sistema (onde o instalar.sh da raiz põe o faster-whisper)."""
    code = r'''
import sys, json, os
from faster_whisper import WhisperModel
m = WhisperModel(sys.argv[1], device="cpu", compute_type="int8", cpu_threads=os.cpu_count() or 4)
out = {}
for f in sys.argv[3:]:
    segs, _ = m.transcribe(f, language="pt", vad_filter=True, word_timestamps=sys.argv[2] == "1")
    if sys.argv[2] == "1": out[f] = [[round(w.start, 3), round(w.end, 3), w.word.strip()] for s in segs for w in s.words]
    else: out[f] = [[round(s.start, 2), round(s.end, 2), s.text.strip(), round(s.no_speech_prob, 2)] for s in segs]
print(json.dumps(out))
'''
    r = run([PY_SISTEMA, '-c', code, modelo, '1' if palavras else '0'] + list(arqs))
    if r.returncode: raise SystemExit('Whisper falhou (rode bash instalar.sh na raiz do repo):\n' + r.stderr[-600:])
    return json.loads(r.stdout.strip().splitlines()[-1])


def cmd_falas(P, a):
    nomes = [x for x in a.arqs.split(',') if x]
    pal_f = P.p('falas', 'palavras.json'); pal = json.load(open(pal_f)) if os.path.exists(pal_f) else {}
    os.makedirs(P.p('audio', 'vozes'), exist_ok=True)
    falta = []
    for n in nomes:
        f = P.arquivo(n); b = P.base(n); wav = P.p('falas', b + '.wav')
        if not os.path.exists(wav): sh_ok(['ffmpeg', '-v', 'error', '-y', '-i', f, '-vn', '-ac', '1', '-ar', '16000', wav])
        lv = os.path.join(INGRID, 'scripts', 'limpar_voz.py'); dfw = P.p('audio', 'vozes', b + '_df.wav')
        if not os.path.exists(dfw):
            r = run([PY_SISTEMA, lv, f, '--saida', dfw])
            if r.returncode: print('AVISO voz limpa falhou, uso o áudio original:', r.stderr[-200:]); sh_ok(['ffmpeg', '-v', 'error', '-y', '-i', f, '-vn', '-ac', '1', '-ar', '48000', dfw])
        if b not in pal: falta.append(wav)
    if falta:
        res = whisper_json(falta)
        for w, v in res.items(): pal[os.path.splitext(os.path.basename(w))[0]] = v
        json.dump(pal, open(pal_f, 'w'), ensure_ascii=False)
    L = ['Frases (início-fim no ARQUIVO; use em "falas": {"arq", "ini", "fim", "em"}). Corte só entre frases completas.']
    for n in nomes:
        b = P.base(n); ws = pal.get(b, []); L.append(f'\n## {n}')
        frase = []
        for i, w in enumerate(ws):
            frase.append(w)
            fim_frase = w[2][-1:] in '.?!,' or i == len(ws) - 1 or ws[i + 1][0] - w[1] > 0.30
            if fim_frase:
                L.append(f"{frase[0][0]:6.2f}-{frase[-1][1]:6.2f}  {' '.join(x[2] for x in frase)}"); frase = []
    open(P.p('falas', 'falas.txt'), 'w').write('\n'.join(L) + '\n'); print('\n'.join(L))


def bandas(wav, t0, t1):
    import soundfile as sf
    from scipy.signal import butter, sosfilt
    info = sf.info(wav); sr = info.samplerate
    a0 = max(0, int((t0 - 0.2) * sr)); a1 = min(info.frames, int((t1 + 0.2) * sr))
    x, _ = sf.read(wav, start=a0, stop=a1, always_2d=True); x = x.mean(1)
    lo = sosfilt(butter(4, 1500, 'lp', fs=sr, output='sos'), x); hi = sosfilt(butter(4, 3000, 'hp', fs=sr, output='sos'), x)
    h = int(sr * 0.01); n = len(x) // h
    e = lambda y: 20 * np.log10(np.sqrt((y[:n * h].reshape(n, h) ** 2).mean(1)) + 1e-9)
    return a0 / sr + np.arange(n) * 0.01, e(lo), e(hi)


def limites(wav, ini, fim):
    """Começo e fim REAIS da fala (o Whisper erra por até 0,1 s e foi isso que comeu o "s" de "mais").
    Fim: depois que a voz (grave) acaba, o primeiro silêncio — medido contra o ruído de fundo do próprio clipe —
    ou, se antes disso começa outro som (próxima palavra, respiração), o ponto mais baixo antes dele; se nesse
    intervalo ainda há chiado (s, x, ch = agudo), o fim vai até 15 ms antes da próxima palavra.
    Começo: último silêncio antes da 1ª palavra; sem silêncio, o ponto mais baixo logo antes dela."""
    t, lo, hi = bandas(wav, ini - 0.4, fim + 0.7)
    seg = (t >= ini) & (t <= fim); pk = np.percentile(lo[seg], 95) if seg.any() else lo.max()
    fl, fh = np.percentile(lo, 10), np.percentile(hi, 10)
    th_v = pk - 18; th_s = max(pk - 35, fl + 6); th_sh = max(pk - 35, fh + 6)
    nota = []
    i = int(np.searchsorted(t, fim - 0.03)); lim_i = min(len(t) - 4, int(np.searchsorted(t, fim + 0.6)))
    while i < lim_i and lo[i] > th_v: i += 1
    t_sil = next((t[j] + 0.01 for j in range(i, lim_i) if (lo[j:j + 4] < th_s).all() and (hi[j:j + 4] < th_sh).all()), None)
    m, j_r = lo[i] if i < len(lo) else 0, None
    for j in range(i + 1, lim_i):
        if lo[j] > m + 12 and lo[j] > fl + 10: j_r = j; break
        m = min(m, lo[j])
    t_r = None
    if j_r is not None and j_r > i:
        c = np.maximum(lo, hi); k = i + int(np.argmin(c[i:j_r]))
        chiado = hi[k + 1:j_r].max() > pk - 22 if j_r > k + 1 else False
        t_r = t[j_r] - 0.015 if chiado else t[k] + 0.005
    cand = [x for x in (t_sil, t_r) if x is not None]
    b = float(min(cand)) if cand else fim
    if not cand: nota.append('⚠️ sem silêncio nem próxima palavra na janela: fim mantido')
    elif t_r is not None and (t_sil is None or t_r < t_sil): nota.append('emendada no próximo som: fim antes dele')
    if b < fim - 0.08: nota.append(f'⚠️ termina {fim - b:.2f}s antes do configurado: confira se a última palavra está inteira')
    j0, j1 = int(np.searchsorted(t, ini - 0.3)), int(np.searchsorted(t, ini + 0.02))
    sil = [j for j in range(j0, j1) if lo[j] < th_s and hi[j] < th_sh]
    if sil: a_ = t[sil[-1]]
    else:
        k0 = int(np.searchsorted(t, ini - 0.12)); a_ = t[k0 + int(np.argmin(lo[k0:j1 + 1]))]
        nota.append('começo emendado na palavra anterior: corte no ponto mais baixo')
    return round(max(0.0, float(a_)), 3), round(b, 3), nota


def cmd_limites(P, a=None):
    out, L = {}, ['fala | configurado → real (arquivo) | observação']
    for f in P.falas():
        wav = P.p('audio', 'vozes', P.base(f['arq']) + '_df.wav')
        if not os.path.exists(wav): raise SystemExit(f'falta voz limpa de {f["arq"]}: rode falas --arqs {f["arq"]}')
        a_, b_, nota = limites(wav, f['ini'], f['fim'])
        out[f"{f['arq']}|{f['ini']}|{f['fim']}"] = dict(a=a_, b=b_)
        L.append(f"{f['i']} {f['arq']} | {f['ini']:.3f}-{f['fim']:.3f} → {a_:.3f}-{b_:.3f} | {'; '.join(nota)}")
    json.dump(out, open(P.p('trabalho', 'limites.json'), 'w'), indent=1)
    open(P.p('trabalho', 'limites.txt'), 'w').write('\n'.join(L) + '\n'); print('\n'.join(L))


# ----------------------------------------------------------------------------------------------- rosto
def cmd_rostos(P, a=None):
    import cv2
    cas = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
    rf = P.p('trabalho', 'rostos.json'); old = json.load(open(rf)) if os.path.exists(rf) else {}; out = {}
    for k, t in enumerate(P.takes()):
        if not t.get('fala') or t.get('seguir_rosto') is False: continue
        n = round(t['fim'] * P.fps) - round(t['ini'] * P.fps); key = f"{t['arq']}@{t['src']:.3f}+{n}"
        if key in old: out[key] = old[key]; continue
        w, h = 270, 480
        raw = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f"{t['src']:.3f}", '-i', P.arquivo(t['arq']), '-frames:v', str(n),
                              '-vf', f'fps={P.fps},scale={w}:{h}:force_original_aspect_ratio=increase,crop={w}:{h}',
                              '-f', 'rawvideo', '-pix_fmt', 'gray', '-'], capture_output=True).stdout
        fr = np.frombuffer(raw, np.uint8)[:n * h * w].reshape(-1, h, w)
        det = [cas.detectMultiScale(x, 1.08, 5, minSize=(24, 24)) for x in fr]
        # rosto verdadeiro = a detecção mais alta do quadro (mãos, colo e reflexo no espelho ficam abaixo/menores)
        top = [min(d, key=lambda r: r[1]) for d in det if len(d)]
        if len(top) < 3: print(f'take {k} {t["arq"]}: rosto não detectado ({len(top)}), enquadramento manual (cx/cy)'); continue
        yref = np.median([(r[1] + r[3] / 2) / h for r in top]); wref = np.median([r[2] for r in top])
        det = [[r for r in d if abs((r[1] + r[3] / 2) / h - yref) < 0.08 and 0.6 * wref <= r[2] <= 1.6 * wref] for d in det]
        cxs = [(r[0] + r[2] / 2) / w for d in det for r in d]; prev = float(np.median(cxs)); perdido = 0
        xs = np.full(len(det), np.nan); ys = np.full(len(det), np.nan)
        for i, d in enumerate(det):        # continuidade: segue o rosto mais próximo do anterior
            if not d: continue
            r = min(d, key=lambda r: abs((r[0] + r[2] / 2) / w - prev)); cx = (r[0] + r[2] / 2) / w
            if abs(cx - prev) > 0.10 and perdido < 8: perdido += 1; continue
            xs[i], ys[i], prev, perdido = cx, (r[1] + r[3] / 2) / h, cx, 0
        ok = ~np.isnan(xs); idx = np.arange(len(det)); xi = np.interp(idx, idx[ok], xs[ok])
        med = np.array([np.median(xi[max(0, i - 3):i + 4]) for i in idx])
        sm = np.convolve(np.pad(med, 5, mode='edge'), np.ones(11) / 11, mode='valid')
        z = t.get('z', 1.0); cy = float(np.median(ys[ok])) + 0.10 / z            # rosto a 40% da altura
        out[key] = dict(knots=[[int(i), round(float(sm[i]), 4)] for i in list(range(0, len(sm), 6)) + [len(sm) - 1]], cy=round(cy, 4))
        print(f'take {k} {t["arq"]}: rosto {ok.sum()}/{len(det)} quadros, x {sm.min():.2f}→{sm.max():.2f}')
    json.dump(out, open(rf, 'w'), indent=1)


# ----------------------------------------------------------------------------------------------- render
def take_spec(P, k, t, rostos):
    n = round(t['fim'] * P.fps) - round(t['ini'] * P.fps)
    z = t.get('z', 1.0); cx = t.get('cx', 0.5); cy = t.get('cy', 0.5)
    if t.get('fala'): z0, z1 = z, z * 1.03                     # fala: quase parado (push de 3%)
    elif k % 2 == 0: z0, z1 = z, z * 1.06                      # zoom in / out alternado
    else: z0, z1 = z * 1.08, z * 1.02
    cxe = str(cx); tr = rostos.get(f"{t['arq']}@{t['src']:.3f}+{n}") if t.get('fala') else None
    if tr:
        kn = tr['knots']; cxe = str(kn[-1][1])
        for (o0, x0), (o1, x1) in reversed(list(zip(kn[:-1], kn[1:]))):
            cxe = f"if(lt(on,{o1}),{x0}+({x1}-{x0})*(on-{o0})/{max(o1 - o0, 1)},{cxe})"
        cy = tr['cy']
    cy = min(cy, t.get('cymax', 1.0))
    f = P.arquivo(t['arq']); cor, _ = cor_ff(f)
    W, H = P.W, P.H
    vf = (f"fps={P.fps},scale={2 * W}:{2 * H}:force_original_aspect_ratio=increase:flags=lanczos,crop={2 * W}:{2 * H},setsar=1,"
          f"zoompan=z='{z0}+({z1}-{z0})*on/{max(n - 1, 1)}':x='max(0,min(iw-iw/zoom,({cxe})*iw-iw/zoom/2))':"
          f"y='max(0,min(ih-ih/zoom,{cy}*ih-ih/zoom/2))':d=1:s={W}x{H}:fps={P.fps}")
    vf += (',' + cor if cor else '') + ',format=yuv420p'          # cor padrão (HDR→Rec.709 hable desat=0), sem LUT
    if t.get('cartela'): vf += ',gblur=sigma=18,eq=brightness=0.06'
    h = hashlib.md5(json.dumps([f, round(t['src'], 4), n, vf]).encode()).hexdigest()[:10]
    return dict(n=n, f=f, vf=vf, out=P.p('takes', f'{k:03d}_{h}.mp4'))


def nquadros(f):
    r = run(['ffprobe', '-v', 'error', '-count_frames', '-select_streams', 'v:0', '-show_entries', 'stream=nb_read_frames', '-of', 'csv=p=0', f])
    return int((r.stdout.strip().split(',')[0] or 0))


def cmd_render(P, a):
    tk = P.takes(); rf = P.p('trabalho', 'rostos.json'); rostos = json.load(open(rf)) if os.path.exists(rf) else {}
    cat_f = P.p('trabalho', 'catalogo.json'); cat = json.load(open(cat_f)) if os.path.exists(cat_f) else {}
    specs = [take_spec(P, k, t, rostos) for k, t in enumerate(tk)]
    so = [int(x) for x in (a.takes or [])] or range(len(tk))
    avisos = []
    for k, t in enumerate(tk):          # não atravessar troca de cena interna de clipe já editado
        for c in cat.get(os.path.splitext(os.path.basename(specs[k]['f']))[0], {}).get('cortes_internos', []):
            if t['src'] + 0.04 < c < t['src'] + specs[k]['n'] / P.fps - 0.04:
                avisos.append(f"take {k} {t['arq']}: troca de cena interna em {c}s dentro do trecho {t['src']:.2f}+{specs[k]['n'] / P.fps:.2f} — mude o src")

    def um(k):
        s = specs[k]
        if os.path.exists(s['out']) and nquadros(s['out']) == s['n']: return k, 'cache'
        cmd = ['ffmpeg', '-v', 'error', '-y', '-ss', f"{tk[k]['src']:.3f}", '-t', f"{s['n'] / P.fps + 0.6:.3f}", '-i', s['f'], '-vf', s['vf'],
               '-an', '-frames:v', str(s['n']), '-c:v', 'libx264', '-preset', 'fast', '-crf', '14', '-r', str(P.fps),
               '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709', s['out']]
        r = run(cmd); got = nquadros(s['out']) if os.path.exists(s['out']) else 0
        return k, 'ok' if got == s['n'] else f"ERRO quadros {got}/{s['n']} {r.stderr[-200:]}"
    st = {}
    with cf.ThreadPoolExecutor(4) as ex:
        for k, r in ex.map(um, so): st[k] = r
    validos = {os.path.basename(s['out']) for s in specs}
    for f in glob.glob(P.p('takes', '*.mp4')):
        if os.path.basename(f) not in validos: os.remove(f)
    with open(P.p('trabalho', 'concat.txt'), 'w') as f:
        for s in specs: f.write(f"file '{s['out']}'\n")
    erros = {k: v for k, v in st.items() if v.startswith('ERRO')}
    print(f"takes: {len(tk)} | renderizados {sum(v == 'ok' for v in st.values())} | reaproveitados {sum(v == 'cache' for v in st.values())} | erros {len(erros)}")
    for k, v in erros.items(): print(' ', k, tk[k]['arq'], v)
    for x in avisos: print('AVISO', x)
    if erros: raise SystemExit(1)


# ----------------------------------------------------------------------------------------------- transições
def luma(f, t0=None, t1=None, w=54, h=96):
    a_ = ['ffmpeg', '-v', 'error'] + (['-ss', f'{t0:.3f}', '-t', f'{t1 - t0:.3f}'] if t0 is not None else []) + ['-i', f, '-vf', f'scale={w}:{h},format=gray', '-f', 'rawvideo', '-']
    raw = subprocess.run(a_, capture_output=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(-1, w * h).astype(np.float32)


def cmd_transicoes(P, a=None):
    tc = P.cfg.get('transicoes')
    if not tc or not tc.get('em'): print('sem transições configuradas'); return
    alvo = [P.tempo(x) for x in tc['em']]; desl = [0.0] * len(alvo); out = P.p('trabalho', 'leak.mp4')
    script = os.path.join(INGRID, 'scripts', 'transicoes.py')
    melhor = [(99, 0.0)] * len(alvo)          # (|erro|, deslocamento) por transição
    gerar = lambda d: sh_ok([PY_SISTEMA, script, '--tempos', ','.join(f'{x + y:.4f}' for x, y in zip(alvo, d)),
                             '--ids', str(tc.get('ids', '18,06,08,05')), '--duracao', f'{P.dur:.3f}', '--saida', out])
    for it in range(5):
        gerar(desl); lum = luma(out).mean(1); err = []
        for i, x in enumerate(alvo):        # ápice (quadro mais claro) tem de cair NO quadro do corte
            q = round(x * P.fps); j0 = max(0, q - 8); j = j0 + int(np.argmax(lum[j0:q + 9])); err.append(j - q)
            if abs(err[-1]) < melhor[i][0]: melhor[i] = (abs(err[-1]), desl[i])
        print(f'transições, tentativa {it + 1}: erro do ápice em quadros {err}')
        if all(e == 0 for e in err): return
        # passo de meio quadro: o brilho dos overlays pisca no platô e o script arredonda; quadro inteiro oscila ±1
        desl = [d if e == 0 else d - e / (2 * P.fps) for d, e in zip(desl, err)]
    desl = [m[1] for m in melhor]; gerar(desl)
    print('transições: melhor posição de cada uma, erro em quadros', [m[0] for m in melhor])


# ----------------------------------------------------------------------------------------------- legendas
def cmd_legendas(P, a=None):
    from PIL import Image, ImageDraw, ImageFont, ImageFilter
    lc = P.cfg.get('legendas')
    if not lc: json.dump([], open(P.p('legendas', 'legendas.json'), 'w')); print('sem legendas'); return
    fn = ImageFont.truetype(lc.get('fonte', os.path.join(FONTES, 'Montserrat-Bold.ttf')), lc.get('tamanho', 44))
    graf = {k.lower(): v for k, v in lc.get('grafia', {}).items()}
    mxp, mxc = lc.get('max_palavras', 3), lc.get('max_caracteres', 20)
    pal = json.load(open(P.p('falas', 'palavras.json'))); saida = []
    for f in P.falas():
        if f['em'] is None: continue
        off = f['em'] - f['ini']; ws = [w for w in pal[P.base(f['arq'])] if f['a'] - 0.05 <= w[0] < f['b'] - 0.05]
        if f.get('texto'):          # texto manual: mesma quantidade de palavras, só corrige a escrita
            tx = f['texto'].split()
            if len(tx) == len(ws): ws = [[w[0], w[1], x] for w, x in zip(ws, tx)]
            else: print(f"AVISO fala {f['i']}: texto manual tem {len(tx)} palavras, Whisper {len(ws)}; uso o Whisper")
        blocos, cur = [], []
        for w in ws:
            txt = ' '.join(x[2] for x in cur + [w])
            if cur and (len(cur) >= mxp or len(txt) > mxc): blocos.append(cur); cur = []
            cur.append(w)
            if w[2][-1:] in '.?!,' : blocos.append(cur); cur = []
        if cur: blocos.append(cur)
        for bi, bl in enumerate(blocos):
            txt = ' '.join(x[2] for x in bl).strip(' .,!…')
            if lc.get('manter_interrogacao', True) and bl[-1][2].endswith('?'): txt += '?'
            for k_, v in graf.items(): txt = re.sub(re.escape(k_), v, txt, flags=re.I)
            ini = max(bl[0][0] + off - 0.04, f['em'] + f['a'] - f['ini'])
            fim = blocos[bi + 1][0][0] + off - 0.04 if bi < len(blocos) - 1 else f['b'] + off + 0.15
            saida.append(dict(texto=txt, ini=round(ini, 3), fim=round(fim, 3)))
    saida.sort(key=lambda s: s['ini'])
    for i in range(len(saida) - 1): saida[i]['fim'] = min(saida[i]['fim'], saida[i + 1]['ini'])
    y = lc.get('y', 1584)
    for f in glob.glob(P.p('legendas', '*.png')): os.remove(f)
    for k, s in enumerate(saida):
        im = Image.new('RGBA', (P.W, 160), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        bb = d.textbbox((0, 0), s['texto'], font=fn, anchor='ls'); x = (P.W - (bb[2] - bb[0])) // 2 - bb[0]
        sh = Image.new('RGBA', im.size, (0, 0, 0, 0)); ImageDraw.Draw(sh).text((x, 113), s['texto'], font=fn, anchor='ls', fill=(0, 0, 0, 115))
        im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(4)))
        ImageDraw.Draw(im).text((x, 110), s['texto'], font=fn, anchor='ls', fill=tuple(lc.get('cor', [255, 255, 255])) + (255,))
        s['png'] = P.p('legendas', f'{k:03d}.png'); s['y'] = y - 110; im.save(s['png'])
    json.dump(saida, open(P.p('legendas', 'legendas.json'), 'w'), ensure_ascii=False, indent=1)
    print('\n'.join(f"{s['ini']:7.3f}-{s['fim']:7.3f} {s['texto']}" for s in saida))


# ----------------------------------------------------------------------------------------------- logo
def cmd_logo(P, a):
    """Motion da logo: entra com desfoque + escala e POUSA na batida, texto entra depois; sai com desfoque (entrada)."""
    from PIL import Image, ImageDraw, ImageFont, ImageFilter
    for c in P.cfg.get('logos', []):
        ini, fim, hit = P.tempo(c['ini']), P.tempo(c['fim']), P.tempo(c['batida'])
        pasta = P.p(c.get('pasta', f"motion/logo_{ini:.2f}")); shutil.rmtree(pasta, ignore_errors=True); os.makedirs(pasta)
        logo = Image.open(P.p(c['png'])).convert('RGBA'); lw = c.get('largura', 900)
        logo = logo.resize((lw, round(logo.height * lw / logo.width)), Image.LANCZOS)
        cyl = c.get('y', 870); sai = c.get('saida', True)
        fn = ImageFont.truetype(c.get('fonte', os.path.join(FONTES, 'AppleGaramond-BoldItalic.ttf')), c.get('tamanho_texto', 96))
        ease = lambda x: 1 - (1 - min(max(x, 0), 1)) ** 3
        for q in range(round(ini * P.fps), round(fim * P.fps)):
            t = q / P.fps; im = Image.new('RGBA', (P.W, P.H), (0, 0, 0, 0))
            p = ease((t - ini) / max(hit - ini, 0.2)); pop = 1 + 0.05 * np.exp(-max(t - hit, 0) / 0.08) * (t >= hit)
            esc = (1.12 - 0.12 * p) * pop; alfa = p; blur = 22 * (1 - p)
            if sai and t > fim - 0.55:
                s_ = ease((t - (fim - 0.55)) / 0.55); esc *= 1 + 0.15 * s_; alfa *= 1 - s_; blur += 18 * s_
            if alfa > 0.01:
                if c.get('brilho', True):
                    gl = Image.new('RGBA', (P.W, P.H), (0, 0, 0, 0))
                    ImageDraw.Draw(gl).ellipse((P.W / 2 - lw * 0.65, cyl - lw * 0.32, P.W / 2 + lw * 0.65, cyl + lw * 0.32), fill=(255, 255, 255, int(150 * alfa)))
                    im.alpha_composite(gl.filter(ImageFilter.GaussianBlur(70)))
                L = logo.resize((max(1, round(logo.width * esc)), max(1, round(logo.height * esc))), Image.LANCZOS)
                if blur > 0.5: L = L.filter(ImageFilter.GaussianBlur(blur))
                if alfa < 1: L.putalpha(L.getchannel('A').point(lambda v: int(v * alfa)))
                im.alpha_composite(L, (round(P.W / 2 - L.width / 2), round(cyl - L.height / 2)))
                if c.get('texto'):
                    pt = ease((t - hit - c.get('atraso_texto', 0.35)) / 0.4) * (alfa if sai else 1)
                    if pt > 0.01:
                        tx = Image.new('RGBA', (P.W, 200), (0, 0, 0, 0)); d = ImageDraw.Draw(tx)
                        d.text((P.W / 2, 100), c['texto'], font=fn, anchor='mm', fill=tuple(c.get('cor_texto', [20, 20, 20])) + (int(255 * pt),))
                        im.alpha_composite(tx, (0, round(cyl + logo.height / 2 + 30 + 40 * (1 - pt))))
            im.save(os.path.join(pasta, f'{q:05d}.png'))
        print('logo:', os.path.relpath(pasta, P.d), f'{ini:.3f}-{fim:.3f}, pousa em {hit:.3f}')


# ----------------------------------------------------------------------------------------------- mix
def carregar(f, sr, mono=False):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', f, '-vn', '-ac', '1' if mono else '2', '-ar', str(sr), '-f', 'f32le', '-'], capture_output=True).stdout
    y = np.frombuffer(raw, np.float32).copy(); return y if mono else y.reshape(-1, 2)


def cmd_mix(P, a=None):
    import soundfile as sf
    SR = 48000; N = int(P.dur * SR); mc = P.cfg.get('musica', {})
    mus = carregar(P.p(mc.get('arquivo', 'audio/musica.mp3')), SR)[int(mc.get('inicio', 0) * SR):]
    for sai, entra in sorted(mc.get('emendas', []), reverse=True):          # emenda com micro-crossfade de 12 ms
        i0, i1 = int((sai - mc.get('inicio', 0)) * SR), int((entra - mc.get('inicio', 0)) * SR); xf = int(0.012 * SR)
        A, B = mus[:i0].copy(), mus[i1:].copy(); r = np.linspace(0, 1, xf)[:, None]
        A[-xf:] = A[-xf:] * (1 - r) + B[:xf] * r; mus = np.concatenate([A, B[xf:]])
    m = np.pad(mus[:N], ((0, max(0, N - len(mus))), (0, 0)))
    w = int(SR); seg = [db(m[i:i + w]) for i in range(0, N - w, w)]
    m *= 10 ** ((mc.get('nivel_db', -17.0) - np.percentile(seg, 90)) / 20)
    cmd_limites(P)
    v = np.zeros(N, np.float32); mask = np.zeros(N, np.float32)
    for f in P.falas():
        if f['em'] is None: continue
        wav = P.p('audio', 'vozes', P.base(f['arq']) + '_df.wav'); y = carregar(wav, SR, True)[int(f['a'] * SR):int(f['b'] * SR)].copy()
        fi, fo = int(0.015 * SR), int(0.020 * SR); y[:fi] *= np.linspace(0, 1, fi); y[-fo:] *= np.linspace(1, 0, fo)
        act = y[np.abs(y) > 0.003 * (np.abs(y).max() + 1e-9)]; y *= 10 ** ((-19.0 - db(act if len(act) else y)) / 20)
        i0 = int(round((f['em'] + f['a'] - f['ini']) * SR)); v[i0:i0 + len(y)] += y[:max(0, N - i0)]
        mask[max(0, i0 - int(0.12 * SR)):i0 + len(y) + int(0.30 * SR)] = 1     # música só volta 300 ms após a última sílaba
    sf.write(P.p('audio', 'voz_seca.wav'), v, SR)
    sh_ok(['ffmpeg', '-v', 'error', '-y', '-i', P.p('audio', 'voz_seca.wav'), '-af',
           'highpass=f=80,equalizer=f=250:t=q:w=1:g=-1.5,equalizer=f=3200:t=q:w=1:g=2,acompressor=threshold=-24dB:ratio=2.5:attack=8:release=120:makeup=2',
           P.p('audio', 'voz_trat.wav')])
    v = sf.read(P.p('audio', 'voz_trat.wav'))[0].astype(np.float32)[:N]; v = np.pad(v, (0, N - len(v)))
    k = int(0.15 * SR); g = 10 ** (mc.get('duck_db', -9.0) * np.convolve(mask, np.ones(k) / k, mode='same') / 20)
    mix = m * g[:, None] + v[:, None]
    lk = P.p('trabalho', 'leak.mp4')
    if P.cfg.get('transicoes') and os.path.exists(lk):
        l = carregar(lk, SR); l = np.pad(l[:N], ((0, max(0, N - len(l))), (0, 0)))
        mix += l * 10 ** (P.cfg['transicoes'].get('som_db', -12) / 20)
    fo = int(P.cfg.get('fade_final', 1.2) * SR); mix[-fo:] *= np.linspace(1, 0, fo)[:, None] ** 1.5
    sf.write(P.p('audio', 'mix_pre.wav'), mix.astype(np.float32), SR, subtype='FLOAT')
    print(f'mix ok: {P.dur:.2f}s, pico {np.abs(mix).max():.2f}')


# ----------------------------------------------------------------------------------------------- compor
def cmd_compor(P, a):
    sh_ok(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', P.p('trabalho', 'concat.txt'), '-c', 'copy', P.p('trabalho', 'base.mp4')])
    ins = ['-i', P.p('trabalho', 'base.mp4')]; fc = ['[0:v]format=gbrp[b0]']; last = '[b0]'; n = 1
    if P.cfg.get('transicoes') and os.path.exists(P.p('trabalho', 'leak.mp4')):
        ins += ['-i', P.p('trabalho', 'leak.mp4')]; fc.append(f'[{n}:v]format=gbrp[lk];{last}[lk]blend=all_mode=screen[bl]'); last = '[bl]'; n += 1
    fc.append(f'{last}format=rgba[o0]'); last = '[o0]'
    for i, c in enumerate(P.cfg.get('logos', [])):
        ini = P.tempo(c['ini']); pasta = P.p(c.get('pasta', f'motion/logo_{ini:.2f}'))
        ins += ['-framerate', str(P.fps), '-start_number', str(round(ini * P.fps)), '-i', os.path.join(pasta, '%05d.png')]
        fc.append(f'[{n}:v]setpts=PTS+{round(ini * P.fps) / P.fps}/TB[lg{i}];{last}[lg{i}]overlay=0:0:eof_action=pass[ol{i}]'); last = f'[ol{i}]'; n += 1
    fl = [P.tempo(x) for x in P.cfg.get('flashes', [])]
    if fl:      # flash branco: sobe em 0,07 s, ápice NO quadro da batida, decai ~0,25 s
        env = '+'.join(f"if(lt(T\\,{x})\\,max(0\\,1-({x}-T)/0.07)\\,exp(-(T-{x})/0.09))" for x in fl)
        fc.append(f"color=white:s=2x2:r={P.fps}:d={P.dur},format=rgba,geq=r=255:g=255:b=255:a='255*min(1\\,0.85*({env}))',scale={P.W}:{P.H}[fx];{last}[fx]overlay=0:0[fl]")
        last = '[fl]'
    for k, L in enumerate(json.load(open(P.p('legendas', 'legendas.json'))) if os.path.exists(P.p('legendas', 'legendas.json')) else []):
        d = L['fim'] - L['ini']; ins += ['-loop', '1', '-framerate', str(P.fps), '-t', f'{d:.3f}', '-i', L['png']]
        fc.append(f"[{n}:v]format=rgba,fade=in:st=0:d=0.06:alpha=1,fade=out:st={max(0, d - 0.05):.3f}:d=0.05:alpha=1,setpts=PTS+{L['ini']:.3f}/TB[c{k}];"
                  f"{last}[c{k}]overlay=0:{L['y']}:eof_action=pass[t{k}]"); last = f'[t{k}]'; n += 1
    fc.append(f'{last}format=yuv420p[v]')
    ins += ['-i', P.p('audio', 'mix_pre.wav')]
    # loudness: mede o mix e leva a -14 LUFS, limitador em -1 dBFS
    r = run(['ffmpeg', '-i', P.p('audio', 'mix_pre.wav'), '-af', 'ebur128', '-f', 'null', '-'])
    I = float(re.findall(r'I:\s+(-?[\d.]+) LUFS', r.stderr)[-1]); ganho = P.cfg.get('lufs', -14.0) - I
    out = a.saida or proxima_versao(P)
    sh_ok(['ffmpeg', '-v', 'error', '-y', *ins, '-filter_complex', ';'.join(fc), '-map', '[v]', '-map', f'{n}:a',
           '-af', f'volume={ganho:.2f}dB,alimiter=limit=0.84:attack=1:release=60:level=disabled',
           '-c:v', 'libx264', '-preset', 'slow', '-crf', '17', '-r', str(P.fps), '-pix_fmt', 'yuv420p',
           '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709',
           '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-t', f'{P.dur:.3f}', '-movflags', '+faststart', out])
    print('final:', out); return out


def proxima_versao(P):
    nome = os.path.basename(P.d.rstrip('/')); k = 1
    while os.path.exists(P.p('final', f'{nome}_v{k}.mp4')): k += 1
    return P.p('final', f'{nome}_v{k}.mp4')


# ----------------------------------------------------------------------------------------------- QA (mede o arquivo final)
def cortes_estrutura(f, fps, lim):
    fr = luma(f, w=72, h=128); z = (fr - fr.mean(1, keepdims=True)) / (fr.std(1, keepdims=True) + 1e-3)
    d = 1 - (z[1:] * z[:-1]).mean(1)
    cs = [i + 1 for i in range(len(d)) if d[i] > max(lim, 4 * np.median(d[max(0, i - 6):i + 7]))]
    return np.array(cs) / fps, fr.mean(1)


def cmd_qa(P, a):
    import librosa
    V = a.video or sorted(glob.glob(P.p('final', '*.mp4')), key=os.path.getmtime)[-1]
    fps = P.fps; Q = 1000 / fps; L = [f'# QA — {os.path.basename(V)}', '']; ok_geral = True
    y = carregar(V, 22050, True); sr = 22050; hop = 128
    S = np.abs(librosa.stft(y, n_fft=2048, hop_length=hop)); fr = librosa.fft_frequencies(sr=sr, n_fft=2048)
    low = np.log1p(S[(fr >= 30) & (fr <= 150)].sum(0)); lf = np.maximum(0, np.diff(low, prepend=low[0]))
    t = librosa.frames_to_time(np.arange(len(lf)), sr=sr, hop_length=hop)
    cs_base, _ = cortes_estrutura(P.p('trabalho', 'base.mp4'), fps, 0.30); cs_fin, lum = cortes_estrutura(V, fps, 0.45)
    tr = [P.tempo(x) for x in (P.cfg.get('transicoes') or {}).get('em', [])]
    linhas, falhas = [], []
    for f in P.beats['fortes']:
        if f['t'] > P.dur - 0.2: continue
        i0, i1 = np.searchsorted(t, f['t'] - 0.06), np.searchsorted(t, f['t'] + 0.06) + 1
        tm = float(t[i0 + int(np.argmax(lf[i0:i1]))])      # batida medida no áudio FINAL (ataque do grave)
        cb = float(cs_base[np.argmin(np.abs(cs_base - tm))]) if len(cs_base) else 1e9
        cf_ = float(cs_fin[np.argmin(np.abs(cs_fin - tm))]) if len(cs_fin) else 1e9
        eb = (cb - tm) * 1000; ef = (cf_ - tm) * 1000; coberto = any(abs(x - tm) < 0.1 for x in tr)
        ok = abs(eb) <= Q + 1.5 and (abs(ef) <= Q + 1.5 or coberto)
        linhas.append((f['id'], tm, cb, eb, ef, coberto, ok))
        if not ok: falhas.append(linhas[-1])
    e = np.array([abs(x[3]) for x in linhas])
    L.append(f"## Batida forte → troca de take: {len(linhas) - len(falhas)}/{len(linhas)} a ≤ 1 quadro "
             f"(erro médio {e.mean():.1f} ms, máx {e.max():.1f} ms) {'✅' if not falhas else '❌'}")
    for x in falhas: L.append(f'- ❌ {x[0]} batida {x[1]:.3f}: corte mais próximo {x[2]:.3f} ({x[3]:+.0f} ms) — troque o fim do take para "{x[0]}"')
    cob = [x[0] for x in linhas if x[5]]
    if cob: L.append(f'- cortes sob transição (medidos no base, brilho cobre no final; conferir com `quadros --cortes`): {", ".join(cob)}')
    ok_geral &= not falhas
    # ápices das transições e flashes
    ap = []
    for x in tr + [P.tempo(z) for z in P.cfg.get('flashes', [])]:
        q = round(x * fps); j0 = max(0, q - 8); j = j0 + int(np.argmax(lum[j0:q + 9])); ap.append((x, j - q))
    if ap:
        ruim = [x for x in ap if abs(x[1]) > 1]; ok_geral &= not ruim
        L.append(f"## Ápice das transições/flashes na batida: {'✅' if not ruim else '❌'} " + ', '.join(f'{x:.2f}s {e_:+d}q' for x, e_ in ap))
    # pretos e loudness
    bd = run(['ffmpeg', '-i', V, '-vf', 'blackdetect=d=0.03:pix_th=0.08', '-an', '-f', 'null', '-']).stderr
    pretos = [l_.split('blackdetect')[1].strip() for l_ in bd.split('\n') if 'black_start' in l_]
    ln = run(['ffmpeg', '-i', V, '-vn', '-af', 'ebur128=peak=true', '-f', 'null', '-']).stderr
    I = float(re.findall(r'I:\s+(-?[\d.]+) LUFS', ln)[-1]); TP = float(re.findall(r'Peak:\s+(-?[\d.]+) dBFS', ln)[-1])
    okl = abs(I - P.cfg.get('lufs', -14.0)) <= 1 and TP <= -0.5; ok_geral &= okl and not pretos
    L.append(f"## Quadros pretos: {'nenhum ✅' if not pretos else '❌ ' + '; '.join(pretos)}")
    L.append(f"## Volume: {I:.1f} LUFS, pico {TP:.1f} dBTP {'✅' if okl else '❌'}")
    # takes: repetição, vizinhos do mesmo clipe, cortes internos
    tk = P.takes(); av = []
    for i, x in enumerate(tk):
        for j in range(i):
            y_ = tk[j]
            if x['arq'] == y_['arq'] and x['src'] < y_['src'] + (y_['fim'] - y_['ini']) - 0.05 and y_['src'] < x['src'] + (x['fim'] - x['ini']) - 0.05 \
                    and not (x.get('fala') and y_.get('fala')):
                av.append(f'take {i} repete imagem do take {j} ({x["arq"]})')
        if i and x['arq'] == tk[i - 1]['arq'] and not x.get('fala'): av.append(f'take {i} e {i - 1}: mesmo clipe seguido ({x["arq"]}) — o corte pode parecer pulo')
    cat_f = P.p('trabalho', 'catalogo.json'); cat = json.load(open(cat_f)) if os.path.exists(cat_f) else {}
    for i, x in enumerate(tk):
        for c in cat.get(os.path.splitext(os.path.basename(P.arquivo(x['arq'])))[0], {}).get('cortes_internos', []):
            if x['src'] + 0.04 < c < x['src'] + (x['fim'] - x['ini']) - 0.04: av.append(f'take {i} ({x["arq"]}) atravessa troca de cena interna em {c}s')
    L.append(f"## Takes: {'✅ sem repetição, sem troca de cena interna' if not av else '⚠️'}"); L += [f'- {x}' for x in av]
    # falas: fim no silêncio + rosto centralizado
    if P.cfg.get('falas'):
        lt = open(P.p('trabalho', 'limites.txt')).read().strip().split('\n')[1:] if os.path.exists(P.p('trabalho', 'limites.txt')) else []
        alerta = [x for x in lt if '⚠️' in x]
        L.append(f"## Falas: fim de cada frase no silêncio ou antes da próxima palavra {'✅' if not alerta else '⚠️'}"); L += [f'- {x}' for x in alerta]
        try:
            import cv2
            cas = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml'); rr = []
            for i, x in enumerate(tk):
                if not x.get('fala'): continue
                a0, n_ = round(x['ini'] * fps), round(x['fim'] * fps) - round(x['ini'] * fps)
                fr_ = luma(P.p('trabalho', 'base.mp4'), a0 / fps, (a0 + n_) / fps, 270, 480).reshape(-1, 480, 270).astype(np.uint8); xs = []
                for im in fr_[::2]:
                    d = cas.detectMultiScale(im, 1.08, 5, minSize=(40, 40))
                    if len(d): r_ = min(d, key=lambda r: r[1]); xs.append((r_[0] + r_[2] / 2) / 270)
                if xs:
                    xs = np.array(xs); fora = float(np.mean(np.abs(xs - 0.5) > 0.12)); rr.append((i, x['arq'], xs.mean(), xs.min(), xs.max(), fora))
            ruins = [r_ for r_ in rr if r_[5] > 0.1]
            L.append(f"## Rosto nas falas (centro = 0,50): {'✅' if not ruins else '⚠️'} " + ', '.join(f'take {r_[0]} {r_[2]:.2f} ({r_[3]:.2f}-{r_[4]:.2f})' for r_ in rr))
        except ImportError:
            L.append('## Rosto: OpenCV ausente (rode scripts/instalar.sh)')
    if a.transcrever and P.cfg.get('falas'):
        # cada fala transcrita no seu trecho do FINAL (com a música por baixo): o Whisper ouve melhor trecho curto
        pal = json.load(open(P.p('falas', 'palavras.json'))); jan = {}
        for f in P.falas():
            if f['em'] is None: continue
            v0, v1 = f['em'] + f['a'] - f['ini'], f['em'] + f['b'] - f['ini']; w_ = P.p('qa', f"fala{f['i']}.wav")
            sh_ok(['ffmpeg', '-v', 'error', '-y', '-ss', f'{max(0, v0 - 0.6):.3f}', '-t', f'{v1 - v0 + 1.2:.3f}', '-i', V, '-ac', '1', '-ar', '16000', w_])
            jan[w_] = max(0, v0 - 0.6)
        res = whisper_json(list(jan))
        L.append('## Transcrição do final (cada fala termina na palavra esperada?)')
        for f in P.falas():
            # palavras da fala = as que TERMINAM dentro dos limites reais (o Whisper gruda a próxima palavra no fim)
            esp = [w for w in pal[P.base(f['arq'])] if f['a'] + 0.05 < w[1] <= f['b'] + 0.05]
            v0, v1 = f['em'] + f['a'] - f['ini'], f['em'] + f['b'] - f['ini']
            k_ = P.p('qa', f"fala{f['i']}.wav"); got = [[w[0] + jan[k_], w[1] + jan[k_], w[2]] for w in res.get(k_, [])]
            got = [w for w in got if v0 - 0.5 <= w[0] <= v1 + 0.1]
            norm = lambda s: re.sub(r'[^\wà-ú]', '', s.lower())
            gn = [norm(w[2]) for w in got]
            ok_ = bool(esp) and norm(esp[-1][2]) in gn and norm(esp[0][2]) in gn
            L.append(f"- {'✅' if ok_ else '⚠️'} {v0:.2f}s: “{' '.join(w[2] for w in got)}” (primeira/última esperadas: “{esp[0][2] if esp else '?'}” / “{esp[-1][2] if esp else '?'}”)")
    L.append(''); L.append('**Resultado: ' + ('tudo certo ✅**' if ok_geral else 'há itens ❌ para corrigir**'))
    L.append('Limitação: medição automática; não substitui assistir e ouvir. Olhe `quadros` nos cortes sob transição e nas falas.')
    open(P.p('qa', 'qa.md'), 'w').write('\n'.join(L) + '\n'); print('\n'.join(L))


def cmd_quadros(P, a):
    V = a.video or sorted(glob.glob(P.p('final', '*.mp4')), key=os.path.getmtime)[-1]
    ts = [P.tempo(x if re.fullmatch(r'[FBE]\d+.*', x) else float(x)) for x in a.em.split(',')]
    fr = sorted({max(0, round(x * P.fps) + d) for x in ts for d in ((-2, -1, 0, 1, 2) if a.cortes else (0,))})
    sel = '+'.join(f'eq(n\\,{q})' for q in fr); col = 5 if a.cortes else min(len(fr), 8)
    sh_ok(['ffmpeg', '-v', 'error', '-y', '-i', V, '-vf', f"select='{sel}',scale=216:384,tile={col}x{(len(fr) + col - 1) // col}", '-frames:v', '1', P.p('qa', 'quadros.png')])
    print('qa/quadros.png  quadros:', fr)


def cmd_tudo(P, a):
    if P.cfg.get('falas'): cmd_rostos(P)
    cmd_render(P, a)
    cmd_transicoes(P)
    if P.cfg.get('logos'):
        for c in P.cfg['logos']:
            pasta = P.p(c.get('pasta', f"motion/logo_{P.tempo(c['ini']):.2f}"))
            if not glob.glob(os.path.join(pasta, '*.png')) or a.refazer_logo: cmd_logo(P, a); break
    if P.cfg.get('falas'): cmd_limites(P)
    cmd_legendas(P); cmd_mix(P); out = cmd_compor(P, a); a.video = out
    a.transcrever = not a.sem_transcrever; cmd_qa(P, a)
    ent = os.path.join('/home/user/entregas', os.path.basename(P.d.rstrip('/'))); os.makedirs(ent, exist_ok=True)
    shutil.copy(out, ent); print('entrega:', os.path.join(ent, os.path.basename(out)))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('etapa', choices=['musica', 'catalogo', 'falas', 'limites', 'rostos', 'render', 'transicoes', 'legendas', 'logo',
                                      'mix', 'compor', 'qa', 'quadros', 'tudo'])
    ap.add_argument('takes', nargs='*', help='render: índices dos takes (padrão: todos)')
    ap.add_argument('--projeto', required=True); ap.add_argument('--arqs', default=''); ap.add_argument('--fala', action='store_true')
    ap.add_argument('--sugerir-emenda', type=float); ap.add_argument('--saida'); ap.add_argument('--video')
    ap.add_argument('--em', default=''); ap.add_argument('--cortes', action='store_true')
    ap.add_argument('--transcrever', action='store_true'); ap.add_argument('--sem-transcrever', action='store_true'); ap.add_argument('--refazer-logo', action='store_true')
    a = ap.parse_args(); P = Proj(a.projeto)
    globals()['cmd_' + a.etapa](P, a)


if __name__ == '__main__':
    main()
