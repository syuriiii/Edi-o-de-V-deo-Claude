#!/usr/bin/env python3
"""Professional Audio Restoration — restaura voz de gravação ruim com IA aberta, sem perder naturalidade.

Uso:
  restaurar.py ENTRADA(.wav/.mp3/.mp4/.mov) --saida SAIDA [--motor auto|mossformer2|deepfilter|resemble|nenhum]
               [--lufs -14] [--tp -1] [--wet auto|0..1] [--dispositivo auto|cpu|cuda] [--relatorio rel.md]
               [--sem-validacao-fala] [--so-analisar]
Se ENTRADA for vídeo, a saída é o mesmo vídeo com o áudio tratado (vídeo copiado bit a bit: -c:v copy).

Pipeline:
 1. análise (ruído de fundo, SNR, banda/abafamento, reverberação, clipping, sibilância)
 2. escolha do motor e da intensidade (wet) a partir da análise
 3. IA: MossFormer2_SE_48K (ClearerVoice-Studio) | DeepFilterNet3 | Resemble-Enhance (opcional, GPU)
 4. mistura wet/dry (preserva timbre, respiração e finais de frase)
 5. masterização suave: passa-alta, EQ (lama/presença/ar), de-esser, compressão 2:1, loudnorm 2 passadas (-14 LUFS, -1 dBTP)
 6. validação original x tratado: sincronia (atraso), palavras (Whisper), finais de frase, timbre (LTAS), artefato
    metálico (planura espectral), loudness/true peak. Se reprovar: reduz o wet; no limite, mantém o original (só master).
 7. relatório + arquivo A/B (trechos alternados original/tratado) para ouvir.
"""
import argparse, json, os, subprocess, sys, tempfile, shutil, math
import numpy as np, soundfile as sf

SR = 48000
AQUI = os.path.dirname(os.path.abspath(__file__))


def sh(cmd, **k):
    return subprocess.run(cmd, check=True, capture_output=True, text=True, **k)


def eh_video(p):
    r = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v', '-show_entries', 'stream=codec_type', '-of', 'csv=p=0', p],
                       capture_output=True, text=True)
    return 'video' in r.stdout and not p.lower().endswith(('.mp3', '.wav', '.flac', '.m4a', '.aac', '.ogg'))


def carregar(p):
    tmp = tempfile.mktemp(suffix='.wav')
    sh(['ffmpeg', '-v', 'error', '-y', '-i', p, '-vn', '-ac', '1', '-ar', str(SR), '-c:a', 'pcm_f32le', tmp])
    a, _ = sf.read(tmp, dtype='float32'); os.remove(tmp); return a


