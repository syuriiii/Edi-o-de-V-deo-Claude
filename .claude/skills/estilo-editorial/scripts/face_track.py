"""Face track of a talking-head clip -> JSON [{t, x, y, w}] (fractions), smoothed. Used to zoom/crop ON the face.
usage: face_track.py clip.mp4 out.json [--step 0.25]"""
import sys, json, subprocess, argparse, numpy as np, cv2
ap = argparse.ArgumentParser(); ap.add_argument("clip"); ap.add_argument("out"); ap.add_argument("--step", type=float, default=0.25); a = ap.parse_args()
fr = cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_frontalface_default.xml")
pr = cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_profileface.xml")
cap = cv2.VideoCapture(a.clip); fps = cap.get(cv2.CAP_PROP_FPS); n = int(cap.get(cv2.CAP_PROP_FRAME_COUNT)); every = max(1, int(round(a.step * fps)))
pts = []; i = 0
while True:
    ok, f = cap.read()
    if not ok: break
    if i % every == 0:
        g = cv2.cvtColor(cv2.resize(f, (360, 640)), cv2.COLOR_BGR2GRAY); g = cv2.createCLAHE(2.0, (8, 8)).apply(g)
        d = list(fr.detectMultiScale(g, 1.1, 5, minSize=(50, 50)))
        if not d: d = list(pr.detectMultiScale(g, 1.1, 5, minSize=(50, 50))) + [(360 - x - w, y, w, h) for (x, y, w, h) in pr.detectMultiScale(cv2.flip(g, 1), 1.1, 5, minSize=(50, 50))]
        if d:
            x, y, w, h = max(d, key=lambda r: r[2] * r[3]); pts.append([i / fps, (x + w / 2) / 360, (y + h / 2) / 640, w / 360])
        else: pts.append([i / fps, None, None, None])
    i += 1
P = np.array([[p[0]] + [np.nan if v is None else v for v in p[1:]] for p in pts], float)
for c in (1, 2, 3):  # fill gaps + smooth (moving median then mean)
    v = P[:, c]; ok = ~np.isnan(v); v[~ok] = np.interp(P[~ok, 0], P[ok, 0], v[ok]) if ok.any() else 0.5
    k = 5; v = np.array([np.median(v[max(0, j - k):j + k + 1]) for j in range(len(v))]); P[:, c] = np.convolve(np.pad(v, 3, mode="edge"), np.ones(7) / 7, "valid")
json.dump([dict(t=round(r[0], 3), x=round(r[1], 4), y=round(r[2], 4), w=round(r[3], 4)) for r in P], open(a.out, "w"))
print(f"{len(P)} samples, detected {int((~np.isnan(np.array([np.nan if p[1] is None else 1 for p in pts]))).sum())}; x {P[:,1].min():.2f}-{P[:,1].max():.2f}  y {P[:,2].min():.2f}-{P[:,2].max():.2f}")
