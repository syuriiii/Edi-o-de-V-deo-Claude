"""Trilha original reflexiva (piano + cordas + coro, cresce na virada e resolve no fim). MIDI -> FluidSynth.
uso: trilha_reflexiva.py saida.wav duração virada_s final_s   (virada = momento do chamado; final = palavra que fecha o vídeo)
O andamento é calculado para a virada cair no começo de um compasso."""
import sys, subprocess, mido
sai = sys.argv[1]; dur, vir, fim_s = map(float, sys.argv[2:5])
nb = min(range(2, 40), key=lambda b: abs(vir/b-3.2)); bpm = 240/(vir/nb); s2b = lambda s: s*bpm/60; fim = round(s2b(fim_s)*2)/2; print(f'{bpm:.1f} bpm, virada no compasso {nb}')
m = mido.MidiFile(ticks_per_beat=480); ev = []
def n(ch, nota, t, d, v):
    if t < fim: d = min(d, fim-t)
    ev.append((t, 1, ch, nota, int(v))); ev.append((t+d, 0, ch, nota, 0))
PROG = {0: 0, 1: 48, 2: 42, 3: 52, 4: 47, 5: 46}   # piano, cordas, violoncelo, coro, tímpano, harpa
A = [(47, 54, 59, 62, 66), (43, 50, 59, 62, 67), (50, 57, 62, 66, 69), (45, 52, 57, 61, 64)]     # Bm G D A
B = [(43, 50, 59, 62, 67), (45, 52, 61, 64, 69), (47, 54, 62, 66, 71), (43, 50, 59, 62, 67)]     # G A Bm G -> resolve em D
MEL = [[(0, 78), (1.5, 76), (2, 74), (3, 73)], [(0, 74), (2, 71), (3, 74)], [(0, 78), (1.5, 81), (2, 78), (3, 76)], [(0, 76), (2, 73), (3, 74)]]
MB = [[(0, 83), (1.5, 81), (2, 79), (3, 78)], [(0, 81), (1.5, 78), (2, 76), (3, 73)], [(0, 78), (1, 81), (2, 86), (3, 85)], [(0, 83), (2, 79)]]
for b in range(int(fim/4)+1):
    T = b*4; alto = b >= nb; ac = (B[(b-nb) % 4] if alto else A[b % 4]); f = 1.18 if alto else (.88 if b < nb-2 else .8)
    if T >= fim: break
    for i, k in enumerate((0, 1, 2, 3, 4, 3, 2, 1)):
        if T+i*.5 < fim: n(0, ac[k]+(12 if k > 1 else 0), T+i*.5, 1.6, (74 if i % 4 == 0 else 58)*f); alto and n(5, ac[k]+12, T+i*.5, 1, 52)
    n(0, ac[0]-12, T, 3.9, 78*f)
    for k in ac[1:]: n(1, k, T, 4, 62*f)
    n(1, ac[0]-12, T, 4, 66*f)
    if b >= 2 or alto:
        for t, p in (MB[(b-nb) % 4] if alto else MEL[b % 4]):
            if T+t < fim: n(0, p, T+t, 1.6, 88*f); n(2, p-24, T+t, 1.4, 70*f) if b >= 4 else None
    if alto: [n(3, k+12, T, 4, 66) for k in ac[2:]]; n(4, ac[0]-12 if ac[0] > 45 else ac[0], T, 2, 78)
n(4, 38, 0, 3, 92)
for i in range(8): n(4, 45, nb*4-2+i*.25, .25, 34+i*7)
for ch, ns, v in ((0, (38, 50, 57, 62, 66, 74, 78), 88), (1, (38, 50, 57, 62, 66), 82), (3, (62, 66, 69, 74), 76), (4, (38,), 98), (2, (50,), 80)):
    for p in ns: n(ch, p, fim, s2b(dur)-fim+1, v)
tr = mido.MidiTrack(); m.tracks.append(tr); tr.append(mido.MetaMessage('set_tempo', tempo=mido.bpm2tempo(bpm)))
for ch, p in PROG.items(): tr.append(mido.Message('program_change', channel=ch, program=p)); tr.append(mido.Message('control_change', channel=ch, control=91, value=88))
a = 0
for t, on, ch, nota, v in sorted(ev, key=lambda e: (e[0], e[1])):
    k = int(t*480); tr.append(mido.Message('note_on' if on else 'note_off', channel=ch, note=nota, velocity=min(v, 120), time=k-a)); a = k
m.save(sai+'.mid'); subprocess.run(['fluidsynth', '-ni', '-q', '-g', '.7', '-o', 'synth.reverb.room-size=.8', '-o', 'synth.reverb.level=.8', '-r', '48000', '-F', sai+'.bruto.wav', '/usr/share/sounds/sf2/FluidR3_GM.sf2', sai+'.mid'], check=True)
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', sai+'.bruto.wav', '-t', str(dur), '-af', 'acompressor=threshold=-34dB:ratio=3.5:attack=25:release=350:makeup=10,equalizer=f=2600:t=q:w=1:g=-2,alimiter=limit=.8', '-ar', '48000', sai], check=True)   # nivela: a trilha não some nos trechos calmos