# ------------------------------------------------------------------ 1. análise
def frames_db(a, hop=480, win=960):
    n = max(1, (len(a) - win) // hop)
    idx = np.arange(win)[None, :] + hop * np.arange(n)[:, None]
    return 10 * np.log10(np.mean(a[idx] ** 2, 1) + 1e-12)


def ltas(a, nfft=4096):
    from scipy.signal import welch
    f, p = welch(a, SR, nperseg=nfft)
    return f, 10 * np.log10(p + 1e-20)


def analisar(a):
    db = frames_db(a)
    piso = float(np.percentile(db, 10)); fala = float(np.percentile(db, 95))
    voz = db > piso + 0.5 * (fala - piso)
    f, L = ltas(a)
    pw = 10 ** (L / 10); c = np.cumsum(pw) / pw.sum()
    rolloff = float(f[np.searchsorted(c, 0.985)])
    hf = float(10 * np.log10(pw[(f > 5000) & (f < 12000)].sum() / pw[(f > 300) & (f < 3000)].sum()))
    sib = float(10 * np.log10(pw[(f > 5000) & (f < 9000)].sum() / pw[(f > 1000) & (f < 4000)].sum()))
    # reverberação: queda média de energia nos 300 ms após o fim de cada trecho de voz (dB/s -> RT60 aproximado)
    quedas = []
    ends = np.where(voz[:-1] & ~voz[1:])[0]
    for e in ends:   # só pausas reais (>=300 ms sem voz) depois de fala forte
        if e + 35 > len(db) or voz[e + 1:e + 31].any() or db[e - 3:e + 1].max() - piso < 20: continue
        seg = db[e:e + 30]; k = np.arange(len(seg)) * 0.01
        fim = np.argmax(seg < piso + 3) or 30
        if fim < 3: continue
        sl = np.polyfit(k[:fim], seg[:fim], 1)[0]
        if sl < 0: quedas.append(-sl)
    rt60 = float(min(3.0, 60 / np.median(quedas))) if len(quedas) >= 3 else 0.0
    clip = float(np.mean(np.abs(a) > 0.985) * 100)
    return dict(piso_db=round(piso, 1), fala_db=round(fala, 1), snr_db=round(fala - piso, 1), rolloff_hz=round(rolloff),
                agudos_rel_db=round(hf, 1), sibilancia_db=round(sib, 1), rt60_s=round(rt60, 2), clipping_pct=round(clip, 3),
                dur_s=round(len(a) / SR, 2))


def decidir(an, motor, wet):
    motivos = []
    precisa_ia = an['snr_db'] < 45 or an['piso_db'] > -62 or an['rt60_s'] > 0.45
    if an['snr_db'] < 45: motivos.append(f"ruído de fundo (SNR {an['snr_db']} dB)")
    if an['rt60_s'] > 0.45: motivos.append(f"eco/reverberação (RT60≈{an['rt60_s']} s)")
    abafado = an['agudos_rel_db'] < -28 or an['rolloff_hz'] < 7000
    if abafado: motivos.append(f"voz abafada (rolloff {an['rolloff_hz']} Hz)")
    if motor == 'auto':
        if not precisa_ia and not abafado: motor = 'nenhum'
        elif an['rt60_s'] > 0.45 or an['snr_db'] < 30: motor = 'mossformer2'   # mais forte em ruído pesado + reverb
        else: motor = 'deepfilter'                                            # mais leve e preserva mais o timbre
    if wet == 'auto':
        wet = 0.9 if an['snr_db'] < 25 else 0.8 if an['snr_db'] < 40 else 0.65
    return motor, float(wet), abafado, motivos


# ------------------------------------------------------------------ 3. motores de IA
def disp(d):
    if d != 'auto': return d
    try:
        import torch; return 'cuda' if torch.cuda.is_available() else 'cpu'
    except Exception: return 'cpu'


def ia_mossformer2(a, dev):
    from clearvoice import ClearVoice
    d = tempfile.mkdtemp(); i = os.path.join(d, 'in.wav'); o = os.path.join(d, 'out.wav'); sf.write(i, a, SR)
    cwd = os.getcwd(); os.chdir(os.path.expanduser('~/.cache')); os.makedirs('clearvoice', exist_ok=True); os.chdir('clearvoice')
    try:
        cv = ClearVoice(task='speech_enhancement', model_names=['MossFormer2_SE_48K'])
        r = cv(input_path=i, online_write=False); cv.write(r, output_path=o)
    finally: os.chdir(cwd)
    b, sr = sf.read(o, dtype='float32'); shutil.rmtree(d, True)
    return b if b.ndim == 1 else b.mean(1)


def _df_dir():
    d = os.path.expanduser('~/.cache/DeepFilterNet/DeepFilterNet3')
    ck = os.path.join(d, 'checkpoints', 'model_120.ckpt.best')
    if not os.path.exists(ck):   # pesos oficiais (Apache-2.0) espelhados no HuggingFace; o zip do GitHub nem sempre baixa
        os.makedirs(os.path.dirname(ck), exist_ok=True)
        from huggingface_hub import hf_hub_download
        from safetensors.torch import load_file; import torch
        shutil.copy(hf_hub_download('fal/DeepFilterNet3', 'config.ini'), os.path.join(d, 'config.ini'))
        torch.save(load_file(hf_hub_download('fal/DeepFilterNet3', 'model.safetensors')), ck)
    return d


def ia_deepfilter(a, dev):
    import torch
    from df.enhance import enhance, init_df
    m, st, _ = init_df(_df_dir(), log_level='ERROR')
    assert st.sr() == SR
    return enhance(m, st, torch.from_numpy(a.copy())[None])[0].numpy()


def ia_resemble(a, dev):
    # opcional (Python ≤3.11 + GPU recomendada): pip install resemble-enhance
    import torch
    from resemble_enhance.enhancer.inference import enhance as renh
    w = torch.from_numpy(a.copy())
    o, sr = renh(w, SR, dev, nfe=32, solver='midpoint', lambd=0.5, tau=0.5)
    o = o.cpu().numpy()
    if sr != SR:
        from scipy.signal import resample_poly; o = resample_poly(o, SR, sr)
    return o.astype(np.float32)


MOTORES = {'mossformer2': ia_mossformer2, 'deepfilter': ia_deepfilter, 'resemble': ia_resemble}


def alinhar(ref, b):
    """garante mesmo tamanho e atraso zero (sincronia labial)"""
    b = b[:len(ref)] if len(b) >= len(ref) else np.pad(b, (0, len(ref) - len(b)))
    lag = atraso(ref, b)
    if lag: b = np.roll(b, -lag);
    return b, lag


def env(a, hop=240):
    n = len(a) // hop; return np.sqrt(np.mean(a[:n * hop].reshape(n, hop) ** 2, 1))


def atraso(x, y, maxlag=2400):
    ex, ey = env(x), env(y); ex = ex - ex.mean(); ey = ey - ey.mean()
    m = maxlag // 240; c = [np.dot(ex[max(0, -k):len(ex) - max(0, k)], ey[max(0, k):len(ey) - max(0, -k)]) for k in range(-m, m + 1)]
    return int((np.argmax(c) - m) * 240)


# ------------------------------------------------------------------ 5. masterização
def master(a, abafado, sib, lufs, tp, sai):
    d = tempfile.mkdtemp(); i = os.path.join(d, 'i.wav'); sf.write(i, a, SR, subtype='FLOAT')
    eq = ['highpass=f=70:poles=2', 'equalizer=f=250:t=q:w=1.1:g=-2', 'equalizer=f=3400:t=q:w=1.2:g=' + ('3.5' if abafado else '2'),
          'highshelf=f=9500:g=' + ('3' if abafado else '1.5')]
    if sib > -14: eq.append('deesser=i=0.35:m=0.5:f=0.5')
    eq.append('acompressor=threshold=-22dB:ratio=2:attack=12:release=180:knee=6:makeup=2')
    ch = ','.join(eq)
    r = subprocess.run(['ffmpeg', '-hide_banner', '-y', '-i', i, '-af', ch + f',loudnorm=I={lufs}:TP={tp}:LRA=9:print_format=json', '-f', 'null', '-'],
                       capture_output=True, text=True).stderr
    js = json.loads(r[r.rindex('{'):r.rindex('}') + 1])
    ln = (f"loudnorm=I={lufs}:TP={tp}:LRA=9:measured_I={js['input_i']}:measured_TP={js['input_tp']}:measured_LRA={js['input_lra']}"
          f":measured_thresh={js['input_thresh']}:offset={js['target_offset']}:linear=true")
    sh(['ffmpeg', '-v', 'error', '-y', '-i', i, '-af', ch + ',' + ln + f',alimiter=limit={10 ** (tp / 20):.4f}:level=false', '-ar', str(SR), '-c:a', 'pcm_f32le', sai])
    shutil.rmtree(d, True)
    b, _ = sf.read(sai, dtype='float32'); return b


def medir_loud(p):
    r = subprocess.run(['ffmpeg', '-hide_banner', '-i', p, '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True).stderr
    I = float(r.split('I:')[-1].split('LUFS')[0]); P = float(r.split('Peak:')[-1].split('dBFS')[0]); return I, P


# ------------------------------------------------------------------ 6. validação
def palavras(a, modelo='small'):
    from faster_whisper import WhisperModel
    global _W
    if '_W' not in globals(): _W = WhisperModel(modelo, device='cpu', compute_type='int8')
    from scipy.signal import resample_poly
    x = resample_poly(a, 1, 3).astype(np.float32)
    s, _ = _W.transcribe(x, language=None, word_timestamps=True, vad_filter=False, condition_on_previous_text=False)
    return [(w.start, w.end, w.word.strip().lower().strip('.,!?;:"')) for seg in s for w in seg.words]


def comparar(orig, trat, falas=True):
    rel = {}; ok = True
    rel['atraso_ms'] = round(atraso(orig, trat) / SR * 1000, 1)
    if abs(rel['atraso_ms']) > 10: ok = False; rel['falha_sync'] = True
    # timbre: LTAS 1/3 de oitava normalizado (200 Hz–5 kHz)
    f, Lo = ltas(orig); _, Lt = ltas(trat)
    bands = [200 * 2 ** (k / 3) for k in range(0, 15)]
    dif = []
    for lo, hi in zip(bands[:-1], bands[1:]):
        m = (f >= lo) & (f < hi); dif.append(np.mean(Lt[m]) - np.mean(Lo[m]))
    dif = np.array(dif) - np.median(dif); rel['timbre_desvio_db'] = round(float(np.abs(dif).max()), 1)
    if rel['timbre_desvio_db'] > 9: ok = False; rel['falha_timbre'] = True
    # artefato metálico: planura espectral nos trechos de voz (muito tonal/esburacado = metálico)
    from scipy.signal import stft
    def plan(x):
        fr, _, Z = stft(x, SR, nperseg=1024); P = (np.abs(Z) ** 2 + 1e-12)[(fr > 300) & (fr < 7000)]; e = P.sum(0); v = e > np.percentile(e, 60)
        return float(np.mean(np.exp(np.mean(np.log(P[:, v]), 0)) / np.mean(P[:, v], 0)))
    po, pt = plan(orig), plan(trat); rel['planura_orig'] = round(po, 4); rel['planura_trat'] = round(pt, 4)
    # Ruído AUMENTA a planura; tirar ruído a faz cair, e isso não é "metálico". Por isso o limite usa no máximo a planura
    # de uma voz limpa (0,009 medido em 300-7000 Hz: limpa 0,009-0,012; tratada boa 0,004-0,008; estragada 0,0003).
    if pt < min(po, 0.009) * 0.35: ok = False; rel['falha_metalico'] = True
    # finais de frase / respirações: energia nos 150 ms finais de cada trecho de voz (nível casado)
    do, dt = frames_db(orig), frames_db(trat); g = np.median(dt[do > np.percentile(do, 70)] - do[do > np.percentile(do, 70)])
    piso = np.percentile(do, 10); voz = do > piso + 0.4 * (np.percentile(do, 95) - piso)
    ends = np.where(voz[:-1] & ~voz[1:])[0]; perdas = []
    for e in ends:
        a0 = max(0, e - 15); perdas.append(float(np.mean(dt[a0:e + 1]) - g - np.mean(do[a0:e + 1])))
    rel['finais_pior_db'] = round(min(perdas), 1) if perdas else 0
    if perdas and min(perdas) < -14: ok = False; rel['falha_finais'] = True
    if falas:
        wo = palavras(orig); wt = palavras(trat)
        so = [w[2] for w in wo]; st = [w[2] for w in wt]
        import difflib
        sm = difflib.SequenceMatcher(None, so, st); iguais = sum(b.size for b in sm.get_matching_blocks())
        rel['palavras_orig'] = len(so); rel['palavras_trat'] = len(st)
        perd = [so[i] for tag, i1, i2, j1, j2 in sm.get_opcodes() if tag in ('delete', 'replace') for i in range(i1, i2)]
        rel['palavras_perdidas'] = perd[:20]; rel['fidelidade_fala'] = round(iguais / max(1, len(so)), 3)
        if rel['fidelidade_fala'] < 0.95: ok = False; rel['falha_fala'] = True
    return ok, rel


def ab(orig, trat, sai, trecho=4.0):
    n = int(trecho * SR); g = 10 ** ((np.percentile(frames_db(trat), 95) - np.percentile(frames_db(orig), 95)) / 20)
    partes = []
    for k in range(0, min(len(orig), 40 * SR), 2 * n):
        partes += [orig[k:k + n] * g, np.zeros(int(0.25 * SR)), trat[k:k + n], np.zeros(int(0.5 * SR))]
    sf.write(sai, np.concatenate(partes), SR)


# ------------------------------------------------------------------ principal
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('entrada'); ap.add_argument('--saida', required=True)
    ap.add_argument('--motor', default='auto', choices=['auto', 'mossformer2', 'deepfilter', 'resemble', 'nenhum'])
    ap.add_argument('--wet', default='auto'); ap.add_argument('--lufs', type=float, default=-14); ap.add_argument('--tp', type=float, default=-1)
    ap.add_argument('--dispositivo', default='auto'); ap.add_argument('--relatorio'); ap.add_argument('--sem-validacao-fala', action='store_true')
    ap.add_argument('--so-analisar', action='store_true')
    a = ap.parse_args()
    orig = carregar(a.entrada); an = analisar(orig)
    motor, wet, abafado, motivos = decidir(an, a.motor, a.wet)
    print('análise:', json.dumps(an, ensure_ascii=False)); print('decisão:', motor, 'wet', wet, '|', '; '.join(motivos) or 'gravação já limpa')
    if a.so_analisar: return
    dev = disp(a.dispositivo); tent = []
    base = os.path.splitext(a.saida)[0]; tmpw = base + '_voz_tratada.wav'
    ia = None; final = None; escolha = None
    if motor != 'nenhum':
        try:
            ia, lag = alinhar(orig, MOTORES[motor](orig, dev)); print(f'IA {motor} ok (atraso corrigido {lag} amostras)')
        except Exception as e:
            print('motor falhou:', e, '-> tentando alternativa')
            alt = 'deepfilter' if motor != 'deepfilter' else 'mossformer2'
            try: ia, lag = alinhar(orig, MOTORES[alt](orig, dev)); motor = alt
            except Exception as e2: print('alternativa falhou:', e2); motor = 'nenhum'
    wets = [w for w in [wet, round(wet * 0.7, 2), round(wet * 0.45, 2)] if w > 0.1] if ia is not None else []
    for w in wets + [0.0]:
        mix = orig if w == 0 else w * ia + (1 - w) * orig
        out = master(mix, abafado, an['sibilancia_db'], a.lufs, a.tp, tmpw)
        ok, rel = comparar(master(orig, abafado, an['sibilancia_db'], a.lufs, a.tp, base + '_ref.wav'), out, not a.sem_validacao_fala)
        rel['wet'] = w; tent.append(rel); print(('APROVADO' if ok else 'reprovado'), json.dumps(rel, ensure_ascii=False))
        if ok: final = out; escolha = w; break
    if final is None: final = out; escolha = 0.0
    os.remove(base + '_ref.wav')
    I, P = medir_loud(tmpw)
    ab(orig, final, base + '_AB.wav')
    if eh_video(a.entrada):   # vídeo: copia a imagem bit a bit, troca só o áudio
        sh(['ffmpeg', '-v', 'error', '-y', '-i', a.entrada, '-i', tmpw, '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '320k',
            '-shortest', '-movflags', '+faststart', a.saida])
    else:
        ext = os.path.splitext(a.saida)[1].lower()
        if ext == '.wav': shutil.copy(tmpw, a.saida)
        else: sh(['ffmpeg', '-v', 'error', '-y', '-i', tmpw, '-b:a', '320k', a.saida])
    r = [f"# Restauração de áudio — {os.path.basename(a.entrada)}", '', '## Análise', '```json', json.dumps(an, indent=1, ensure_ascii=False), '```',
         f"Problemas: {'; '.join(motivos) or 'nenhum relevante'}", '', f"## Tratamento\n- motor: **{motor}** · dispositivo: {dev}",
         f"- intensidade final (wet): **{escolha}** {'(original preservado: a IA prejudicaria a naturalidade)' if escolha == 0 and motor != 'nenhum' else ''}",
         '- master: passa-alta 70 Hz, EQ suave (−2 dB 250 Hz, presença 3,4 kHz, ar 9,5 kHz), de-esser se preciso, compressão 2:1, loudnorm 2 passadas',
         f"- saída: **{I:.1f} LUFS**, pico {P:.1f} dBFS (alvo {a.lufs} LUFS / {a.tp} dBTP)", '', '## Validação original × tratado']
    for t in tent: r.append('- ' + json.dumps(t, ensure_ascii=False))
    r += ['', f"Ouça o A/B: `{base}_AB.wav` (4 s original → 4 s tratado, alternando)."]
    rp = a.relatorio or base + '_relatorio.md'; open(rp, 'w').write('\n'.join(r)); print('relatório:', rp)
    print(f'saída: {a.saida} | {I:.1f} LUFS, pico {P:.1f} dBFS | wet {escolha}')


if __name__ == '__main__':
    main()
