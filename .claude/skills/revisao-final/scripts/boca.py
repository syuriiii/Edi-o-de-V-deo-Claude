#!/usr/bin/env python3
"""Boca x voz: se a pessoa do vídeo está de boca fechada e tem voz, a voz é de quem está atrás da câmera (sopra o texto) e tem que sair.
boca.py <projeto>            mede a boca nas gravações usadas nos cortes (trabalho/boca/<arq>.json; uma vez só)
boca.py <projeto> --calar    tira o som da voz_tratada onde a boca está fechada e a voz é mais baixa (sonzinho de fundo)
1ª vez instala mediapipe em ~/.venvs/boca (precisa de libegl1) e baixa o modelo de rosto."""
import json, os, subprocess, sys, numpy as np
VENV = os.path.expanduser("~/.venvs/boca"); PY = VENV + "/bin/python"; MOD = os.path.expanduser("~/.cache/boca/face_landmarker.task")
def instalar():
    if not os.path.exists(VENV + "/ok"):
        print("instalando mediapipe (só na 1ª vez)...", flush=True); subprocess.run(f"(ldconfig -p | grep -q libEGL.so.1) || (apt-get update -q; apt-get install -y -q libegl1 libgles2)", shell=True, stdout=subprocess.DEVNULL)
        subprocess.run([sys.executable, "-m", "venv", "--system-site-packages", VENV], check=True); subprocess.run([PY, "-m", "pip", "install", "-q", "--disable-pip-version-check", "mediapipe", "opencv-python-headless"], check=True); open(VENV + "/ok", "w").close()
    if not os.path.exists(MOD): os.makedirs(os.path.dirname(MOD), exist_ok=True); subprocess.run(["curl", "-fsSL", "-o", MOD, "https://storage.googleapis.com/mediapipe-models/face_landmarker/face_landmarker/float16/1/face_landmarker.task"], check=True)
def medir(f, o):
    import mediapipe as mp; from mediapipe.tasks.python import vision, BaseOptions
    i = json.loads(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height", "-of", "json", f], capture_output=True, text=True).stdout)["streams"][0]; w = 360; h = int(w * i["height"] / i["width"] / 2) * 2
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-i", f, "-an", "-vf", f"fps=15,scale={w}:{h}", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
    L = vision.FaceLandmarker.create_from_options(vision.FaceLandmarkerOptions(base_options=BaseOptions(model_asset_path=MOD), num_faces=3, min_face_detection_confidence=.3, min_face_presence_confidence=.3)); R = []
    while len(b := p.stdout.read(w * h * 3)) == w * h * 3:
        q = [np.array([(a.x * w, a.y * h) for a in F]) for F in L.detect(mp.Image(image_format=mp.ImageFormat.SRGB, data=np.frombuffer(b, np.uint8).reshape(h, w, 3).copy())).face_landmarks]; q = max(q, key=lambda z: np.ptp(z[:, 1])) if q else None
        R.append([round(len(R) / 15, 3), None if q is None else round(float(np.linalg.norm(q[13] - q[14]) / np.linalg.norm(q[10] - q[152])), 4)])
    json.dump({"boca": R}, open(o, "w"))
def fechada(P, s):
    """trechos (na fonte) em que a boca ficou fechada 0,2 s ou mais dentro do corte"""
    f = f"{P}/trabalho/boca/{s['arq']}.json"
    if not os.path.exists(f): return []
    B = [(r[0], r[1]) for r in json.load(open(f))["boca"] if s["ini"] - .4 <= r[0] <= s["fim"] + .4]; o, a = [], None
    for t, v in B + [(9e9, 1)]:
        if v is not None and v < .010: a = t if a is None else a; u = t
        elif a is not None:
            if u - a >= .2: o.append((a, u))
            a = None
    return o
if __name__ == "__main__":
    if sys.argv[1] == "--medir": medir(*sys.argv[2:4]); sys.stdout.flush(); os._exit(0)
    P = os.path.abspath(sys.argv[1])
    if "--calar" not in sys.argv:
        instalar(); A = json.load(open(P + "/trabalho/frases.json"))["arquivos"]; os.makedirs(P + "/trabalho/boca", exist_ok=True)
        fila = [(A[q], f"{P}/trabalho/boca/{q}.json") for q in sorted({c["arq"] for c in json.load(open(P + "/trabalho/cortes.json"))["clipes"] if "arq" in c}) if not os.path.exists(f"{P}/trabalho/boca/{q}.json")]
        while fila:
            ps = [subprocess.Popen([PY, os.path.abspath(__file__), "--medir", *x], stderr=subprocess.DEVNULL) for x in fila[:4]]; fila = fila[4:]; [p.wait() for p in ps]
        print("boca medida")
    else:
        SR = 48000; V = P + "/audio/voz_tratada.wav"; x = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", V, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout, np.float32).copy(); t = 0.; g = np.ones(len(x), np.float32); o = []; n = int(.02 * SR)
        for s in json.load(open(P + "/final/decupado_relatorio.json"))["segmentos_detalhe"]:
            d = s["fim"] - s["ini"]; y = x[int(t * SR):int((t + d) * SR)]; q = np.array([10 * np.log10((y[i:i + n] ** 2).mean() + 1e-10) for i in range(0, len(y) - n, n)]); pk = np.percentile(q, 85)
            for a, b in fechada(P, s):
                a, b = max(a + .05, s["ini"]) - s["ini"], min(b - .03, s["fim"]) - s["ini"]; z = q[int(a / .02):int(b / .02)]
                if b - a < .08 or not len(z) or np.percentile(z, 90) > pk - 9: continue      # som forte de boca fechada = m, b, p da própria pessoa
                if z.max() > pk - 40: o.append((round(t + a, 2), round(t + b, 2), round(float(z.max() - pk))))
                g[int((t + a) * SR):int((t + b) * SR)] = 0
            t += d
        k = np.hanning(int(.02 * SR)); g = np.convolve(g, k / k.sum(), "same").astype(np.float32); subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", "-c:a", "pcm_s24le", V + ".b.wav"], input=(x * g).tobytes(), check=True); os.replace(V + ".b.wav", V)
        print("som tirado com a boca fechada:", o)
