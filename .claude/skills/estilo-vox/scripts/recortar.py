"""Recorta o assunto de cada foto com IA local (BiRefNet, grátis). uso: recortar.py pasta_saida foto1.jpg foto2.png ..."""
import cv2, numpy as np, onnxruntime as ort, sys, os
M = os.environ.get('VOX_MODELOS', os.path.expanduser('~/.cache/vox'))+'/birefnet.onnx'
s = ort.InferenceSession(M, providers=['CPUExecutionProvider']); n = s.get_inputs()[0].name; os.makedirs(sys.argv[1], exist_ok=True)
for p in sys.argv[2:]:
    a = cv2.imread(p); h, w = a.shape[:2]
    if max(h, w) < 1000: a = cv2.resize(a, None, fx=2.5, fy=2.5, interpolation=cv2.INTER_LANCZOS4); h, w = a.shape[:2]
    x = cv2.cvtColor(cv2.resize(a, (1024, 1024), interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2RGB)/255.
    x = ((x-[.485, .456, .406])/[.229, .224, .225]).transpose(2, 0, 1)[None].astype('float32'); m = s.run(None, {n: x})[-1].squeeze()
    if m.min() < 0 or m.max() > 1: m = 1/(1+np.exp(-m))
    m = cv2.resize(m.astype('float32'), (w, h), interpolation=cv2.INTER_CUBIC).clip(0, 1); o = os.path.join(sys.argv[1], os.path.splitext(os.path.basename(p))[0]+'.png')
    cv2.imwrite(o, np.dstack([a, (m*255).astype('uint8')])); print(o, f'{m.mean():.0%} da foto')
