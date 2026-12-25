"""Build a finished creative: concat clean clips, word-synced subtitles, typographic displays,
result-print overlays (full / split), SFX and loudness normalisation."""
import os as _os
SKILL = _os.path.dirname(_os.path.abspath(__file__))
PROJ = _os.environ.get('FENIX_PROJ', _os.path.expanduser('~/projetos/fenix'))
import sys, json, re, subprocess, os, unicodedata
sys.path.insert(0, SKILL)
from mapwords import mapped
from PIL import Image, ImageDraw, ImageFont, ImageFilter

P = PROJ
BAND_Y = 1465
W, H = 1080, 1920
FONT_SEMI = '/root/.fonts/ClashDisplay-Semibold.otf'
FONT_BOLD = '/root/.fonts/CreatoDisplay-ExtraBold.otf'
FONT_MED = '/root/.fonts/ClashDisplay-Medium.otf'
ACCENT_ASS = '&H0031C5FF&'          # #FFC531 (BGR)
ACCENT_RGB = (255, 197, 49)

# ---------- speech-recognition fixes (subtitle text only) ----------
FIX = {
    'porquê?': 'por quê?', 'porquê': 'por quê',
    'maturinha': 'mentoria', 'aspaço.': 'as pás.', 'Xim': 'gente', 'copiário': 'copiar',
    'colado.': 'e colar.', 'dificuldade.': 'diferença.', 'estar': 'estiver',
}
FIX_CLIP = {'Hook 5': {'motivos': 'modelos'}}

def norm(s):
    s = unicodedata.normalize('NFKD', s.lower())
    s = ''.join(c for c in s if not unicodedata.combining(c))
    return re.sub(r'[^a-z0-9]', '', s)

def fix_case(words):
    # lowercase a capitalised word that does not start a sentence
    for i, w in enumerate(words):
        prev = words[i - 1]['w'] if i else '.'
        t = w['w']
        if i and t[:1].isupper() and t[1:2].islower() and prev[-1:] not in '.?!':
            w['w'] = t[0].lower() + t[1:]
    return words

def load_timeline(clips):
    words, bounds, t = [], [], 0.0
    for c in clips:
        ws, dur = mapped(c)
        fx = dict(FIX, **FIX_CLIP.get(c, {}))
        for w in ws:
            txt = fx.get(w['w'], w['w'])
            words.append({'w': txt, 's': w['s'] + t, 'e': w['e'] + t, 'clip': c})
        real = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0',
                                     f'{P}/clean/{c}.mov'], capture_output=True, text=True).stdout)
        bounds.append((c, t, t + real)); t += real
    return fix_case(words), bounds, t

def find(words, clip, phrase, nth=0):
    toks = [norm(x) for x in phrase.split()]
    idx = [i for i, w in enumerate(words) if w['clip'] == clip]
    hits = []
    for k in range(len(idx) - len(toks) + 1):
        if all(norm(words[idx[k + j]]['w']) == toks[j] for j in range(len(toks))):
            hits.append((idx[k], idx[k + len(toks) - 1]))
    if len(hits) <= nth:
        raise SystemExit(f'phrase not found: {clip} / {phrase}')
    a, b = hits[nth]
    return a, b

