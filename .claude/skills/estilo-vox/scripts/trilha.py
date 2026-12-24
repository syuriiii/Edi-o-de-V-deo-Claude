"""Trilha original (MIDI -> FluidSynth), 123 BPM: musette parisiense com pizzicato. uso: trilha.py saida.wav [segundos] [bpm]
Precisa: apt-get install fluidsynth fluid-soundfont-gm; pip install mido"""
import sys, subprocess, mido
sai, dur, bpm = sys.argv[1], float(sys.argv[2] if len(sys.argv) > 2 else 16), float(sys.argv[3] if len(sys.argv) > 3 else 123)
m = mido.MidiFile(ticks_per_beat=480); ev = []
def n(ch, nota, t, d, v): ev.append((t, 1, ch, nota, v)); ev.append((t+d, 0, ch, nota, 0))
PROG = {0: 45, 1: 32, 2: 21, 3: 9, 4: 48}   # pizzicato, baixo acústico, acordeão, glockenspiel, cordas
AC = [((57, 60, 64), 45), ((57, 60, 65), 41), ((55, 60, 64), 48), ((56, 59, 64), 40)]   # Am F C E
MEL = [(0, 76), (.75, 77), (1, 76), (1.5, 72), (2, 69), (3, 71), (3.5, 72)], [(0, 74), (.75, 76), (1, 74), (1.5, 72), (2, 69), (3, 72), (3.5, 74)], [(0, 76), (.5, 79), (1, 84), (2, 79), (2.5, 77), (3, 76), (3.5, 74)], [(0, 71), (.5, 74), (1, 76), (1.5, 80), (2, 83), (3, 80), (3.5, 76)]
bars = int(dur/(240/bpm))+1; fim = round(dur*bpm/60-2.4)
for b in range(bars):
    T = b*4; ac, bx = AC[b % 4]
    for i in range(4):
        if T+i >= fim: break
        n(1, bx+(7 if i == 2 else 0) if i % 2 == 0 else bx+12, T+i, .6, 105 if i % 2 == 0 else 60)
        for k in ac: n(0, k+12, T+i+.5, .3, 92)
        for k in (.0, .25, .5, .75): n(9, 42, T+i+k, .1, 58 if k in (0, .5) else 34)
        n(9, 36 if i % 2 == 0 else 37, T+i, .1, 104 if i % 2 == 0 else 78)
        for k in range(4): n(0, (ac*2)[(i+k) % 3]+24, T+i+k*.25, .2, 66)
    for t, p in MEL[b % 4]:
        if T+t < fim: n(2, p, T+t, .45, 84); n(3, p+12, T+t, .3, 52 if b >= 2 else 0) if b >= 2 else None
    for k in ac:
        if T < fim: n(4, k, T, min(3.9, fim-T), 46)
for ch, p in ((1, 33), (0, 69), (0, 72), (0, 76), (2, 69), (2, 76), (3, 93), (4, 57), (4, 64), (9, 36), (9, 49)): n(ch, p, fim, 2.2, 108)   # acorde final
tr = mido.MidiTrack(); m.tracks.append(tr); tr.append(mido.MetaMessage('set_tempo', tempo=mido.bpm2tempo(bpm)))
for ch, p in PROG.items(): tr.append(mido.Message('program_change', channel=ch, program=p))
a = 0
for t, on, ch, nota, v in sorted(ev, key=lambda e: (e[0], e[1])):
    k = int(t*480); tr.append(mido.Message('note_on' if on else 'note_off', channel=ch, note=nota, velocity=v, time=k-a)); a = k
m.save(sai+'.mid'); subprocess.run(['fluidsynth', '-ni', '-q', '-g', '.8', '-r', '48000', '-F', sai, '/usr/share/sounds/sf2/FluidR3_GM.sf2', sai+'.mid'], check=True)
