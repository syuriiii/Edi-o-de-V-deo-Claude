"""
Renderiza as cenas do Festival FJU em MP4 1080x1920, 30 fps, H.264 yuv420p + AAC 48 kHz, faststart.

Uso:
  python src/render.py                       # todas as cenas
  python src/render.py principal --preview   # meia resolucao, sem motion blur (rapido)
  python src/render.py principal --frames 0.8,1.5,2.4   # exporta PNGs desses instantes
  python src/render.py principal --no-safe   # sem a reducao de area segura (quadro final = arte 1:1)
"""
import argparse, os, subprocess, sys, time
import numpy as np, cv2
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from engine import W, H, FPS, safe_frame, ROOT
from scenes import Assets, SCENES
from audio import render_audio

def render_frame(scene, i, preview=False):
    t = i / FPS
    ns = 1 if preview else scene.subsamples(t)
    if ns == 1:
        c = scene.frame(t)
    else:
        shutter = 0.5 / FPS                          # 180 graus
        c = np.zeros((H, W, 3), np.float32)
        for k in range(ns):
            c += scene.frame(t + (k + 0.5) / ns * shutter - shutter / 2)
        c /= ns
    return c

def post(scene, c, safe=True):
    if safe: c = safe_frame(c, *scene.safe)
    return (np.clip(c, 0, 1) * 255 + 0.5).astype(np.uint8)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('scenes', nargs='*', default=list(SCENES))
    ap.add_argument('--preview', action='store_true')
    ap.add_argument('--frames', default=None)
    ap.add_argument('--no-safe', action='store_true')
    ap.add_argument('--out', default=os.path.join(ROOT, 'render'))
    ap.add_argument('--range', default=None, help='a,b quadros (para render paralelo em partes)')
    args = ap.parse_args()
    os.makedirs(args.out, exist_ok=True)
    assets = Assets()
    for name in args.scenes:
        sc = SCENES[name](assets)
        if args.frames:
            for ts in args.frames.split(','):
                i = int(round(float(ts) * FPS))
                img = post(sc, render_frame(sc, i, args.preview), not args.no_safe)
                cv2.imwrite(os.path.join(args.out, f'{name}_t{float(ts):05.2f}.png'), img)
            continue
        N = int(round(sc.T * FPS))
        a, b = (0, N) if not args.range else map(int, args.range.split(','))
        wav = os.path.join(args.out, f'{name}.wav')
        if a == 0:
            pk = render_audio(sc, wav); print(f'{name}: audio pico {pk:.2f} dBFS', flush=True)
        suffix = '' if not args.range else f'_part{a:04d}'
        vid = os.path.join(args.out, f'{name}{suffix}{"_preview" if args.preview else ""}.mp4')
        ow, oh = (W // 2, H // 2) if args.preview else (W, H)
        cmd = ['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{ow}x{oh}',
               '-r', str(FPS), '-i', '-']
        if not args.range: cmd += ['-i', wav, '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-shortest']
        cmd += ['-c:v', 'libx264', '-preset', 'slow', '-crf', '15', '-pix_fmt', 'yuv420p', '-profile:v', 'high',
                '-movflags', '+faststart', '-r', str(FPS), vid]
        ff = subprocess.Popen(cmd, stdin=subprocess.PIPE)
        t0 = time.time()
        for i in range(a, b):
            img = post(sc, render_frame(sc, i, args.preview), not args.no_safe)
            if args.preview: img = cv2.resize(img, (ow, oh), interpolation=cv2.INTER_AREA)
            ff.stdin.write(img.tobytes())
            if i % 30 == 0: print(f'{name} quadro {i}/{N}  {time.time() - t0:.0f}s', flush=True)
        ff.stdin.close(); ff.wait()
        print(f'{name}: ok -> {vid} ({time.time() - t0:.0f}s)', flush=True)

if __name__ == '__main__':
    main()