# ---------- ASS subtitles ----------
def ts(t):
    t = max(0, t); h = int(t // 3600); m = int(t % 3600 // 60); s = t % 60
    return f'{h}:{m:02d}:{s:05.2f}'

def clean_word(w):
    return w.strip().rstrip('.,;:!…').replace('...', '')

def chunks(words, maxw=3, maxc=17, bounds=()):
    out, cur = [], []
    for i, w in enumerate(words):
        cur.append(i)
        txt = ' '.join(clean_word(words[j]['w']) for j in cur)
        nxt = words[i + 1] if i + 1 < len(words) else None
        brk = (len(cur) >= maxw or len(txt) >= maxc or w['w'][-1:] in '.,?!' or nxt is None or
               nxt['s'] - w['e'] > 0.3 or any(w['s'] < bb <= nxt['s'] + 0.05 for bb in bounds))
        if nxt and not brk and len(txt + ' ' + clean_word(nxt['w'])) > maxc + 3: brk = True
        if brk: out.append(cur); cur = []
    return out

SHADOW = r'\1a&HFF&\3c&H000000&\3a&H90&\bord{b}\blur{bl}'
def ass_header():
    return f"""[Script Info]
ScriptType: v4.00+
PlayResX: {W}
PlayResY: {H}
WrapStyle: 2
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Sub,Creato Display Medium,76,&H00FFFFFF,&H00FFFFFF,&H00000000,&H00000000,0,0,0,0,100,100,-1.5,0,1,0,0,5,40,40,0,1
Style: HTop,Creato Display,86,&H00FFFFFF,&H00FFFFFF,&H00000000,&H00000000,0,0,0,0,100,100,-2,0,1,0,0,5,40,40,0,1
Style: HMain,Creato Display ExtraBold,150,&H00FFFFFF,&H00FFFFFF,&H00000000,&H00000000,0,0,0,0,100,100,-5,0,1,0,0,5,40,40,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""

def fit_size(text, font, maxw, start, minsize=70, spacing=-6):
    s = start
    while s > minsize and ImageFont.truetype(font, s).getlength(text) + spacing * len(text) > maxw: s -= 4
    return s

def dual(layer, a, b, style, tags, text):
    """text + soft-shadow copy with identical animation"""
    bord = 4 if style != 'HMain' else 6; bl = 16 if style != 'HMain' else 24
    sh = SHADOW.format(b=bord, bl=bl)
    conv = lambda x: x.replace(r'\alpha&H00&', r'\3a&H90&').replace(r'\alpha&HFF&', r'\3a&HFF&').replace(r'\alpha&H40&', r'\3a&HB8&')
    return [f'Dialogue: {layer},{ts(a)},{ts(b)},{style},,0,0,0,,{{{sh}{conv(tags)}}}{conv(text)}',
            f'Dialogue: {layer + 1},{ts(a)},{ts(b)},{style},,0,0,0,,{{{tags}}}{text}']

def build_ass(words, displays, sub_y_at, total, bounds=()):
    ev = []
    blocked = [(d['t0'], d['t1']) for d in displays]
    def push(a, b):
        for x, y in blocked:
            if a < y and b > x:
                if a < x - 0.15: b = min(b, x)
                else: a = max(a, y)
        return a, b
    ch = chunks(words, bounds=bounds)
    # merge chunks too short to read into a neighbour (never lose a word)
    merged = []
    for c in ch:
        if merged:
            prev = merged[-1]
            dur_prev = words[c[0]]['s'] - words[prev[0]]['s']
            txt = ' '.join(clean_word(words[j]['w']) for j in prev + c)
            if (dur_prev < 0.35 or len(c) == 1 and words[c[-1]]['e'] - words[c[0]]['s'] < 0.3) and len(txt) <= 24 and len(prev + c) <= 4:
                merged[-1] = prev + c; continue
        merged.append(list(c))
    ch = merged
    subs_out = []
    in_display = lambda w: any(d['t0'] - 0.05 <= w['s'] and w['e'] <= d['t1'] + 0.05 for d in displays)
    for n, c in enumerate(ch):
        c0 = words[c[0]]['s']
        end = words[ch[n + 1][0]]['s'] if n + 1 < len(ch) else words[c[-1]]['e'] + 0.4
        end = min(end, words[c[-1]]['e'] + 0.6)
        start, end = push(c0, end)
        if end - start < 0.25:
            if all(in_display(words[j]) for j in c): continue      # words already shown by the highlight
            end = max(end, start + 0.35)
        subs_out.append([start, end, ' '.join(clean_word(words[j]['w']) for j in c)])
    # one subtitle at a time: each ends before the next one starts
    subs_out.sort()
    for i in range(len(subs_out) - 1):
        subs_out[i][1] = min(subs_out[i][1], subs_out[i + 1][0] - 0.01)
    for start, end, text in subs_out:
        if end - start < 0.05: continue
        y = sub_y_at(start)
        tags = rf'\pos(540,{y})\fscx94\fscy94\alpha&H40&\t(0,110,\fscx100\fscy100\alpha&H00&)\fad(0,60)'
        ev += dual(1, start, end, 'Sub', tags, text)
    K = 0.833   # libass size -> PIL size
    FT = '/root/.fonts/CreatoDisplay-Regular.otf'; FM = '/root/.fonts/CreatoDisplay-ExtraBold.otf'
    for d in displays:
        y = d.get('y', 1340)
        top, main = d['top'], d['main']
        size = fit_size(main, FONT_BOLD, 940 / K, d.get('size', 150))
        tsize = 86; fsp_m, fsp_t = -5, -2
        a, tb, b = d['t0'], d['tb'], d['t1']
        dur = int((b - a) * 1000); d2 = int((b - tb) * 1000)
        fm = ImageFont.truetype(FM, round(size * K)); ftp = ImageFont.truetype(FT, round(tsize * K))
        def layout(text, font, sp, gapk=0.30):
            # per-glyph advances (each glyph is rendered alone), explicit word gap
            gap = font.size * gapk
            xs = []; x = 0
            for ch_ in text:
                if ch_ == ' ': xs.append(x + gap / 2); x += gap; continue
                w_ = font.getlength(ch_); xs.append(x + w_ / 2); x += w_ + sp
            W_ = x - sp; return [540 - W_ / 2 + c for c in xs], W_
        yb = int(y + size * 0.50)            # main line box bottom (\an2)
        yt = int(yb - size * 0.80)           # top line box bottom: lines touching
        # soft shadow plate behind both lines
        mx, mw = layout(main, fm, fsp_m); tx, tw = layout(top, ftp, fsp_t, 0.52)
        pw = max(mw, tw) / 2 + 70; ph_top = yt - tsize - 30; ph_bot = yb + 25
        out = max(0, dur - 160)
        ev.append(f"Dialogue: 0,{ts(a)},{ts(b)},HTop,,0,0,0,,{{\\an7\\pos(0,0)\\p1\\bord0\\1c&H000000&\\1a&HFF&\\blur45"
                  f"\\t(0,260,\\1a&HA0&)\\t({out},{dur},\\1a&HFF&)}}m {540-pw:.0f} {ph_top} l {540+pw:.0f} {ph_top} {540+pw:.0f} {ph_bot} {540-pw:.0f} {ph_bot}{{\\p0}}")
        # top line: word by word, rising out of blur
        words_t = top.split(); pos = 0
        for wi, wd in enumerate(words_t):
            i0 = top.index(wd, pos); pos = i0 + len(wd)
            wl = tx[i0] - ftp.getlength(wd[0]) / 2; wr = tx[pos - 1] + ftp.getlength(wd[-1]) / 2; cx = (wl + wr) / 2
            st = wi * 75; ex = out + wi * 20
            tags = (rf'\an2\alpha&HFF&\blur8\move({cx:.1f},{yt + 30},{cx:.1f},{yt},{st},{st + 340})'
                    rf'\t({st},{st + 340},0.5,\alpha&H00&\blur0.4)\t({ex},{ex + 140},\alpha&HFF&\blur6)')
            ev += dual(3, a, b, 'HTop', tags, wd)
        # main line: 3D flip-in, letter by letter
        out2 = max(0, d2 - 170)
        for i, ch_ in enumerate(main):
            if ch_ == ' ': continue
            cx = mx[i]; st = i * 30; ex = out2 + i * 12
            tags = (rf'\an2\fs{size}\org({cx:.1f},{yb - size * 0.45:.0f})\alpha&HFF&\blur7\frx80\fscx118\fscy118'
                    rf'\move({cx:.1f},{yb + 36},{cx:.1f},{yb},{st},{st + 420})'
                    rf'\t({st},{st + 420},0.42,\frx0\fscx100\fscy100\alpha&H00&\blur0.4)'
                    rf'\t({ex},{ex + 150},\alpha&HFF&\blur9)')
            ev += dual(5, tb, b, 'HMain', tags, ch_)
    return ass_header() + '\n'.join(ev) + '\n'

# ---------- print cards ----------
def card_png(src, width, out):
    im = Image.open(f'{P}/cards/{src}.png').convert('RGBA')
    im = im.resize((width, int(im.height * width / im.width)), Image.LANCZOS)
    r = 34; pad = 50
    mask = Image.new('L', im.size, 0); ImageDraw.Draw(mask).rounded_rectangle((0, 0, *im.size), r, fill=255)
    canvas = Image.new('RGBA', (im.width + 2 * pad, im.height + 2 * pad), (0, 0, 0, 0))
    sh = Image.new('L', canvas.size, 0)
    ImageDraw.Draw(sh).rounded_rectangle((pad, pad + 14, pad + im.width, pad + im.height + 14), r, fill=170)
    sh = sh.filter(ImageFilter.GaussianBlur(22))
    canvas.paste(Image.new('RGBA', canvas.size, (0, 0, 0, 255)), (0, 0), sh)
    canvas.paste(im, (pad, pad), mask)
    ImageDraw.Draw(canvas).rounded_rectangle((pad, pad, pad + im.width - 1, pad + im.height - 1), r,
                                             outline=(255, 255, 255, 60), width=2)
    canvas.save(out); return canvas.size, pad

def label_png(text, out):
    f = ImageFont.truetype(FONT_MED, 34)
    tw = int(f.getlength(text)); w, h = tw + 96, 72
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, w - 1, h - 1), h // 2, fill=(15, 15, 18, 200), outline=(255, 255, 255, 50), width=2)
    d.ellipse((30, h // 2 - 8, 46, h // 2 + 8), fill=ACCENT_RGB + (255,))
    d.text((62, h // 2), text, font=f, fill=(255, 255, 255, 255), anchor='lm')
    im.save(out); return im.size

def feather_mask(out, w, h, r=60):
    m = Image.new('L', (w, h), 0)
    ImageDraw.Draw(m).rounded_rectangle((r // 2, r // 2, w - r // 2, h - r // 2), r, fill=255)
    m.filter(ImageFilter.GaussianBlur(r // 2)).save(out)

# ---------- main ----------
def build(cfg):
    name, clips = cfg['name'], cfg['clips']
    work = f'{P}/work/{name}'; os.makedirs(work, exist_ok=True)
    words, bounds, total = load_timeline(clips)
    # concat clean clips
    open(f'{work}/list.txt', 'w').write(''.join(f"file '{P}/clean/{c}.mov'\n" for c in clips))
    base = f'{work}/base.mov'
    # all clips must share the same audio format before concatenation (mixed 16/24-bit PCM turns voice into noise)
    norm_dir = f'{work}/norm'; os.makedirs(norm_dir, exist_ok=True); lines = []
    for c in clips:
        nc = f'{norm_dir}/{c}.mov'
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f'{P}/clean/{c}.mov', '-map', '0:v', '-map', '0:a', '-c:v', 'copy',
                        '-c:a', 'pcm_s24le', '-ar', '48000', '-ac', '2', nc], check=True)
        lines.append(f"file '{nc}'\n")
    open(f'{work}/list.txt', 'w').write(''.join(lines))
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', f'{work}/list.txt', '-c', 'copy', base], check=True)

    displays = []
    for d in cfg.get('displays', []):
        phrase = d['top'] + ' ' + d['main']
        a, b = find(words, d['clip'], phrase, d.get('nth', 0))
        k = a + len(d['top'].split())
        t0 = words[a]['s'] - 0.04; tb = words[k]['s'] - 0.03
        t1 = max(words[b]['e'] + d.get('hold', 0.55), tb + 1.25)
        displays.append(dict(d, t0=t0, tb=tb, t1=t1))

    events = []
    for e in cfg.get('prints', []):
        a, _ = find(words, e['clip'], e['at'], e.get('nth', 0))
        t0 = words[a]['s'] - 0.05
        events.append(dict(e, t0=t0, t1=min(t0 + e.get('dur', 2.6), total - 0.05)))

    # ---- motion b-rolls (Remotion hand-drawn scenes) ----
    jobs = []
    _brs = cfg.get('brolls', [])
    _t0s = [words[find(words, x['clip'], x['at'], x.get('nth', 0))[0]]['s'] - 0.12 for x in _brs]
    for bi, br in enumerate(_brs):
        a, _ = find(words, br['clip'], br['at'], br.get('nth', 0))
        t0 = words[a]['s'] - 0.12
        # chained full-screen scenes (e.g. one student after another): hold until the next one covers it
        _nxt = [t for t in _t0s if t > t0 + 0.05]
        chain = bool(br.get('full') and _nxt and min(_nxt) - t0 < 6.5 and _brs[_t0s.index(min(_nxt))].get('full'))
        cues = []
        for c in br.get('cues', []):
            ci, _ = find(words, br['clip'], c, 0)
            cues.append(max(0, round((words[ci]['s'] - t0) * 30)))
        last = max(cues) / 30 if cues else 0
        dur = br.get('dur') or min(5.5, max(2.8, last + 1.3))
        if chain: dur = min(_nxt) - t0 + 0.3
        dur = min(dur, total - 0.05 - t0)
        out = f'{work}/broll_{bi}_{br["scene"]}.mp4'
        props = dict(br.get('props', {}), dur=dur, cues=cues, noOut=chain)
        br = {k: v for k, v in br.items() if k != 'props'}
        jobs.append({'id': br['scene'], 'props': props, 'out': out})
        events.append(dict(br, kind='broll', layout='none' if br.get('full') else 'split', mov=out, t0=t0, t1=t0 + dur))
    for bh in cfg.get('behind', []):
        a, _ = find(words, bh['clip'], bh['at'], bh.get('nth', 0))
        t0 = words[a]['s'] - 0.08; dur = bh.get('dur', 3.2)
        out = f'{work}/behind_{bh["image"].split("/")[-1]}.mov'
        events.append(dict(bh, kind='behind', layout='none', mov=out, t0=t0, t1=t0 + dur))
    def _fresh(j):
        side = j['out'] + '.props.json'
        return os.path.exists(j['out']) and os.path.exists(side) and json.load(open(side)) == j['props']
    jobs_all = jobs; jobs = [j for j in jobs if not _fresh(j)]
    if jobs:
        json.dump(jobs, open(f'{work}/jobs.json', 'w'))
        subprocess.run(['node', 'render.mjs', f'{work}/jobs.json'], cwd=_os.path.join(PROJ, 'motion'), check=True, capture_output=True)
    for j in jobs_all: json.dump(j['props'], open(j['out'] + '.props.json', 'w'))
    for e in [x for x in events if x.get('kind') == 'behind']:
        sig = [round(e['t0'], 3), round(e['t1'] - e['t0'], 3), e['image'], e['box']]; side = e['mov'] + '.sig.json'
        if os.path.exists(e['mov']) and os.path.exists(side) and json.load(open(side)) == sig: continue
        json.dump(sig, open(side, 'w'))
        subprocess.run(['python3', _os.path.join(SKILL, 'behind.py'), base, f"{e['t0']:.3f}", f"{e['t1'] - e['t0']:.3f}",
                        e['image'], json.dumps(e['box']), e['mov']], check=True)
    events.sort(key=lambda e: e['t0'])
    for i in range(len(events) - 1):   # an event never runs into the next one (chained full scenes overlap a bit: no flash of the speaker)
        ch = events[i].get('kind') == 'broll' and events[i].get('full') and events[i + 1].get('kind') == 'broll' and events[i + 1].get('full')
        events[i]['t1'] = min(events[i]['t1'], events[i + 1]['t0'] + (0.2 if ch else -0.05))
    # highlights overlapping an animation/behind-print are dropped (the visual carries the message)
    vis = [e for e in events if e.get('kind') in ('broll', 'behind')]
    displays[:] = [d for d in displays if not any(e['t0'] - 0.3 <= d['t0'] < e['t1'] for e in vis)]   # starts inside -> drop
    for d in displays:                                                                            # starts before -> end early
        for e in vis:
            if d['t0'] < e['t0'] < d['t1']: d['t1'] = e['t0'] - 0.03
    for d in displays:   # a highlight never overlaps a print entering after it
        for e in events:
            if e['t0'] > d['t0']: d['t1'] = min(d['t1'], e['t0'] - 0.02)
    def sub_y_at(t):
        for e in events:
            if e['t0'] <= t < e['t1']: return BAND_Y + 115
        return 1380
    for d in displays:
        for e in events:
            if e['t0'] <= d['t0'] < e['t1']: d['y'] = BAND_Y + 130
    open(f'{work}/subs.ass', 'w').write(build_ass(words, displays, sub_y_at, total, [t for e in events for t in (e['t0'], e['t1'])]))

    # ---- filter graph ----
    inputs = ['-i', base]; fc = []; n_in = 1
    sfx = []  # (time, file)
    fc.append('[0:v]split=3[main][b1][b2]')
    fc.append('[b1]scale=270:480,gblur=sigma=9,scale=1080:1920,eq=brightness=-0.10:saturation=0.85[blur0]')
    fc.append('[blur0]split=3[blurfull][blursplit][blurband]')
    fc.append('[b2]crop=1080:960:0:330[spk]')
    fc.append('[blursplit][spk]overlay=0:960[splitframe]')
    feather_mask(f'{work}/band.png', 1000, 230)
    inputs += ['-loop', '1', '-i', f'{work}/band.png']; band_in = n_in; n_in += 1
    fc.append('[blurband]nullsink')
    full_en = '+'.join(f"between(t,{e['t0']:.3f},{e['t1']:.3f})" for e in events if e['layout'] == 'full') or '0'
    split_en = '+'.join(f"between(t,{e['t0']:.3f},{e['t1']:.3f})" for e in events if e['layout'] == 'split') or '0'
    fc.append(f"[main][blurfull]overlay=0:0:enable='{full_en}'[s1]")
    fc.append(f"[s1][splitframe]overlay=0:0:enable='{split_en}'[s2]")
    fc.append("[s2]null[cur0]")
    cur = 'cur0'
    from motion import render as render_motion
    for ei, e in enumerate(events):
        if e.get('kind') in ('broll', 'behind'):
            mov = e['mov']
        else:
            mov = f'{work}/motion_{ei}.mov'
            render_motion(e['print'], e['layout'], e['t1'] - e['t0'], mov, e.get('src'), e.get('box'), e.get('zoom_box_w'))
        inputs += ['-i', mov]
        fc.append(f"[{n_in}:v]fps=30000/1001,setpts=PTS-STARTPTS+{e['t0']:.3f}/TB[mv{ei}]")
        fc.append(f"[{cur}][mv{ei}]overlay=0:0:eof_action=pass:enable='between(t,{e['t0']:.3f},{e['t1']:.3f})'[m{ei}]")
        cur = f'm{ei}'; n_in += 1
    if events:   # soft blur behind subtitles while a print is on screen
        any_en = '+'.join(f"between(t,{e['t0']:.3f},{e['t1']:.3f})" for e in events)
        fc.append(f"[{cur}]split[pre][bsrc];[bsrc]crop=1000:230:40:{BAND_Y},scale=250:58,gblur=sigma=6,scale=1000:230,"
                  f"eq=brightness=-0.08,format=rgba[bb];[{band_in}:v]format=gray[bm2];[bb][bm2]alphamerge[bband];"
                  f"[pre][bband]overlay=40:{BAND_Y}:enable='{any_en}':shortest=1[postband]")
        cur = 'postband'
    fc.append(f"[{cur}]ass={work}/subs.ass:fontsdir=/root/.fonts[vout]")
    # audio
    amix = ['[0:a]aformat=sample_rates=48000:channel_layouts=stereo[a0]']; labels = ['[a0]']
    for i, (t, f) in enumerate(sfx):
        inputs += ['-i', f'{P}/sfx/{f}.wav']
        vol = 0.55 if f == 'whoosh' else 0.4
        amix.append(f'[{n_in}:a]adelay={int(t * 1000)}|{int(t * 1000)},volume={vol}[x{i}]'); labels.append(f'[x{i}]'); n_in += 1
    amix.append(''.join(labels) + f'amix=inputs={len(labels)}:normalize=0:duration=first,highpass=f=70:poles=2,apad=pad_dur=1,loudnorm=I=-14:TP=-1.5:LRA=11,asetpts=N/SR/TB[aout]')
    fc += amix
    open(f'{work}/graph.txt', 'w').write(';\n'.join(fc))
    out = f"{P}/out/{name}.mp4"; os.makedirs(f'{P}/out', exist_ok=True)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', *inputs, '-filter_complex_script', f'{work}/graph.txt',
                    '-map', '[vout]', '-map', '[aout]', '-t', f'{total:.3f}', '-r', '30000/1001',
                    '-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-pix_fmt', 'yuv420p', '-profile:v', 'high',
                    '-c:a', 'aac', '-b:a', '256k', '-ar', '48000', '-movflags', '+faststart', out], check=True)
    json.dump({'displays': displays, 'prints': events, 'total': total}, open(f'{work}/plan.json', 'w'), ensure_ascii=False, indent=1)
    print('OK', out, f'{total:.1f}s')
    # revisão final (skill revisao-final): aponta palavra cortada, silêncio, respiração, retake, falha no som, qualidade
    rev = _os.path.join(SKILL, '..', '..', 'revisao-final', 'scripts', 'revisar.py')
    if subprocess.run([sys.executable, rev, out]).returncode:
        print('REVISÃO FINAL: resolva os itens acima antes de entregar', out)

if __name__ == '__main__':
    cfgs = json.load(open(sys.argv[1]))
    for c in cfgs:
        if len(sys.argv) < 3 or c['name'] in sys.argv[2:]: build(c)
