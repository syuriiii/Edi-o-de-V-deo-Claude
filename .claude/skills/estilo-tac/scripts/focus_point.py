"""Where is the subject? -> objectPosition for reframing a 16:9 clip into a vertical window/split.
usage: focus_point.py clip.mp4 [--samples 6]
Faces (frontal+profile, CLAHE) weighted by size; fallback = centre of mass of a detail/saliency map.
Prints JSON {"x":0.27,"y":0.40,"faces":n} -> use as objectPosition `${x*100}% ${y*100}%`."""
import sys, json, subprocess, io, argparse, numpy as np, cv2
from PIL import Image
ap = argparse.ArgumentParser(); ap.add_argument("clip"); ap.add_argument("--samples", type=int, default=6); a = ap.parse_args()
dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", a.clip], capture_output=True, text=True).stdout)
fr = cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_frontalface_default.xml")
pr = cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_profileface.xml")
up = cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_upperbody.xml")
pts = []; nf = 0; sal = []
for k in range(a.samples):
    t = dur * (k + 0.5) / a.samples
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(t), "-i", a.clip, "-frames:v", "1", "-vf", "scale=640:-2", "-f", "image2pipe", "-vcodec", "png", "-"], capture_output=True).stdout
    img = np.array(Image.open(io.BytesIO(raw)).convert("RGB")); g = cv2.cvtColor(img, cv2.COLOR_RGB2GRAY); h, w = g.shape
    ge = cv2.createCLAHE(3.0, (8, 8)).apply(g)
    dets = [(d, 3.0) for d in fr.detectMultiScale(ge, 1.1, 5, minSize=(w // 20, w // 20))]
    dets += [(d, 2.0) for d in pr.detectMultiScale(ge, 1.1, 5, minSize=(w // 20, w // 20))]
    dets += [(d, 2.0) for d in pr.detectMultiScale(cv2.flip(ge, 1), 1.1, 5, minSize=(w // 20, w // 20))]  # mirrored profile
    dets += [(d, 1.0) for d in up.detectMultiScale(ge, 1.1, 4, minSize=(w // 8, w // 8))]
    for (x, y, dw, dh), wt in dets:
        nf += 1; pts.append(((x + dw / 2) / w, (y + dh / 2) / h, wt * dw * dh))
    # saliency fallback: local detail (people/objects) vs flat walls/sky
    lap = np.abs(cv2.Laplacian(cv2.GaussianBlur(g, (5, 5), 0), cv2.CV_32F)); lap = cv2.GaussianBlur(lap, (0, 0), 25)
    ys, xs = np.mgrid[0:h, 0:w]; m = lap.sum() + 1e-6; sal.append(((xs * lap).sum() / m / w, (ys * lap).sum() / m / h))
if pts:
    P = np.array(pts); x = float((P[:, 0] * P[:, 2]).sum() / P[:, 2].sum()); y = float((P[:, 1] * P[:, 2]).sum() / P[:, 2].sum())
    y = max(0.0, y - 0.05)  # keep headroom: faces sit slightly above centre
else:
    S = np.array(sal); x, y = float(S[:, 0].mean()), float(S[:, 1].mean())
print(json.dumps({"x": round(min(max(x, 0), 1), 3), "y": round(min(max(y, 0), 1), 3), "faces": nf, "method": "faces" if pts else "saliency"}))
